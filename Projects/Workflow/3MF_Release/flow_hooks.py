"""3MF Release: workflow-specific hooks for the shared runner
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py).
One step run = one product: every optimized 3MF in the input folder (each printer, + the snap-in set), same title + renders."""
import glob, os, re

FINAL = r"G:\Blender\blender-mcp\Projects\NewCupProject\Final"
OPT = r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\check_3mf.py"
PNAMES = (("a1mini", "A1 mini"), ("a1 mini", "A1 mini"), ("x2d", "X2D"), ("p1s", "P1S"), ("p2s", "P2S"), ("a1", "A1"))
HERO_PREF = ("pair_hero_logo.png", "hero_cup_logo.png", "hero_logo.png")


def printer_of(f):
    n = os.path.basename(f).lower()
    for k, p in PNAMES:
        if re.search(r"(^|[\s_\-])%s([\s_\-.]|$)" % re.escape(k), n): return p
    return None


def is_snap(f): return "snap-in" in os.path.basename(f).lower()


def extra_vars(E, v):
    d = v["src"]
    v["cands"] = sorted(glob.glob(os.path.join(d, "*_optimized.3mf")))
    v["file_list"] = [f for f in (v.get("files") or "").split(";") if f] or v["cands"]
    v["cup"] = "yes" if any("cooler cup" in os.path.basename(f).lower() for f in v["file_list"]) else ""
    v["rel_dir"] = os.path.join(FINAL, v.get("group") or "<group?>", v["design"]) if v["cup"] else os.path.join(d, "Release")
    v["html_dir"] = v.get("html_dir") or os.path.join(d, "Release")
    short = re.sub(r"[^a-z0-9]+", "_", (v.get("title") or "").lower()).strip("_") or "description"
    v["html"] = os.path.join(v["html_dir"], short + ".html")
    v["html_snap"] = os.path.join(v["html_dir"], short + "_snapin.html")
    v["has_snap"] = "yes" if any(is_snap(f) for f in v["file_list"]) else ""


def guard_init(E, vs):
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ]*", vs["design"]): return "--design = the product's folder name (team/character), letters/digits/spaces"
    if not os.path.isdir(vs["src"]): return "input = the folder holding the optimized 3MFs (cups: NewCupProject\\Drafts\\<Name>)"


def guard_var(E, st, name, value):
    if name == "files":
        bad = [f for f in value.split(";") if f and not (os.path.isfile(f) and f.lower().endswith(".3mf"))]
        if bad: return f"files = full 3MF paths joined with ';' (missing: {bad})"
        nop = [f for f in value.split(";") if f and not printer_of(f)]
        if nop: return f"can't tell the printer from the file name: {nop}. ASK the user."
    if name == "renders" and not glob.glob(os.path.join(value, "*_logo.png")): return "renders = the render output's Drafts folder (has *_logo.png)"
    if name == "hero":
        r = st["vars"].get("renders")
        if not r: return "set renders first"
        if not os.path.isfile(os.path.join(r, value)): return f"hero = a file name in {r} (e.g. hero_cup_logo.png)"
        if "stale" in value.lower(): return "never a stale render"
    if name == "group" and value not in ("Teams", "Characters"): return "group = Teams | Characters"
    if name == "title":
        l = value.lower()
        if "grinch" in l or "coozie" in l: return "title: generic, never 'Grinch' / 'Coozie'"
        if E.V(st)["cup"] and "cooler cup" not in l: return "cup title must contain 'Cooler Cup' (e.g. 'Horn Texas Football Team Cooler Cup')"
        if re.search(r"(x2d|a1 ?mini|snap-in)", l): return "title without printer / snap-in: step.py adds those"
    if name == "html_dir" and not os.path.isabs(value): return "html_dir = absolute folder (project\\Release)"


def images(v):
    r = v.get("renders"); h = v.get("hero")
    if not r: return []
    others = sorted(f for f in glob.glob(os.path.join(r, "*_logo.png")) if os.path.basename(f) != h)
    return [os.path.join(r, h)] + others if h else others


def auto_inputs(E, st):
    v = E.V(st)
    print("3MFs TO RELEASE (auto; default = every *_optimized.3mf in the input folder):")
    for f in v["file_list"]: print(f"- {os.path.basename(f)}  -> printer {printer_of(f) or '??? (ASK)'}{'  [snap-in]' if is_snap(f) else ''}")
    if not v["file_list"]: print("- (none: run 3MF Print Optimize first, or step.py var .. files \"<a.3mf>;<b.3mf>\")")
    print(f"- cup release: {'yes -> ' + v['rel_dir'] if v['cup'] else 'no -> ' + v['rel_dir']}")
    hs = [f for f in glob.glob(os.path.join(v.get("renders") or "", "*_logo.png"))] if v.get("renders") else []
    print(f"- renders: {v.get('renders') or '(not set)'} ({len(hs)} *_logo.png); hero: {v.get('hero') or '(not set)'}")
    print()


def guard_approve(E, st, step, rest):
    v = E.V(st)
    if step["id"] == "title":
        if not v.get("renders") or not v.get("hero"): return "set renders + hero first (step.py var .. renders / hero)"
        if v["cup"] and not v.get("group"): return "cup: set group first (step.py var .. group Teams|Characters)"
        if not v["file_list"]: return "no 3MFs to release"


# ---------- release ----------
def dst_of(v, f):
    return os.path.join(v["rel_dir"], f"{v['title']}{' - Snap-In Logo' if is_snap(f) else ''} {printer_of(f)}.3mf")


def describe_release(E, st):
    v = E.V(st)
    return "\n  ".join(f"clean_3mf.py \"{os.path.basename(f)}\" -> \"{dst_of(v, f)}\" + check_3mf.py" for f in v["file_list"]) + \
        f"\n  renders ({len(images(v))}, hero first): {', '.join(os.path.basename(i) for i in images(v))}"


def kind_release(E, st, log):
    v = E.V(st); imgs = images(v); txt, codes = "", []
    if not v.get("title") or not imgs: return "ERROR title / renders / hero missing: back title", [1]
    for f in v["file_list"]:
        h = v["html_snap"] if is_snap(f) else v["html"]
        if not os.path.exists(h): return f"ERROR description not written: {h}", [1]
        if not printer_of(f): return f"ERROR can't tell the printer of {f}: ASK the user", [1]
        if os.path.exists(dst_of(v, f)): return f"ERROR {dst_of(v, f)} exists (never overwrite): ASK the user", [1]
    os.makedirs(v["rel_dir"], exist_ok=True)
    for f in v["file_list"]:
        d = dst_of(v, f); t = v["title"] + (" - Snap-In Logo" if is_snap(f) else "")
        for a in ([os.path.join(E.WF, "clean_3mf.py"), f, d, t, v["html_snap"] if is_snap(f) else v["html"]] + imgs, [OPT, d]):
            o, c = E.run_py(a, log); txt += o; codes.append(c)
            if c: return txt, codes
        txt += f"RELEASED {d}\n"
    n = len(v["file_list"]); ok = len(re.findall(r"^DISCREPANCIES: none", txt, re.M))
    txt += f"RELEASE {'OK' if ok == n else 'CHECK'}: {ok}/{n} files DISCREPANCIES none, {len(imgs)} pictures\n"
    st["vars"]["npics"] = str(len(imgs))
    return txt, codes


def describe_audit(E, st):
    v = E.V(st); return f"release_audit.py \"{v['rel_dir']}\" --pictures {v.get('npics') or len(images(v))}"


def kind_audit(E, st, log):
    v = E.V(st); o, c = E.run_py([os.path.join(E.WF, "release_audit.py"), v["rel_dir"], "--pictures", v.get("npics") or str(len(images(v)))], log)
    return o, [c]
