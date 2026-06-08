# NoteApp — Flask Microservices Backend

A production-ready Flask backend for the [NoteApp React frontend](https://github.com/Anuj579/notes-app-frontend-react).

## Architecture

```
Browser / React App
        │
        ▼
┌───────────────────┐   port 5000
│   API Gateway     │  ← VITE_API_URL points here
└────────┬──────────┘
         │  proxies to
    ┌────┴─────┐
    ▼           ▼
┌────────┐  ┌────────┐
│  Auth  │  │ Notes  │
│Service │  │Service │
│ :5001  │  │ :5002  │
└────┬───┘  └───┬────┘
     └─────┬────┘
           ▼
      ┌─────────┐
      │ MongoDB │  :27017
      └─────────┘
```

| Service | Port | Responsibility |
|---|---|---|
| **API Gateway** | 5000 | Single entry-point, CORS, request routing |
| **Auth Service** | 5001 | Register, login, JWT issuance, profile |
| **Notes Service** | 5002 | Notes CRUD, pin, search, categories |
| **MongoDB** | 27017 | Persistent storage |

---

## Quick Start (Docker Compose) — Recommended

```bash
# 1. Clone and enter the project
git clone <this-repo>
cd notes-backend

# 2. Create your env file
cp .env.example .env
# Edit .env and set a strong JWT_SECRET

# 3. Start everything
docker compose up --build -d

# 4. Point your React frontend at the gateway
# In the frontend repo, set:  VITE_API_URL=http://localhost:5000/api
```

---

## Local Development (no Docker)

### Prerequisites
- Python 3.10+
- MongoDB running locally (`mongod`)

### Setup

```bash
# Install deps for all services
pip install -r auth-service/requirements.txt
pip install -r notes-service/requirements.txt
pip install -r api-gateway/requirements.txt

# Set environment variables (or create a .env and source it)
export JWT_SECRET=dev-secret
export MONGO_URI=mongodb://localhost:27017/notesapp
export FLASK_DEBUG=true
```

### Run each service in a separate terminal

```bash
# Terminal 1 — Auth Service
python auth-service/app.py

# Terminal 2 — Notes Service
python notes-service/app.py

# Terminal 3 — API Gateway
python api-gateway/app.py
```

---

## API Reference

All requests go through the gateway at `http://localhost:5000`.  
Authenticated endpoints require:  `Authorization: Bearer <token>`

### Auth Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/register` | ❌ | Register a new user |
| POST | `/api/auth/login` | ❌ | Login, receive JWT |
| GET | `/api/auth/me` | ✅ | Get current user profile |
| PUT | `/api/auth/me` | ✅ | Update username / full_name |
| PUT | `/api/auth/change-password` | ✅ | Change password |

#### POST `/api/auth/register`
```json
{
  "username": "anuj",
  "email": "anuj@example.com",
  "password": "secret123",
  "full_name": "Anuj Sharma"
}
```

#### POST `/api/auth/login`
```json
{
  "email": "anuj@example.com",
  "password": "secret123"
}
```

**Response** (both register & login):
```json
{
  "message": "Login successful",
  "data": {
    "access_token": "<jwt>",
    "user": { "id": "...", "username": "anuj", "email": "...", "full_name": "..." }
  }
}
```

---

### Notes Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/api/notes` | ✅ | List notes (paginated, filterable) |
| POST | `/api/notes` | ✅ | Create a note |
| GET | `/api/notes/:id` | ✅ | Get a single note |
| PUT | `/api/notes/:id` | ✅ | Update a note |
| DELETE | `/api/notes/:id` | ✅ | Delete a note |
| PATCH | `/api/notes/:id/pin` | ✅ | Toggle pin status |
| GET | `/api/notes/categories` | ✅ | List all user categories |

#### GET `/api/notes` — Query Parameters
| Param | Default | Description |
|---|---|---|
| `search` | — | Full-text search in title + content |
| `category` | — | Filter by category name |
| `pinned` | — | `true` to show only pinned notes |
| `page` | 1 | Page number |
| `per_page` | 20 | Results per page (max 100) |

#### POST / PUT `/api/notes`
```json
{
  "title":     "My first note",
  "content":   "Hello, world!",
  "category":  "Work",
  "color":     "#fef08a",
  "is_pinned": false
}
```

---

### Health Checks

```
GET /api/health          — gateway + downstream service status
GET /auth/health         — auth service (direct)
GET /notes/health        — notes service (direct)
```

---

## Security

- Passwords hashed with **bcrypt** (cost factor 12 by default)
- Tokens signed with **HS256 JWT**, expire after 24 h
- Each note is scoped to its owner via `user_id` — users cannot access each other's notes
- `JWT_SECRET` is read from environment — **never hardcode it**

## MongoDB Atlas

To use Atlas instead of local Mongo, set in `.env`:

```
MONGO_URI=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/notesapp?retryWrites=true&w=majority
```

## Frontend Integration

In the React frontend, set:

```
VITE_API_URL=http://localhost:5000/api
```

The frontend should send `Authorization: Bearer <token>` on every authenticated request.
