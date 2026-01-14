import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from contextlib import contextmanager

load_dotenv()

CONNECTION_URL = os.getenv("CONNECTION_URL")

engine = create_engine(
    CONNECTION_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    from .models.user_sourcemodel import Base
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")


@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session():
    return SessionLocal()
