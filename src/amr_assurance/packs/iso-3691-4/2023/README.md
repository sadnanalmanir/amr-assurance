# Pack: ISO 3691-4:2023

Official publication: <https://www.iso.org/standard/83545.html>

This pack encodes **mechanical operational gates** for a driverless industrial
truck at mission time. It does not encode design-time conformity, performance
levels, or ISO Table A.1 / A.2 speed values.

Excerpts are pack-authored formalization sentences. They are **not** ISO
quotations. Hashes are SHA-256 of those exact strings. If you edit an
excerpt, tests that pin the hash will fail — that is the point.

## Zone vocabulary

Mapped from public secondary descriptions of ISO 3691-4, not from the paid
text.

| Pack `zone` | Public description this pack uses |
|---|---|
| `restricted` | Persons excluded; higher speed only while that stays true |
| `operating` | Persons may be present; clearance along the path |
| `operating_hazard` | Persons may be exposed to a hazard (tight clearance or detection cannot cover) |

## Pack-chosen thresholds

These numbers are **this pack's formalization**, labelled as such in the
excerpts. They are not claimed as ISO table values.

| Gate | Value | Why it is here |
|---|---|---|
| Minimum `person_confidence` | 0.80 | Fail closed on a weak observation |
| Operating-hazard max speed | 0.30 m/s | Common industry creep; not an ISO table |
| Operating zone with person max speed | 0.70 m/s | Pack cap so “person present, still moving” is bounded |

Stopping distance is **not** a pack number. The profile supplies
`stop_distance_m` (this truck, this speed, this load) and
`person_distance_m`. The pack compares them.

## Fail closed

If no constraint matches (for example `maintenance` mode, which this pack
does not allow), the engine returns `blocked` with provision `fail-closed`.

Not a safety certificate. Official text is the ISO publication.
