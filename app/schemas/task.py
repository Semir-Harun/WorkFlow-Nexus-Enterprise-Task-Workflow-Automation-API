from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    title: str
    status: Optional[TaskStatus] = TaskStatus.TODO
    assigned_to: Optional[int] = None
    project_id: int


class TaskOut(TaskCreate):
    id: int
    created_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)
