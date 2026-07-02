from __future__ import annotations

import hashlib


def hash_embedding(text: str, dimensions: int = 8) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return [round(digest[i] / 255, 6) for i in range(dimensions)]
