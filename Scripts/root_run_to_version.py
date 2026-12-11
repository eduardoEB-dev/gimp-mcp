"""Move a run that sits loose in a design folder's root (Images, STL, Work, *.3mf, *.blend, *.blend1) into <design>\\vN.
usage: python -I root_run_to_version.py "<design folder>" vN [--apply]
Without --apply: checks only (prints DRY OK). Never deletes or overwrites: vN must not exist; refuses if the root
has any other loose file; only under a Projects root, never a workflow folder. Prints MOVED <n> item(s) -> <dest> (<files> files)."""
import os, re, sys

ROOTS = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\Blender\blender-mcp\Projects", r"G:\gimp-mcp\Projects")]
WF = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\gimp-mcp\Projects\Workflow", r"G:\Blender\blender-mcp\Projects\Workflows")]
def under(p, rs): p = os.path.normcase(p); return any(p.startswith(r + os.sep) for r in rs)

args = sys.argv[1:]; apply = "--apply" in args; rest = [x for x in args if x != "--apply"]
if len(rest) != 2 or any(x.startswith("-") for x in rest) or args.count("--apply") > 1:
    sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
d, ver = os.path.realpath(rest[0]), rest[1]
if not under(d, ROOTS) or under(d, WF): sys.exit(f"ERROR: {d} is not a project folder (or is a workflow folder)")
if not os.path.isdir(d): sys.exit(f"ERROR: {d} is not a folder")
if not re.fullmatch(r"v\d+", ver): sys.exit(f"ERROR: version must be v<number>, got {ver}")
dst = os.path.join(d, ver)
if os.path.exists(dst): sys.exit(f"REFUSED: {dst} exists; never overwrite")
items, other = [], []
for n in sorted(os.listdir(d)):
    p = os.path.join(d, n)
    if os.path.isdir(p) and n in ("Images", "STL", "Work"): items.append(n)
    elif os.path.isfile(p) and n.lower().endswith((".3mf", ".blend", ".blend1")): items.append(n)
    elif os.path.isdir(p) and re.fullmatch(r"v\d+", n): continue
    else: other.append(n)
if other: sys.exit(f"REFUSED: unexpected items in {d}: {other}")
if not items: sys.exit(f"ERROR: no loose run in {d}")
nf = sum(len(f) for i in items for _, _, f in os.walk(os.path.join(d, i))) + sum(1 for i in items if os.path.isfile(os.path.join(d, i)))
if not apply: print(f"DRY OK {items} -> {dst} ({nf} files). Add --apply to move."); sys.exit(0)
os.makedirs(dst)
for i in items: os.rename(os.path.join(d, i), os.path.join(dst, i))
print(f"MOVED {len(items)} item(s) -> {dst} ({sum(len(f) for _, _, f in os.walk(dst))} files)")
