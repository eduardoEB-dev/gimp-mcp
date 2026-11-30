"""Fix degenerate faces + duplicate verts + scale + ground_z on the cup, re-export."""
import bpy, os, bmesh, json

BASE = r"G:\gimp-mcp\Projects\Spurs\Final\SpursV2Cup"
STL  = os.path.join(BASE, "Work", "cup_preview.stl")
OUT  = os.path.join(BASE, "Work", "cup_preview_fixed.stl")

# Clear scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)

# Import
bpy.ops.wm.stl_import(filepath=STL, global_scale=0.001)
cup = bpy.context.view_layer.objects.active
cup.name = "Cup"

mesh = cup.data
before = {"verts": len(mesh.vertices), "faces": len(mesh.polygons)}

# 1) Merge by distance (duplicate verts)
bm = bmesh.new(); bm.from_mesh(mesh)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)  # 0.5 mm
bm.to_mesh(mesh); bm.free()

# 2) Remove degenerate faces (zero area)
bm = bmesh.new(); bm.from_mesh(mesh)
# Select zero-area faces and delete
degen = [f for f in bm.faces if f.calc_area() < 1e-8]
bmesh.ops.delete(bm, geom=degen, context="FACES")
# Cleanup: remove dangling loose verts
loose = [v for v in bm.verts if len(v.link_faces) == 0]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
# Merge any remaining near-duplicate verts created by the face removal
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
bm.to_mesh(mesh); bm.free()
bpy.data.meshes.update()

# 3) Recalculate normals outward
bm = bmesh.new(); bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(mesh); bm.free()
bpy.data.meshes.update()

# 4) Apply scale
bpy.context.view_layer.objects.active = cup
cup.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# 5) Move to ground z=0
zmin = min(v.co.z for v in mesh.vertices)
cup.location.z -= zmin
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

after = {
    "verts": len(mesh.vertices),
    "faces": len(mesh.polygons),
    "zmin": min(v.co.z for v in mesh.vertices),
    "zmax": max(v.co.z for v in mesh.vertices),
}
print(json.dumps({"before": before, "after": after}, indent=2))

# Export
bpy.ops.wm.stl_export(filepath=OUT, export_selected_objects=True)
print("EXPORTED", OUT, os.path.getsize(OUT))
