from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Connection string to our MySQL database.
DATABASE_URL = "mysql+pymysql://kuku_user:kuku_pass@localhost/kuku_cli_db"

# Engine: main object used by SQLAlchemy to talk to the database.
engine = create_engine(DATABASE_URL)

# SessionLocal: factory for creating new database sessions.
SessionLocal = sessionmaker(bind=engine)

# Base: parent class for all our ORM models.
Base = declarative_base()
