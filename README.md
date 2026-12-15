# dev-patch-applier

Pure-Python unified diff parser, fuzzy hunk matcher (offset drift + context fuzz), and safe dry-run patch applier. Written in Python for developer tooling, ASTs, code generators, and linters, it runs locally and its test suite is fully testable offline.

## Problem

Applying patches by hand is error-prone when context drifts. This applier parses hunks, searches nearby positions, optionally fuzzes edge context lines, and reports per-hunk status before writing anything.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Dry-run check a patch:

```bash
dev-patch-applier check file.txt change.diff --json
```

3. Apply with fuzz=1:

```bash
dev-patch-applier apply file.txt change.diff --output patched.txt --fuzz 1
```

## Architecture

Hunks match the sequence of context+removed lines; search expands ±50 lines around the expected position, and fuzz ignores that many leading/trailing context lines (like `patch --fuzz`). Apply is all-or-nothing per file: any failed hunk raises before output.

## Usage

```python
from dev_patch_applier import parse_patch, apply_patch_text

files = parse_patch(diff_text)
print(apply_patch_text(original, diff_text))
```

CLI commands: `check TARGET PATCH [--fuzz N] [--json]` and `apply TARGET PATCH --output FILE [--fuzz N] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
