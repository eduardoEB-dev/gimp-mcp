# Ravens

Started 2026-11-30. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: Purple Bird Football Cooler Cup, X2D only.
- Size: 54 mm target width for both layer sets. Cup sample 54.0 × 26.4 mm. Cap sample 54.0 × 53.65 mm.
- Colors: Gold, Black, Purple, Red, White. One shared spool per color.
- Keep / drop: Preserve the logo keyline and the round badge lettering. Remove the exterior background and shadow.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|

| RavensLid_v1 | 2026-11-30 | Five-color cap sample | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\Teams\Ravens\Images\BlueAndYellowBird-Round.png" "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\RavensLid_v1" --name RavensLid --colors "Gold=#D5A932,Black=#010000,Purple=#272999,Red=#C41431,White=#FFFFFF" --width-mm 54 --bg outline --map "#23247F=Purple,#313365=Purple,#C2A25C=Gold" --debug "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\RavensLid_v1\_labels.png"` |

| Ravens_v1 | 2026-11-30 | First cup sample, missing white keyline | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\Teams\Ravens\Images\BlueAndYellowBird-Logo.png" "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\Ravens_v1" --name Ravens --colors "Gold=#9A7713,Black=#010000,Purple=#24135F,Red=#C41431,White=#FFFFFF" --width-mm 54 --bg color --bg-tol 12  --debug "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\Ravens_v1\_labels.png"` |
| Ravens_v2 | 2026-11-30 | Restored keyline and widened red eye detail | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\Teams\Ravens\Images\BlueAndYellowBird-Logo.png" "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\Ravens_v2" --name Ravens --colors "Gold=#9A7713,Black=#010000,Purple=#24135F,Red=#C41431,White=#FFFFFF" --width-mm 54 --bg color --bg-tol 3 --grow "Red=1" --up 3  --debug "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\Ravens_v2\_labels.png"` |
| Ravens_v3 | 2026-11-30 | Reduced trace overlap and slivers | `python -I "G:\gimp-mcp\Projects\Workflow\SVG Creation\image_to_layers.py" "G:\gimp-mcp\Projects\Teams\Ravens\Images\BlueAndYellowBird-Logo.png" "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\Ravens_v3" --name Ravens --colors "Gold=#9A7713,Black=#010000,Purple=#24135F,Red=#C41431,White=#FFFFFF" --width-mm 54 --bg color --bg-tol 3 --grow "Red=1" --up 4 --blur 1.2  --debug "G:\gimp-mcp\Projects\Teams\Ravens\Drafts\Ravens_v3\_labels.png"` |

## Final



- Cup: Ravens_v3 → Final/Ravens, 54.0 × 26.39 mm.
- Cap: RavensLid_v1 → Final/RavensLid, 54.0 × 53.65 mm.
