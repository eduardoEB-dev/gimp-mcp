"""Patch the COPY of 3MF_Release_Workflow.md: log the 2026-12-01 audit fixes (fix_releases.py) after the Snoopy row.
usage: python -I patch_fixes_log.py "<copy of 3MF_Release_Workflow.md>"
Refuses files inside the workflow folder or with an unexpected sha256[:12]. Prints PATCHED <new sha256[:12]>."""
import hashlib, os, sys

EXPECT = "261e189273a3"
WF = os.path.normcase(os.path.realpath(r"G:\gimp-mcp\Projects\Workflow"))
p = os.path.realpath(sys.argv[1])
if os.path.normcase(p).startswith(WF + os.sep): sys.exit(f"ERROR: {p} is inside the workflow folder; patch a copy")
b = open(p, "rb").read()
h = hashlib.sha256(b).hexdigest()[:12]
if h != EXPECT: sys.exit(f"HASH MISMATCH {h} (expected {EXPECT})")
s = b.decode("utf8")
a = "| 8 from `Cup\\Ad Images\\Snoopy\\Drafts` (hero: pair_hero_logo), 17.9 MB, AUDIT PASS |\n"
if s.count(a) != 1: sys.exit(f"ERROR: anchor found {s.count(a)}x")
R = "re-released with `fix_releases.py`; old file kept in `Drafts\\{n}\\retired\\`"
rows = [
    ("Characters\\Stitch Grinch\\Happy Blue Creature Holiday Suit Cooler Cup X2D.3mf", "was \"Happy Blue Creature Grinch Cooler Cup (X2D)\", 1 picture", "Stitch Grinch", "7 from `Happy Blue Creature\\Grinch\\Drafts` (hero: hero_cap)"),
    ("Characters\\Stitch\\Happy Blue Creature Cooler Cup X2D.3mf", "was 1 picture, title \"(X2D)\"", "Stitch", "7 from `Happy Blue Creature\\Standard\\Drafts` (hero: hero_cap)"),
    ("Characters\\Capibara\\Capybara Cooler Cup X2D.3mf", "was `Capibara Cooler Cup - Final.3mf` titled \"Capibara Coozie Cup\"; snap-in release moved here from Drafts; `_x2d_optimized` draft retired", "Capibara", "8 from `Capibara\\Drafts` (hero: hero_lid_1)"),
    ("Teams\\Texans\\Horn Texas Football Team Cooler Cup A1 mini.3mf", "description said X2D", "Texans", "6 from `Texans\\Drafts` (hero: hero_cup)"),
    ("Teams\\Ravens\\Purple Bird Football Cooler Cup - Snap-In Logo X2D.3mf", "was 1 picture", "Ravens", "6 from `Ravens\\Drafts` (hero: hero_cup)"),
    ("Teams\\Spurs BW\\Texas Basketball Team BW Cooler Cup X2D.3mf` / `A1 mini.3mf", "were 1 picture, thin description", "Spurs BW", "6 from `Spurs BW\\Drafts` (hero: hero)"),
    ("Teams\\Spurs Color\\Texas Basketball Team Color Cooler Cup X2D.3mf", "was 1 picture, thin description", "Spurs Color", "8 from `Spurs Color\\Drafts` (hero: hero_cup)"),
]
add = "".join(f"| 2026-12-01 | `NewCupProject\\Final\\{f}` ({why}; {R.format(n=n)}) | {pics}, AUDIT PASS |\n" for f, why, n, pics in rows)
s = s.replace(a, a + add)
nb = s.encode("utf8"); open(p, "wb").write(nb)
print("PATCHED", hashlib.sha256(nb).hexdigest()[:12])
