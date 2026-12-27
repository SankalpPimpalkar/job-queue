from sqlmodel import SQLModel, Field, Column, JSON
from datetime import datetime, timezone
from typing import Any
from enum import Enum

class Status(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"

class JobBase(SQLModel):
    client_id: str = Field(index=True)
    payload: dict[str, Any] = Field(sa_column=Column(JSON, nullable=False))

class Job(JobBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    status: Status = Field(default=Status.QUEUED)
    attempts: int = Field(default=0)
    next_run_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class JobCreate(JobBase):
    pass