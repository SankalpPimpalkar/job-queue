from contextlib import asynccontextmanager
from src.db import init_db
from fastapi import FastAPI
import uvicorn

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing database...")
    init_db()
    yield
    print("Cleaning Up...")

app = FastAPI(lifespan=lifespan)

@app.post("/jobs")
def create_job():
    pass

@app.get("/jobs/{job_id}")
def get_job():
    pass


def dev():
    uvicorn.run(
        "src.main:app", 
        host="127.0.0.1",
        port=8000, 
        reload=True
    )

def start():
    uvicorn.run(
        "src.main:app", 
        host="0.0.0.0",
        port=8000
    )