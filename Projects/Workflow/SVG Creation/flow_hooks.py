"""SVG Creation: workflow-specific hooks for the shared runner
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py)."""
import os, re, subprocess

IMG_EXT = (".png", ".jpg", ".jpeg")


def _src(v):
    return v.get("clean_png") or os.path.join(v["project"], "Images", os.path.basename(v["source"]))


TARGETS = ("cup", "keychain", "holder", "opener", "clicker", "other")
CUP = re.compile(r"\b(cups?|lids?|NewCupProject)\b", re.I)


def not_cup(v): return v.get("target", "") not in ("", "cup")


def infer_target(vs):
    p = (vs["source"] + "|" + vs["project"]).lower()
    for key, t in (("keychain", "keychain"), ("sanitizerholder", "holder"), ("can opener", "opener"), ("clicker", "clicker")):
        if key in p: return t
    return ""


def doc_filter(E, st, ref, text):
    """Target known and not a cup -> the card never shows cup/lid rules (Qwen asked cup questions in a keychain run, 2026-12-10)."""
    if not not_cup(E.V(st)): return text
    if ref.startswith("section:Standard cup"): return ""
    out = []
    for line in text.split("\n"):
        if CUP.search(line):
            ind = re.match(r"\s*(?:[-*]\s+|\d+\.\s+)?", line).group(0)
            line = " ".join(x for x in re.split(r"(?<=[.!?])(?:\*\*)?\s+", line[len(ind):]) if not CUP.search(x))
            if not line: continue
            line = ind + line
        out.append(line)
    return "\n".join(out)


def extra_vars(E, v):
    if "target" not in v: v["target"] = infer_target(v)      # runs started before --target existed
    v["img"] = _src(v)
    v["tool"] = "svg_to_layers.py" if v["source"].lower().endswith(".svg") else "image_to_layers.py"
    v.setdefault("draft", "")


def guard_init(E, vs):
    p = vs["project"]
    if not os.path.isabs(p): return f"--project must be a full path, e.g. G:\\gimp-mcp\\Projects\\<Name> (got {p})"
    if any(s in p.lower().replace("/", "\\") + "\\" for s in ("\\projects\\workflow\\", "\\projects\\workflows\\")):
        return "--project must be outside the workflow folders"
    if not vs["source"].lower().endswith(IMG_EXT + (".svg",)): return "source must be .png/.jpg/.svg: ASK the user"
    vs["target"] = (vs.get("target") or infer_target(vs)).lower()
    if vs["target"] and vs["target"] not in TARGETS: return f"--target must be one of {TARGETS}"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", vs["design"]): return "--design = set name, letters/digits only (e.g. SV, SVRound, OlafLid)"


def transparency(path):
    """(has real alpha, % transparent, opaque bbox w/h ratio) or None for non-raster."""
    if not path.lower().endswith(IMG_EXT) or not os.path.exists(path): return None
    from PIL import Image
    import numpy as np
    im = Image.open(path); w, h = im.size
    if im.mode in ("RGBA", "LA", "P"):
        a = np.asarray(im.convert("RGBA"))[..., 3]
        tp = 100 * (a < 128).mean()
        if tp > 0.5:
            ys, xs = np.nonzero(a >= 128)
            return True, tp, (xs.max() - xs.min() + 1) / (ys.max() - ys.min() + 1), im.mode, (w, h)
    return False, 0.0, w / h, im.mode, (w, h)


def auto_source(E, st):
    v = E.V(st); t = transparency(v["img"])
    print("SOURCE FACTS (auto):")
    print(f"- build source: {v['img']}   tool: {v['tool']}")
    if t is None:
        print("- SVG source: use --drop-bg if it has a full-size background rectangle.\n"); return
    alpha, tp, ratio, mode, (w, h) = t
    print(f"- {w} x {h} px, mode {mode}, transparent {tp:.0f}%")
    print("- " + ("REAL TRANSPARENCY -> --bg alpha (required, always)." if alpha else
                  "no real transparency -> --bg outline (dark outline round subject) or --bg color (no outline). Background left in -> GIMP cleanup (step 3), then step.py var ... clean_png <path>."))
    if not_cup(v):
        print(f"- art width/height ratio {ratio:.2f}. Product = {v['target']} (fixed, never ask). Size: the user's size if given, else --height-mm 70. Never ask the size.\n")
        return
    print(f"- art width/height ratio {ratio:.2f} -> cup preset: " + ("--width-mm 54" if ratio >= 0.75 else "--height-mm 72")
          + " (cup/lid art: never ask size). Not a cup and no size given: --height-mm 70.\n")


def guard_set(E, st, args, user_ok):
    for f in ("--name", "--debug", "--suggest", "--out"):
        if re.search(r"(^|\s)%s(\s|=|$)" % f, args): return f"don't put {f} in --args: step.py adds name, output folder and --debug itself."
    if os.path.basename(E.V(st)["img"]) in args or re.search(r"[A-Za-z]:\\", args):
        return "--args = flags only (no paths): step.py adds the source and the draft folder."
    t = transparency(E.V(st)["img"])
    if t and t[0] and not re.search(r"--bg[ =]alpha", args) and not user_ok:
        return "the source PNG has real transparency: --bg alpha is required (doc rule). Add it, or ASK the user and add --user-ok \"<their words>\"."
    if t and not re.search(r"--(width|height)-mm", args):
        if not_cup(E.V(st)): return "add a size flag: the user's size (--width-mm N or --height-mm N), else --height-mm 70."
        return "add a size flag (--width-mm 54 or --height-mm 72 for cup art; see SOURCE FACTS)."


def guard_var(E, st, name, value):
    if name == "clean_png":
        if not (os.path.isabs(value) and os.path.isfile(value) and value.lower().endswith(".png")):
            return "clean_png must be the full path of the GIMP-cleaned transparent PNG (save it in <project>\\Images\\)."
        if "\\workflow" in value.lower(): return "save the cleaned PNG in <project>\\Images\\, never in a workflow folder."


def _np(E, st, log, *a):
    return E.run_py([os.path.join(E.WF, "new_project.py"), E.V(st)["project"]] + list(a), log)


def describe_setup(E, st):
    v = E.V(st)
    return (f"python -I new_project.py \"{v['project']}\" \"{v['source']}\"  (folders + copy into Images)\n"
            f"  (step.py runs) python -I new_project.py \"{v['project']}\" --next {v['design']}  (-> draft folder, remembered)")


def kind_setup(E, st, log):
    v = E.V(st)
    t1, c1 = _np(E, st, log, v["source"])
    if c1: return t1, [c1]
    t2, c2 = _np(E, st, log, "--next", v["design"])
    d = t2.strip().splitlines()[-1].strip() if t2.strip() else ""
    if c2 or not re.search(r"\\Drafts\\%s_v\d+$" % re.escape(v["design"]), d): return t1 + t2 + "\nERROR no draft path\n", [c1, c2 or 1]
    st["vars"]["draft"] = d
    return t1 + t2 + f"\nDRAFT {d}\n", [0, 0]


def describe_suggest(E, st):
    v = E.V(st); t = transparency(v["img"])
    return f"python -I {v['tool']} \"{v['img']}\" --suggest" + (" --bg alpha" if t and t[0] else "")


def kind_suggest(E, st, log):
    v = E.V(st); t = transparency(v["img"])
    txt, c = E.run_py([os.path.join(E.WF, v["tool"]), v["img"], "--suggest"] + (["--bg", "alpha"] if t and t[0] else []), log)
    return txt, [c]


def _build_argv(E, st):
    v = E.V(st)
    a = [os.path.join(E.WF, v["tool"]), v["img"], v["draft"], "--name", v["design"]] + E.expand(["{args}"], st)
    if v["tool"] == "image_to_layers.py": a += ["--debug", os.path.join(v["draft"], "_labels.png")]
    return a


def describe_build(E, st):
    v = E.V(st)
    return ("python -I " + subprocess.list2cmdline(_build_argv(E, st)) +
            f"\n  (step.py runs) python -I check_layers.py \"{v['draft']}\"")


def kind_build(E, st, log):
    v = E.V(st)
    if not v["draft"]: return "ERROR no draft folder: back to setup", [1]
    if not v["args"]: return "ERROR no build args: step.py set ... --args first", [1]
    argv = _build_argv(E, st)
    t1, c1 = E.run_py(argv, log)
    if c1: return t1, [c1]
    t2, c2 = E.run_py([os.path.join(E.WF, "check_layers.py"), v["draft"]], log)
    st["vars"]["last_cmd"] = (f"cd \"{E.WF}\"; python -I " + subprocess.list2cmdline([os.path.basename(argv[0])] + argv[1:])
                              + f" then: python -I check_layers.py \"{v['draft']}\"")
    return t1 + t2, [c1, c2]
