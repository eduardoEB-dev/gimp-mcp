# read-only: count pits = top vertices lower than every neighbour by > 0.05 mm (a hill vertex left at base height). Run headless on the keychain .blend.
import bpy, bmesh
tot, rows = 0, []
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    bm = bmesh.new(); bm.from_mesh(o.data); n = 0; ex = None
    for v in bm.verts:
        dz = [e.other_vert(v).co.z - v.co.z for e in v.link_edges]
        if v.co.z > 3.5 and dz and min(dz) > 0.05:
            n += 1; ex = ex or (round(v.co.x, 2), round(v.co.y, 2))
    bm.free()
    if n: rows.append(f"{o.name} {n} e.g. at {ex}")
    tot += n
print("PITS", tot, "; ".join(rows))
