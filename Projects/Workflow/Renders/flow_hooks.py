"""Renders (standalone): workflow-specific hooks for the shared runner
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py)."""
import json, os, re, subprocess

THEMES = ("basketball", "football", "christmas", "tabletop", "desk", "seuss")


def extra_vars(E, v):
    v.setdefault("blend", ""); v.setdefault("theme", "")
    v["spec"] = v.get("spec_file") or os.path.join(v["out"], "spec.json")
    v["mode"] = "blend (run_blend.py)" if v["blend"] else "cup (run_renders.py)"


def guard_init(E, vs):
    o = vs["output"]
    if not os.path.isabs(o): return f"--output must be an absolute path (got {o}); convention G:\\gimp-mcp\\Projects\\Cup\\Ad Images\\<Name>"
    if "\\projects\\workflow" in o.lower().replace("/", "\\"): return "--output must be outside the workflow folders"
    if not vs["source"].lower().endswith(".3mf"): return "the source must be the .3mf to render"


def guard_var(E, st, name, value):
    if name == "theme" and value not in THEMES: return f"theme must be one of {THEMES} (Backgrounds table)"
    if name == "blend" and not (os.path.isabs(value) and os.path.isfile(value) and value.lower().endswith(".blend")):
        return "blend = full path of the assembled .blend"
    if name == "spec_file":
        if not (os.path.isabs(value) and value.lower().endswith(".json")): return "spec_file = full path of a .json"
        if os.path.dirname(os.path.abspath(value)).lower() != st["vars"]["out"].lower(): return "the spec lives in the output folder"


def auto_source(E, st):
    v = E.V(st); s = os.path.basename(v["source"])
    print("SOURCE FACTS (auto):")
    print(f"- 3MF: {s}")
    if "painted" not in s.lower() and "cup" in (s + v["out"]).lower():
        print("- !!! cup render but the 3MF is not a '- Painted.3mf': render the Painted one unless the user named this file (ASK).")
    if os.path.exists(v["spec"]):
        print(f"- spec exists: {v['spec']} -> made for an earlier 3MF? never overwrite it: write a new spec_<x>.json and step.py var ... spec_file <path>")
    print()


def kind_spec(E, st, log):
    v = E.V(st); p = v["spec"]
    if not v["theme"]: return "ERROR no theme: back to the theme step", [1]
    if os.path.exists(p):
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception as e: return f"ERROR {p} is not valid JSON: {e}", [1]
        if d.get("theme") != v["theme"]:
            return (f"ERROR {os.path.basename(p)} has theme {d.get('theme')!r}, user chose {v['theme']!r}. Edit the spec's theme "
                    "(it is in the output folder) or write a new spec_<x>.json + step.py var ... spec_file, then run again"), [1]
        return f"SPEC OK {p} (kept): " + json.dumps(d)[:300], [0]
    json.dump({"theme": v["theme"]}, open(p, "w", encoding="utf-8"), indent=1)
    return f"SPEC OK {p} (written): " + json.dumps({"theme": v["theme"]}), [0]


def describe_spec(E, st):
    v = E.V(st); return f"writes {v['spec']} with {{\"theme\": \"{v['theme']}\"}} if missing, else checks its theme"


def _argv(E, v, test):
    if v["blend"]: a = [os.path.join(E.WF, "run_blend.py"), v["blend"], v["source"], v["out"], "--spec", v["spec"]]
    else: a = [os.path.join(E.WF, "run_renders.py"), v["source"], v["out"], "--spec", v["spec"]]
    return a + (["--test"] if test else [])


def _chk(E, *a): return [os.path.join(E.RUNNER, "img_check.py")] + list(a)


def _run(E, st, log, steps):
    txt, codes = "", []
    for argv in steps:
        t, c = E.run_py(argv, log); txt += t; codes.append(c)
        if c: break
    return txt, codes


def describe_render_test(E, st):
    v = E.V(st)
    return ("python -I " + subprocess.list2cmdline(_argv(E, v, True)) +
            f"\n  (step.py runs) img_check.py \"{v['out']}\\Renders\\test\" (blank/flat gate)")


def kind_render_test(E, st, log):
    v = E.V(st)
    return _run(E, st, log, [_argv(E, v, True), _chk(E, os.path.join(v["out"], "Renders", "test"))])


def describe_render_final(E, st):
    v = E.V(st)
    return ("python -I " + subprocess.list2cmdline(_argv(E, v, False)) + "   (3-6 min)"
            f"\n  (step.py runs) img_check.py on Drafts\\*_logo.png + Renders\\layers\\*_fg.png --fg (blank / product-missing gate)")


def kind_render_final(E, st, log):
    v = E.V(st)
    return _run(E, st, log, [_argv(E, v, False),
                             _chk(E, os.path.join(v["out"], "Drafts"), "--glob", "*_logo.png", "--max-age-min", "60"),
                             _chk(E, os.path.join(v["out"], "Renders", "layers"), "--glob", "*_fg.png", "--fg", "--max-age-min", "60")])
