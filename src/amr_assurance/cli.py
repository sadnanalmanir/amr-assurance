"""determine and verify — the only user-facing commands."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from amr_assurance.models import AssuranceProof, MissionProfile
from amr_assurance.pack import DEFAULT_PACK, load_pack
from amr_assurance.proof import emit_proof, read_proof, verify_proof, write_proof


def _load_profile(path: Path) -> MissionProfile:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a mapping")
    return MissionProfile.model_validate(data)


def _print_proof(proof: AssuranceProof) -> None:
    print(f"{proof.profile.id}: {proof.result.value}  ({proof.provision})")
    print(f"  pack: {proof.pack.id}  {proof.pack.hash}")
    print(f"  proof: {proof.proof_hash}")
    if proof.limits:
        print("  limits:")
        for limit in proof.limits:
            print(f"    - {limit.key}={limit.value}  {limit.label}")
    for note in proof.notes:
        print(f"  note: {note}")
    for step in proof.chain:
        print(f"  {step.status}: {step.constraint_id}  ({step.provision}) — {step.detail}")


def cmd_determine(args: argparse.Namespace) -> int:
    profile = _load_profile(args.profile)
    pack = load_pack(args.pack)
    proof = emit_proof(profile, pack)
    if args.output:
        write_proof(proof, args.output)
    if args.json or (args.output and args.verbose):
        sys.stdout.write(proof.model_dump_json(indent=2) + "\n")
    elif not args.output:
        _print_proof(proof)
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    proof = read_proof(args.proof)
    pack = load_pack(args.pack) if args.pack else None
    result = verify_proof(proof, pack)
    if args.json:
        json.dump({"ok": result.ok, "reasons": result.reasons}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    elif result.ok:
        print(f"ok  {proof.profile.id}  {proof.result.value}  {proof.proof_hash}")
    else:
        print("FAIL")
        for reason in result.reasons:
            print(f"  - {reason}")
    return 0 if result.ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="amr-assurance",
        description="Replayable AMR operational assurance. Not a safety certificate.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    det = sub.add_parser("determine", help="Evaluate a mission profile against a pack")
    det.add_argument(
        "--pack",
        default=DEFAULT_PACK,
        help=f"Pack id or directory (default: {DEFAULT_PACK})",
    )
    det.add_argument("--profile", type=Path, required=True, help="Mission profile YAML")
    det.add_argument("-o", "--output", type=Path, help="Write the proof JSON here")
    det.add_argument("--json", action="store_true", help="Print the proof as JSON")
    det.add_argument("-v", "--verbose", action="store_true")
    det.set_defaults(func=cmd_determine)

    ver = sub.add_parser("verify", help="Replay a proof against its pack")
    ver.add_argument("proof", type=Path, help="Proof JSON")
    ver.add_argument("--pack", default=None, help="Pack id or directory override")
    ver.add_argument("--json", action="store_true")
    ver.set_defaults(func=cmd_verify)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
