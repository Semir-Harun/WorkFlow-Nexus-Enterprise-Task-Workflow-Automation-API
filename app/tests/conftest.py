import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app

import importlib

# ensure models are imported so they are registered on Base.metadata
importlib.import_module("app.models.user")
importlib.import_module("app.models.project")
importlib.import_module("app.models.task")
importlib.import_module("app.models.automation")


TEST_DATABASE_URL = "sqlite:///:memory:"


engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def create_test_db():
    # create tables
    print("[test setup] Base.metadata.tables before create_all:", list(Base.metadata.tables.keys()))
    Base.metadata.create_all(bind=engine)
    print("[test setup] Base.metadata.tables after create_all:", list(Base.metadata.tables.keys()))
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client():
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
