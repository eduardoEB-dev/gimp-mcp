"""Cup Pipeline: a thin chain over the cup workflows' own step runners
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py).
Each workflow = 2 steps here: start (step.py init its sub-run + vars + facts) and wait (the agent drives the sub-run to
ALL STEPS DONE, then this checks the sub-run state + the outputs). The pipeline state replaces PIPELINE.md."""
import glob, json, os, re

WFG = r"G:\gimp-mcp\Projects\Workflow"
WFB = r"G:\Blender\blender-mcp\Projects\Workflows"
SUB = {"svg": os.path.join(WFG, "SVG Creation"), "append": os.path.join(WFG, "SVG Cup Append"),
       "paint": os.path.join(WFG, "SVG Cup Paint"), "opt": os.path.join(WFB, "3MF_Print_Optimize"),
       "render": os.path.join(WFG, "Renders"), "release": os.path.join(WFG, "3MF_Release"),
       "repair": os.path.join(WFG, "SVG Cup Repair")}
DRAFTS = r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts"
NEED = ["cup_art", "lid_art", "lid_rule", "colors", "printers", "title", "group", "background"]
PRINTERS = ("X2D", "A1mini")


def is_set(p): return bool(p) and os.path.isfile(os.path.join(p, "layers.json"))


def set_colors(d):
    return [l["color"] for l in json.load(open(os.path.join(d, "layers.json"), encoding="utf-8"))["layers"]]


def extra_vars(E, v):
    n = v["design"]; p = v["project"]
    v["mode"] = v.get("mode") or "autopilot"; v["body"] = v.get("body") or "#FFFFFF"
    v["lid"] = "" if (v.get("lid_art") or "none").lower() == "none" else "yes"
    # each art = an image (SVG Creation makes the layer set) or a finished layer set folder (SVG Creation skipped)
    v["cup_set"] = v["cup_art"] if is_set(v.get("cup_art")) else os.path.join(p, "Final", n)
    v["lid_set"] = v["lid_art"] if is_set(v.get("lid_art")) else os.path.join(p, "Final", n + "Lid")
    if not v.get("group"):                                   # default from the project path (Projects\Teams\..)
        v["group"] = next((g for g in ("Teams", "Characters") if f"\\{g.lower()}\\" in p.lower() + "\\"), "")
    if not v.get("colors") and is_set(v.get("cup_art")) and (not v["lid"] or is_set(v.get("lid_art"))):
        cs = set_colors(v["cup_art"]) + (set_colors(v["lid_art"]) if v["lid"] else [])
        v["colors"] = ", ".join(dict.fromkeys(cs))           # finished layer sets carry their colors
    v["drafts"] = os.path.join(DRAFTS, n); v["final"] = os.path.join(v["drafts"], f"{n} Cooler Cup - Final.3mf")
    v["render_out"] = rf"G:\gimp-mcp\Projects\Cup\Ad Images\{n}"
    v["pipe_step"] = os.path.join(E.WF, "step.py")


def guard_init(E, vs):
    if not os.path.isdir(vs["project"]): return "input = the project folder (e.g. G:\\gimp-mcp\\Projects\\Teams\\Texans)"
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", vs["design"]): return "--design = the cup name, letters/digits only (e.g. Texans)"
    if r"\workflow" in vs["project"].lower(): return "project must not be inside a workflow folder"


def guard_var(E, st, name, value):
    if name in ("cup_art", "lid_art") and not (value.lower() == "none" and name == "lid_art") and not os.path.isfile(value) and not is_set(value):
        return f"{name} = full path of the image, or a finished layer set folder (has layers.json)" + (", or none" if name == "lid_art" else "")
    if name == "printers":
        bad = [p for p in value.split(",") if p not in PRINTERS]
        if bad or not value: return "printers = X2D | A1mini | X2D,A1mini"
    if name == "group" and value not in ("Teams", "Characters"): return "group = Teams | Characters"
    if name == "title":
        l = value.lower()
        if "grinch" in l or "coozie" in l or "cooler cup" not in l: return "title: generic, ends in 'Cooler Cup', never Grinch/Coozie"
    if name == "body" and not re.fullmatch(r"#[0-9A-Fa-f]{6}", value): return "body = hex (only if the user's own message named a body color)"
    if name == "mode" and value not in ("autopilot", "guided"): return "mode = autopilot | guided (guided only if the user asks)"


def auto_inputs(E, st):
    v = E.V(st); print("PIPELINE INPUTS (auto):")
    for k in NEED + ["body", "mode"]: print(f"- {k}: {v.get(k) or '(MISSING: ask)'}")
    for k in ("cup_art", "lid_art"):
        if is_set(v.get(k)): print(f"  ({k} is a finished layer set: SVG Creation skipped for it; colors from its layers.json)")
    print(f"- derived: cup set {v['cup_set']}, lid set {v['lid_set'] if v['lid'] else '(no lid)'}, drafts {v['drafts']}, render out {v['render_out']}\n")


def guard_approve(E, st, step, rest):
    if step["id"] == "inputs":
        vv = E.V(st); miss = [k for k in NEED if not vv.get(k)]
        if miss: return f"set these first (step.py var): {miss}"


# ---------- sub-runs ----------
def _sub_cmd(key, *a): return [os.path.join(SUB[key], "step.py")] + list(a)


def _facts(v, key):
    f = []
    if v["mode"] == "autopilot":
        f.append("CUP PIPELINE autopilot: the ONLY user stops are (1) add filaments, (2) Painted approval + custom colors, (3) a real blocker "
                 "(2 failed tries, or a choice the docs + pipeline inputs can't answer). Every other ASK card: decide yourself per "
                 "G:\\gimp-mcp\\Projects\\Workflow\\Cup Pipeline\\Cup_Pipeline_Workflow.md -> Autopilot table, then approve with --said \"autopilot: <what + why>\".")
    else:
        f.append("CUP PIPELINE guided: every ASK card is a real stop for the user.")
    f.append(f"CUP PIPELINE: when this run says ALL STEPS DONE, go back: python -I \"{v['pipe_step']}\" run \"{v['out']}\"")
    if key == "svg":
        f.append(f"CUP PIPELINE inputs: palette = {v['colors']} (user). Size never asked: standard cup preset (54 x 72 box). Always clean the background.")
    if key == "append" and v["lid"]:
        f.append(f"CUP PIPELINE Lid hole rule: {v['lid_rule']}")
    return f


def _start(E, st, log, key, inits):
    """inits: list of (tag, init argv, {var: value})"""
    v = E.V(st); txt, codes = "", []; subs = st.setdefault("subs", {}); subs[key] = []
    for tag, argv, vars_ in inits:
        t, c = E.run_py(_sub_cmd(key, "init") + argv, log)
        m = re.search(r"^initialised (.+?) at step", t, re.M) or re.search(r"^STEP ERROR: (.+?) already has a step run", t, re.M)
        if not m: return txt + t[-1500:] + f"\nERROR {key} {tag}: sub-run not started (see above)\n", codes + [1]
        out = m.group(1).strip(); subs[key].append(out)
        for k, val in vars_.items():
            t2, c2 = E.run_py(_sub_cmd(key, "var", out, k, val), log)
            if c2: return txt + t2 + f"\nERROR {key} {tag}: var {k} refused\n", codes + [1]
        for f in _facts(v, key): E.run_py(_sub_cmd(key, "fact", out, f), log)
        txt += f"SUB STARTED {key} {tag}: {out}\n"; codes.append(0)
    return txt, codes


def _done(key, out):
    stp = os.path.join(out, "Work", "step_state.json")
    if not os.path.exists(stp): return False, "no state"
    s = json.load(open(stp, encoding="utf-8")); n = len(json.load(open(os.path.join(SUB[key], "steps.json"), encoding="utf-8"))["steps"])
    return s["i"] >= n, f"step {s['i'] + 1}/{n}", s


def _wait(E, st, key):
    outs = st.get("subs", {}).get(key)
    if outs == [] and key == "svg": return "SVG Creation skipped (layer sets given)\n", []
    if not outs: return "ERROR sub-run not started: python -I step.py back .. to its start step", [1]
    pend = []
    for o in outs:
        r = _done(key, o)
        if not r[0]: pend.append(f"- {o}  ({r[1]}): python -I \"{os.path.join(SUB[key], 'step.py')}\" next \"{o}\"")
    if pend:
        return ("NOT DONE YET (no try counted). Drive each sub-run to ALL STEPS DONE, then run this again:\n" + "\n".join(pend)), None
    return "".join(f"SUB DONE {key}: {o}\n" for o in outs), []


def _sub_vars(st, key, i=0):
    o = st.get("subs", {}).get(key, [None])[i]
    return json.load(open(os.path.join(o, "Work", "step_state.json"), encoding="utf-8"))["vars"] if o else {}


def describe_start(E, st):
    k = E.STEPS[st["i"]]["sub"]; return f"step.py init the {os.path.basename(SUB[k])} sub-run(s) + its vars + pipeline facts"


def describe_wait(E, st):
    k = E.STEPS[st["i"]]["sub"]; outs = st.get("subs", {}).get(k) or ["(start first)"]
    return "checks the sub-run(s) are ALL STEPS DONE + the outputs:\n  " + "\n  ".join(f"drive: python -I \"{os.path.join(SUB[k], 'step.py')}\" next \"{o}\"" for o in outs)


def kind_start(E, st, log):
    v = E.V(st); k = E.STEPS[st["i"]]["sub"]
    if k == "svg":
        ini = [] if is_set(v["cup_art"]) else [("cup", [v["cup_art"], "--design", v["design"], "--project", v["project"], "--target", "cup"], {})]
        if v["lid"] and not is_set(v["lid_art"]):
            ini.append(("lid", [v["lid_art"], "--design", v["design"] + "Lid", "--project", v["project"], "--target", "cup"], {}))
        if not ini:
            st.setdefault("subs", {})["svg"] = []
            return f"SVG SKIPPED: layer sets given (cup {v['cup_set']}" + (f", lid {v['lid_set']}" if v["lid"] else "") + ")\n", [0]
    elif k == "append":
        ini = [("cup", [v["cup_set"], "--design", v["design"]], {"lid": v["lid_set"]} if v["lid"] else {})]
    elif k == "paint":
        ini = [("paint", [v["final"], "--design", v["design"]], {"body": v["body"]} if v["body"].upper() != "#FFFFFF" else {})]
    elif k == "opt":
        ini = [("painted", [painted(st, v), "--design", v["design"], "--printers", v["printers"]], {}),
               ("snapin", [snap(st, v), "--design", v["design"], "--printers", v["printers"]], {})]
    elif k == "render":
        ini = [("render", [painted(st, v), "--design", v["design"], "--output", v["render_out"]], {"theme": v["background"]})]
    elif k == "release":
        ini = [("release", [v["drafts"], "--design", v["design"]],
                {"group": v["group"], "title": v["title"], "renders": os.path.join(v["render_out"], "Drafts"),
                 "hero": hero(v) or "hero_cup_logo.png", "html_dir": os.path.join(v["project"], "Release")})]
    else:
        return f"ERROR unknown sub {k}", [1]
    return _start(E, st, log, k, ini)


def painted(st, v):
    return _sub_vars(st, "paint").get("painted") or os.path.join(v["drafts"], f"{v['design']} Cooler Cup - Final - Painted.3mf")


def snap(st, v): return os.path.join(v["drafts"], f"{v['design']} Cooler Cup - Snap-In Logo.3mf")


def hero(v):
    for h in ("pair_hero_logo.png", "hero_cup_logo.png"):
        if os.path.exists(os.path.join(v["render_out"], "Drafts", h)): return h
    return ""


def kind_wait(E, st, log):
    v = E.V(st); k = E.STEPS[st["i"]]["sub"]; txt, codes = _wait(E, st, k)
    if codes is None or codes: return txt, codes
    ok = True
    def chk(cond, line):
        nonlocal txt, ok
        txt += ("OUT OK " if cond else "OUT MISSING ") + line + "\n"; ok = ok and cond
    if k == "svg":
        cols = {c.strip().lower() for c in v["colors"].split(",")}
        for tag, d in [("cup", v["cup_set"])] + ([("lid", v["lid_set"])] if v["lid"] else []):
            lj = os.path.join(d, "layers.json"); chk(os.path.exists(lj), f"{tag} layer set {lj}")
            if os.path.exists(lj):
                lc = [l["color"] for l in json.load(open(lj, encoding="utf-8"))["layers"]]
                extra = [c for c in lc if c.lower() not in cols]
                txt += f"{tag} colors {lc}" + (f"  NOTE not in the user's Colors: {extra} (check names; ASK if a color is wrong)" if extra else "") + "\n"
    elif k == "append": chk(os.path.exists(v["final"]), f"Final {v['final']}")
    elif k == "paint":
        chk(os.path.exists(painted(st, v)), f"Painted {painted(st, v)}"); chk(os.path.exists(snap(st, v)), f"Snap-In {snap(st, v)}")
    elif k == "opt":
        fs = sorted(glob.glob(os.path.join(v["drafts"], "*_optimized.3mf")))
        for f in fs: txt += f"OPTIMIZED {f}\n"
        chk(len(fs) >= 2, f"{len(fs)} optimized files (expected 2 x {v['printers']}, fewer only for 'X2D only (5+ colours)' skips)")
    elif k == "render":
        chk(bool(hero(v)), f"hero in {v['render_out']}\\Drafts ({hero(v) or 'none'})")
    elif k == "release":
        rel = os.path.join(r"G:\Blender\blender-mcp\Projects\NewCupProject\Final", v["group"], v["design"])
        for f in sorted(glob.glob(os.path.join(rel, "*.3mf"))): txt += f"RELEASED {f}\n"
        chk(bool(glob.glob(os.path.join(rel, "*.3mf"))), f"release folder {rel}")
    txt += "WAIT PASS\n" if ok else "ERROR outputs missing\n"
    return txt, [0 if ok else 1]
