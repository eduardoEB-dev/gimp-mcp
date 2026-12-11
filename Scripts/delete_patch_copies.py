"""Delete a folder of patch COPIES once they are installed.
usage: python -I delete_patch_copies.py "<patch folder>" "<workflow folder>" [--allow-old <sha12> ...] [--apply]
Every file in the patch folder (flat, no subfolders) must be byte-identical to the same-named file in the workflow
folder, or have a sha256[:12] given with --allow-old (an older, superseded copy). Without --apply: checks only
(prints DRY OK). Patch folder must be under a Projects root and outside workflow folders. Prints DELETED <folder> (<n> files)."""
import hashlib, os, re, shutil, sys

ROOTS = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\Blender\blender-mcp\Projects", r"G:\gimp-mcp\Projects")]
WF = [os.path.normcase(os.path.realpath(p)) for p in (r"G:\gimp-mcp\Projects\Workflow", r"G:\Blender\blender-mcp\Projects\Workflows")]
def under(p, rs): p = os.path.normcase(p); return any(p.startswith(r + os.sep) for r in rs)
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]

args = sys.argv[1:]; apply = False; allow = set(); rest = []; i = 0
while i < len(args):
    x = args[i]
    if x == "--apply" and not apply: apply = True
    elif x == "--allow-old" and i + 1 < len(args) and re.fullmatch(r"[0-9a-f]{12}", args[i + 1]): allow.add(args[i + 1]); i += 1
    elif not x.startswith("-"): rest.append(x)
    else: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
    i += 1
if len(rest) != 2: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
d, w = (os.path.realpath(x) for x in rest)
if not under(d, ROOTS) or under(d, WF): sys.exit(f"ERROR: {d} is not a project folder (or is a workflow folder)")
if not under(w, WF) or not os.path.isdir(w): sys.exit(f"ERROR: {w} is not a workflow folder")
if not os.path.isdir(d): sys.exit(f"ERROR: {d} is not a folder")
names = os.listdir(d); bad = []
if not names: sys.exit(f"ERROR: {d} is empty")
for n in names:
    p = os.path.join(d, n)
    if not os.path.isfile(p): bad.append(f"{n} (folder)"); continue
    h = sha(p); inst = os.path.join(w, n)
    if os.path.isfile(inst) and sha(inst) == h: print(f"SAME {n} {h}")
    elif h in allow: print(f"OLD {n} {h}")
    else: bad.append(f"{n} {h}")
if bad: sys.exit(f"REFUSED: not installed copies: {bad}")
if not apply: print(f"DRY OK {d} ({len(names)} files). Add --apply to delete."); sys.exit(0)
shutil.rmtree(d); print(f"DELETED {d} ({len(names)} files)")
