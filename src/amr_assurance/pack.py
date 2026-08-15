"""Load a version-pinned constraint pack and hash it canonically."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from amr_assurance.hashutil import sha256_obj, sha256_text
from amr_assurance.models import Constraint, Limit, LimitRule

PACKS_ROOT = Path(__file__).resolve().parent / "packs"
DEFAULT_PACK = "iso-3691-4/2023"


class ConstraintPack(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    iso: str
    citation: str
    publisher: str
    published_on: str
    disclaimer: str
    excerpts: dict[str, str]
    constraints: list[Constraint]
    limits: list[Limit] = Field(default_factory=list)
    limit_rules: list[LimitRule] = Field(default_factory=list)
    excerpt_hashes: dict[str, str] = Field(default_factory=dict)
    hash: str = ""

    def excerpt_hash(self, excerpt_id: str) -> str:
        return self.excerpt_hashes[excerpt_id]

    def constraint(self, constraint_id: str) -> Constraint:
        for item in self.constraints:
            if item.id == constraint_id:
                return item
        raise KeyError(constraint_id)

    def limit(self, limit_id: str) -> Limit:
        for item in self.limits:
            if item.id == limit_id:
                return item
        raise KeyError(limit_id)


def pack_dir(pack_id: str | Path) -> Path:
    path = Path(pack_id)
    if path.is_dir() and (path / "pack.yaml").is_file():
        return path
    candidate = PACKS_ROOT / str(pack_id)
    if (candidate / "pack.yaml").is_file():
        return candidate
    raise FileNotFoundError(f"no pack at {pack_id!r} (looked in {candidate})")


def load_pack(pack_id: str | Path = DEFAULT_PACK) -> ConstraintPack:
    raw = yaml.safe_load((pack_dir(pack_id) / "pack.yaml").read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("pack.yaml must be a mapping")
    excerpts = {str(k): str(v) for k, v in (raw.get("excerpts") or {}).items()}
    excerpt_hashes = {key: sha256_text(text) for key, text in excerpts.items()}
    pack = ConstraintPack(
        id=raw["id"],
        iso=raw["iso"],
        citation=raw["citation"],
        publisher=raw["publisher"],
        published_on=str(raw["published_on"]),
        disclaimer=raw["disclaimer"],
        excerpts=excerpts,
        excerpt_hashes=excerpt_hashes,
        constraints=[Constraint.model_validate(item) for item in raw.get("constraints") or []],
        limits=[Limit.model_validate(item) for item in raw.get("limits") or []],
        limit_rules=[LimitRule.model_validate(item) for item in raw.get("limit_rules") or []],
    )
    pack.hash = sha256_obj(_hashable(pack))
    return pack


def _hashable(pack: ConstraintPack) -> dict[str, Any]:
    return {
        "citation": pack.citation,
        "constraints": [c.model_dump(mode="json") for c in pack.constraints],
        "disclaimer": pack.disclaimer,
        "excerpt_hashes": pack.excerpt_hashes,
        "excerpts": pack.excerpts,
        "id": pack.id,
        "iso": pack.iso,
        "limit_rules": [r.model_dump(mode="json") for r in pack.limit_rules],
        "limits": [item.model_dump(mode="json") for item in pack.limits],
        "published_on": pack.published_on,
        "publisher": pack.publisher,
    }
