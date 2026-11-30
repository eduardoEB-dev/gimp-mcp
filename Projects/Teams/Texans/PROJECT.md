# Texans

Started 2026-11-29. Workflow: G:\gimp-mcp\Projects\Workflow\Cup Pipeline\Cup_Pipeline_Workflow.md

## Goal
- What it's for: Cup front wrap art (standard 54×72 mm art box) + lid set, multi-color 3D print
- Size: 54×72 mm (standard cup front)
- Colors: Navy, Red, White (White = own layer for star so it can be repainted)
- Keep / drop: keep horns + star + any text; drop baked-in white background

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| Texans_v1 | 2026-11-29 | Cup SVG: navy+red horns, white star+gap, drop baked bg. `--keep all --min-blob 400 --bg color --bg outline` | new_project.py --next Texans_v1; image_to_layers.py "Images\Texans Logo 2.png" --keep all --min-blob 400 --bg color --bg outline; svg_to_layers.py --next Texans_v1 --width-mm 54 |
| TexansLid_v1 | 2026-11-29 | Lid SVG: circular HOUSTON TEXANS badge, navy field+red ring+white bull/text, drop baked bg, hole planned between horns | new_project.py --next TexansLid_v1; image_to_layers.py "Images\Rouond Logo.jpg" --keep all --min-blob 400 --bg color --bg outline; svg_to_layers.py --next TexansLid_v1 --width-mm 72 --lid-place through --cut-hole "500,425" |
| cup_painted_input | 2026-11-29 | Paint cup 3MF: white=slot1, navy=slot2, red=slot3 | cup_paint.py --body "#FFFFFF" |
| _x2d_optimized | 2026-11-29 | Optimize for Bambu X2D (PASS, 0 FAIL, 2 WARN) | 3MF_Print_Optimize |
| _a1mini_optimized | 2026-11-29 | Optimize for Bambu A1 mini (PASS, 0 FAIL, 2 WARN) | 3MF_Print_Optimize |

## Final

- Final 3MF (X2D): `G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup - X2D (Etsy).3mf`
- Final 3MF (A1mini): `G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup - A1 mini (Etsy).3mf`
- Release notes: `G:\gimp-mcp\Projects\Texans\Release\Texans.html`
- Description HTML: `G:\gimp-mcp\Projects\Texans\Release\Texans.html`
- Drafts: `G:\gimp-mcp\Projects\Texans\Drafts\Texans\` and `G:\gimp-mcp\Projects\Texans\work\Lid\`
- Cup base: `G:\Blender\blender-mcp\Projects\NewCupProject\Final\Cooler Cup Base - Final.3mf`
- Ad images: `G:\gimp-mcp\Projects\Cup\Ad Images\Texans\`
- State file: `G:\gimp-mcp\Projects\Texans\PIPELINE.md`
- Renders: `G:\gimp-mcp\Projects\Cup\Ad Images\Texans\Drafts\`
- Lid final SVG: `G:\gimp-mcp\Projects\Workflow\SVG Creation\TexansLid_v1\` (see PIPELINE.md for exact path)

