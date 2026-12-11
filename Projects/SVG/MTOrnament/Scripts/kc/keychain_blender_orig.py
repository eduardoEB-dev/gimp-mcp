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
