"""Holder workflow: add the release (2026-12-03). SVG Sanitizer Holder ended at renders + log, so Final 3MFs had no
TryCatch designer, no links, no front/back thumbnail, and kept the internal design name (Stitch) in file + object names.
New steps after renders_final: title (ASK a generic title, FLAG character/brand design names) -> release
(G:\\gimp-mcp\\Scripts\\release_holder.py = 3MF_Release clean_3mf.py: designer, description + links, pair hero
front+back as cover/thumbnails; A1 mini only <= 4 colors; 0.2 nozzle copies too; strips the design name inside).
usage: python -I patch_holder_release.py [--apply]
Reads the workflow files (read-only), checks sha256[:12], writes patched copies to
G:\\gimp-mcp\\Scripts\\work\\release_patch\\SVG Sanitizer Holder\\<file>. Never writes in Workflows."""
import hashlib, json, os, sys
WF = r"G:\Blender\blender-mcp\Projects\Workflows\SVG Sanitizer Holder"
OUT = r"G:\gimp-mcp\Scripts\work\release_patch\SVG Sanitizer Holder"
SHA = {"steps.json": "9378eafa2550", "Project.md": "3100a0043c79"}
REL = r"G:\gimp-mcp\Scripts\release_holder.py"
OK_OLD = "Ask: colors right (navy art, white plate/casing), holder framed well? STOP and wait."
OK_NEW = ("Say: test renders are small 400 px previews, so they look soft/blurry; that is normal (every design's tests do). "
          "The final pass is 2000 px and the holder is always sharp (rendered with no depth of field). Do NOT try to fix blur, change "
          "fstop or render anything yourself. Ask: colors right, holder framed well? STOP and wait.")

TITLE = {"id": "title", "title": "ASK the user: release title (generic)", "kind": "ask", "needs_var": "title", "doc": ["steps:11"],
         "do": "ASK the user for the release title. It names the Final 3MFs that go on Etsy / MakerWorld / Cults3D, so it must be "
               "GENERIC: no character, brand, team, school or company names (e.g. 'Holiday Alien Hand Sanitizer Holder Keychain', "
               "never 'Stitch ...'). The design / folder name ({design}) is internal only: do NOT reuse it in the title. "
               "If {design} looks like a character or brand name, FLAG it to the user in one line. Offer 2 generic titles "
               "ending in 'Hand Sanitizer Holder Keychain'. STOP and wait.\n"
               "User answers -> python -I step.py var \"{out}\" title \"<title>\" then python -I step.py approve \"{out}\" --said \"<user's exact words>\""}
RELEASE = {"id": "release", "title": "Release 3MFs (designer, links, front+back thumbnail)", "kind": "run", "doc": ["steps:11"],
           "cmds": [["{release}", "--out", "{out}", "{title}"], ["{release}", "--out", "{out}", "{title}", "--apply"]],
           "must": ["DRY OK", "DISCREPANCIES: none", "^NAMES ", "RESULT: PASS \\(0 FAIL", "3MF validation PASS", "^RELEASED ", "^DONE"],
           "forbid": ["Traceback", "^ERROR", "RESULT: FAIL"],
           "keep": ["^A1MINI SKIP", "^SOURCE", "^TITLE", "^NAME FLAG", "^DISCREPANCIES", "^NAMES", "^RESULT", "3MF validation", "^RELEASED", "^DONE"]}

MD = [
    ("-> (3) **Optimize** (step 9, ironing) -> (4) **Renders** (step 10, Renders workflow).",
     "-> (3) **Optimize** (step 9, ironing) -> (4) **Renders** (step 10, Renders workflow) -> (5) **Release** (step 11: ASK a generic title, then `release_holder.py`)."),
    ("11. **Log** a row at the bottom of this file. Update `Projects\\SanitizerHolder\\Project.md` (`Current part` / `Next`).",
     "11. **Release** (3MF_Release workflow, holder version): **ASK** the release title. It is **generic** (no character / brand / team names: "
     "it names the files that go on Etsy). The design folder name (e.g. `Stitch`) is internal only, never in the title; **FLAG** it if it is a "
     "character or brand. Then `step.py` runs `G:\\gimp-mcp\\Scripts\\release_holder.py --out \"<vN folder>\" \"<Title>\"` (dry) and `--apply`: "
     "`clean_3mf.py` sets Designer **TryCatch Designs**, the description with the TryCatch links, and the **Pair hero (front + back together)** "
     "as cover + thumbnails, the Views as model pictures; strips the design name from the object names inside; then `check_3mf.py` + "
     "`validate_3mf.py`. Writes `SanitizerHolder\\Final\\<Name>\\<Title> X2D.3mf` (+ `<Title> A1 mini.3mf` **only if <= 4 colors**: "
     "the A1 mini holds 4; more = `A1MINI SKIP`, X2D only) (+ `<Title> X2D 0.2 nozzle.3mf` if the 0.2 copy was made). "
     "Never copy build / Optimized 3MFs into `Final` by hand.\n"
     "12. **Log** a row at the bottom of this file. Update `Projects\\SanitizerHolder\\Project.md` (`Current part` / `Next`)."),
]

def NL(s): return "\r\n" if "\r\n" in s else "\n"     # keep the file's own line endings
apply = "--apply" in sys.argv[1:]
if [x for x in sys.argv[1:] if x != "--apply"]: sys.exit("unknown args")
bad = 0; res = {}
for fn, sha in SHA.items():
    b = open(os.path.join(WF, fn), "rb").read(); h = hashlib.sha256(b).hexdigest()[:12]
    if h != sha: print(f"SHA MISMATCH {fn}: {h} (expected {sha}) - file changed, not patched"); bad += 1; continue
    s = b.decode("utf-8")
    if fn == "steps.json":                     # hand-formatted JSON: text edits, then check the result parses as intended
        nl = NL(s); j0 = json.loads(s); ids = [x["id"] for x in j0["steps"]]
        if "title" in ids or "release" in ids or ids[-2:] != ["renders_final", "log"]: print(f"steps.json order unexpected: {ids[-3:]}"); bad += 1; continue
        blocks = "".join("  " + json.dumps(x) + "," + nl for x in (TITLE, RELEASE))
        T = [('"settable_vars": ["theme"],', '"settable_vars": ["theme", "title"],'),
             ('"runblend": ' + json.dumps(j0["vars"]["runblend"]) + nl,
              '"runblend": ' + json.dumps(j0["vars"]["runblend"]) + "," + nl + '  "release": ' + json.dumps(REL) + nl),
             ('"steps:11"', '"steps:12"'),
             (OK_OLD, OK_NEW),
             ("  {" + nl + '   "id": "log",', blocks + "  {" + nl + '   "id": "log",')]
        for o, n in T:
            if s.count(o) != 1: print(f"ANCHOR {s.count(o)}x steps.json: {o[:60]!r}"); bad += 1; break
            s = s.replace(o, n)
        else:
            j1 = json.loads(s); j0["vars"]["release"] = REL; j0["settable_vars"].append("title"); j0["steps"][-1]["doc"] = ["steps:12"]
            j0["steps"][-1:-1] = [TITLE, RELEASE]
            for st in j0["steps"]:
                if st["id"] == "renders_ok": st["do"] = st["do"].replace(OK_OLD, OK_NEW)
            if j1 != j0: print("steps.json result differs from the intended change"); bad += 1; continue
        if bad: continue
    else:
        nl = NL(s)
        for o, n in MD:
            n = n.replace("\n", nl)
            if s.count(o) != 1: print(f"ANCHOR {s.count(o)}x {fn}: {o[:60]}"); bad += 1; break
            s = s.replace(o, n)
        else: pass
    res[fn] = s
if bad: sys.exit(1)
for fn, s in res.items():
    if apply:
        os.makedirs(OUT, exist_ok=True); dst = os.path.join(OUT, fn); open(dst, "wb").write(s.encode("utf-8"))
        print(f"PATCHED {dst} {hashlib.sha256(s.encode('utf-8')).hexdigest()[:12]}")
    else: print(f"DRY OK {fn}")
