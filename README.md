# CollabDocs

CollabDocs is a lightweight collaborative document
management application that allows users to create,
edit, save, import, and share documents.

## Features

- Create and edit documents
- Rich text formatting
- Save documents to a persistent database
- Share documents with other users
- View owned and shared documents separately
- Import UTF-8 text files up to 500 KB
- Server-side document access checks
- Input validation and error handling

## Technology Stack

- Backend: Python and Flask
- Frontend: HTML, CSS, JavaScript and Quill
- Database: SQLite
- Testing: Python unittest

## Local Setup

1. Create a virtual environment:

   python3 -m venv .venv

2. Activate the environment:

   source .venv/bin/activate

3. Install dependencies:

   pip install -r requirements.txt

4. Start the application:

   python app.py

5. Open the browser at:

   http://127.0.0.1:8000

## Running Tests

python -m unittest discover -s tests -v

All six automated tests passed during local testing.

## Demo Usage

1. Select a demo user.
2. Create a new document.
3. Enter a title and formatted content.
4. Save the document.
5. Share it with another user.
6. Switch users to view the shared document.
7. Import a plain text file.

## Known Limitations

- Demo user selection instead of production authentication.
- Manual saving instead of real-time collaboration.
- Text file import only.
- SQLite is intended for lightweight local usage.
- Concurrent editing conflict resolution is not implemented.

## Future Improvements

- Secure authentication
- Real-time collaborative editing
- Autosave and document version history
- Additional file import formats
- Production deployment and scalability

## Live Deployment

- Live Application: https://collabdocs-2qzn.onrender.com
- GitHub Repository: https://github.com/uppatala20/CollabDocs
- Hosting Platform: Render (Free Tier)

The deployed application has been manually tested for document creation, editing, saving, sharing, collaborator access, and text file import.

Note: The free instance may take 50 seconds or more to start after inactivity. SQLite data may be lost when the instance restarts.