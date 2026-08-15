"""Deterministic hashing for packs, profiles, and proofs."""

from __future__ import annotations

import hashlib
import json
from typing import Any

SPEC = "amr-assurance/0.1"
ENGINE = "0.1.0"


def canonical_json(value: Any) -> str:
    """Stable JSON: sorted keys, no insignificant whitespace, dates as ISO."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=_default)


def _default(value: Any) -> str:
    if hasattr(value, "isoformat"):
        return value.isoformat()
    raise TypeError(f"not JSON-serialisable: {type(value)!r}")


def sha256_text(text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def sha256_obj(value: Any) -> str:
    return sha256_text(canonical_json(value))
