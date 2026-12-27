import pytest
from sqlmodel import SQLModel, Session, create_engine
from datetime import datetime, timezone
from sqlmodel.pool import StaticPool
from src import service
from src.models import Job


@pytest.fixture
def engine(monkeypatch):
    engine = create_engine(
        url="sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    monkeypatch.setattr(service, "engine", engine)
    return engine

def test_job_seperate_client_claim(engine):
    with Session(engine) as session:
        session.add(Job(client_id="test1", payload={}))
        session.add(Job(client_id="test2", payload={}))
        session.add(Job(client_id="test3", payload={}))
        session.commit()

    claimed_ids = []
    for _ in range(3):
        claimed_ids.append(service.claim_next_job())

    assert len(set(claimed_ids)) == 3
    assert all(job_id is not None for job_id in claimed_ids)
