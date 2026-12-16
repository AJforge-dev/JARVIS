"""Gmail Inbox Reader (IMAP) for reading recruiter replies and unread emails."""

from __future__ import annotations

import email
import imaplib
import os
from typing import Any

from jarvis.core.tools import registry


@registry.register(
    name="read_gmail_inbox",
    description="Read recent unread emails from the user's connected Gmail inbox.",
    parameters={
        "type": "object",
        "properties": {"limit": {"type": "integer", "default": 5}},
        "required": [],
    },
)
def read_gmail_inbox(limit: int = 5) -> dict[str, Any]:
    gmail_user = os.getenv("GMAIL_ADDRESS", "")
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "")
    if not gmail_user or not gmail_pass:
        return {"error": "Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env."}

    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(gmail_user, gmail_pass)
    mail.select("inbox")
    _, data = mail.search(None, "UNSEEN")
    ids = data[0].split()[-limit:]
    messages = []
    for num in reversed(ids):
        _, msg_data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        messages.append(
            {
                "from": msg.get("From", ""),
                "subject": msg.get("Subject", ""),
                "date": msg.get("Date", ""),
            }
        )
    mail.logout()
    return {"unread_count": len(data[0].split()), "recent": messages}
