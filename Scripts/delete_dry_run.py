"""Delete a DRY-RUN output folder (only Images\\*.png, STL\\*.stl, Work\\*.json inside; no 3MF, no .blend).
usage: python -I delete_dry_run.py "<run folder>" [--apply]
Without --apply: checks only (prints DRY OK). Refuses anything else in the folder, folders outside a Projects root,
workflow folders and design folders that hold version subfolders (vN). Prints DELETED <folder> (<n> files)."""
import os, re, shutil, sys

ROOTS = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\Blender\blender-mcp\Projects", r"G:\gimp-mcp\Projects")]
WF = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\gimp-mcp\Projects\Workflow", r"G:\Blender\blender-mcp\Projects\Workflows")]
def under(p, rs): p = os.path.normcase(p); return any(p.startswith(r + os.sep) for r in rs)
OK = {"Images": ".png", "STL": ".stl", "Work": ".json"}

args = sys.argv[1:]; apply = "--apply" in args; rest = [x for x in args if x != "--apply"]
if len(rest) != 1 or rest[0].startswith("-") or args.count("--apply") > 1:
    sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
d = os.path.realpath(rest[0])
if not under(d, ROOTS) or under(d, WF): sys.exit(f"ERROR: {d} is not a project folder (or is a workflow folder)")
if not os.path.isdir(d): sys.exit(f"ERROR: {d} is not a folder")
bad, n = [], 0
for top in os.listdir(d):
    p = os.path.join(d, top)
    if top not in OK or not os.path.isdir(p): bad.append(top); continue
    for r, ds, fs in os.walk(p):
        bad += [os.path.relpath(os.path.join(r, x), d) for x in ds]
        for f in fs:
            n += 1
            if not f.lower().endswith(OK[top]): bad.append(os.path.relpath(os.path.join(r, f), d))
if bad: sys.exit(f"REFUSED: not a dry run, found {bad[:8]}")
if n == 0: sys.exit(f"ERROR: {d} has no files")
if not apply: print(f"DRY OK {d} ({n} files). Add --apply to delete."); sys.exit(0)
shutil.rmtree(d); print(f"DELETED {d} ({n} files)")
