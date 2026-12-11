"""Delete an OLD design folder that was rebuilt under a new name (e.g. Grinch -> GreenMonster).
usage: python -I delete_superseded.py "<old design folder>" "<new design folder>" [--apply]
Every vN in the old folder must have a vN in the new folder holding a .3mf that passes validate_3mf.py.
Old folder may only contain vN subfolders. Both under a Projects root, never a workflow folder, never the same.
Without --apply: checks only (DRY OK). Prints REPLACED vN <new 3mf> per version, then DELETED <old> (<n> files)."""
import glob, os, re, shutil, subprocess, sys

ROOTS = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\Blender\blender-mcp\Projects", r"G:\gimp-mcp\Projects")]
WF = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\gimp-mcp\Projects\Workflow", r"G:\Blender\blender-mcp\Projects\Workflows")]
VALIDATE = r"G:\Blender\blender-mcp\Projects\Workflows\SVG Can Opener\validate_3mf.py"
def under(p, rs): p = os.path.normcase(p); return any(p.startswith(r + os.sep) for r in rs)

args = sys.argv[1:]; apply = "--apply" in args; rest = [x for x in args if x != "--apply"]
if len(rest) != 2 or any(x.startswith("-") for x in rest) or args.count("--apply") > 1: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
old, new = (os.path.realpath(x) for x in rest)
for p in (old, new):
    if not under(p, ROOTS) or under(p, WF): sys.exit(f"ERROR: {p} is not a project folder (or is a workflow folder)")
    if not os.path.isdir(p): sys.exit(f"ERROR: {p} is not a folder")
if os.path.normcase(old) == os.path.normcase(new) or under(new, [os.path.normcase(old)]) or under(old, [os.path.normcase(new)]):
    sys.exit("ERROR: old and new must be separate folders")
items = sorted(os.listdir(old))
bad = [i for i in items if not (re.fullmatch(r"v\d+", i) and os.path.isdir(os.path.join(old, i)))]
if bad: sys.exit(f"REFUSED: old folder has non-version items: {bad}")
if not items: sys.exit(f"ERROR: {old} is empty")
for v in items:
    t = sorted(glob.glob(os.path.join(new, v, "*.3mf")))
    if not t: sys.exit(f"REFUSED: {v} has no replacement 3MF in {os.path.join(new, v)}")
    r = subprocess.run([sys.executable, "-I", VALIDATE, t[0]], capture_output=True, text=True)
    if r.returncode or "3MF validation PASS" not in r.stdout: sys.exit(f"REFUSED: replacement {t[0]} does not validate")
    print(f"REPLACED {v} {t[0]}")
n = sum(len(f) for _, _, f in os.walk(old))
if not apply: print(f"DRY OK {old} ({n} files). Add --apply to delete."); sys.exit(0)
shutil.rmtree(old); print(f"DELETED {old} ({n} files)")
