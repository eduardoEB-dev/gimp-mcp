# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Cup Pipeline)
- Project folder: G:\gimp-mcp\Projects\Teams\SmithsonValley
- drafts: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley
- render_out: G:\gimp-mcp\Projects\Cup\Ad Images\SmithsonValley
- Design: SmithsonValley  name: SmithsonValley
- Output: G:\gimp-mcp\Projects\Teams\SmithsonValley\StepRuns\Pipeline_v1
- cup_art: G:\gimp-mcp\Projects\Teams\SmithsonValley\Final\SV
- lid_art: G:\gimp-mcp\Projects\Teams\SmithsonValley\Final\SVRound
- lid_rule: flush, art never over the straw hole
- colors: Navy=#0D0F3C,White=#FFFFFF
- printers: X2D,A1mini
- title: Smithson Valley Cooler Cup
- group: Teams
- background: tabletop
- body: #FFFFFF
- mode: autopilot
- This step run IS the pipeline state (replaces PIPELINE.md). Each workflow runs as its own step run: drive it with its own step.py until ALL STEPS DONE, then come back here with `run`.
- User answers / decisions -> python -I step.py fact "<out>" "<date> <step> '<user words>' -> <meaning>" (never ask them again).
- Never write in a workflow folder. Only tools via step.py. No MCP (GIMP only for SVG Creation background cleanup).
- 2026-12-02 1/14 'lid_rule' -> flush, art never over straw hole; lid inlay flush not raised
- 2026-12-02 1/14 'printers' -> both X2D and A1mini
- 2026-12-02 1/14 'group' -> Teams
- 2026-12-02 1/14 'background' -> dark-studio (Navy art needs dark bg; not Christmas)
- 2026-12-02 1/14 'title' -> Smithson Valley Cooler Cup (generic, ends Cooler Cup)
- 2026-12-02 1/14 'colors' -> Navy=#0D0F3C (art), White=#FFFFFF (body, always White default)
- 2026-12-02 1/14 'cup_art' -> Final\SV (54x57.6mm shield, finished layer set, step 2 uses directly)
- 2026-12-02 1/14 'lid_art' -> Final\SVRound (54x54mm round badge, finished layer set, lid inlay)
- 2026-12-02 step 10 renders 'dark-studio not in set (basketball, football, christmas, tabletop, desk, seuss)' theme set to desk on render run + pipeline args (valid theme per render step card; dark-studio is not a valid render theme)
- 2026-12-03 render_start: background = tabletop (renders already done with it; dark-studio is not a theme)

## Current
- ALL STEPS DONE
- Next command: python -I step.py next "G:\gimp-mcp\Projects\Teams\SmithsonValley\StepRuns\Pipeline_v1"

## Previous (only one step back)
- step 14: Report at the end: **DONE**
  - report sent
