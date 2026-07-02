from __future__ import annotations

import pytest
from pydantic import ValidationError

from api.app.tools.registry import RiskClass, ToolSpec, get_tool


def test_registered_read_tool_has_declared_risk_class():
    tool = get_tool("company_brief")

    assert tool.name == "company_brief"
    assert tool.risk_class is RiskClass.READ


def test_forbidden_send_email_tool_is_unrepresentable():
    with pytest.raises(ValueError, match="Unknown tool"):
        get_tool("send_email")


def test_forbidden_delete_tool_is_unrepresentable():
    with pytest.raises(ValueError, match="Unknown tool"):
        get_tool("delete_company")


def test_invalid_risk_class_fails_validation():
    with pytest.raises(ValidationError):
        ToolSpec(name="unsafe", risk_class="ALLOW_ANYTHING", description="bad")
