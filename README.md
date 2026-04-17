# Profile Intelligence Service

A FastAPI-based service that enriches names using external APIs (Genderize, Agify, Nationalize), stores the results, and exposes a clean REST API.

## Tech Stack

- **FastAPI** – web framework
- **aiosqlite** – async SQLite database
- **httpx** – async HTTP client for external APIs
- **uvicorn** – ASGI server

---

## Local Development

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/profile-intelligence.git
cd profile-intelligence
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

---

## API Endpoints

### `POST /api/profiles`

Create a new profile by name. Idempotent — returns existing if name already stored.

**Request:**
```json
{ "name": "ella" }
```

**Response (201):**
```json
{
  "status": "success",
  "data": {
    "id": "...",
    "name": "ella",
    "gender": "female",
    "gender_probability": 0.99,
    "sample_size": 1234,
    "age": 46,
    "age_group": "adult",
    "country_id": "DK",
    "country_probability": 0.12,
    "created_at": "2026-04-01T12:00:00Z"
  }
}
```

---

### `GET /api/profiles/{id}`

Retrieve a profile by UUID.

---

### `GET /api/profiles`

List all profiles. Supports optional filters:

- `?gender=female`
- `?country_id=NG`
- `?age_group=adult`
- Filters can be combined: `?gender=male&country_id=NG`

---

### `DELETE /api/profiles/{id}`

Delete a profile. Returns `204 No Content`.

---

## Error Responses

All errors follow this structure:

```json
{ "status": "error", "message": "..." }
```

| Code | Reason |
|------|--------|
| 400  | Missing or empty `name` |
| 404  | Profile not found |
| 422  | Invalid input type |
| 502  | External API returned invalid data |
| 500  | Internal server error |

---

## Deploy on Railway

1. Push this repo to GitHub (make it **public**)
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Select this repository
4. Railway auto-detects the `railway.toml` and starts the server
5. No environment variables required (SQLite is used by default)
6. Copy the generated domain and submit it as your base URL

> The database persists in the Railway volume between deploys as long as you don't wipe the service.

---

## Project Structure

```
profile-intelligence/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app + exception handlers
│   ├── database.py      # SQLite init + connection
│   ├── schemas.py       # Pydantic models
│   ├── external.py      # Genderize / Agify / Nationalize clients
│   └── routers/
│       ├── __init__.py
│       └── profiles.py  # All 4 endpoints
├── requirements.txt
├── Procfile
├── railway.toml
└── README.md
```
