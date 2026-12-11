"""SVG Cup Paint (+ snap-in logo): workflow-specific hooks for the shared runner
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py)."""
import json, os, re, shlex, zipfile

APPEND = r"G:\gimp-mcp\Projects\Workflow\SVG Cup Append"
VAL = os.path.join(APPEND, "validate_3mf.py")
HEX = re.compile(r"#[0-9A-Fa-f]{6}")


def extra_vars(E, v):
    v["body"] = v.get("body") or "#FFFFFF"
    d = os.path.dirname(v["cup"]); stem = os.path.splitext(os.path.basename(v["cup"]))[0]
    v["draft"] = d
    v["painted_out"] = os.path.join(d, stem + " - Painted.3mf")
    v["painted"] = v.get("painted") or v["painted_out"]
    base = re.sub(r"( - (Final|Painted|Repaired))+$", "", stem)
    v["snap"] = os.path.join(d, base + " - Snap-In Logo.3mf")
    v["insert_work"] = os.path.join(d, "work", "Insert")


def guard_init(E, vs):
    c = vs["cup"]; n = os.path.basename(c)
    if not n.lower().endswith(".3mf"): return "input = the cup's Final (or Repaired) 3MF"
    if "- Painted" in n: return "input = the Final (or Repaired) 3MF, never a '- Painted' file"
    if "Snap-In" in n: return "input = the Final (or Repaired) 3MF, not the snap-in"
    if r"\newcupproject\final" in c.lower(): return "cup 3MFs live in NewCupProject\\Drafts\\<Name>\\ (Final\\ = releases only). ASK the user."
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"


def guard_set(E, st, args, user_ok):
    for f in ("--out", "--force", "--body", "--name", "--dry-run", "--cup-extruder"):
        if f in args: return f"don't put {f} in --args: step.py adds out/name/dry-run; body = step.py var .. body (only the user's own color); cup slot = var cup_extruder; --force never."


def guard_var(E, st, name, value):
    if name in ("body", "cup_color") and not HEX.fullmatch(value): return f"{name} = a hex like #FFFFFF"
    if name == "painted" and not (os.path.isfile(value) and value.lower().endswith(".3mf")): return "painted = full path of the 3MF the user saved"
    if name == "cup_extruder" and not value.isdigit(): return "cup_extruder = slot number (e.g. 1)"


def guard_approve(E, st, step, rest):
    if step["id"] == "add_fil":
        v = E.V(st); logs = sorted(__import__("glob").glob(os.path.join(v["out"], "Work", "steps", "*_paint_try*.log")), key=os.path.getmtime)
        if logs and os.path.getmtime(v["cup"]) < os.path.getmtime(logs[-1]):
            return f"{os.path.basename(v['cup'])} was not saved since the paint run. STOP: ask the user to add the filaments and SAVE that file, then approve."


def filaments(p):
    try: return json.loads(zipfile.ZipFile(p).read("Metadata/project_settings.config")).get("filament_colour", [])
    except Exception as e: return [f"?({e})"]


def auto_info(E, st):
    v = E.V(st)
    print("CUP (auto):")
    print(f"- input {v['cup']}")
    print(f"- filaments now: {', '.join(f'{i + 1}={x}' for i, x in enumerate(filaments(v['cup'])))}")
    print(f"- body color {v['body']} (White unless the user's own message named another: then step.py var .. body <hex>)")
    for p in (v["painted_out"], v["snap"]):
        if os.path.exists(p): print(f"- !!! {os.path.basename(p)} already exists: ASK the user (never overwrite; a redo moves old files to old\\vN)")
    print()


# ---------- paint ----------
def _paint(E, st, log):
    v = E.V(st)
    if os.path.exists(v["painted_out"]): return f"ERROR {v['painted_out']} exists. ASK the user (never --force).", [1]
    t, c = E.run_py([os.path.join(E.WF, "cup_paint.py"), v["cup"], "--body", v["body"]] + shlex.split(v["args"] or ""), log)
    if c and "add the **ADD** rows" in t:
        tab = [l for l in t.splitlines() if l.startswith("|") or l.startswith("Filaments for")]
        st["vars"]["need_fil"] = "\n".join(tab)
        return t + "\nNEED FILAMENTS (table saved for the next card)\n", [0]
    return t, [c]


def describe_paint(E, st):
    v = E.V(st); return f"python -I cup_paint.py \"{v['cup']}\" --body \"{v['body']}\" {v['args']}"


def kind_paint(E, st, log):
    st["vars"].pop("need_fil", None)
    return _paint(E, st, log)


def describe_paint2(E, st): return describe_paint(E, st) + "  (after the user added the filaments)"


def kind_paint2(E, st, log):
    txt, codes = _paint(E, st, log)
    if "NEED FILAMENTS" in txt: return txt + "ERROR still missing filaments: ASK the user again with the table\n", [1]
    return txt, codes


def auto_fil(E, st):
    print("FILAMENT TABLE (copy it unchanged into your message):\n" + st["vars"].get("need_fil", "(none)") + "\n")


# ---------- validate / slot 1 ----------
def describe_validate(E, st):
    return f"validate_3mf.py \"{E.V(st)['painted']}\""


def kind_validate(E, st, log):
    v = E.V(st)
    if not os.path.exists(v["painted"]): return f"ERROR {v['painted']} missing", [1]
    t, c = E.run_py([VAL, v["painted"]], log); return t, [c]


def describe_saved(E, st):
    return f"validate_3mf.py on the user's saved Painted file + slot-1 (cup) color check"


def kind_saved(E, st, log):
    v = E.V(st)
    if not os.path.exists(v["painted"]): return f"ERROR {v['painted']} missing (Save As? step.py var .. painted <path>)", [1]
    t, c = E.run_py([VAL, v["painted"]], log)
    fil = filaments(v["painted"]); s1 = (fil[0] if fil else "?").upper()
    want = {"#FFFFFF"} | ({v["cup_color"].upper()} if v.get("cup_color") else set())
    ok = s1 in want or v.get("cup_extruder")
    t += f"filaments: {', '.join(f'{i + 1}={x}' for i, x in enumerate(fil))}\n"
    t += (f"SLOT1 OK {s1}\n" if ok else
          f"ERROR slot 1 (cup) is {s1}, not White or the user's color. If the user chose it: step.py var .. cup_color {s1} and run again; "
          "else paint ran without --body #FFFFFF: ASK the user (never repaint a file they recolored).\n")
    return t, [c, 0 if ok else 1]


# ---------- snap-in ----------
def _ins(E, v, dry):
    a = [os.path.join(APPEND, "cup_insert.py"), v["painted"], v["snap"], "--name", v["design"], "--work", v["insert_work"]]
    if v.get("cup_extruder"): a += ["--cup-extruder", v["cup_extruder"]]
    return a + (["--dry-run"] if dry else [])


def describe_snap_dry(E, st):
    v = E.V(st); return "python -I cup_insert.py <Painted> \"" + v["snap"] + f"\" --name {v['design']} --work \"{v['insert_work']}\" --dry-run"


def kind_snap_dry(E, st, log):
    v = E.V(st)
    if os.path.exists(v["snap"]): return f"ERROR {v['snap']} exists. ASK the user (never --force).", [1]
    t, c = E.run_py(_ins(E, v, True), log)
    if c == 1 and "dry run: previews in" in t: c = 0          # --dry-run always exits 1
    return t, [c]


def describe_snap_write(E, st):
    return describe_snap_dry(E, st).replace(" --dry-run", "")


def kind_snap_write(E, st, log):
    v = E.V(st)
    if os.path.exists(v["snap"]): return f"ERROR {v['snap']} exists. ASK the user (never --force).", [1]
    t, c = E.run_py(_ins(E, v, False), log)
    paints = re.findall(r"^\s*paint (\S+): insert", t, re.M)
    t += f"PAINTS {' '.join(paints)}: " + ("OK\n" if paints and any(p != "-" for p in paints) else "ERROR unpainted insert\n")
    return t, [c]
