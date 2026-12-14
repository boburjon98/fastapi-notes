# fastapi-notes

Full-stack notes app with a small **FastAPI** backend, **SQLite**, and a polished static UI.

![preview](preview.png)

[![ci](https://github.com/boburjon98/fastapi-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/boburjon98/fastapi-notes/actions/workflows/ci.yml)

## Features

- CRUD notes API with validation (Pydantic)
- Pagination (`limit` / `offset`)
- SQLite persistence + index on `updated_at`
- Keyboard save (`Ctrl/Cmd+S`)
- Automated tests + GitHub Actions CI

## Architecture

```
browser UI  ──JSON──▶  FastAPI (/api/notes)
                         │
                         ▼
                       SQLite (notes.db)
```

| Path | Role |
|------|------|
| `app/main.py` | HTTP routes + lifespan |
| `app/db.py` | SQLite helpers |
| `app/schemas.py` | Request/response models |
| `static/` | Frontend |
| `tests/` | API tests |

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000

## API

| Method | Endpoint | Notes |
|--------|----------|-------|
| `GET` | `/api/health` | Liveness |
| `GET` | `/api/notes?limit=&offset=` | List |
| `GET` | `/api/notes/{id}` | Get one |
| `POST` | `/api/notes` | Create |
| `PUT` | `/api/notes/{id}` | Update |
| `DELETE` | `/api/notes/{id}` | Delete |

Interactive docs: `/docs`

## Tests

```bash
pytest -q
ruff check app tests
```

## License

MIT
