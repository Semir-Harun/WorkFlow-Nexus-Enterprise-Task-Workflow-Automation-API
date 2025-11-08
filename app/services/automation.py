from sqlalchemy.orm import Session
from typing import List
from app.models.automation import AutomationRule, TriggerEvent, ActionType
from app.worker import send_email_notification, post_slack_notification


def create_rule(db: Session, name: str, trigger_event: TriggerEvent, action_type: ActionType, target: str = None, project_id: int = None) -> AutomationRule:
    rule = AutomationRule(name=name, trigger_event=trigger_event, action_type=action_type, target=target, project_id=project_id)
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


def get_rules_for_event(db: Session, trigger_event: TriggerEvent, project_id: int = None) -> List[AutomationRule]:
    query = db.query(AutomationRule).filter(AutomationRule.trigger_event == trigger_event)
    if project_id is not None:
        query = query.filter((AutomationRule.project_id == None) | (AutomationRule.project_id == project_id))
    return query.all()


def trigger_event(db: Session, trigger_event: TriggerEvent, obj_id: int, project_id: int = None):
    """Find matching rules and enqueue corresponding actions."""
    rules = get_rules_for_event(db, trigger_event, project_id=project_id)
    for r in rules:
        if r.action_type == ActionType.EMAIL:
            send_email_notification.delay(obj_id, r.target)
        elif r.action_type == ActionType.SLACK:
            post_slack_notification.delay(obj_id, r.target)
