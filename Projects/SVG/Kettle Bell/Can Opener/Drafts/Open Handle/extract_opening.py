import json
import sys
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union

job = json.loads(Path(sys.argv[1]).read_text())
art = unary_union([
    Polygon(triangle)
    for color in job["colors"].values()
    for triangle in color["tris"]
])
polygons = list(art.geoms) if art.geom_type == "MultiPolygon" else [art]
holes = [Polygon(ring) for polygon in polygons for ring in polygon.interiors]
opening = max(holes, key=lambda hole: hole.area)
assert opening.area > 100 and opening.centroid.y > 45, "Expected the upper handle opening"
# Leave a small ledge so the upper art is supported around the entire cutout.
cutter = opening.buffer(-0.08).simplify(0.02, preserve_topology=True)
assert cutter.geom_type == "Polygon" and opening.covers(cutter)
Path(sys.argv[2]).write_text(json.dumps(list(cutter.exterior.coords)[:-1]))
print(f"Handle opening: {cutter.area:.1f} square mm; bounds {cutter.bounds}")
