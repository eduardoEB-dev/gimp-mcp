"""Move a whole run folder into a version subfolder of its design folder (e.g. Providence_Base -> Providence\\v1).
usage: python -I move_to_version.py "<run folder>" "<design folder>\\vN" [--make-parent] [--apply]
--make-parent: create the design folder if missing (one level only).
Without --apply: checks only, moves nothing (prints DRY OK). Never deletes or overwrites:
dest must not exist, dest name must be v<number>, dest parent must exist, both under a Projects root, never a workflow folder.
Prints MOVED <src> -> <dest> (<n> files)."""
import os, re, sys

ROOTS = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\Blender\blender-mcp\Projects", r"G:\gimp-mcp\Projects")]
WF = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\gimp-mcp\Projects\Workflow", r"G:\Blender\blender-mcp\Projects\Workflows")]
def under(p, rs): p = os.path.normcase(p); return any(p.startswith(r + os.sep) for r in rs)

args = sys.argv[1:]; apply = "--apply" in args; mkp = "--make-parent" in args
rest = [x for x in args if x not in ("--apply", "--make-parent")]
if len(rest) != 2 or any(x.startswith("-") for x in rest) or args.count("--apply") > 1 or args.count("--make-parent") > 1:
    sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
src, dst = (os.path.realpath(x) for x in rest)
for p in (src, dst):
    if not under(p, ROOTS): sys.exit(f"ERROR: {p} is not under a Projects folder")
    if under(p, WF): sys.exit(f"ERROR: {p} is inside a workflow folder")
if not os.path.isdir(src): sys.exit(f"ERROR: {src} is not a folder")
if not re.fullmatch(r"v\d+", os.path.basename(dst)): sys.exit(f"ERROR: dest name must be v<number>, got {os.path.basename(dst)}")
if os.path.exists(dst): sys.exit(f"REFUSED: {dst} exists; never overwrite")
par = os.path.dirname(dst); newp = not os.path.isdir(par)
if newp and not mkp: sys.exit(f"ERROR: design folder {par} does not exist (add --make-parent to create it)")
if newp and (os.path.exists(par) or not os.path.isdir(os.path.dirname(par))): sys.exit(f"ERROR: cannot create {par} (only one new level)")
if under(dst, [os.path.normcase(src)]): sys.exit("ERROR: dest is inside src")
n = sum(len(f) for _, _, f in os.walk(src))
if not apply: print(f"DRY OK {src} -> {dst} ({n} files){' (new design folder)' if newp else ''}. Add --apply to move."); sys.exit(0)
if newp: os.mkdir(par)
os.rename(src, dst)
print(f"MOVED {src} -> {dst} ({sum(len(f) for _, _, f in os.walk(dst))} files)")
