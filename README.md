# fastapi-notes

Full-stack notes app: **FastAPI** + SQLite + a clean static UI. CRUD over `/api/notes`, Ctrl/Cmd+S to save.

![preview](preview.png)

## Setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Open http://127.0.0.1:8000

`notes.db` is created automatically (gitignored).
