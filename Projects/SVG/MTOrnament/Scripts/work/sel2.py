import bpy, bmesh
out=[]
for o in bpy.context.selected_objects:
    me=o.data; vs=[o.matrix_world@v.co for v in me.vertices]
    sel=[o.matrix_world@v.co for v in me.vertices if v.select] if o.mode!='EDIT' else None
    if o.mode=='EDIT':
        bm=bmesh.from_edit_mesh(me); sel=[o.matrix_world@v.co for v in bm.verts if v.select]
    xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
    out.append((o.name,o.mode,len(vs),round(min(xs),2),round(max(xs),2),round(min(ys),2),round(max(ys),2),round(min(zs),2),round(max(zs),2), len(sel or [])))
print(out, bpy.context.active_object.name if bpy.context.active_object else None)
