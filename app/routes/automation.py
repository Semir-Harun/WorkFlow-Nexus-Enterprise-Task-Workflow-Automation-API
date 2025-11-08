from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.core.database import get_db
from app.services.automation import create_rule
from app.models.automation import AutomationRule, TriggerEvent, ActionType
from app.core.dependencies import require_role
from app.models.user import RoleEnum, User

router = APIRouter(prefix="/automation", tags=["automation"])


class AutomationCreatePayload(BaseModel):
    name: str
    trigger_event: TriggerEvent
    action_type: ActionType
    target: Optional[str] = None
    project_id: Optional[int] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_automation(payload: AutomationCreatePayload, db: Session = Depends(get_db), _=Depends(require_role(RoleEnum.MANAGER))):
    rule = create_rule(db, payload.name, payload.trigger_event, payload.action_type, target=payload.target, project_id=payload.project_id)
    return {"id": rule.id}


@router.get("/", response_model=List[dict])
def list_automation(db: Session = Depends(get_db)):
    rules = db.query(AutomationRule).all()
    return [{"id": r.id, "name": r.name, "trigger_event": r.trigger_event.value, "action_type": r.action_type.value, "target": r.target, "project_id": r.project_id} for r in rules]
