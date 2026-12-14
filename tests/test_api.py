from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import db as db_module
from app.db import init_db
from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "test-notes.db"
    monkeypatch.setattr(db_module, "DB_PATH", db_file)
    init_db(db_file)
    with TestClient(app) as test_client:
        yield test_client


def test_health(client: TestClient) -> None:
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_create_list_get_update_delete(client: TestClient) -> None:
    created = client.post("/api/notes", json={"title": "Hello", "body": "world"})
    assert created.status_code == 201
    note = created.json()
    assert note["title"] == "Hello"
    note_id = note["id"]

    listed = client.get("/api/notes")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    fetched = client.get(f"/api/notes/{note_id}")
    assert fetched.status_code == 200
    assert fetched.json()["body"] == "world"

    updated = client.put(
        f"/api/notes/{note_id}",
        json={"title": "Updated", "body": "new body"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated"

    deleted = client.delete(f"/api/notes/{note_id}")
    assert deleted.status_code == 204

    missing = client.get(f"/api/notes/{note_id}")
    assert missing.status_code == 404


def test_reject_blank_title(client: TestClient) -> None:
    res = client.post("/api/notes", json={"title": "   ", "body": ""})
    assert res.status_code == 422


def test_pagination(client: TestClient) -> None:
    for i in range(3):
        client.post("/api/notes", json={"title": f"N{i}", "body": ""})
    page = client.get("/api/notes?limit=2&offset=0")
    assert page.status_code == 200
    assert len(page.json()) == 2
