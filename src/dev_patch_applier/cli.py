"""CLI for dev-patch-applier."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import apply_patch_text, dry_run


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-patch-applier", description="Dry-run or apply unified diffs with fuzz matching."
    )
    sub = p.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="dry-run a patch against a file")
    check.add_argument("target", type=Path)
    check.add_argument("patch", type=Path)
    check.add_argument("--fuzz", type=int, default=0)
    apply_cmd = sub.add_parser("apply", help="apply a patch and write output")
    apply_cmd.add_argument("target", type=Path)
    apply_cmd.add_argument("patch", type=Path)
    apply_cmd.add_argument("--output", "-o", type=Path, required=True)
    apply_cmd.add_argument("--fuzz", type=int, default=0)
    for cmd in (check, apply_cmd):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        import json as _json

        original = args.target.read_text(encoding="utf-8")
        patch = args.patch.read_text(encoding="utf-8")
        if args.command == "check":
            report = dry_run(original, patch, fuzz=args.fuzz)
            print(
                _json.dumps(report, indent=2)
                if args.json
                else f"ok={report['ok']} files={len(report['files'])}"
            )
            return 0 if report["ok"] else 1
        output = apply_patch_text(original, patch, fuzz=args.fuzz)
        args.output.write_text(output, encoding="utf-8")
        print(f"patched {args.target} -> {args.output}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
