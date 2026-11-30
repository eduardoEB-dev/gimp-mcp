import json, sys, bpy
from pathlib import Path
sys.path.insert(0, "C:/Users/eduar/.agents/skills/blender-asset-qa/scripts")
import qa_check
root = Path("G:/gimp-mcp/Projects/Teams/Spurs/Final/SpursV2Cup")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
bpy.ops.wm.stl_import(filepath=str(root / "Work" / "cup_preview_fixed.stl"), global_scale=0.001)
cup = bpy.context.selected_objects[0]
cup.name = "Cup"
cup.data.name = "Cup"
report = qa_check.run(objects=["Cup"], profile="print", max_tris=800000)
(root / "Work" / "qa_cup.json").write_text(json.dumps(report, default=str, indent=2))
print(json.dumps(report, default=str, indent=2)[:4000])
