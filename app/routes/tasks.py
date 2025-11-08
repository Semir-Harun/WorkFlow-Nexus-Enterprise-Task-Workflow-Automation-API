from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.schemas.task import TaskCreate, TaskOut
from app.core.database import get_db
from app.models.task import Task, TaskStatus
from app.schemas.common import PaginatedResponse
from app.schemas.task import TaskOut
from app.models.user import User
from app.core.dependencies import get_current_user
from app.services import automation as automation_service
from app.models.automation import TriggerEvent

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    assigned = payload.assigned_to if payload.assigned_to is not None else current_user.id
    task = Task(title=payload.title, status=payload.status, assigned_to=assigned, project_id=payload.project_id)
    db.add(task)
    db.commit()
    db.refresh(task)
    # Trigger automation rules for task.created
    try:
        automation_service.trigger_event(db, TriggerEvent.TASK_CREATED, task.id, project_id=task.project_id)
    except Exception:
        # don't break task creation if automation fails; log and continue
        pass
    # metrics counter (optional)
    try:  # pragma: no cover - defensive
        from app.core.metrics import TASK_CREATED_TOTAL
        TASK_CREATED_TOTAL.inc()
    except Exception:
        pass
    return task


@router.get("/", response_model=PaginatedResponse[TaskOut])
def list_tasks(
    db: Session = Depends(get_db),
    status: Optional[TaskStatus] = Query(None),
    assigned_to: Optional[int] = Query(None, ge=1),
    project_id: Optional[int] = Query(None, ge=1),
    skip: int = 0,
    limit: int = Query(100, le=1000),
):
    query = db.query(Task)
    if status:
        query = query.filter(Task.status == status)
    if assigned_to:
        query = query.filter(Task.assigned_to == assigned_to)
    if project_id:
        query = query.filter(Task.project_id == project_id)
    total = query.count()
    tasks = query.offset(skip).limit(limit).all()
    return PaginatedResponse(total=total, skip=skip, limit=limit, items=tasks)
