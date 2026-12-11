"""SVG Cup Repair: workflow-specific hooks for the shared runner
(G:\\Blender\\blender-mcp\\Projects\\Workflows\\_runner\\engine.py). Read-only diagnosis -> case -> proposal -> STOP.
Fixes are not run here: C1 = a new SVG Cup Append step run; A/C2/E = Claude writes + tests the fix; D/F = report."""
import glob, os, re, zipfile

APPEND = r"G:\gimp-mcp\Projects\Workflow\SVG Cup Append"
VAL = os.path.join(APPEND, "validate_3mf.py")
DRAFTS = r"G:\Blender\blender-mcp\Projects\NewCupProject\Drafts"
PROPOSE = {
    "A": "inside-out shells (FLIP-OK). Unpainted: exporter winding fix (doc §A) + fresh append. Painted: reverse only those shells' winding in place (Claude writes + tests it).",
    "B": "degenerate speck/flat shell (ZERO-VOL). Don't flip: raise --min-area-px or fix that colour in the layer set, then a fresh append (new SVG Cup Append step run).",
    "C1": "Bambu welded colour seams, unpainted: rebuild = rerun the original append (Log row options) as a NEW SVG Cup Append step run.",
    "C2": "Bambu welded colour seams, painted: seam split (doc §C2, split_nm.py reference). Claude writes + tests the job-specific split.",
    "D": "exporter topology bug in a fresh append: report shells + counts only. Stop.",
    "E": "zero-area triangles from the decal export (doc §E). If the append printed 'zero-area left 0' this is a NEW case: report it.",
    "F": "unreadable/empty mesh: check the file is a complete 3MF. Stop.",
    "CLEAN": "stored mesh is clean. If Bambu still warns: ASK which object it flags. Stop.",
}


def guard_init(E, vs):
    s = vs["src"]; low = s.lower()
    if not (low.endswith(".3mf") or low.endswith("_mesh.json")): return "input = the 3MF Bambu warns about, or <work>\\Work\\<Name>_cup_mesh.json of a failed append"
    if low.endswith(".json"):
        work = os.path.dirname(os.path.dirname(s)); vs["repair"] = os.path.join(work, "repair")
    else:
        vs["repair"] = os.path.join(os.path.dirname(s), "repair_" + re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(os.path.basename(s))[0]).strip("_"))


def _counts(line):
    return {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", line.split(":", 1)[1])} if ":" in line else {}


def describe_validate(E, st):
    v = E.V(st)
    return "(mesh JSON: no 3MF, skipped) " if v["src"].lower().endswith(".json") else f"validate_3mf.py \"{v['src']}\""


def kind_validate(E, st, log):
    v = E.V(st); st["vars"]["bad"] = ""
    if v["src"].lower().endswith(".json"):
        st["vars"]["bad"] = "json"; return "VALIDATE skipped (mesh JSON of a failed append)\nVALIDATED\n", [0]
    t, c = E.run_py([VAL, v["src"]], log)
    bad = {}
    for l in t.splitlines():
        m = re.match(r"(\S+\.model) object=\d+: triangles=\d+ (.*)", l)
        if m and any(int(x) for x in re.findall(r"=(\d+)", m.group(2))): bad[m.group(1)] = _counts(l)
    st["bad_members"] = bad; st["vars"]["bad"] = ",".join(bad)
    if c == 2: st["case"] = "F"
    t += ("BAD MEMBERS: " + ", ".join(f"{k} {d}" for k, d in bad.items()) if bad else "BAD MEMBERS: none") + "\nVALIDATED\n"
    return t, [0]                      # FAIL is the finding here, not a step failure


def describe_diag(E, st):
    v = E.V(st)
    return f"diagnose_shells.py \"{v['src']}\"" + ("" if v["bad"] == "json" else " --member " + " --member ".join(v["bad"].split(",")))


def kind_diag(E, st, log):
    v = E.V(st); a = [os.path.join(E.WF, "diagnose_shells.py"), v["src"]]
    if v["bad"] != "json":
        for m in v["bad"].split(","): a += ["--member", m]
    t, c = E.run_py(a, log)
    st["verdicts"] = re.findall(r"^\s+shell \d+ .* (FLIP-OK|ZERO-VOL|TOPOLOGY)$", t, re.M)
    painted = 0
    if v["src"].lower().endswith(".3mf"):
        z = zipfile.ZipFile(v["src"])
        for m in v["bad"].split(","): painted += z.read(m).decode("utf-8", "replace").count("paint_color=")
    st["vars"]["painted"] = str(painted)
    t += f"painted_tris={painted}\nDIAGNOSED\n"
    return t, [0 if c in (0, 1) else c]


def _case(v, st):
    if st.get("case") == "F": return "F"
    if not v.get("bad"): return "CLEAN"
    vd = st.get("verdicts", []); json_in = v["bad"] == "json"
    d = {}
    for cnt in st.get("bad_members", {}).values():
        for k, n in cnt.items(): d[k] = d.get(k, 0) + n
    if d.get("degenerate_triangles"): return "E"
    if json_in: return "D" if "TOPOLOGY" in vd else ("A" if vd and all(x == "FLIP-OK" for x in vd) else "B" if "ZERO-VOL" in vd else "D")
    if d.get("open_edges") or d.get("edges_with_3plus_faces") or d.get("edges_with_repeated_direction") or "TOPOLOGY" in vd:
        return "C2" if int(v.get("painted") or 0) else "C1"
    if d.get("nonpositive_volume_shells"): return "B" if "ZERO-VOL" in vd else "A"
    return "D"


def describe_case(E, st): return "picks the case from the validator + diagnose lines (doc step 4 table) and finds the append run"


def kind_case(E, st, log):
    v = E.V(st); c = _case(v, st); st["vars"]["case"] = c
    t = f"CASE {c}: {PROPOSE[c]}\n"
    name = os.path.basename(os.path.dirname(v["src"])) if v["src"].lower().endswith(".3mf") else ""
    works = [w for w in glob.glob(os.path.join(DRAFTS, name, "work")) + glob.glob(os.path.join(DRAFTS, name, "old", "*", "work")) if name]
    t += "APPEND WORK: " + (", ".join(works) or "not found (Log table / ASK)") + "\n"
    doc = open(os.path.join(APPEND, "SVG_Cup_Append_Workflow.md"), encoding="utf-8").read()
    rows = [l for l in doc.splitlines() if l.startswith("| 20") and name and name.lower() in l.lower()]
    for r in rows[-3:]: t += "LOG ROW: " + r[:300] + "\n"
    return t, [0]
