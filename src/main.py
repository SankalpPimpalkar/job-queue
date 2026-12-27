from contextlib import asynccontextmanager
from src.service import create_job_service, get_job_service
from src.models import Job, JobCreate
from src.worker import queue_worker
from src.db import init_db, SessionDep
from fastapi import FastAPI
import asyncio
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing database...")
    init_db()
    worker = asyncio.create_task(queue_worker())
    yield
    worker.cancel()
    print("Worker Cleaning up...")
    print("DB Cleaning Up...")


app = FastAPI(lifespan=lifespan)


@app.post("/jobs")
def create_job(job: JobCreate, session: SessionDep):
    new_job = Job.model_validate(job)
    return create_job_service(job=new_job, session=session)


@app.get("/jobs/{job_id}")
def get_job(job_id: int, session: SessionDep):
    return get_job_service(job_id=job_id, session=session)


def dev():
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)


def start():
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000)
