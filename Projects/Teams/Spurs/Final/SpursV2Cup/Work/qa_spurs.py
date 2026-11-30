import json, sys, bpy
from pathlib import Path
sys.path.insert(0, "C:/Users/eduar/.agents/skills/blender-asset-qa/scripts")
import qa_check, review_shots
root = Path("G:/gimp-mcp/Projects/Spurs/Final/SpursV2Cup")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
names = []
for color in ["Black", "White"]:
    bpy.ops.wm.stl_import(filepath=str(root / "STL" / f"Spurs_v2 - v2_{color}.stl"), global_scale=0.001)
    obj = bpy.context.selected_objects[0]
    obj.name = color
    names.append(color)
report = qa_check.run(objects=names, profile="print")
(root / "Work" / "qa.json").write_text(json.dumps(report, default=str, indent=2))
for mode in ["random", "wire"]:
    print(review_shots.run(objects=names, out=str(root / "Images" / f"qa_{mode}.png"), mode=mode, res=384))
