# Primer — Replayable AMR assurance

A one-sitting guide. The engine is `src/amr_assurance/`. The pack lives under
`src/amr_assurance/packs/`.

## What this is

Three artifacts:

1. A **constraint pack** — a hashed encoding of one instrument (or a site
   policy). Every gate points at a pack-authored excerpt. Excerpts are
   formalization sentences, not ISO quotations. Thresholds in the shipped
   pack are pack choices.
2. A **mission profile** — typed facts about one truck at one instant
   (zone, mode, planned action, person presence, detection health,
   authority, e-stop).
3. An **assurance proof** — the portable object. It says `allowed`,
   `degraded`, or `blocked`, which gates fired, which limits now bind, and
   the hashes of the pack, profile, excerpts, and the proof itself.

`verify` reloads the pack, re-runs the profile, and checks the result. It
does not call home.

This is not an ontology runtime. OWL is not on the path. There is no
frontend. The proof is the product.

## The walk

```
out of scope?                         → out_of_scope
e-stop latched + any motion           → blocked
e-stop + resume by robot or remote    → blocked
automatic + authority is not robot    → blocked
automatic + detection failed/degraded → blocked
automatic + person_confidence < 0.80  → blocked
automatic + restricted + person       → blocked
automatic + person inside stop distance → blocked
automatic + operating_hazard + speed > 0.30 → blocked
automatic + operating + person + speed > 0.70 → blocked
automatic + operating + person        → degraded
automatic + operating_hazard          → degraded
automatic + restricted, clear         → allowed
automatic + operating, clear          → allowed
manual + supervisor/remote            → allowed
nothing matched                       → blocked (fail-closed)
```

The most severe matching gate wins (`blocked` beats `degraded` beats
`allowed`). If the result is `degraded`, the proof attaches the pack's
speed cap and a warning limit.

## Four worked profiles

| Profile | Result |
|---------|--------|
| Restricted aisle, empty | allowed |
| Person inside stopping distance | blocked |
| Person at 8 m, 0.30 m/s | degraded |
| E-stop, robot resume | blocked |

```bash
amr-assurance determine --profile profiles/empty-restricted.yaml -o proofs/empty-restricted.json
amr-assurance verify proofs/empty-restricted.json
```

## What this is not

Not a safety certificate. Not a live robot controller. Not ISO 3691-4.
The official text is the ISO publication cited on the pack.
