"""Turn a relief cup 3MF (made by cup_append.py) into insert mode: logo printed flat on its own plate,
cup left bare with a shallow locator pocket where the logo sits.

Pop math: each relief shell spans r = R-d .. R+H (d = sink into the wall, 0.2). The insert is those exact
shells unrolled flat (thickness d+H, paint kept), and the pocket is d deep, so a seated insert stands H
above the wall: the same pop as the relief. Bend: flat width = arc at the insert's mid-thickness radius
(R-d+t/2), so it bends back to the pocket angle. Pocket = insert footprint + --pocket-clear per side.

Run: python -I cup_insert.py <src.3mf> <out.3mf> [--dry-run] [--force]   (see SVG_Cup_Append_Workflow.md)
"""
import argparse, glob, json, math, os, re, subprocess, sys, uuid, zipfile
from tempfile import NamedTemporaryFile
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE_GAP = 1.2          # Bambu plate pitch = bed size * 1.2

ap = argparse.ArgumentParser()
ap.add_argument("src", help="cup 3MF with relief art (never modified)")
ap.add_argument("out", help="output 3MF")
ap.add_argument("--object", default="cup", help="name (substring) of the cup object")
ap.add_argument("--name", help="logo name for files and the plate (default: out file name)")
ap.add_argument("--pocket-clear", type=float, default=0.15, help="pocket gap around the insert, mm per side")
ap.add_argument("--min-thick", type=float, default=0.8, help="thinnest insert part, mm (flex to the curve)")
ap.add_argument("--min-wall", type=float, default=1.2, help="cup wall left under the pocket, mm")
ap.add_argument("--keep-cups", type=int, help="keep only the first N cup objects (drop extra colorways and their plates)")
ap.add_argument("--drop-objects", default="", help="object ids to remove first (e.g. duplicate colorway cups), comma list")
ap.add_argument("--cup-extruder", type=int, help="filament slot for the bare cup (e.g. 1 = white)")
ap.add_argument("--work", help="work folder (default: <out folder>\\work\\Insert)")
ap.add_argument("--blender", help="blender.exe")
ap.add_argument("--allow-unpainted", action="store_true", help="accept a relief with no paint (one-color insert)")
ap.add_argument("--dry-run",action="store_true", help="previews + numbers only, no 3MF")
ap.add_argument("--force", action="store_true", help="overwrite out")
a = ap.parse_args()

def die(msg): sys.exit("ERROR: " + msg)

if os.path.abspath(a.out) == os.path.abspath(a.src) and not a.force and not a.dry_run:
    die("out == src: pass --force to overwrite the src in place")
if os.path.exists(a.out) and not a.force and not a.dry_run: die(f"{a.out} exists (--force to overwrite)")
NAME = a.name or re.sub(r"[^\w\- ]", "", os.path.splitext(os.path.basename(a.out))[0]).strip()
WORK = a.work or os.path.join(os.path.dirname(os.path.abspath(a.out)), "work", "Insert")
for d_ in ("Work", "STL", "Images"): os.makedirs(os.path.join(WORK, d_), exist_ok=True)

# ---------- 3MF objects ----------
zin = zipfile.ZipFile(a.src)
cfg = zin.read("Metadata/model_settings.config").decode()
root = zin.read("3D/3dmodel.model").decode()
rels = zin.read("3D/_rels/3dmodel.model.rels").decode()
paths = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root))
DROPX = [x.strip() for x in a.drop_objects.split(",") if x.strip()]
objs = []
for oid, blk in re.findall(r'<object id="(\d+)">(.*?)</object>', cfg, re.S):
    nm = re.search(r'key="name" value="([^"]*)"', blk).group(1)
    if oid in paths and blk.count("<part ") == 1 and a.object.lower() in nm.lower() and oid not in DROPX:
        objs.append((oid, nm, paths[oid].lstrip("/")))
if not objs: die(f'no single-part object matching "{a.object}"')
MODEL = max({o[2] for o in objs}, key=lambda p: zin.getinfo(p).file_size)
CUPS = [o[0] for o in objs if o[2] == MODEL]          # every instance sharing the cup mesh (e.g. two colorways)
m = zin.read(MODEL).decode()
V = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', m), float)
TL = re.findall(r'<triangle ([^/]*)/>', m)
T = np.array([re.findall(r'v[123]="(\d+)"', t) for t in TL], int)
EXTRA = [re.sub(r'\s*v[123]="\d+"', "", t).strip() for t in TL]   # paint etc.
# zero-area slivers (coincident verts left by old Bambu saves): weld their < 1 um edges, drop collapsed tris
_ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
_dg = np.where(_ar < 1e-9)[0]
if len(_dg):
    par = np.arange(len(V))
    def _f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for i in _dg:
        for k in range(3):
            p, q = T[i, k], T[i, (k + 1) % 3]
            if np.linalg.norm(V[p] - V[q]) < 1e-3: par[_f(q)] = _f(p)
    T = np.vectorize(_f)(T)
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    _, inv_, cnt_ = np.unique(np.sort(T, 1), axis=0, return_inverse=True, return_counts=True)
    ok &= cnt_[inv_.ravel()] == 1
    print(f"repaired {len(_dg)} zero-area sliver(s): dropped {(~ok).sum()} collapsed tris")
    T = T[ok]; EXTRA = [x for x, o in zip(EXTRA, ok) if o]
print(f"cup: objects {CUPS} ({MODEL}), {len(V)} verts {len(T)} tris")

# ---------- split body / relief shells ----------
e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
_, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V))), directed=False)
tlab = lab[T[:, 0]]
body_lab = np.bincount(tlab).argmax()
rel = tlab != body_lab
if not rel.any(): die("cup has no relief shells (run cup_append.py first)")
TB, TR = T[~rel], T[rel]
VB = V[np.unique(TB)]
ri = np.unique(TR); VR = V[ri]
# cup axis: Bambu re-saves can re-center the mesh (axis off origin), so fit a circle to the front wall at the art
s = (VB[:, 2] > VR[:, 2].min()) & (VB[:, 2] < VR[:, 2].max()) & (np.abs(VB[:, 0]) < 25) & (VB[:, 1] < 0)
W = VB[s]; W = W[np.hypot(W[:, 0], W[:, 1]) > np.hypot(W[:, 0], W[:, 1]).max() - 1.0]
A = np.c_[2 * W[:, 0], 2 * W[:, 1], np.ones(len(W))]
(ax, ay, c), *_ = np.linalg.lstsq(A, W[:, 0] ** 2 + W[:, 1] ** 2, rcond=None)
R = math.sqrt(c + ax ** 2 + ay ** 2)
fit = np.abs(np.hypot(W[:, 0] - ax, W[:, 1] - ay) - R).max()
print(f"cup axis at x {ax:.3f} y {ay:.3f}, wall R {R:.3f} (fit err {fit:.3f} mm, {len(W)} verts)")
if fit > 0.05: die("front wall is not a clean cylinder at the art")
V = V - [ax, ay, 0]; VR = V[ri]                       # work about the axis; shifted back when writing
r = np.hypot(VR[:, 0], VR[:, 1]); th = np.arctan2(VR[:, 0], -VR[:, 1])
if (VR[:, 1] >= 0).any() or r.min() < R - 0.6 or r.max() > R + 2.5:
    die(f"relief shells are not on the cup front (r {r.min():.2f}..{r.max():.2f}, wall {R:.2f})")
D = R - r.min()                                      # sink into the wall = pocket depth
w = r - (R - D)                                      # height above pocket floor
rv = {v: i for i, v in enumerate(ri)}
shell_t = {l: w[[rv[v] for v in np.unique(T[tlab == l])]].max() for l in np.unique(tlab[rel])}
tmin = min(shell_t.values())
RN = R - D + tmin / 2                                # neutral fiber of the thinnest part
print(f"wall R {R:.3f}, pocket depth {D:.3f}, {len(shell_t)} shells, {len(TR)} tris")
pops = {}
for i in np.where(rel)[0]:
    k = re.search(r'paint_color="([^"]*)"', EXTRA[i]); k = k.group(1) if k else "-"
    pops[k] = max(pops.get(k, 0), w[[rv[v] for v in T[i]]].max())
for k, t in sorted(pops.items(), key=lambda x: -x[1]):
    print(f"  paint {k}: insert {t:.3f} mm thick ({t / 0.2:.1f} layers @0.2), seated pop {t - D:.3f} mm above wall (= relief pop)")
if list(pops) == ["-"] and not a.allow_unpainted:
    sib = glob.glob(os.path.join(os.path.dirname(os.path.abspath(a.src)), "* - Painted.3mf"))
    die("relief has no paint, the insert would print one color. Use the painted 3MF"
        + (f" ({sib[0]})" if sib else " (run SVG Cup Paint first)") + ", or --allow-unpainted")
if tmin < a.min_thick - 1e-3: die(f"thinnest insert part {tmin:.2f} mm < --min-thick {a.min_thick}")

# ---------- flat insert (unrolled shells, paint kept) ----------
F = np.c_[th * RN, VR[:, 2], w]
cx, cy = (F[:, 0].min() + F[:, 0].max()) / 2, (F[:, 1].min() + F[:, 1].max()) / 2
IH = F[:, 2].max()
F -= [cx, cy, IH / 2]                                # Bambu style: mesh centered, item z = half height
FT = np.vectorize(rv.get)(TR)
IW, IL = np.ptp(F[:, 0]), np.ptp(F[:, 1])
print(f"insert: {IW:.2f} x {IL:.2f} mm flat, {IH:.2f} mm max thick, bend factor {RN / R:.5f} (arc at r {RN:.3f})")

# ---------- pocket footprint ----------
bot = [i for i, t in enumerate(TR) if np.all(w[[rv[v] for v in t]] < 0.01)]
P = np.c_[th * R, VR[:, 2]]
foot = unary_union([Polygon(P[[rv[v] for v in TR[i]]]).buffer(1e-4) for i in bot]).buffer(-1e-4)
pocket = foot.buffer(a.pocket_clear, join_style="mitre", mitre_limit=3)
polys = []
for p in getattr(pocket, "geoms", [pocket]):
    polys.append(Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 2.0]))   # tiny islands: no
pocket = unary_union(polys)
ptris = [list(t.exterior.coords)[:3] for t in
         shapely.constrained_delaunay_triangles(shapely.segmentize(pocket.simplify(0.012), 0.35)).geoms]
print(f"pocket: {pocket.bounds[2] - pocket.bounds[0]:.2f} x {pocket.bounds[3] - pocket.bounds[1]:.2f} mm (arc at wall), "
      f"{foot.area:.0f} mm2 logo, clear {a.pocket_clear} mm/side, {len(getattr(pocket, 'interiors', [])) if pocket.geom_type == 'Polygon' else '-'} islands kept")

STL_DT = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("x", "<u2")])
def write_stl(path, V_, T_):
    rec = np.zeros(len(T_), dtype=STL_DT); rec["v"] = V_[T_].astype("<f4")
    with open(path, "wb") as f: f.write(b"\0" * 80 + np.uint32(len(T_)).tobytes() + rec.tobytes())

body_stl = os.path.join(WORK, "Work", "cup_body.stl"); write_stl(body_stl, V, TB)
seat_stl = os.path.join(WORK, "Work", "insert_seated.stl"); write_stl(seat_stl, V, TR)
flat_stl = os.path.join(WORK, "STL", f"{NAME} - Insert.stl"); write_stl(flat_stl, F, FT)
jt = os.path.join(WORK, "Work", "pocket.json")
json.dump({"name": NAME, "R": R, "depth": D, "tris": ptris, "min_wall": a.min_wall}, open(jt, "w"))

blender = a.blender or (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe")) or [None])[-1]
if not blender: die("blender.exe not found (--blender)")
res = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                      os.path.join(HERE, "cup_pocket_blender.py"), "--", jt, WORK, body_stl, seat_stl, flat_stl],
                     capture_output=True, text=True)
for ln in res.stdout.splitlines():
    if ln.startswith(("  ", "Saved", "ERROR")) or "Error" in ln: print(ln)
if res.returncode: die("blender failed:\n" + res.stdout[-3000:] + res.stderr[-3000:])
with open(os.path.join(WORK, "Work", "cup_pocket_mesh.json")) as f: mesh = json.load(f)
CV, CT = np.asarray(mesh["vertices"], float) + [ax, ay, 0], np.asarray(mesh["triangles"], int)
# ngon triangulation can put the same sliver "ear" (3 near-collinear rim verts) on both the wall and the pocket
# side wall, opposite winding: a zero-volume fin that makes 4-face edges. Drop both copies.
_, inv_, cnt_ = np.unique(np.sort(CT, 1), axis=0, return_inverse=True, return_counts=True)
dup = cnt_[inv_.ravel()] > 1
if dup.any(): CT = CT[~dup]; print(f"pocket rim: dropped {dup.sum() // 2} doubled sliver pair(s)")
# body paint: the boolean remeshes the cup, so copy each new triangle's paint from the nearest old body triangle.
# Split-triangle codes (len > 2) only fit their own triangle: use the nearest single-color code instead.
BX = None
bi = [i for i in np.where(~rel)[0] if EXTRA[i]]
if bi:
    from scipy.spatial import cKDTree
    simple = np.array([i for i in np.where(~rel)[0]
                       if len(re.search(r'paint_color="([^"]*)"', EXTRA[i] or 'paint_color=""').group(1)) in (1, 2)
                       or not EXTRA[i]])
    tree = cKDTree(V[T[simple]].mean(1) + [ax, ay, 0])
    d, nn = tree.query(CV[CT].mean(1), k=1)
    BX = [EXTRA[simple[k]] if dd < 0.5 else "" for k, dd in zip(nn, d)]
    print(f"body paint: kept on {sum(1 for x in BX if x)} of {len(CT)} cup tris ({len(bi)} painted before)")

if a.dry_run: sys.exit(f"dry run: previews in {os.path.join(WORK, 'Images')}")

# ---------- write 3MF ----------
def vxml(V_): return "".join(f'     <vertex x="{p:.9g}" y="{q:.9g}" z="{t:.9g}"/>\n' for p, q, t in V_)
def txml(T_, X=None):
    return "".join(f'     <triangle v1="{p}" v2="{q}" v3="{t}"' + (f" {X[i]}" if X is not None and X[i] else "") + "/>\n"
                   for i, (p, q, t) in enumerate(T_))

edits = {}
i = m.index("<vertices>") + len("<vertices>\n"); j = m.rindex("\n", 0, m.index("</vertices>")) + 1; m = m[:i] + vxml(CV) + m[j:]
i = m.index("<triangles>") + len("<triangles>\n"); j = m.rindex("\n", 0, m.index("</triangles>")) + 1; m = m[:i] + txml(CT, BX) + m[j:]
edits[MODEL] = m
for oid in CUPS:
    i = cfg.index(f'<object id="{oid}">'); j = cfg.index("</object>", i)
    cfg = cfg[:i] + re.sub(r'face_count="\d+"', f'face_count="{len(CT)}"', cfg[i:j]) + cfg[j:]

# insert model file (one mesh, one object per cup instance)
nums = [int(n) for n in re.findall(r"object_(\d+)\.model", " ".join(zin.namelist()))]
IMODEL = f"3D/Objects/object_{max(nums + [0]) + 1}.model"
head = m[:m.index("<resources>") + len("<resources>\n")]
EX = [EXTRA[i] for i in np.where(rel)[0]]
# sub-mesh ids are global in Bambu (a reused id loads another object's mesh): take a fresh one
SUB = max(int(x) for x in re.findall(r'(?:object id|objectid|part id|object_id" value)="(\d+)"', root + cfg)) + 1
edits[IMODEL] = (head + f'  <object id="{SUB}" p:UUID="{uuid.uuid4()}" type="model">\n   <mesh>\n    <vertices>\n' + vxml(F) +
                 "    </vertices>\n    <triangles>\n" + txml(FT, EX) + "    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n")
nrel = len(re.findall(r"<Relationship ", rels)) + 1
edits["3D/_rels/3dmodel.model.rels"] = rels.replace("</Relationships>",
    f' <Relationship Target="/{IMODEL}" Id="rel-{nrel}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')

# --keep-cups: drop the other cup instances (extra colorways) and any plate left empty
DROP = (CUPS[a.keep_cups:] if a.keep_cups else []) + DROPX
CUPS = CUPS[:a.keep_cups] if a.keep_cups else CUPS
for oid in DROP:
    cfg = re.sub(rf'\n\s*<object id="{oid}">.*?</object>', "", cfg, count=1, flags=re.S)
    cfg = re.sub(rf'\n\s*<model_instance>\s*<metadata key="object_id" value="{oid}"/>.*?</model_instance>', "", cfg, flags=re.S)
    cfg = re.sub(rf'\n\s*<assemble_item object_id="{oid}" [^\n]*', "", cfg)
    root = re.sub(rf'\n\s*<object id="{oid}" [^>]*>.*?</object>', "", root, count=1, flags=re.S)
    root = re.sub(rf'\n\s*<item objectid="{oid}" [^\n]*', "", root)
if DROP: print(f"dropped object(s) {DROP}, kept cup(s) {CUPS}")
if a.cup_extruder:
    for oid in CUPS:
        i = cfg.index(f'<object id="{oid}">'); j = cfg.index("<part ", i)
        cfg = cfg[:i] + re.sub(r'key="extruder" value="\d+"', f'key="extruder" value="{a.cup_extruder}"', cfg[i:j]) + cfg[j:]
    print(f"cup filament slot -> {a.cup_extruder}")

# plates: renumber after drops, new one after the last; Bambu lays plates in a grid of ceil(sqrt(n)) columns
ps = json.loads(zin.read("Metadata/project_settings.config").decode())
pa = np.array([[float(x) for x in p.split("x")] for p in ps["printable_area"]])
BW, BH = np.ptp(pa[:, 0]), np.ptp(pa[:, 1])
blocks = re.findall(r"[ \t]*<plate>.*?</plate>\n", cfg, re.S)
n0 = len(blocks)
keep = [k for k, b in enumerate(blocks) if "<model_instance>" in b]
n = len(keep)
def origin(k, cols): return np.array([(k % cols) * BW * PLATE_GAP, -(k // cols) * BH * PLATE_GAP])
c0, c1 = math.ceil(math.sqrt(n0)), math.ceil(math.sqrt(n + 1))
THUMBS = ("plate_{}.png", "plate_{}_small.png", "plate_no_light_{}.png", "top_{}.png", "pick_{}.png")
rename = {f"Metadata/{t.format(k + 1)}": None for k in range(n0) if k not in keep for t in THUMBS}
newblocks = []
for nk, k in enumerate(keep):
    b = blocks[k]; sh = origin(nk, c1) - origin(k, c0)
    if np.any(sh):
        for oid in re.findall(r'key="object_id" value="(\d+)"', b):
            def mv(mt):
                v = mt.group(2).split(); v[9] = f"{float(v[9]) + sh[0]:.9g}"; v[10] = f"{float(v[10]) + sh[1]:.9g}"
                return mt.group(1) + " ".join(v) + '"'
            root = re.sub(rf'(<item objectid="{oid}"[^>]*?transform=")([^"]+)"', mv, root)
    if nk != k:
        b = b.replace(f'"plater_id" value="{k + 1}"', f'"plater_id" value="{nk + 1}"')
        for t in THUMBS:
            b = b.replace(f"Metadata/{t.format(k + 1)}", f"Metadata/{t.format(nk + 1)}")
            rename[f"Metadata/{t.format(k + 1)}"] = f"Metadata/{t.format(nk + 1)}"
        print(f"plate {k + 1} -> {nk + 1}")
    newblocks.append(b)
po = origin(n, c1) + [BW / 2, BH / 2]
if "Metadata/filament_sequence.json" in zin.namelist():
    fs = json.loads(zin.read("Metadata/filament_sequence.json"))
    tpl = next(iter(fs.values()), {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []})
    edits["Metadata/filament_sequence.json"] = json.dumps({f"plate_{k + 1}": fs.get(f"plate_{keep[k] + 1}", tpl) if k < n else tpl
                                                           for k in range(n + 1)}, separators=(",", ":"))
ids = [int(x) for x in re.findall(r'(?:object id|objectid|part id|object_id" value)="(\d+)"', root + cfg)]
nid = max(ids + [SUB]) + 1
idf = max([int(x) for x in re.findall(r'identify_id" value="(\d+)"', cfg)] + [0])
fm = re.search(r'\s*<metadata key="filament_map_mode"[^\n]*\n(\s*<metadata key="filament_maps"[^\n]*\n)?', blocks[0])
new_obj, new_inst, new_asm, new_res, new_items = "", "", "", "", ""
gap = 5.0
# generic names (no brand/character names in releases); a second run on the same file gets " 2"
PNAME = "Snap-In Logo" + (" 2" if 'plater_name" value="Snap-In Logo"' in cfg else "")
INAME = ("Logo 2 Insert" if 'value="Logo Insert"' in cfg else "Logo Insert")   # must end in "Insert" (optimize + check_insert key on it)
for k, _ in enumerate(CUPS):
    oid = nid + k
    pos = po + [0, (k - (len(CUPS) - 1) / 2) * (IL + gap)]
    tf = f"1 0 0 0 1 0 0 0 1 {pos[0]:.9g} {pos[1]:.9g} {IH / 2:.9g}"
    new_res += (f'  <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n'
                f'    <component p:path="/{IMODEL}" objectid="{SUB}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                f'   </components>\n  </object>\n')
    new_items += f'  <item objectid="{oid}" p:UUID="{uuid.uuid4()}" transform="{tf}" printable="1"/>\n'
    new_obj += (f'  <object id="{oid}">\n    <metadata key="name" value="{INAME}"/>\n    <metadata key="extruder" value="1"/>\n'
                f'    <metadata face_count="{len(FT)}"/>\n    <part id="{SUB}" subtype="normal_part" uuid="{uuid.uuid4()}">\n'
                f'      <metadata key="name" value="{INAME}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                f'      <metadata key="source_file" value="{INAME}.stl"/>\n      <metadata key="source_object_id" value="0"/>\n'
                f'      <metadata key="source_volume_id" value="0"/>\n      <metadata key="source_offset_x" value="0"/>\n'
                f'      <metadata key="source_offset_y" value="0"/>\n      <metadata key="source_offset_z" value="{IH / 2:.9g}"/>\n'
                f'      <mesh_stat face_count="{len(FT)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
                f'    </part>\n  </object>\n')
    new_inst += (f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n'
                 f'      <metadata key="identify_id" value="{idf + 11 * (k + 1)}"/>\n    </model_instance>\n')
    new_asm += (f'   <assemble_item object_id="{oid}" instance_id="0" transform="{tf}" offset="0 0 0" />\n'
                f'   <assemble_item object_id="{oid}" volume_id="0" transform="1 0 0 0 1 0 0 0 1 0 0 0" />\n')
plate = (f'  <plate>\n    <metadata key="plater_id" value="{n + 1}"/>\n    <metadata key="plater_name" value="{PNAME}"/>\n'
         f'    <metadata key="locked" value="false"/>\n' + (fm.group(0).lstrip("\n") if fm else "") + new_inst + "  </plate>\n")
i = cfg.index(blocks[0]); j = cfg.index(blocks[-1]) + len(blocks[-1])
cfg = cfg[:i] + new_obj + "".join(newblocks) + plate + cfg[j:]
if "</assemble>" in cfg: cfg = cfg.replace("  </assemble>", new_asm + "  </assemble>")
root = root.replace(" </resources>", new_res + " </resources>").replace(" </build>", new_items + " </build>")
edits["Metadata/model_settings.config"] = cfg
edits["3D/3dmodel.model"] = root
print(f"plate {n + 1} '{PNAME}': {len(CUPS)} insert(s) at {po[0]:.1f},{po[1]:.1f}")

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with NamedTemporaryFile(dir=os.path.join(WORK, "Work"), suffix=".3mf", delete=False) as staged:   # cancelled runs leave junk in work, not next to out
    tmp = staged.name
try:
    with zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zin.infolist():
            nm_ = rename.get(it.filename, it.filename)
            if nm_ is None: continue                        # thumbnail of a dropped plate
            data = edits.pop(it.filename).encode() if it.filename in edits else zin.read(it)
            zo.writestr(zipfile.ZipInfo(nm_, it.date_time), data, compress_type=zipfile.ZIP_DEFLATED)
        for fn, txt in edits.items(): zo.writestr(fn, txt.encode(), compress_type=zipfile.ZIP_DEFLATED)
    sys.stdout.flush()
    if subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_3mf.py"), tmp]).returncode:
        die("staged 3MF did not pass validation. Destination kept as-is.")
    import shutil; shutil.move(tmp, a.out)                 # work may be on another drive
finally:
    if os.path.exists(tmp): os.unlink(tmp)
print(f"wrote {a.out}")
