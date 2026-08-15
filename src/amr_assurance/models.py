"""Typed contracts for mission profiles, packs, and assurance proofs."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Outcome(str, Enum):
    blocked = "blocked"
    degraded = "degraded"
    allowed = "allowed"
    out_of_scope = "out_of_scope"


class Strength(str, Enum):
    strict = "strict"
    defeasible = "defeasible"


class CompareOp(str, Enum):
    eq = "eq"
    neq = "neq"
    exists = "exists"
    not_exists = "not_exists"
    gt = "gt"
    gte = "gte"
    lt = "lt"
    lte = "lte"
    contains = "contains"
    in_ = "in"


class Mode(str, Enum):
    automatic = "automatic"
    manual = "manual"
    maintenance = "maintenance"
    recovery = "recovery"


class Zone(str, Enum):
    """Pack vocabulary, mapped from public descriptions of ISO 3691-4 zones."""

    restricted = "restricted"
    operating = "operating"
    operating_hazard = "operating_hazard"


class PlannedAction(str, Enum):
    enter_zone = "enter_zone"
    traverse = "traverse"
    pick = "pick"
    place = "place"
    resume = "resume"
    stop = "stop"


class Health(str, Enum):
    ok = "ok"
    degraded = "degraded"
    failed = "failed"


class Authority(str, Enum):
    robot = "robot"
    supervisor = "supervisor"
    safety_plc = "safety_plc"
    remote = "remote"


class Condition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fact: str
    op: CompareOp = CompareOp.eq
    value: Any = None
    other: str | None = None


class Constraint(BaseModel):
    """One mechanical gate. Conditions live in the pack, not in code."""

    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    provision: str
    excerpt_id: str
    strength: Strength = Strength.strict
    all: list[Condition] = Field(default_factory=list)
    any: list[Condition] = Field(default_factory=list)
    conclude: Outcome
    note: str | None = None


class Limit(BaseModel):
    """An operating envelope that binds when a result fires."""

    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    key: str
    value: Any
    excerpt_id: str | None = None


class LimitRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    when_result: Outcome
    require: list[Condition] = Field(default_factory=list)
    limits: list[str]


class MissionProfile(BaseModel):
    """Facts a determination reads. A snapshot, not a live robot feed."""

    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    platform: str
    as_of: datetime
    in_scope: bool = True
    mode: Mode
    zone: Zone
    planned_action: PlannedAction
    planned_speed_mps: float = Field(ge=0)
    person_present: bool
    person_distance_m: float | None = Field(default=None, ge=0)
    person_confidence: float = Field(ge=0, le=1)
    detection_health: Health
    stop_distance_m: float = Field(ge=0)
    authority: Authority
    estop_latched: bool = False

    @model_validator(mode="after")
    def person_distance_required(self) -> MissionProfile:
        if self.person_present and self.person_distance_m is None:
            raise ValueError("person_distance_m is required when person_present is true")
        return self

    def facts(self) -> dict[str, Any]:
        data = self.model_dump(mode="json")
        data["is_motion"] = self.planned_action is not PlannedAction.stop
        data["is_resume"] = self.planned_action is PlannedAction.resume
        return data


class PackRef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    iso: str
    citation: str
    hash: str


class ChainStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    constraint_id: str
    provision: str
    excerpt_hash: str
    strength: Strength
    status: str
    detail: str


class LimitHit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    key: str
    value: Any
    excerpt_hash: str | None = None


class AssuranceProof(BaseModel):
    """Replayable operational claim. Anyone with the pack and profile can verify."""

    model_config = ConfigDict(extra="forbid")

    kind: str = "single"
    spec: str
    engine: str
    disclaimer: str
    pack: PackRef
    profile: MissionProfile
    profile_hash: str
    as_of: datetime
    result: Outcome
    provision: str
    chain: list[ChainStep]
    limits: list[LimitHit] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    determined_at: datetime
    proof_hash: str
