from sqlmodel import select
from src.db import SessionDep
from src.settings import settings
from src.models import Job
from typing import List


def create_job_service(job: Job, session: SessionDep) -> Job:
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


def get_job_service(job_id: str, session: SessionDep) -> Job:
    q = select(Job).where(Job.id == job_id)
    job = session.exec(q).first()
    return job
