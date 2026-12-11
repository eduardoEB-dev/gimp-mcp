"""Placement check render (NOT ads): sharp, plain bg, ortho. Shows 3MF modifier/SVG paint regions
(e.g. white cross) on the print part, assembled with the face parts from a .blend.

Run:
  blender -b --factory-startup --python placement_check.py -- <3mf> <blend> <out_dir> [--print "Casing print" --assembled "Casing assembly"]

- 3MF: object with modifier_part(s) (painted SVG/text) = print part. Its normal parts render in their
  extruder color; each modifier = (part ∩ modifier) in modifier's extruder color. Tiny normal parts
  (<2% faces, e.g. biscuits) skipped.
- blend: <print> and <assembled> = same mesh in print vs assembled pose -> exact map (fit error printed, must be ~0).
  Other visible blend meshes = face parts; colored by matching 3MF part name -> extruder -> filament color.
- Out: front.png, front_no_face.png, three_quarter.png, side_low.png. LOOK at them before reporting.
"""
import bpy, zipfile, re, sys, os, json
import numpy as np
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:]
TMF, BLEND, OUT = a[0], a[1], a[2]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
PRINT, ASSY = opt("--print", "Casing print"), opt("--assembled", "Casing assembly")
os.makedirs(OUT, exist_ok=True)

z = zipfile.ZipFile(TMF)
top = z.read("3D/3dmodel.model").decode()
cfg = z.read("Metadata/model_settings.config").decode()
fil = json.loads(z.read("Metadata/project_settings.config"))["filament_colour"]

# part info: id -> (name, subtype, extruder, faces); object -> parts
objs = {}
for om in re.finditer(r'<object id="(\d+)">(.*?)</object>', cfg, re.S):
    oext = int((re.search(r'key="extruder" value="(\d+)"', om.group(2).split("<part")[0]) or [0, 1])[1])
    parts = []
    for pm in re.finditer(r'<part id="(\d+)" subtype="(\w+)".*?</part>', om.group(2), re.S):
        b = pm.group(0)
        nm = re.search(r'key="name" value="([^"]+)"', b)[1]
        ex = re.search(r'key="extruder" value="(\d+)"', b); fc = re.search(r'face_count="(\d+)"', b)
        parts.append(dict(id=pm[1], sub=pm[2], name=nm, ext=int(ex[1]) if ex else oext, faces=int(fc[1]) if fc else 0))
    objs[om[1]] = parts
name_ext = {p["name"]: p["ext"] for ps in objs.values() for p in ps}
tgt = [ps for ps in objs.values() if any(p["sub"] == "modifier_part" for p in ps)]
assert tgt, "no modifier_part in 3MF: nothing painted to check"
tgt = tgt[0]

comp = {}
for c in re.finditer(r'<component p:path="([^"]+)" objectid="(\d+)"[^>]*transform="([^"]+)"', top):
    comp[c[2]] = (c[1].lstrip("/"), list(map(float, c[3].split())))
_cache = {}
def mesh_of(oid):
    path, t = comp[oid]
    if path not in _cache:
        _cache[path] = z.read(path).decode()
    body = re.search(rf'<object id="{oid}"[^>]*>(.*?)</object>', _cache[path], re.S)[1]
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', body), int)
    return v @ np.array(t[:9]).reshape(3, 3) + np.array(t[9:]), f

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
P, A = bpy.data.objects[PRINT], bpy.data.objects[ASSY]
pv = np.array([P.matrix_world @ v.co for v in P.data.vertices]); av = np.array([A.matrix_world @ v.co for v in A.data.vertices])
assert len(pv) == len(av), "print/assembled meshes differ"
X = np.hstack([pv, np.ones((len(pv), 1))]); sol = np.linalg.lstsq(X, av, rcond=None)[0]
err = np.abs(X @ sol - av).max(); print("MAP ERR", err); assert err < 1e-3
MAP = Matrix([[*sol[:3, i], sol[3, i]] for i in range(3)] + [[0, 0, 0, 1]])

face = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render and o not in (P, A)]
for o in sc.objects:
    if o.type == 'MESH' and o not in face:
        o.hide_render = o.hide_viewport = True

def new(name, oid):
    v, f = mesh_of(oid)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.matrix_world = MAP
    return o
def boolean(o, cutter, op):
    m = o.modifiers.new("b", 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'

big = max(p["faces"] for p in tgt if p["sub"] == "normal_part")
normals = [(p, new("N_" + p["name"], p["id"])) for p in tgt if p["sub"] == "normal_part" and p["faces"] >= 0.02 * big]
paints = []
for p in tgt:
    if p["sub"] != "modifier_part":
        continue
    cut = new("M_" + p["name"], p["id"]); cut.hide_render = cut.hide_viewport = True
    for np_, no in normals:
        w = no.copy(); w.data = no.data.copy(); w.modifiers.clear(); sc.collection.objects.link(w); w.name = f"P_{p['name']}_{np_['name']}"
        boolean(w, cut, 'INTERSECT'); paints.append((p, w))
        boolean(no, cut, 'DIFFERENCE')

def mat(hexc):
    h = hexc.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    m = bpy.data.materials.new(hexc); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.5
    return m
def color(o, ext):
    o.data.materials.clear(); o.data.materials.append(mat(fil[ext - 1]))
for p, o in normals + paints:
    color(o, p["ext"])
for o in face:
    if o.name in name_ext:
        color(o, name_ext[o.name])
    else:
        print("WARN no 3MF part named", o.name, "- keeping blend material")

dg = bpy.context.evaluated_depsgraph_get()
for p, o in paints:
    n = len(o.evaluated_get(dg).data.vertices)
    print("PAINT", p["name"], "verts", n, "" if n else "<- EMPTY: modifier misses the part")

# scene: plain bg, no DOF, ortho
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in eng else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = sc.render.resolution_y = 1200
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.85, 0.85, 1)
for o in [o for o in sc.objects if o.type in ('LIGHT', 'CAMERA')]:
    bpy.data.objects.remove(o)
for rot, e in (((0.5, 0.3, 0.4), 3), ((-0.6, -0.4, 2.5), 1.5)):
    l = bpy.data.objects.new("L", bpy.data.lights.new("L", 'SUN')); l.data.energy = e; l.rotation_euler = rot; sc.collection.objects.link(l)

vis = face + [o for _, o in normals]
pts = [o.matrix_world @ Vector(c) for o in vis for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
center, size = (lo + hi) / 2, max(hi - lo)
# front = direction from assembled part toward face parts
fc = sum((o.matrix_world @ Vector(c) for o in face for c in o.bound_box), Vector()) / (8 * len(face)) if face else hi
fwd = (fc - (sum((A.matrix_world @ Vector(c) for c in A.bound_box), Vector()) / 8))
ax = max(range(3), key=lambda i: abs(fwd[i])); F = Vector([0, 0, 0]); F[ax] = 1 if fwd[ax] > 0 else -1
up = Vector((0, 1, 0)) if ax == 2 else Vector((0, 0, 1)); side = F.cross(up)

cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.clip_end = 10 * size + 1000
def shoot(name, d, hide_face=False):
    for o in face:
        o.hide_render = hide_face
    loc = center + d.normalized() * (5 * size + 100)
    zc = (loc - center).normalized(); xc = up.cross(zc).normalized(); yc = zc.cross(xc)
    cam.location = loc; cam.rotation_euler = Matrix((xc, yc, zc)).transposed().to_euler()
    cam.data.ortho_scale = size * 1.35
    sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
shoot("front", F)
shoot("front_no_face", F, True)
shoot("three_quarter", F + 0.6 * side - 0.5 * up)
shoot("side_low", 0.35 * F + side - 0.2 * up)  # low side view: shows face standoff over paint
print("DONE", OUT)
