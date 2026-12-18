import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.config import settings
from fastapi.testclient import TestClient


engine_test = create_engine(settings.test_database_url, echo=False)

SessionLocalTest = sessionmaker(bind=engine_test)

def override_get_db():
    db = SessionLocalTest()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine_test)
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine_test)
