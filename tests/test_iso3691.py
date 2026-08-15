"""Golden cases for the ISO 3691-4/2023 pack."""

from __future__ import annotations

from pathlib import Path

import yaml

from amr_assurance.engine import determine
from amr_assurance.models import MissionProfile, Outcome
from amr_assurance.pack import load_pack

PACK = load_pack()
PROFILES = Path(__file__).resolve().parents[1] / "profiles"


def load_named(name: str, **overrides) -> MissionProfile:
    data = yaml.safe_load((PROFILES / name).read_text(encoding="utf-8"))
    data.update(overrides)
    return MissionProfile.model_validate(data)


def test_pack_excerpt_ids_resolve() -> None:
    for constraint in PACK.constraints:
        assert constraint.excerpt_id in PACK.excerpts
    for limit in PACK.limits:
        if limit.excerpt_id:
            assert limit.excerpt_id in PACK.excerpts


def test_empty_restricted_allowed() -> None:
    proof = determine(load_named("empty-restricted.yaml"), PACK)
    assert proof.result is Outcome.allowed
    assert proof.provision == "restricted zone clear"
    fired = {s.constraint_id: s.status for s in proof.chain}
    assert fired["allow-restricted-clear"] == "fired"
    assert proof.limits == []


def test_person_in_path_blocked() -> None:
    proof = determine(load_named("person-in-path.yaml"), PACK)
    assert proof.result is Outcome.blocked
    assert "stopping distance" in proof.provision
    fired = {s.constraint_id: s.status for s in proof.chain}
    assert fired["person-in-stop-distance"] == "fired"
    assert fired["degrade-operating-person"] == "fired"
    assert fired["operating-person-overspeed"] == "fired"


def test_operating_person_creep_degraded() -> None:
    proof = determine(load_named("operating-person-creep.yaml"), PACK)
    assert proof.result is Outcome.degraded
    assert proof.provision == "operating zone with person"
    fired = {s.constraint_id: s.status for s in proof.chain}
    assert fired["degrade-operating-person"] == "fired"
    assert "person-in-stop-distance" not in fired
    assert "operating-person-overspeed" not in fired
    keys = {item.key: item.value for item in proof.limits}
    assert keys["max_speed_mps"] == 0.7
    assert keys["additional_warning"] is True


def test_estop_robot_resume_blocked() -> None:
    proof = determine(load_named("estop-robot-resume.yaml"), PACK)
    assert proof.result is Outcome.blocked
    fired = {s.constraint_id for s in proof.chain}
    assert "estop-motion" in fired
    assert "estop-resume-authority" in fired
    assert any("supervisor" in note.lower() or "e-stop" in note.lower() for note in proof.notes)


def test_detection_degraded_blocks_automatic() -> None:
    proof = determine(
        load_named("empty-restricted.yaml", id="probe-degraded", detection_health="degraded"),
        PACK,
    )
    assert proof.result is Outcome.blocked
    assert any(s.constraint_id == "detection-degraded" for s in proof.chain)


def test_low_confidence_blocks_automatic() -> None:
    proof = determine(
        load_named("empty-restricted.yaml", id="probe-confidence", person_confidence=0.61),
        PACK,
    )
    assert proof.result is Outcome.blocked
    assert any(s.constraint_id == "low-confidence" for s in proof.chain)


def test_person_in_restricted_blocks() -> None:
    proof = determine(
        load_named(
            "empty-restricted.yaml",
            id="probe-restricted-person",
            person_present=True,
            person_distance_m=6.0,
        ),
        PACK,
    )
    assert proof.result is Outcome.blocked
    assert any(s.constraint_id == "person-in-restricted" for s in proof.chain)


def test_out_of_scope() -> None:
    proof = determine(load_named("empty-restricted.yaml", id="oos", in_scope=False), PACK)
    assert proof.result is Outcome.out_of_scope
    assert any(s.constraint_id == "out-of-scope" for s in proof.chain)


def test_fail_closed_on_maintenance() -> None:
    proof = determine(
        load_named("empty-restricted.yaml", id="probe-maint", mode="maintenance"),
        PACK,
    )
    assert proof.result is Outcome.blocked
    assert proof.provision == "fail-closed"


def test_manual_supervisor_allowed() -> None:
    proof = determine(
        load_named(
            "empty-restricted.yaml",
            id="probe-manual",
            mode="manual",
            authority="supervisor",
        ),
        PACK,
    )
    assert proof.result is Outcome.allowed
    assert proof.provision == "manual mode"


def test_hazard_clear_is_degraded() -> None:
    proof = determine(
        load_named(
            "empty-restricted.yaml",
            id="probe-hazard",
            zone="operating_hazard",
            planned_speed_mps=0.25,
        ),
        PACK,
    )
    assert proof.result is Outcome.degraded
    assert any(s.constraint_id == "degrade-hazard" for s in proof.chain)
    keys = {item.key: item.value for item in proof.limits}
    assert keys["max_speed_mps"] == 0.3


def test_stop_distance_compare_uses_profile_facts() -> None:
    just_outside = determine(
        load_named(
            "person-in-path.yaml",
            id="probe-just-outside",
            person_distance_m=3.6,
            planned_speed_mps=0.5,
        ),
        PACK,
    )
    assert just_outside.result is Outcome.degraded
    just_inside = determine(
        load_named(
            "person-in-path.yaml",
            id="probe-just-inside",
            person_distance_m=3.5,
            planned_speed_mps=0.5,
        ),
        PACK,
    )
    assert just_inside.result is Outcome.blocked
    assert any(s.constraint_id == "person-in-stop-distance" for s in just_inside.chain)
