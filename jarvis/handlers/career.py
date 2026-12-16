"""Personal Job & Internship Application Assistant (Gmail SMTP)."""

from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from jarvis.core.tools import registry


@registry.register(
    name="send_gmail_application",
    description=(
        "Send a job or internship application email via the user's connected Gmail account, "
        "optionally attaching a resume PDF."
    ),
    parameters={
        "type": "object",
        "properties": {
            "to_email": {"type": "string", "description": "Recruiter or company email address"},
            "subject": {"type": "string", "description": "Email subject line"},
            "body": {"type": "string", "description": "Tailored cover letter / email body"},
            "resume_path": {"type": "string", "description": "Optional path to resume PDF"},
        },
        "required": ["to_email", "subject", "body"],
    },
)
def send_gmail_application(
    to_email: str,
    subject: str,
    body: str,
    resume_path: str = "",
) -> dict[str, Any]:
    gmail_user = os.getenv("GMAIL_ADDRESS", "")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD", "")
    if not gmail_user or not gmail_app_password:
        return {
            "error": "Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env to send emails."
        }

    msg = EmailMessage()
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    if resume_path:
        p = Path(resume_path).expanduser().resolve()
        if not p.exists():
            return {"error": f"Resume file not found: {p}"}
        msg.add_attachment(
            p.read_bytes(),
            maintype="application",
            subtype="pdf",
            filename=p.name,
        )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
        smtp.login(gmail_user, gmail_app_password)
        smtp.send_message(msg)

    return {"status": "sent", "to": to_email, "subject": subject}
