# Cup Pipeline State

Status: step 8 RELEASE DONE 2026-12-01 (4 outputs x2d/a1mini plain+snap-in, all <20MB). Pipeline complete.
Cup:
  Name: Raiders
  Project: G:\gimp-mcp\Projects\Teams\Raiders
  Cup art (source): G:\gimp-mcp\Projects\Teams\Raiders\Images\Man_With_Patch_Logo.png
  Cup layer set: G:\gimp-mcp\Projects\Teams\Raiders\Final\ManWithPatch\ (cup v3 ACCEPTED, 54.0 x 57.28 mm)
  Cup run: G:\gimp-mcp\Projects\Teams\Raiders\Drafts\ManWithPatch_v3\Work\cup_only.3mf (3MF validation PASS: 6 meshes)
  Lid art (source): G:\gimp-mcp\Projects\Teams\Raiders\Images\Man_With_Patch_Round.jpg (lid place: through allowed)
  Lid layer set: G:\gimp-mcp\Projects\Teams\Raiders\Final\ManWithPatchLid\ (lid v2 ACCEPTED, 54.0 x 53.9 mm)
  Final out: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Raiders\ManWithPatch.3mf (DONE, 3MF validation PASS: 6 meshes)
  Group: Teams
  Drafts: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Raiders
  Release: G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Raiders
  Title: ManWithPatch
  Printers: Both (X2D + A1mini)
  Background: Football Field
  Color: Grey #798691, Black #101920, White #FFFFFF (body #FFFFFF)
  Render out: G:\gimp-mcp\Projects\Cup\Ad Images\Raiders
Steps:
  1 SVG Creation (cup) DONE: cup v3 ACCEPTED
  1b SVG Creation (lid) DONE: lid v2 ACCEPTED (v1 70x70 superseded; v2 --width-mm 54)
  2 SVG Cup Append DONE: NewCupProject\Drafts\Raiders\ManWithPatch.3mf (3MF validation PASS: 6 meshes; lid 'through', art 77.12x77.03 centered on lid, hole at 12 o'clock inside circle; all nonmanifold 0)
  3 Filament add (one per artwork set) - part of user's step 4 below
  4 Filament add in Bambu (user) DONE: user added Grey #798691 (121,134,145) + Black #101920 (16,25,32) on X2D, saved
  5 Paint: DONE (rerun #2, both --work dirs: lid dir + cup work dir) — lid art (object_29: Grey 2456/White 19395/Black 19544) + cup art (object_21: Grey 7696/White 18156/Black 41856); 109,103 tris painted total -> NewCupProject\Drafts\Raiders\ManWithPatch - Painted.3mf (slots 1=#FFFFFF, 2=#798691, 3=#101920)
  5 PAINT GATE: PASSED — user saved - Painted.3mf (11,984,887 bytes, 11/30 8:38 PM); re-validation PASS: 6 meshes, all open_edges=0, nonpositive_volume=0 (object_10 2658 tris, object_11 2658, object_21 777330, object_29 112812, object_30 27464, object_31 54016)
  5b Snap-In logo DONE: input = NewCupProject\Drafts\Raiders\ManWithPatch - Painted.3mf (user-saved); out = NewCupProject\Drafts\Raiders\ManWithPatch - Snap-In Logo.3mf (7 objects: object_32 insert added, 67,708 tris; boolean MANIFOLD, nonmanifold 0, vol 223,966 mm3; wall under pocket min 7.93 mm; insert 54.27x57.28mm flat 1.00mm thick; pocket 54.31x57.61mm, 2267 mm2, clear 0.15mm/side; plate 4 "Snap-In Logo"); all 7 objects validated open_edges=0 / nonpositive_volume=0
  6 Render (Background: Football Field) DONE: 6 finals + 6 logo images + contact sheet
  7 3MF Print Optimize (X2D + A1mini, never ask) DONE: 4x PASS (plain + snap-in, supports OFF except cap plate)
  8 3MF Release DONE 2026-12-01: 4 outputs, all <20MB, 6 pictures each. REDONE 2026-12-01 (first run: internal title, wrong folder, wrong links): G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Raiders\Eyepatch Nevada Football Team Cooler Cup X2D / A1 mini.3mf + - Snap-In Logo X2D / A1 mini.3mf, AUDIT PASS 4 files. Bad ManWithPatch releases deleted; cup 3MF drafts moved to G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Raiders

