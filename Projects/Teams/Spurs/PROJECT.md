# Spurs

Started 2026-11-26. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: 3D print, two-color (black + white) Spurs logo
- Size: 70 mm tall
- Colors: Black (backing + letter outlines + star), White (letter faces)
- Keep / drop: black backing is intended artwork; preserve letter counters

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| 1 | 2026-11-26 | Initial build from BW source, 70 mm tall; Black #111111 12 paths, White #FFFFFF 18 paths, overlap 0.10%, OK | `python "Projects\Workflow\SVG Creation\image_to_layers.py" "Projects\Spurs\Images\Spurs Logo BW.png" "Projects\Spurs\Drafts" --colors "Black,White" --height-mm 70 --name Spurs` |
| 2 | 2026-11-26 | New source Spur.jpg (492×624) cleaned (checkerboard removed) + binarized → Spur_clean.png; explicit hex colors to fix Grey artifact; 70 mm tall; Black #111111 2 paths, White #FFFFFF 15 paths, 56.82 × 70.0 mm | `python "Projects\Workflow\SVG Creation\image_to_layers.py" "Projects\Spurs\Images\Spur_clean.png" "Projects\Spurs\Drafts" --height-mm 70 --name Spurs_v2 --bg alpha --colors "Black=#111111,White=#FFFFFF"` |
| 3 | 2026-11-26 | New build from Spurs Logo BW.png (approved by user); 70 mm tall; Black #111111 12 paths (3829.7 mm²), White #FFFFFF 19 paths (2348.3 mm²), 130.24 × 70.00 mm, overlap 0.10%, 2 slivers left as-is | `python "Projects\Workflow\SVG Creation\image_to_layers.py" "Projects\Spurs\Images\Spurs Logo BW.png" "Projects\Spurs\Drafts" --height-mm 70 --name Spurs_BW --bg alpha --colors "Black=#111111,White=#FFFFFF"` |

| Color draft `Spurs_v3` | 2026-11-26 | Rebuilt from `Spurs Logo Color.jpg` at 138.02 × 70.00 mm. Removed the black exterior and dark fringes around the bands, kept the black and grey wordmark and spur, and exported six layers plus a standalone composite to `Drafts/Spurs_v3`. | Built from one cleaned RGBA label map using shared polygon boundaries. `python "Projects/Workflow/SVG Creation/check_layers.py" "Projects/Spurs/Drafts/Spurs_v3"` reported zero tiny islands and zero slivers. Grey accents still include areas thinner than 0.4 mm. |
| `Spurs_v4` | 2026-11-27 | **Approved** (2026-11-27). v4 color build from `spurs_transparent.png` (alpha mask: 662283 fg px, 47.4%). Six flat colors: Teal #008EA9, Pink #EB2F84, Orange #ED9119, Black #111111, White #FFFFFF, Grey #989697. 138.2 × 70.0 mm. Teal 1 path, Pink 5, Orange 3, Black 6, White 20 (SVG)/22 (checker), Grey 32. Overlap 0.19%, 29 slivers = 3.31 mm², 0 holes. Black confined to SPURS lettering + spur (visually confirmed). Thin features (<0.4 mm): Grey 3.0%, Black 2.1%, White 0.6%. | `python "Projects/Workflow/SVG Creation/image_to_layers.py" "C:\Users\eduar\AppData\Local\Temp\opencode\spurs_transparent.png" "Projects\Spurs\Drafts\Spurs_v4" --name Spurs_v4 --colors "Teal=#008EA9,Pink=#EB2F84,Orange=#ED9119,Black=#111111,White=#FFFFFF,Grey=#989697" --min-pct 0.05 --height-mm 70 --bg alpha --force` + `python "Projects/Workflow/SVG Creation/check_layers.py" "Projects\Spurs\Drafts\Spurs_v4" --min-width 0.4 --min-area 0.5` |

## Final (v4 — separate multicolor set, 6 colors, not the 2-color print target)
- `Final/Spurs_v4/Spurs_v4_Teal.svg` — Teal #008EA9, 1 path
- `Final/Spurs_v4/Spurs_v4_Pink.svg` — Pink #EB2F84, 5 paths
- `Final/Spurs_v4/Spurs_v4_Orange.svg` — Orange #ED9119, 3 paths
- `Final/Spurs_v4/Spurs_v4_Black.svg` — Black #111111, 6 paths
- `Final/Spurs_v4/Spurs_v4_White.svg` — White #FFFFFF, 20 paths
- `Final/Spurs_v4/Spurs_v4_Grey.svg` — Grey #989697, 32 paths
- `Final/Spurs_v4/Spurs_v4_AllColors_preview.svg` — preview (never print)
- `Final/Spurs_v4/layers.json` — layer manifest
- Size 138.23 × 70.00 mm, viewBox 6655 × 3370
- Checker: overlap 0.19%, 29 slivers (3.31 mm²), 0 holes
- Black confined to SPURS lettering + spur
- Source: Spurs Logo Color.jpg (via spurs_transparent.png, 662283 fg px, 47.4% alpha)
- Finalized 2026-11-27 from Drafts/Spurs_v4 (user approved 2026-11-27)

## Final (v3 — superseded, archived)
- `Final/Spurs_old_20261127_015400/Spurs_v3_Teal.svg` — Teal #008EA9, 1 path
- `Final/Spurs_old_20261127_015400/Spurs_v3_Pink.svg` — Pink #EB2F84, 9 paths
- `Final/Spurs_old_20261127_015400/Spurs_v3_Orange.svg` — Orange #ED9119, 2 paths
- `Final/Spurs_old_20261127_015400/Spurs_v3_Black.svg` — Black #111111, 3 paths
- `Final/Spurs_old_20261127_015400/Spurs_v3_White.svg` — White #FFFFFF, 18 paths
- `Final/Spurs_old_20261127_015400/Spurs_v3_Grey.svg` — Grey #989697, 76 paths
- `Final/Spurs_old_20261127_015400/Spurs_v3_AllColors_preview.svg` — preview (never print)
- `Final/Spurs_old_20261127_015400/layers.json` — layer manifest
- Size 138.02 × 70.00 mm, viewBox 627 × 318
- Checker: zero tiny islands, zero slivers; Grey accents include areas thinner than 0.4 mm (left as-is)
- Source: Spurs Logo Color.jpg
- Finalized 2026-11-26 from Drafts/Spurs_v3 (user approved)

## Final (v3-BW — superseded, archived)
- `Final/Spurs_old_20261126_185423/Spurs_BW_Black.svg` — black areas (#111111), 12 paths, 130.24 × 70.00 mm
- `Final/Spurs_old_20261126_185423/Spurs_BW_White.svg` — white areas (#FFFFFF), 19 paths, transparent background
- `Final/Spurs_old_20261126_185423/Spurs_BW_AllColors_preview.svg` — preview (never print)
- `Final/Spurs_old_20261126_185423/layers.json` — layer manifest
- Checker: overlap 0.10%, 2 slivers (0.06 mm²) left as-is, letter counters intended holes
- Source: Spurs Logo BW.png (2000×1128)
- Finalized 2026-11-26 from Drafts/Spurs_BW_v1 (user approved)

## Final (v2 — confirmed print deliverable)
- `Final/SpursV2/Spurs_v2_Black.svg` — black areas (#111111), 2 paths, 56.82 × 70.0 mm
- `Final/SpursV2/Spurs_v2_White.svg` — white areas (#FFFFFF), 15 paths, transparent background
- `Final/SpursV2/Spurs_v2_AllColors_preview.svg` — preview (never print)
- `Final/SpursV2/layers.json` — layer manifest
- Pixel check: Spur_clean.png exactly 3 RGBA values (transparent, #111111, #FFFFFF) — no grey
- Source: Spur.jpg (492×624), cleaned → Spur_clean.png
- 3MF deliverable: `Final/Spurs V2 Cooler Cup - Final.3mf` (10.87 MB, at Final/ root — NOT under SpursV2/)
- Cup STL (full enclosure): `Final/SpursV2Cup/Work/cup_preview.stl` (35.48 MB)
- Standalone STLs: `Final/SpursV2Cup/STL/Spurs_v2 - Logo.stl` (1.58 MB), `Spurs_v2 - v2_Black.stl` (1.09 MB), `Spurs_v2 - v2_White.stl` (0.49 MB)
- QA renders (12 files): `Final/SpursV2Cup/Images/` — wireframe 3/4, solid preview, random 3/4 all correct
- ⚠ Stale QA: `Final/SpursV2Cup/Work/qa.json` (pass: false) was run on standalone objects before cup enclosure build; re-run needed on final cup model before delivery sign-off

## v1 (superseded — not finalized)
- `Drafts/Spurs_BW_v1/` — Spurs_BW_Black.svg (12 paths) + Spurs_BW_White.svg (18 paths), 139.3 × 70.0 mm
- Source: Spurs Logo BW.png (2000×1128)

