"""Providence v2 holder (2026-12-01): log row in a COPY of the SVG Sanitizer Holder workflow Project.md, or
Context/Notes in SanitizerHolder\\Project.md (project notes, patched in place).
usage: python -I patch_providence_log.py "<file>" [--apply]
Without --apply: checks sha + anchors only (prints DRY OK). Refuses workflow folders, unknown args, unexpected sha256[:12].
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

LAST = "| 2026-11-30 | SisterHood v2 rebuild, `--merge Blue=Navy` (user: two shades of blue → one) | same 3MF | 4 filaments: HotPink, Navy, Ivory, White. Probes OK, validation PASS. Not printed |"
ROW = ("| 2026-12-01 | `G:\\gimp-mcp\\Projects\\SVG\\Providence\\Drafts\\Providence_v1` (**first Qwen run**; `--outline Pink --heights \"Pink=1.5,White=1.5,Navy=0.6\" "
       "--cap down --base --base-width 63 --grip 0.5 --width-mm 60`) | `Projects\\SanitizerHolder\\Providence\\v2\\Providence_v2 Sanitizer Holder.3mf` | "
       "Tool update first (2 plates, `--base`, `--grip`, preview_product, one pin boolean). v0 = cap-left dry run (72×109, 21 mm²), "
       "v1 = base casing-width dry run, v2 = full-width flat base: face 63.0×96.5×5.8, casing shows 0, 4 pins (5.0 mm), grip 0.5, "
       "3 filaments (Pink, White, Navy), plate 1 Face / plate 2 Casing, 26 probes OK, validation PASS. Not printed |")
DOC = [(LAST, LAST + NL + ROW)]

NOTES = [
    ("- Blend: `Projects/SanitizerHolder/Grinch_v1_A/Grinch_v1_A Sanitizer Holder.blend` (B: `Grinch_v1_B/...`)",
     "- Blend: `Projects/SanitizerHolder/Providence/v2/Providence_v2 Sanitizer Holder.blend`"),
    ("- Current part: Grinch_v1 test builds A (auto size, face 71x78, cap down) + B (face 88x95, `--cap-inset 4`, casing hidden) — 3MFs validated, not printed",
     "- Current part: Providence v2 (first Qwen run): cap down, full-width flat base (`--base --base-width 63`), grip ribs 0.5, face 63x97, 2 plates — 3MF validated, not printed. Grinch_v1 A/B earlier, not printed"),
    ("- Next: user review SisterHood; then Qwen runs the workflow alone. User liked Grinch A/B, set body white in Bambu",
     "- Next: Bambu check + test print Providence v2 (casing alone first: bottle fit / rib grip); SisterHood still in review; more use cases with Qwen"),
    ("- Workflow: `Projects/Workflows/SVG Sanitizer Holder/Project.md` (tool `sanitizer_holder.py`)",
     "- Workflow: `Projects/Workflows/SVG Sanitizer Holder/Project.md` (tool `sanitizer_holder.py`)" + NL +
     "- Versions: one folder per design, runs in `<Name>/vN` (Providence: v0 cap-left dry run, v1 base dry run, v2 build). Never new `<Name>_X` sibling folders"),
]
EXPECT = {"a5ec1d3f8c39": DOC, "99bfe775d376": NOTES}
if h not in EXPECT: sys.exit(f"HASH MISMATCH {os.path.basename(p)} {h} (expected one of {sorted(EXPECT)})")
for old, new in EXPECT[h]:
    n = s.count(old)
    if n != 1: sys.exit(f"ERROR: anchor found {n}x: {old[:60]!r}")
    s = s.replace(old, new)
if not apply: print(f"DRY OK {os.path.basename(p)} {h} ({len(EXPECT[h])} edits). Add --apply to write."); sys.exit(0)
nb = s.encode("utf8"); open(p, "wb").write(nb); print("PATCHED", os.path.basename(p), hashlib.sha256(nb).hexdigest()[:12])
