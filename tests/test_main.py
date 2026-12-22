import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # TestClient context manager kullanmÄ±yoruz:
    # BÃ¶ylece uygulamanÄ±n PostgreSQL'e baÄŸlanan lifespan iÅŸlemi
    # test sÄ±rasÄ±nda Ã§alÄ±ÅŸtÄ±rÄ±lmÄ±yor.
    test_client = TestClient(app)

    yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_task_crud_operations(client):
    created = client.post(
        "/tasks",
        json={
            "title": "Write tests",
            "description": "Testing with pytest",
        },
    )

    assert created.status_code == 201

    task_id = created.json()["id"]

    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert any(task["id"] == task_id for task in listed.json())

    updated = client.patch(
        f"/tasks/{task_id}",
        json={"completed": True},
    )

    assert updated.status_code == 200
    assert updated.json()["completed"] is True

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 204

    missing = client.get(f"/tasks/{task_id}")
    assert missing.status_code == 404


def test_metrics_endpoint(client):
    client.get("/health")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert "http_requests" in response.text
