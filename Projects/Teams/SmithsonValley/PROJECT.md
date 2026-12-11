# SmithsonValley

Started 2026-12-02. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: Smithson Valley school logo SVG drafts (shield + round badge)
- Size: 54 mm wide (SV: 54 x 57.6 mm, SVRound: 54 x 54 mm)
- Colors: Navy #0D0F3C, White #FFFFFF
- Keep / drop: all

## Versions

## Final
- Final/SV/SV_Navy.svg, Final/SV/SV_White.svg, Final/SV/SV_AllColors_preview.svg (from Drafts\SV_v1, approved 2026-12-02).
- Final/SVRound/SVRound_Navy.svg, Final/SVRound/SVRound_White.svg, Final/SVRound/SVRound_AllColors_preview.svg (from Drafts\SVRound_v1, approved 2026-12-02).

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| SV_v1 | 2026-12-02 | Rebuild from Images/school_logo.png (RGBA) with --bg alpha (transparent pixels read as white); White 424.4 mm² 1 part, Navy 1593.8 mm² 1 part; thin 0.1%, 0 slivers → OK. Old Drafts\SV kept. | cd "G:\gimp-mcp\Projects\Workflow\SVG Creation"; python -I image_to_layers.py "G:\gimp-mcp\Projects\Teams\SmithsonValley\Images\school_logo.png" "G:\gimp-mcp\Projects\Teams\SmithsonValley\Drafts\SV_v1" --name SV --colors "Navy=#0D0F3C,White=#FFFFFF" --bg alpha --keep all --width-mm 54 --debug "G:\gimp-mcp\Projects\Teams\SmithsonValley\Drafts\SV_v1\_labels.png" \|> then: python -I check_layers.py "G:\gimp-mcp\Projects\Teams\SmithsonValley\Drafts\SV_v1" |
| SVRound_v1 | 2026-12-02 | Rebuild from Images/SV-Round.png (RGBA) with --bg alpha; White 1113.0 mm² 1 part, Navy 1121.0 mm² 2 parts; 0 slivers → OK. Old Drafts\SVRound kept. | cd "G:\gimp-mcp\Projects\Workflow\SVG Creation"; python -I image_to_layers.py "G:\gimp-mcp\Projects\Teams\SmithsonValley\Images\SV-Round.png" "G:\gimp-mcp\Projects\Teams\SmithsonValley\Drafts\SVRound_v1" --name SVRound --colors "Navy=#0D0F3C,White=#FFFFFF" --bg alpha --keep all --width-mm 54 --debug "G:\gimp-mcp\Projects\Teams\SmithsonValley\Drafts\SVRound_v1\_labels.png" \|> then: python -I check_layers.py "G:\gimp-mcp\Projects\Teams\SmithsonValley\Drafts\SVRound_v1" |

## Final

