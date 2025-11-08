from celery import Celery
from app.core.config import Settings
from app.core.logging import logger
from app.core.database import SessionLocal
from app.models.task import Task
import httpx
from app.utils.email_sender import send_email_notification as smtp_send
import os

settings = Settings()

# Celery broker configuration
celery_app = Celery("workflow_nexus", broker=settings.REDIS_URL)


@celery_app.task(name="send_email_notification")
def send_email_notification(task_id: int, target: str | None = None):
	"""Fetch a task and simulate sending an email notification."""
	db = SessionLocal()
	try:
		task = db.query(Task).filter(Task.id == task_id).first()
		if not task:
			logger.warning(f"Task {task_id} not found for email notification")
			return
		# Build subject and body
		subject = f"Task update: #{task.id} - {task.title}"
		body = f"Task #{task.id}: {task.title}\nStatus: {task.status.value}\nProject ID: {task.project_id}"
		html_body = (
			f"<h3>Task Update</h3>"
			f"<p><strong>ID:</strong> {task.id}<br>"
			f"<strong>Title:</strong> {task.title}<br>"
			f"<strong>Status:</strong> {task.status.value}<br>"
			f"<strong>Project:</strong> {task.project_id}</p>"
		)
		recipient = target or os.getenv("SMTP_TO_DEFAULT", "assignee@example.com")
		# Use utility which respects ENABLE_EMAIL and SMTP_*, with HTML + retry
		smtp_send(recipient, subject, body, html_body=html_body)
	finally:
		db.close()


@celery_app.task(name="post_slack_notification")
def post_slack_notification(task_id: int, webhook_url: str | None = None):
	"""Post a simple Slack message via incoming webhook (if provided)."""
	db = SessionLocal()
	try:
		task = db.query(Task).filter(Task.id == task_id).first()
		if not task:
			logger.warning(f"Task {task_id} not found for slack notification")
			return
		message = {"text": f"Task update: #{task.id} - {task.title} (status: {task.status.value})"}
		enabled = os.getenv("ENABLE_SLACK", "false").lower() == "true"
		webhook = webhook_url or os.getenv("SLACK_DEFAULT_WEBHOOK")
		if enabled and webhook:
			try:
				resp = httpx.post(webhook, json=message, timeout=5)
				if resp.status_code >= 300:
					logger.warning(f"Slack webhook responded with {resp.status_code}: {resp.text}")
				else:
					logger.info(f"[worker] Posted Slack notification for task {task.id}")
			except Exception as e:
				logger.error(f"Slack post failed: {e}")
		else:
			logger.info(f"[worker] Slack notification skipped (no webhook). Message would be: {message['text']}")
	finally:
		db.close()
