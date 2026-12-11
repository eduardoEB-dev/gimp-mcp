"""Patch the COPY of 3MF_Release_Workflow.md: add release_audit.py (required step 7), DISCREPANCIES must be none,
make the release folder first, folder <Name> = team/character name.
usage: python -I patch_release_audit.py "<copy of 3MF_Release_Workflow.md>"
Refuses files inside the workflow folder or with an unexpected sha256[:12]. Prints PATCHED <new sha256[:12]>."""
import hashlib, os, sys

EXPECT = "3c121037427d"
WF = os.path.normcase(os.path.realpath(r"G:\gimp-mcp\Projects\Workflow"))
p = os.path.realpath(sys.argv[1])
if os.path.normcase(p).startswith(WF + os.sep): sys.exit(f"ERROR: {p} is inside the workflow folder; patch a copy")
b = open(p, "rb").read()
h = hashlib.sha256(b).hexdigest()[:12]
if h != EXPECT: sys.exit(f"HASH MISMATCH {h} (expected {EXPECT})")
s = b.decode("utf8")

AUDIT_CMD = ('python -I G:\\gimp-mcp\\Projects\\Workflow\\3MF_Release\\release_audit.py "<release folder>" --pictures <N> '
             '| findstr /C:"AUDIT" /C:"FAIL" /C:"WARN" /C:"OK"')
EDITS = [
    ("- `descriptions\\`: past descriptions (read-only examples). New ones go in the project folder (step 4).\n",
     "- `descriptions\\`: past descriptions (read-only examples). New ones go in the project folder (step 4).\n"
     "- `release_audit.py`: read-only checker for finished cup releases (step 7). Never edit it.\n"),
    ("files that changed when they shouldn't have, and the object and plate lists.\n",
     "files that changed when they shouldn't have, and the object and plate lists.\n"
     "- `DISCREPANCIES:` must say `none`. Anything listed (foreign URL, foreign name, changed file) → stop and **ASK**; never hand over that file.\n"),
    ("Cups: output is `G:\\Blender\\blender-mcp\\Projects\\NewCupProject\\Final\\<Group>\\<Name>\\<Title> X2D.3mf` / `<Title> A1 mini.3mf` (Group = `Teams` or `Characters`; sources live in `NewCupProject\\Drafts\\<Name>\\`).",
     "Cups: output is `G:\\Blender\\blender-mcp\\Projects\\NewCupProject\\Final\\<Group>\\<Name>\\<Title> X2D.3mf` / `<Title> A1 mini.3mf` (Group = `Teams` or `Characters`; sources live in `NewCupProject\\Drafts\\<Name>\\`). `<Name>` = the team or character name (folders are internal; only titles and file names are generic). Make the folder first if it is missing (the cleaner doesn't)."),
    ("7. **Report back.** Give the output path, the title, the description text, the number of pictures, and the discrepancy list (or \"none\").",
     "7. **Audit (cups, required).** Run on the release folder, N = number of renders you passed:\n"
     "   ```\n   " + AUDIT_CMD + "\n   ```\n"
     "   Needs `AUDIT PASS`. Any `FAIL` → fix the cause (wrong title, folder or description → redo steps 3–5 to a new output; never edit a 3MF by hand), then audit again. After 2 failed tries **ASK**. A release without `AUDIT PASS` is not done.\n"
     "8. **Report back.** Give the output path, the title, the description text, the number of pictures, the discrepancy list (or \"none\"), and the `AUDIT` line."),
]
for a, r in EDITS:
    if s.count(a) != 1: sys.exit(f"ERROR: anchor found {s.count(a)}x: {a[:60]!r}")
    s = s.replace(a, r)
nb = s.encode("utf8"); open(p, "wb").write(nb)
print("PATCHED", hashlib.sha256(nb).hexdigest()[:12])
