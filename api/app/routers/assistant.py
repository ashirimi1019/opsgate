from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from api.app.tools.registry import RiskClass, get_tool


router = APIRouter(prefix="/assistant", tags=["assistant"])


class AskPayload(BaseModel):
    message: str


@router.post("/ask")
def ask(payload: AskPayload) -> dict[str, object]:
    lowered = payload.message.lower()
    if "draft" in lowered:
        tool = get_tool("draft_reply")
    elif "task" in lowered and ("create" in lowered or "propose" in lowered):
        tool = get_tool("propose_task")
    elif "company" in lowered or "brief" in lowered:
        tool = get_tool("company_brief")
    else:
        return {
            "type": "menu",
            "message": "Choose a lane.",
            "options": ["company_brief", "task_queue", "draft_reply"],
        }

    response_type = "tool"
    if tool.risk_class is RiskClass.PROPOSE:
        response_type = "approval_required"
    elif tool.risk_class is RiskClass.DRAFT:
        response_type = "draft"

    return {
        "type": response_type,
        "tool": tool.name,
        "risk_class": tool.risk_class.value,
    }
