from __future__ import annotations


DRAFT_WATERMARK = "[DRAFT - human review required]"


def draft_reply(subject: str, body: str, missing_fields: list[str] | None = None) -> dict[str, object]:
    return {
        "watermark": DRAFT_WATERMARK,
        "subject": subject,
        "body": f"{DRAFT_WATERMARK}\n\n{body}",
        "missing_fields": missing_fields or [],
    }


def draft_task(title: str, missing_fields: list[str] | None = None) -> dict[str, object]:
    return {
        "watermark": DRAFT_WATERMARK,
        "title": title,
        "missing_fields": missing_fields or [],
    }
