# TryCatch Designs: SVG Creation Workflow (multi-color 3D prints)

The user may give you this workflow folder and a project or `Images/` folder. Resolve the paths from the current workspace and inspect the artwork in `Images/` or the source file the user names. The goal is **one aligned SVG per print color**, suitable for adding the design to a 3D model such as the front of a cup. For cup placement and 3MF output, use the [SVG Cup Append workflow](../SVG%20Cup%20Append/SVG_Cup_Append_Workflow.md) when requested. In a planning pass, inspect the sources and propose a sample without writing files. **Cup Pipeline autopilot** (`Mode: autopilot` in `PIPELINE.md`, the default): the ASKs here are decided per the pipeline's **Autopilot** section; stop only where it says.

**Product first.** The user named another product or workflow (keychain, holder, opener) → every cup/lid rule, size and question in this doc is void: never mention or ask about cups. `step.py init ... --target keychain` hides them from the cards.

**Agent rules (every cup workflow; they apply the same when you get this doc alone, without the Cup Pipeline).**
- **Never create, edit, move or delete anything in a workflow folder** (`G:\gimp-mcp\Projects\Workflow\`, `G:\Blender\blender-mcp\Projects\Workflows\`). Files you write (spec, description, notes) go in the project or output folder. Log rows go in your report; the user adds them.
- **Only run this doc's tools**, as `python -I <tool>.py` shell commands. Never write your own scripts, never read a tool's `.py` to debug it, never hand-make or hand-edit SVGs, masks, `layers.json` or 3MFs. Wrong output → look the symptom up in this doc and change the flags. After **2 failed tries**, stop and **ASK** (show the command, its output and the check image).
- **No MCP.** Never Blender MCP, GIMP MCP or a JavaScript `execute` tool; tools that need Blender start it headless. "Not connected" is not a blocker: run the shell command. **Exception:** GIMP MCP may be used only to clean an image's background in SVG Creation (never to run commands or scripts).
- **Folders.** Cup 3MFs (Final, Repaired, Painted, optimized, snap-in) and work folders live in `G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\` (`work\` latest, `old\` older). Only 3MF Release writes `NewCupProject\Final\<Group>\<Name>\`.

## Rule: flat basics only (always)

Give each intentional design region one flat base color. Use the region's boundary and role in the artwork to decide what belongs together.

- Merge lighting and rendering detail into the base color of the region it sits on. Flatten gradients, shadow bands, shine streaks, and shading hatches. For example, a paw with a blue base, a darker blue shadow, and a pale blue shine becomes one solid blue paw.
- Preserve separately drawn features with their own base colors. A blue paw and a cheek drawn in a different shade of blue can stay on separate layers. Apply the same decision to intentional markings, outlines, eyes, teeth, and paw pads. Features that share a print color belong in the same SVG, even when they are disconnected.
- Visually inspect the artwork and list the feature, its chosen base color, and which tones will merge into it. Use `--suggest` as a starting point for sampling. If you can only see filenames, state that the region and palette decisions are provisional. Different poses or silhouettes are separate artwork candidates. Treat an image as a recolor reference only when the user or project files support that role.
- Keep the whites of the eyes and deliberately drawn white catchlights as eye details. Flatten soft glare and shading into the local base color. Preserve drawn eye details in the sample and check them at print size. Use the checker and preview to identify any detail that needs simplification.
- Count distinct print colors after flattening and grouping features that share a layer. Use nine colors as the default ceiling and keep the intentional colors that fit within it. In the plan, give the proposed palette and count for each candidate image, with the features assigned to each color.
- Show a palette preview for each candidate in the plan when the interface can display inline color swatches. Sample representative base colors from the artwork and show one swatch per proposed print color, labeled with its plain color name and every feature it covers. When inline swatches are unavailable, give the plain color names and feature assignments with optional hex values. Leave files untouched during planning. During the sample build, show `_check.png` so the user can see where the colors actually landed on the artwork.
- If the palette exceeds the project's limit, **ASK** which features should share a filament color or whether to build the larger set with `--force`. Include the current palette and the affected features in the question.

**Olaf example** (`Projects\Olaf\Olaf-molded-vinyl.png`). Flatten the pale reflections on the ears into the ears' base brown. On the cap, keep the lighter brown crown and the darker brown band as separate print colors because the band has its own defined boundary. Apply the same rule to pale tones by keeping the intentional off-white face and body fill.

For raster sources, use `--colors` for the chosen palette and `--map` for sampled shading tones where a color hint preserves the intended regions. If the same source color plays different roles in different places, use a region-aware edit or a hand-tuned label map. Use `--flat` for thin shading only when it preserves intentional features, and use `--flat-skip` to protect affected layers such as outlines. Tune `--island` for leftover specks while checking small features at the intended print size. Build one sample first and compare `_labels.png` and `_check.png` with the source before producing the remaining sets.

## Tools

The tools are beside this file in `Projects\Workflow\SVG Creation\`. Run them with `python` (3.11; needs `vtracer skia-pathops pillow numpy scipy`).

| Tool | Use |
|---|---|
| `new_project.py` | Creates the project folders, copies sources into `Images/`, finds the next draft version, copies an approved draft to `Final/` |
| `image_to_layers.py` | Image (PNG/JPG) → one SVG per color. Removes the background, smooths the edges, and makes the colors tile with no gaps or overlaps |
| `svg_to_layers.py` | Existing SVG → one SVG per color, keeping the exact curves. Shapes on top cut away what's under them; strokes become filled shapes |
| `check_layers.py` | Renders a layer set and reports parts too thin to print, tiny islands, overlaps and slivers. Writes `_check.png` |
| `step.py` | **Qwen: step runner, the only command you type.** `python -I step.py init "<source>" --design <Name> --project "<project>"`, then follow each card (`next` / `run` / `done` / `approve`). Config `steps.json`, hooks `flow_hooks.py`, engine `G:\Blender\blender-mcp\Projects\Workflows\_runner\engine.py` |
| `audit_set.py` | Final QA gate for a whole project (step 8). Must print `AUDIT PASS` before you report done |
| `layers_common.py` | Shared code: color names, tracing, writing the layer set. `MAX_COLORS = 9` is the default SVG layer-set limit |
| `examples/` | `lettering_from_logo_peanuts.py` (font copied from a logo image), `hand_tuned_layers_snoopy.py` (the original Snoopy script) |

## Agent rules (Qwen and other agents)

- **Always clean the background.** A layer set holds only the subject: no background, backing rectangle or edge halo in any color. Try the flags first (`--bg alpha` / `--bg color`, `--bg-tol`, `--cut-hole`, `--erase`); if they can't do it, clean a copy of the image in GIMP (SVG Creation step 3, *Clean up difficult opaque backgrounds*). **Unsure** whether a part is background or subject, or whether the cleanup is right → show `_check.png` (and the cleaned PNG) and **ASK** the user to validate before going on.
- **Only the tools above make SVGs.** Never hand-draw or hand-edit a path, never write a tracing, masking, rescaling or polygon script, and never hand-write a `layers.json`. If the result is wrong, change the **flags** (see **Fixing problems**) and rebuild into a new `Drafts\<Name>_vN`.
- **A color shows in `--suggest` but its layer is missing from the build:** it's almost always a **separate piece** (e.g. a second horn split from the first by a white gap). The default keeps only the biggest piece. Fix: `--keep all --min-blob 400`. Don't blame the color scoring.
- **`--suggest` says `subject: N px of N px` with `--bg alpha`:** the PNG has no real transparency (a white background is baked in). Use `--bg color` instead.
- **White parts in the art (a star, a keyline, text): keep White as its own layer**, even when the cup body is white. Then the part can be painted any color later, e.g. on a colored body. Never turn white parts into holes unless the user asks.
- **Thin white edge outlines** (`check_layers` flags White with a high `thin<0.4mm` % and many parts): these are anti-aliased edge pixels between the art and the white background that got labeled White. They are not real art. Fix in this order, one rebuild each:
  1. Map the edge-blend tones that `image_to_layers` printed under `White <- image colors` to the color they border, e.g. `--map "#D89EA8=Red,#A6B4B9=Navy"` (pinkish = Red, greyish-blue = Navy).
  2. Raise `--bg-tol` so more near-white edge pixels count as background.
  Pass = White shows only the intended parts (e.g. 1 part for one star) and thin% is low.
- **After 2 failed rebuilds:** stop and **ASK**. Show the `--suggest` output, the command and `_check.png`.
- **`<project>` is always a full absolute path** (e.g. `G:\gimp-mcp\Projects\Texans`), never a bare name: a bare name lands in the workflow folder (`new_project.py` refuses it).
- **One layer set per artwork.** Cup art and lid art are separate sets (`--next <Name>`, `--next <Name>Lid`), finalized to `<project>\Final\<Name>\` and `<project>\Final\<Name>Lid\`, never one inside the other.
- **Audit before done:** `python -I audit_set.py "<project>"` must print `AUDIT PASS` before you show a draft for approval or report done (step 8). Paste its output in your report.
- **Transparent PNG (RGBA, see-through corners) → `--bg alpha`, always.** Transparent pixels read as white, so `--bg color`/`outline` delete real white art (outlines, white letters) as background.
- **Approve from `_check.png`** (look at it, show it to the user). Never try to render the SVGs yourself.
- **Gate per set before finalizing:** its `layers.json` `source` is that set's image (cup art vs lid art), and its colors match the approved palette for that art.

## Project folder (created automatically)

The user gives a path, for example `G:\gimp-mcp\Projects\SVG\Snoopy`. Step 1 creates:

```
<project>\
  Images\    sources (copied in)
  Scripts\   scripts written only for this project (tweaks, lettering)
  Drafts\    <Name>_v1\, <Name>_v2\ ... each one is a layer set
  Final\     <Name>\  the approved layer set, ready for Bambu
  PROJECT.md goal, colors, size, version log
```

A **layer set** is a folder holding:
- `<Name>_<Color>.svg`, one file per color. These are the files to print.
- `<Name>_AllColors_preview.svg`, for viewing only. **Never print it.**
- `layers.json`, listing the colors, size and source.
- `_check.png`, the composite render from `check_layers.py`.

Every SVG in a set has the same width, height and viewBox, so the layers line up when they're placed at the same position. There is **no** full-canvas background rectangle, because Bambu would print it.

## Standard cup front sizing

Use this preset for **every cup art set**: Cup Pipeline runs, anything going to `NewCupProject`, or a `PROJECT.md`/prompt that says cup. It is the project default; no other "project defaults" are needed. **Never ASK the size of cup art.** State the size in the plan and go on. An explicit size from the user takes precedence (still inside the limits below).

- **Hard limits (the cup's smooth front between the grip ribs):** **max 60 mm wide** along the curve, **max 80.75 mm tall** (32.50 to 113.25 mm above the cup bottom: spigot recess + 1 mm up to 3.592 mm below the rim). The grip ribs start about ±36.6 mm from the front center, so even 60 mm wide keeps ~6.6 mm of smooth wall on each side. Art must never reach the ribs. SVG Cup Append enforces these limits (wider → scaled to 60 mm with a `NOTE`; taller → scaled to the band).
- **Default artwork box:** 54 mm wide × 72 mm tall. Centered, a full box leaves 3 mm inside the 60 mm limit on each side (~9.6 mm to each rib) and about 4.4 mm above and below in the band.
- **Lid art set:** build it with the same preset. SVG Cup Append sizes lid art itself (largest that fits the Ø79.2 mm face, `--lid-place`), so never ask a lid size either.
- **Size the visible artwork.** Use the combined foreground bounds after removing the background and any empty margins. Preserve proportions and use whichever limit is reached first. For a width-to-height ratio of 0.75 or more, use `--width-mm 54`. For a narrower design, use `--height-mm 72`. Measure each artwork separately and report its resulting width and height. If an SVG source has an oversized viewBox, fit it to the art before using these sizing flags.
- **Check the sample at print size.** Verify the dimensions in `layers.json` and run `check_layers.py` on the sample. Flag thin features that need simplification or a size decision before building the remaining sets. Use identical dimensions and alignment for all layers and recolors of the same artwork.
- Treat these dimensions as the working scale for print checks. The full aligned set can be resized together in Bambu Studio. If it is scaled down, reassess fine details at the smaller size.
- **Handoff.** Record the target and actual artwork dimensions in `PROJECT.md`. The [SVG Cup Append workflow](../SVG%20Cup%20Append/SVG_Cup_Append_Workflow.md) handles centering, wrapping, and fit verification on the actual cup.

## Steps

1. **Set up the project.**
   `python new_project.py "<project>" "<source file>"`
   Then fill in the Goal section of `PROJECT.md`: what it's for (cup wrap, keychain, sign...), size, colors, and what to keep or drop.

2. **Look at the source.** Read the image or SVG yourself. Work out:
   - **What to keep.** Usually just the subject (the character, the text) with no sky, ground, props or watermark. **ASK** if it isn't obvious whether something belongs to the subject (for example a gift held in the character's lap belongs; a doghouse in the background doesn't).
   - **Colors.** Use the colors the user specifies. Otherwise derive the palette from the source using the flat basics rule above. If recolor variants are requested, keep the feature boundaries from the approved sample and change the assigned print colors. If the user still needs to choose reassignments, include the current palette for each artwork in the question. Pair every color with all features that use it, and label close shades as estimates when uncertain. For example, “Current palette: dark brown outline and pupils, tan body, medium brown muzzle and paws, pink cheeks, white eye details. Which colors would you like to change, and to what?” Use the colors and features you actually observed for each source.
   - **Size in mm.** Use the user's size if given. Otherwise read `PROJECT.md` and apply the standard cup front preset when that target is specified there or in the prompt. State the preset and resulting dimensions in the plan and proceed without asking for confirmation. **Never ASK size for cup or lid art** (max 60 mm wide × 80.75 mm tall; default 54 × 72 box). For other projects with no size specified, use 70 mm tall and say so.

3. **Build the layers.** Get the output folder from `python new_project.py "<project>" --next <Name>`.

   **From an image:**
   ```
   python image_to_layers.py in.png --suggest            # lists the image's colors, stops
   python image_to_layers.py in.png "<Drafts\Name_v1>" --name Name --colors "Red,White,Green,Yellow,Black" --height-mm 70 --debug "<Drafts\Name_v1>\_labels.png"
   ```
   **Clean up difficult opaque backgrounds in GIMP before tracing** (required whenever the flags leave background in the set; unsure → **ASK** the user to validate). If automatic masking absorbs the background into a print color or drops an intended feature, open a copy of the PNG in GIMP, add an alpha channel, and mask out the background. Use Select by Color for a distinct background. If the selection eats into a feature or leaves patches, refine the layer mask around the foreground shapes. Inspect the whole canvas against the transparency checkerboard, including between disconnected shapes and along their edges. Export a separate transparent PNG at the original canvas size and preserve the original source. Use the cleaned PNG with `--bg alpha` for tracing.

   Carry the approved color-to-feature assignments into the build. Choose the foreground mask first. For PNGs with a transparent exterior, use `--bg alpha` on every raster build, including palette-only rebuilds, and check that the complete silhouette, including its outline, is retained. Start a revision from the previous command and carry forward the foreground and size options unless the revision calls for changing them. The script defaults to `--bg outline` if the flag is omitted. Use `--suggest` to sample candidate colors, then pass every approved print color explicitly with `--colors` and save `_labels.png` with `--debug`. `--colors` takes plain names (default shades) or `Name=#RRGGBB` (sampled or specified shades). A cluster count such as `--k 6` only controls automatic color detection. A filter such as `--min-pct` can discard small sampled colors, so recover any missing approved color from the source before tracing. Open `_labels.png` and check the foreground and feature assignments before evaluating the SVG trace.
   Replace the example size flag with the width or height selected for the project.

   **From an SVG:**
   ```
   python svg_to_layers.py in.svg --suggest              # lists the fill colors, stops
   python svg_to_layers.py in.svg "<Drafts\Name_v1>" --name Name [--colors "..."] [--drop-bg] [--width-mm 90]
   ```
   Text elements are skipped. They must be converted to paths first (Inkscape: Path > Object to Path).

4. **Check.** Compare the color names and count in `layers.json` with the approved palette. Run `python check_layers.py "<Drafts\Name_v1>"` and compare `_check.png` with the source and approved feature assignments. Confirm that small intentional details are present and that every feature is on the right layer. If a color or feature is missing or misassigned, correct the draft and repeat the checks before presenting it as ready. Fix slivers and other geometry issues using the table below. The report's "holes" are usually intended, like letter counters. Mention intended holes and preserve them.

   - **Required before finalizing.** Open `_check.png` and compare the silhouette with the source. The checker shows empty canvas in blue. Check the empty space around the subject, especially the corners and edges where the source has no artwork. If a print color fills that space, fix the draft and rerun the checker before presenting it for approval. A background can be baked into an ordinary color path, including an outline layer.
   - **Capibara example.** A palette revision restored the cream belly but dropped `--bg alpha`. The default mask let the transparent exterior become part of the dark-brown layer (Brown2), which printed as a rectangular backing on the cup. Rebuild with `--bg alpha`, keep the five approved colors, and confirm the checker shows blue around the character while the dark-brown facial details and linework remain.
   - For each approved feature, check its full shape in `_check.png`. A marking should fill its intended region, and a small solid detail should have a clean interior. If a feature looks missing or mottled, open its individual SVG to confirm where that layer actually ended up.
   - Use `_labels.png` to locate the failure. If it already shows the wrong silhouette or color placement, correct the foreground mask or labels and rebuild. If the labels are correct and `_check.png` differs, inspect the SVG trace for the affected layer and check it again after correcting it.

5. **Show the user.** Give the folder path, list the colors, size and checker summary, and describe what you see in `_check.png`.

6. **Iterate.** When the user asks for a tweak, **overwrite the same `_vN`**. Only make a new `_vN` for a new direction (different colors, a different crop or style). Add a row to `PROJECT.md` → Versions for each run, with the exact command.

7. **Finalize** when the user approves: `python new_project.py "<project>" --finalize Drafts\<Name>_vN`. This copies the set to `Final\<Name>\`; an earlier final is kept as `_old_<timestamp>`. Note it in `PROJECT.md` → Final.
   - **Only `--finalize` makes a Final folder.** Run it once per approved set. Never copy files into `Final\` by hand.
   - **Each finalized set gets its own folder:** `Final\<Name>\` (e.g. `Final\SV\`, `Final\SVRound\`). Never put two sets in one folder, and never put files loose in `Final\`.
   - **Final must hold the full set:** every color layer `<Name>_<Color>.svg`, **plus `<Name>_AllColors_preview.svg`** and `layers.json`. After the command, list `Final\<Name>\` and confirm each one is there. If any is missing, rerun `--finalize`; don't hand-copy.

8. **Audit (QA gate, required).** `python -I audit_set.py "<project>"`. Run it before showing a draft for approval and again after finalizing. It checks: stray files in the workflow folder, every `Drafts\<Name>_vN` (files, preview, stale `_check.png`, stray SVGs, silhouette vs a transparent source), every `Final\<Name>\` (complete, identical to a draft), and the `PROJECT.md` Versions rows.
   - **`AUDIT PASS`** is required before you report done. Paste the full audit output in your report.
   - **Each `FAIL` line says its fix.** Do that fix, then rerun the audit. `silhouette ... art lost` or `background baked in` → the `--bg` mode is wrong (transparent PNG → `--bg alpha`).
   - A FAIL you can't fix (e.g. a stray file in the workflow folder, which you may not delete) → **ASK** the user and show the line. Never edit the audit or skip it.
   - `WARN` lines go in the report, each with one sentence on why it's OK or what you did.

9. **Report back.** Final path, files (one per color), size in mm, anything the checker flagged that was left as is, and the audit output.

## Fixing problems (image input)

| Problem | Fix |
|---|---|
| Background, sky or ground lines left in | `--bg outline` (default: the subject has a dark outline). Raise `--open` (5 → 8) to cut thicker lines off the subject |
| Subject has no outline | `--bg color` (removes the colors touching the border; tune `--bg-tol`). `--bg alpha` for transparent PNGs. `--bg none` keeps everything |
| A prop touching the subject should go | `--erase "x0,y0,x1,y1;..."` (source pixels), or `--box` to keep only one area |
| Background trapped inside the subject (e.g. gap between hat pompom and brim) stays filled white | `--cut-hole "x,y"` (source px seed inside the gap). Near-white px connected to it become transparent. `--erase` can't do this: hole filling refills enclosed areas |
| Lettering on white: letter counters (inside e, a, loops) filled with a color | `--cut-white 30` cuts every enclosed near-white region ≥ N source px |
| Several separate pieces wanted (e.g. a word plus a character), or a `--suggest` color missing from the build | `--keep all --min-blob 400` |
| Thin white edge outlines around the art (White: many parts, high thin %) | `--map` the edge-blend tones to their neighbor color, then raise `--bg-tol` (see **Agent rules**). Keep White as a layer |
| A color grabs the wrong pixels | Add a hint: `--map "#B0D122=Green"` (image color → layer), or lower `--sigma` |
| An intentional marking is missing, or a solid detail is mottled | Sample solid source pixels for the feature and map them to its approved layer. Use a region-aware label map if shared source tones belong to different features. If cleanup erodes a small detail, reduce it or protect its layer with `--flat-skip` or `--island-skip` as applicable, then check the preview at print size |
| Lines too thin to print (checker: thin > 3%) | Print bigger, or `--grow "Black=1.5"` |
| Specks / tiny islands | Raise `--island` (default 6 source px) |
| Jagged edges | Raise `--blur` (0.8 → 1.2). Lower it if small details melt away |
| Shading / highlights / accents left in | `--flat 7 --flat-skip "<outline>"`; `--map "#shade=Base"` for wide shaded areas; raise `--island` |
| Outline color = pad/nose color (e.g. navy outline + navy paw pads) | Map the outline to Black, then `--split-thick "Black=DarkBlue:6"` moves thick navy blobs back to DarkBlue. Outline gaps: `--map` the lighter edge tones to Black, `--grow "Black=1"` |
| Too many colors | Merge shading into each region's base color first. If the intentional palette exceeds the project's limit, follow the palette decision above |

## Fixing problems (SVG input)

| Problem | Fix |
|---|---|
| A full-size background rectangle | `--drop-bg` |
| Remove a color but keep what it hides | `--drop "White"` (the layer isn't written, but it still cuts away what's under it) |
| Recolor or merge colors | `--colors "Red,White,Black"`, or force one with `--map "#00ff00=Green"` |
| Gradients | The first stop color is used (a warning is printed). Ask the user which color they want |
| Slivers between colors (layers from separate traces) | Rebuild from a PNG export with `image_to_layers.py` (it shares one label map, so there are no gaps) |

## Recipes

- **Text in a font copied from an image (logo lettering).** See `examples\lettering_from_logo_peanuts.py`. It cuts the letters that exist in the logo, builds the missing ones from their strokes (I = E's stem, M = N half + mirror, R = P + A's leg, C = a rotated U, Y = a flipped A apex + T's stem), and adds a solid outline backing (dilate the letters, fill the small gaps) as a second color. Copy it into `<project>\Scripts\`, then change the source crop and glyph recipes. Always render a glyph sheet and look at every assembled letter.
- **Outline or backing color around a design** (sticker look, one solid base): dilate the union of all layers by N px and subtract the design, as in the lettering example's `back`/`red`.
- **Hand-tuned color classes** (when nearest-color isn't enough): see `examples\hand_tuned_layers_snoopy.py`. It writes per-class score formulas (e.g. red = R−G), then uses the same label map and trace.
- **Blender use** (extrude or boolean, not multi-color): follow the Blender rules in `G:\gimp-mcp\Projects\SVG\Scripts\README.md`. Merge everything into one outline, no hairline joints, rounded tips.

## Bambu Studio notes

- Each `<Name>_<Color>.svg` is one part. Assign the matching filament in Bambu; the colors inside the SVG are only labels.
- A print can use more colors in total than it has loaded at once when the sliced layer sequence allows a pause and filament swap. Check that the colors needed at each layer are available and that a filament being replaced can be swapped back in before it is needed again.
- Because the files share a canvas, import them at the same position and scale so they line up. Don't move them individually afterwards.
- Leave `_AllColors_preview.svg` out of the print.

## Lessons learned

- Build every color from **one shared label map** (that's what `image_to_layers.py` does). Tracing each color on its own leaves slivers between colors.
- Supersample about 5× and blur lightly before tracing, so the curves come out smooth instead of pixel-stepped.
- 0.4 mm is the nozzle limit. Thinner lines disappear or print broken, so check at the real print size.
- Names and colors come from the user or the image. Bambu ignores SVG fill colors.

## Log

| Date | Project | Result |
|---|---|---|
| 2026-10-21 | `Projects\SVG` Snoopy Grinchy (`SVGs Drafts\Snoopy\Snoopy_v1`) | 5 colors, 44.8×70 mm |
| 2026-10-21 | `Projects\SVG` Merry Christmas Peanuts lettering | White + Red outline, 90×34 mm |
| 2026-11-01 | `Projects\SVG\Providence` P logo (`Drafts\Providence_v1`) | Pink/White/Navy, 48.8×70 mm; source PNG had white sticker halo, stripped by `Scripts\strip_halo.py` |
| 2026-11-04 | `Projects\BetterResolution\Glove` BLB shield (`SVG`) | Black/Gold, 33×38 mm; redrawn as geometry by `Scripts\build_blb_emblem.py` (embroidered source traced wobbly) |
| 2026-11-04 | `Projects\BetterResolution\Glove\SVG\Laces` 4 views | Black laces + Outline reference, 101.6 mm tall; hand-tuned class + erase polygons in `Scripts\lace_layers.py` |
| 2026-11-08 | `Projects\Cup\Stitch\SVGs` Stitch Santa onesie (`Drafts\Stitch_v1`) | 9 colors (`--force`), 55.1×70 mm; pompom/brim gap via new `--cut-hole` |
| 2026-11-09 | `Projects\Cup\Stitch\XmasOhana` X-mas Ohana lettering (`Drafts\XmasOhana_v1`) | Red/Green, 85.3x70 mm; flat-color PNG made by `Scripts\make_xmas_image.py`; fixed kmeans crash on flat-color input |
| 2026-11-09 | `Projects\Cup\Stitch\SVGs` Stitch Santa hat (`Drafts\Stitch_v2`) | 7 colors (`--force`), 70.4x70 mm; user: no shading/accents -> new `--flat` option + flat-basics rule |

| 2026-11-12 | `Projects\SVG\SVGPeanuts` PEANUTS word from card photo (`Drafts\Peanuts_v1`) | 1 color for engraving, 100x38.3 mm; perspective-straightened by `Scripts\peanuts_word_svg.py` |

Add a row per project.
