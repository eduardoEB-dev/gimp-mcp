import bpy, bmesh
out=[]
for o in bpy.context.selected_objects or [bpy.context.active_object]:
    if o is None: continue
    if o.mode=='EDIT':
        bm=bmesh.from_edit_mesh(o.data)
        vs=[o.matrix_world@v.co for v in bm.verts if v.select]
    else:
        vs=[]
    if vs:
        xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
        out.append((o.name,len(vs),round(min(xs),2),round(max(xs),2),round(min(ys),2),round(max(ys),2),round(min(zs),2),round(max(zs),2)))
    else:
        out.append((o.name,o.mode))
print(out)
