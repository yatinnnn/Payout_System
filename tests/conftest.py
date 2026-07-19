"""Test config: swap the app's engine to an in-memory SQLite database.

We patch `app.database.engine` + `SessionLocal` before importing the FastAPI
app, then create all tables via `Base.metadata.create_all`. This keeps tests
fast and infra-free while exercising the same ORM/service code that runs
against Postgres in Docker.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture()
def client(monkeypatch):
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )

    @event.listens_for(engine, "connect")
    def _fk_on(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    from app import database as db_mod
    db_mod.engine = engine
    db_mod.SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

    from app import models  # noqa: F401
    from app.database import Base
    Base.metadata.create_all(engine)

    from app.main import app
    from app.database import get_db

    def _override():
        s = db_mod.SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override

    with TestClient(app) as c:
        c.headers.update({"X-Admin-Key": "dev-admin-key"})
        yield c

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def make_user(client, uid: str = "john_doe"):
    r = client.post("/api/v1/users", json={"id": uid})
    assert r.status_code == 201, r.text
    return uid
