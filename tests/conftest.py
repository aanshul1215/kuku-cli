import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, clear_mappers

from app.db.connections import Base
from app.domain.orm import User, Security
from app.services.auth import AuthService


@pytest.fixture(scope="session")
def test_engine():
    """
    Create an in-memory SQLite engine for testing.
    """
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture(scope="session")
def TestSession(test_engine):
    """
    Create a SQLAlchemy session factory bound to the test engine.
    """
    Session = sessionmaker(bind=test_engine)
    return Session


@pytest.fixture(autouse=True)
def setup_db(TestSession):
    """
    Run before every test:
    - create a clean session
    - seed admin + 3 securities
    - replace SessionLocal globally
    - clean up after test

    This makes all services operate on the SQLite test DB instead of MySQL.
    """
    # monkeypatch global SessionLocal for all services
    from app.db import connections as connection_module
    connection_module.SessionLocal = TestSession

    # create session
    session = TestSession()

    # Seed admin
    admin = User(
        first_name="Admin",
        last_name="User",
        username="admin",
        password="admin123",
        balance=100000.0,
        is_admin=True,
    )
    session.add(admin)

    # Seed securities
    session.add_all([
        Security(ticker="AAPL", issuer="Apple", price=150.0),
        Security(ticker="MSFT", issuer="Microsoft", price=300.0),
        Security(ticker="TSLA", issuer="Tesla", price=200.0),
    ])

    session.commit()

    yield  # ← run the test here

    # teardown after test: wipe all tables
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(table.delete())
    session.commit()
    session.close()