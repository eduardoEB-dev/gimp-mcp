# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Renders)
- 3MF: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\SmithsonValley Cooler Cup - Final - Painted.3mf
- output: G:\gimp-mcp\Projects\Cup\Ad Images\SmithsonValley
- mode: cup (run_renders.py)
- spec: G:\gimp-mcp\Projects\Cup\Ad Images\SmithsonValley\spec.json
- theme: tabletop
- Design: SmithsonValley  name: SmithsonValley
- Output: G:\gimp-mcp\Projects\Cup\Ad Images\SmithsonValley
- theme: tabletop
- Cups: render the '- Painted.3mf' (not _optimized) unless the user names another file.
- Spec files live in the output folder, never in the workflow folder. Never overwrite an old spec made for another 3MF: write spec_<x>.json + step.py var ... spec_file.
- The test contact sheet is a STOP: wait for the user's OK before the final pass.
- Multi-part product without an assembled .blend -> ASK before improvising.
- CUP PIPELINE autopilot: the ONLY user stops are (1) add filaments, (2) Painted approval + custom colors, (3) a real blocker (2 failed tries, or a choice the docs + pipeline inputs can't answer). Every other ASK card: decide yourself per G:\gimp-mcp\Projects\Workflow\Cup Pipeline\Cup_Pipeline_Workflow.md -> Autopilot table, then approve with --said "autopilot: <what + why>".
- CUP PIPELINE: when this run says ALL STEPS DONE, go back: python -I "G:\gimp-mcp\Projects\Workflow\Cup Pipeline\step.py" run "G:\gimp-mcp\Projects\Teams\SmithsonValley\StepRuns\Pipeline_v1"

## Current
- ALL STEPS DONE
- Next command: python -I step.py next "G:\gimp-mcp\Projects\Cup\Ad Images\SmithsonValley"

## Previous (only one step back)
- step 8: Report back: **DONE**
  - report sent
