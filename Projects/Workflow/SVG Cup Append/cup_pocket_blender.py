"""Blender half of cup_insert.py: cut the locator pocket into the bare cup, check the wall, previews.

pocket.json: {name, R, depth, tris [[(u, z) x3]], min_wall}: u = arc mm at the wall, z = 3MF local mm.
Cutter = pocket outline wrapped from r = R-depth (pocket floor) to R+1, Boolean difference on the cup body.
Out: <work>/Work/cup_pocket_mesh.json (indexed), STL/<Name> - Cup Pocketed.stl,
     Images/preview.png + preview_angle.png (bare cup), preview_fit.png (insert seated), preview_insert.png (flat).

Run: blender -b --factory-startup --python cup_pocket_blender.py -- <pocket.json> <work> <body.stl> <seated.stl> <flat.stl>
"""
import bpy, bmesh, json, math, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from indexed_mesh_blender import write_indexed_mesh

JS, WORK, BODY, SEAT, FLAT = map(os.path.abspath, sys.argv[sys.argv.index("--") + 1:][:5])
STEP = 0.6
d = json.load(open(JS))
NAME, R, D = d["name"], d["R"], d["depth"]
bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(n, hx):
    m = bpy.data.materials.new(n); hx = hx.lstrip("#")
    m.diffuse_color = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; return m

def imp(path, name, col):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]; o.name = name; o.data.materials.append(mat(name, col)); return o

# cutter: wrapped prism, dense so it follows the curve
bm = bmesh.new()
for t in d["tris"]:
    bm.faces.new([bm.verts.new((u, z, 0)) for u, z in t])
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges)
for ax in (0, 1):
    lo = min(v.co[ax] for v in bm.verts); hi = max(v.co[ax] for v in bm.verts)
    k = math.floor(lo / STEP) + 1; no = Vector((1, 0, 0)) if ax == 0 else Vector((0, 1, 0))
    while k * STEP < hi:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * (k * STEP), plane_no=no); k += 1
bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
floor_pts = [Vector((sum(v.co.x for v in f.verts) / 3, sum(v.co.y for v in f.verts) / 3)) for f in bm.faces]
for f in bm.faces:
    if f.normal.z < 0: f.normal_flip()
ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = D + 1.0
for v in bm.verts:
    th = v.co.x / R; r = R - D + v.co.z
    v.co = Vector((r * math.sin(th), -r * math.cos(th), v.co.y))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if bm.calc_volume(signed=True) < 0:
    for f in bm.faces: f.normal_flip()
me = bpy.data.meshes.new("cut"); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(cut)

cup = imp(BODY, "Cup", "#E6E6E6")
for solver in ("MANIFOLD", "EXACT"):
    md = cup.modifiers.new("b", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cut
    try: md.solver = solver
    except TypeError: cup.modifiers.remove(md); continue
    bpy.context.view_layer.objects.active = cup; bpy.ops.object.modifier_apply(modifier="b")
    break
print(f"  boolean {solver}: cup tris {len(cup.data.polygons)}")
bm = bmesh.new(); bm.from_mesh(cup.data)
print(f"  cup nonmanifold {sum(not e.is_manifold for e in bm.edges)} vol {bm.calc_volume():.0f}")
# wall left under the pocket: from the floor straight in, distance to the next surface
bvh = BVHTree.FromBMesh(bm); wall = 1e9
for p in floor_pts[::max(1, len(floor_pts) // 400)]:
    th = p.x / R; dirn = Vector((-math.sin(th), math.cos(th), 0)); r0 = R - D - 0.01
    hit = bvh.ray_cast(Vector((r0 * math.sin(th), -r0 * math.cos(th), p.y)), dirn, 30)
    if hit[0] is not None: wall = min(wall, hit[3] + 0.01)
bm.free()
print(f"  wall under pocket min {wall:.2f} mm")
if wall < d["min_wall"]: print(f"ERROR: wall under pocket {wall:.2f} < {d['min_wall']} mm"); sys.exit(1)
bpy.data.objects.remove(cut)
write_indexed_mesh(os.path.join(WORK, "Work", "cup_pocket_mesh.json"), [cup])

def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
sel([cup]); bpy.ops.wm.stl_export(filepath=os.path.join(WORK, "STL", f"{NAME} - Cup Pocketed.stl"), export_selected_objects=True)

scn = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
cam.data.type = 'ORTHO'; scn.camera = cam
scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'
scn.display.shading.light = 'STUDIO'; scn.render.resolution_x = scn.render.resolution_y = 1000
zc = (cup.bound_box[0][2] + cup.bound_box[1][2]) / 2
def shot(fn, loc, rot, sc):
    cam.location = loc; cam.rotation_euler = [math.radians(x) for x in rot]; cam.data.ortho_scale = sc
    scn.render.filepath = os.path.join(WORK, "Images", fn); bpy.ops.render.render(write_still=True)
shot("preview.png", (0, -200, zc + 13.6), (90, 0, 0), 92)
shot("preview_angle.png", (-140, -140, zc + 51.6), (70, 0, -45), 120)
seat = imp(SEAT, "Insert", "#1F3A93")
shot("preview_fit.png", (-140, -140, zc + 51.6), (70, 0, -45), 120)
cup.hide_render = True; seat.hide_render = True
flat = imp(FLAT, "Flat", "#1F3A93")
shot("preview_insert.png", (0, 0, 100), (0, 0, 0), max(flat.dimensions.x, flat.dimensions.y) * 1.15)
