from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.logger import logger

router = APIRouter(prefix="/v1")


def commit_or_409(db: Session):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        logger.error("Ошибка целостности данных при сохранении в БД: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нарушение уникальности или ссылочной целостности данных",
        ) from exc


def get_or_404(db: Session, model, item_id: int):
    obj = db.get(model, item_id)
    if not obj:
        logger.warning("Запись %s с id=%s не найдена", model.__name__, item_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Запись не найдена")
    logger.debug("Получена запись %s с id=%s", model.__name__, item_id)
    return obj


# --- USERS ---
@router.get("/users", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.scalars(select(models.User)).all()


@router.get("/users/{item_id}", response_model=schemas.UserOut)
def get_user(item_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, models.User, item_id)


@router.post("/users", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    obj = models.User(**payload.model_dump())
    db.add(obj)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.patch("/users/{item_id}", response_model=schemas.UserOut)
def update_user(item_id: int, payload: schemas.UserUpdate, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.User, item_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.delete("/users/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(item_id: int, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.User, item_id)
    db.delete(obj)
    commit_or_409(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- PROJECTS ---
@router.get("/projects", response_model=list[schemas.ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    return db.scalars(select(models.Project)).all()


@router.get("/projects/{item_id}", response_model=schemas.ProjectOut)
def get_project(item_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, models.Project, item_id)


@router.post("/projects", response_model=schemas.ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(payload: schemas.ProjectCreate, db: Session = Depends(get_db)):
    obj = models.Project(**payload.model_dump())
    db.add(obj)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.patch("/projects/{item_id}", response_model=schemas.ProjectOut)
def update_project(item_id: int, payload: schemas.ProjectUpdate, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Project, item_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.delete("/projects/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(item_id: int, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Project, item_id)
    db.delete(obj)
    commit_or_409(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- LABELS ---
@router.get("/labels", response_model=list[schemas.LabelOut])
def list_labels(db: Session = Depends(get_db)):
    return db.scalars(select(models.Label)).all()


@router.get("/labels/{item_id}", response_model=schemas.LabelOut)
def get_label(item_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, models.Label, item_id)


@router.post("/labels", response_model=schemas.LabelOut, status_code=status.HTTP_201_CREATED)
def create_label(payload: schemas.LabelCreate, db: Session = Depends(get_db)):
    obj = models.Label(**payload.model_dump())
    db.add(obj)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.patch("/labels/{item_id}", response_model=schemas.LabelOut)
def update_label(item_id: int, payload: schemas.LabelUpdate, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Label, item_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.delete("/labels/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_label(item_id: int, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Label, item_id)
    db.delete(obj)
    commit_or_409(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- TASKS ---
@router.get("/tasks", response_model=list[schemas.TaskOut])
def list_tasks(
    project_id: int | None = None,
    status: schemas.StatusType | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(models.Task)
    if project_id is not None:
        stmt = stmt.where(models.Task.project_id == project_id)
    if status is not None:
        stmt = stmt.where(models.Task.status == status)
    return db.scalars(stmt).all()


@router.get("/tasks/{item_id}", response_model=schemas.TaskOut)
def get_task(item_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, models.Task, item_id)


@router.post("/tasks", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: schemas.TaskCreate, db: Session = Depends(get_db)):
    obj = models.Task(**payload.model_dump())
    db.add(obj)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.patch("/tasks/{item_id}", response_model=schemas.TaskOut)
def update_task(item_id: int, payload: schemas.TaskUpdate, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Task, item_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.delete("/tasks/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(item_id: int, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Task, item_id)
    db.delete(obj)
    commit_or_409(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- COMMENTS ---
@router.get("/comments", response_model=list[schemas.CommentOut])
def list_comments(task_id: int | None = None, db: Session = Depends(get_db)):
    stmt = select(models.Comment)
    if task_id is not None:
        stmt = stmt.where(models.Comment.task_id == task_id)
    return db.scalars(stmt).all()


@router.get("/comments/{item_id}", response_model=schemas.CommentOut)
def get_comment(item_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, models.Comment, item_id)


@router.post("/comments", response_model=schemas.CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(payload: schemas.CommentCreate, db: Session = Depends(get_db)):
    obj = models.Comment(**payload.model_dump())
    db.add(obj)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.patch("/comments/{item_id}", response_model=schemas.CommentOut)
def update_comment(item_id: int, payload: schemas.CommentUpdate, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Comment, item_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    commit_or_409(db)
    db.refresh(obj)
    return obj


@router.delete("/comments/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(item_id: int, db: Session = Depends(get_db)):
    obj = get_or_404(db, models.Comment, item_id)
    db.delete(obj)
    commit_or_409(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
