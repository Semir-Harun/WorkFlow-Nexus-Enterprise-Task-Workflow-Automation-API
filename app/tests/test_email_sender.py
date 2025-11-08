import os
import types
from app.utils.email_sender import send_email_notification


def test_email_retry_and_html(monkeypatch):
    # Enable real sending path (but using a fake SMTP)
    monkeypatch.setenv("ENABLE_EMAIL", "true")
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_USER", "user@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "secret")
    monkeypatch.setenv("SMTP_FROM", "noreply@example.com")

    attempts = {"count": 0}
    last_msg = {"msg": None}

    class FakeSMTP:
        def __init__(self, host, port):
            assert host == "smtp.example.com"
            assert int(port) == 587
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, exc_tb):
            return False
        def starttls(self):
            pass
        def login(self, user, password):
            assert user == "user@example.com"
            assert password == "secret"
        def send_message(self, msg):
            attempts["count"] += 1
            # Fail first two attempts to exercise retry, succeed on third
            if attempts["count"] < 3:
                raise RuntimeError("temporary failure")
            last_msg["msg"] = msg

    monkeypatch.setenv("PYTHONPATH", ".")

    # Patch smtplib.SMTP with our fake
    import smtplib
    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)

    # Call sender with small backoff to keep tests fast
    send_email_notification(
        to="alice@example.com",
        subject="Hello",
        body="Plain text body",
        html_body="<p><strong>HTML</strong> body</p>",
        retries=3,
        base_delay=0.01,
    )

    # Confirm three attempts occurred and we captured the last message
    assert attempts["count"] == 3
    assert last_msg["msg"] is not None
    # Validate that HTML alternative is present
    msg = last_msg["msg"]
    assert msg.get_content_type() == "multipart/alternative"
    # Extract parts
    parts = [p for p in msg.walk() if p.get_content_maintype() == "text"]
    # Expect both plain and html
    content_types = sorted({p.get_content_type() for p in parts})
    assert content_types == ["text/html", "text/plain"]
