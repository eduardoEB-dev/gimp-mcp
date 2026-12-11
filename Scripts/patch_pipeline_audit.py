"""Patch the COPY of Cup_Pipeline_Workflow.md: step 8 Release needs DISCREPANCIES: none + AUDIT PASS (release_audit.py),
description from the release doc template, generic title; state line gets an Audit field.
usage: python -I patch_pipeline_audit.py "<copy of Cup_Pipeline_Workflow.md>"
Refuses files inside the workflow folder or with an unexpected sha256[:12]. Prints PATCHED <new sha256[:12]>."""
import hashlib, os, sys

EXPECT = "d1df7c0590ee"
WF = os.path.normcase(os.path.realpath(r"G:\gimp-mcp\Projects\Workflow"))
p = os.path.realpath(sys.argv[1])
if os.path.normcase(p).startswith(WF + os.sep): sys.exit(f"ERROR: {p} is inside the workflow folder; patch a copy")
b = open(p, "rb").read()
h = hashlib.sha256(b).hexdigest()[:12]
if h != EXPECT: sys.exit(f"HASH MISMATCH {h} (expected {EXPECT})")
s = b.decode("utf8")
AUDIT = ('python -I G:\\gimp-mcp\\Projects\\Workflow\\3MF_Release\\release_audit.py "<release folder>" --pictures <N> '
         '| findstr /C:"AUDIT" /C:"FAIL" /C:"WARN" /C:"OK"')
EDITS = [
    ("8 Release:        X2D:            A1mini:  \n",
     "8 Release:        X2D:            A1mini:            Audit:  \n"),
    ("| cleaner wrote the file; discrepancy list reported |",
     "| `DISCREPANCIES: none` for every file **and** `AUDIT PASS` on the release folder |"),
    ("Over 20 MB: the reworked copy goes in `Final\\<Group>\\<Name>\\Etsy\\`.",
     "Over 20 MB: the reworked copy goes in `Final\\<Group>\\<Name>\\Etsy\\`. "
     "`<Name>` = the team or character name; make the folder first if missing. "
     "Write the description from the release doc's **Description template** with the **Brand details** links exactly (never other links); "
     "title and description never use team, character or internal names. "
     "`DISCREPANCIES:` must say `none`, anything listed → stop and **ASK**. "
     "Then audit the release folder (N = number of renders): `" + AUDIT + "`. "
     "Needs `AUDIT PASS`; any `FAIL` → redo the release to a new output (never hand-edit a 3MF); after 2 tries **ASK**. "
     "Put the `AUDIT` line in the state file and the report. Step 8 is not DONE without `AUDIT PASS`."),
]
for a, r in EDITS:
    if s.count(a) != 1: sys.exit(f"ERROR: anchor found {s.count(a)}x: {a[:60]!r}")
    s = s.replace(a, r)
nb = s.encode("utf8"); open(p, "wb").write(nb)
print("PATCHED", hashlib.sha256(nb).hexdigest()[:12])
