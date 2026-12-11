"""Blender half of keychain.py (called by it, not by hand).

job.json: plate triangles (2D mm), color triangles + heights, keychain hole.
Builds:  Body (plate, real keychain hole) + one raised shell per color.
Writes:  STL/<Base> - *.stl, Images/preview_*.png, Work/<Name>_mesh.json, <Base>.blend (unless dry run).

Run: blender -b --factory-startup --python keychain_blender.py -- <job.json>
"""
import bpy, bmesh, json, os, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
NAME, BASE, OUT, T = J["name"], J["base"], J["out"], J["plate_t"]
FIL, HEX = J["filaments"], J["hex"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def mat(n, hx):
    m = bpy.data.materials.new(n); hx = hx.lstrip("#")
    m.diffuse_color = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; return m

def fix_shells(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seen = set()
    for f0 in bm.faces:
        if f0 in seen: continue
        isl, st = [], [f0]; seen.add(f0)
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        if sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in isl) < 0:
            for f in isl: f.normal_flip()

def slab(name, tris, z0, z1, hx):
    bm = bmesh.new()
    for t in tris:
        try: bm.faces.new([bm.verts.new((x, y, z0)) for x, y in t])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); o.data.materials.append(mat(name, hx))
    return o

body = slab("Body", J["body"], 0.0, T, HEX[FIL[0]])
face = [body]; COL = {body.name: FIL[0]}
for c in FIL:
    if c not in J["colors"]: continue
    cj = J["colors"][c]
    o = slab(c if c != FIL[0] else f"{c} art", cj["tris"], T, T + cj["h"], HEX[c]); face.append(o); COL[o.name] = c

# ---------- rounded tops (--round): nested stepped layers joined into the color part ----------
for e in J.get("extras", []):
    o = None if e.get("own") else next((x for x in face if COL[x.name] == e["color"]), None)
    if o is None:                                        # colour only left in extras (--zone): it becomes its own part
        o = slab(e.get("own") or (e["color"] if e["color"] != FIL[0] else f"{e['color']} art"), e["tris"], T, T + e["h"], HEX[e["color"]]); face.append(o); COL[o.name] = e["color"]; continue
    st = slab("tmp_round", e["tris"], T, T + e["h"], HEX[e["color"]])
    if e.get("ztop"):                                    # smooth curved top: lift each top vertex to its height
        from mathutils.kdtree import KDTree               # nearest point, not a rounded-key lookup (float32 verts rounded off the key -> left at base = pits)
        kd = KDTree(len(e["ztop"]))
        for i, (x, y, zz) in enumerate(e["ztop"]): kd.insert((x, y, 0.0), i)
        kd.balance(); miss = 0
        for v in st.data.vertices:
            if abs(v.co.z - (T + e["h"])) < 1e-6:
                _, i, d = kd.find((v.co.x, v.co.y, 0.0))
                if d < 1e-3: v.co.z = T + e["ztop"][i][2]
                else: miss += 1
        if miss: print(f"@@ ztop FAIL: {miss} top verts of a {e['color']} piece got no height")
    bm = bmesh.new(); bm.from_mesh(o.data); bm.from_mesh(st.data); bm.to_mesh(o.data); bm.free()
    me = st.data; bpy.data.objects.remove(st); bpy.data.meshes.remove(me)
if J.get("extras"): print(f"@@ round: {len(J['extras'])} stepped layers added")

# ---------- gem domes (--dome): the flat piece becomes a round gem, sides to the base height, then a dome ----------
import math
def gem(cx, cy, r, z0, z1, dh, seg=256, rings=16):   # seg 256 = same points as the 2D disc cut
    bm = bmesh.new(); prof = [(r, z0), (r, z1)]
    for k in range(1, rings):
        a = (math.pi / 2) * k / rings; prof.append((r * math.cos(a), z1 + dh * math.sin(a)))
    ringv = [[bm.verts.new((cx + rr * math.cos(2 * math.pi * i / seg), cy + rr * math.sin(2 * math.pi * i / seg), zz)) for i in range(seg)] for rr, zz in prof]
    for A, B in zip(ringv, ringv[1:]):
        for i in range(seg): bm.faces.new([A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]])
    bot = bm.verts.new((cx, cy, z0)); top = bm.verts.new((cx, cy, z1 + dh))
    for i in range(seg):
        bm.faces.new([ringv[0][(i + 1) % seg], ringv[0][i], bot]); bm.faces.new([ringv[-1][i], ringv[-1][(i + 1) % seg], top])
    return bm
for d in J.get("domes", []):
    o = next(x for x in face[1:] + face[:1] if COL[x.name] == d["color"])   # the art layer, not the plate (plate may share the colour)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen, kill = set(), None
    for v in bm.verts:                                   # the shell under the gem centre
        if v in seen: continue
        st, comp = [v], [v]; seen.add(v)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y); comp.append(y)
        xs = [c.co.x for c in comp]; ys = [c.co.y for c in comp]
        if min(xs) <= d["x"] <= max(xs) and min(ys) <= d["y"] <= max(ys) and (kill is None or len(comp) < len(kill)): kill = comp
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    g = gem(d["x"], d["y"], d["r"], T, T + d["base"], d["h"])
    tmp = bpy.data.meshes.new("gem"); g.to_mesh(tmp); g.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm); bm.to_mesh(o.data); bm.free()
    print(f"@@ dome {d['color']} at ({d['x']:.2f}, {d['y']:.2f}): removed {len(kill or [])} verts, gem r {d['r']:.2f} top z {T + d['base'] + d['h']:.2f}")

# ---------- checks ----------
def inside(obj, p):
    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get()); d = Vector((0.0123, 0.0071, 1)).normalized()
    n, o = 0, Vector(p)
    for _ in range(80):
        hit = bvh.ray_cast(o, d)
        if hit[0] is None: break
        n += 1; o = hit[0] + d * 1e-4
    return n % 2 == 1
def probe(label, obj, p, want):
    got = inside(obj, p); print(f"@@ probe {label}: {'solid' if got else 'empty'} {'OK' if got == want else 'FAIL'}")
hx, hy, hr = J["hole"]
probe("keychain hole", body, (hx, hy, T / 2), False)
probe("keychain ring", body, (hx + hr + 1.0, hy, T / 2), True)
for o in face[1:]:   # every relief shell sits on the plate: no part floats
    lo = min(v.co.z for v in o.data.vertices)
    print(f"@@ probe {o.name} on plate: z0 {lo:.3f} {'OK' if abs(lo - T) < 1e-4 else 'FAIL'}")

def bm_stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    nm = sum(not e.is_manifold for e in bm.edges); vol = bm.calc_volume(signed=True)
    shells = 0; seen = set()
    for v in bm.verts:
        if v in seen: continue
        shells += 1; st = [v]; seen.add(v)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
    bm.to_mesh(o.data); bm.free()
    return nm, vol, shells

parts = []
for o in face:
    nm, vol, shells = bm_stats(o)
    print(f"@@ part {o.name}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {shells} nonmanifold {nm}")
    if vol <= 0: print(f"@@ probe {o.name} volume: {vol:.1f} FAIL")
    parts.append({"name": o.name, "color": COL[o.name], "nonmanifold": nm,
                  "vertices": [list(v.co) for v in o.data.vertices], "triangles": [[v for v in f.vertices] for f in o.data.polygons]})
json.dump({"parts": parts}, open(os.path.join(OUT, "Work", f"{NAME}_mesh.json"), "w"))

# ---------- STLs ----------
def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
for o in face:
    sel([o]); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - {o.name}.stl"), export_selected_objects=True)
sel(face); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - All.stl"), export_selected_objects=True)

# ---------- previews ----------
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
cam.data.type = 'ORTHO'; scn.camera = cam; cam.data.clip_end = 10000
scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'; scn.display.shading.light = 'STUDIO'
scn.display.shading.show_cavity = True
scn.world = bpy.data.worlds.new("W"); scn.world.color = (0.8, 0.8, 0.82)
scn.render.resolution_x = scn.render.resolution_y = 1000
img = os.path.join(OUT, "Images")
P = [v.co for o in face for v in o.data.vertices]
lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); ctr = (lo + hi) / 2
def shot(fn, direction, pad):
    dv = Vector(direction).normalized()
    cam.location = ctr - dv * 500; cam.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = max(hi - lo) * pad; scn.render.filepath = os.path.join(img, fn); bpy.ops.render.render(write_still=True)
shot("preview_front.png", (0, 0, -1), 1.15)            # top view = what people see
shot("preview_angle.png", (0.45, 0.6, -0.65), 1.35)     # relief depth

if J.get("save_blend"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"))
    print(f"  Saved {os.path.join(OUT, BASE + '.blend')}")
