"""Proofs must replay, and tampering must fail."""

from __future__ import annotations

from pathlib import Path

import yaml

from amr_assurance.engine import determine, hash_proof
from amr_assurance.models import MissionProfile, Outcome
from amr_assurance.pack import load_pack
from amr_assurance.proof import verify_proof

PACK = load_pack()
PROFILES = Path(__file__).resolve().parents[1] / "profiles"


def _profile(name: str) -> MissionProfile:
    data = yaml.safe_load((PROFILES / name).read_text(encoding="utf-8"))
    return MissionProfile.model_validate(data)


def test_empty_restricted_proof_replays() -> None:
    proof = determine(_profile("empty-restricted.yaml"), PACK)
    result = verify_proof(proof, PACK)
    assert result.ok, result.reasons


def test_person_in_path_proof_replays() -> None:
    proof = determine(_profile("person-in-path.yaml"), PACK)
    result = verify_proof(proof, PACK)
    assert result.ok, result.reasons


def test_creep_proof_replays() -> None:
    proof = determine(_profile("operating-person-creep.yaml"), PACK)
    result = verify_proof(proof, PACK)
    assert result.ok, result.reasons


def test_estop_proof_replays() -> None:
    proof = determine(_profile("estop-robot-resume.yaml"), PACK)
    result = verify_proof(proof, PACK)
    assert result.ok, result.reasons


def test_tampered_result_fails() -> None:
    proof = determine(_profile("person-in-path.yaml"), PACK)
    proof.result = Outcome.allowed
    proof.proof_hash = hash_proof(proof)
    result = verify_proof(proof, PACK)
    assert not result.ok
    assert any("result" in reason for reason in result.reasons)


def test_tampered_hash_fails() -> None:
    proof = determine(_profile("person-in-path.yaml"), PACK)
    proof.proof_hash = "sha256:" + ("0" * 64)
    result = verify_proof(proof, PACK)
    assert not result.ok
    assert any("proof_hash" in reason for reason in result.reasons)


def test_wrong_pack_hash_fails() -> None:
    proof = determine(_profile("person-in-path.yaml"), PACK)
    proof.pack.hash = "sha256:" + ("a" * 64)
    proof.proof_hash = hash_proof(proof)
    result = verify_proof(proof, PACK)
    assert not result.ok
    assert any("pack hash" in reason for reason in result.reasons)
