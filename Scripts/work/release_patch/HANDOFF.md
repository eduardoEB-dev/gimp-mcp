# Sanitizer holder release - handoff (stopped 2026-12-04 ~12:05 AM)

## Problem found
Holder workflow ended at renders + log, so Final 3MFs had no TryCatch designer, links or front+back thumbnail,
and kept the internal design name (Stitch) in file + object names. Codex (Green Monster) and Qwen (Stitch) both missed it.

## Fixed + INSTALLED (user copied, 2026-12-04 ~12:00 AM)
- `Workflows\SVG Sanitizer Holder\steps.json` (sha 63b23d612825) + `Project.md` (cbc2a3935533), staged by
  `G:\gimp-mcp\Scripts\patch_holder_release.py`. New steps after renders_final: **title** (ASK generic title, FLAG
  character/brand design names) -> **release** -> log. renders_ok card now says 400 px test blur is normal (don't fix it).
- `G:\gimp-mcp\Scripts\release_holder.py --out "<vN folder>" "<Title>" [--apply]`: clean_3mf.py (designer, description
  + real links, Pair hero front+back = cover/thumbnails, Views = model pictures), A1 mini only if <= 4 colors
  (A1MINI SKIP), 0.2 nozzle copies too, strips `<Name>_vN` from object names, refuses banned words, check_3mf +
  validate_3mf, prints RELEASED lines. Refuses to overwrite existing Final files.

## In progress when we stopped
- **Stitch v1 (Qwen):** first redo was MANUAL and wrong (front-only thumbnail, invented links, "X1 series",
  object names still `Stitch_v1 ...`, title "Little Blue Monster SH"). Prompt sent: move those 2 files to
  `Final\Stitch\_old`, `step.py back <out> title`, ASK title, release via step.py only.
  **Check after:** open the Final files: thumbnail = pair hero (front+back), links = release_holder LINKS,
  object names have no "Stitch", Release\description.html exists, step_history has title + release events.
- **Green Monster (Codex):** source = `GreenMonster\v6` build (Codex called the release "v7"). Test renders
  approved (blur is normal), then final renders -> move old "Green Monster v7 ..." Final files to `_old` -> title -> release.
  Old `Final\GreenMonster\Green Monster v6 ...` files (older design) also lack metadata: untouched, user's call.
- Same checks as Stitch (X2D + A1 mini, 4 colors).

## Other open items (not started)
- Cup Pipeline: set background var to tabletop, delete the nested stray StepRuns.
- Stitch v2 stray folder (user to decide). GIMP restart for MCP port 9877.
