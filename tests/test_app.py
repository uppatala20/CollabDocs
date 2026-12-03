import os
import json
import io
import tempfile
import unittest

temp = tempfile.TemporaryDirectory()
os.environ["DATABASE_PATH"] = os.path.join(
    temp.name, "test.db"
)

from app import app

class CollabDocsTests(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        self.alice = {"X-User-ID": "1"}
        self.bob = {"X-User-ID": "2"}

    def create_document(self):
        response = self.client.post(
            "/api/documents",
            json={"title": "Test document"},
            headers=self.alice
        )
        self.assertEqual(response.status_code, 201)
        return response.get_json()["id"]

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)

    def test_create_document(self):
        doc_id = self.create_document()
        response = self.client.get(
            f"/api/documents/{doc_id}",
            headers=self.alice
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["title"],
            "Test document"
        )

    def test_edit_document(self):
        doc_id = self.create_document()
        content = json.dumps({
            "ops": [{"insert": "Updated text\n"}]
        })
        response = self.client.put(
            f"/api/documents/{doc_id}",
            json={"title": "Updated", "content": content},
            headers=self.alice
        )
        self.assertEqual(response.status_code, 200)
        response = self.client.get(
            f"/api/documents/{doc_id}",
            headers=self.alice
        )
        self.assertEqual(
            json.loads(response.get_json()["content"]),
            json.loads(content)
        )

    def test_sharing(self):
        doc_id = self.create_document()
        url = f"/api/documents/{doc_id}"
        response = self.client.get(
            url, headers=self.bob
        )
        self.assertEqual(response.status_code, 404)

        response = self.client.post(
            url + "/share",
            json={"user_id": 2},
            headers=self.alice
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            url, headers=self.bob
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            url + "/share",
            json={"user_id": 3},
            headers=self.bob
        )
        self.assertEqual(response.status_code, 403)

    def test_import_text(self):
        response = self.client.post(
            "/api/import",
            data={
                "file": (
                    io.BytesIO(b"Meeting notes"),
                    "notes.txt"
                )
            },
            headers=self.alice
        )
        self.assertEqual(response.status_code, 201)
        doc_id = response.get_json()["id"]
        response = self.client.get(
            f"/api/documents/{doc_id}",
            headers=self.alice
        )
        content = json.loads(
            response.get_json()["content"]
        )
        self.assertEqual(
            content["ops"][0]["insert"],
            "Meeting notes\n"
        )

    def test_invalid_file(self):
        response = self.client.post(
            "/api/import",
            data={
                "file": (
                    io.BytesIO(b"Invalid file"),
                    "notes.pdf"
                )
            },
            headers=self.alice
        )
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()
