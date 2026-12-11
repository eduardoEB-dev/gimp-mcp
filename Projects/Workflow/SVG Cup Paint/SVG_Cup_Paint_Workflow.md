# TryCatch Designs: SVG Cup Paint Workflow (color the appended art in Bambu)

**For Qwen and other agents:** the user gives you a **cup 3MF** (made by the SVG Cup Append workflow: art on the cup front, the lid, or both) and this folder. Paint each color of the art with its own filament so it matches the SVG, ready to print in Bambu Studio. Do every step below without being asked. Stop and ask only where a step says **ASK**. **Cup Pipeline autopilot** (`Mode: autopilot` in `PIPELINE.md`, the default): the ASKs here are decided per the pipeline's **Autopilot** section; stop only where it says.

**Never create, edit, move or delete anything in a workflow folder** (`G:\gimp-mcp\Projects\Workflow\` or `G:\Blender\blender-mcp\Projects\Workflows\`). Only run the scripts. If a script prints `ERROR`, report that line and follow the table below; don't patch code. Don't read the `.py` files: this doc says everything they print.

**No MCP / 2 tries.** Shell only (`python -I`), never Blender MCP, GIMP MCP or a JavaScript `execute` tool. After **2 failed tries** stop and **ASK**. Cup 3MFs stay in `NewCupProject\Drafts\<Name>\` (only 3MF Release writes `Final\`).

**Cup rules (always, also without the Cup Pipeline).**
- **Body is White:** always pass `--body "#FFFFFF"` (it also covers the white parts of the art). Never use an art color (e.g. navy) as the body; another body color only if the user's own message names one.
- **Input = the Final** (or Repaired) 3MF, never a `- Painted` file (that makes `- Painted - Painted`).
- **Same color name on cup and lid = one slot**, even if the hexes differ a little (lid Navy `#1C294B`, cup Navy `#041E42`). If the filament table lists a color twice, pass `--slots "<Color>=<cup's slot>"` instead of adding a filament. Filament count = distinct color **names** (White art shares the white body).
- **Both printers wanted:** the user adds filaments on X2D; 3MF Print Optimize converts to A1 mini later.
- **Gate:** a `cup art:` line (and `lid art:` when there is lid art). Missing `cup art:` = the 3MF has no cup relief: back to SVG Cup Append. Counts a few over (e.g. `20280/20276`, < 0.1%) are fine; under, or more than 0.5% off → report and **ASK**.

## Tool

Run from `G:\gimp-mcp\Projects\Workflow\SVG Cup Paint\` with `python -I` (3.11; needs `numpy scipy`). No Blender.

**Step runner (start here):** `python -I step.py init "<cup Final.3mf>" --design <Name>`, then follow each card (`next` / `run` / `done` / `approve`). It runs paint, validation and the snap-in logo (`cup_insert.py`, SVG Cup Append folder) itself, with the two user stops (add filaments, Painted approval). State `Drafts\<Name>\StepRuns\Paint_vN\`.

```
python -I cup_paint.py "<cup.3mf>" [--slots "White=2,Black=3"] [--body "#FFFFFF"] [--out "<out.3mf>"] [--force]
```

- Finds the append runs that made the art by itself (`G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\<Name>\work\` and its `Lid`/`Insert` subfolders, then `Drafts\<Name>\old\*`, newest first; an old failed run of the same art doesn't match, so it's skipped) and prints `cup art: …` / `lid art: …`. Cup and lid art may come from different runs; both are painted in one go.
- **Finds each SVG color among the filaments already in the 3MF, by color, in any order** (exact or close, e.g. `#000000` counts as `#111111`). A white cup body (slot 1) also serves White art. Colors with no match reuse spare filaments nothing else uses (recolored), then need new ones: it stops and prints a table of what to add. The same color on cup and lid shares one slot.
- Paints every art triangle with its color's slot. Geometry is not changed. Handles a cup Bambu re-centered when saving.
- Writes `<cup name> - Painted.3mf` next to the cup. Never overwrites the cup unless the user asks (`--out` = cup + `--force`).
- About 5 s.

## Printer

Decide from the **SVG colors** (the `<Color>` lines the script prints / `layers.json`), not from how many filaments the 3MF already has: a 3MF can carry extra filaments used by other parts (a lid, other plates).

Slots for this cup = SVG colors + 1 for the cup body, or just the SVG colors when the body shares one of them (a white cup body automatically serves White art).

| Slots for this cup | Printer |
|---|---|
| 4 or fewer | X2D or A1 mini |
| more than 4 | **X2D only** (A1 mini holds 4) |

The script prints `WARNING: … needs N filaments but the 3MF is set to … A1 mini` when the printer is wrong. **Never ask the user to switch the printer in Bambu Studio**: 3MF Print Optimize (`optimize.py run --printer <P>`) switches it, from any source printer. Just note it in the report (e.g. "still on A1 mini; Optimize converts it to X2D"). Viewing and repainting in Bambu work on either printer. It never recolors a slot something else already uses. If a slot it wants is taken (another object's filament or other paint), it stops with `already used by other parts`.

## Steps

1. **Paint.** `python -I cup_paint.py "<cup.3mf>"`. Expect `cup art:` and/or `lid art:`, then one line per color, `<Color>: N/N triangles -> slot S (#hex, existing filament|recolored spare slot|new)` (both numbers equal), then `painted …` and `wrote <path>`. After the user added filaments in Bambu, `recolored spare slot` is normal (the added filament's color wasn't close, so the script set it to the SVG hex), and so is `(re-centered by Bambu, shift …)`.
2. **On `ERROR`**, use this table, then stop:

| ERROR says | Do |
|---|---|
| `needs N (add the **ADD** rows)` | Copy the **Filaments for this cup** table the script printed above the ERROR into your message unchanged (slot, color, hex, RGB, status; keep the `|` and `**ADD**` marks), then **ASK** the user to open the cup 3MF in Bambu Studio, pick the printer (N > 4: X2D; N ≤ 4: X2D or A1 mini, see **Printer**), add a filament for each **ADD** row in any slot order with that hex/RGB color, save, and tell you when done. Then run step 1 again. If they want the A1 mini but N > 4, **ASK** which colors may share a slot and pass `--slots` (e.g. `--slots "Grey=5"` puts Grey on Black's slot 5) |
| `slot(s) [...] are already used by other parts` | **ASK** the user which free slots to use (add more filaments in Bambu if needed), then pass `--slots` |
| `no append work folder … matches` | **ASK** the user for the append work folder (pass `--work "<folder>"`), or whether to re-run the SVG Cup Append workflow |
| `some art triangles not found` | A handful missing (< 0.5% per color, re-saved cup): rerun with `--allow-missing 0.5`. More: the cup was changed after the append (re-meshed, or a different run). Report it; **ASK** the user |
| `… exists (--force to overwrite)` | **ASK** before replacing it |

3. **Check.** `python -I "..\SVG Cup Append\validate_3mf.py" "<painted.3mf>"`. Expect one line per mesh, then `3MF validation PASS: N mesh(es)` (exit 0; don't run extra commands to check the exit code) (painting doesn't change geometry; a FAIL means the input already had it, so report it).
4. **Report back:** painted file path, the color → slot lines, any WARNING, validator verdict. Tell the user to open it in Bambu Studio and map each filament slot to the spool loaded in the AMS. The AMS mapping is only a reminder, not a question. **Then STOP for approval + custom colors:** **ASK** the user to open the Painted 3MF in Bambu Studio, check the paint (each art color right, nothing missing, no bleed onto the cup body) and change any colors they want (cup body, cap, art filaments, extra filaments or paint), then save and reply OK (with the new file name if they used Save As). Wait for their OK. In the Cup Pipeline too: don't go on to the snap-in logo (5b) until the user approves. After their OK:
- The file they saved is the Painted 3MF from now on (snap-in, optimize, renders use it). Record their color changes.
- **Never rerun `cup_paint.py` once the user edited the Painted file** (it rebuilds from the Final and loses their colors), never re-pass `--body "#FFFFFF"`, and never "fix" a non-white cup or cap they chose: their colors win over the White-body rule.
- Validate the saved file (step 3 command; Bambu can weld color seams on save). FAIL → report the lines and **ASK**.

## Options

| Option | Effect |
|---|---|
| `--slots "Grey=5,White=2"` | Force slots per color (several colors may share one). Unlisted colors are matched by color |
| `--body "#000000"` | Also set slot 1 (cup body) color |
| `--work "<folder>"` | Append work folder, when it can't be found automatically (repeat for cup + lid runs) |
| `--out "<path>"` / `--force` | Output path / allow replacing an existing file |
| `--allow-missing 0.5` | A cup re-saved in Bambu can lose a few art triangles (`some art triangles not found`, e.g. 25912/25916). Up to this percent per color is accepted; those keep their old paint |

## Notes

- The paint is Bambu's per-triangle `paint_color` (slot 1 = `4`, 2 = `8`, 3 = `0C`, 4 = `1C`…). Re-running on an already painted cup repaints the art; the body's paint is left alone.
- Works on a cup Bambu has re-saved: triangles are matched by position, not by order.
- Uses the append runs' `STL\<Name> - <Color>.stl` + `Work\<Name>_tris.json` (cup) and `STL\<Name> Lid - <Color>.stl` + `Work\<Name>_lid_tris.json` (lid). Don't delete an append work folder while its cup may still need painting.
- Art must be geometry made by the append workflow. A Bambu SVG modifier/part added by hand is not painted (Bambu may also ignore its filament when merged into the cap); put lid art on with SVG Cup Append `--target lid` instead.

## Log

| Date | Cup | Result |
|---|---|---|
| 2026-11-29 | Texans (white body) → `Drafts\Texans\Texans Cooler Cup - Final - Painted.3mf` | Navy→slot 2, Red→slot 3, White→slot 1 (shares body slot), 3 AMS colors, no merge. Run by Qwen (Cup Pipeline) |
| 2026-11-29 | Grinch (old-format work folder via adapter) → `Drafts\Grinch\Grinch Cooler Cup - Final - Painted.3mf` | 5 layers, Text → red, all 54416 art tris; replaces hand paint (body ribs kept). By Claude |
| 2026-11-29 | Capibara `Capibara Cooler Cup.3mf` → `- Painted.3mf` | `--allow-missing 0.5` (8 tris), hex set to existing filaments (Belly #F7E6DE, Skin #F55A74, Brown2 #6F5034); replaces hand paint. By Claude |

Write the row in your report; the user adds it.
