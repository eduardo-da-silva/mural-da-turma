import pytest
from fastapi.testclient import TestClient

from app.db import make_engine
from app.main import create_app


@pytest.fixture
def client():
    engine = make_engine("sqlite://")
    with TestClient(create_app(engine)) as c:
        yield c
