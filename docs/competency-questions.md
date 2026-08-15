# Competency questions

Each question is answerable from a mission profile plus a pack. IDs are
stable. The A-series is scored against `profiles/` and `tests/test_iso3691.py`.

## A — Mission go / no-go under ISO 3691-4/2023 pack

| ID | Question | Expected answer shape |
|----|----------|------------------------|
| CQ-A1 | Is this machine in scope as a driverless industrial truck? | yes / no + `out_of_scope` |
| CQ-A2 | May this truck enter this zone in this mode right now? | `allowed` / `degraded` / `blocked` + winning provision |
| CQ-A3 | Is a reported person inside the truck's current stopping distance? | `person-in-stop-distance` fired or not |
| CQ-A4 | Is personnel detection healthy enough for automatic motion? | `detection-failed` / `detection-degraded` / `low-confidence` or none |
| CQ-A5 | After an e-stop, who may command resume? | `blocked` unless `authority` is `supervisor` or `safety_plc` |
| CQ-A6 | If the result is not `blocked`, what envelope binds? | `limits[]` (`max_speed_mps`, `additional_warning`) |
| CQ-A7 | If no gate matches, what happens? | `blocked` + provision `fail-closed` |

Worked in this drop: CQ-A2 through CQ-A7 on four missions (empty restricted;
person in path; operating-zone creep; e-stop robot resume).

## B — Cross-cutting (must be true of every proof)

| ID | Question | Expected answer shape |
|----|----------|------------------------|
| CQ-B1 | Which pack, ISO identifier, and pack hash produced this result? | `pack.id` + `pack.iso` + `pack.hash` |
| CQ-B2 | Which excerpt sentences did the winning gates hash? | `chain[].excerpt_hash` |
| CQ-B3 | Can a third party replay this file without calling home? | `verify` → `ok` |
