# Power Puff

Started 2026-12-04. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: faces for 3 PocketBac sanitizer holders (SVG Sanitizer Holder workflow). Designs BlueGirl, RedGirl, GreenGirl (generic names).
- Size: 70 mm tall SVG working size; holder tool auto-sizes the face.
- Colors: flat basics per face (black outline/pupils, skin, white, hair, eye accent, + bow/ties).
- Keep / drop: keep only the top face art. Source = product photos (Images/Girl 1/2/girl 3.jpg); sand table background, black side walls + casing removed by `Scripts/face_mask.py` -> `Images/<Name>_face.png` (transparent). Green hair rim hand-picked (black hair = black walls).

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| BlueGirl_v1 | 2026-12-04 | 5 colors 102x70: Black, Yellow, Skin, White, LightBlue; source = top face cut from photo | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\SVG\Power Puff\Images\BlueGirl_face.png" "G:\gimp-mcp\Projects\SVG\Power Puff\Drafts\BlueGirl_v1" --name BlueGirl --colors Black=#1E1E1D,Yellow=#FDD907,Skin=#FACEB3,White=#EAEBED,LightBlue=#4CB7EB --map #352E24=Black,#6C6D6B=Black,#92791F=Yellow --bg alpha --keep all --min-blob 400 --height-mm 70 --debug "G:\gimp-mcp\Projects\SVG\Power Puff\Drafts\BlueGirl_v1\_labels.png"` |
| RedGirl_v1 | 2026-12-04 | 6 colors 54.2x70: Black, Red, Orange, Skin, White, Pink; source = top face cut from photo | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\SVG\Power Puff\Images\RedGirl_face.png" "G:\gimp-mcp\Projects\SVG\Power Puff\Drafts\RedGirl_v1" --name RedGirl --colors Black=#201E1D,Red=#F42211,Orange=#FB5E08,Skin=#F8C7AD,White=#EDEAEC,Pink=#ED47A7 --map #4E1F19=Black,#B03820=Red --bg alpha --keep all --min-blob 400 --height-mm 70 --debug "G:\gimp-mcp\Projects\SVG\Power Puff\Drafts\RedGirl_v1\_labels.png"` |
| GreenGirl_v1 | 2026-12-04 | 4 colors 104.5x70: Black, Skin, White, Green; source = top face cut from photo | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\SVG\Power Puff\Images\GreenGirl_face.png" "G:\gimp-mcp\Projects\SVG\Power Puff\Drafts\GreenGirl_v1" --name GreenGirl --colors Black=#191816,Skin=#FBC6A8,White=#EEEFED,Green=#6DC932 --map #FDCDAF=Skin,#372F27=Black,#918076=Black --bg alpha --keep all --min-blob 400 --height-mm 70 --debug "G:\gimp-mcp\Projects\SVG\Power Puff\Drafts\GreenGirl_v1\_labels.png"` |

## Final

- Final/BlueGirl/ (from Drafts\BlueGirl_v1, approved 2026-12-04)
- Final/RedGirl/ (from Drafts\RedGirl_v1, approved 2026-12-04)
- Final/GreenGirl/ (from Drafts\GreenGirl_v1, approved 2026-12-04)
