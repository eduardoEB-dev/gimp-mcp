# TryCatch Designs: Cup Pipeline (art image → Etsy-ready 3MF)

**For Qwen and other agents.** This is the bridge that runs the cup workflows **one after the other**, carrying each step's output into the next. It doesn't replace them: for each step, read **only** that step's workflow doc and follow it. This doc says what goes in, what must come out, and the gate to pass before moving on. **Each workflow doc carries its own rules** (Agent rules, folders, gates), so a workflow given alone runs the same way; the step notes below add only the state-file wiring and repeat key gates.

**Step runner (start here, 2026-12-02).** `python -I "G:\gimp-mcp\Projects\Workflow\Cup Pipeline\step.py" init "<project folder>" --design <Name>`, then follow each card. Project folder = the folder holding the art's `Images\` / `Final\` (e.g. `G:\gimp-mcp\Projects\Teams\SmithsonValley`); `--design` = that folder's name. Cup / lid art may each be an **image** (SVG Creation runs) or a **finished layer set** folder with `layers.json` (e.g. `<project>\Final\SV`: SVG Creation is skipped). Its step state (`<project>\StepRuns\Pipeline_vN\`) **replaces `PIPELINE.md`** (inputs = `step.py var`, decisions = `step.py fact`). Each workflow runs as its own step run that the pipeline starts for you: drive it with its own `step.py` until ALL STEPS DONE, then `run` the pipeline again. Autopilot: only 3 user stops (add filaments, Painted approval, real blockers); every other ASK card is approved with `--said "autopilot: <what + why>"`. The `PIPELINE.md` sections below are for older runs that already have one.

**Never create, edit, move or delete anything in a workflow folder** (`G:\gimp-mcp\Projects\Workflow\`, `G:\Blender\blender-mcp\Projects\Workflows\`). Files you write (state file, spec JSON, description HTML) go in the **project folder**.

**Only run the workflows' tools.** Never write your own scripts, never read a tool's `.py` to debug it, and never hand-make or hand-edit SVGs, masks, polygons, `layers.json` or 3MFs. When a tool's output is wrong:
1. Look the symptom up in that workflow's **Fixing problems** / **Agent rules** and change the flags.
2. Rebuild into a new version folder.
3. After **2 failed tries**, stop and **ASK**. Show the command, its output and the check image.

A missing color or a broken layer is a flags problem, not a code problem.

**No MCP.** Every step is a `python -I <tool>.py` shell command. Tools that need Blender start it headless themselves. Never use Blender MCP or GIMP MCP (`execute_blender_code`, `get_addon_status`, GIMP tools; only exception: GIMP to clean an image's background in step 1), and never wait for or ask about an MCP connection. "Not connected" is not a blocker: run the shell command.
- Run commands **only with the shell tool** (bash/PowerShell). Never through MCP tools (e.g. `gimp.exec_python` + `subprocess`, `execute_blender_code`) and never through a JavaScript `execute`/Code Mode tool.
- **No shell tool in this session?** Don't hunt for one or work around it. Write `Status: waiting for user (no shell tool)` in `PIPELINE.md` and tell the user: "Start a new OpenCode chat in the **Build** agent and say: continue from PIPELINE.md". Then stop.

**Folders (Drafts until release).** Every cup 3MF (Final, Repaired, Painted, optimized, snap-in) goes in `G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\`. Work folders: `Drafts\<Name>\work\` (latest), `Drafts\<Name>\old\` (older). Only the **3MF Release** output (optimized + thumbnails) goes in `NewCupProject\Final\<Group>\<Name>\` (Group = `Teams` or `Characters`). `Final\` root holds only `Cooler Cup Base - Final.3mf`.

## The state file: `<project>\PIPELINE.md`

All data that passes between steps lives here. **Read it first, every session.** After each step, fill in its outputs, set **Step** and **Next**, and save. After a compaction or a new session, read it and continue from **Next**. Don't re-read workflow docs of finished steps.

**Rules for this file:**
- Copy the template below **exactly**: same headings, same lines. No own tables or sections.
- **Every path is a full absolute path** (starts with a drive letter). Never `Drafts\...` or `Work\...` alone: the project folder (`G:\gimp-mcp\...`) and the cup folder (`G:\Blender\...`) are on different roots.
- Fill an Outputs line **only** with a file you saw the tool write (`wrote <path>`) **and** that exists. Before saying a folder or file is missing, check its full path from **Paths**.
- Name only tools from the workflow docs. Never invent a tool name.
- **Track everything here, at once.** Your chat memory gets lost (compaction, new session, other agent). The moment you learn or settle something, write it to this file **before** doing the next action:
  - every user answer, approval and correction → **Decisions** (quote the user's words, with the date)
  - every file a tool wrote → **Outputs** (full path)
  - every command you ran, with its gate line → **Log**
  - Old results that are now invalid: mark the line `VOID (<date>, <reason>)` and keep it. Never delete history.
- **If an edit to this file fails twice,** re-write the whole file (read it, then write it back in full). Don't keep retrying the same edit.
- **When resuming,** trust this file over your memory. If the file and your memory disagree, re-check on disk and fix the file.

```markdown
# PIPELINE: <Name>   (started <date>)
Step: <n. name>   Status: <running | waiting for user | done>
Next: <exact next action or command, full paths>

## Paths (fixed)
Project:   G:\gimp-mcp\Projects\<...>\<Name>
Cup drafts: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\
Cup work:   G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\work\
Release:    G:\Blender\blender-mcp\Projects\NewCupProject\Final\<Group>\<Name>\
Cup layer set: <Project>\Final\<Name>\      Lid layer set: <Project>\Final\<Name>Lid\

## Inputs
Project: <project folder>          Name: <Name (internal, may be a brand)>
Cup art: <image/svg path>          Lid art: <image/svg path | none>
Lid hole rule: <"hole may go through the art (user: ...)" | "keep hole clear">
Colors (user): <e.g. White, Navy, Red>   Body: #FFFFFF (always White unless the user says otherwise)
Printers: <X2D | A1mini | both>    Title: <generic title, no brand names>
Group: <Teams | Characters>
Mode: autopilot   (guided only if the user asks; see Autopilot)
Background: <theme from Renders → Backgrounds>   Render out: <G:\gimp-mcp\Projects\Cup\Ad Images\<Name>\>

## Outputs (fill as you go)
1 Cup layer set:  
1 Lid layer set:  
2 Cup work:        Lid work:  
2 Final 3MF:  
3 Repaired 3MF:   (only if step 3 ran)
4 Paint 3MF in:   (Final, or Repaired)
5 Painted 3MF:  
5b Snap-In 3MF:  
6 Optimized:      X2D:            A1mini:  
6 Snap-In opt:    X2D:            A1mini:  
7 Hero:           Drafts:  
8 Release:        X2D:            A1mini:            Audit:  
8 Snap-In rel:    X2D:            A1mini:  

## Decisions (user answers, approvals, corrections: never ask these again)
<date> <step> "<user's words>" → <what it means for the run>

## Log
<date> <step> <command (full paths)> → <gate line / result>
```

## Step 0: start (no state file yet)

The user may give only this doc's folder plus images (attached or as paths) or a project folder. Then:
1. **Find the state file.** Is there a `PIPELINE.md` in the project folder the user named, or in the folder holding the images (or its parent, when the images sit in `Images\`)? If yes, read it and continue from **Next**. If no, set it up as below.
2. **Collect the inputs from the prompt.**
   - Project folder: the one the user named, else the parent of `Images\`.
   - Name: the project folder's name.
   - Image files: attached images have a `source:` path, so use that. Copy nothing.
3. **ASK once**, in one numbered message, for every input that's still missing. Offer a default where one exists:
   - Which image goes on the **cup** and which on the **lid**, or no lid. Default: a round/badge image goes on the lid, the other on the cup.
   - **Lid hole rule:** may the straw hole sit inside the art (where?), or must it stay clear?
   - **Art colors** (filaments). **Don't ask the body color: the cup body is always White `#FFFFFF`** (it also covers the white parts of the art). Never use an art color (e.g. navy) as the body, even if it is the art's main color. Only use another body color if the user's own message names one.
   - **Printers:** X2D, A1mini or both.
   - **Title:** generic, with no team, brand or character names. Give 3 options, e.g. "<Trait> <Place> <Sport> Team Cooler Cup".
   - **Background:** list the groups and themes from `Render_Workflow.md` → **Backgrounds** and suggest one.
4. **Write `<project>\PIPELINE.md`** from the template with the answers, set Render out = `G:\gimp-mcp\Projects\Cup\Ad Images\<Name>\` and Next = step 1. Then go on to step 1.

Prompt that starts a new cup:
```
Follow G:\gimp-mcp\Projects\Workflow\Cup Pipeline\Cup_Pipeline_Workflow.md
Cup art: <path>   Lid art: <path | none>   (or just: Project: <folder>)
```
Anything left out of the prompt is asked for in step 0.3.

## Steps

| # | Step | Workflow doc (read only this one) | In (from state) | Out (write to state) | Gate (must see before moving on) |
|---|---|---|---|---|---|
| 1 | SVG Creation | `G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md` | Cup art, Lid art, Colors | `<project>\Final\<Name>\` (cup), `<project>\Final\<Name>Lid\` (lid) | User approved + finalized each set; `layers.json` present |
| 2 | SVG Cup Append | `G:\gimp-mcp\Projects\Workflow\SVG Cup Append\SVG_Cup_Append_Workflow.md` | layer sets, Lid hole rule | Final `G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\<Name> Cooler Cup - Final.3mf`, work folders | `3MF validation PASS` + `wrote <path>` |
| 3 | SVG Cup Repair (**only if step 2 or a validator FAILed**) | `G:\gimp-mcp\Projects\Workflow\SVG Cup Repair\SVG_Cup_Repair_Workflow.md` | Final 3MF or failed work folder | Repaired 3MF | Validator exit 0 on the repaired file |
| 4 | **STOP: add filaments** | (this doc, below) | Final/Repaired 3MF | path + filament chart to the user | User says filaments are added |
| 5 | SVG Cup Paint | `G:\gimp-mcp\Projects\Workflow\SVG Cup Paint\SVG_Cup_Paint_Workflow.md` | 3MF from step 4 | `<cup> - Painted.3mf` | all `N/N triangles` + `3MF validation PASS` + **user approved the painted file** |
| 5b | Snap-in logo (**always**) | `G:\gimp-mcp\Projects\Workflow\SVG Cup Append\SVG_Cup_Append_Workflow.md`, section "Snap-in logo" | Painted 3MF | `Drafts\<Name>\<Name> Cooler Cup - Snap-In Logo.3mf` | `3MF validation PASS` + `wrote <path>`; one `paint <code>` line per art color (not only `paint -`) |
| 6 | 3MF Print Optimize (**4 runs** = Painted + Snap-In × each printer) | `G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\WORKFLOW.md` | Painted 3MF, Snap-In 3MF, Printers | `..._x2d_optimized.3mf`, `..._a1mini_optimized.3mf` (for both files) | `RESULT: PASS` per run + file listing shows all 4 files |
| 7 | Renders | `G:\gimp-mcp\Projects\Workflow\Renders\Render_Workflow.md` | Painted 3MF, Background, Render out | `<Render out>\Drafts\*_logo.png`, hero | User OK'd the test contact sheet; final run printed `RENDERED` per shot |
| 8 | 3MF Release (once per printer, **for both optimized sets**) | `G:\gimp-mcp\Projects\Workflow\3MF_Release\3MF_Release_Workflow.md` | Optimized 3MFs, Title, hero + Drafts | `NewCupProject\Final\<Group>\<Name>\<Title> X2D.3mf` / `<Title> A1 mini.3mf` | `DISCREPANCIES: none` for every file **and** `AUDIT PASS` on the release folder |

### Step notes (what each doc doesn't know)

**1. SVG Creation.** `<project>` is always the **full** Project path from the state file (e.g. `G:\gimp-mcp\Projects\Texans`), never just the name: a bare name lands inside the workflow folder (`new_project.py` now refuses it). One layer set per artwork: the cup art and the lid art are **separate** sets (`--next <Name>` and `--next <Name>Lid`). Use the user's **Colors** as the palette starting point; guided: the doc's own ASKs (palette, sample approval, finalize) apply; autopilot: decide them per **Autopilot**. **Size is never asked** (cup or lid): use the Creation doc's *Standard cup front sizing* preset. Box 54 × 72 mm: width/height ≥ 0.75 → `--width-mm 54`, else `--height-mm 72`. Hard max on the cup: 60 mm wide × 80.75 mm tall (smooth front between the grip ribs, ~6.6 mm padding per side at 60). State the size in the plan and build. JPGs have no transparency, so expect background cleanup (doc: *Clean up difficult opaque backgrounds*). **Always clean the background.** A layer set holds only the subject: no background, backing rectangle or edge halo in any color. Try the flags first (`--bg alpha` / `--bg color`, `--bg-tol`, `--cut-hole`, `--erase`); if they can't do it, clean a copy of the image in GIMP (SVG Creation step 3, *Clean up difficult opaque backgrounds*). **Unsure** whether a part is background or subject, or whether the cleanup is right → show `_check.png` (and the cleaned PNG) and **ASK** the user to validate before going on. **Approve from `_check.png`** (look at it, show it to the user). Never try to render the SVGs yourself. **Gate per set:** its `layers.json` `source` is that set's image (cup art vs lid art), and its colors match the state file's colors for that art (e.g. a lid with silver lists Silver). Finalize the cup set to `<project>\Final\<Name>\` and the lid set to `<project>\Final\<Name>Lid\`, never one inside the other. Read the Creation doc's **Agent rules** before the first build:
- **Art in several separate pieces** (e.g. two horns split by a white gap): `--keep all --min-blob 400`, or the smaller pieces silently vanish.
- **PNG with a baked-in white background:** `--suggest` shows subject = the whole canvas. Use `--bg color`.
- **White parts in the art** (star, keyline): keep White as its own layer, even on a white body, so the part can be repainted for another body color. Thin white edge outlines are edge blends: `--map` them to the neighbor color, then `--bg-tol`.

**2. SVG Cup Append.** Src = `NewCupProject\Final\Cooler Cup Base - Final.3mf`. Cup and lid art differ → **two runs, one final file** (doc step 2): cup run out = `<cup work>\Work\cup_only.3mf`, then `--target lid` with src = that file and out = the Final path (`Drafts\<Name>\<Name> Cooler Cup - Final.3mf`) **plus `--work "<Cup work>\Lid"`**: without it the lid work lands in a stray `Drafts\<Name>Lid\` folder. **Lid hole rule** from the state file decides the placement: if the user said the hole may sit inside the art (e.g. "between the horns"), that is the explicit OK for `--lid-place through`. Check the lid dry-run preview: the hole must land in the gap the user named, not cut through a feature (guided: **ASK** with it; autopilot: decide per **Autopilot**). On `FAIL`: set Next = step 3 and stop. **The lid run's src MUST be `<Cup work>\Work\cup_only.3mf`**, never the base or a copy of it, or the cup art is lost. **Gate (cup art kept):** run `validate_3mf.py` on the base, on `cup_only.3mf` and on the Final. The cup object's (`object_21`) `triangles=` must be **higher** than the base's, and equal in `cup_only` and the Final. Equal to the base = no cup art: redo the lid run from `cup_only.3mf`. **Gate:** `Drafts\<Name>\work\STL\` has one `<Name> - <Color>.stl` per cup color and one `<Name> Lid - <Color>.stl` per lid color. **Redoing a cup:** first move the old `Drafts\<Name>\work\` and any old cup 3MFs to `Drafts\<Name>\old\vN\` (delete nothing): paint searches `work\` first and would match stale art. Never write to `NewCupProject\Work\`.

**3. SVG Cup Repair.** Skip it (write `skipped: PASS` in the log) when step 2 passed. Otherwise it's diagnose → propose → **stop for approval**, per its doc (autopilot: test on a copy and continue per **Autopilot**).

**4. STOP: add filaments.** The base cup doesn't carry the art's filaments, so paint can't finish by itself. Do this, then end your turn:
1. Run `python -I cup_paint.py "<3MF from step 4>" --body "#FFFFFF"` (or the user's named body color) from `G:\gimp-mcp\Projects\Workflow\SVG Cup Paint\`. It finds the colors, and when filaments are missing it stops with `ERROR ... needs N` and prints the **Filaments for this cup** table. (If it prints `wrote <path>` instead, all filaments were already there: skip to step 5's check.)
2. Send the user **one message** with:
   - **File to open in Bambu Studio:** the full path of the 3MF.
   - The **Filaments for this cup** table, copied unchanged (slot, color, hex, RGB, status, `**ADD**` marks).
   - Printer to pick while adding: X2D if the slot count > 4; with **both** printers, add them on X2D (optimize converts to A1mini later). If slots > 4 and A1mini is wanted, **ASK** which colors may share a slot (they become `--slots` in step 5).
   - "Add each **ADD** row as a filament with that hex, save, and tell me when done." A color that's listed twice (cup + lid, same name) is **not** added twice; see step 5's one-slot rule.
3. Set Status = `waiting for user`, Next = `step 5: cup_paint.py "<path>"`. **Stop.**

**5. SVG Cup Paint.** Rerun the same command (plus any `--slots`). Don't ask again about what step 4 settled. **STOP after Paint: approval + custom colors.** After `3MF validation PASS`: give the user the Painted 3MF path, the color → slot lines and any WARNING, and **ASK** them to open it in Bambu Studio, check the paint (each art color right, nothing missing, no bleed onto the cup body) and **change any colors they want** (cup body, cap, art filaments, extra filaments or paint), then save and reply OK (with the new file name if they used Save As). Set Status = `waiting for user`, Next = `step 5b (after paint approval)`, then **stop**. Only the user's OK moves on to 5b. On the OK:
- Record their words and every color change in **Decisions**. Painted 3MF in the state file = the file they saved. Steps 5b, 6 and 7 all use that file, so the snap-in, optimized files and renders get their colors.
- **Never rerun `cup_paint.py` after the user edited the Painted file**: it rebuilds Painted from the Final and their colors are lost. Never pass `--body "#FFFFFF"` again and never "fix" a non-white cup or cap: colors the user set here win over the White-body rule.
- Run `python -I "..\SVG Cup Append\validate_3mf.py" "<saved file>"` (Bambu can weld color seams on save). PASS → 5b. FAIL → report the lines and **ASK**.
- A paint problem → follow the Paint doc's table / **ASK**, rerun on the Final (only if they haven't edited colors yet, else **ASK** first), stop again. The "map each slot to the AMS spool" note is still only for the end report. **Never ask the user to switch the printer** (a Painted file still on the base's A1 mini is normal): step 6 `optimize.py run --printer <P>` switches it. Only mention it. **Gate:** paint must print a `cup art:` line (and a `lid art:` line when there is lid art). Missing `cup art:` = the Final has no cup relief: go back to step 2. Run paint on the Final only, never on a `- Painted` file (that makes `- Painted - Painted`). Counts a few triangles over (e.g. `20280/20276`, < 0.1%) are fine; under, or more than 0.5% off → report and **ASK**.
- **Same color name on cup and lid = one slot**, even if the hexes differ a little (e.g. lid Navy `#1C294B`, cup Navy `#041E42`). If the step 4 table lists a color twice, pass `--slots "<Color>=<slot of the cup's one>"` instead of adding a filament. Filament count = the distinct color **names** in Colors (white body shares White).

**5b. Snap-in logo.** Always, once the user approved the Painted 3MF: every cup ships as two releases, embedded logo and snap-in logo. Src = the **Painted** 3MF (the insert takes its paint; `cup_insert.py` refuses an unpainted relief). Body paint (stripes, red ribs) is carried over to the pocketed cup. **Cup color:** the bare cup takes slot 1 of the Painted file: White, or the color the user set at the Paint stop (**Decisions**). Keep it; don't stop over a non-White slot 1 the user chose. If they put the cup body on another slot, pass `--cup-extruder <that slot>`. Dry run, check the 3 previews, then write. No user stop unless an `ERROR` line.

**6. 3MF Print Optimize.** Src = the Painted 3MF, then the Snap-In 3MF (same answers; the doc adds ironing + `layer_height=0.2` for the `* Insert` logos). It's a Cooler Cup, so the doc's fixed answers apply (functional, supports off, rotate/space as NEXT says). Run plan → run **separately for each printer** in Printers (`--printer X2D`, then `--printer A1mini`). A1mini `AMS holds 4` FAIL → **ASK** per that doc; never merge colors yourself.
- **Cup body = profile values (user rule, 2026-12-01):** the cup object keeps 0.16 HQ layer, 3 walls, 10% infill. Never `--override` layer_height/wall_loops/sparse_infill_density on it (plan handles it; check FAILs `Cooler Cup body overrides ...`). Other parts stay 4 walls/15%. Never switch to 0.20 Standard.
- **5+ colours = X2D only (user rule, 2026-12-01):** any plate with more than 4 colours → no A1mini file, X2D (dual AMS) only. Don't ask, don't merge; skip the A1mini runs and note "X2D only (5+ colours)" in the state file. Exception: exactly 5 colours and the user said the extra one is paused + swapped by hand (Snoopy) → A1mini run with `--manual-swap`.
- **Both printers = 4 runs:** Painted × X2D, Painted × A1mini, Snap-In × X2D, Snap-In × A1mini. `optimize.py` switches the printer itself; never ask the user to change it in Bambu Studio.
- **A1mini `does not fit` with `--space` (user rule, 2026-11-30):** plate 2 (5 parts) can't get 15 mm gaps on the 180 mm bed. Rerun the A1mini run **without** `--space` and accept the spacing WARNs (same as the Texans release). Don't ask.
- **Don't write `run_log.md`** (user rule, 2026-11-30: the workflow folder is write-protected). Put the run_log row in `PIPELINE.md` → Log and in the end report; the user copies it.
- **Support questions are never asked.** The plan prints `Supports ON ... or OFF?` + `STOP HERE` for every cup. Ignore that: the answer is always OFF. Go straight to `run` in the same turn. Never offer the 0.12 painted-layer option either; keep the plan's choice.
- **Object ids** come from **this** file's plan, never from an older file. Supports off = every object the plan lists with `enable_support=1`, all in **one** `--override` (several `--override` flags lose all but the last). Insert = the object named `* Insert`.
- **Gate:** list `Drafts\<Name>\*_optimized.3mf`. It must show exactly 2 × (number of printers) files. Paste each run's `RESULT:` line. A missing file = that run didn't happen: run it, never report or log it as done.

**7. Renders.** Src = the **Painted** 3MF (not optimized). Output = **Render out**. Write `<Render out>\spec.json` with at least `{"theme": "<Background>"}` plus any extra keys from the Backgrounds table (e.g. `"cap_rot_deg": 0` if the test shows the cap text upside down). Test pass → show the user the contact sheet (autopilot: check it yourself) → final pass. Hero = `Drafts\hero_cup_logo.png` (or `pair_hero_logo.png` with 2 cups); record it in the state file.

**8. 3MF Release.** Snap-in title = `<Title> - Snap-In Logo`; its description adds one line (the logo is a separate multi-color piece that prints flat, ironed, and snaps into a pocket on the cup) and `snap-in logo` in the plate list. One run per optimized file, hero first, then the other `Drafts\*_logo.png` (never `stale\`). Title = state **Title** (already generic). Save the description HTML as `<project>\Release\<short-name>.html` (**not** in the workflow's `descriptions\` folder) and pass that path. Output: `NewCupProject\Final\<Group>\<Name>\<Title> X2D.3mf` and `<Title> A1 mini.3mf` (Group from the state file). This is the only step that writes in `Final\`. Over 20 MB: the reworked copy goes in `Final\<Group>\<Name>\Etsy\`. `<Name>` = the team or character name; make the folder first if missing. Write the description from the release doc's **Description template** with the **Brand details** links exactly (never other links); title and description never use team, character or internal names. `DISCREPANCIES:` must say `none`, anything listed → stop and **ASK**. Then audit the release folder (N = number of renders): `python -I G:\gimp-mcp\Projects\Workflow\3MF_Release\release_audit.py "<release folder>" --pictures <N> | findstr /C:"AUDIT" /C:"FAIL" /C:"WARN" /C:"OK"`. Needs `AUDIT PASS`; any `FAIL` → redo the release to a new output (never hand-edit a 3MF); after 2 tries **ASK**. Put the `AUDIT` line in the state file and the report. Step 8 is not DONE without `AUDIT PASS`.

## Autopilot (default)

**Mode: autopilot** unless the state file says `Mode: guided` (only when the user asks for it). The user trusts the agent to run the whole pipeline. **Stop for the user only at:**
1. **Step 4: add filaments** (only when paint needs filaments the 3MF doesn't have; the user must add them in Bambu).
2. **Step 5: Painted 3MF approval + custom colors** (cup body, cap, art). This is the pause before renders.
3. **A real blocker:** a tool error or gate FAIL still failing after 2 tries, or a choice the docs, Inputs and **Decisions** can't answer (e.g. A1mini `AMS holds 4`: which colors share a slot). Show the command, its output and the image.

Every other ASK or approval in a workflow doc is decided by the agent, as below. Write each decision to **Decisions** (`autopilot: <what you chose and why>`) and list them all in the end report.

| Step | Guided stop | Autopilot does instead |
|---|---|---|
| 1 | Palette, sample approval, finalize | Palette = the user's **Colors**. Self-approve the sample from `_check.png` with the Creation doc's checks (background gone, every color/feature present, `layers.json` colors = Colors, size per preset), then finalize. Unsure whether something is background or subject → keep the subject whole, note it |
| 2 | Lid placement; art touching ribs | Lid: **Lid hole rule** says through → `--lid-place through` when the dry-run preview puts the hole in the named gap; else the biggest `lid options` row that misses the hole. Art touching ribs → rerun with `--width-mm 54` |
| 3 | Repair fix approval | Apply the doc's fix for the diagnosed case **on a copy in `<work>\repair\`** (never edit the workflow folder). All of that fix's pass gates hold → write the Repaired 3MF, continue. Any gate fails → blocker. Put the proposed workflow-script change in the end report for the user |
| 6 | Plan questions | Cooler Cup fixed answers; anything else → blocker |
| 7 | Test contact sheet OK | Check the contact sheet yourself against the Render doc's checks (colors, cap orientation, framing); fix via `spec.json` and retest, then final pass |
| 8 | Description shown | Put the description in the end report |

## Where the pipeline stops for the user (guided mode)

| Step | Why |
|---|---|
| 1 | Palette / sample approval, finalize (never size) |
| 2 | Lid placement choice (lid dry-run preview); art touching ribs |
| 3 | Repair fix approval (only if it ran) |
| **4** | **Add filaments in Bambu** (file path + color chart given) |
| **5** | **Approve the Painted 3MF in Bambu + user's custom colors** (cup, cap, art; path + color → slot lines given) |
| 6 | Plan questions not covered by Cooler Cup rules; A1mini color limit |
| 7 | Test contact sheet OK |
| 8 | Render/model mismatch, description shown |

Everything else runs without asking. When a step finishes and nothing in this table applies, go straight to the next step.

**Run to the end.** These (autopilot: the 3 Autopilot stops) are the **only** stops. Never end your turn with a summary, a "Remaining (when ready)" list or "Done" while steps are left and none of the stops above is due. Finishing a step, fixing a redo, or the user saying "continue" all mean: update `PIPELINE.md`, then start the next step **in the same turn**. The only end-of-run message is the **Report at the end** after step 8.

## Report at the end

Final paths (Final, Painted, optimized per printer, Etsy per printer, Drafts folder, hero), each gate line, and the Log rows each workflow asked for (Append, Paint, Optimize, Renders, Release). The user adds those rows to the workflow docs.

## Log

| Date | Name | Steps run | Result |
|---|---|---|---|
| 2026-11-29 | Texans | 1–2, 4–8 (3 skipped) | DONE. Step 1 cup needed 1 retry (`--keep all`). X2D + A1 mini PASS (0 FAIL, 2 WARN). Release `Final\Teams\Texans\Horn Texas Football Team Cooler Cup X2D.3mf` / `A1 mini.3mf`. Qwen wrote release into `Etsy Texans\` w/ ` - Etsy` names; Claude moved/renamed |
