"""Pure-Python unified diff parsing, fuzzy matching, and safe application."""

from __future__ import annotations

import re

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def parse_patch(text):
    files = []
    current = None
    hunk = None
    for line in str(text).splitlines():
        if line.startswith("--- "):
            current = {"old_path": line[4:].split("\t")[0].strip(), "new_path": None, "hunks": []}
            files.append(current)
            hunk = None
            continue
        if line.startswith("+++ ") and current is not None:
            current["new_path"] = line[4:].split("\t")[0].strip()
            continue
        match = HUNK_RE.match(line)
        if match and current is not None:
            old_start = int(match.group(1))
            old_count = int(match.group(2)) if match.group(2) else 1
            new_start = int(match.group(3))
            new_count = int(match.group(4)) if match.group(4) else 1
            hunk = {
                "old_start": old_start,
                "old_count": old_count,
                "new_start": new_start,
                "new_count": new_count,
                "lines": [],
            }
            current["hunks"].append(hunk)
            continue
        if hunk is not None and line[:1] in {" ", "-", "+", "\\"}:
            kind = {" ": "context", "-": "remove", "+": "add"}.get(line[0], "context")
            hunk["lines"].append((kind, line[1:]))
    return files


def _matches_at(lines, pos, expected, fuzz):
    """expected: list of (kind,text) context/remove entries from the patch."""
    if pos < 0 or pos + len(expected) > len(lines) + fuzz:
        return False
    for offset, (kind, text) in enumerate(expected):
        # fuzz: ignore the first/last `fuzz` context lines at the edges
        if (offset < fuzz or offset >= len(expected) - fuzz) and kind == "context":
            continue
        idx = pos + offset
        if idx < 0 or idx >= len(lines):
            return False
        if lines[idx] != text:
            return False
    return True


def apply_hunks(original_lines, file_patch, fuzz=0, search_radius=50):
    lines = list(original_lines)
    results = []
    offset_delta = 0
    for hunk in file_patch.get("hunks", []):
        expected = [(k, t) for k, t in hunk["lines"] if k in {"context", "remove"}]
        replacement = [t for k, t in hunk["lines"] if k in {"context", "add"}]
        expected_pos = (hunk["old_start"] - 1) + offset_delta
        found = None
        candidates = [expected_pos]
        for step in range(1, search_radius + 1):
            candidates.append(expected_pos + step)
            candidates.append(expected_pos - step)
        for pos in candidates:
            if _matches_at(lines, pos, expected, fuzz):
                found = pos
                break
        if found is None:
            results.append({"status": "failed", "old_start": hunk["old_start"]})
            continue
        lines[found : found + len(expected)] = replacement
        offset_delta += len(replacement) - len(expected)
        results.append(
            {
                "status": "applied",
                "old_start": hunk["old_start"],
                "at": found + 1,
                "drift": (found + 1) - hunk["old_start"],
            }
        )
    ok = all(r["status"] == "applied" for r in results)
    return {"ok": ok, "lines": lines, "hunks": results}


def dry_run(original_text, patch_text, fuzz=0):
    files = parse_patch(patch_text)
    lines = str(original_text).split("\n")
    reports = []
    for file_patch in files:
        result = apply_hunks(lines, file_patch, fuzz=fuzz)
        reports.append(
            {
                "old_path": file_patch["old_path"],
                "new_path": file_patch["new_path"],
                "ok": result["ok"],
                "hunks": result["hunks"],
            }
        )
    return {"ok": all(r["ok"] for r in reports), "files": reports}


def apply_patch_text(original_text, patch_text, fuzz=0):
    files = parse_patch(patch_text)
    if len(files) != 1:
        raise ValueError(f"expected exactly one file patch, got {len(files)}")
    lines = str(original_text).split("\n")
    result = apply_hunks(lines, files[0], fuzz=fuzz)
    if not result["ok"]:
        raise ValueError(f"patch failed to apply: {result['hunks']}")
    return "\n".join(result["lines"])
