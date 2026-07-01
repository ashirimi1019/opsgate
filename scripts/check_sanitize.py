#!/usr/bin/env python3
"""Fail when local files contain blocked tokens or plaintext patterns."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BLOCKLIST = Path(__file__).with_name("blocklist.json")
SKIP_DIRS = {".git", ".next", "node_modules", "__pycache__", ".venv", "dist", "build"}
TEXT_EXTENSIONS = {
    ".cfg",
    ".css",
    ".csv",
    ".env",
    ".gitignore",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".mjs",
    ".py",
    ".rst",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}
TOKEN_RE = re.compile(r"[A-Za-z0-9_@.%+:/\\-]+")


@dataclass(frozen=True)
class Finding:
    path: Path
    line: int
    kind: str
    detail: str


def load_blocklist(path: Path) -> tuple[set[str], list[re.Pattern[str]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    token_hashes = set(data.get("token_hashes", []))
    regexes = [re.compile(pattern) for pattern in data.get("plaintext_regexes", [])]
    return token_hashes, regexes


def is_text_like(path: Path) -> bool:
    if path.name in TEXT_EXTENSIONS or path.suffix.lower() in TEXT_EXTENSIONS:
        return True

    try:
        sample = path.read_bytes()[:4096]
    except OSError:
        return False

    if b"\x00" in sample:
        return False

    try:
        sample.decode("utf-8")
    except UnicodeDecodeError:
        return False

    return True


def iter_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file() and is_text_like(path):
            yield path


def phrase_hashes(text: str) -> Iterable[tuple[str, str]]:
    tokens = [match.group(0).lower() for match in TOKEN_RE.finditer(text)]
    for start in range(len(tokens)):
        for size in range(1, 4):
            phrase = " ".join(tokens[start : start + size])
            if len(phrase.split()) != size:
                continue
            yield phrase, hashlib.sha256(phrase.encode("utf-8")).hexdigest()


def scan_file(path: Path, token_hashes: set[str], regexes: list[re.Pattern[str]]) -> list[Finding]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [Finding(path, 0, "read_error", str(exc))]

    findings: list[Finding] = []
    lines = text.splitlines() or [""]

    for line_number, line in enumerate(lines, start=1):
        for regex in regexes:
            if regex.search(line):
                findings.append(Finding(path, line_number, "plaintext_regex", regex.pattern))

        for phrase, digest in phrase_hashes(line):
            if digest in token_hashes:
                findings.append(Finding(path, line_number, "token_hash", digest))
                break

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan text-like files for blocked secrets.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Directory to scan.")
    parser.add_argument(
        "--blocklist",
        type=Path,
        default=DEFAULT_BLOCKLIST,
        help="JSON file containing token_hashes and plaintext_regexes.",
    )
    args = parser.parse_args()

    token_hashes, regexes = load_blocklist(args.blocklist)
    root = args.root.resolve()

    findings: list[Finding] = []
    for path in iter_files(root):
        findings.extend(scan_file(path, token_hashes, regexes))

    if findings:
        print("Sanitization gate failed. Blocked content was found:", file=sys.stderr)
        for finding in findings:
            rel_path = finding.path.relative_to(root)
            print(
                f"- {rel_path}:{finding.line}: {finding.kind} matched {finding.detail}",
                file=sys.stderr,
            )
        return 1

    print("Sanitization gate passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
