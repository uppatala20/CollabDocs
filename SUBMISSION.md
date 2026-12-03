# CollabDocs - Project Submission

## Project Summary

CollabDocs is a full-stack document management
prototype built using Python, Flask, SQLite,
JavaScript, HTML, CSS and Quill.

## Implemented Features

- Document creation and editing
- Rich text formatting
- Persistent document storage
- Document sharing between demo users
- Owned and shared document lists
- Plain text file import
- Server-side document access checks
- Input validation and error handling

## Testing Results

Six automated tests passed successfully:

- Document creation
- Document editing
- API health check
- Text file import
- Invalid file rejection
- Document sharing

Manual browser testing was also performed.

The dependency check reported no broken
requirements in the local environment.

## Running the Application

source .venv/bin/activate
pip install -r requirements.txt
python app.py

Local URL:
http://127.0.0.1:8000

## Documentation

- README.md: Setup and usage instructions
- ARCHITECTURE.md: Technical design and tradeoffs
- AI_WORKFLOW.md: AI assistance and validation

## Known Limitations

- Demo authentication only
- No real-time simultaneous editing
- Manual document saving
- Plain text import only
- Limited automated test coverage
- Production deployment not verified

## Conclusion

The prototype demonstrates the core document
management and sharing workflows.

The implementation prioritizes functional
features, simplicity and maintainability
within the assignment time constraints.

## Live Deployment

- Live Application: https://collabdocs-2qzn.onrender.com
- GitHub Repository: https://github.com/uppatala20/CollabDocs
- Hosting Platform: Render (Free Tier)
- Deployment Status: Successful

## Live Application Testing

The following features were manually tested on the deployed application:

- Document creation and editing
- Document saving
- Document sharing between demo users
- Collaborator access and editing
- Verification of collaborator changes by the document owner
- Plain text file import

All the above manual tests passed.

## Deployment Limitations

- The free hosting instance may take 50 seconds or more to start after inactivity.
- SQLite data may be lost when the hosting instance restarts.
- Demo user selection is used instead of production authentication.
- Collaboration uses manual saving rather than real-time synchronization.