"""SVG Cup Append: workflow-specific hooks for the shared runner
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py)."""
import glob, json, os, re, shutil

BASE = r"G:\Blender\blender-mcp\Projects\NewCupProject\Final\Cooler Cup Base - Final.3mf"
CUP_OBJ = "3D/Objects/object_21.model"


def layers(d):
    return json.load(open(os.path.join(d, "layers.json"), encoding="utf-8"))


def extra_vars(E, v):
    v["base"] = BASE
    v["draft"] = os.path.join(v["root"], v["design"])
    v["final"] = os.path.join(v["draft"], f"{v['design']} Cooler Cup - Final.3mf")
    v["work"] = os.path.join(v["draft"], "work")
    v["cup_out"] = os.path.join(v["work"], "Work", "cup_only.3mf") if v.get("lid") else v["final"]
    v["lidwork"] = os.path.join(v["work"], "Lid")


def guard_init(E, vs):
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ]*", vs["design"]): return "--design = the cup name, letters/digits/spaces (e.g. Texans)"
    if not os.path.exists(os.path.join(vs["layers"], "layers.json")):
        return f"{vs['layers']} has no layers.json: not a layer set. ASK the user (make one with SVG Creation first)."
    if not os.path.exists(BASE): return f"cup base missing: {BASE}. ASK the user."


BAD_ARGS = ("--target", "--work", "--dry-run", "--force", "--blender", "--object", "--lid-")


def guard_set(E, st, args, user_ok):
    for f in BAD_ARGS:
        if f in args: return f"don't put {f}* in --args: step.py adds target/work/dry-run itself; lid flags = step.py var ... lid_args; --force never."
    cols = [l["color"] for l in layers(st["vars"]["layers"])["layers"]]
    m = re.search(r"--outline\s+(\S+)", args)
    if m and m.group(1) not in cols: return f"--outline {m.group(1)} is not a layer color {cols}"


def guard_var(E, st, name, value):
    if name == "lid":
        if not os.path.exists(os.path.join(value, "layers.json")): return f"lid = the lid layer set folder (has layers.json), got {value!r}"
    if name == "lid_args":
        if not re.search(r"--lid-place\s+(best|below|miss|gap|through)\b", value):
            return 'lid_args needs --lid-place below|miss|gap|through (+ --lid-rotate DEG), copied from a "lid options" row'
        for f in ("--target", "--work", "--dry-run", "--force"):
            if f in value: return f"no {f} in lid_args: step.py adds it"
    if name == "redo" and value != "yes": return "redo = yes (only after the user OKs moving the old files to old\\vN)"


def check_png(d):
    """_check.png of a layer set; a Final set has none, so use the draft whose SVGs are identical (its source)."""
    p = os.path.join(d, "_check.png")
    if os.path.exists(p): return p
    svgs = {os.path.basename(f): open(f, "rb").read() for f in glob.glob(os.path.join(d, "*.svg"))}
    drafts = os.path.join(os.path.dirname(os.path.dirname(d)), "Drafts")
    for c in sorted(glob.glob(os.path.join(drafts, "*", "_check.png")), key=os.path.getmtime, reverse=True):
        cd = os.path.dirname(c)
        if svgs and all(os.path.exists(os.path.join(cd, n)) and open(os.path.join(cd, n), "rb").read() == b for n, b in svgs.items()):
            return c
    return ""


def auto_layers(E, st):
    v = E.V(st); m = layers(v["layers"])
    print("LAYER SET (auto):")
    print(f"- name {m['name']}, size {m.get('size_mm')} mm, source {m.get('source')}")
    for l in m["layers"]: print(f"- {l['color']} {l.get('hex')}  ({l['file']})")
    cols = [l["color"] for l in m["layers"]]
    print(f"- default outline (cup_append picks it): {next((c for c in ('Black', 'White') if c in cols), 'NONE: pick one, ASK if unclear')}")
    print(f"- look at: {check_png(v['layers']) or '(no _check.png found: look at the source image ' + str(m.get('source')) + ')'}")
    if v.get("lid"): print(f"- lid set: {v['lid']}  look at: {check_png(v['lid']) or '(no _check.png found)'}")
    old = [p for p in (v["final"], v["work"]) if os.path.exists(p)]
    if old: print(f"- !!! {v['draft']} already has {', '.join(os.path.basename(p) for p in old)}: the prep step moves them to old\\vN (needs the user's OK)")
    print()


def _seq(E, log, cmds, dry=False):
    txt, codes = "", []
    for a in cmds:
        t, c = E.run_py(a, log)
        if dry and c == 1 and "dry run: previews in" in t: c = 0      # cup_append --dry-run always exits 1
        txt += t; codes.append(c)
        if c: break
    return txt, codes


def _ca(E, v, *extra):
    return [os.path.join(E.WF, "cup_append.py")] + list(extra)


# ---------- prep ----------
def describe_prep(E, st):
    return "checks the cup base; if the Drafts folder already has a Final / work\\ / cup 3MFs, moves them to old\\vN (only with step.py var ... redo yes)"


def kind_prep(E, st, log):
    v = E.V(st); d = v["draft"]
    old = [p for p in glob.glob(os.path.join(d, "*.3mf"))] + ([v["work"]] if os.path.isdir(v["work"]) else [])
    if old and v.get("redo") != "yes":
        return ("ERROR old run in " + d + ": " + ", ".join(os.path.basename(p) for p in old) +
                "\nASK the user: move them to old\\vN (nothing deleted)? Yes -> python -I step.py var \"" + v["out"] + "\" redo yes, then run again."), [1]
    txt = ""
    if old:
        n = 1
        while os.path.exists(os.path.join(d, "old", f"v{n}")): n += 1
        dst = os.path.join(d, "old", f"v{n}"); os.makedirs(dst)
        for p in old: shutil.move(p, os.path.join(dst, os.path.basename(p))); txt += f"MOVED {os.path.basename(p)} -> old\\v{n}\n"
    os.makedirs(d, exist_ok=True)
    return txt + f"PREP OK {d} (base {os.path.basename(BASE)}{', lid set ' + v['lid'] if v.get('lid') else ', cup only'})\n", [0]


# ---------- cup ----------
def describe_cup_dry(E, st):
    v = E.V(st); return f"python -I cup_append.py \"{v['layers']}\" <base> \"{v['cup_out']}\" --work \"{v['work']}\" --dry-run {v['args']}"


def kind_cup_dry(E, st, log):
    v = E.V(st)
    return _seq(E, log, [_ca(E, v, v["layers"], BASE, v["cup_out"], "--work", v["work"], "--dry-run") + E.expand(["{args}"], st)], dry=True)


def describe_cup_write(E, st):
    v = E.V(st); return f"python -I cup_append.py \"{v['layers']}\" <base> \"{v['cup_out']}\" --work \"{v['work']}\" {v['args']}"


def kind_cup_write(E, st, log):
    v = E.V(st)
    if os.path.exists(v["cup_out"]): return f"ERROR {v['cup_out']} exists: back to prep (redo)", [1]
    return _seq(E, log, [_ca(E, v, v["layers"], BASE, v["cup_out"], "--work", v["work"]) + E.expand(["{args}"], st)])


# ---------- lid ----------
def _lid(E, st, dry, la):
    v = E.V(st)
    if not os.path.exists(v["cup_out"]): return None, f"ERROR no {v['cup_out']}: the cup run must write it first"
    return v, _ca(E, v, v["lid"], v["cup_out"], v["final"], "--target", "lid", "--work", v["lidwork"]) + \
        (["--dry-run"] if dry else []) + (__import__("shlex").split(la) if la else [])


def describe_lid_best(E, st):
    v = E.V(st); return f"python -I cup_append.py \"{v.get('lid')}\" cup_only.3mf <Final> --target lid --work \"{v['lidwork']}\" --dry-run  (--lid-place best, ~80 s)"


def kind_lid_best(E, st, log):
    v, a = _lid(E, st, True, "")
    return (a, [1]) if v is None else _seq(E, log, [a], dry=True)


def describe_lid_dry(E, st):
    v = E.V(st); return f"same, with {v.get('lid_args')} --dry-run"


def kind_lid_dry(E, st, log):
    v, a = _lid(E, st, True, E.V(st)["lid_args"])
    return (a, [1]) if v is None else _seq(E, log, [a], dry=True)


def describe_lid_write(E, st):
    v = E.V(st); return f"same, with {v.get('lid_args')} (writes {v['final']})"


def kind_lid_write(E, st, log):
    v, a = _lid(E, st, False, E.V(st)["lid_args"])
    if v and os.path.exists(v["final"]): return f"ERROR {v['final']} exists: back to prep (redo)", [1]
    return (a, [1]) if v is None else _seq(E, log, [a])


# ---------- gates ----------
def describe_gates(E, st):
    return "validate_3mf.py on base" + (", cup_only.3mf" if E.V(st).get("lid") else "") + " and the Final; cup object_21 triangles must grow (and match cup_only); one STL per color"


def _tris(txt):
    m = re.search(r"^%s object=\d+: triangles=(\d+)" % re.escape(CUP_OBJ), txt, re.M)
    return int(m.group(1)) if m else None


def kind_gates(E, st, log):
    v = E.V(st); val = os.path.join(E.WF, "validate_3mf.py"); txt, codes, t = "", [], {}
    files = [("base", BASE)] + ([("cup_only", v["cup_out"])] if v.get("lid") else []) + [("final", v["final"])]
    for k, f in files:
        if not os.path.exists(f): return txt + f"ERROR missing {f}", codes + [1]
        o, c = E.run_py([val, f], log); txt += f"--- {k}: {f}\n{o}"; codes.append(c); t[k] = _tris(o)
    ok = t["final"] and t["base"] and t["final"] > t["base"] and (not v.get("lid") or t["cup_only"] == t["final"])
    txt += f"CUP TRIS base {t['base']} -> " + (f"cup_only {t.get('cup_only')} -> " if v.get("lid") else "") + f"final {t['final']}: {'PASS' if ok else 'FAIL (cup art lost: redo the lid run from cup_only.3mf)'}\n"
    miss = [f"{c}" for c in (l["color"] for l in layers(v["layers"])["layers"])
            if not glob.glob(os.path.join(v["work"], "STL", f"* - {c}.stl"))]
    if v.get("lid"):
        miss += [f"Lid {c}" for c in (l["color"] for l in layers(v["lid"])["layers"])
                 if not glob.glob(os.path.join(v["lidwork"], "STL", f"* Lid - {c}.stl"))]
    txt += f"STL {'PASS' if not miss else 'FAIL missing ' + ', '.join(miss)}\n"
    return txt, codes + ([0] if ok and not miss else [1])
