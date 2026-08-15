"""Emit and independently replay an assurance proof."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from amr_assurance.engine import determine, hash_proof, semantic_view
from amr_assurance.hashutil import sha256_obj
from amr_assurance.models import AssuranceProof, MissionProfile
from amr_assurance.pack import ConstraintPack, load_pack


@dataclass
class VerifyResult:
    ok: bool
    reasons: list[str] = field(default_factory=list)

    def raise_for_status(self) -> None:
        if not self.ok:
            raise VerificationError("; ".join(self.reasons))


class VerificationError(Exception):
    pass


def emit_proof(profile: MissionProfile, pack: ConstraintPack) -> AssuranceProof:
    return determine(profile, pack)


def write_proof(proof: AssuranceProof, path: str | Path) -> None:
    Path(path).write_text(proof.model_dump_json(indent=2) + "\n", encoding="utf-8")


def read_proof(path: str | Path) -> AssuranceProof:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return AssuranceProof.model_validate(data)


def verify_proof(proof: AssuranceProof, pack: ConstraintPack | None = None) -> VerifyResult:
    reasons: list[str] = []
    loaded = pack or load_pack(proof.pack.id)
    if loaded.hash != proof.pack.hash:
        reasons.append(
            f"pack hash mismatch: proof has {proof.pack.hash}, loaded pack is {loaded.hash}"
        )
    expected_profile = sha256_obj(proof.profile.model_dump(mode="json"))
    if expected_profile != proof.profile_hash:
        reasons.append("embedded profile does not match profile_hash")
    if hash_proof(proof) != proof.proof_hash:
        reasons.append("proof_hash does not match proof contents")

    replayed = determine(proof.profile, loaded)
    expected = semantic_view(proof)
    got = semantic_view(replayed)
    if expected["result"] != got["result"]:
        reasons.append(f"result {proof.result.value} != replay {replayed.result.value}")
    if expected["provision"] != got["provision"]:
        reasons.append(f"provision {proof.provision!r} != replay {replayed.provision!r}")
    if expected["chain"] != got["chain"]:
        reasons.append("chain does not replay")
    if expected["limits"] != got["limits"]:
        reasons.append("limits do not replay")
    if expected["profile_hash"] != got["profile_hash"]:
        reasons.append("profile hash diverged on replay")
    return VerifyResult(ok=not reasons, reasons=reasons)
