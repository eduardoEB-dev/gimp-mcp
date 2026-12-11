r"""Grinch cleanup after the 2026-12-01 re-release (Green Holiday Grump Cooler Cup X2D / A1 mini, AUDIT PASS).
usage: python -I grinch_cleanup.py            -> DRY RUN (prints the plan, changes nothing)
       python -I grinch_cleanup.py --apply    -> does it
Deletes the 2 old "- Final" releases (title "Grinch Cooler Cup") only if both new releases exist.
Prints DEL lines, then CLEANUP DONE <n> actions | DRY RUN <n> actions. Any problem -> REFUSED, nothing changed."""
import os, sys

F = r"G:\Blender\blender-mcp\Projects\NewCupProject\Final\Characters\Grinch"
OLD = ["Green Holiday Grump Cooler Cup - Final X2D.3mf", "Green Holiday Grump Cooler Cup - Final A1 mini.3mf"]
NEW = ["Green Holiday Grump Cooler Cup X2D.3mf", "Green Holiday Grump Cooler Cup A1 mini.3mf"]
APPLY = "--apply" in sys.argv
errs = [f"missing {os.path.join(F, n)}" for n in OLD + NEW if not os.path.isfile(os.path.join(F, n))]
if errs:
    for e in errs: print("REFUSED:", e)
    sys.exit(1)
for n in OLD:
    p = os.path.join(F, n)
    print(("DRY " if not APPLY else "") + "DEL", p)
    if APPLY: os.remove(p)
print(f"CLEANUP DONE {len(OLD)} actions" if APPLY else f"DRY RUN {len(OLD)} actions")
