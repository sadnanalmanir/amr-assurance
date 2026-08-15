"""CLI determine / verify against the shipped profiles."""

from __future__ import annotations

import json
from pathlib import Path

from amr_assurance.cli import main

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / "profiles"


def test_cli_determine_empty_restricted(capsys) -> None:
    assert main(["determine", "--profile", str(PROFILES / "empty-restricted.yaml")]) == 0
    out = capsys.readouterr().out
    assert "empty-restricted-v1: allowed" in out


def test_cli_determine_writes_and_verify_roundtrip(tmp_path, capsys) -> None:
    out = tmp_path / "proof.json"
    assert (
        main(
            [
                "determine",
                "--profile",
                str(PROFILES / "person-in-path.yaml"),
                "-o",
                str(out),
            ]
        )
        == 0
    )
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["result"] == "blocked"
    assert main(["verify", str(out)]) == 0
    assert "ok  person-in-path-v1  blocked" in capsys.readouterr().out
