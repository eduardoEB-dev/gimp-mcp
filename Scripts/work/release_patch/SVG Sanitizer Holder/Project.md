# SVG Sanitizer Holder Workflow (SVG set → 2-piece PocketBac sanitizer holder)

**For Qwen and other agents:** the user gives you a **folder of SVGs** (one per color). You turn it into a printable **Bath & Body Works PocketBac holder** in **two pieces**: a multi-color **Face** (the art) and the **Casing** (the clip that holds the bottle, from a fixed template). The two are glued, lined up by short pieces of **1.75 mm filament** in small holes. Output is a Bambu 3MF (2 objects, filaments already set), STLs, previews and a .blend.

**Agents: run this workflow ONLY through `step.py`** (one step at a time, it runs the tools and checks each gate): `python -I step.py init "<svg folder>" --design <Name>`, then repeat `python -I step.py next "<out>"` and do only that card. Handoff: `<out>\Work\process-handoff.md`. Step order + gates: `steps.json` (card text comes from this file).

Do every step below without being asked. Stop and **ASK** only where a step says **ASK**. Never skip the dry run or the image check.

## User rules (do not break)

1. **No negative parts.** Every hole is a real hole in the mesh: keychain hole, thumb hole in the casing, pin holes. Never add a Bambu "negative part".
2. **Two pieces, no supports on the face.** Face prints **face UP** (flat back on the bed, colors on top). Casing prints **top plate DOWN**. The 3MF has **2 plates**: plate 1 = Face (multi-color), plate 2 = Casing (one color, no color swaps).
3. **Joint = 2 biscuits (default, user 2026-12-02); filament pins only with `--joint pins`.** `sanitizer_holder.py` cuts the joint at build time: the BUILD 3MF already has 2 slots in the face back + casing top plate and a **`Biscuits` part (2 × 10 × 4.8 × 2 by default) on the casing plate**. No later conversion step. (Old flow converted after optimize with `biscuits
un.py`; that tool remains only for re-slotting old pin 3MFs.)
   **Slot shape (user, 2026-12-02):** 26.4 long, 2.4 wide, 45° **chamfered mouth** (0.4, biscuit funnels in), straight walls (2.0 deep face / 2.8 casing), then a 45° **peaked roof** (+1.2) instead of a flat ceiling. Both slots open on the bed side, so a flat ceiling was a sagging bridge. Biscuit stays a plain rectangle and seats where the roof narrows to 2.0. Tool checks ≥ 0.8 mm solid above the ridge; a FAIL there → bigger `--width-mm` / `--cap-inset`, or `--joint pins`.
   **Pins option (`--joint pins`):** 4 × Ø2.4 blind holes for 1.75 mm filament (Cat-in-Hat couch convention), 45° cone tip, cut length printed by the tool (5.0 mm). Use only if the user asks for pins.
   The `.blend` and preview images still show the 4 pin spots (the joint is cut after Blender); STLs + 3MF have the biscuits.
4. **Face keeps the template depth** so it doesn't break: plate **4.3 mm** + relief to **5.8 mm** total (measured from the Minnie example face). Never make it thinner.
5. **Casing template stays intact.** Only the pin holes, the finger scoops (`--scoop`, on by default) and grip ribs (`--grip`, off) are added to the built casing. Do not edit `casing_template.stl`.
6. **Keychain = real 4 mm hole in an r4 tab** (same as the SVG Can Opener), default on **top**.
7. **Face only:** if the art has extra bits the user doesn't want (Grinch hands, text), drop them with `--keep-main`.
8. **One folder per design, versions inside:** `SanitizerHolder\<Name>\vN\` with `--out-dir` and `--name <Name>_vN`. A re-run or variant = next `vN`. Never make sibling folders like `<Name>_Base`. Never overwrite a version.
9. **Names:** use **Green Monster** (`GreenMonster`), never "Grinch", in output folders, `--name`, 3MF and object names. Source SVG folders may keep their own names.
10. **Stages, in order, stop between them:** (1) **Build** (steps 1-8 below) -> (2) **STOP: body color**, the user sets colors in Bambu and saves `<Name>_vN Sanitizer Holder - Colors.3mf` in the same `vN` folder -> (3) **Optimize** (step 9, ironing) -> (4) **Renders** (step 10, Renders workflow) -> (5) **Release** (step 11: ASK a generic title, then `release_holder.py`).
11. **Thin lines = suggest a 0.2 nozzle version** (user rule, 2026-12-02). If the art has thin outlines or small text (narrower than ~0.5 mm, e.g. the white outline round the SisterHood P), tell the user it will break up on a 0.4 nozzle and offer a 0.2 nozzle copy: `3MF_Print_Optimize\optimize.py run <src> "<src name> <Printer> 0.2 nozzle.3mf" --printer <P> --nozzle 0.2`. Keep the 0.4 files too.

## Tools

Everything is in `G:\Blender\blender-mcp\Projects\Workflows\SVG Sanitizer Holder\`. Run with `python -I` (Python 3.11, needs `shapely>=2 numpy pillow`). Blender 5.x is found automatically. Blender MCP is **not** needed.

| File | What it is |
|---|---|
| `sanitizer_holder.py` | **The only command you run.** Reads the SVGs, sizes the face, places the casing, calls Blender, writes the 3MF, validates it |
| `holder_blender.py` | Blender half (called by `sanitizer_holder.py`; never run it yourself) |
| `holder_optimize.py` | **Optimize stage only.** Input = the user's `... - Colors.3mf`. Irons the Face tops (`ironing_type top`) through `..\3MF_Print_Optimize\apply_3mf.py`; Casing untouched. Writes `... - Optimized.3mf` (X2D) and, if the file has **4 filaments or fewer**, `... - Optimized A1mini.3mf` (via `convert_printer.py`). Validates each, never overwrites, dry by default (`--apply` writes) |
| `casing_template.stl` / `.json` | The casing (46 × 51 × 26 mm), thumb hole already cut. **Do not edit** |
| `make_template.py` | One-time script that made the template from `Projects\SanitizerHolder\STL Example\Minnie_PocketBac_Holder.3mf`. Don't run it again |
| `..\SVG Can Opener\validate_3mf.py` | Mesh checker (used automatically). Run it again on any file the user re-saves in Bambu |
| `..\3MF_Print_Optimize\convert_printer.py` | Fills in Bambu printer/filament settings (default X2D 0.4) |

```
python -I sanitizer_holder.py "<svg folder>" [options]
```

## Input

- A folder with `<Name>_<Color>.svg` files, e.g. `G:\gimp-mcp\Projects\SVG\SVGs Drafts\Grinch_v1` (`Grinch_Black.svg`, `Grinch_Green.svg` ...). A `layers.json` is used if present but not needed. Files with `preview`, `AllColors` or `_check` in the name are skipped. The color hex comes from the first `fill="#..."` in each file.
- No `<Name>_<Color>.svg` files → **ASK** the user for the right folder.

## Output

`G:\Blender\blender-mcp\Projects\SanitizerHolder\<Name>\vN\` (always pass `--out-dir` + `--name <Name>_vN`, rule 8; without them the tool writes `SanitizerHolder\<--name>\`). If the folder has files that are not from this tool, the script stops: **ASK** before `--force` or another `--out-dir`.

```
<Name>\
  <Name> Sanitizer Holder.3mf     <- deliverable: plate 1 = object "Face" (1 part per color), plate 2 = object "Casing" (one color, no supports)
  <Name> Sanitizer Holder.blend   <- face, casing, print copy, assembly preview, filament pins
  STL\ ... - Face Body.stl, - Face <Color>.stl, - Face All.stl, - Casing.stl
  Images\layout.png               <- 2D check: face, casing outline (blue), casing showing (magenta), pins (orange), CAP side
  Images\preview_front.png        <- assembled, seen from the front (blue casing = shows)
  Images\preview_back.png         <- casing on the back of the face, filament pins
  Images\preview_angle.png, preview_cap.png (looking into the casing open end), preview_print.png (print layout), preview_cords.png (only with --ropes)
  Images\preview_product.png      <- shop-style render: Front View + Back View side by side, cap down, PocketBac stand-in in the casing
  Work\ job json, mesh json, seed 3MF, build.json
```

## The model

| Piece | Spec |
|---|---|
| Face | Art silhouette, holes filled, notches closed by **3 mm** (`--close`), no border by default (`--border 0`; **ASK** in step 4). Plate **4.3 mm** in the outline color (filament 1). Colors raised on top: outline **1.5**, others **1.0** (`--heights`) → **5.8 mm** total |
| Casing | `casing_template.stl` unchanged: 46 × 51 × 26, bottle slides in from the **open end**, round **thumb hole** in the closed end to push it out, open back. Top plate (glue side) is flat 42 × 47 |
| Cap side | `--cap down` (default): casing open end flush with the face's bottom edge, bottle cap pokes out under the chin. Hanging from the keychain, the gel sits at the cap |
| Placement | Casing slides along the cap edge to the spot where the least of it shows from the front |
| Base (`--base`, opt-in) | Only for art narrower than the casing at the cap edge (Providence P stem). Face plate grows a flat block (casing width + border, or `--base-width`) from the cap edge up past the casing; casing centered on the art, 0 mm² shows. Plain plate color, corners r3 |
| Finger scoops (`--scoop 2`, default on) | Rounded groove (r7) along the inner top edge of each arm at the open end, `--scoop` mm into the arm (default 2.0, 0 = off, max 2.5), end flared with a 1.5 mm round (no sharp corner). Fingers spread the arms, thumb pushes the bottle out through the thumb hole. Probes check groove empty, arm left, round end, outer wall intact |
| Grip ribs (`--grip`, opt-in, **not needed**) | Cap down = bottle could slide out. 1 rounded rib (r1, 18 mm long) on each inner side wall, sticks in `--grip` mm (try 0.5, max 0.8). Probes check rib solid, cavity clear, outer wall intact |
| Pins | 4 × Ø2.4 holes at casing (±17, ±12): face **2.4 + cone**, casing **3.0 + cone**. Casing plate is 5.2 mm deep there; only 4.0 at x ±15 and **1.6** in the middle, so never move pins inward. Pins that would land off the face are dropped (min 2) |
| Keychain | 4 mm hole in an r4 tab, 4.3 mm thick, on the face edge at its extreme point in `--tab-angle` (default 90 = top; 135 if cap is up). Hole ≥ 1 mm clear of the face so a ring threads |
| Size (default) | Smallest art width where the casing shows ≤ **10 mm²** from the front, not counting the 3 mm band at the open end (the mouth at the chin always shows a little). Grinch face only: art 68 → face 71 × 78 mm. Minnie example face is 70 × 60 |
| Filaments | 1 = outline/base color (face plate + casing), then the other colors. `--casing-color` changes the casing filament |

**Outline / base color** (`--outline`): default Black if present, else White, else the darkest. If the art's keyline is another color, pass it. If it isn't obvious, **ASK**.

## Steps

1. **Check the input.** List the SVGs, note the colors and hex. Look at the art (render it or open `*_preview.svg` if there is one). Is there anything that is not the main art (hands, text, a banner)? → plan `--keep-main` (step 2).
2. **Dry run.**
   ```
   python -I sanitizer_holder.py "<svg folder>" --dry-run [--keep-main 25] [--outline <Color>]
   ```
   - `keep-main ..: kept the biggest of N pieces, dropped N-1` → extra bits removed. If the wanted art was dropped or the unwanted bits are still there (see `layout.png`), change the number: bigger cuts thicker joins. Grinch_v1: **25** drops both hands.
   - Read `art:`, `casing: ... shows`, `pins:`, `face:`, `keychain hole:`.
   - **Every `@@ probe` line must say OK.** A `FAIL` means a hole broke through or a hole is closed: stop and report it.
   - Every `@@ part ... nonmanifold 0`.
3. **Look at the images** (open each PNG):
   - `layout.png`: blue casing outline inside the face? Magenta only along the cap edge? 4 orange pins? Keychain hole outside the art?
   - `preview_front.png`: all colors there, nothing missing? Little or no blue showing?
   - Thin outlines / small text (under ~0.5 mm)? → **suggest a 0.2 nozzle version** (rule 11).
   - `preview_back.png`: casing centered on the back, cap end at the face edge?
   - `preview_print.png`: face flat on the bed, casing top plate on the bed.
   - `preview_product.png`: front + back views, cap down, bottle stand-in in the casing. Show this one to the user.
4. **ASK the user**: "Face <W×H> mm, cap <side>, casing shows <N> mm² — OK? Bigger (`--width-mm`) hides more." Attach `layout.png` and `preview_front.png`.
   - **Auto size grew the face past ~80 mm wide, OR the art at the cap edge is narrower than the 46 mm casing** (stem, V foot, point): the tool grew the whole face just to hide the casing. **Never pick for the user. ASK with these options**, each with its face size from a dry run:
     a) **Flat base** (`--base --base-width <art width at its widest>`): normal size (`--width-mm 60`), the face plate fills in flat across the bottom, casing hidden (Providence v3, `Projects\SanitizerHolder\Providence\v3\Images\layout.png`).
     b) **Big face**: keep the auto size, which hides the casing but makes the holder large.
     c) **Normal size + some casing showing**: `--width-mm 60` (+ `--cap-inset`), and give the mm² that shows.
     Example SV logo (2026-12-02): the V foot is ~42 mm, so auto size reached 111×126 mm. It should have asked a/b/c.
5. **Adjust** (see Options) and dry-run again until the user is happy.
6. **Build.** Same command without `--dry-run` (add `--force` if the folder has a previous run). Require **all** of:
   - every `@@ part ... nonmanifold 0`
   - every `@@ probe ... OK`
   - `plate 1: ... multi-colour` (Face) and `plate 2: ...` (Casing)
   - `3MF validation PASS`
   - `wrote ...\<Name> Sanitizer Holder.3mf`

   If any is missing, the 3MF was not written. Report the lines above the failure.
7. **Report back**: 3MF path, face size and thickness, cap side, casing visible mm², pin count + **filament cut length**, filament list, validation PASS, the images. Say a Bambu check and a test print (bottle fit) are still pending.
8. **Bambu check** (user): 2 plates (plate 1 Face, plate 2 Casing), 1 object each; Face shows 1 part per color + Body (e.g. Body, White art, Navy) with the right colors; Casing object = 2 parts (Casing print + Biscuits, same color); Casing has no supports (prints clean top plate down, SisterHood v2 test print); no repair warnings. Re-saved file → `python -I "..\SVG Can Opener\validate_3mf.py" "<file>"`.
9. **Optimize** (only after the user saved `... - Colors.3mf`):
   ```
   python -I holder_optimize.py "<...\vN\<Name>_vN Sanitizer Holder - Colors.3mf>"            (dry: FACE / CASING / FILAMENTS / DRY OK)
   python -I holder_optimize.py "<...\vN\<Name>_vN Sanitizer Holder - Colors.3mf>" --apply
   ```
   Require: `IRONING OK` + `3MF validation PASS` + `WROTE ...` for each output (X2D; A1mini too when `FILAMENTS` <= 4, else `A1MINI SKIP`).
10. **Renders:** holders use `G:\gimp-mcp\Scripts\prep_holder_render.py` (assembled scene + specs from the build .blend + `- Optimized.3mf`) then `Render_Workflow.md`'s `run_blend.py` (test pass → user OK → final), for `Views` and `Pair`. `step.py` runs all of it; never `run_renders.py` (cups only). `preview_product.png` (front + back) is only the quick check. **Output always `G:\Blender\blender-mcp\Projects\SanitizerHolder\Ad Images\<Design>\`** (re-render → `vN` subfolder); never ask the path. **ASK the user the background theme.**
11. **Release** (3MF_Release workflow, holder version): **ASK** the release title. It is **generic** (no character / brand / team names: it names the files that go on Etsy). The design folder name (e.g. `Stitch`) is internal only, never in the title; **FLAG** it if it is a character or brand. Then `step.py` runs `G:\gimp-mcp\Scripts\release_holder.py --out "<vN folder>" "<Title>"` (dry) and `--apply`: `clean_3mf.py` sets Designer **TryCatch Designs**, the description with the TryCatch links, and the **Pair hero (front + back together)** as cover + thumbnails, the Views as model pictures; strips the design name from the object names inside; then `check_3mf.py` + `validate_3mf.py`. Writes `SanitizerHolder\Final\<Name>\<Title> X2D.3mf` (+ `<Title> A1 mini.3mf` **only if <= 4 colors**: the A1 mini holds 4; more = `A1MINI SKIP`, X2D only) (+ `<Title> X2D 0.2 nozzle.3mf` if the 0.2 copy was made). Never copy build / Optimized 3MFs into `Final` by hand.
12. **Log** a row at the bottom of this file. Update `Projects\SanitizerHolder\Project.md` (`Current part` / `Next`).

## Assembly (tell the user)

1. Glue the 2 printed biscuits into the casing top-plate slots (pins version: 4 pieces of 1.75 mm filament, length from the `pins:` line).
2. Glue the face on (biscuits into the face back slots). Biscuits lock side-to-side only: line the casing open end up with the face edge.
3. Slide the PocketBac in from the open end, cap first out. Push it out through the thumb hole.

## Options

| Option | Effect |
|---|---|
| `--dry-run` | Layout, previews, STLs only; no 3MF, no .blend |
| `--biscuit-len 10` | Longest biscuit, mm (default 10; user 2026-12-03: alignment only). Each biscuit shrinks to 6 and slides along the casing (x ±17) until it fits the face; `biscuit slot at casing x ..` lines say what it picked. No room for either → FAIL: bigger `--width-mm` or `--joint pins` |
| `--joint biscuits\|pins` | Face/casing joint: `biscuits` (default) = 2 peaked slots + Biscuits part on the casing plate; `pins` = 4 filament pin holes |
| `--name N` / `--out-dir DIR` / `--force` | Output name, folder, overwrite |
| `--keep-main PX` | Erode by PX svg px, keep the biggest piece, grow back: drops hands/text joined by thin lines. 0 = off |
| `--width-mm W` | Art width (default: auto, see `--max-visible`) |
| `--max-visible 10` | Auto size: casing mm² allowed to show from the front (outside the 3 mm mouth band) |
| `--cap down\|up\|left\|right\|<deg>` | Which face edge the bottle cap comes out of (default down) |
| `--cap-inset 4` | Pull the casing open end this many mm inside the face edge: hides the mouth, cap pokes out less |
| `--casing-shift 3` | Slide the casing along the cap edge, mm (with `--base`: moves base + casing) |
| `--base` / `--base-width W` / `--base-round 3` | Flat base block behind the casing (opt-in, narrow art only). W = block width mm (default casing + border; art width = flat bottom under the whole art) |
| `--scoop 2` | Finger scoops at the casing open end, mm into each arm (default 2.0; 0 = off; max 2.5) |
| `--grip 0.5` | Grip ribs inside the casing, mm (default 0 = off; 0..0.8). Not needed: the plain template already holds tight |
| `--tab-angle 90` / `--tab-shift -4` | Keychain direction (90 top, 180 left ...) and slide |
| `--outline C` / `--casing-color C\|#RRGGBB` | Face base color / casing filament |
| `--heights "Black=1.5,Red=1.0"` | Relief per color above the 4.3 plate |
| `--border 0` / `--close 3` | Face edge outside the art (default **0** = none; **ASK**, add only if the user wants a lip; a smaller face can show more casing: recheck mm2) / notch filling, mm |
| `--ropes "x0,y0,x1,y1,n"` | **Textured cords**: box in **svg px** split into n equal vertical cords. Each cord piece gets a rounded top + knit V texture (real heightfield, prints as relief). Find the box from the art (e.g. the inside of the frame around the cords) |
| `--rope-colors HotPink,Navy` | Which colors inside the box become cords (default: all but the darkest) |
| `--rope-h "0.6,0.7,0.3,1.4"` | Cord wall height, dome, texture depth, texture pitch (mm). Texture 0.3 = ~2 layers at 0.16 |
| `--merge Blue=Navy` | Fold one color into another (near-identical shades → one filament). Comma list ok. User wants this when two shades look alike |
| `--stack auto\|top\|outline` | Who wins where layers overlap. `top` = later layer in `layers.json` wins (painter order, same as the preview SVG). `auto` = top when there is a `layers.json`, else outline-first. Use `top` when a background layer runs under the art (SisterHood navy under the P) |
| `--fill-holes Navy` | Color for gaps the SVG left empty inside the art (default: outline color) |
| `--clean-px 0.5 --min-area-px 10` | Keep finer details (defaults 1.5 / 200) when small pieces vanish |
| `--printer X2D\|A1mini\|A1\|P1S\|P2S` / `--nozzle 0.4` | Bambu template |

## Fixing problems

| Problem | Fix |
|---|---|
| `casing never hides up to 130 mm` | Try another `--cap`, or `--width-mm` + accept some showing (**ASK**) |
| `WARNING: a lot of casing shows` | Bigger `--width-mm`, `--cap-inset`, or `--casing-shift`. **ASK** |
| Unwanted bits still in `layout.png` | Bigger `--keep-main` |
| Wanted art missing | Smaller `--keep-main` (or 0) |
| `WARNING: color X vanished` | `--clean-px 0.5 --min-area-px 10` |
| `pin ... dropped` / `fewer than 2 pins` | Bigger `--width-mm` or `--cap-inset` so the casing top sits fully under the face |
| `probe casing pinN skin: empty FAIL` | Pin hole breaks into the bottle cavity. Never ship. Pins must stay at x ±17 (plate 5.2 deep) |
| `art color X reaches the keychain hole` / `keychain hole sits over the casing` | `--tab-shift` / `--tab-angle` |
| `parts ... do not fit the bed` | Pick a bigger printer or **ASK** about splitting plates |
| `3MF validation FAIL` | Report the counts, don't hand over the file |

## Lessons learned

- **Face prints face up, not face down.** First idea was face-down flat inlay; the user chose face-up with relief like the Minnie example (it has depth) — the filament pins mean no support is needed anyway.
- The casing top plate is **thin in the middle (1.6 mm)** because the bottle cavity is round. First pin spots (x ±15) broke into the cavity; the skin probe caught it. Pins now at x ±17.
- With cap down, the casing mouth is flush with the chin, so a thin strip of casing always shows at the chin edge (Grinch A: 28 mm²). `--cap-inset` hides it.
- A detailed outline (Grinch fur) hides a 46 × 51 casing only from ~68 mm art width, and only with notches closed (`--close 3`). Fully hiding a cap-up casing poking past a hat needs ~98 mm.
- **Oval/tapered art (SisterHood patch):** with cap down the casing corners stick out where the art narrows (243 mm² at inset 0). `--cap-inset 10` → 22 mm²; 14 → ~0 but then the cap is tucked fully behind the face. Show the user the trade-off.
- **Textured cords** (user request, SisterHood): `--ropes`. First build used a cell-grid triangulation → non-manifold (T-junctions). Now each cord = flat slab ∩ heightfield block (Exact boolean) → manifold. Check `preview_cords.png`.
- `layout.png` once drew an island inside another polygon's hole as empty (heart middle looked missing). Fixed (one mask per polygon); the model was always right — if layout and `preview_front.png` disagree, trust the preview.
- **Stacked layers:** GIMP layer sets can be painted on top of each other (SisterHood v2: navy runs under the whole P). Outline-first order let navy swallow the blue P → added `--stack top` (auto when `layers.json` exists). Check `preview_front.png` against the source image.
- Casing supports: printed top plate down it has ~450 mm² of overhang (the back lips). Back down would be ~1930 mm². Tree supports were on for the Casing; the SisterHood v2 test print (2026-12-01) showed they are not needed, so they are off.
- **Two plates** (user, 2026-12-01): face (multi-color) on plate 1, casing (single color) on plate 2. Before that both sat on one plate and the casing printed through the face's color swaps.
- **Narrow art + cap down (Providence P, 2026-12-01):** the P stem is narrower than the 46 mm casing: cap-inset 0..30 still showed 165..470 mm², auto size needed a 126×187 face. User picked a flat base like shop holders (`--base`). Use it only for cases like this.
- **Cap down = gravity**: user asked for grip ribs (like a can cooler's inside bumps). Template mouth is already 0.85 mm/side narrower than the middle. **Fit test (SisterHood v2, no ribs, 2026-12-01): bottle pops in hard and is hard to get out, so ribs are not needed (default `--grip 0`)** and finger scoops were added (`--scoop`, user design: groove straight out the open end, rounded corners).
- **Biscuits auto-fit (2026-12-03):** fixed 26 mm biscuits on fixed pin spots failed when the face got smaller (`--border 0`, Stitch: 3 of 4 pin spots). Now default 10 mm, each shrinks/slides to fit; they only align the glue-up.
- **Biscuits (2026-12-02):** 2 biscuits run along the casing length (only x ±17 is thick: 5.17 mm), so they lock side-to-side but not lengthwise: line up the casing open end with the face edge when gluing.
- **Non-manifold Body with some pin spots**: one Exact boolean per pin tore an earlier pin's rim (3 open edges). Fixed: all pin cutters joined, one boolean.
- **Thin white outline at 0.4 (SisterHood P, 2026-12-02):** 30% of the white area was under a 0.42 line, so Bambu (classic walls, thin-wall detect off) printed the P outline as dashes. The 0.2 nozzle copy (0.22 lines, 0.12 layers) sliced solid; the user confirmed it in the Bambu preview. → Rule 11: suggest 0.2 whenever art has thin lines.

- **Seed filament lists (2026-12-02):** the seed 3MF lacked `filament_colour_type` / `filament_multi_colour`, so `convert_printer` kept the template's 2-slot lists and `check_3mf` FAILed until a Bambu re-save. Fixed in `sanitizer_holder.py` (found while building SVG Keychain). Test build GreenMonster (scratch): `check_3mf RESULT: PASS (0 FAIL, 0 WARN)`.

## Log

| Date | SVGs | Output | Result |
|---|---|---|---|
| 2026-11-30 | `G:\gimp-mcp\Projects\SVG\SVGs Drafts\Grinch_v1` (`--keep-main 25 --name Grinch_v1_A`, auto size) | `Projects\SanitizerHolder\Grinch_v1_A\Grinch_v1_A Sanitizer Holder.3mf` | Tool test by Claude. Face only (hands dropped), art 68.0, face 71.0×78.2×5.8, cap down, casing shows 36.9 mm² (28.1 mouth, 8.8 side), 4 pins (5.0 mm filament), tab top, 4 filaments, probes OK, validation PASS. Not printed |
| 2026-11-30 | same (`--keep-main 25 --name Grinch_v1_B --width-mm 85 --cap-inset 4`) | `Projects\SanitizerHolder\Grinch_v1_B\Grinch_v1_B Sanitizer Holder.3mf` | Bigger-face test: face 88.0×95.2×5.8, casing mouth 4 mm inside the chin, shows 0 mm², 4 pins, probes OK, validation PASS. Not printed |
| 2026-11-30 | user review of A/B | — | User liked it; only change: made the body (face plate) **white** in Bambu. Chin: no cut-out needed, casing back is open. Next: one more trial SVG set before the Qwen run |
| 2026-11-30 | `G:\gimp-mcp\Projects\SVG\SisterHood\Final\SisterHood` (`--outline HotPink --heights "HotPink=1.5,WarmWhite=1.5,Navy=0.6,NearBlack=0.6" --ropes "647,914,1314,1871,6" --rope-colors HotPink,Navy --width-mm 60 --cap-inset 10`) | `Projects\SanitizerHolder\SisterHood\SisterHood Sanitizer Holder.3mf` | Trial 2 by Claude. Pink + white raised 1.5, navy/near-black 0.6, 6 textured cords (rounded + knit V). Face 63.0×87.0×5.8 (plate pink), casing shows 22 mm² (bottom corners), 4 pins, 4 filaments, probes OK, validation PASS. Not printed |
| 2026-11-30 | SisterHood **v2** (same folder, new art: Providence P, 5 colors) `--outline HotPink --heights "HotPink=1.5,Ivory=1.5,White=1.5,Navy=0.6,Blue=0.6" --width-mm 60 --cap-inset 10` | `Projects\SanitizerHolder\SisterHood\SisterHood Sanitizer Holder.3mf` (replaced the cords trial) | No cords. Stack top. Face 63.0×87.8×5.8, casing shows 21 mm², 4 pins, 5 filaments, probes OK, validation PASS. Not printed |
| 2026-11-30 | SisterHood v2 rebuild, `--merge Blue=Navy` (user: two shades of blue → one) | same 3MF | 4 filaments: HotPink, Navy, Ivory, White. Probes OK, validation PASS. Not printed |
| 2026-12-01 | `G:\gimp-mcp\Projects\SVG\Providence\Drafts\Providence_v1` (**first Qwen run**; `--outline Pink --heights "Pink=1.5,White=1.5,Navy=0.6" --cap down --base --base-width 63 --grip 0.5 --width-mm 60`) | `Projects\SanitizerHolder\Providence\v2\Providence_v2 Sanitizer Holder.3mf` | Tool update first (2 plates, `--base`, `--grip`, preview_product, one pin boolean). v0 = cap-left dry run (72×109, 21 mm²), v1 = base casing-width dry run, v2 = full-width flat base: face 63.0×96.5×5.8, casing shows 0, 4 pins (5.0 mm), grip 0.5, 3 filaments (Pink, White, Navy), plate 1 Face / plate 2 Casing, 26 probes OK, validation PASS. Not printed |
| 2026-12-01 | `G:\gimp-mcp\Projects\SVG\SisterHood\Final\SisterHood` (Qwen; same args as the merge rebuild + `--name SisterHood_v2 --out-dir ...\SisterHood\v2`) | `Projects\SanitizerHolder\SisterHood\v2\SisterHood_v2 Sanitizer Holder.3mf` | Rebuild for 2 plates + product render. Face 63.0×87.75×5.8, casing shows 20.6 mm² (bottom corners; `--base` would hide), 4 pins, 4 filaments, 20 probes OK, validation PASS. Old one-plate build moved to `SisterHood\v1`; `Grinch_v1_A/B` moved to `Grinch\v1`/`v2` (to be rebuilt as GreenMonster). Not printed |
| 2026-12-01 | `G:\gimp-mcp\Projects\SVG\SVGs Drafts\Grinch_v1` (Qwen; `--keep-main 25 --name GreenMonster_v1`, auto size / `--name GreenMonster_v2 --width-mm 85 --cap-inset 4`, each `--out-dir ...\GreenMonster\vN`) | `Projects\SanitizerHolder\GreenMonster\v1`, `\v2` | Rename rebuild (user: "Green Monster", never Grinch) + 2 plates. v1 face 71.0×78.24 (36.9 mm²), v2 88.0×95.23 (0 mm²), 4 pins, 4 filaments, 20 probes OK, validation PASS, no "Grinch" in the 3MFs. Old `Grinch\v1/v2` deleted (`delete_superseded.py`). Not printed |
| 2026-12-02 | (from `Final\<Name>\*.3mf`) | `<Name>\v4\<same names>.3mf` (8 files: 3 designs × A1 mini/X2D + SisterHood 0.2) | Pins → 2 biscuits by Claude. Face + casing watertight, all `RESULT: PASS`, face ironing kept, casing supports off. Not printed |
| 2026-12-02 | v4 sets re-slotted (from `Final\<Name>\*.3mf`; `biscuits\run.py` → `split_objects.py` → v4's own print settings, meshes swapped) | `<Name>\v5\<same names>.3mf` (8 files: Providence, GreenMonster, SisterHood × A1 mini/X2D + SisterHood 0.2) | User: biscuit slots get a chamfered mouth + peaked roof (no flat bridged ceiling), biscuit 26×4.8×2. Also fixed: `run.py` works with `python -I`, finds Face/Casing by name, refuses the build 3MF. Face + casing watertight, all `RESULT: PASS (0 FAIL, 0 WARN)`. v4 kept. Not printed |
