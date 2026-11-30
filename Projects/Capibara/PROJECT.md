# Capibara

Workflow: [SVG Creation](../Workflow/SVG%20Creation/SVG_Creation_Workflow.md)

## Goal

- What it's for: Standard cup front (`NewCupProject` cooler cup).
- Size: Fit the visible artwork proportionally inside the standard 54 × 72 mm artwork box. Record the resulting dimensions with the sample.
- Colors: Follow the workflow's flat basics rule and preserve distinct intentional feature colors.
- Keep / drop: Keep the character artwork and flatten lighting effects into each feature's base color.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| 1 | 2026-11-26 | Initial SVG build from `Images/Adorable Baby Capybara.png`. 4 colors (Tan, Brown, Brown2, Skin); width-limited to 54 mm → 54.0 × 73.9 mm. | `image_to_layers.py Images/Adorable Baby Capybara.png Drafts --name Capibara --width-mm 54 --bg alpha` |
| 2 | 2026-11-26 | Restored belly cream as its own flat color (Belly `#FCCF9D`), splitting it from Tan; 5 colors; 60.7 × 70.0 mm (width-limited; user accepted size regression vs v1). | `image_to_layers.py "Images/Adorable Baby Capybara.png" Drafts --name Capibara --colors "Tan=#F8B37A,Belly=#FCCF9D,Brown=#BD785F,Brown2=#793B1C,Skin=#FA9872"` |
| 3 | 2026-11-26 | Same 5-color palette as v2 + 54 mm width limit; 54.0 × 73.9 mm (height-limited); `--flat 1.5` merged 0.3% of px; checker passed (overlap 0.23%, 2 slivers 0.07 mm²). | `image_to_layers.py "Images/Adorable Baby Capybara.png" Drafts --name Capibara --colors "Tan=#F8B37A,Belly=#FCCF9D,Brown=#BD785F,Brown2=#793B1C,Skin=#FA9872" --width-mm 54 --bg alpha --flat 1.5` |

## Final

- **Bathing Capybara emblem** (v4, accepted): `Final/Bathing Capybara/Capibara_Bathing_Body.svg` (single color `#512C1D`; 54.0 × 48.4 mm; 3 intentional cutouts: eyes, mouth, nostrils) and `_check.png`. Thin <3 mm areas are the ripple arcs (13.2% of area) — accepted.
- **Adorable Baby Capybara** (v3, accepted): `Final/Adorable Capybara/` — `Capibara_Tan.svg`, `Capibara_Belly.svg`, `Capibara_Brown.svg`, `Capibara_Brown2.svg`, `Capibara_Skin.svg`, `Capibara_AllColors_preview.svg`, `layers.json`. 5 colors — Tan `#F8B37A` · Belly `#FCCF9D` · Brown `#BD785F` · Brown2 `#793B1C` · Skin `#FA9872`; 54.0 × 73.9 mm; checker passed (no thin/tiny/overlap/holes).
- **HeartPaws** (v1, accepted): `Final/HeartPaws/` — `HeartPaws_Brown.svg`, `HeartPaws_Pink.svg`, `HeartPaws_AllColors_preview.svg`, `layers.json`. 2 colors — Brown `#683A19` · Pink `#E18E87`; 44.3 × 70.0 mm; checker passed (0 overlap, 0 slivers, 0 holes; thin<0.4mm 0.1% both layers — accepted).
- `Drafts/` holds earlier single-color attempts and each build's debug outputs, grouped under `Drafts/Bathing Capybara/` and `Drafts/Adorable Capybara/`.
