from __future__ import annotations

from pathlib import Path

from worker.worker import build_result_payload


def test_worker_result_payload_is_schema_shaped():
    payload = build_result_payload({"prompt": "Summarize account"})

    assert payload["status"] == "completed"
    assert payload["mode"] in {"deterministic", "llm"}
    assert "content" in payload


def test_worker_does_not_import_tool_execution_modules():
    source = Path("worker/worker.py").read_text(encoding="utf-8")

    assert "api.app.tools.registry" not in source
    assert "read_tools" not in source
    assert "draft_tools" not in source


def test_worker_run_once_claims_and_completes_job(monkeypatch):
    completed = []

    def fake_claim_next_job():
        return {"id": 42, "payload": {"prompt": "Summarize account"}}

    def fake_complete_job(job_id, result):
        completed.append((job_id, result))

    monkeypatch.setattr("worker.worker.claim_next_job", fake_claim_next_job)
    monkeypatch.setattr("worker.worker.complete_job", fake_complete_job)

    from worker.worker import run_once

    assert run_once() is True
    assert completed == [
        (
            42,
            {
                "status": "completed",
                "mode": "deterministic",
                "content": "Deterministic summary: Summarize account",
            },
        )
    ]
