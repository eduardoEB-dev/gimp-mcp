# MTOrnament keychain — handoff (2026-12-03)

## >>> RESUME HERE (2026-12-07)
**Head hills (same as beard): source edited, NOT built yet.** `text_tiers2.py` writes `work/head.json` (hairL, face, hairR, eyeL, eyeR, mustache; :0.4) + `work/nose.json` (nose alone, :0.7 = more definition) + `work/head_regions.png`. Black pieces via new `bpiece()` (blab = solid black labels). Bboxes probed 2026-12-07. `rebuild_full.sh` passes both pillows; JOB CHECK ~44 extras. Next: Qwen prompt **19** (in chat 2026-12-07), then user checks in Blender (File > Revert). Qwen 19 FAIL: nose.json got 0 pieces (head.json face cut ate it) → rebuild_full.sh now runs nose.json BEFORE head.json; extras want 42. Next = Qwen 20.

**Belt fix (user 2026-12-07, LATER, not now):** screenshot `C:\Users\eduar\OneDrive\Pictures\Screenshots\Screenshot 2026-12-07 133643.png`. Black belt's left + right ends (4 spots: top + bottom corners where belt meets sleeves above / gold cuffs + blue legs below) show dark notches/dips: belt hill drops to base at its ends, gaps vs neighbour hills. Look at belt region in text_tiers2.py (box 190,672,334,716; glv_d cut) + legs.json cells.

## (older) stopped 2026-12-04 ~10:40 AM
**Where we are:** torso + beard hills done. Qwen 18 PASS: 6 of 6 coat buttons sit on the hill (gem sides 1.30-1.38, tops 1.70-1.78), torso pieces all moved whole (cut 0), no flat red left, JOB CHECK 9 domes / 37 extras, PITS 0. The right coat is 15.3 mm2 vs left 21.1 because the source art is uneven (right red 1525 px vs left 2092).
- Next: the user checks the torso/beard in Blender (File > Revert). Next Qwen prompt = **19**.
- 2026-12-04 1 PM: Qwen on break until 2 PM CST; Claude runs builds itself until then (user OK'd). After 2 PM, back to Qwen prompts.
- Button-strip fix (Qwen 17 had only 4/6 buttons on the hill): every hill region was cut back 0.35 mm round ALL domes (a belt rule), so the red strips between buttons stayed flat. Now a dome inside a region (the hole-filled region contains its centre, ring contact > 50%) stays in it; dome gold pieces never move into a hill; dk contact 0.5. PASS rules now make Qwen count lines ("SITS COUNT: N of 6"). It called 17 PASS wrongly.

**Done today (all built by Qwen via rebuild_full.sh):**
1. Jagged hill edges (belt to boots): fixed in `kc/keychain.py` (+ `keychain_run.py`, same file except HERE). hill_field closes colour seams (buffer 0.2/-0.2) and bevels the hill edge by sin(pi/2*d/0.5) using exact distance. smooth_top adds rings parallel to the edge (0.08..0.42 mm). The Rebuild Jagged Surfaces tool (rs_build) was not used because it edits only the .blend and the next rebuild would erase that. Its method is built into the generator instead.
2. Line between the boots white -> RoyalBlue: both `text_tiers2.py` and `text_tiers_mark.py`, box (253,889)-(273,1003), everything except solid black. Its soft grey edges first traced as 4 White/Gold specks; recolouring them fixed it.
3. Arms as hills: `text_tiers2.py` writes `work/arms.json`: 6 regions (padL, sleeveL, cuffL, padR, sleeveR, cuffR) from source piece bboxes in `work/arms_probe.txt`, plus `work/arms_regions.png`.
4. Pits (12 hill verts left at base 1.0): `kc/keychain_blender.py` matched top heights by rounded-xy key, which missed some float32 verts. It now uses a KDTree nearest lookup and prints "@@ ztop FAIL" on a miss. Read-only checker: `work/pit_check.py` (run headless on the .blend, prints PITS n).
5. Torso + beard as hills (+ button-strip fix above): `work/torso.json` (coatL, beard, coatR) + `work/torso_regions.png`. In kc, a dome that sits fully inside a hill (coat button) is filled into the hill footprint, so there is no dip around it, and its gem sides rise to the hill height at its centre.
- `rebuild_full.sh` now passes `--pillow gloves, legs, arms, torso` (all :0.4) and its JOB CHECK wants 37.
- Gloves still use the old profile (user offered the hill profile, no answer yet).

**How we work (user rules):** Claude reads code and files and edits the source only; it never runs builds, dry runs or renders. Reading the live Blender selection (`Scripts/bl.py work/sel.py`, sandbox off) and job.json is fine. Qwen runs everything from numbered prompts that start "Run this now yourself. Don't write a prompt for anyone." and paste back only the named lines plus PASS/FAIL. Qwen runs bash via `& "C:\Program Files\Git\bin\bash.exe" ...` (plain bash = WSL, fails). Blender: `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`. The user checks with File > Revert in Blender and selects whatever is wrong.

## Earlier (stopped 2026-12-04 ~12:05 AM)
- Last build: `bash Scripts/rebuild_full.sh` (design pass, .blend only) PASS at 12:00:10 AM by Qwen: JOB CHECK 9 domes, 29 extras (4 bars + 2 gloves + 18 hill pieces + 5 zone parts).
  It has the hills (belt / 2 legs / 2 boots, Poisson "hill" profile) + the jagged-edge fix (whole art pieces move, straight split cells).
- User after that build: **"still not right"** - no details yet. First thing: ask what is still wrong (have them select it in Blender; read the selection with `Scripts/bl.py` + work/sel.py), fix in text_tiers2.py / kc/keychain.py, then a Qwen prompt (numbered, next = 11). Qwen runs ALL builds/dry runs/renders; Claude runs nothing.
- Known gaps between traced colour layers (e.g. cuff bottom vs boot top, ~0.1 mm) come from the SVG tracing, not the hills.
- Gloves still use the old distance profile (offer the hill profile if they look pointy).
- Final 3MFs: only when the design is done -> `bash Scripts/rebuild_full.sh final`.

## Goal
Multi-color keychain/ornament 3MF (Bambu **X2D only**) from the "My Third Nutcracker / Athaliah" ornament art, with depth: blue background low, gold rim/trim raised, text highest, gems domed. User fixes things **one at a time**, always **overwrite** (no new versions).

## Current outputs
- 3MF: `G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\MTOrnament Keychain X2D.3mf` (+ `.blend`, `Images\preview_*.png`, `STL\`)
- SVG set feeding it: `G:\gimp-mcp\Projects\SVG\MTOrnament\Drafts\MTOrnament_v9` (9 layers, 100 × 107.7 mm)
- Final clean SVG set (approved earlier, untouched): `Final\MTOrnament` (= Drafts v8)
- Size 102.3 × 110.3 × 4.8 mm (gem tops 5.8). Hanger = art's own gold ring (hole d7.1), no tab.
- Filaments (6): 1 Gold, 2 RoyalBlue(+TextBlue), 3 Red, 4 Black(+TextBlack), 5 White(+TextWhite), 6 Beige.

## Heights above the 3.0 mm gold plate
| h | layers |
|---|---|
| 1.8 | TextWhite (Universe Dance School, Athaliah), TextBlack (My Third, 2026), TextBlue (Nutcracker) |
| 1.6 | Gold (rim, ring, snowflakes, bars, crowns) — 4 bars rounded 1.0→1.6 |
| 1.0 | Black (inner outlines, hat, boots, belt, mustache, eyes) |
| 0.8 | White, Red, Beige |
| 0.4 | RoyalBlue |
| gems | hat gem + bottom crown gem: red domes, flush with gold, top ~1.0–1.2 above gold |

## Done so far (in order)
1. Source = ChatGPT flat art `Images\Warm beige nutcracker ornament.png` (transparent PNG).
2. Text on its own tier; real colors (no neon). Nutcracker = blue, its black outline removed (white field).
3. Stray blue shape left of "N" removed (gap = white field). Black slivers under "Nutcracker" removed.
4. Snowflakes + the 4 bars beside them: black outlines removed (plain gold on white).
5. Gold base plate (not blue). Only the **outer** black edge around the whole ornament → gold; **inner outlines stay black** (user was upset when all outlines went gold — don't repeat).
6. Hat gem + bottom crown gem: black ring → red, built as domes cut flush into the gold (`--dome`).
7. Last request (build started, **not yet checked by user**): bevel/round the 4 horizontal bars next to the snowflakes (`--round`, stepped 10 layers, edges 1.0 → middle 1.6). Build finished; log: `G:\gimp-mcp\Projects\SVG\MTOrnament\Scripts\work\last_build.log`.

## How to rebuild — run `bash Scripts/rebuild_full.sh` (all current args baked in; prints JOB CHECK). Design passes = .blend only (no 3MF); `bash Scripts/rebuild_full.sh final` writes + checks the 3MFs once the design is done. Details (everything lives in `G:\gimp-mcp\Projects\SVG\MTOrnament\Scripts\`)
- `text_tiers2.py` / `text_tiers_mark.py`: make the edited source images (real colors → `Images\MTOrnament_text_tiers.png`; marker colors for tracing). All per-feature edits (text masks, outline removals, gem rings) live here — edit **both** files the same way.
- `rebuild.sh`: full chain = images → trace with marker colors (green/magenta/cyan, tracing only) → copy to v9 and swap marker hex to real hex → keychain build. Run:
  ```
  bash "G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/rebuild.sh" --dome "Red:18.90,68.86" --dome "Red:49.63,9.00" --round "Gold:37.50,63.55" --round "Gold:62.26,63.55" --round "Gold:37.08,39.09" --round "Gold:62.21,39.14" --dome "Gold:18.77,78.02" --dome "Gold:15.42,55.01:0.4" --dome "Gold:22.34,55.04:0.4" --dome "Gold:15.47,52.68:0.4" --dome "Gold:22.18,52.70:0.4" --dome "Gold:15.54,50.32:0.4" --dome "Gold:22.18,50.34:0.4" --zone "G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/work/nut_zone.json:1.0" --pillow "G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/work/gloves.json:0.4"
  ```
  (coords = keychain mm, as Blender shows). Keychain-only rebuild: same args to `Scripts\kc\keychain_run.py` (see last line of rebuild.sh).
- `kc\keychain.py` = proposed tool update (not installed). vs workflow original adds: `--tab none` (art ring as hanger), one filament per distinct hex (same-color layers share), `--dome`, `--round`. `kc\keychain_blender.py` = Blender half with dome + round. `*_orig.py` = untouched originals. `keychain_run.py` = same as keychain.py but HERE points to `Scripts\kc` (uses the patched Blender half).
- Install (user does it; workflow folder is read-only for agents): copy `kc\keychain.py` and `kc\keychain_blender.py` into `G:\Blender\blender-mcp\Projects\Workflows\SVG Keychain\`.
- `bl.py <code.py>`: send Python to the live Blender (BlenderMCP add-on socket 127.0.0.1:9876; needs sandbox off). Use to read the user's selection (`bpy.context.selected_objects`, edit-mode selected verts). GIMP's MCP moved to 9877 (2026-12-03), so both can run.

## Working rules learned (user)
- Never neon/marker colors in anything the user sees; text colors are white, black, blue.
- Fix at the source + rebuild (Blender-only edits don't reach the 3MF); overwrite v9 + v1, no new versions.
- Start long jobs in background, then say nothing; user checks results. No polling, no status chatter.
- Blender: user reloads with File > Revert (tip: Preferences > Save & Load > uncheck Load UI to keep their view).
- Be concise.

## Open / next
- Jagged hill edges fixed (2026-12-04): pillow no longer cuts art on the pixel region outline (zig-zag where it ran along the art edge). Art pieces >= 85% inside the hills move WHOLE (own smooth outline); pieces spanning 2 hills split on straight "cells" lines from legs.json (x=263 px, waist, ankle y=889), 0.02 mm apart; big pieces reaching in are cut 0.4 mm outside the region, clipped to the zone edge; pinches opened (0.02). Hill field computed on the real footprint. JOB CHECK extras = 29 (18 hill pieces).
- Hills (2026-12-03 late): legs looked like "mountains" (distance profile = sharp ridge). legs.json now "profile": "hill" (Poisson/soap-film inflate, height ~ (u/umax)^0.6, kc hill_field) with 5 regions: belt (one thin hill), 2 legs (skirt blue/gold/red + pants + cuffs, split x=263 px), 2 boots. Gloves keep the old profile. JOB CHECK extras = 34.
- Legs (2026-12-03): --pillow legs.json:0.4 = one smooth rounded top per leg (pant+cuff+boot), height from the whole leg region -> V crease between legs. pillow json now "wkts" list (one region each). Regions from text_tiers2.py (work/gloves.json, legs.json, pillows.png).
- Smooth tops (2026-12-03 late): --round and --pillow now build ONE smooth curved top (dense Delaunay + height by distance to edge) instead of 10 terraces; zero-area slivers dropped. JOB CHECK extras = 11.
- Gloves: new kc `--pillow area.json:h` (stepped soft dome, thin thumb stays lower); glove masks from text_tiers2.py -> work/gloves.json. Edges 1.0 -> middle 1.4.
- 2026-12-03 late: --border default 0 in kc (user rule) -> keychain 99.33 x 107.27, ALL coords shifted -1.5 mm (command above updated). 6 coat buttons = small gold domes :0.4 (top 1.4).
- Nutcracker flat (2026-12-03): `--zone` (new kc option) = whole figure at 1.0 mm (Black height); zone parts are own objects "<Color> zone" (same filament). Hat gem + ball domes sides 1.0, top 2.2. Zone mask written by text_tiers2.py -> Scripts/work/nut_zone.json (+ .png). kc fixes: dome uses art object not plate; 0.3 mm same-colour gap round domes.
- **Pending, not built yet (2026-12-03 eve):** user batching changes; Qwen will run the rebuild (see memory batch-edits-qwen-runs).
  - Hat top gold band -> black (both text_tiers scripts).
  - Gold ball on hat: outline top/sides -> blue; dome via `--dome "Gold:20.27,79.68"` (added to command above; ball d ~3.5 mm, top 2.8 above plate).
  - Hat brim spans full hat width (end outlines -> gold).
  - Nutcracker: ALL thin black outlines removed (neighbour colours meet); solid black kept (hat, boots, belt, mustache, eyes). Figure mask = coloured pieces inside box NUTC minus NOTFIG list; ring/ribbon outlines untouched. Note: hair + right glove now touch the white field directly.
- User to check the rounded bars in Blender.
- Small gold ✦ sparkles next to the top snowflake still have black outlines (user hasn't asked).
- Not done: PROJECT.md v9 row is outdated (says marker colors); keychain `Project.md` log rows; workflow doc notes for `--tab none`, shared filaments, `--dome`, `--round`; renders / release.
