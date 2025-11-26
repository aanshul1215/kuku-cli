# init_db.py
from app.db.connection import engine, Base
from app.domain import orm  # noqa: F401  (just to register models)

print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Done.")