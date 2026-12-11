# BushLeague

Started 2026-12-02. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: Bush League baseball badge keychain artwork.
- Size: Workflow default of 70 mm tall. Draft canvas is 85.34 × 70.00 mm.
- Colors: Black (#010100) for the badge field and outlines; tan (#F1C589) for the lettering, underline, chevron and star; olive green (#566A22) for the outer rim and lower stripes; burnt orange (#B15A1D) for the stitching, side accents and lower stripes.
- Keep / drop: Keep the olive rim and all badge graphics. Use the source alpha to remove the exterior and flatten the shading.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| BushLeague_v1 | 2026-12-02 | Four aligned layers. Checker found no tiny islands or holes, 0.09% overlap and 23 edge slivers totaling 1.30 mm². | `python -I 'Projects/Workflow/SVG Creation/image_to_layers.py' 'Projects/Keychain/BushLeague/Images/Bush League baseball badge.png' 'Projects/Keychain/BushLeague/Drafts/BushLeague_v1' --name BushLeague --bg alpha --colors 'Black=#010100,Tan=#F1C589,Olive=#566A22,Orange=#B15A1D' --height-mm 70 --debug 'Projects/Keychain/BushLeague/Drafts/BushLeague_v1/_labels.png'` |

| BushLeague_v2 | 2026-12-02 | Tapered the olive middle stripes into triangular wedges matching the keychain reference. Four layers at 85.34 × 70 mm. Checker flagged one tiny black island, 0.09% overlap and 25 edge slivers totaling 1.41 mm². | `python -I 'Projects/Workflow/SVG Creation/image_to_layers.py' 'Projects/Keychain/BushLeague/Images/Bush League baseball badge - tapered stripes.png' 'Projects/Keychain/BushLeague/Drafts/BushLeague_v2' --name BushLeague --bg alpha --colors 'Black=#010100,Tan=#F1C589,Olive=#566A22,Orange=#B15A1D' --height-mm 70 --debug 'Projects/Keychain/BushLeague/Drafts/BushLeague_v2/_labels.png'` |

## Final

- 2026-12-02: Approved `BushLeague_v2` and finalized it to `Final/BushLeague` at 85.34 × 70 mm with four aligned color layers.

