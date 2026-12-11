# TryCatch Designs: 3MF Release Workflow

**For Claude, Qwen and other agents:** the user will give you this file, a Bambu Studio `.3mf`, and render images. Do every step below without being asked. Stop and ask only where a step says **ASK**.

**Agent rules (every cup workflow; they apply the same when you get this doc alone, without the Cup Pipeline).**
- **Never create, edit, move or delete anything in a workflow folder** (`G:\gimp-mcp\Projects\Workflow\`, `G:\Blender\blender-mcp\Projects\Workflows\`). Files you write (spec, description, notes) go in the project or output folder. Log rows go in your report; the user adds them.
- **Only run this doc's tools**, as `python -I <tool>.py` shell commands. Never write your own scripts, never read a tool's `.py` to debug it, never hand-make or hand-edit SVGs, masks, `layers.json` or 3MFs. Wrong output → look the symptom up in this doc and change the flags. After **2 failed tries**, stop and **ASK** (show the command, its output and the check image).
- **No MCP.** Never Blender MCP, GIMP MCP or a JavaScript `execute` tool; tools that need Blender start it headless. "Not connected" is not a blocker: run the shell command.
- **Folders.** Cup 3MFs (Final, Repaired, Painted, optimized, snap-in) and work folders live in `G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\` (`work\` latest, `old\` older). Only 3MF Release writes `NewCupProject\Final\<Group>\<Name>\`.
- **Release rules.** One run per optimized file (each printer, and the snap-in set too). Renders: the hero first, then the other `Drafts\*_logo.png`, never `Drafts\stale\`. Snap-in file: title `<Title> - Snap-In Logo`; its description adds one line (the logo is a separate multi-color piece that prints flat, ironed, and snaps into a pocket on the cup) and `snap-in logo` in the plate list.

## Brand details (use exactly)

| Field | Value |
|---|---|
| Designer | **TryCatch Designs** |
| Catchphrase | **From Code to 3D Models** |
| Logo | `G:\gimp-mcp\Projects\Cup\Ad Images\TryCatch Designs_ From Code to Creation.png` |
| Etsy | https://www.etsy.com/shop/TryCatchDesignsShop |
| Cults3D | https://cults3d.com/en/users/trycatchdesigns |
| Patreon | https://www.patreon.com/TryCatchDesigns |
| MakerWorld | https://makerworld.com/en/@TryCatchDesigns |
| Facebook | https://www.facebook.com/profile.php?id=61595400764100 |

If any of these change, update this table **and** `OUR_URLS` / `DESIGNER` at the top of `clean_3mf.py`.

## Inputs from the user

1. The `.3mf` file (any path, e.g. `M:\Custom3D\...` or `G:\Blender\blender-mcp\Projects\...`).
2. Render images (PNG/JPG, any size). **The first image is the hero.** It becomes the cover and thumbnails. If the user doesn't say which one is the hero, **ASK**.
   - **No renders supplied?** Make them first with `G:\gimp-mcp\Projects\Workflow\Renders\Render_Workflow.md`, which needs the 3MF and an output path. Then use the `<output>\Drafts\*_logo.png` images here, with the hero first (`pair_hero` or `hero_*`).
3. Optional: title, description notes, output folder.

## Tool

`G:\gimp-mcp\Projects\Workflow\3MF_Release\clean_3mf.py`. Run it with `python -I` (Python 3.11 with Pillow).

**Step runner (start here):** `python -I step.py init "<folder with the optimized 3MFs>" --design <Name>` (cups: `NewCupProject\Drafts\<Name>`, Name = team/character folder), then follow each card. One run releases every `*_optimized.3mf` there (each printer + the snap-in set) with one title and one set of renders: clean_3mf + check_3mf per file, then `release_audit.py` for cups. State `<folder>\StepRuns\Release_vN\`.

Folder layout (`G:\gimp-mcp\Projects\Workflow\3MF_Release\`):
- `3MF_Release_Workflow.md`: this file.
- `clean_3mf.py`: the cleaner.
- `descriptions\`: past descriptions (read-only examples). New ones go in the project folder (step 4).
- `release_audit.py`: read-only checker for finished cup releases (step 7). Never edit it.

```
python -I clean_3mf.py <src.3mf> <dst.3mf> "<Title>" <description.html> <hero> [more renders...]
```

What it does:
- Removes metadata left by a previous designer: Designer, DesignerUserId, DesignerCover, DesignModelId, DesignProfileId, DesignRegion, ProfileCover, ProfileUserId, ProfileUserName, ProfileDescription, ProfileTitle, Origin, License, and the old Title and Description.
- Sets Title, Designer (TryCatch Designs) and Description. The description is HTML, stored double-escaped the way Bambu Studio stores it, so the links can be clicked.
- Replaces `Auxiliaries/Model Pictures/*` with the renders (1080×1080 webp) and `Auxiliaries/Profile Pictures/*` with the hero (1440×1080). Images are center-cropped; if the aspect is far off (portrait phone photos) the whole image is fitted over a blurred fill instead.
- Writes the three `Auxiliaries/.thumbnails/*.png` files from the hero (4:3), even if the source has none, and points `_rels/.rels` + `Thumbnail_Middle/Small` at them (sources often point at `Metadata/plate_1.png`, the plate preview).
- Leaves geometry, paint, plates and print settings byte-for-byte unchanged.
- Prints a **discrepancy report**: what it removed, unexpected metadata, foreign names or URLs, files that changed when they shouldn't have, and the object and plate lists.
- `DISCREPANCIES:` must say `none`. Anything listed (foreign URL, foreign name, changed file) → stop and **ASK**; never hand over that file.

## Steps

1. **Inspect the source.** List its metadata, `Auxiliaries/` contents, plates and objects (the cleaner prints these too). Note any author name, URL or ID that isn't ours.
2. **Inspect the renders.** Look at every image. Check that they match the model in the 3MF: same design, text and colors as the plates. Flag any mismatch (wrong text, missing parts, colors not in the 3MF's filaments) and **ASK** before continuing.
3. **Title.** Use the user's title if given. Otherwise draft one from the plate and object names, and say what you picked. Titles, file names and descriptions are **always generic**: no character, team or brand names (copyright), e.g. "Happy Blue Creature Cooler Cup", "Texas Basketball Team Cooler Cup". Plate names that carry such names don't go in the description either. The cup product is "Cooler Cup", never "Coozie". If no title is given, **ASK** with 3 generic options.
4. **Description.** Write `<project>\Release\<short-name>.html` (no project folder: `Release\` next to the source 3MF), never in this workflow's `descriptions\`, using the template below. Describe only what is actually in the file: the plates, what's printed in which color, and what the variants are. Don't claim "no supports" or "no AMS" unless the user confirms it. Show the user the text.
5. **Run `clean_3mf.py`.** Never overwrite the source or any existing file (the cleaner refuses an existing output). Cups: output is `G:\Blender\blender-mcp\Projects\NewCupProject\Final\<Group>\<Name>\<Title> X2D.3mf` / `<Title> A1 mini.3mf` (Group = `Teams` or `Characters`; sources live in `NewCupProject\Drafts\<Name>\`). `<Name>` = the team or character name (folders are internal; only titles and file names are generic). Make the folder first if it is missing (the cleaner doesn't). No ` - Etsy` in names. Only a copy reworked to get under Etsy's 20 MB limit goes in an `Etsy\` subfolder (`Final\<Group>\<Name>\Etsy\<Title> X2D.3mf`, like Snoopy). Other products: `<source folder>\Release\<Title> X2D.3mf` etc. The user may name another folder.
6. **Check against previous data.** Read `G:\Blender\blender-mcp\Projects\NewCupProject\Final\<Group>\*\*.3mf`, the earlier releases, and compare:
   - Designer and links are identical to the brand table.
   - No leftover foreign names. `animuL67` came in from the base project's print settings, so look for it specifically, and for any new name you find.
   - The plate and object structure looks like a complete project, for example not missing a cap or pins plate that earlier releases had.
   
   Report every difference you find.
7. **Audit (cups, required).** Run on the release folder, N = number of renders you passed:
   ```
   python -I G:\gimp-mcp\Projects\Workflow\3MF_Release\release_audit.py "<release folder>" --pictures <N> | findstr /C:"AUDIT" /C:"FAIL" /C:"WARN" /C:"OK"
   ```
   Needs `AUDIT PASS`. Any `FAIL` → fix the cause (wrong title, folder or description → redo steps 3–5 to a new output; never edit a 3MF by hand), then audit again. After 2 failed tries **ASK**. A release without `AUDIT PASS` is not done.
8. **Report back.** Give the output path, the title, the description text, the number of pictures, the discrepancy list (or "none"), and the `AUDIT` line.

## Description template

```html
<p><strong>{Title}</strong></p>
<p>{One or two sentences: what it is, its key design, its colors.}</p>
<p>{Variants, caps or lids, special parts.}</p>
<p>Plates: {plate list}.</p>
<p><strong>TryCatch Designs</strong> &#8212; From Code to 3D Models</p>
<ul>
<li>Etsy: <a href="https://www.etsy.com/shop/TryCatchDesignsShop">etsy.com/shop/TryCatchDesignsShop</a></li>
<li>Cults3D: <a href="https://cults3d.com/en/users/trycatchdesigns">cults3d.com/en/users/trycatchdesigns</a></li>
<li>Patreon: <a href="https://www.patreon.com/TryCatchDesigns">patreon.com/TryCatchDesigns</a></li>
<li>MakerWorld: <a href="https://makerworld.com/en/@TryCatchDesigns">makerworld.com/en/@TryCatchDesigns</a></li>
<li>Facebook: <a href="https://www.facebook.com/profile.php?id=61595400764100">facebook.com/TryCatchDesigns</a></li>
</ul>
```

Past examples: `descriptions\` in this folder (grinch, snoopy, base).

## Notes

- **MakerWorld IDs** (DesignModelId and similar) are left blank on purpose. MakerWorld assigns them when the model is published, so never copy them from another file.
- **Logo-on-bottom versions** are just another 3MF. Run them through the same process and add a line to the description if the user asks.
- **Tool-built 3MFs** (keychain, holder: never saved in Bambu) have no thumbnail links in `_rels/.rels` and no `Thumbnail_Middle/Small` metadata. Before 2026-12-02 the cleaner only re-pointed existing links, so these got the thumbnail images but no visible thumbnail (Bush League Keychain). Now it adds the missing links.
- **Print settings** in the 3MF stay unchanged, including the ones that came from the base project. Only the metadata and pictures change.
- **Ad renders:** see `G:\gimp-mcp\Projects\Workflow\Renders\Render_Workflow.md`. It's a reusable pipeline that takes a 3MF and an output path and produces `Drafts\` images with the logo.

## Release log

| Date | File | Pictures |
|---|---|---|
| 2026-10-27 | `NewCupProject\Final\Grinch Cooler Cup - Final.3mf` | 8 ad renders |
| 2026-10-27 | `NewCupProject\Final\Snoopy Cooler Cup - Final.3mf` | 8 ad renders |
| 2026-10-27 | `NewCupProject\Final\Cooler Cup Base - Final.3mf` | Bambu plate preview (needs real renders) |
| 2026-10-27 | `Cat In Hat\Pop Corn Bucket\STL\FinalSTL\Cat in the Hat Popcorn Bucket (A1 mini) - Final.3mf` | 4 ad renders (hero: top_inside) |
| 2026-10-27 | `Cat In Hat\Pop Corn Bucket\STL\FinalSTL\Cat in the Hat Popcorn Bucket (X2D) - Final.3mf` | 4 ad renders (hero: top_inside) |
| 2026-10-29 | `Cat In Hat\STL\FinalSTL\Final\Cat in the Hat Hot Air Balloon (A1 mini) - Final.3mf` (from `_flatbrim`) | 5 real photos (hero: 105739) |
| 2026-11-03 | `SnoopyCandle\STL\Final\Beagle Dog Bowl Candle Holder (A1 mini) - Final.3mf` | 7 ad renders (hero: hero_logo) |
| 2026-11-03 | `SnoopyCandle\STL\Final\Beagle Dog Bowl Candle Holder (X2D) - Final.3mf` | 7 ad renders (hero: hero_logo) |
| 2026-11-03 | `SnoopyCandle\STL\Final\Beagle Dog Bowl Candle Holder (A1 mini) - Final.3mf` (rebuilt: optional grass base on plate 6) | 8 ad renders from `GrassBlades\Drafts` (hero: hero_logo) |
| 2026-11-03 | `SnoopyCandle\STL\Final\Beagle Dog Bowl Candle Holder (X2D) - Final.3mf` (rebuilt: optional grass base on plate 6) | 8 ad renders from `GrassBlades\Drafts` (hero: hero_logo) |
| 2026-11-10 | `SnoopyCandle\STL\Final -Etsy\SnoopyCandleHolderSnowBase_A1Mini.3mf` (snow base only) | 2 ad renders from `SnowBase\Drafts` (hero: hero_logo) |
| 2026-11-10 | `SnoopyCandle\STL\Final -Etsy\SnoopyCandleHolderSnowBase_X2D.3mf` (snow base only) | 2 ad renders from `SnowBase\Drafts` (hero: hero_logo) |
| 2026-11-10 | `NewCupProject\Final\EtsyStitch\Happy Blue Creature Cooler Cup X2D - Etsy.3mf` | 1 ad render (hero: Standard front_logo) |
| 2026-11-10 | `NewCupProject\Final\EtsyStitch\Happy Blue Creature Grinch Cooler Cup X2D - Etsy.3mf` | 1 ad render (hero: Grinch front_logo) |
| 2026-11-28 | `NewCupProject\Final\Etsy Woodstock\Little Yellow Bird Cooler Cup A1 mini - Etsy.3mf` (from `Woodstock Cooler Cup - Final - Painted_a1mini_optimized.3mf`) | 6 ad renders from `Cup\Ad Images\Woodstock\Drafts` (hero: hero_cup_logo) |
| 2026-11-28 | `NewCupProject\Final\Etsy Woodstock\Little Yellow Bird Cooler Cup X2D - Etsy.3mf` (from `Woodstock Cooler Cup - Final - Painted_x2d_optimized.3mf`) | 6 ad renders from `Cup\Ad Images\Woodstock\Drafts` (hero: hero_cup_logo) |
| 2026-11-29 | `NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup X2D.3mf` / `A1 mini.3mf` (from `Drafts\Texans\..._optimized.3mf`, Qwen pipeline) | 6 ad renders from `Cup\Ad Images\Texans\Drafts` (hero: hero_cup_logo) |
| 2026-11-29 | `NewCupProject\Final\Teams\Spurs Color\Texas Basketball Team Color Cooler Cup - Snap-In Logo X2D.3mf` (from `Drafts\Spurs Color\...Snap-In Logo_x2d_optimized.3mf`) | 8 ad renders from `Cup\Ad Images\Spurs Color\Drafts` (hero: hero_cup_logo) |
| 2026-11-29 | `NewCupProject\Final\Characters\Grinch\Green Holiday Grump Cooler Cup - Snap-In Logo X2D / A1 mini.3mf` | 8 ad renders from `Cup\Ad Images\Drafts` (hero: merry_hero) |
| 2026-11-29 | `NewCupProject\Final\Characters\Woodstock\Little Yellow Bird Cooler Cup - Snap-In Logo X2D / A1 mini.3mf` | 6 from `Woodstock\Drafts` (hero: hero_cup) |
| 2026-11-29 | `NewCupProject\Final\Characters\Capibara\Capybara Cooler Cup - Snap-In Logo X2D.3mf` | 8 from `Capibara\Drafts` (hero: hero_lid_1) |
| 2026-11-29 | `NewCupProject\Final\Characters\Stitch\Happy Blue Creature Cooler Cup - Snap-In Logo X2D.3mf` | 7 from `Happy Blue Creature\Standard\Drafts` (hero: hero_cap) |
| 2026-11-29 | `NewCupProject\Final\Characters\Stitch Grinch\Happy Blue Creature Holiday Suit Cooler Cup - Snap-In Logo X2D.3mf` | 7 from `Happy Blue Creature\Grinch\Drafts` (hero: hero_cap) |
| 2026-11-29 | `NewCupProject\Final\Teams\Spurs BW\Texas Basketball Team BW Cooler Cup - Snap-In Logo X2D / A1 mini.3mf` | 6 from `Spurs BW\Drafts` (hero: hero) |
| 2026-11-29 | `NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup - Snap-In Logo X2D / A1 mini.3mf` | 6 from `Texans\Drafts` (hero: hero_cup) |
| 2026-11-29 | `NewCupProject\Final\Characters\Snoopy\Holiday Beagle Cooler Cup - Snap-In Logo X2D / A1 mini.3mf` (from Etsy decimated copy, 4-color duplicate cups dropped, A1 mini yellow → white) | 8 from `Snoopy\Drafts` (hero: pair_hero), 19.3 MB |
| 2026-11-30 | `NewCupProject\Final\Teams\Cowboys\Star Texas Football Team Cooler Cup X2D.3mf` / `A1 mini.3mf` (from `Drafts\Cowboys\Cowboys_CoolerCup_Painted_x2d_optimized.3mf` / `_a1mini_optimized.3mf`) | 6 ad renders from `Cup\Ad Images\Cowboys\Drafts` (hero: hero_cup_logo) |
| 2026-11-30 | `NewCupProject\Final\Teams\Cowboys\Star Texas Football Team Cooler Cup - Snap-In Logo X2D.3mf` / `A1 mini.3mf` (from `Drafts\Cowboys\Cowboys_CoolerCup_SnapIn_x2d_optimized.3mf` / `_a1mini_optimized.3mf`) | 6 from `Cowboys\Drafts` (hero: hero_cup) |
| 2026-12-01 | `NewCupProject\Final\Teams\Raiders\Eyepatch Nevada Football Team Cooler Cup X2D.3mf` / `A1 mini.3mf` (from `ManWithPatch - Painted_x2d_optimized.3mf` / `_a1mini_optimized.3mf`; Qwen pipeline, re-released: first run used the internal title, wrong folder and wrong links) | 6 ad renders from `Cup\Ad Images\Raiders\Drafts` (hero: hero_cup_logo), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Teams\Raiders\Eyepatch Nevada Football Team Cooler Cup - Snap-In Logo X2D.3mf` / `A1 mini.3mf` (from `ManWithPatch - Snap-In Logo_x2d_optimized.3mf` / `_a1mini_optimized.3mf`; re-released) | 6 from `Raiders\Drafts` (hero: hero_cup_logo), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Characters\Grinch\Green Holiday Grump Cooler Cup X2D.3mf` / `A1 mini.3mf` (from `Drafts\Grinch\Grinch Cooler Cup - Final - Painted X2D.3mf` / `A1 Mini.3mf`; replaces `- Final X2D/A1 mini.3mf` titled "Grinch Cooler Cup") | 8 from `Cup\Ad Images\Drafts` (hero: merry_hero_logo), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Characters\Snoopy\Etsy\Holiday Beagle Cooler Cup X2D.3mf` / `A1 mini.3mf` (from the Etsy copies `Snoopy Cooler Cup X2D/A1 mini.3mf`, titled "Snoopy Grinch Cooler Cup", now deleted) | 8 from `Cup\Ad Images\Snoopy\Drafts` (hero: pair_hero_logo), 17.9 MB, AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Characters\Stitch Grinch\Happy Blue Creature Holiday Suit Cooler Cup X2D.3mf` (was "Happy Blue Creature Grinch Cooler Cup (X2D)", 1 picture; re-released with `fix_releases.py`; old file kept in `Drafts\Stitch Grinch\retired\`) | 7 from `Happy Blue Creature\Grinch\Drafts` (hero: hero_cap), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Characters\Stitch\Happy Blue Creature Cooler Cup X2D.3mf` (was 1 picture, title "(X2D)"; re-released with `fix_releases.py`; old file kept in `Drafts\Stitch\retired\`) | 7 from `Happy Blue Creature\Standard\Drafts` (hero: hero_cap), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Characters\Capibara\Capybara Cooler Cup X2D.3mf` (was `Capibara Cooler Cup - Final.3mf` titled "Capibara Coozie Cup"; snap-in release moved here from Drafts; `_x2d_optimized` draft retired; re-released with `fix_releases.py`; old file kept in `Drafts\Capibara\retired\`) | 8 from `Capibara\Drafts` (hero: hero_lid_1), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Teams\Texans\Horn Texas Football Team Cooler Cup A1 mini.3mf` (description said X2D; re-released with `fix_releases.py`; old file kept in `Drafts\Texans\retired\`) | 6 from `Texans\Drafts` (hero: hero_cup), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Teams\Ravens\Purple Bird Football Cooler Cup - Snap-In Logo X2D.3mf` (was 1 picture; re-released with `fix_releases.py`; old file kept in `Drafts\Ravens\retired\`) | 6 from `Ravens\Drafts` (hero: hero_cup), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Teams\Spurs BW\Texas Basketball Team BW Cooler Cup X2D.3mf` / `A1 mini.3mf` (were 1 picture, thin description; re-released with `fix_releases.py`; old file kept in `Drafts\Spurs BW\retired\`) | 6 from `Spurs BW\Drafts` (hero: hero), AUDIT PASS |
| 2026-12-01 | `NewCupProject\Final\Teams\Spurs Color\Texas Basketball Team Color Cooler Cup X2D.3mf` (was 1 picture, thin description; re-released with `fix_releases.py`; old file kept in `Drafts\Spurs Color\retired\`) | 8 from `Spurs Color\Drafts` (hero: hero_cup), AUDIT PASS |
| 2026-12-02 | `G:\Blender\blender-mcp\Projects\Keychain\BushLeague\v1\Release\Bush League Keychain P1S.3mf` (from `BushLeague Keychain P1S.3mf`, SVG Keychain workflow; custom order: title keeps the customer's own logo name, user OK; P1S only) | 1 render from `Keychain\BushLeague\Ad Images\Drafts` (hero: thumb_logo), DISCREPANCIES none, check_3mf PASS; `release_audit.py` skipped (cup-only: 3 FAIL on folder / X2D-A1 name / "Cooler Cup") |

Add a row after each release, directly under the last row (a blank line splits the table).
