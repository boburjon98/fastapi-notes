from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import connect, init_db
from app.schemas import NoteIn, NoteOut

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="fastapi-notes",
    version="1.1.0",
    description="Production-shaped notes API with SQLite and a static UI.",
    lifespan=lifespan,
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": "1.1.0"}


@app.get("/api/notes", response_model=list[NoteOut])
def list_notes(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[NoteOut]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, title, body, updated_at
            FROM notes
            ORDER BY updated_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()
    return [NoteOut(**dict(r)) for r in rows]


@app.get("/api/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int) -> NoteOut:
    with connect() as conn:
        row = conn.execute(
            "SELECT id, title, body, updated_at FROM notes WHERE id = ?",
            (note_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return NoteOut(**dict(row))


@app.post("/api/notes", response_model=NoteOut, status_code=201)
def create_note(payload: NoteIn) -> NoteOut:
    stamp = utc_now()
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, body, updated_at) VALUES (?, ?, ?)",
            (payload.title, payload.body, stamp),
        )
        note_id = int(cur.lastrowid)
    return NoteOut(id=note_id, title=payload.title, body=payload.body, updated_at=stamp)


@app.put("/api/notes/{note_id}", response_model=NoteOut)
def update_note(note_id: int, payload: NoteIn) -> NoteOut:
    stamp = utc_now()
    with connect() as conn:
        cur = conn.execute(
            "UPDATE notes SET title = ?, body = ?, updated_at = ? WHERE id = ?",
            (payload.title, payload.body, stamp, note_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
    return NoteOut(id=note_id, title=payload.title, body=payload.body, updated_at=stamp)


@app.delete("/api/notes/{note_id}", status_code=204, response_class=Response)
def delete_note(note_id: int) -> Response:
    with connect() as conn:
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
    return Response(status_code=204)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
