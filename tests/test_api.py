import logging

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.logger import logger
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_health_and_logging_levels(caplog):
    with caplog.at_level(logging.DEBUG, logger="taskflow"):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

        logger.debug("Тест уровня DEBUG")
        logger.info("Тест уровня INFO")
        logger.warning("Тест уровня WARNING")
        logger.error("Тест уровня ERROR")
        logger.critical("Тест уровня CRITICAL")

    levels = {record.levelname for record in caplog.records}
    assert {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}.issubset(levels)


def test_create_and_get_user():
    res = client.post(
        "/v1/users",
        json={"email": "test@example.com", "display_name": "Sabina", "role": "admin"},
    )
    assert res.status_code == 201
    user_id = res.json()["id"]

    get_res = client.get(f"/v1/users/{user_id}")
    assert get_res.status_code == 200
    assert get_res.json()["email"] == "test@example.com"


def test_not_found_returns_404():
    res = client.get("/v1/projects/99999")
    assert res.status_code == 404
