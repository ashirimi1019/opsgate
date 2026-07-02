from __future__ import annotations

from api.app.routers.assistant import ask, AskPayload


def test_ask_routes_company_brief_to_single_read_tool():
    response = ask(AskPayload(message="Give me a company brief"))

    assert response == {
        "type": "tool",
        "tool": "company_brief",
        "risk_class": "READ",
    }


def test_ask_routes_create_task_to_approval_required():
    response = ask(AskPayload(message="Create a follow-up task"))

    assert response == {
        "type": "approval_required",
        "tool": "propose_task",
        "risk_class": "PROPOSE",
    }


def test_ask_returns_menu_for_ambiguous_request():
    response = ask(AskPayload(message="What should I do next?"))

    assert response["type"] == "menu"
    assert "company_brief" in response["options"]
