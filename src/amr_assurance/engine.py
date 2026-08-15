"""Deterministic evaluator: mission profile + pack → allowed / degraded / blocked.

This pack fails closed: if no constraint matches, the result is blocked.
Not a safety certificate. Not the official ISO 3691-4 text.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from amr_assurance.hashutil import ENGINE, SPEC, sha256_obj
from amr_assurance.models import (
    AssuranceProof,
    ChainStep,
    CompareOp,
    Condition,
    Constraint,
    LimitHit,
    MissionProfile,
    Outcome,
    PackRef,
)
from amr_assurance.pack import ConstraintPack

DISCLAIMER = (
    "Formalization for testing and interchange. Not a safety certificate. "
    "Not a notified-body assessment. Not the official ISO 3691-4 text. "
    "Official text: the cited ISO publication."
)

_SEVERITY = {
    Outcome.out_of_scope: 50,
    Outcome.blocked: 40,
    Outcome.degraded: 20,
    Outcome.allowed: 10,
}


def fact_value(facts: dict[str, Any], name: str) -> Any:
    if name not in facts:
        raise KeyError(f"unknown fact {name!r}")
    return facts[name]


def _present(value: Any) -> bool:
    return value is not None and value != ""


def match_condition(facts: dict[str, Any], cond: Condition) -> bool:
    got = fact_value(facts, cond.fact)
    op = cond.op
    if op is CompareOp.exists:
        return _present(got)
    if op is CompareOp.not_exists:
        return not _present(got)
    expected = fact_value(facts, cond.other) if cond.other else cond.value
    if op is CompareOp.eq:
        return got == expected
    if op is CompareOp.neq:
        return got != expected
    if op is CompareOp.contains:
        return expected in got if got is not None else False
    if op is CompareOp.in_:
        return got in expected
    if got is None or expected is None:
        return False
    if op is CompareOp.gt:
        return got > expected
    if op is CompareOp.gte:
        return got >= expected
    if op is CompareOp.lt:
        return got < expected
    if op is CompareOp.lte:
        return got <= expected
    raise ValueError(op)


def match_all(facts: dict[str, Any], conditions: list[Condition]) -> bool:
    return all(match_condition(facts, item) for item in conditions)


def match_any(facts: dict[str, Any], conditions: list[Condition]) -> bool:
    if not conditions:
        return True
    return any(match_condition(facts, item) for item in conditions)


def _applies(constraint: Constraint, facts: dict[str, Any]) -> bool:
    return match_all(facts, constraint.all) and match_any(facts, constraint.any)


def determine(profile: MissionProfile, pack: ConstraintPack) -> AssuranceProof:
    facts = profile.facts()
    notes: list[str] = []
    chain: list[ChainStep] = []
    matched: list[Constraint] = []

    for constraint in pack.constraints:
        if not _applies(constraint, facts):
            continue
        matched.append(constraint)
        chain.append(
            ChainStep(
                constraint_id=constraint.id,
                provision=constraint.provision,
                excerpt_hash=pack.excerpt_hash(constraint.excerpt_id),
                strength=constraint.strength,
                status="fired",
                detail=constraint.note or "conditions held",
            )
        )

    if not matched:
        result = Outcome.blocked
        provision = "fail-closed"
        notes.append("No constraint matched; this pack fails closed.")
    else:
        result = max((c.conclude for c in matched), key=lambda item: _SEVERITY[item])
        winners = [c for c in matched if c.conclude is result]
        provision = "; ".join(dict.fromkeys(c.provision for c in winners))

    if result is Outcome.degraded:
        notes.append("Motion may proceed only under the attached limits.")
    if result is Outcome.blocked and any(c.id.startswith("estop") for c in matched):
        notes.append("Resume requires supervisor or safety-PLC authority after an e-stop.")

    limits = _activate_limits(pack, result, facts)
    return _finish(profile, pack, result, provision, chain, limits, notes)


def _activate_limits(pack: ConstraintPack, result: Outcome, facts: dict[str, Any]) -> list[LimitHit]:
    hits: list[LimitHit] = []
    seen: set[str] = set()
    for rule in pack.limit_rules:
        if rule.when_result is not result:
            continue
        if not match_all(facts, rule.require):
            continue
        for limit_id in rule.limits:
            if limit_id in seen:
                continue
            limit = pack.limit(limit_id)
            seen.add(limit_id)
            excerpt_hash = pack.excerpt_hash(limit.excerpt_id) if limit.excerpt_id else None
            hits.append(
                LimitHit(
                    id=limit.id,
                    label=limit.label,
                    key=limit.key,
                    value=limit.value,
                    excerpt_hash=excerpt_hash,
                )
            )
    return hits


def _finish(
    profile: MissionProfile,
    pack: ConstraintPack,
    result: Outcome,
    provision: str,
    chain: list[ChainStep],
    limits: list[LimitHit],
    notes: list[str],
) -> AssuranceProof:
    payload = AssuranceProof(
        kind="single",
        spec=SPEC,
        engine=ENGINE,
        disclaimer=DISCLAIMER,
        pack=PackRef(id=pack.id, iso=pack.iso, citation=pack.citation, hash=pack.hash),
        profile=profile,
        profile_hash=sha256_obj(profile.model_dump(mode="json")),
        as_of=profile.as_of,
        result=result,
        provision=provision,
        chain=chain,
        limits=limits,
        notes=notes,
        determined_at=datetime.now(timezone.utc).replace(microsecond=0),
        proof_hash="sha256:pending",
    )
    payload.proof_hash = hash_proof(payload)
    return payload


def hash_proof(proof: AssuranceProof) -> str:
    data = proof.model_dump(mode="json")
    data.pop("proof_hash", None)
    return sha256_obj(data)


def semantic_view(proof: AssuranceProof) -> dict[str, Any]:
    """Fields a verifier compares after replay. Timestamps are excluded."""
    return {
        "as_of": proof.as_of.isoformat(),
        "chain": [s.model_dump(mode="json") for s in proof.chain],
        "limits": [item.model_dump(mode="json") for item in proof.limits],
        "pack_hash": proof.pack.hash,
        "profile_hash": proof.profile_hash,
        "provision": proof.provision,
        "result": proof.result.value,
    }
