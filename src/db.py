from sqlmodel import SQLModel, create_engine, Session
from fastapi import Depends
from typing import Annotated
from src.settings import settings

connect_args = {"check_same_thread": False}
engine = create_engine(url=settings.DB_URL, connect_args=connect_args)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]