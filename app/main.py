from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.logger import logger
from app.routers.crud import router

app = FastAPI(title="TaskFlow API", version="1.0.0")
app.include_router(router)
logger.info("Приложение TaskFlow API успешно инициализировано")


@app.get("/health")
def health(db: Session = Depends(get_db)):
    logger.debug("Проверка состояния сервиса /health")
    try:
        db.execute(text("SELECT 1"))
        logger.info("Проверка БД в /health прошла успешно")
        return {"status": "ok"}
    except Exception as exc:
        logger.critical("Критическая ошибка: база данных недоступна: %s", exc)
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
