import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.main import app, get_db
from src.audit.database import Base

@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_analyze_endpoint(client):
    response = client.post("/analyze", json={
        "call_id": "TEST001",
        "transcript": "Your loan has guaranteed approval."
    })

    assert response.status_code == 200
    assert response.json()["compliance"]["is_compliant"] is False
    assert response.json()["risk"]["risk_score"] == 50

def test_duplicate_call_rejected(client):
    payload = {
        "call_id": "TEST002",
        "transcript": "Your loan has guaranteed approval."
    }

    first = client.post("/analyze", json=payload)
    second = client.post("/analyze", json=payload)

    assert first.status_code == 200
    assert second.status_code == 409

def test_audit_endpoint(client):
    client.post("/analyze", json={
        "call_id": "TEST003",
        "transcript": "Your application will be reviewed."
    })

    response = client.get("/audit")

    assert response.status_code == 200
    assert len(response.json()["records"]) == 1
    assert response.json()["records"][0]["call_id"] == "TEST003"