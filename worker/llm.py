from __future__ import annotations


def deterministic_response(prompt: str) -> str:
    cleaned = " ".join(prompt.split())
    if not cleaned:
        return "No prompt supplied."
    return f"Deterministic summary: {cleaned[:160]}"
