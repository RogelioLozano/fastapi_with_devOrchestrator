"""Pytest configuration and fixtures."""
import pytest
import os
import pathlib
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.main import create_app
from app.database import get_db, init_db


@pytest.fixture
def db_engine():
    """Create a temporary file-based test database in assets folder."""
    # Create assets folder if it doesn't exist
    assets_dir = pathlib.Path(__file__).parent.parent / "assets"
    assets_dir.mkdir(exist_ok=True)
    
    # Create a database file in assets folder
    db_path = assets_dir / "test_db.sqlite"

    # Create engine bound to the assets database file
    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
    )

    # Initialize tables in test engine
    init_db(engine)

    yield engine

    # Cleanup
    engine.dispose()


@pytest.fixture
def db_session(db_engine):
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = SessionLocal()

    yield session

    session.close()


@pytest.fixture
def app(db_engine):
    """Create a test application."""
    app = create_app()

    # Create a session factory bound to test engine
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    def override_get_db() -> Generator[Session, None, None]:
        session = SessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    return app


@pytest.fixture
def client(app):
    """Create a test client."""
    return TestClient(app)
