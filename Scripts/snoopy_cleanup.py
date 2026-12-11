r"""Snoopy cleanup after the 2026-12-01 re-release (Holiday Beagle Cooler Cup X2D / A1 mini in Etsy\, AUDIT PASS).
usage: python -I snoopy_cleanup.py            -> DRY RUN (prints the plan, changes nothing)
       python -I snoopy_cleanup.py --apply    -> does it
Deletes the 2 old Etsy\Snoopy Cooler Cup releases (title "Snoopy Grinch Cooler Cup") only if both new releases exist.
Prints DEL lines, then CLEANUP DONE <n> actions | DRY RUN <n> actions. Any problem -> REFUSED, nothing changed."""
import os, sys

F = r"G:\Blender\blender-mcp\Projects\NewCupProject\Final\Characters\Snoopy\Etsy"
OLD = ["Snoopy Cooler Cup X2D.3mf", "Snoopy Cooler Cup A1 mini.3mf"]
NEW = ["Holiday Beagle Cooler Cup X2D.3mf", "Holiday Beagle Cooler Cup A1 mini.3mf"]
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
