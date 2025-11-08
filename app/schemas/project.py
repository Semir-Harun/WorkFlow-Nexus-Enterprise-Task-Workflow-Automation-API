from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectOut(ProjectCreate):
    id: int
    owner_id: int
    created_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)
