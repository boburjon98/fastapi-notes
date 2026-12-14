"""Minimal notes API + static UI. SQLite via stdlib only."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
DB_PATH = ROOT / "notes.db"
STATIC = ROOT / "static"

app = FastAPI(title="fastapi-notes", version="1.0.0")


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    body: str = Field(default="", max_length=8000)


class NoteOut(NoteIn):
    id: int
    updated_at: str


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL,
              body TEXT NOT NULL DEFAULT '',
              updated_at TEXT NOT NULL
            )
            """
        )


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/notes", response_model=list[NoteOut])
def list_notes() -> list[NoteOut]:
    with db() as conn:
        rows = conn.execute(
            "SELECT id, title, body, updated_at FROM notes ORDER BY updated_at DESC"
        ).fetchall()
    return [NoteOut(**dict(r)) for r in rows]


@app.post("/api/notes", response_model=NoteOut, status_code=201)
def create_note(payload: NoteIn) -> NoteOut:
    stamp = utc_now()
    with db() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, body, updated_at) VALUES (?, ?, ?)",
            (payload.title.strip(), payload.body, stamp),
        )
        note_id = cur.lastrowid
    return NoteOut(id=note_id, title=payload.title.strip(), body=payload.body, updated_at=stamp)


@app.put("/api/notes/{note_id}", response_model=NoteOut)
def update_note(note_id: int, payload: NoteIn) -> NoteOut:
    stamp = utc_now()
    with db() as conn:
        cur = conn.execute(
            "UPDATE notes SET title = ?, body = ?, updated_at = ? WHERE id = ?",
            (payload.title.strip(), payload.body, stamp, note_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
    return NoteOut(id=note_id, title=payload.title.strip(), body=payload.body, updated_at=stamp)


@app.delete("/api/notes/{note_id}", status_code=204)
def delete_note(note_id: int) -> None:
    with db() as conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
