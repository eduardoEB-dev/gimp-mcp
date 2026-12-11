"""Border off by default + ASK (2026-12-03). SVG Keychain + SVG Sanitizer Holder.
The plate edge (--border) stuck out 1.5 mm past the art's own outline = a ledge all round (Stitch, MTOrnament).
New: --border default 0; step 4 (ask_layout) ASKS whether the user wants a border/lip; docs say so.
Holder --base block keeps its own 1.5 mm margin (was tied to --border).
usage: python -I patch_border_ask.py [--apply]
Reads the workflow files (read-only), checks sha256[:12], writes patched copies to
G:\\gimp-mcp\\Scripts\\work\\border_patch\\<workflow>\\<file>. Never writes in Workflows. Without --apply: checks only."""
import hashlib, os, sys
WF = r"G:\Blender\blender-mcp\Projects\Workflows"
OUT = r"G:\gimp-mcp\Scripts\work\border_patch"
ASK = ("Also ASK: border (a lip of plate sticking out past the art's own outline, --border mm)? Default NONE (--border 0): "
       "most art already has its own outline. Only add it if the user says so.")
P = {
    ("SVG Keychain", "keychain.py", "2f232b5d9d78"): [
        ("BORDER, CLOSE = 1.5, 1.0              # face edge outside the art / fill tiny notches in the outline",
         "BORDER, CLOSE = 0.0, 1.0              # face edge outside the art (0 = none, user rule 2026-12-03: ask) / fill tiny notches in the outline")],
    ("SVG Keychain", "Project.md", "d53fae5cb540"): [
        ("| `--border 1.5` / `--close 1.0` | Plate edge outside the art / notch filling, mm |",
         "| `--border 0` / `--close 1.0` | Plate edge outside the art (default **0** = none; **ASK** in step 4, add only if the user wants a lip) / notch filling, mm |")],
    ("SVG Keychain", "steps.json", "0b84f3aefdd9"): [
        ("Attach layout.png + preview_angle.png. STOP and wait.",
         "Attach layout.png + preview_angle.png. " + ASK + " STOP and wait.")],
    ("SVG Sanitizer Holder", "sanitizer_holder.py", "29516aab289c"): [
        ("BORDER = 1.5          # face edge outside the art",
         "BORDER = 0.0          # face edge outside the art (0 = none, user rule 2026-12-03: ask)\nBASE_MARGIN = 1.5     # --base block margin round the casing"),
        ("hw, r = max(CW / 2 + a.border, a.base_width / 2), a.base_round",
         "hw, r = max(CW / 2 + BASE_MARGIN, a.base_width / 2), a.base_round"),
        ("qy0 + a.cap_inset + (FPY1 - FPY0) + a.border)",
         "qy0 + a.cap_inset + (FPY1 - FPY0) + BASE_MARGIN)")],
    ("SVG Sanitizer Holder", "Project.md", "fa38cb1929ca"): [
        ("plus **1.5 mm** border.", "no border by default (`--border 0`; **ASK** in step 4)."),
        ("| `--border 1.5` / `--close 3` | Face edge outside the art / notch filling, mm |",
         "| `--border 0` / `--close 3` | Face edge outside the art (default **0** = none; **ASK**, add only if the user wants a lip; a smaller face can show more casing: recheck mm2) / notch filling, mm |")],
    ("SVG Sanitizer Holder", "steps.json", "c6f4215d94e9"): [
        ("any !!! FLAG means offer a/b/c).", "any !!! FLAG means offer a/b/c). " + ASK)],
}
apply = "--apply" in sys.argv[1:]
if [x for x in sys.argv[1:] if x != "--apply"]: sys.exit("unknown args")
bad = 0
for (wf, fn, sha), reps in P.items():
    src = os.path.join(WF, wf, fn); b = open(src, "rb").read(); h = hashlib.sha256(b).hexdigest()[:12]
    if h != sha: print(f"SHA MISMATCH {wf}\\{fn}: {h} (expected {sha}) - file changed, not patched"); bad += 1; continue
    s = b.decode("utf-8")
    for o, n in reps:
        if s.count(o) != 1: print(f"ANCHOR {s.count(o)}x {wf}\\{fn}: {o[:60]}"); bad += 1; break
        s = s.replace(o, n)
    else:
        if apply:
            d = os.path.join(OUT, wf); os.makedirs(d, exist_ok=True); dst = os.path.join(d, fn)
            open(dst, "wb").write(s.encode("utf-8"))
            print(f"PATCHED {dst} {hashlib.sha256(s.encode('utf-8')).hexdigest()[:12]}")
        else: print(f"DRY OK {wf}\\{fn}")
sys.exit(1 if bad else 0)
