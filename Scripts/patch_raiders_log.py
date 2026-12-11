"""Patch the COPY of 3MF_Release_Workflow.md: point the 2 Raiders 2026-12-01 log rows at the audited re-release.
usage: python -I patch_raiders_log.py "<copy of 3MF_Release_Workflow.md>"
Refuses files inside the workflow folder or with an unexpected sha256[:12]. Prints PATCHED <new sha256[:12]>."""
import hashlib, os, sys

EXPECT = "7d3333cba6a2"
WF = os.path.normcase(os.path.realpath(r"G:\gimp-mcp\Projects\Workflow"))
p = os.path.realpath(sys.argv[1])
if os.path.normcase(p).startswith(WF + os.sep): sys.exit(f"ERROR: {p} is inside the workflow folder; patch a copy")
b = open(p, "rb").read()
h = hashlib.sha256(b).hexdigest()[:12]
if h != EXPECT: sys.exit(f"HASH MISMATCH {h} (expected {EXPECT})")
s = b.decode("utf8")
EDITS = [
    ("| 2026-12-01 | `gimp-mcp\\Projects\\Teams\\Raiders\\Final\\ManWithPatch X2D.3mf` / `A1 mini.3mf` (from `ManWithPatch - Painted_x2d_optimized.3mf` / `_a1mini_optimized.3mf`, Qwen pipeline) | 6 ad renders from `Cup\\Ad Images\\Raiders\\Drafts` (hero: hero_cup_logo) |",
     "| 2026-12-01 | `NewCupProject\\Final\\Teams\\Raiders\\Eyepatch Nevada Football Team Cooler Cup X2D.3mf` / `A1 mini.3mf` (from `ManWithPatch - Painted_x2d_optimized.3mf` / `_a1mini_optimized.3mf`; Qwen pipeline, re-released: first run used the internal title, wrong folder and wrong links) | 6 ad renders from `Cup\\Ad Images\\Raiders\\Drafts` (hero: hero_cup_logo), AUDIT PASS |"),
    ("| 2026-12-01 | `gimp-mcp\\Projects\\Teams\\Raiders\\Final\\ManWithPatch - Snap-In Logo X2D.3mf` / `A1 mini.3mf` (from `ManWithPatch - Snap-In Logo_x2d_optimized.3mf` / `_a1mini_optimized.3mf`, Qwen pipeline) | 6 from `Raiders\\Drafts` (hero: hero_cup_logo) |",
     "| 2026-12-01 | `NewCupProject\\Final\\Teams\\Raiders\\Eyepatch Nevada Football Team Cooler Cup - Snap-In Logo X2D.3mf` / `A1 mini.3mf` (from `ManWithPatch - Snap-In Logo_x2d_optimized.3mf` / `_a1mini_optimized.3mf`; re-released) | 6 from `Raiders\\Drafts` (hero: hero_cup_logo), AUDIT PASS |"),
]
for a, r in EDITS:
    if s.count(a) != 1: sys.exit(f"ERROR: anchor found {s.count(a)}x: {a[:60]!r}")
    s = s.replace(a, r)
nb = s.encode("utf8"); open(p, "wb").write(nb)
print("PATCHED", hashlib.sha256(nb).hexdigest()[:12])
