# AMR assurance

A **constraint pack** (a hashed encoding of a named instrument or site policy)
plus a **mission profile** produces an **assurance proof**. Anyone with the
pack and the profile can replay the proof.

This is a formalization for testing and interchange. **It is not a safety
certificate** and not a notified-body assessment. It does not contain the
official ISO 3691-4 text.

Pack shipped:

| Pack | What it answers |
|------|-----------------|
| `iso-3691-4/2023` | May this driverless truck take this action, in this zone, under these conditions? |

The pack fails closed. Speed and confidence thresholds are **pack choices**,
labelled as such, not copied from ISO tables.

## Commands

```bash
cd amr-assurance
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"

# One mission
.venv/bin/amr-assurance determine \
  --profile profiles/empty-restricted.yaml \
  --pack iso-3691-4/2023 \
  -o proofs/empty-restricted.json

.venv/bin/amr-assurance verify proofs/empty-restricted.json
.venv/bin/pytest
```

`verify` does not call home.

## Worked profiles (as of 2026-08-14)

| Profile | Result | Why |
|---------|--------|-----|
| Restricted aisle, empty, automatic | **allowed** | Personnel-excluded zone is clear |
| Operating aisle, person inside stopping distance | **blocked** | Person at 2.0 m, stop distance 3.5 m |
| Operating aisle, person at 8 m, 0.30 m/s | **degraded** | Person present; proceed only under pack limits |
| E-stop latched, robot commands resume | **blocked** | Resume is not a robot-held authority |

A `degraded` result never means unrestricted motion. The proof attaches the
binding limits (`max_speed_mps`, `additional_warning`).

## Layout

```
src/amr_assurance/packs/iso-3691-4/2023/
profiles/
proofs/
```

Python package: `amr_assurance`. CLI: `amr-assurance`.

Licence: [CC BY 4.0](LICENSE). ISO publications remain ISO's; each pack
cites the official standard.
