# PIPELINE: Cowboys   (started 2026-11-30)
Step: 8 done   Status: COMPLETE 2026-11-30 (steps 2-8 all PASS; 4 release 3MFs + 2 descriptions written)
Next: none - pipeline complete

## Paths (fixed)
Project:   G:\gimp-mcp\Projects\Teams\Cowboys
Cup drafts: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Cowboys\
Cup work:   G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Cowboys\work\
Release:    G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Cowboys\
Cup layer set: G:\gimp-mcp\Projects\Teams\Cowboys\Final\Cowboys\      Lid layer set: G:\gimp-mcp\Projects\Teams\Cowboys\Final\CowboysLid\

## Inputs
Project: G:\gimp-mcp\Projects\Teams\Cowboys          Name: Cowboys
Cup art: G:\gimp-mcp\Projects\Teams\Cowboys\Images\NorthTexasFootball-Main.png          Lid art: G:\gimp-mcp\Projects\Teams\Cowboys\Images\NorthTexasFootball-Rounded.png
Lid hole rule: hole may go through the art (user: "lid straw hole: through rounded art OK")
Colors (user): White, Navy #041E42, Silver #B6B7BA   Body: #FFFFFF (always White unless the user says otherwise)
Printers: both   (X2D + A1 mini)
Lid: included
3MF title: "Navy & White Team Cooler Cup"
Render theme: football (night field, mown turf stripes, empty stands, light-bank bokeh; field_goalpost ok)

## Outputs
Final 3MF (Release): G:\Blender\blender-mcp\Projects\NewCupProject\Final\Teams\Cowboys\
- Star Texas Football Team Cooler Cup X2D.3mf  (12,357,696 B; 4 cups + lid; 0 discrepancies)
- Star Texas Football Team Cooler Cup A1 mini.3mf  (12,355,597 B; 4 cups + lid; 0 discrepancies)
- Star Texas Football Team Cooler Cup - Snap-In Logo X2D.3mf  (12,814,369 B; 3 cups + lid + 3 inserts; 0 discrepancies)
- Star Texas Football Team Cooler Cup - Snap-In Logo A1 mini.3mf  (12,812,183 B; 3 cups + lid + 3 inserts; 0 discrepancies)
Descriptions: G:\gimp-mcp\Projects\Workflow\3MF_Release\descriptions\
- cowboys.html (920 B), cowboys_snapin.html (1101 B)
Renders: G:\gimp-mcp\Projects\Cup\Ad Images\Cowboys\Drafts\
- hero_cup_logo.png, front.png, right.png, left.png, back_three_q.png, caps_top.png, contact_sheet.png
Draft 3MF (step 6): G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\Cowboys\
- Painted Cooler Cup X2D.3mf / A1 mini.3mf / Painted Cooler Cup - Snap-In Logo X2D.3mf / A1 mini.3mf

## Decisions (quoted, dated)
- Lid trace source: `Drafts\CowboysLid_v1\` (layers.json: 3 colors); NOT `CowboysLid_v1\Final\Cowboys\` (cup art, wrong)
- Cup layer set source: `Drafts\Cowboys_v1\` (2 colors)
- Cup body always White #FFFFFF
- Lid APPROVED 2026-11-30 from _check.png (no rendered preview; "lid preview" = step 2 dry-run)
- Old run files → `old\v1\` (no deletes) 2026-11-30
- Supports/insert object ids come from the NEW plan printout (6/10/12/14 were old-file only)
- Lid Navy #1C294B and cup Navy #041E42 share ONE slot; 3 filaments (White, Navy, Silver)
- 3MF has 6 mesh(es) (2026-11-30; "9 mesh" expectation was wrong; both --force runs report 6)
- Lid dry-run preview `preview_lid.png` accepted (2026-11-30)
- Step 2 = shell `python -I cup_append.py` (no MCP); cup_append starts Blender headless (2026-11-30)
- Step 4 first run ERROR 2026-11-30 (1 filament slot, needs 3); user: "filaments added" (Bambu Studio, slots 2+3); rerun SUCCESS without --slots
- AMS mapping is a note for the end report, not a stop (2026-11-30, user: "Don't wait on me. The AMS mapping is a note for the end report, not a stop (re-read step 5 in the bridge doc).")
- +4/+3 triangle counts accepted (2026-11-30, user: "The +4/+3 triangle counts are accepted, log that under Decisions.") — cup_paint deltas Navy 20280/20276, Silver 7743/7740
- ONE slot for Navy (2026-11-30, user): cup Navy + lid Navy share slot 2; paint `--slots "Navy=2"`; user removed extra Navy (slot 4) in Bambu; final 3 slots 1=White 2=Navy 3=Silver — supersedes the 4-slot plan
- A1mini plate 2 spacing: 2 WARNs (2&6 10.0 mm, 6&12 6.4 mm, rule 10–15) ACCEPTED, rerun WITHOUT --space (2026-11-30, user); same as Texans precedent (2&4 10.0 mm accepted)
- 6b (Painted A1mini) ran with NO --override: objs 6/10/12 sup=1 tree(auto), all gates PASS (support_top_z_distance 0.275); support-off override applied only on Snap-In runs 6c/6d (2026-11-30)
- run_log.md is write-protected (permission denied) → run_log rows recorded in PIPELINE.md Log + end report instead (2026-11-30, user)
- REDO from step 2 (2026-11-30, user): "Redo the pipeline from step 2 (the one that appends the lid to the cup art). The problem: the lid run used the base as src instead of work\Work\cup_only.3mf, so the Final lost the cup art. Redo the lid append with src = Drafts\Cowboys\work\Work\cup_only.3mf (729994 tris), --target lid --lid-place through, --work ...Drafts\Cowboys\work\Lid, out ...Cowboys Cooler Cup - Final.3mf. Gate: pass, and cup object triangles > base (709622) and equal in cup_only and Final. Mark the bad outputs VOID in PIPELINE.md (never delete): Cowboys Cooler Cup - Final.3mf, - Painted.3mf, - Painted - Painted.3mf, and move them to Drafts\Cowboys\old\v2\, plus move Drafts\CowboysLid\ to old\v2\. New Final has 1 filament slot → do step 4: STOP and let me add filaments in Bambu, then step 5 paint prints both cup art: and lid art:."

## Log (append; <date> <step> <command> → <gate>)
2026-11-30 step 1 finalize lid `finalize_svg.py Drafts\CowboysLid_v1 Final\CowboysLid` → 3 colors, PASS
2026-11-30 step 1 finalize cup `finalize_svg.py Drafts\Cowboys_v1 Final\Cowboys` → 2 colors, PASS
2026-11-30 step 0 move old runs `moved 2 Snap-In 3MFs + work\ to old\v1\` → no deletes
2026-11-30 step 2 cup dry run `cup_append.py …\Cowboys\Drafts\cup.3mf --cup Final\Cowboys` → 6 mesh(es); Navy 13160 tris, White 4766 tris; nonmanifold 0; previews accepted
2026-11-30 step 2 cup write `cup_append.py … --force` → "3MF validation PASS: 6 mesh(es)"; wrote work\Work\cup_only.3mf
2026-11-30 step 2 lid dry run `cup_append.py …\cup_only.3mf --lid Final\CowboysLid` → 6 mesh(es); decals Navy 64736, White 44188, Silver 54786 tris; nonmanifold 0; preview_lid.png accepted
2026-11-30 step 2 lid write `cup_append.py … --force` → "3MF validation PASS: 6 mesh(es)"; wrote Cowboys Cooler Cup - Final.3mf (3,986,910 bytes)   [VOID 2026-11-30: actual lid run used BASE as src, not cup_only.3mf; Final = base 709622 tris, no cup art; "--cup"/"--lid" flag names were wrong — real flags are --target cup|lid]
2026-11-30 step 4 cup_paint run 1 `cup_paint.py "… - Final.3mf" --body "#FFFFFF"` → ERROR exit 1: "3MF has 1 filament slot(s), needs 3 (add the ADD rows)"   [VOID 2026-11-30, was painted onto base-only Final]
2026-11-30 step 4 cup_paint run 2 `cup_paint.py "… - Final.3mf" --body "#FFFFFF"` → SUCCESS: slot 1 White 13272 tris; slot 2 Navy #1C294B 20280/20276 tris; slot 3 Silver 7743/7740 tris; painted 41295 tris; wrote "… - Final - Painted.3mf"   [VOID 2026-11-30, base-only Final; moved to old\v2\]
2026-11-30 step 4 validate `validate_3mf.py "… - Final - Painted.3mf"` → all 6 objects clean; "3MF validation PASS: 6 mesh(es)"   [VOID 2026-11-30, validated the VOIDed base-only Painted]
2026-11-30 step 2 redo cleanup `moved Final.3mf, - Painted.3mf, - Painted - Painted.3mf + Drafts\CowboysLid\ → old\v2\` → no deletes
2026-11-30 step 2 redo lid dry run `cup_append.py work\Work\cup_only.3mf --lid Final\CowboysLid --dry-run` → lid cap object_12 'cap.stl' (object_29.model); 63374 → 116164 tris; face R 39.60; hole d 9.50 at 13.00; exit 1 (dry run ok)
2026-11-30 step 2 redo lid write `cup_append.py work\Work\cup_only.3mf --lid Final\CowboysLid --target lid --lid-place through --force` → all lid parts nonmanifold 0; object_21.model (cup art) 729994 tris, 0 open edges; gate met: cup art preserved (729994 > base 709622)
2026-11-30 step 4 redo run 1 `cup_paint.py "… - Final.3mf" --body "#FFFFFF"` → found lid art object_29 (Navy, Silver, White) + cup art object_21 (Navy, White) — cup art back; ERROR exit 1: "3MF has 1 filament slot(s), needs 4 (add the ADD rows)" → STOP for user   [VOID]
2026-11-30 step 4 redo run 2 `cup_paint.py "… - Final.3mf" --body "#FFFFFF" --slots "Navy=2"` → lid Navy 20280/20276 → slot 2 (#1C294B recolored), lid Silver 7743/7740 → slot 3 (#B6B7BA), lid White → slot 1; cup Navy 14704/14704 → slot 2 (#041E42 recolored), cup White → slot 1; painted 61667 tris in object_29 + object_21; slots 1=#FFFFFF 2=#041E42 3=#C8C8C8; wrote "… - Final - Painted.3mf"
2026-11-30 step 5 validate `validate_3mf.py "… - Final - Painted.3mf"` → "3MF validation PASS: 6 mesh(es)"; all open_edges=0 (object_21 cup 729994, object_29 lid 116164); cup art + lid art confirmed
2026-11-30 step 5b dry run `snap_in_logo.py … --logo work\Work\star_3mf --pocket 54.5x50.4 --insert 1.0 --dry-run` → pocket 54.52 x 50.39 mm; boolean MANIFOLD; insert 1.000 mm (5 layers @0.2); wrote nothing (dry run)
2026-11-30 step 5b write `snap_in_logo.py … --logo work\Work\star_3mf --pocket 54.5x50.4 --insert 1.0` → 7 meshes open_edges=0; "3MF validation PASS: 7 mesh(es)"; wrote "Cowboys Cooler Cup - Snap-In Logo.3mf"; insert = obj 14; paint 4: 1.000 mm (5 layers @0.2), paint 8: 0.800 mm (4 layers)
2026-11-30 step 6a Painted X2D `optimize.py plan` + `run` → RESULT: PASS (0 FAIL, 0 WARN). check_3mf: 3 plates. plate1 cup obj 8 (0.16/4/15% gyroid/back/external/sup 0/tree(auto)/auto_brim); plate2 objs 2/4/6/10/12 (0.16, sup 6/10/12=1 tree(auto), sup 2/4=0). Gate WARN: `filaments 3 (PLA) not in template -> Bambu PLA Basic @BBL X2D 0.4 nozzle`. Output: `Cowboys Cooler Cup - Final - Painted_x2d_optimized.3mf`
2026-11-30 step 6b Painted A1mini `optimize.py plan` + `run` (no --space; no --override; 6b sup=1 left as tree(auto), gates PASS) → RESULT: PASS (0 FAIL, 2 WARN). check_3mf: 2 plates. plate1 cup obj 8 (0.16/4/15% gyroid/back/external/sup 0); plate2 objs 2/4/6/10/12 (0.16, sup 6/10/12=1, sup 2/4=0). WARNs: `filaments 3 (PLA) not in template -> Bambu PLA Basic @BBL A1M` (x3); plate2 spacing 2&6 10.0 mm, 6&12 6.4 mm (accepted, same as Texans). Output: `Cowboys Cooler Cup - Final - Painted_a1mini_optimized.3mf`
2026-11-30 step 6c Snap-In A1mini `optimize.py plan` + `run --override "6:enable_support=0;10:enable_support=0;12:enable_support=0;14:ironing_type=top;14:layer_height=0.2"` → RESULT: PASS (0 FAIL, 2 WARN — plate2 spacing 2&6 10.0 mm, 6&12 6.4 mm, accepted). check_3mf: 3 plates. plate1 cup obj 8 (0.12mm); plate2 objs 2/4/6/10/12 (0.16mm, sup 0 all); plate3 Logo Insert obj 14 (0.2mm, ironing top). WARN: `filaments 3 (PLA) not in template -> Bambu PLA Basic @BBL A1M`. Output: `Cowboys Cooler Cup - Snap-In Logo_a1mini_optimized.3mf`
2026-11-30 step 6d Snap-In X2D `optimize.py plan` + `run --override "6:enable_support=0;10:enable_support=0;12:enable_support=0;14:ironing_type=top;14:layer_height=0.2"` → RESULT: PASS (0 FAIL, 0 WARN). check_3mf: 3 plates. plate1 cup obj 8 (0.12mm); plate2 objs 2/4/6/10/12 (0.16mm, sup 0 all); plate3 Logo Insert obj 14 (0.2mm, ironing top). WARN: `filaments 3 (PLA) not in template -> Bambu PLA Basic @BBL X2D 0.4 nozzle`. Output: `Cowboys Cooler Cup - Snap-In Logo_x2d_optimized.3mf`. Plan: `plans\Cowboys Cooler Cup - Snap-In Logo_x2d_optimized_plan.json`
- 2026-11-30 step 7 (test): PASS - cups 3, caps 3, shots 6; contact sheet OK'd by user
- 2026-11-30 step 7 (final): 6 shots (hero_cup, front, right, left, back_three_q, caps_top); contact_sheet.png 2000px; hero_cup_logo.png verified
- 2026-11-30 step 8 (release): title 'Star Texas Football Team Cooler Cup'; descriptions cowboys.html + cowboys_snapin.html written to 3MF_Release\descriptions\
- 2026-11-30 step 8 (clean): 4/4 3MFs written to Final\Teams\Cowboys\; DISCREPANCIES: none for all 4
- 2026-11-30 step 8 (compare): 8 files inspected - TryCatch:True, animuL67:False, Coozie:False; 20 imgs each; Cowboys match Texans baseline exactly. PASS
- 2026-11-30 step 8 (release-log): row added to Render_Workflow.md + 2 rows added to 3MF_Release_Workflow.md
- 2026-11-30 STEP 8 COMPLETE: 4 release 3MFs + 2 descriptions + release-log rows all on disk