#!/bin/bash
# full chain: source images -> marker trace -> real-color v9 -> keychain v1 (X2D)
set -e
S="G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/work"; K="G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts"; D="G:/gimp-mcp/Projects/SVG/MTOrnament/Drafts/MTOrnament_v9"
cd "G:/gimp-mcp/Projects/SVG/MTOrnament/Images"
python -I "$K/text_tiers2.py" "Warm beige nutcracker ornament.png" MTOrnament_text_tiers.png "$S/tiers_prev.png" >/dev/null
python -I "$K/text_tiers_mark.py" "Warm beige nutcracker ornament.png" "$K/text_tiers_marked.png" "$S/tiers_prev.png" >/dev/null
cd "G:/gimp-mcp/Projects/Workflow/SVG Creation"
rm -rf "${S:?}/v9mark"
python -I image_to_layers.py "$K/text_tiers_marked.png" "$S/v9mark" --name MTOrnament --bg alpha --colors 'RoyalBlue=#011AA3,Gold=#F8C204,Red=#F2041B,Black=#080605,White=#F8F7F7,Beige=#F7C99B,TextWhite=#00FF00,TextBlack=#FF00FF,TextBlue=#00FFFF' --map '#725006=Gold,#0F1961=RoyalBlue,#8A8C99=White' --island 8 --island-skip 'White,Black,TextWhite,TextBlack,TextBlue' --width-mm 100 --debug "$S/v9mark/_labels.png" 2>&1 | tail -1
rm -f "${D:?}"/*; cp "$S/v9mark/"* "$D/"; rm -f "$D/_labels.png"
python -I - "$D" <<'PY'
import sys, os, glob, json
d = sys.argv[1]
rep = {'#00FF00': '#F8F7F7', '#FF00FF': '#080605', '#00FFFF': '#011AA3'}
for f in glob.glob(os.path.join(d, '*.svg')):
    s = open(f, encoding='utf-8').read()
    for k, v in rep.items(): s = s.replace(f'fill="{k}"', f'fill="{v}"').replace(f'fill="{k.lower()}"', f'fill="{v}"')
    open(f, 'w', encoding='utf-8', newline='').write(s)
j = json.load(open(os.path.join(d, 'layers.json')))
for l in j['layers']: l['hex'] = rep.get(l['hex'].upper(), l['hex'])
j['source'] = r'G:\gimp-mcp\Projects\SVG\MTOrnament\Images\MTOrnament_text_tiers.png'
json.dump(j, open(os.path.join(d, 'layers.json'), 'w'), indent=2)
PY
python -I check_layers.py "$D" >/dev/null 2>&1 || true
python -I "$K/kc/keychain_run.py" "G:\gimp-mcp\Projects\SVG\MTOrnament\Drafts\MTOrnament_v9" --out-dir "G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1" --name MTOrnament --tab none --outline Gold --heights "RoyalBlue=0.4,White=0.8,Red=0.8,Beige=0.8,Black=1.0,Gold=1.6,TextWhite=1.8,TextBlack=1.8,TextBlue=1.8" "$@" --printers X2D --force 2>&1 | grep -E "dome|pillow|blend only|FAIL|ERROR|nonmanifold [1-9]|RESULT|WROTE|0.2 nozzle"
