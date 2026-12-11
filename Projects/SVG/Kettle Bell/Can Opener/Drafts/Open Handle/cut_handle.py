import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

source, dest = map(Path, sys.argv[sys.argv.index("--") + 1:])
base = "KettleBell Can Opener"
ring = json.loads((dest / "opening.json").read_text())
n = len(ring)
verts = [(x, y, z) for z in (-1, 6) for x, y in ring]
faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
faces += [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]
mesh = bpy.data.meshes.new("Handle cutter")
mesh.from_pydata(verts, [], faces)
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.triangulate(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
cutter = bpy.data.objects.new("Handle cutter", mesh)
bpy.context.collection.objects.link(cutter)
body = bpy.data.objects["Body"]
modifier = body.modifiers.new("Handle opening", "BOOLEAN")
modifier.operation = "DIFFERENCE"
modifier.solver = "EXACT"
modifier.object = cutter
bpy.context.view_layer.objects.active = body
assert bpy.ops.object.modifier_apply(modifier=modifier.name) == {"FINISHED"}
bpy.data.objects.remove(cutter, do_unlink=True)
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.triangulate(bm, faces=list(bm.faces))
assert all(edge.is_manifold for edge in bm.edges)
assert bm.calc_volume(signed=True) > 0
bm.to_mesh(body.data)
bm.free()
body.data.update()
bpy.context.view_layer.update()
center = Vector((sum(x for x, _ in ring)/n, sum(y for _, y in ring)/n, -1))
for name in ("Body", "Black art", "White"):
    tree = BVHTree.FromObject(bpy.data.objects[name], bpy.context.evaluated_depsgraph_get())
    assert tree.ray_cast(center, Vector((0, 0, 1)))[0] is None, name
print("Handle probe: clear through all three model parts")

model_path = "3D/Objects/object_1.model"
core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
production = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("", core)
ET.register_namespace("p", production)
def tag(name):
    return f"{{{core}}}{name}"
with zipfile.ZipFile(source / f"{base}.3mf") as original:
    model = ET.fromstring(original.read(model_path))
    body_xml = model.find(f".//{tag('object')}[@id='1']/{tag('mesh')}")
    assert body_xml is not None
    body_xml.clear()
    vertices = ET.SubElement(body_xml, tag("vertices"))
    for vertex in body.data.vertices:
        ET.SubElement(vertices, tag("vertex"), {
            axis: f"{value:.6f}" for axis, value in zip("xyz", vertex.co)
        })
    triangles = ET.SubElement(body_xml, tag("triangles"))
    for face in body.data.polygons:
        ET.SubElement(triangles, tag("triangle"), {
            f"v{i}": str(vertex) for i, vertex in enumerate(face.vertices, 1)
        })
    config_path = "Metadata/model_settings.config"
    config = ET.fromstring(original.read(config_path))
    parts = config.findall(".//object/part")
    stat = parts[0].find("mesh_stat")
    assert parts[0].find("metadata[@key='name']").get("value") == "Body"
    stat.set("face_count", str(len(triangles)))
    total = sum(int(part.find("mesh_stat").get("face_count")) for part in parts)
    config.find(".//object/metadata[@face_count]").set("face_count", str(total))
    updated = {model_path: ET.tostring(model, encoding="utf-8", xml_declaration=True),
               config_path: ET.tostring(config, encoding="utf-8", xml_declaration=True)}
    with zipfile.ZipFile(dest / f"{base}.3mf", "w", zipfile.ZIP_DEFLATED) as result:
        for entry in original.infolist():
            result.writestr(entry, updated.get(entry.filename, original.read(entry)))

scene = bpy.context.scene
camera = scene.camera
scene.world = scene.world or bpy.data.worlds.new("World")
scene.display.shading.background_type = "WORLD"
scene.world.color = (0.35, 0.35, 0.35)
scene.display.shading.background_type = "VIEWPORT"
scene.display.shading.background_color = (0.38, 0.42, 0.46)
target = Vector((26.735, 40, 2))
for label, direction, scale in [
    ("top", (0, 0, -1), 89),
    ("angle", (0.45, 0.55, -1), 96),
    ("bottom", (0, 0, 1), 89),
]:
    direction = Vector(direction).normalized()
    camera.location = target - direction * 500
    camera.rotation_euler = direction.to_track_quat("-Z", "Y" if label != "angle" else "Z").to_euler()
    camera.data.ortho_scale = scale
    scene.render.filepath = str(dest / f"preview_{label}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest / f"{base}.blend"))
