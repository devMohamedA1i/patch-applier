import json as _json

from dev_patch_applier import apply_patch_text, parse_patch
from dev_patch_applier.cli import main

ORIGINAL = "line1\nline2\nline3\nline4\n"
PATCH = "--- a/file.txt\n+++ b/file.txt\n@@ -1,3 +1,3 @@\n line1\n-line2\n+LINE2\n line3\n"


def test_parse_and_apply():
    files = parse_patch(PATCH)
    assert files[0]["old_path"] == "a/file.txt"
    assert files[0]["hunks"][0]["old_count"] == 3
    out = apply_patch_text(ORIGINAL, PATCH)
    assert "LINE2" in out and "line2" not in out.splitlines()


def test_fuzz_and_drift():
    drifted = "extra\n" + ORIGINAL
    out = apply_patch_text(drifted, PATCH)
    assert "LINE2" in out
    patch_lines = PATCH.splitlines()
    patch_lines[3] = " lineX"
    fuzzy = "\n".join(patch_lines) + "\n"
    out2 = apply_patch_text(ORIGINAL, fuzzy, fuzz=1)
    assert "LINE2" in out2


def test_cli(tmp_path, capsys):
    target = tmp_path / "f.txt"
    target.write_text(ORIGINAL)
    patch = tmp_path / "p.diff"
    patch.write_text(PATCH)
    assert main(["check", str(target), str(patch), "--json"]) == 0
    assert '"ok": true' in capsys.readouterr().out
    out = tmp_path / "out.txt"
    assert main(["apply", str(target), str(patch), "-o", str(out)]) == 0
    assert "LINE2" in out.read_text()
    _ = _json
