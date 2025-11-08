import os
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.core.logging import logger


def _build_message(sender: str, to: str, subject: str, text_body: str, html_body: Optional[str] = None):
    if html_body:
        msg = MIMEMultipart("alternative")
        msg.attach(MIMEText(text_body, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))
    else:
        msg = MIMEText(text_body, "plain", "utf-8")
    msg["From"] = sender
    msg["To"] = to
    msg["Subject"] = subject
    return msg


def send_email_notification(to: str, subject: str, body: str, html_body: Optional[str] = None, retries: int = 3, base_delay: float = 0.75) -> None:
    """Send an email (text + optional HTML) with simple exponential backoff retries.

    Falls back to simulation when disabled or misconfigured.
    """
    enable = os.getenv("ENABLE_EMAIL", "false").lower() == "true"
    host = os.getenv("SMTP_HOST")
    port = os.getenv("SMTP_PORT")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM", user)

    if not enable:
        logger.info(f"[email simulated] To: {to} | Subject: {subject} | Body: {body[:120]}...")
        return

    if not all([host, port, user, password, sender]):
        logger.warning("Email sending enabled but SMTP configuration incomplete; falling back to simulation.")
        logger.info(f"[email simulated] To: {to} | Subject: {subject}")
        return

    attempt = 0
    while attempt < retries:
        try:
            msg = _build_message(sender, to, subject, body, html_body)
            with smtplib.SMTP(host, int(port)) as server:
                server.starttls()
                server.login(user, password)
                server.send_message(msg)
            logger.info(f"[email sent] To: {to} Subject: {subject} (attempt {attempt+1})")
            return
        except Exception as e:
            attempt += 1
            if attempt >= retries:
                logger.error(f"Email send failed after {attempt} attempts: {e}")
                logger.info(f"[email fallback simulated] To: {to} | Subject: {subject}")
                return
            sleep_for = base_delay * (2 ** (attempt - 1))
            logger.warning(f"Email send attempt {attempt} failed: {e} | retrying in {sleep_for:.2f}s")
            time.sleep(min(sleep_for, 5.0))
