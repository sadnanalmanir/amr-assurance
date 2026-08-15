# Contributing

This repository is a formalization for testing and interchange. It is not
a safety certificate. Do not send a pull request that presents a pack
result as a finding of conformity with ISO 3691-4.

Do not paste ISO text into a pack. Excerpts are pack-authored
formalization sentences. If a number is a pack choice, say so on the
excerpt.

## How to work

```bash
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
```

- Packs live in `src/amr_assurance/packs/<instrument>/<version>/`.
- Every constraint must point at an excerpt in that pack. If you edit an
  excerpt, hashes change and that is intended.
- Golden tests go in `tests/`. A new pack needs tests that fail if a
  formalization sentence is silently rewritten.
- The engine fails closed. Do not add a silent `allowed` default.

## Pull requests

Keep the change small enough to replay: one pack, one profile, or one
engine fix. Run `pytest` and, if you touch a pack, re-`verify` the
example proofs.
