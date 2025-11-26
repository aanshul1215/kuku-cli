from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.db.connections import engine

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session():
    """Return a new SQLAlchemy session."""
    return SessionLocal()
