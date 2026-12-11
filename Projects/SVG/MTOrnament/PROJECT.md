# MTOrnament

Started 2026-12-03. Workflow: G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md

## Goal
- What it's for: printed flat ornament "coin" (like keychains / can openers); hanging hole goes through the gold cap
- Size: 100 mm tall (user)
- Colors (6, user): Gold (rim, scrollwork, snowflakes, stars, cap, buttons, epaulettes, fleur-de-lis, staff, buckle, 2026, Athaliah, divider, tutu/bodice trim), Red (bow, coat, pants, cheeks, hair bow), RoyalBlue (rim band, tutu, gem, eyes), White (field, wig, teeth, gloves, ballerina hair/tights), Black (hat, boots, belt, mustache, "My Third Nutcracker"), Beige (nutcracker face, ballerina body/skin)
- Keep / drop: keep ornament + bow + gold cap; drop tree background, bokeh, chain. v1 kept bokeh blob + chain; v2 over-flattened (all detail lost).

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| v1 | 2026-12 | Codex attempt: bokeh blob + chain kept, shading speckle | (not recorded) |
| v2 | 2026-12 | Codex attempt: over-flattened, detail lost | (not recorded) |
| v3 | 2026-12-03 | flags-only bg test, 6 colors, 100 mm tall; bokeh blob still attached, gold shadows -> Black | `python -I image_to_layers.py Images\MTOrnament.png Drafts\MTOrnament_v3 --name MTOrnament --bg color --keep largest --erase "570,0,700,66" --colors "Gold=#D5A43F,Red=#C41914,RoyalBlue=#15439A,White=#F0E6D7,Black=#140E11,Beige=#E3B89A" --map "#C27B16=Gold,#F4C860=Gold,#672609=Gold,#052B75=RoyalBlue,#B89475=White" --flat 3 --flat-skip Black --island 8 --island-skip "White,Black" --height-mm 100 --debug Drafts\MTOrnament_v3\_labels.png` |
| v4 | 2026-12-03 | GIMP-cleaned source (`Images\MTOrnament_clean.png`: polygon mask, tree/bokeh/chain/coin side wall removed), shadows mapped to Gold, no --flat; 97.1x100 mm; bg clean, detail kept; beige halos + slivers remain, ballerina not beige yet | `python -I image_to_layers.py Images\MTOrnament_clean.png Drafts\MTOrnament_v4 --name MTOrnament --bg alpha --colors "Gold=#D5A43F,Red=#C41914,RoyalBlue=#15439A,White=#F0E6D7,Black=#140E11,Beige=#E3B89A" --map "#CA8016=Gold,#EFB742=Gold,#91530F=Gold,#49200D=Gold,#60240A=Gold,#F8E095=Gold,#820702=Red,#F66B5F=Red,#052C77=RoyalBlue,#B89678=White" --island 8 --island-skip "White,Black" --height-mm 100 --debug Drafts\MTOrnament_v4\_labels.png` |

| v5 | 2026-12-03 | Blue-bow source with panel removed; 92.6 × 100 mm, five colors. Second trace restored center lettering, but cut out portions of ballerina and retained an exterior halo. | `python -I image_to_layers.py Images\943746787_1030681745996866_2609112857327518124_n.jpg Drafts\MTOrnament_v5 --name MTOrnament --bg color --bg-tol 12 --erase '1090,0,1536,1024' --cut-hole '617,77' --colors 'RoyalBlue=#1037A3,Gold=#ECA518,Red=#C81023,Black=#181718,White=#F7F4EC' --map '#FFE69C=Gold,#FFF3BF=Gold,#8C580B=Gold,#8C4B13=Gold,#423122=White,#DFAA83=White,#081D58=RoyalBlue,#010F35=RoyalBlue,#620B13=Red,#D1C7B9=White' --flat 2 --flat-skip 'RoyalBlue,White' --island 20 --up 3 --height-mm 100 --debug "Drafts\MTOrnament_v5\_labels.png"` |

| v6 | 2026-12-03 | Restored the ballerina and kept the hanger hole open. Exterior halo remains. | `python -I image_to_layers.py Images\MTOrnament.jpg Drafts\MTOrnament_v6 --name MTOrnament --bg color --bg-tol 2 --erase '1090,0,1536,1024' --cut-hole '617,77' --colors 'RoyalBlue=#1037A3,Gold=#ECA518,Red=#C81023,Black=#181718,White=#F7F4EC' --map '#FFE69C=Gold,#FFF3BF=Gold,#8C580B=Gold,#8C4B13=Gold,#87430C=Gold,#A95F04=Gold,#423122=White,#DFAA83=White,#081D58=RoyalBlue,#010F35=RoyalBlue,#620B13=Red,#D1C7B9=White' --flat 2 --flat-skip 'RoyalBlue,Black' --island 20 --up 2 --height-mm 100 --debug "Drafts\MTOrnament_v6\_labels.png"` |

| v7 | 2026-12-03 | Background cleaned to alpha (`Images\MTOrnament_clean.png`: white bg + drop shadow + palette panel + hanger hole removed; mask by Claude); `--bg alpha`. Halo gone, ballerina whole; dark-gold `#8F4B0C` -> Gold; Black no longer flat-skipped (thin shadow lines removed) | `python -I image_to_layers.py Images\MTOrnament_clean.png Drafts\MTOrnament_v7 --name MTOrnament --bg alpha --colors 'RoyalBlue=#1037A3,Gold=#ECA518,Red=#C81023,Black=#181718,White=#F7F4EC' --map '#FFE69C=Gold,#FFF3BF=Gold,#8C580B=Gold,#8C4B13=Gold,#87430C=Gold,#A95F04=Gold,#8F4B0C=Gold,#423122=White,#DFAA83=White,#081D58=RoyalBlue,#010F35=RoyalBlue,#620B13=Red,#D1C7B9=White' --flat 2 --flat-skip 'RoyalBlue' --island 20 --up 2 --height-mm 100 --debug "Drafts\MTOrnament_v7\_labels.png" --force` |
| v8 | 2026-12-03 | Flat-art source from ChatGPT (`Images\Warm beige nutcracker ornament.png`, transparent, black outlines); 6 colors incl. Beige face; 92.9 x 100 mm. Clean trace, no halo | `python -I image_to_layers.py "Images\Warm beige nutcracker ornament.png" Drafts\MTOrnament_v8 --name MTOrnament --bg alpha --colors 'RoyalBlue=#011AA3,Gold=#F8C204,Red=#F2041B,Black=#080605,White=#F8F7F7,Beige=#F7C99B' --map '#725006=Black,#0F1961=Black,#8A8C99=White' --island 8 --island-skip 'White,Black' --height-mm 100 --debug "Drafts\MTOrnament_v8\_labels.png"` |

| v9 | 2026-12-03 | Keychain text-tier set: text recolored in `Images\MTOrnament_text_tiers.png` (green = TextWhite: Universe Dance School, Nutcracker fill, Athaliah; magenta = TextBlack: My Third, 2026; Nutcracker outline stays Black, not raised) so text gets its own height; 8 layers, 100 x 107.7 mm. Used for `G:\Blenderlender-mcp\Projects\Keychain\MTOrnament1` (gold base, ring hanger `--tab none`) | `python -I image_to_layers.py Images\MTOrnament_text_tiers.png Drafts\MTOrnament_v9 --name MTOrnament --bg alpha --colors 'RoyalBlue=#011AA3,Gold=#F8C204,Red=#F2041B,Black=#080605,White=#F8F7F7,Beige=#F7C99B,TextWhite=#00FF00,TextBlack=#FF00FF' --map '#725006=Black,#0F1961=Black,#8A8C99=White' --island 8 --island-skip 'White,Black,TextWhite,TextBlack' --width-mm 100 --debug "Drafts\MTOrnament_v9\_labels.png"` |
## Final

- 2026-12-03: `Final\MTOrnament\` from `Drafts\MTOrnament_v8` (6 colors, 92.9 x 100 mm)
