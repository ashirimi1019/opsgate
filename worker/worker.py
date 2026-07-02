from __future__ import annotations

from typing import Any

from api.app.queue.jobs import claim_next_job, complete_job
from worker.llm import deterministic_response


def build_result_payload(job_payload: dict[str, Any]) -> dict[str, Any]:
    prompt = str(job_payload.get("prompt", ""))
    return {
        "status": "completed",
        "mode": "deterministic",
        "content": deterministic_response(prompt),
    }


def run_once() -> bool:
    job = claim_next_job()
    if job is None:
        return False
    result = build_result_payload(dict(job.get("payload") or {}))
    complete_job(int(job["id"]), result)
    return True


def main() -> int:
    did_work = run_once()
    print("processed one job" if did_work else "no queued jobs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
