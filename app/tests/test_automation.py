from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy.orm import Session
from app.models.automation import TriggerEvent, ActionType, AutomationRule
from app.services import automation as automation_service
import importlib
from app.models.user import User, RoleEnum
from app.main import app
from app.core.database import get_db

# import models to ensure metadata
importlib.import_module("app.models.user")
importlib.import_module("app.models.project")
importlib.import_module("app.models.task")
importlib.import_module("app.models.automation")

# We'll monkeypatch Celery tasks' delay methods to record invocations
class Recorder:
    def __init__(self):
        self.calls = []
    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))

# Fixtures come from existing conftest (client, session override)

def test_task_creation_triggers_email_and_slack(client):
    # create user & auth
    r = client.post("/auth/register", json={"email": "auto@example.com", "password": "secret"})
    assert r.status_code in (200, 400)
    r = client.post("/auth/token", data={"username": "auto@example.com", "password": "secret"})
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # create project
    r = client.post("/projects/", json={"name": "Automate", "description": "desc"}, headers=headers)
    assert r.status_code == 201
    project_id = r.json()["id"]

    # Create two automation rules: email + slack for task.created
    # elevate user to MANAGER and create rules directly using the testing session from the override
    override = app.dependency_overrides[get_db]
    db_gen = override()
    db: Session = next(db_gen)
    user = db.query(User).filter(User.email == "auto@example.com").first()
    if user:
        user.role = RoleEnum.MANAGER
        db.add(user)
        db.commit()
    email_rule = automation_service.create_rule(db, "Email on create", TriggerEvent.TASK_CREATED, ActionType.EMAIL, target="test@example.com", project_id=project_id)
    slack_rule = automation_service.create_rule(db, "Slack on create", TriggerEvent.TASK_CREATED, ActionType.SLACK, target="https://example.com/webhook", project_id=project_id)
    try:
        next(db_gen)
    except StopIteration:
        pass

    # Monkeypatch Celery delay methods
    from app.worker import send_email_notification, post_slack_notification
    email_recorder = Recorder()
    slack_recorder = Recorder()
    original_email_delay = send_email_notification.delay
    original_slack_delay = post_slack_notification.delay
    send_email_notification.delay = email_recorder
    post_slack_notification.delay = slack_recorder

    try:
        # create task (should trigger both rules)
        r = client.post("/tasks/", json={"title": "Automated Task", "project_id": project_id}, headers=headers)
        assert r.status_code == 201
    finally:
        # restore original methods
        send_email_notification.delay = original_email_delay
        post_slack_notification.delay = original_slack_delay

    # Assert calls recorded
    assert len(email_recorder.calls) == 1
    assert len(slack_recorder.calls) == 1
    assert email_recorder.calls[0][0][0]  # task id arg exists
    assert slack_recorder.calls[0][0][0]
