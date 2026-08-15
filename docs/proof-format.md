# Assurance proof format (0.1)

A proof is JSON with `spec` `amr-assurance/0.1`.

| Field | Meaning |
|-------|---------|
| `pack.id` / `pack.iso` / `pack.hash` | Which instrument encoding was used |
| `profile` | Full mission facts (the proof is self-contained) |
| `profile_hash` | SHA-256 of the canonical profile |
| `as_of` | Instant the determination is claimed for |
| `result` | `allowed` \| `degraded` \| `blocked` \| `out_of_scope` |
| `provision` | Winning citation(s), or `fail-closed` |
| `chain[]` | Each matched gate: `fired`, plus excerpt hash |
| `limits[]` | Binding envelope when the result is `degraded` |
| `proof_hash` | SHA-256 of the proof with `proof_hash` removed |

Canonical JSON: UTF-8, sorted keys, no insignificant whitespace, datetimes
as ISO 8601. Hash prefix is `sha256:`.

`verify` checks: pack hash, profile hash, proof hash, then replays
`determine` and compares `result`, `provision`, `chain`, and `limits`.
`determined_at` is part of the artifact hash but not of the semantic
comparison.
