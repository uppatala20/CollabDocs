import os
import sqlite3
from flask import Flask, render_template, jsonify, g

app = Flask(__name__)

app.config["DATABASE"] = os.environ.get(
    "DATABASE_PATH",
    os.path.join(app.root_path, "collabdocs.db")
)

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL DEFAULT '',
            owner_id INTEGER NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(owner_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS shares (
            document_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            PRIMARY KEY(document_id, user_id),
            FOREIGN KEY(document_id)
                REFERENCES documents(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        INSERT OR IGNORE INTO users VALUES
            (1, 'Alice Morgan', 'alice@example.com'),
            (2, 'Bob Taylor', 'bob@example.com'),
            (3, 'Charlie Lee', 'charlie@example.com');
    """)
    db.commit()

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify(status="ok")

@app.get("/api/users")
def users():
    rows = get_db().execute(
        "SELECT * FROM users"
    ).fetchall()
    return jsonify([dict(row) for row in rows])

with app.app_context():
    init_db()


from flask import request, abort
import json

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(413)
def api_error(error):
    return jsonify(error=error.description), error.code

def current_user():
    user_id = request.headers.get("X-User-ID", "1")
    user = get_db().execute(
        "SELECT id FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    if not user:
        abort(400, description="Invalid demo user")
    return user["id"]

def accessible_document(doc_id, user_id):
    doc = get_db().execute("""
        SELECT * FROM documents
        WHERE id = ? AND (
            owner_id = ? OR EXISTS (
                SELECT 1 FROM shares
                WHERE document_id = documents.id
                AND user_id = ?
            )
        )
    """, (doc_id, user_id, user_id)).fetchone()

    if doc is None:
        abort(404, description="Document not accessible")
    return doc

def payload():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="Expected JSON object")
    return data

def valid_title(title):
    if not isinstance(title, str) or not title.strip():
        abort(400, description="Title is required")
    if len(title.strip()) > 150:
        abort(400, description="Title is too long")
    return title.strip()

@app.get("/api/documents")
def list_documents():
    uid = current_user()
    rows = get_db().execute("""
        SELECT d.id, d.title, d.owner_id,
               d.updated_at, u.name AS owner_name,
               CASE WHEN d.owner_id = ?
               THEN 'owned' ELSE 'shared' END AS access
        FROM documents d
        JOIN users u ON d.owner_id = u.id
        WHERE d.owner_id = ? OR EXISTS (
            SELECT 1 FROM shares s
            WHERE s.document_id = d.id
            AND s.user_id = ?
        )
        ORDER BY d.updated_at DESC, d.id DESC
    """, (uid, uid, uid)).fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/documents")
def create_document():
    uid = current_user()
    data = payload()
    title = valid_title(data.get("title", "Untitled document"))
    content = json.dumps({"ops": [{"insert": "\\n"}]})
    db = get_db()
    cursor = db.execute("""
        INSERT INTO documents (title, content, owner_id)
        VALUES (?, ?, ?)
    """, (title, content, uid))
    db.commit()
    return jsonify(id=cursor.lastrowid, title=title), 201

@app.get("/api/documents/<int:doc_id>")
def get_document(doc_id):
    doc = accessible_document(doc_id, current_user())
    return jsonify(dict(doc))

@app.put("/api/documents/<int:doc_id>")
def update_document(doc_id):
    doc = accessible_document(doc_id, current_user())
    data = payload()
    title = valid_title(data.get("title", doc["title"]))
    content = data.get("content", doc["content"])

    if not isinstance(content, str) or len(content) > 1000000:
        abort(400, description="Invalid document content")

    try:
        delta = json.loads(content)
        if not isinstance(delta, dict):
            raise ValueError()
        if not isinstance(delta.get("ops"), list):
            raise ValueError()
        for op in delta["ops"]:
            if not isinstance(op, dict):
                raise ValueError()
            if not isinstance(op.get("insert"), str):
                raise ValueError()
    except (ValueError, TypeError):
        abort(400, description="Invalid editor format")

    db = get_db()
    db.execute("""
        UPDATE documents
        SET title = ?, content = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (title, content, doc_id))
    db.commit()
    return jsonify(message="Document saved")

@app.post("/api/documents/<int:doc_id>/share")
def share_document(doc_id):
    uid = current_user()
    doc = accessible_document(doc_id, uid)

    if doc["owner_id"] != uid:
        abort(403, description="Only the owner can share")

    target = payload().get("user_id")
    if type(target) is not int or target == uid:
        abort(400, description="Choose another user")

    db = get_db()
    if not db.execute(
        "SELECT id FROM users WHERE id = ?", (target,)
    ).fetchone():
        abort(400, description="User not found")

    db.execute("""
        INSERT OR IGNORE INTO shares (document_id, user_id)
        VALUES (?, ?)
    """, (doc_id, target))
    db.commit()
    return jsonify(message="Document shared")

@app.post("/api/import")
def import_document():
    uid = current_user()
    file = request.files.get("file")

    if not file or not file.filename.lower().endswith(".txt"):
        abort(400, description="Only .txt files are supported")

    raw = file.read(500001)
    if len(raw) > 500000:
        abort(400, description="File exceeds 500 KB")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        abort(400, description="Use a UTF-8 text file")

    title = valid_title(os.path.basename(file.filename)[:-4])
    content = json.dumps({
        "ops": [{"insert": text.rstrip("\n") + "\n"}]
    })

    db = get_db()
    cursor = db.execute("""
        INSERT INTO documents (title, content, owner_id)
        VALUES (?, ?, ?)
    """, (title, content, uid))
    db.commit()
    return jsonify(id=cursor.lastrowid, title=title), 201

if __name__ == "__main__":
    app.run(port=8000)
