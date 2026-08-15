# STATUS — AMR assurance

Last updated: 2026-08-14

The product is a replayable assurance proof. Python package: `amr_assurance`.

## v0.1.0

| Piece | State |
|-------|--------|
| ISO 3691-4/2023 pack (mechanical operational gates) | done |
| Mission profile + `determine` / `verify` | done |
| Empty-restricted / person-in-path / creep / e-stop fixtures | done |
| Fail-closed default | done |

Pack thresholds (0.80 confidence, 0.30 m/s hazard, 0.70 m/s operating-with-person)
are pack choices, not ISO table values. `degraded` is not unrestricted motion.

## Not yet

| Piece | State |
|-------|--------|
| Site-specific policy pack (local zone map, local speed caps) | pending |
| Evidence objects attached to a proof (sensor log, map revision) | pending |
| Library call from a fleet manager | pending |
| Frontend / proof viewer | not planned for v0 |
