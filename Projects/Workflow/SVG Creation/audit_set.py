"""Final QA gate for an SVG Creation project. Run before reporting back.

usage: python -I audit_set.py "<project>" [--draft]
  --draft = audit before approval: a Final from an earlier build is normal (finalize replaces it, old one kept as _old_*) -> WARN, not FAIL

Checks (FAIL = must fix, WARN = look / mention to the user):
  workflow  no stray files in the workflow folder (debug PNGs etc.)
  drafts    each Drafts\\<Name>_vN: name, layers.json, every layer file, preview,
            _check.png newer than the SVGs (not stale), no stray SVGs
  fidelity  art silhouette vs source alpha (transparent PNG sources):
            art lost (e.g. white parts removed as background) or background
            baked into a color (frame / backing) -> FAIL
            per-color match vs nearest source color -> WARN only
  final     each Final\\<Name>: own folder, layers.json + every layer + AllColors
            preview, identical to a Drafts\\<Name>_vN; nothing loose in Final\\
  project   PROJECT.md Versions has rows
Exit code 1 if any FAIL.
"""
import glob
import hashlib
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = {"audit_set.py", "check_layers.py", "image_to_layers.py", "layers_common.py",
         "new_project.py", "svg_to_layers.py", "SVG_Creation_Workflow.md", "examples", "__pycache__",
         "step.py", "steps.json", "flow_hooks.py"}
LOST_MAX, BAKED_MAX, COLOR_MIN = 3.0, 3.0, 90.0   # percent

if len(sys.argv) not in (2, 3) or sys.argv[2:] not in ([], ["--draft"]) or not os.path.isabs(sys.argv[1]):
    sys.exit('usage: python -I audit_set.py "<absolute project path>"')
P = sys.argv[1].rstrip("\\/")
fails, warns = [], []


def fail(m):
    fails.append(m)
    print("FAIL ", m)


def warn(m):
    warns.append(m)
    print("WARN ", m)


def ok(m):
    print("ok   ", m)


def flatten(d):
    contours, poly, cur, start = [], [], (0, 0), (0, 0)
    for cmd, a in re.findall(r"([MLCQZ])([^MLCQZ]*)", d):
        n = [float(v) for v in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?", a)]
        pts = list(zip(n[0::2], n[1::2]))
        if cmd == "M":
            if len(poly) > 2:
                contours.append(poly)
            cur = start = pts[0]
            poly = [cur] + pts[1:]
            cur = poly[-1]
        elif cmd == "L":
            poly += pts
            cur = pts[-1]
        elif cmd in "CQ":
            k = 3 if cmd == "C" else 2
            for i in range(0, len(pts), k):
                seg = [cur] + pts[i:i + k]
                for j in range(1, 9):
                    t, u = j / 8, 1 - j / 8
                    if k == 3:
                        poly.append(tuple(u**3 * seg[0][q] + 3 * u * u * t * seg[1][q] + 3 * u * t * t * seg[2][q] + t**3 * seg[3][q] for q in (0, 1)))
                    else:
                        poly.append(tuple(u * u * seg[0][q] + 2 * u * t * seg[1][q] + t * t * seg[2][q] for q in (0, 1)))
                cur = seg[-1]
        else:
            if len(poly) > 2:
                contours.append(poly)
            poly, cur = [], start
    if len(poly) > 2:
        contours.append(poly)
    return contours


def render(f, W):
    svg = open(f, encoding="utf-8").read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    sc = W / vb[2]
    H = round(vb[3] * sc)
    m = Image.new("1", (W, H), 0)
    for d in re.findall(r'\sd="([^"]+)"', svg):
        for c in flatten(d):
            t = Image.new("1", (W, H), 0)
            ImageDraw.Draw(t).polygon([((x - vb[0]) * sc, (y - vb[1]) * sc) for x, y in c], fill=1)
            m = ImageChops.logical_xor(m, t)
    return np.asarray(m, bool)


def crop(a):
    ys, xs = np.nonzero(a if a.ndim == 2 else a.any(-1))
    return (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1) if len(ys) else None


def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest()


def fidelity(d, man):
    src = man.get("source", "")
    if not os.path.exists(src):
        warn(f"{d}: source {src!r} not found, fidelity skipped")
        return
    im = Image.open(src)
    if im.mode not in ("RGBA", "LA", "P") or np.asarray(im.convert("RGBA"))[..., 3].min() > 0:
        warn(f"{d}: source has no transparency -> fidelity skipped; compare _check.png with the source by eye")
        return
    a = np.asarray(im.convert("RGBA")).astype(int)
    op = a[..., 3] > 128
    layers = man["layers"]
    masks = [render(os.path.join(P, "Drafts", d, l["file"]), 600) for l in layers]
    union = np.any(masks, 0)
    bs, br = crop(op), crop(union)
    if bs is None or br is None:
        fail(f"{d}: source or layers empty")
        return
    S = op[bs[0]:bs[1], bs[2]:bs[3]]
    h, w = S.shape
    Wn, Hn = 400, max(1, round(400 * h / w))
    rs = lambda m: np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize((Wn, Hn), Image.NEAREST)) > 127
    S = rs(S)
    R = rs(union[br[0]:br[1], br[2]:br[3]])
    lost = 100 * (S & ~R).sum() / max(S.sum(), 1)
    baked = 100 * (R & ~S).sum() / max(S.sum(), 1)
    msg = f"art lost {lost:.1f}%, background baked in {baked:.1f}%"
    if lost > LOST_MAX or baked > BAKED_MAX:
        fail(f"{d}: silhouette vs source: {msg}. Transparent PNG -> rebuild with --bg alpha")
    else:
        ok(f"{d}: silhouette vs source: {msg}")
    # per-color: nearest layer hex to each opaque source px vs which layer covers it
    pal = np.array([[int(l["hex"][i:i + 2], 16) for i in (1, 3, 5)] for l in layers])
    rgb = a[bs[0]:bs[1], bs[2]:bs[3], :3]
    lab_s = np.argmin(((rgb[:, :, None, :] - pal[None, None]) ** 2).sum(-1), -1)
    lab_s = np.asarray(Image.fromarray(lab_s.astype(np.uint8)).resize((Wn, Hn), Image.NEAREST))
    lab_r = np.full((Hn, Wn), 255, np.uint8)
    for i, m in enumerate(masks):
        lab_r[rs(m[br[0]:br[1], br[2]:br[3]])] = i
    both = S & R
    match = 100 * (lab_s[both] == lab_r[both]).sum() / max(both.sum(), 1)
    if match < COLOR_MIN:
        warn(f"{d}: colors match source {match:.0f}% (<{COLOR_MIN:.0f}). Fine if shading was flattened on purpose; else a color is on the wrong layer")
    else:
        ok(f"{d}: colors match source {match:.0f}%")


# workflow folder
stray = [f for f in os.listdir(HERE) if f not in TOOLS]
if stray:
    fail(f"stray files in workflow folder (you may not delete them; tell the user): {', '.join(stray)}")
else:
    ok("workflow folder clean")

# drafts
drafts = {}
for d in sorted(os.listdir(os.path.join(P, "Drafts"))) if os.path.isdir(os.path.join(P, "Drafts")) else []:
    dp = os.path.join(P, "Drafts", d)
    if not os.path.isdir(dp):
        warn(f"loose file in Drafts: {d}")
        continue
    print(f"-- Drafts\\{d}")
    if not re.search(r"_v\d+$", d):
        warn(f"{d}: not named <Name>_vN -> treated as old/abandoned, not audited. Say so in the report")
        continue
    mf = os.path.join(dp, "layers.json")
    if not os.path.exists(mf):
        fail(f"{d}: no layers.json")
        continue
    man = json.load(open(mf, encoding="utf-8"))
    files = [l["file"] for l in man["layers"]]
    missing = [f for f in files if not os.path.exists(os.path.join(dp, f))]
    if missing:
        fail(f"{d}: layer files missing: {missing}")
        continue
    name = man.get("name", re.sub(r"_v\d+$", "", d))
    prev = f"{name}_AllColors_preview.svg"
    if not os.path.exists(os.path.join(dp, prev)):
        fail(f"{d}: {prev} missing")
    extra = [f for f in os.listdir(dp) if f.endswith(".svg") and f not in files and f != prev]
    if extra:
        fail(f"{d}: stray SVGs not in layers.json (delete them): {extra}")
    newest = max(os.path.getmtime(os.path.join(dp, f)) for f in files)
    ck = os.path.join(dp, "_check.png")
    if not os.path.exists(ck):
        fail(f"{d}: no _check.png -> run check_layers.py")
    elif os.path.getmtime(ck) < newest:
        fail(f"{d}: _check.png is older than the SVGs (stale) -> rerun check_layers.py and look again")
    else:
        ok(f"{d}: files complete, _check.png current")
    drafts[d] = {f: md5(os.path.join(dp, f)) for f in files + [prev, "layers.json"] if os.path.exists(os.path.join(dp, f))}
    fidelity(d, man)

# final
fp = os.path.join(P, "Final")
if os.path.isdir(fp):
    for f in sorted(os.listdir(fp)):
        sp = os.path.join(fp, f)
        if not os.path.isdir(sp):
            fail(f"loose file in Final\\: {f} (each set needs its own Final\\<Name>\\)")
            continue
        if "_old_" in f:
            continue
        print(f"-- Final\\{f}")
        mf = os.path.join(sp, "layers.json")
        if not os.path.exists(mf):
            fail(f"Final\\{f}: no layers.json -> hand-copied? rerun new_project.py --finalize Drafts\\{f}_vN")
            continue
        man = json.load(open(mf, encoding="utf-8"))
        need = [l["file"] for l in man["layers"]] + [f"{man.get('name', f)}_AllColors_preview.svg", "layers.json"]
        miss = [n for n in need if not os.path.exists(os.path.join(sp, n))]
        if miss:
            fail(f"Final\\{f}: missing {miss} -> rerun --finalize")
            continue
        got = {n: md5(os.path.join(sp, n)) for n in need}
        src = [d for d, h in drafts.items() if re.sub(r"_v\d+$", "", d) == f and all(h.get(n) == v for n, v in got.items())]
        if src:
            ok(f"Final\\{f}: complete, matches Drafts\\{src[0]}")
        elif "--draft" in sys.argv and any(re.sub(r"_v\d+$", "", d) == f for d in drafts):
            warn(f"Final\\{f}: from an earlier build. Normal before approval: finalize replaces it and keeps the old one as _old_<timestamp>. Nothing to do or ask")
        else:
            fail(f"Final\\{f}: does not match any Drafts\\{f}_vN -> rerun --finalize from the approved draft")

# project log
pm = os.path.join(P, "PROJECT.md")
if os.path.exists(pm):
    t = open(pm, encoding="utf-8").read()
    for h in ("## Versions", "## Final"):
        if t.count(h) > 1:
            warn(f"PROJECT.md has {t.count(h)} '{h}' sections -> merge into one (rows go under the existing table)")
    v = "\n".join(s.split("\n## ", 1)[0] for s in t.split("## Versions")[1:])
    rows = [r for r in v.splitlines() if r.startswith("|") and not r.startswith("|---") and "Version" not in r]
    (ok if rows else fail)(f"PROJECT.md Versions rows: {len(rows)}" + ("" if rows else " -> add one per build with the exact command"))
else:
    fail("PROJECT.md missing")

print(f"\nAUDIT {'FAIL' if fails else 'PASS'}: {len(fails)} fail, {len(warns)} warn")
sys.exit(1 if fails else 0)
