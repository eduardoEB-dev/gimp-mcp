#!/bin/bash
# full MTOrnament rebuild with ALL current args (domes, rounds, nutcracker zone, glove pillows, leg + arm + torso + head hills).
# bash rebuild_full.sh        -> design pass: .blend only, no 3MF
# bash rebuild_full.sh final  -> also writes + checks the X2D 3MFs
MODE=--blend-only; [ "$1" = "final" ] && MODE=""
W="G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/work"
bash "G:/gimp-mcp/Projects/SVG/MTOrnament/Scripts/rebuild.sh" \
  --dome "Red:18.90,68.86" --dome "Red:49.63,9.00" \
  --round "Gold:37.50,63.55" --round "Gold:62.26,63.55" --round "Gold:37.08,39.09" --round "Gold:62.21,39.14" \
  --dome "Gold:18.77,78.02" \
  --dome "Gold:15.42,55.01:0.4" --dome "Gold:22.34,55.04:0.4" --dome "Gold:15.47,52.68:0.4" \
  --dome "Gold:22.18,52.70:0.4" --dome "Gold:15.54,50.32:0.4" --dome "Gold:22.18,50.34:0.4" \
  --zone "$W/nut_zone.json:1.0" --pillow "$W/gloves.json:0.4" --pillow "$W/legs.json:0.4" --pillow "$W/arms.json:0.4" --pillow "$W/torso.json:0.4" --pillow "$W/nose.json:0.7" --pillow "$W/head.json:0.4" $MODE 2>&1 | tee "$W/last_build.log"
python -I -c "
import json; j = json.load(open(r'G:/Blender/blender-mcp/Projects/Keychain/MTOrnament/v1/Work/MTOrnament_job.json'))
print(f'JOB CHECK: {len(j[\"domes\"])} domes (want 9), {len(j[\"extras\"])} extra layers (was 37 before head; now 42: 4 smooth bars + 2 gloves + 18 hill pieces [belt, 2 legs, 2 boots] + 6 arm hill pieces [2 pads, 2 sleeves, 2 cuffs] + 3 torso hill pieces [2 coat fronts, beard] + 6 head [2 hair, face, 2 eyes, mustache] + 1 nose + 4 nutcracker parts [Beige, White, RoyalBlue, Gold zone; no flat Red left])')"
