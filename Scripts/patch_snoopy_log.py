"""Patch the COPY of 3MF_Release_Workflow.md: add the Holiday Beagle (plain, Etsy) re-release log row after the Grinch row.
usage: python -I patch_snoopy_log.py "<copy of 3MF_Release_Workflow.md>"
Refuses files inside the workflow folder or with an unexpected sha256[:12]. Prints PATCHED <new sha256[:12]>."""
import hashlib, os, sys

EXPECT = "987458e9d760"
WF = os.path.normcase(os.path.realpath(r"G:\gimp-mcp\Projects\Workflow"))
p = os.path.realpath(sys.argv[1])
if os.path.normcase(p).startswith(WF + os.sep): sys.exit(f"ERROR: {p} is inside the workflow folder; patch a copy")
b = open(p, "rb").read()
h = hashlib.sha256(b).hexdigest()[:12]
if h != EXPECT: sys.exit(f"HASH MISMATCH {h} (expected {EXPECT})")
s = b.decode("utf8")
a = "| 8 from `Cup\\Ad Images\\Drafts` (hero: merry_hero_logo), AUDIT PASS |\n"
if s.count(a) != 1: sys.exit(f"ERROR: anchor found {s.count(a)}x")
row = ("| 2026-12-01 | `NewCupProject\\Final\\Characters\\Snoopy\\Etsy\\Holiday Beagle Cooler Cup X2D.3mf` / `A1 mini.3mf` "
       "(from the Etsy copies `Snoopy Cooler Cup X2D/A1 mini.3mf`, titled \"Snoopy Grinch Cooler Cup\", now deleted) "
       "| 8 from `Cup\\Ad Images\\Snoopy\\Drafts` (hero: pair_hero_logo), 17.9 MB, AUDIT PASS |\n")
s = s.replace(a, a + row)
nb = s.encode("utf8"); open(p, "wb").write(nb)
print("PATCHED", hashlib.sha256(nb).hexdigest()[:12])
