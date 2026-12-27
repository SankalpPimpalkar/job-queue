from sqlmodel import select, func, col
from src.db import SessionDep, Session, engine
from src.models import Job, Status
from typing import List
from datetime import datetime, timezone, timedelta


def create_job_service(job: Job, session: SessionDep) -> Job:
    session.add(job)
    session.commit()
    session.refresh(job)
    return job.id

def get_job_service(job_id: int, session: SessionDep) -> Job:
    q = select(Job).where(Job.id == job_id)
    job = session.exec(q).first()
    return job

def get_jobs(client_id: str, session: SessionDep) -> List[Job]:
    statement = select(Job).where(
        Job.client_id == client_id, 
        Job.created_at >= (datetime.now(timezone.utc) - timedelta(minutes=1))
    )
    return session.exec(statement).all()

def get_next_job(session: Session) -> Job | None:
    busy_clients = (
        select(Job.client_id)
        .where(Job.status == Status.RUNNING)
        .group_by(Job.client_id)
        .having(func.count() >= 2)
    )
    statement = (
        select(Job)
        .where(
            Job.status == Status.QUEUED,
            Job.next_run_at <= datetime.now(timezone.utc),
            col(Job.client_id).not_in(busy_clients),
        )
        .order_by(Job.created_at)
        .limit(1)
    )
    return session.exec(statement).first()


def claim_next_job() -> str | None:
    with Session(engine) as session:
        job = get_next_job(session)
        if job is None:
            return None
        job.status = Status.RUNNING
        job.attempts += 1
        session.add(job)
        session.commit()
        return job.id


def mark_job(job_id: int, success: bool) -> str:
    with Session(engine) as session:
        statement = select(Job).where(Job.id == job_id)
        job = session.exec(statement).first()
        if success:
            job.status = Status.DONE
        elif job.attempts < 4:
            job.status = Status.QUEUED
            job.next_run_at = datetime.now(timezone.utc) + timedelta(seconds=job.attempts)
        else:
            job.status = Status.FAILED
        session.add(job)
        session.commit()
        return job.id


def reset_running_jobs() -> int:
    with Session(engine) as session:
        statement = select(Job).where(Job.status == Status.RUNNING)
        jobs = session.exec(statement).all()
        for job in jobs:
            job.status = Status.QUEUED
            session.add(job)
        session.commit()
        return len(jobs)
