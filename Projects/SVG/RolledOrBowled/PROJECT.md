# RolledOrBowled

Started 2026-12-10. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: Multi-color SVG layer set (one aligned SVG per print color) to feed the SVG Keychain workflow and build a printable RolledOrBowled logo keychain. Flat colors, clean background, no edge halo.
- Size: Not a cup — keychain use. Scale to fit a keychain plate roughly 30–40 mm wide (final scale decided by the keychain workflow); SVGs in mm as the tools produce them.
- Colors: White (text), dark brown (outline/letters), food-doodle colors (peppers, onion, sausage etc.) each as own layer if printable; orange = background only, drop.
- Keep / drop: KEEP the logo subject: white text + brown outline + food doodles. DROP the orange background rectangle; no backing rectangle or edge halo in any layer.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| v1 | 2026-12-10 | Build try4: 3 layers (White/Brown/Orange), 40.0x40.2 mm; bg orange dropped, food-doodle fills kept | `image_to_layers.py RolledOrBowled.jpg --colors White=#FDF7E1,Brown=#361103,Orange=#BBAC9C --bg color --bg-tol 30 --keep all --min-blob 400 --width-mm 40` |
| v1 (overwritten 2026-12-10) | 2026-12-10 | v2 rebuild (same folder, old approved v1 overwritten): kept orange bg square; colors White #FDF7E1 / Brown #361103 / Orange #FF5C00, 40.0x40.0 mm, 3 layers | `cd "G:\gimp-mcp\Projects\Workflow\SVG Creation"; python -I image_to_layers.py G:\gimp-mcp\Projects\SVG\RolledOrBowled\Images\RolledOrBowled.jpg G:\gimp-mcp\Projects\SVG\RolledOrBowled\Drafts\RolledOrBowled_v1 --name RolledOrBowled --colors White=#FDF7E1,Brown=#361103,Orange=#FF5C00 --bg none --keep all --width-mm 40 --debug G:\gimp-mcp\Projects\SVG\RolledOrBowled\Drafts\RolledOrBowled_v1\_labels.png then: python -I check_layers.py "G:\gimp-mcp\Projects\SVG\RolledOrBowled\Drafts\RolledOrBowled_v1"` |
| RolledOrBowledGrid_v1 | 2026-12-11 | New source "Rolled or Bowled Icon Grid.png" (fewer, larger, spaced icons; chopsticks clear). Same palette as v1, 40x40 mm, 3 layers. Brown thin 53% (lines ~0.3 mm) -> keychain --thicken | `cd "G:\gimp-mcp\Projects\Workflow\SVG Creation"; python -I image_to_layers.py "G:\gimp-mcp\Projects\SVG\RolledOrBowled\Images\Rolled or Bowled Icon Grid.png" G:\gimp-mcp\Projects\SVG\RolledOrBowled\Drafts\RolledOrBowledGrid_v1 --name RolledOrBowledGrid --colors White=#FDF7E1,Brown=#361103,Orange=#FF5C00 --bg none --keep all --width-mm 40 --debug G:\gimp-mcp\Projects\SVG\RolledOrBowled\Drafts\RolledOrBowledGrid_v1\_labels.png then: python -I check_layers.py "G:\gimp-mcp\Projects\SVG\RolledOrBowled\Drafts\RolledOrBowledGrid_v1"` |

## Final
- Final/RolledOrBowled/ (from Drafts\RolledOrBowled_v1, approved 2026-12-10): White, Brown, Orange + AllColors preview + layers.json, 40.0×40.2 mm
- Final/RolledOrBowled/ (from Drafts\RolledOrBowled_v1, approved 2026-12-10): White #FDF7E1, Brown #361103, Orange #FF5C00 + AllColors preview + layers.json, 40.0×40.0 mm

- Final/RolledOrBowledWide/ (from Drafts\RolledOrBowledWide_v1 = svg_to_layers of Images\Rolled-or-Bowled-40mm.svg; user picked it 2026-12-14 for keychain v4, P1S 0.4): White #FAF1DC, Brown #351305, Orange #FF6000, 40x40 mm
