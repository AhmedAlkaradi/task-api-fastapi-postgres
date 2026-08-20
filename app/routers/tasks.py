from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=list[TaskOut])
def list_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Task]:
    """Return all non-deleted tasks owned by the authenticated user."""
    return (
        db.query(Task)
        .filter(Task.owner_id == current_user.id, Task.is_deleted.is_(False))
        .all()
    )


@router.post("/", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    body: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """Create a task for the authenticated user."""
    task = Task(**body.model_dump(), owner_id=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """Return a single task by ID.

    Returns 404 if the task does not exist or belongs to another user.
    """
    task = _get_owned_task(task_id, current_user.id, db)
    return task


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    body: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """Update title, description, or status of an owned task."""
    task = _get_owned_task(task_id, current_user.id, db)
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """Soft-delete an owned task (sets is_deleted=True, records deleted_at)."""
    from datetime import datetime, timezone

    task = _get_owned_task(task_id, current_user.id, db)
    task.is_deleted = True
    task.deleted_at = datetime.now(timezone.utc)
    db.commit()


def _get_owned_task(task_id: int, user_id: int, db: Session) -> Task:
    """Fetch a non-deleted task that belongs to *user_id*.

    Raises HTTP 404 if absent or owned by another user.
    """
    task = (
        db.query(Task)
        .filter(
            Task.id == task_id,
            Task.owner_id == user_id,
            Task.is_deleted.is_(False),
        )
        .first()
    )
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task not found")
    return task
