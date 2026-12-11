"""Sanitizer holder ad-render prep (for Render_Workflow.md run_blend.py).

usage: python -I prep_holder_render.py "<...\\SanitizerHolder\\<Name>\\vN>" --theme <tabletop|christmas|...> [--bottle dome|classic] [--out <sub>] [--apply]

--bottle dome (default since 2026-12-01): black dome flip cap (33 x 21.5 x 20 mm, from the user's ruler photos), pale clear-ish
  bottle, holder floats LIFT mm over the table (hanging look; a 0.3 mm "Bottle anchor" speck sets the table height).
--bottle classic: flat gold box cap, holder stands on it (SisterHood/Providence v3 renders).
--out <sub>: write into Ad Images\\<Name>\\<sub> instead (re-render next to an older set).

Reads <Name>_vN Sanitizer Holder.blend (build blend, print pose) + "- Optimized.3mf" (part colors) in that folder and
writes into SanitizerHolder\Ad Images\<Name>\ (refuses if any target exists; never touches the source files):
  render_views.blend  holder upright (front faces the camera), bottle + cap shown, cutters/pins/duplicate casing dropped
  render_pair.blend   same + a second copy turned 180 deg beside it (front left, back right) for the pair hero shot
  spec_views.json     theme, assign (from the 3MF part extruders), bottle colors, layer_lines 0, extra "back" shot
  spec_pair.json      same, only the "pair_hero" shot (front-on, framed to both copies)
Without --apply: plan only (DRY OK). Result lines: SOURCE / PARTS / ASSIGN / WROTE / DONE / ERROR.
"""
import json, os, re, subprocess, sys, zipfile

HOLDERS = os.environ.get("SH_TEST_ROOT") or r"G:\Blender\blender-mcp\Projects\SanitizerHolder"  # env only for Claude's scratch tests
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
KEEP_FACE_SKIP = ("PinCut", "Scoop", "FilamentPin")  # build helpers, never rendered
COLORS = {"classic": ("#B9C3C7", "#C9A45C"), "dome": ("#C9D6DE", "#151515")}  # render-only bottle + cap
DOME = (33.0, 21.5, 20.0)  # cap width, depth, height mm
LIFT = 5.0  # dome: gap between cap tip and table, mm
GAP = 14.0  # mm between the two pair copies

try:
    import bpy  # Blender side
except ImportError:
    bpy = None


def blender_side():
    import math
    from mathutils import Matrix, Vector
    a = sys.argv[sys.argv.index("--") + 1:]
    views, pair, mode = a
    drop = [o for o in bpy.data.objects if o.type != 'MESH' or o.name in ("Casing", "Casing print") or o.name.startswith(KEEP_FACE_SKIP)]
    for o in drop: bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects: o.hide_render = False; o.hide_viewport = False; o.hide_set(False) if o.name in bpy.context.view_layer.objects else None
    if mode == "dome": dome_cap()
    up = Matrix.Rotation(math.radians(90), 4, 'X')  # print pose (art +Z, keychain +Y) -> upright (art faces -Y = camera az 0, keychain up)
    bpy.context.view_layer.update()
    for o in bpy.data.objects: o.matrix_world = up @ o.matrix_world
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    if mode == "dome":
        cap = bpy.data.objects["Bottle cap"]; cp = [cap.matrix_world @ Vector(c) for c in cap.bound_box]
        me = bpy.data.meshes.new("Bottle anchor"); s = 0.15
        me.from_pydata([(x, y, z) for x in (-s, s) for y in (-s, s) for z in (0, 2 * s)], [],
                       [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        an = bpy.data.objects.new("Bottle anchor", me); bpy.context.scene.collection.objects.link(an)
        an.location = (sum(p.x for p in cp) / 8, sum(p.y for p in cp) / 8, lo.z - LIFT); lo.z -= LIFT
        bpy.context.view_layer.update()
    print("BOUNDS", [round(x, 1) for x in lo], [round(x, 1) for x in hi], "names", sorted(o.name for o in bpy.data.objects))
    bpy.ops.wm.save_as_mainfile(filepath=views, copy=True)
    cx, cy, w = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.x - lo.x
    turn = Matrix.Translation((cx + w + GAP, cy, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-cx, -cy, 0))
    for o in list(bpy.data.objects):
        c = o.copy(); c.name = o.name + " back"
        for col in o.users_collection: col.objects.link(c)
        c.matrix_world = turn @ o.matrix_world
    bpy.ops.wm.save_as_mainfile(filepath=pair, copy=True)
    print("DONE blend")


def dome_cap():  # print pose: bottle axis -Y, cap tip toward -Y; footprint width along X, depth along Z
    import math, bmesh
    from mathutils import Vector
    old, bot = bpy.data.objects["Bottle cap"], bpy.data.objects["Bottle"]
    bb = [bot.matrix_world @ Vector(c) for c in bot.bound_box]
    cx, cz = (min(p.x for p in bb) + max(p.x for p in bb)) / 2, (min(p.z for p in bb) + max(p.z for p in bb)) / 2
    y0 = min(p.y for p in bb)
    bpy.data.objects.remove(old, do_unlink=True)
    W, D, H = DOME; N, M, e = 72, 24, 2.6  # superellipse footprint, bullet profile
    bm = bmesh.new(); rings = []
    for j in range(M):
        t = j / M; sc = (1 - t ** 2.4) ** (1 / 2.4)
        ring = []
        for i in range(N):
            th = 2 * math.pi * i / N; c, s = math.cos(th), math.sin(th)
            fx, fz = math.copysign(abs(c) ** (2 / e), c), math.copysign(abs(s) ** (2 / e), s)
            ring.append(bm.verts.new((cx + W / 2 * sc * fx, y0 - t * H, cz + D / 2 * sc * fz)))
        rings.append(ring)
    tip = bm.verts.new((cx, y0 - H, cz))
    for j in range(M - 1):
        for i in range(N): bm.faces.new((rings[j][i], rings[j][(i + 1) % N], rings[j + 1][(i + 1) % N], rings[j + 1][i]))
    for i in range(N): bm.faces.new((rings[M - 1][i], rings[M - 1][(i + 1) % N], tip))
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Bottle cap"); bm.to_mesh(me); bm.free()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Bottle cap", me))
    bpy.context.view_layer.update()


def main():
    args = sys.argv[1:]; apply = "--apply" in args
    if "--theme" not in args or args.count("--apply") > 1: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
    opt, skip = {"--theme": "", "--bottle": "dome", "--out": ""}, set()
    for k in opt:
        if k in args:
            i = args.index(k); opt[k] = args[i + 1] if i + 1 < len(args) else ""; skip |= {i, i + 1}
    theme, mode, sub = opt["--theme"], opt["--bottle"], opt["--out"]
    rest = [x for j, x in enumerate(args) if x != "--apply" and j not in skip]
    if len(rest) != 1 or not theme or theme.startswith("-") or mode not in COLORS or (sub and not re.fullmatch(r"[A-Za-z0-9_]+", sub)):
        sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
    vdir = os.path.realpath(rest[0])
    if not os.path.normcase(vdir).startswith(os.path.normcase(HOLDERS) + os.sep) or not re.fullmatch(r"v\d+", os.path.basename(vdir)):
        sys.exit(f"ERROR: {vdir} is not a <Name>\\vN folder under {HOLDERS}")
    name, v = os.path.basename(os.path.dirname(vdir)), os.path.basename(vdir)
    base = f"{name}_{v} Sanitizer Holder"
    blend, mf = os.path.join(vdir, base + ".blend"), os.path.join(vdir, base + " - Optimized.3mf")
    for f in (blend, mf):
        if not os.path.isfile(f): sys.exit(f"ERROR: missing {f}")
    print(f"SOURCE {os.path.basename(blend)} + {os.path.basename(mf)}")
    z = zipfile.ZipFile(mf)
    ms = z.read("Metadata/model_settings.config").decode()
    nf = len(json.loads(z.read("Metadata/project_settings.config"))["filament_colour"])
    assign = {}
    for body in re.findall(r'<object id="\d+">(.*?)</object>', ms, re.S):
        oname = re.search(r'key="name" value="([^"]+)"', body).group(1)
        oext = int(re.search(r'key="extruder" value="(\d+)"', body).group(1))
        if oname.endswith(" - Casing"): assign["Casing"] = oext; continue
        for pb in re.findall(r'<part id="\d+"[^>]*>(.*?)</part>', body, re.S):
            pe = re.findall(r'key="extruder" value="(\d+)"', pb)
            assign[re.search(r'key="name" value="([^"]+)"', pb).group(1)] = int(pe[0]) if pe else oext
    if "Casing" not in assign or "Body" not in assign: sys.exit(f"ERROR: need Face parts + Casing in the 3MF, got {assign}")
    assign = {"Bottle cap": nf + 2, "Bottle": nf + 1, **assign}  # "Bottle cap" first: assign matches by name prefix
    print("PARTS " + ", ".join(f"{k}={e}" for k, e in assign.items()))
    out = os.path.join(HOLDERS, "Ad Images", name, *([sub] if sub else []))
    print(f"BOTTLE {mode}" + (f": black dome cap {DOME[0]:g} x {DOME[1]:g} x {DOME[2]:g} mm, floats {LIFT:g} mm" if mode == "dome" else ": flat gold cap"))
    targets = {k: os.path.join(out, k) for k in ("render_views.blend", "render_pair.blend", "spec_views.json", "spec_pair.json")}
    for t in targets.values():
        if os.path.exists(t): sys.exit(f"ERROR: {t} exists; never overwrite")
    common = {"theme": theme, "assign": assign, "extra_filaments": list(COLORS[mode]), "layer_lines": 0, "res": 2000, "samples": 128}
    views = {**common, "extra_shots": [{"name": "back", "az": 180, "el": 8, "frame_mm": 0, "tz_mm": 0}]}
    pair = {**common, "skip": ["hero", "front", "left", "right", "back_three_q"], "extra_shots": [{"name": "pair_hero", "az": 0, "el": 6, "frame_mm": 0, "tz_mm": 0}]}
    if not apply: print("DRY OK. Add --apply to write."); return
    os.makedirs(out, exist_ok=True)
    r = subprocess.run([BLENDER, "-b", blend, "--python", os.path.abspath(__file__), "--", targets["render_views.blend"], targets["render_pair.blend"], mode],
                       capture_output=True, text=True)
    bl = [ln for ln in r.stdout.splitlines() if ln.startswith(("BOUNDS", "DONE"))]
    if "DONE blend" not in bl: sys.exit(f"ERROR: blender failed\n{r.stdout[-2000:]}\n{r.stderr[-1500:]}")
    lo, hi = (json.loads(x) for x in re.match(r"BOUNDS (\[.*?\]) (\[.*?\])", bl[0]).groups())
    h, w = hi[2] - lo[2], hi[0] - lo[0]
    views["extra_shots"][0].update(frame_mm=round(h * 1.22, 1), tz_mm=round(h * 0.5, 1))
    pair["extra_shots"][0].update(frame_mm=round(max(h * 1.3, (2 * w + GAP) * 1.12), 1), tz_mm=round(h * 0.5, 1))
    for k, d in (("spec_views.json", views), ("spec_pair.json", pair)): json.dump(d, open(targets[k], "w"), indent=1)
    print(f"ASSIGN ok, height {h:.1f} mm, width {w:.1f} mm")
    for t in targets.values(): print(f"WROTE {t}")
    print("DONE")


if bpy: blender_side()
elif __name__ == "__main__": main()
