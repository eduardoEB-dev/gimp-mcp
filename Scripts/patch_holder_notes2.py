"""2026-12-01 wrap-up: SanitizerHolder\\Project.md Context/Notes (patched in place) or a COPY of the SVG Sanitizer Holder
workflow Project.md (GreenMonster log row).
usage: python -I patch_holder_notes2.py "<file>" [--apply]
Without --apply: checks sha + anchors only (DRY OK). Refuses workflow folders, unknown args, unexpected sha256[:12].
Prints PATCHED <file> <new sha256[:12]>."""
import hashlib, os, sys

WF = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\gimp-mcp\Projects\Workflow", r"G:\Blender\blender-mcp\Projects\Workflows")]
args = sys.argv[1:]; apply = "--apply" in args; rest = [x for x in args if x != "--apply"]
if len(rest) != 1 or rest[0].startswith("-") or args.count("--apply") > 1: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
p = os.path.realpath(rest[0])
if any(os.path.normcase(p).startswith(w + os.sep) for w in WF): sys.exit(f"ERROR: {p} is inside a workflow folder; patch a copy")
if not os.path.isfile(p): sys.exit(f"ERROR: {p} is not a file")
b = open(p, "rb").read(); h = hashlib.sha256(b).hexdigest()[:12]; s = b.decode("utf8")
NL = "\r\n" if "\r\n" in s else "\n"

NOTES = [
    ("Current part: Providence v2 (first Qwen run): cap down, full-width flat base (`--base --base-width 63`), grip ribs 0.5, face 63x97, 2 plates — 3MF validated, not printed. Grinch_v1 A/B earlier, not printed",
     "Current part: Providence v2 (first Qwen run): cap down, full-width flat base (`--base --base-width 63`), grip ribs 0.5, face 63x97, 2 plates — 3MF validated, not printed. "
     "Also rebuilt with the 2-plate tool: SisterHood v2, GreenMonster v1 (ex Grinch A, 71x78) + v2 (ex Grinch B, 88x95, cap inset 4). All validated, not printed"),
    ("- Current trial: SisterHood v2 (Providence P art, 5 colors) → `SisterHood/SisterHood Sanitizer Holder.3mf` (cords trial replaced), pink plate, cap inset 10",
     "- Current trial: SisterHood → `SisterHood/v2/SisterHood_v2 Sanitizer Holder.3mf` (2 plates; v1 = old one-plate build), pink plate, cap inset 10, still in review"),
    ("- Next: Bambu check + test print Providence v2 (casing alone first: bottle fit / rib grip); SisterHood still in review; more use cases with Qwen",
     "- Next: per design: user sets body color in Bambu -> saves `... - Colors.3mf` -> Qwen runs `holder_optimize.py` (ironing; X2D + A1mini if <= 4 colors) -> Renders workflow. "
     "Test print Providence v2 casing first (bottle fit / rib grip)"),
    ("- Versions: one folder per design, runs in `<Name>/vN` (Providence: v0 cap-left dry run, v1 base dry run, v2 build). Never new `<Name>_X` sibling folders",
     "- Versions: one folder per design, runs in `<Name>/vN` (Providence: v0 cap-left dry run, v1 base dry run, v2 build). Never new `<Name>_X` sibling folders" + NL +
     "- Names: output = **GreenMonster**, never Grinch (old `Grinch_v1_A/B` deleted after the GreenMonster rebuild)"),
    ("- Grinch SVGs: `G:\\gimp-mcp\\Projects\\SVG\\SVGs Drafts\\Grinch_v1` (`--keep-main 25` drops hands)",
     "- GreenMonster SVGs: `G:\\gimp-mcp\\Projects\\SVG\\SVGs Drafts\\Grinch_v1` (source folder keeps its name; `--keep-main 25` drops hands)"),
]
LASTSTART = "| 2026-12-01 | `G:\\gimp-mcp\\Projects\\SVG\\SisterHood\\Final\\SisterHood` (Qwen;"
ROW = ("| 2026-12-01 | `G:\\gimp-mcp\\Projects\\SVG\\SVGs Drafts\\Grinch_v1` (Qwen; `--keep-main 25 --name GreenMonster_v1`, auto size / "
       "`--name GreenMonster_v2 --width-mm 85 --cap-inset 4`, each `--out-dir ...\\GreenMonster\\vN`) | `Projects\\SanitizerHolder\\GreenMonster\\v1`, `\\v2` | "
       "Rename rebuild (user: \"Green Monster\", never Grinch) + 2 plates. v1 face 71.0×78.24 (36.9 mm²), v2 88.0×95.23 (0 mm²), 4 pins, 4 filaments, 20 probes OK, "
       "validation PASS, no \"Grinch\" in the 3MFs. Old `Grinch\\v1/v2` deleted (`delete_superseded.py`). Not printed |")
def doc_edit(s):
    lines = s.rstrip("\r\n").split(NL)
    if not lines[-1].startswith(LASTSTART): sys.exit("ERROR: last log row is not the SisterHood v2 row")
    return s.rstrip("\r\n") + NL + ROW + NL
EXPECT = {"7decea5f8728": NOTES, "573496823a72": doc_edit}
if h not in EXPECT: sys.exit(f"HASH MISMATCH {os.path.basename(p)} {h} (expected one of {sorted(EXPECT)})")
e = EXPECT[h]
if callable(e): s = e(s)
else:
    for old, new in e:
        n = s.count(old)
        if n != 1: sys.exit(f"ERROR: anchor found {n}x: {old[:60]!r}")
        s = s.replace(old, new)
if not apply: print(f"DRY OK {os.path.basename(p)} {h}. Add --apply to write."); sys.exit(0)
nb = s.encode("utf8"); open(p, "wb").write(nb); print("PATCHED", os.path.basename(p), hashlib.sha256(nb).hexdigest()[:12])
