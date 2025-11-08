from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.schemas.project import ProjectCreate, ProjectOut
from app.core.database import get_db
from app.models.project import Project
from app.models.user import User
from app.core.dependencies import get_current_user
from app.schemas.common import PaginatedResponse
from app.schemas.project import ProjectOut

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = Project(name=payload.name, description=payload.description, owner_id=current_user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    try:  # pragma: no cover - defensive
        from app.core.metrics import PROJECT_CREATED_TOTAL
        PROJECT_CREATED_TOTAL.inc()
    except Exception:
        pass
    return project


@router.get("/", response_model=PaginatedResponse[ProjectOut])
def list_projects(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = Query(100, le=1000),
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    query = db.query(Project).filter(Project.owner_id == current_user.id)
    if search:
        # basic case-insensitive containment filter
        like = f"%{search.lower()}%"
        query = query.filter(Project.name.ilike(like))
    total = query.count()
    projects = query.offset(skip).limit(limit).all()
    return PaginatedResponse(total=total, skip=skip, limit=limit, items=projects)
