r"""Delete the retired old releases (moved there by fix_releases.py, 2026-12-01) after the user checked the new ones.
usage: python -I delete_retired.py            -> DRY RUN (prints the plan, changes nothing)
       python -I delete_retired.py --apply    -> deletes the 9 files, then the 7 empty retired folders
Refuses (nothing changed) if a file is missing, or a retired folder holds anything not on the list.
Prints DEL / RMDIR lines, then DELETE DONE <n> actions | DRY RUN <n> actions."""
import os, sys

D = r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts"
FILES = {
    "Stitch Grinch": ["Happy Blue Creature Grinch Cooler Cup X2D.3mf"],
    "Stitch": ["Happy Blue Creature Cooler Cup X2D.3mf"],
    "Capibara": ["Capibara Cooler Cup - Final.3mf", "Capibara Cooler Cup - Snap-In Logo_x2d_optimized.3mf"],
    "Texans": ["Horn Texas Football Team Cooler Cup A1 mini.3mf"],
    "Ravens": ["Purple Bird Football Cooler Cup - Snap-In Logo X2D.3mf"],
    "Spurs BW": ["Texas Basketball Team BW Cooler Cup X2D.3mf", "Texas Basketball Team BW Cooler Cup A1 mini.3mf"],
    "Spurs Color": ["Texas Basketball Team Color Cooler Cup X2D.3mf"],
}
extra_args = [a for a in sys.argv[1:] if a != "--apply"]
if extra_args: sys.exit(f"REFUSED: unknown arguments {extra_args}")
APPLY = "--apply" in sys.argv
errs, plan = [], []
for n, fs in FILES.items():
    r = os.path.join(D, n, "retired")
    if not os.path.isdir(r): errs.append(f"missing folder {r}"); continue
    extra = sorted(set(os.listdir(r)) - set(fs))
    if extra: errs.append(f"{r} holds unexpected items: {extra}")
    for f in fs:
        p = os.path.join(r, f)
        if not os.path.isfile(p): errs.append(f"missing {p}")
        plan.append(("DEL", p))
    plan.append(("RMDIR", r))
if errs:
    for e in errs: print("REFUSED:", e)
    sys.exit(1)
for k, p in plan:
    print(("" if APPLY else "DRY ") + k, p)
    if APPLY: (os.remove if k == "DEL" else os.rmdir)(p)
print(f"DELETE DONE {len(plan)} actions" if APPLY else f"DRY RUN {len(plan)} actions")
