import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool
from src.db import get_session
from src.main import app

@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)

    def test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    yield TestClient(app) 
    app.dependency_overrides.clear()

def test_rate_limit(client):
    body_a = {"client_id": "a", "payload": {}}
    body_b = {"client_id": "b", "payload": {}}
    
    for _ in range(10):
        res = client.post("/jobs", json=body_a)
        assert res.status_code == 200

    res = client.post("/jobs", json=body_a)
    assert res.status_code == 429

    res = client.post("/jobs", json=body_b)
    assert res.status_code == 200