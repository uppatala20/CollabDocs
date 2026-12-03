# CollabDocs Architecture

## System Overview

CollabDocs uses a lightweight three-layer architecture:

Browser Frontend
       |
       v
Flask REST API
       |
       v
SQLite Database

## Frontend

The frontend uses HTML, CSS, JavaScript and Quill
to provide document editing, formatting, sharing,
file import and demo user selection.

## Backend

Flask handles API requests, document operations,
input validation and document access checks.

## Database

SQLite provides persistent storage using three
main tables:

- users: Stores demo user information.
- documents: Stores titles, content and ownership.
- shares: Stores document sharing relationships.

Document content is stored using Quill Delta JSON
to preserve rich text formatting.

## API Endpoints

- GET /api/health
- GET /api/users
- GET /api/documents
- POST /api/documents
- GET /api/documents/<id>
- PUT /api/documents/<id>
- POST /api/documents/<id>/share
- POST /api/import

## Access Control

Documents are accessible to their owners and
users with whom they have been shared.

Only document owners can share documents.

Demo identity is supplied through the X-User-ID
request header. This is not secure authentication
and is intended only for prototype demonstration.

## Validation

- Document title and content validation
- Document access checks
- File extension validation
- UTF-8 encoding validation
- Maximum import size of 500 KB
- Parameterized SQL queries

## Design Decisions and Tradeoffs

Flask and SQLite keep setup and implementation
simple within the assignment time constraints.

Quill provides rich text editing without building
a custom editor from scratch.

Manual saving and document sharing were prioritized
over real-time simultaneous editing.

## Testing

Six automated tests passed locally, covering
health checks, document creation, editing,
sharing, text import and invalid file rejection.

## Production Improvements

- Secure authentication and session management
- PostgreSQL for larger deployments
- WebSockets for real-time collaboration
- Concurrent editing conflict resolution
- Document version history
- Expanded automated test coverage
- Production deployment and monitoring

