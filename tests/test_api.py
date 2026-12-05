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
    data = response.json()
    assert "total_count" in data
    assert "records" in data
    assert data["total_count"] == 1
    assert len(data["records"]) == 1
    assert data["records"][0]["call_id"] == "TEST003"

def test_audit_by_call_id_found(client):
    client.post("/analyze", json={
        "call_id": "TESTCID001",
        "transcript": "Your loan is guaranteed."
    })
    response = client.get("/audit/TESTCID001")
    assert response.status_code == 200
    data = response.json()
    assert data["call_id"] == "TESTCID001"
    assert "audit_id" in data
    assert "violations" in data
    assert "risk" in data
    assert "compliance" in data

def test_audit_by_call_id_not_found(client):
    response = client.get("/audit/NONEXISTENT")
    assert response.status_code == 404

def test_metrics_endpoint(client):
    client.post("/analyze", json={
        "call_id": "METTEST001",
        "transcript": "Your loan has guaranteed approval."
    })
    client.post("/analyze", json={
        "call_id": "METTEST002",
        "transcript": "Your application will be reviewed."
    })
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert data["total_calls"] == 2
    assert data["compliant_calls"] + data["non_compliant_calls"] == 2
    assert isinstance(data["average_risk_score"], float)
    assert isinstance(data["risk_distribution"], dict)
    assert data["critical_violations"] >= 0

def test_audit_pagination(client):
    for i in range(5):
        client.post("/analyze", json={
            "call_id": f"PAGTEST{i:03d}",
            "transcript": "Your application will be reviewed."
        })
    page1 = client.get("/audit?limit=3&offset=0")
    assert page1.status_code == 200
    data1 = page1.json()
    assert len(data1["records"]) == 3
    assert data1["total_count"] == 5

    page2 = client.get("/audit?limit=3&offset=3")
    assert page2.status_code == 200
    data2 = page2.json()
    assert len(data2["records"]) == 2

def test_transcript_stored_in_audit(client):
    transcript = "Your loan has guaranteed approval."
    client.post("/analyze", json={
        "call_id": "TRANSCTEST001",
        "transcript": transcript
    })
    response = client.get("/audit/TRANSCTEST001")
    assert response.status_code == 200
    assert response.json()["transcript"] == transcript
