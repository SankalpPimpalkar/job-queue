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

def test_job_claim_limit(engine):
    with Session(engine) as session:
        for i in range(3):
            session.add(Job(client_id="test", payload={"index": i}))
        session.commit()

    j1 = service.claim_next_job()
    j2 = service.claim_next_job()
    j3 = service.claim_next_job()

    assert j1 is not None
    assert j2 is not None
    assert j1 != j2
    assert j3 is None

    service.mark_job(j1, success=True)
    j3 = service.claim_next_job()
    assert j3 is not None
    assert j3 not in {j1, j2}