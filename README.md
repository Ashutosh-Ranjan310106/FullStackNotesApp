# NotesApp

A microservices-based notes platform built with Flask, MongoDB, and Docker. Features a centralized API Gateway, JWT authentication, full notes CRUD, and a complete Postman test suite.

---

## Table of Contents

- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)
- [Authentication Flow](#authentication-flow)
- [Testing](#testing)
- [Future Improvements](#future-improvements)

---

## Architecture

```
Client (Frontend / Postman)
         |
         v
 API Gateway :5000
         |
   +-----+-----+
   |           |
Auth :5001   Notes :5002
   |           |
   +-----+-----+
         |
      MongoDB :27017
```

The gateway is the single entry point for all client requests. It proxies traffic to the Auth Service and Notes Service, handles CORS centrally, and aggregates health checks.

---

## Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| API         | Python, Flask, Flask-CORS           |
| Auth        | PyJWT, bcrypt                       |
| Database    | MongoDB 7, PyMongo                  |
| Gateway     | Flask + requests proxy              |
| DevOps      | Docker, Docker Compose              |
| Testing     | Postman (collection + test scripts) |

---

## Project Structure

```
notesapp/
├── api-gateway/
│   ├── app.py
│   └── Dockerfile
├── auth-service/
│   ├── app.py
│   ├── routes/
│   ├── models/
│   └── Dockerfile
├── notes-service/
│   ├── app.py
│   ├── routes/
│   ├── models/
│   └── Dockerfile
├── shared/
│   └── utils.py
├── frontend/
│   └── src/
├── docker-compose.yml
├── postman_collection.json
└── README.md
```

---

## Getting Started

### Prerequisites

- Docker and Docker Compose installed
- Git

### Clone the repository

```bash
git clone https://github.com/your-username/notesapp.git
cd notesapp
```

### Configure environment variables

Create a `.env` file in the project root:

```env
JWT_SECRET=your_secret_key
FLASK_DEBUG=false
CORS_ORIGINS=*
MONGO_URI=mongodb://mongo:27017/notesapp
```

### Start all services

```bash
docker-compose up --build
```

### Service URLs

| Service       | URL                          |
|---------------|------------------------------|
| API Gateway   | http://localhost:5000        |
| Auth Service  | http://localhost:5001        |
| Notes Service | http://localhost:5002        |
| MongoDB       | mongodb://localhost:27017    |

---

## Environment Variables

| Variable             | Default                              | Description                      |
|----------------------|--------------------------------------|----------------------------------|
| `JWT_SECRET`         | —                                    | Secret key for signing JWTs      |
| `MONGO_URI`          | mongodb://localhost:27017/notesapp   | MongoDB connection string        |
| `AUTH_SERVICE_URL`   | http://localhost:5001                | Internal auth service address    |
| `NOTES_SERVICE_URL`  | http://localhost:5002                | Internal notes service address   |
| `CORS_ORIGINS`       | *                                    | Allowed CORS origins             |
| `FLASK_DEBUG`        | false                                | Enable Flask debug mode          |

---

## API Reference

All requests go through the API Gateway at `http://localhost:5000/api`.

### Auth

| Method | Endpoint            | Auth Required | Description              |
|--------|---------------------|---------------|--------------------------|
| POST   | /api/register       | No            | Register a new user      |
| POST   | /api/login          | No            | Login and receive token  |
| GET    | /api/me             | Yes           | Get current user profile |
| PUT    | /api/me             | Yes           | Update profile           |
| PUT    | /api/change-password| Yes           | Change password          |

### Notes

| Method | Endpoint                  | Auth Required | Description              |
|--------|---------------------------|---------------|--------------------------|
| GET    | /api/notes                | Yes           | List notes (paginated)   |
| POST   | /api/notes                | Yes           | Create a note            |
| GET    | /api/notes/:id            | Yes           | Get a single note        |
| PUT    | /api/notes/:id            | Yes           | Update a note            |
| DELETE | /api/notes/:id            | Yes           | Delete a note            |
| PATCH  | /api/notes/:id/pin        | Yes           | Toggle pin state         |
| GET    | /api/notes/categories     | Yes           | List distinct categories |

### Query Parameters (GET /api/notes)

| Parameter  | Type    | Description                               |
|------------|---------|-------------------------------------------|
| `search`   | string  | Full-text search across title and content |
| `category` | string  | Filter by category name                   |
| `pinned`   | boolean | Set to `true` to return pinned notes only |
| `page`     | integer | Page number, default `1`                  |
| `per_page` | integer | Results per page, default `20`, max `100` |

### Health

| Method | Endpoint     | Description                          |
|--------|--------------|--------------------------------------|
| GET    | /api/health  | Gateway and downstream service health |

---

## Authentication Flow

1. Register via `POST /api/register` or login via `POST /api/login`
2. Server returns a JWT `access_token`
3. Include the token in the `Authorization` header on all protected requests:

```
Authorization: Bearer <access_token>
```

4. The API Gateway forwards the header to downstream services
5. Each service validates the token before processing the request

---

## Testing

A complete Postman collection is included at `postman_collection.json`.

### Import

1. Open Postman
2. Click **Import**
3. Upload `postman_collection.json`

### Collection variables

| Variable   | Set by                         | Used in                        |
|------------|--------------------------------|--------------------------------|
| `base_url` | Manual (default localhost:5000)| All requests                   |
| `token`    | Register / Login test script   | All authenticated requests     |
| `note_id`  | Create Note test script        | Get, Update, Delete, Pin tests |

Run folders in order for a full end-to-end flow. The token and note ID are captured automatically.

### Coverage

| Area               | Cases Covered                                              |
|--------------------|------------------------------------------------------------|
| Register           | Success, missing fields, invalid email, short password, duplicate (409) |
| Login              | Success, wrong password (401), missing fields (400)        |
| Profile            | Get, update, no valid fields (400), change password, wrong current password (401), short new password |
| Notes CRUD         | Create, list, get, update, delete — success and error paths |
| Pagination         | Invalid `page` parameter (400)                             |
| Filters            | Search, category, pinned                                   |
| Pin toggle         | Pin, unpin, invalid ID (400), not found (404)              |
| Categories         | Authenticated success, unauthenticated (401)               |
| Authorization      | Missing token (401) on all protected routes                |

---

## Future Improvements

- Refresh token rotation
- Rate limiting at the gateway level
- Full-text search using MongoDB Atlas Search
- AI-based automatic note tagging
- Cloud deployment via AWS ECS or Render
- Centralized structured logging
- CI/CD pipeline with GitHub Actions

---

## Author

**Ashutosh Ranjan**
