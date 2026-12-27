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


def test_job_retry_mechanism(engine):
    with Session(engine) as session:
        session.add(Job(client_id="test", payload={}))
        session.commit()

    runs = 0
    while job_id := service.claim_next_job():
        runs += 1
        service.mark_job(job_id, success=False)
        with Session(engine) as session:
            job = session.get(Job, job_id)
            job.next_run_at = datetime.now(timezone.utc)
            session.add(job)
            session.commit()
    assert runs == 4