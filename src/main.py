from contextlib import asynccontextmanager
from src.service import (
    create_job_service,
    get_job_service,
    get_jobs,
    reset_running_jobs,
)
from src.models import Job, JobCreate
from src.worker import queue_worker
from src.db import init_db, SessionDep
from fastapi import FastAPI, HTTPException
import asyncio
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing database...")
    init_db()
    reset_running_jobs()
    worker = asyncio.create_task(queue_worker())
    yield
    worker.cancel()
    print("Worker Cleaning up...")
    print("DB Cleaning Up...")


app = FastAPI(lifespan=lifespan)


@app.post("/jobs")
def create_job(job: JobCreate, session: SessionDep):
    new_job = Job.model_validate(job)
    existing_jobs = get_jobs(client_id=job.client_id, session=session)
    if len(existing_jobs) >= 10:
        raise HTTPException(
            status_code=429,
            detail="Your quota of creating jobs has been exceeded. Try again later",
        )
    return create_job_service(job=new_job, session=session)


@app.get("/jobs/{job_id}")
def get_job(job_id: int, session: SessionDep):
    job = get_job_service(job_id=job_id, session=session)
    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not Found"
        )
    return job


def dev():
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)


def start():
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000)
