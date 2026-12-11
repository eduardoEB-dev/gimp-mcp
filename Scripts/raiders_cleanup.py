"""Raiders cleanup after the 2026-12-01 re-release (Eyepatch Nevada Football Team Cooler Cup, AUDIT PASS).
usage: python -I raiders_cleanup.py            -> DRY RUN (prints the plan, changes nothing)
       python -I raiders_cleanup.py --apply    -> does it
Checks everything first; any problem -> REFUSED and nothing is changed.
 1 DEL the 4 bad releases (internal title, wrong links) in gimp Raiders\\Final + the 2 bad Release\\manwithpatch*.html
 2 REN NewCupProject\\Drafts\\ManWithPatch -> Drafts\\Raiders (folders use the team name)
 3 MOVE the cup 3MF drafts from gimp Raiders\\Final -> NewCupProject\\Drafts\\Raiders (byte-identical copy already there -> DUP, delete source)
 4 RMDIR empty gimp Raiders\\Final\\work
 5 PIPELINE.md: point paths at Drafts\\Raiders, note the re-release (backup PIPELINE.md.bak_cleanup)
Prints one line per action, then CLEANUP DONE <n> actions | DRY RUN <n> actions."""
import hashlib, os, shutil, sys

G = r"G:\gimp-mcp\Projects\Teams\Raiders"
C = r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts"
if "--test-roots" in sys.argv:  # testing only: --test-roots <gimp Raiders> <Drafts>
    i = sys.argv.index("--test-roots"); G, C = sys.argv[i + 1], sys.argv[i + 2]
APPLY = "--apply" in sys.argv
GF, OLD, NEW = os.path.join(G, "Final"), os.path.join(C, "ManWithPatch"), os.path.join(C, "Raiders")
BAD = ["ManWithPatch X2D.3mf", "ManWithPatch A1 mini.3mf", "ManWithPatch - Snap-In Logo X2D.3mf", "ManWithPatch - Snap-In Logo A1 mini.3mf"]
BAD_HTML = ["manwithpatch.html", "manwithpatch-snapin.html"]
DRAFTS = ["ManWithPatch.3mf", "ManWithPatch - Painted.3mf", "ManWithPatch - Painted_x2d_optimized.3mf",
          "ManWithPatch - Painted_a1mini_optimized.3mf", "ManWithPatch - Snap-In Logo.3mf",
          "ManWithPatch - Snap-In Logo_x2d_optimized.3mf", "ManWithPatch - Snap-In Logo_a1mini_optimized.3mf"]
REL = r"G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Raiders"
NEWD = r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Raiders"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------- check everything first ----------
errs, plan = [], []
for n in BAD:
    p = os.path.join(GF, n)
    if not os.path.isfile(p): errs.append(f"missing {p}")
    plan.append(("DEL", p, None))
for n in BAD_HTML:
    p = os.path.join(G, "Release", n)
    if not os.path.isfile(p): errs.append(f"missing {p}")
    plan.append(("DEL", p, None))
if not os.path.isdir(OLD): errs.append(f"missing folder {OLD}")
if os.path.exists(NEW): errs.append(f"{NEW} already exists")
plan.append(("REN", OLD, NEW))
for n in DRAFTS:
    s, in_old = os.path.join(GF, n), os.path.join(OLD, n)
    if not os.path.isfile(s): errs.append(f"missing {s}"); continue
    if os.path.exists(in_old):
        if os.path.isfile(in_old) and sha(in_old) == sha(s): plan.append(("DUP", s, os.path.join(NEW, n)))
        else: errs.append(f"{in_old} exists and differs from {s}")
    else: plan.append(("MOVE", s, os.path.join(NEW, n)))
w = os.path.join(GF, "work")
if os.path.isdir(w):
    if os.listdir(w): errs.append(f"{w} is not empty")
    else: plan.append(("RMDIR", w, None))
pipe = os.path.join(G, "PIPELINE.md")
if not os.path.isfile(pipe): errs.append(f"missing {pipe}")
if not os.path.isfile(os.path.join(REL, "Eyepatch Nevada Football Team Cooler Cup X2D.3mf")) and "--test-roots" not in sys.argv:
    errs.append(f"re-release not found in {REL}")
if errs:
    for e in errs: print("REFUSED:", e)
    sys.exit(1)

# ---------- PIPELINE.md text ----------
t = open(pipe, encoding="utf8").read()
t2 = t
for n in DRAFTS:
    t2 = t2.replace(os.path.join(r"G:\gimp-mcp\Projects\Teams\Raiders\Final", n), os.path.join(NEWD, n))
    t2 = t2.replace("Final\\" + n, "NewCupProject\\Drafts\\Raiders\\" + n)
t2 = t2.replace("Final\\ManWithPatch - Painted.3mf", "NewCupProject\\Drafts\\Raiders\\ManWithPatch - Painted.3mf")
t2 = t2.replace("  8 3MF Release DONE 2026-12-01: 4 outputs, all <20MB, 6 pictures each",
                "  8 3MF Release DONE 2026-12-01: 4 outputs, all <20MB, 6 pictures each. REDONE 2026-12-01 (first run: internal title, wrong folder, wrong links): "
                + REL + "\\Eyepatch Nevada Football Team Cooler Cup X2D / A1 mini.3mf + - Snap-In Logo X2D / A1 mini.3mf, AUDIT PASS 4 files. "
                "Bad ManWithPatch releases deleted; cup 3MF drafts moved to " + NEWD)
t2 = t2.replace("  Group: Teams\n", "  Group: Teams\n  Drafts: " + NEWD + "\n  Release: " + REL + "\n", 1)
n_paths = sum(t2.count(x) for x in (NEWD, "NewCupProject\\Drafts\\Raiders\\")) - sum(t.count(x) for x in (NEWD, "NewCupProject\\Drafts\\Raiders\\"))

# ---------- act ----------
for kind, a, b in plan:
    print(("DRY " if not APPLY else "") + kind, a, *(["->", b] if b else []))
    if not APPLY: continue
    if kind == "DEL" or kind == "DUP": os.remove(a)
    elif kind == "REN": os.rename(a, b)
    elif kind == "MOVE": shutil.move(a, b)
    elif kind == "RMDIR": os.rmdir(a)
print(("DRY " if not APPLY else "") + f"PIPELINE {pipe} ({n_paths} path refs changed, + Drafts/Release lines, step 8 note)")
if APPLY:
    shutil.copyfile(pipe, pipe + ".bak_cleanup")
    open(pipe, "w", encoding="utf8").write(t2)
print(f"CLEANUP DONE {len(plan) + 1} actions" if APPLY else f"DRY RUN {len(plan) + 1} actions")
