# SVG Keychain Workflow (SVG set → multi-color flat keychain 3MF, ironed top)

**For Qwen and other agents:** the user gives you a **folder of SVGs** (one per color, made by the SVG Creation workflow). You turn it into a printable **keychain**: one piece, flat back, colors raised on top, a real keychain hole. Same face as the SVG Sanitizer Holder, **without the casing, pins or biscuits**. One command builds it AND optimizes it (ironing, printers, 0.2 nozzle). Output: Bambu 3MFs (filaments already set), STLs, previews, .blend.

Do every step below without being asked. Stop and **ASK** only where a step says **ASK**. Never skip the dry run or the image check.

## User rules (do not break)

1. **No negative parts.** The keychain hole is a real hole in the mesh. Never add a Bambu "negative part".
2. **One piece, face UP, no supports.** Flat back on the bed, colors on top. One object, one plate.
3. **Thickness = plate 3.0 + relief 1.0 = 4.0 mm** (user, 2026-12-02). Thinner than the holder face (5.8) because nothing is glued on. Change only if the user asks (`--plate`, `--heights`).
4. **Size = the SVG's own size** (SVG Creation sets it, e.g. 70 mm tall). Only use `--width-mm` / `--height-mm` if the user asks.
5. **Keychain = real 4 mm hole in an r4 tab**, default on **top**, centered on a flat top edge.
6. **Ironed top.** Every 3MF gets `ironing_type top` + seam back, inner-outer-inner walls, gyroid (same as the shipped holder faces). Done by the tool, not by hand.
7. **Thin lines → 0.2 nozzle** (user rule, holder rule 11). The tool measures how much of each color is narrower than a 0.4 nozzle line (0.42 mm). Over **10%** → it also writes `... 0.2 nozzle.3mf` copies (auto). Keep the 0.4 files too. If a color is 3-10% thin, tell the user and offer `--nozzle02 yes`.
8. **One folder per design, versions inside:** `G:\Blender\blender-mcp\Projects\Keychain\<Name>\vN\` with `--out-dir` and `--name <Name>`. A re-run or variant = next `vN`. Never overwrite a version. Never make sibling folders like `<Name>_Big`.
9. **Names:** use **Green Monster** (`GreenMonster`), never "Grinch", in output folders, `--name`, 3MF and object names.
10. **Stages:** (1) **Dry run** → **ASK** (size/tab/thin lines OK?) → (2) **Build** (writes ironed 3MFs) → (3) **Bambu check** by the user → (4) **Renders** (Renders workflow). No color stop: colors come from the SVG hex.
11. **Never edit files in `Projects\Workflows\` or `G:\gimp-mcp\Projects\Workflow\`.** Never write your own scripts. Wrong output → change the flags (see **Fixing problems**). After **2 failed tries**, stop and **ASK**.

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\SVG Keychain\`. Run with `python -I` (Python 3.11, needs `shapely>=2 numpy pillow`). Blender 5.x is found automatically. Blender MCP is **not** needed.

| File | What it is |
|---|---|
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<SVG project>\Final\<Name>" --design <Name>`, then follow each card (dry run → ASK → build → Bambu → validate → thumb render → title → release). Runs keychain.py, writes the render spec, releases. Config `steps.json`, hooks `flow_hooks.py`, engine `..\_runner\engine.py` |
| `keychain.py` | **The only command you run** (without the step runner). Reads the SVGs, builds the keychain, calls Blender, writes + optimizes + validates the 3MFs |
| `keychain_blender.py` | Blender half (called by `keychain.py`; never run it yourself) |
| `..\3MF_Print_Optimize\convert_printer.py`, `apply_3mf.py`, `check_3mf.py` | Used automatically: printer/nozzle settings, ironing, final gate |
| `..\SVG Can Opener\validate_3mf.py` | Mesh checker (used automatically). Run it again on any file the user re-saves in Bambu |

```
python -I keychain.py "<svg folder>" --out-dir "G:\Blender\blender-mcp\Projects\Keychain\<Name>\vN" --name <Name> [options]
```

## Input

- Source art lives in an SVG Creation project, e.g. `G:\gimp-mcp\Projects\SVG\<Name>\` (SVG Creation layout: `Images\` source pictures, `Drafts\<Name>_vN\` layer sets, `Final\<Name>\` approved set, `PROJECT.md`).
- Use **`Final\<Name>`**. Only `Drafts` exists → **ASK** which draft.
- Files `<Name>_<Color>.svg` (+ `layers.json`). Files with `preview`, `AllColors` or `_check` in the name are skipped. No such files → **ASK** for the right folder.

## Output

```
G:\Blender\blender-mcp\Projects\Keychain\<Name>\vN\
  <Name> Keychain X2D.3mf                 <- ironed, X2D 0.4
  <Name> Keychain A1 mini.3mf             <- ironed, A1 mini 0.4 (only if <= 4 filaments)
  <Name> Keychain X2D 0.2 nozzle.3mf      <- only when thin lines (rule 7)
  <Name> Keychain A1 mini 0.2 nozzle.3mf  <- same, <= 4 filaments
  <Name> Keychain.blend
  STL\ <Name> Keychain - Body.stl, - <Color>.stl, - All.stl
  Images\layout.png        <- 2D: colors, magenta = thinner than a 0.4 line
  Images\preview_front.png <- top view
  Images\preview_angle.png <- relief depth
  Work\ job/mesh json, seed 3MF, plans, build.json
```

Each 3MF: **1 object** `<Name> Keychain`, one **part per color** (Body = outline color plate + one raised part per color), **1 plate**, filaments = SVG colors (1 = outline/base).

## Steps

1. **Check the input.** List the SVGs, colors, hex. Look at `_check.png` / the preview SVG. Extra bits (text, loose pieces) the user doesn't want? → `--keep-main`.
2. **Dry run.**
   ```
   python -I keychain.py "<Final\<Name>>" --out-dir "<...\Keychain\<Name>\vN>" --name <Name> --dry-run
   ```
   Read `art:`, `keychain:`, `keychain hole:`, `thin lines`, `0.2 nozzle:`. Every `@@ probe ... OK`, every `@@ part ... nonmanifold 0`.
3. **Look at the images:** `layout.png` (tab on top, hole outside the art, magenta thin spots), `preview_front.png` (all colors there, nothing missing vs the source), `preview_angle.png`.
4. **ASK the user:** "Keychain W×H×4.0 mm, tab top, thin lines: <worst color %> → 0.2 nozzle <yes/no>. Which printer (X2D, A1 mini, P1S ...)? OK?" Customer printer → `--printers` (e.g. `--printers P1S`; P1S has no 0.2 template). Attach `layout.png` + `preview_angle.png`.
5. **Build.** Same command without `--dry-run`. Require **all** of:
   - every `@@ part ... nonmanifold 0`, every `@@ probe ... OK`
   - per 3MF: `IRONING OK, 3MF validation PASS`, `check_3mf RESULT: PASS (0 FAIL, 0 WARN)`, `WROTE ...`
   - `filaments: ...`
   Any `ERROR` = that 3MF was not written. Report the lines and stop.
6. **Report:** 3MF paths, size, thickness, filaments, 0.2 yes/no, gate results, images. Say a Bambu check + test print are pending.
7. **Bambu check** (user): 1 plate, 1 object, N parts with the right colors, ironing on, no repair warnings. Re-saved file → `python -I "..\SVG Can Opener\validate_3mf.py" "<file>"`.
8. **Renders (thumbnail):** `G:\gimp-mcp\Projects\Workflow\Renders\run_blend.py` with the keychain `.blend` + the 3MF, output `<SVG project>\Ad Images` (the project holding `Final\<Name>`, e.g. `G:\gimp-mcp\Projects\SVG\BushLeague\Ad Images`), spec there (step.py writes it; by hand copy `G:\gimp-mcp\Projects\SVG\BushLeague\Ad Images\spec.json`: `tabletop`, `assign` Body/<outline> art=1 + one per color in filament order, one `extra_shots` `thumb` az -15 el 55 frame_mm ~1.3× keychain width, `exposure` -0.3). `--test --only thumb` → look → final `--only thumb` → `Drafts\thumb_logo.png`.
   **Release:** `G:\gimp-mcp\Projects\Workflow\3MF_Release\clean_3mf.py <3MF> "<vN>\Release\<Title> <Printer>.3mf" "<Title>" "<vN>\Release\<short>.html" <thumb_logo.png>`. Title: **ASK** (generic by rule; customer's own logo name OK if user says). Need `DISCREPANCIES: none`, then `check_3mf.py` PASS on the release file. Skip `release_audit.py` (cup-only).
9. **Log** a row at the bottom (in your report; the user adds it). Update `Projects\Keychain\Project.md` (`Current part` / `Next`).

## Options

| Option | Effect |
|---|---|
| `--dry-run` | Layout, previews, STLs, thin-line report only; no 3MF, no .blend |
| `--name N` / `--out-dir DIR` / `--force` | Output name, folder, overwrite (`--force` only with the user's OK) |
| `--keep-main PX` | Erode by PX svg px, keep the biggest piece, grow back (drops loose bits). 0 = off |
| `--width-mm W` / `--height-mm H` | Art size (default: SVG size) |
| `--plate 3.0` / `--heights "Black=1.5,Tan=1.0"` | Plate thickness / relief per color (default all 1.0) |
| `--outline C` | Plate (base) color (default Black, else White, else darkest) |
| `--merge Blue=Navy` | Fold one color into another (one filament less) |
| `--stack auto\|top\|outline` | Who wins overlaps (auto = top with layers.json) |
| `--fill-holes C` | Color for enclosed gaps (default outline) |
| `--border 0` / `--close 1.0` | Plate edge outside the art (default **0** = none; **ASK** in step 4, add only if the user wants a lip) / notch filling, mm |
| `--clean-px 0.5 --min-area-px 10` | Keep finer details when small pieces vanish |
| `--tab-angle 90` / `--tab-shift -4` | Tab direction (90 top, 180 left ...) / slide sideways, mm |
| `--printers X2D,A1mini` | Which 3MFs (also A1, P1S, P2S). A1mini auto-skipped above 4 filaments |
| `--nozzle02 auto\|yes\|no` / `--thin-limit 10` | 0.2 nozzle copies (auto = thin % over the limit) |

## Fixing problems

| Problem | Fix |
|---|---|
| `art color X reaches the keychain hole` / `tab line misses the plate` | `--tab-shift` / `--tab-angle` |
| `WARNING: color X vanished` | `--clean-px 0.5 --min-area-px 10` |
| `WARNING: plate has N holes` | Art has a see-through gap: `--close 2` or `--fill-holes <Color>`. **ASK** |
| Loose bits in `layout.png` | `--keep-main 25` (bigger cuts thicker joins) |
| `... exists; never overwrite` / `already has 3MFs` | Next `vN` folder |
| `A1MINI SKIP` | More than 4 colors: `--merge` near-identical shades (**ASK**) or X2D only |
| `check_3mf failed` / `validation FAIL` | Report the lines, don't hand over a file |
| Thin color 3-10% | Tell the user, offer `--nozzle02 yes` |

## Lessons learned

- Built from the holder face code (2026-12-02). Casing, pins, biscuits, scoops, ropes removed. Holder `holder_optimize.py` needs a Casing object, so the keychain irons inside `keychain.py`.
- **Seed 3MF must carry `filament_colour_type` + `filament_multi_colour`** per filament, else `convert_printer` leaves the template's 2-slot lists and `check_3mf` FAILs (`filament lists sized for N filaments`). The holder seed has the same gap (its shipped files passed after a Bambu re-save).
- Tab on a flat top edge: first build put it at a corner (first top vertex). Now centered on the flat top run.
- Thin-line check verified: SisterHood white P outline = 57.9% → 0.2 auto YES; BushLeague all colors < 0.3% → no.

## Log

| Date | SVGs | Output | Result |
|---|---|---|---|
| 2026-12-02 | `G:\gimp-mcp\Projects\Keychain\BushLeague\Final\BushLeague` (= Drafts v2), defaults | `Projects\Keychain\BushLeague\v1\` X2D + A1 mini | Tool test by Claude. 87.8×79.4×4.0, tab top centered, 4 filaments (Black, Tan, Olive, Orange), thin max 0.2% → no 0.2, probes OK, all parts manifold, ironing OK, validation PASS, check_3mf PASS. Not printed |
| 2026-12-02 | same, `--printers P1S --force` (customer prints on P1S) | `Projects\Keychain\BushLeague\v1\BushLeague Keychain P1S.3mf` | User approved, final. P1S only: X2D + A1 mini deleted on request. Gates PASS. **Ask which printer the customer has** before building (`--printers`) |
| 2026-12-02 | release | `Projects\Keychain\BushLeague\v1\Release\Bush League Keychain P1S.3mf` | Thumb render (tabletop, run_blend `thumb`) + clean_3mf: DISCREPANCIES none, check_3mf PASS, validation PASS |
