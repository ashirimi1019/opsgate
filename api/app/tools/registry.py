from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class RiskClass(str, Enum):
    READ = "READ"
    DRAFT = "DRAFT"
    PROPOSE = "PROPOSE"
    EXECUTE_APPROVED = "EXECUTE_APPROVED"


class ToolSpec(BaseModel):
    name: str
    risk_class: RiskClass
    description: str


TOOLS: dict[str, ToolSpec] = {
    "company_brief": ToolSpec(
        name="company_brief",
        risk_class=RiskClass.READ,
        description="Summarize company activity with citations.",
    ),
    "task_queue": ToolSpec(
        name="task_queue",
        risk_class=RiskClass.READ,
        description="List open tasks and pending review work.",
    ),
    "unpaid_transactions": ToolSpec(
        name="unpaid_transactions",
        risk_class=RiskClass.READ,
        description="List pending unpaid transaction references.",
    ),
    "recent_activity": ToolSpec(
        name="recent_activity",
        risk_class=RiskClass.READ,
        description="Show recent operations activity.",
    ),
    "missing_info": ToolSpec(
        name="missing_info",
        risk_class=RiskClass.READ,
        description="Identify records missing required fields.",
    ),
    "pricing_sources": ToolSpec(
        name="pricing_sources",
        risk_class=RiskClass.READ,
        description="Find comparable source rows for pricing.",
    ),
    "contact_lookup": ToolSpec(
        name="contact_lookup",
        risk_class=RiskClass.READ,
        description="Find contacts for a company.",
    ),
    "receipt_lookup": ToolSpec(
        name="receipt_lookup",
        risk_class=RiskClass.READ,
        description="Retrieve immutable receipt summaries.",
    ),
    "draft_reply": ToolSpec(
        name="draft_reply",
        risk_class=RiskClass.DRAFT,
        description="Draft a watermarked reply with missing-field checklist.",
    ),
    "draft_task": ToolSpec(
        name="draft_task",
        risk_class=RiskClass.DRAFT,
        description="Draft a proposed task without writing it.",
    ),
    "propose_task": ToolSpec(
        name="propose_task",
        risk_class=RiskClass.PROPOSE,
        description="Create an approval card for a proposed task.",
    ),
    "apply_approved_card": ToolSpec(
        name="apply_approved_card",
        risk_class=RiskClass.EXECUTE_APPROVED,
        description="Apply a previously approved card and write a receipt.",
    ),
}


def get_tool(name: str) -> ToolSpec:
    try:
        return TOOLS[name]
    except KeyError as exc:
        raise ValueError(f"Unknown tool: {name}") from exc
