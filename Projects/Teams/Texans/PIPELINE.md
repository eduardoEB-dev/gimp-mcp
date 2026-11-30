# PIPELINE: Texans   (started 2026-11-29)
Step: DONE (all steps complete)   Status: complete
Next: (none — pipeline finished)

Bridge doc: G:\gimp-mcp\Projects\Workflow\Cup Pipeline\Cup_Pipeline_Workflow.md

## Inputs
Project: G:\gimp-mcp\Projects\Texans          Name: Texans          Group: Teams
Cup art: G:\gimp-mcp\Projects\Texans\Images\Texans Logo 2.png
Lid art: G:\gimp-mcp\Projects\Texans\Images\Rouond Logo.jpg
Lid hole rule: hole may go through the art (user: "hole can fit between the horns"); dry-run must show the hole between the horns, not cutting a horn
Colors (user): Navy, Red, White (White = own layer for star/text so it can be repainted; on a white body Paint shares slot 1)   Body: White #FFFFFF (slot 1)
Printers: both (X2D + A1mini)     Title: Horn Texas Football Team Cooler Cup
Background: football              Render out: G:\gimp-mcp\Projects\Cup\Ad Images\Texans\

## Outputs (fill as you go)
1 Cup layer set:  Final\Texans\ (Texans_Navy.svg, Texans_Red.svg, Texans_White.svg, preview, layers.json)
1 Lid layer set:  Final\TexansLid\ (Rouond Logo_Navy.svg, Rouond Logo_Red.svg, Rouond Logo_White.svg, preview, layers.json)
2 Cup work:        Drafts\Texans\work\Work\cup_only.3mf (3 decal objects, all manifold)   Lid work: (appended onto cup_only)
2 Final 3MF:       Drafts\Texans\Texans Cooler Cup - Final.3mf (6 meshes, 106352 tris, all manifold, nonmanifold=0)
3 Repaired 3MF:   (only if step 3 ran)
4 Paint 3MF in:    Drafts\Texans\work\cup_painted_input.3mf
5 Painted 3MF:     Drafts\Texans\Texans Cooler Cup - Final - Painted.3mf
6 Optimized:      X2D: Drafts\Texans\Texans Cooler Cup - Final - Painted_x2d_optimized.3mf
                   A1mini: Drafts\Texans\Texans Cooler Cup - Final - Painted_a1mini_optimized.3mf
7 Hero:           hero_cup_logo.png
                   Drafts: G:\gimp-mcp\Projects\Cup\Ad Images\Texans\Drafts\ (6 renders + contact_sheet.png)
8 Release:        X2D:   G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup X2D.3mf
                   A1mini: G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup A1 mini.3mf

## Log
2026-11-29 0 state file created
2026-11-29 1 first try FAILED: red horn missing (separate piece, default keeps biggest only). Agent hand-drew polygons + scripts (not allowed), Texans_v4 corrupted. Fix = flags, see Creation doc Agent rules
2026-11-29 1 (retry) CUP FINALIZED: Fresh run --next Texans → image_to_layers --colors "Navy,Red,White" --bg none --keep all --min-blob 400 → Texans_v1 → check OK (1 hole = star, expected) → finalize → Final\Texans\
2026-11-29 1 (retry) LID FINALIZED: --next TexansLid → image_to_layers --colors "Navy,Red,White" --bg outline --keep all --min-blob 400 --cut-hole "500,425" --width-mm 72 → TexansLid_v1 → check OK (1 hole = intended between-horns cut) → finalize → Final\TexansLid\
2026-11-29 2 SVG Cup Append IN PROGRESS: Dry run cup (art 736x569 RGBA → 44.9 x 34.5 mm, z=5.6, 44.1-51.2 mm; 3 color layers + White outline). Dry run lid --lid-place through (inlay 70.34 x 70.30 mm, hole 12.32 mm, z=39.91, 39.91-40.51; 3 color layers + White outline). Awaiting user confirmation of lid hole placement before writing finals.
2026-11-29 2 SVG Cup Append DONE: cup final write → Work\cup_only.3mf (Navy 10614 tris, Red 3976 tris, White 7442 tris, all nonmanifold=0). lid final write --force → Final\Texans Cooler Cup - Final.3mf (Lid 67713, Navy 10197, Red 4676, White 9278 tris; total 106352 tris; all nonmanifold=0, no open edges, no degenerate tris, no nonpositive shells). Both prints: X2D + A1mini.
2026-11-29 5 Paint DONE: Navy→slot 2, Red→slot 3, White→slot 1 (AMS 3 colors, no merge).
2026-11-29 6 Optimize DONE: X2D PASS (0 FAIL, 2 WARN) → _x2d_optimized.3mf; A1mini PASS (0 FAIL, 2 WARN) → _a1mini_optimized.3mf.
2026-11-29 7 Render DONE: 6 renders + contact sheet in Cup\Ad Images\Texans\Drafts\ (football-field bg; copies in NewCupProject\Drafts\Texans\).
2026-11-29 8 Release DONE: 2 Etsy 3MFs in Etsy Texans\ — X2D (12,175,195 B) + A1 mini (12,173,018 B). Objects: handle, spigot, cup, cap, handlePin×2. Plates: Cooler Cup + Lid,Pins,&Handle. DISCREPANCIES: none.
2026-11-29 cleanup: moved to new layout (Drafts\Texans\, work\, work\Lid = old Rouond LogoCup, release renamed into Final\Teams\Texans\, no ' - Etsy')
