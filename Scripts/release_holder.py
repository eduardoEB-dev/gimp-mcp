"""Release one sanitizer holder: description + clean_3mf.py for X2D and A1 mini (3MF_Release_Workflow.md, holder version).

usage: python -I release_holder.py <Name> "<Title>" [--version v3] [--apply]
       python -I release_holder.py --out "<SanitizerHolder version folder>" "<Title>" [--apply]   (holder workflow release step)
A1 mini only when the design has <= 4 colors (A1 mini AMS lite = 4 slots): > 4 -> A1MINI SKIP, even if the file exists; "<base> X2D 0.2 nozzle.3mf" / "A1mini 0.2 nozzle.3mf" are released too if made.

Inputs (must exist):
  SanitizerHolder\\<Name>\\<v>\\<Name>_<v> Sanitizer Holder - Optimized.3mf / - Optimized A1mini.3mf
  SanitizerHolder\\Ad Images\\<Name>\\Pair\\Drafts\\pair_hero_logo.png  (hero, first)
  SanitizerHolder\\Ad Images\\<Name>\\Views\\Drafts\\{hero,front,left,right,back_three_q,back}_logo.png
Writes (refuses if any exists):
  SanitizerHolder\\<Name>\\<v>\\Release\\description.html
  SanitizerHolder\\Final\\<Name>\\<Title> X2D.3mf  and  <Title> A1 mini.3mf
Without --apply: plan only (DRY OK). Result lines: SOURCE / IMAGES / TITLE / DESC / CLEAN / DISCREPANCIES / WROTE / DONE / ERROR / ROLLBACK (a failed run deletes what it wrote, so a retry starts clean).
"""
import html, json, os, re, subprocess, sys, zipfile

HOLDERS = os.environ.get("SH_TEST_ROOT") or r"G:\Blender\blender-mcp\Projects\SanitizerHolder"  # env only for Claude's scratch tests
CLEAN = r"G:\gimp-mcp\Projects\Workflow\3MF_Release\clean_3mf.py"
CHECK = r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\check_3mf.py"
VALID = r"G:\Blender\blender-mcp\Projects\Workflows\SVG Can Opener\validate_3mf.py"
VIEWS = ("hero", "front", "left", "right", "back_three_q", "back")
BANNED = ("grinch", "providence", "stitch", "disney", "pocketbac", "bath & body", "bath and body")  # titles/descriptions stay generic
LINKS = """<p><strong>TryCatch Designs</strong> &#8212; From Code to 3D Models</p>
<ul>
<li>Etsy: <a href="https://www.etsy.com/shop/TryCatchDesignsShop">etsy.com/shop/TryCatchDesignsShop</a></li>
<li>Cults3D: <a href="https://cults3d.com/en/users/trycatchdesigns">cults3d.com/en/users/trycatchdesigns</a></li>
<li>Patreon: <a href="https://www.patreon.com/TryCatchDesigns">patreon.com/TryCatchDesigns</a></li>
<li>MakerWorld: <a href="https://makerworld.com/en/@TryCatchDesigns">makerworld.com/en/@TryCatchDesigns</a></li>
<li>Facebook: <a href="https://www.facebook.com/profile.php?id=61595400764100">facebook.com/TryCatchDesigns</a></li>
</ul>
"""

args = sys.argv[1:]; apply = "--apply" in args
ver = "v3"
if "--out" in args:                       # step.py form: the version folder itself
    i = args.index("--out"); od = os.path.normpath(args[i + 1]) if i + 1 < len(args) else ""; del args[i:i + 2]
    ver = os.path.basename(od); args.insert(0, os.path.basename(os.path.dirname(od)))
    if os.path.normcase(os.path.dirname(os.path.dirname(od))) != os.path.normcase(os.path.normpath(HOLDERS)): sys.exit(f"ERROR: --out must be a version folder under {HOLDERS}: {od}")
if "--version" in args:
    i = args.index("--version"); ver = args[i + 1] if i + 1 < len(args) else ""; del args[i:i + 2]
rest = [a for a in args if a != "--apply"]
if len(rest) != 2 or any(a.startswith("-") for a in rest) or args.count("--apply") > 1 or not re.fullmatch(r"v\d+", ver):
    sys.exit("ERROR: bad args " + repr(sys.argv[1:]) + "\n" + __doc__)
name, title = rest
if not re.fullmatch(r"[A-Za-z0-9]+", name): sys.exit(f"ERROR: bad name {name!r}")
if any(b in title.lower() for b in BANNED) or not re.fullmatch(r"[A-Za-z0-9 ]+", title): sys.exit(f"ERROR: title must be generic letters/digits: {title!r}")

vdir = os.path.join(HOLDERS, name, ver)
base = f"{name}_{ver} Sanitizer Holder"
src = {"X2D": os.path.join(vdir, f"{base} - Optimized.3mf"), "A1 mini": os.path.join(vdir, f"{base} - Optimized A1mini.3mf")}
for p, tag in (("X2D 0.2 nozzle", "X2D"), ("A1 mini 0.2 nozzle", "A1mini")):
    f02 = os.path.join(vdir, f"{base} {tag} 0.2 nozzle.3mf")
    if os.path.isfile(f02): src[p] = f02
if not os.path.isfile(src["X2D"]): sys.exit(f"ERROR: missing {src['X2D']}")
_z = zipfile.ZipFile(src["X2D"]); _m = re.search(r'"filament_colour":\s*\[[^\]]*\]', _z.read("Metadata/project_settings.config").decode())
nf = len(re.findall(r'"#[0-9A-Fa-f]{6,8}"', _m.group(0))) if _m else 0
if nf > 4:
    for p in [p for p in src if p.startswith("A1 mini")]: del src[p]
    print(f"A1MINI SKIP {nf} colors > 4 (A1 mini holds 4): X2D only")
elif not os.path.isfile(src["A1 mini"]): sys.exit(f"ERROR: {nf} colors fits the A1 mini but {src['A1 mini']} is missing (holder_optimize makes it)")
ads = os.path.join(HOLDERS, "Ad Images", name)
imgs = [os.path.join(ads, "Pair", "Drafts", "pair_hero_logo.png")] + [os.path.join(ads, "Views", "Drafts", f"{v}_logo.png") for v in VIEWS]
for f in list(src.values()) + imgs:
    if not os.path.isfile(f): sys.exit(f"ERROR: missing {f}")
desc = os.path.join(vdir, "Release", "description.html")
final = os.path.join(HOLDERS, "Final", name)
outs = {p: os.path.join(final, f"{title} {p}.3mf") for p in src}
for f in [desc] + list(outs.values()):
    if os.path.exists(f): sys.exit(f"ERROR: {f} exists; never overwrite")

bj = os.path.join(vdir, "Work", "build.json")
joint = (json.load(open(bj)).get("joint") if os.path.isfile(bj) else None) or "pins"
print(f"SOURCE {' + '.join(os.path.basename(f) for f in src.values())} ({nf} colors, joint {joint})")
print(f"IMAGES {len(imgs)} (hero pair_hero_logo.png)")
print(f"TITLE {title}")

JOINT = ("Two small printed biscuits line the casing up with the front: glue them into the slots, then glue the front on."
         if joint == "biscuits" else "The casing is fixed to the front with 4 short pieces of 1.75 mm filament as pins and a little glue.")
BISC = " + 2 alignment biscuits" if joint == "biscuits" else ""
body = f"""<p><strong>{html.escape(title)}</strong></p>
<p>Two-piece holder for a standard 1 fl oz (29 mL) pocket hand sanitizer bottle. The front is a raised {nf}-color design with an ironed top; a one-color casing on the back holds the bottle, with a keychain hole on top.</p>
<p>The bottle slides in from the bottom with the cap sticking out under the front. Finger scoops on the casing arms and a thumb hole at the top make it easy to push the bottle back out. {JOINT}</p>
<p>Plates: plate 1 front ({nf} colors, prints face up); plate 2 casing (one color{BISC}). Files for {", ".join(src)}{" (more than 4 colors: no A1 mini file)" if nf > 4 else ""}.</p>
""" + LINKS
low = body.lower()
if any(b in low for b in BANNED): sys.exit("ERROR: description not generic")
print(f"DESC {os.path.relpath(desc, HOLDERS)}")
if not apply: print("DRY OK. Add --apply to write."); sys.exit(0)

def scrub(f3):
    """Object/part names inside the 3MF still carry the internal design name ("Stitch_v1 Face"): strip it, then refuse banned words anywhere."""
    zin = zipfile.ZipFile(f3); items = [(i, zin.read(i)) for i in zin.infolist()]; zin.close(); n = 0; hits = []
    for k, (i, b) in enumerate(items):
        if not i.filename.endswith((".config", ".model", ".rels", ".xml")): continue
        t = b.decode("utf-8", errors="strict")
        for o in (f"{base} - ", f"{name}_{ver} Sanitizer Holder", f"{name}_{ver} "):
            n += t.count(o); t = t.replace(o, "Hand Sanitizer Holder" if o.endswith("Holder") else "")
        hits += [w for w in BANNED if w in t.lower()]
        items[k] = (i, t.encode("utf-8"))
    if hits: sys.exit(f"ERROR: NAME FLAG {os.path.basename(f3)} still contains {sorted(set(hits))}: not allowed in released files")
    tmp = f3 + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for i, b in items: zo.writestr(i, b)
    os.replace(tmp, f3)
    return f"NAMES {n} internal names stripped of '{name}_{ver}'; no banned words"

if name.lower() in title.lower():
    print(f"NAME FLAG title contains the design name '{name}': fine only if the user said it is not a character/brand name")
os.makedirs(os.path.dirname(desc), exist_ok=True); os.makedirs(final, exist_ok=True)
written = []    # rollback: a failed gate must not leave files that the never-overwrite guard then trips on forever
def _rollback():
    for f in written:
        if os.path.exists(f): os.remove(f)
    if written: print("ROLLBACK removed " + ", ".join(written), file=sys.stderr)
try:
  written.append(desc); open(desc, "w", encoding="utf-8").write(body)
  for p, s in src.items():
      written.append(outs[p])
      r = subprocess.run([sys.executable, "-I", CLEAN, s, outs[p], title, desc] + imgs, capture_output=True, text=True)
      out = r.stdout + r.stderr
      disc = [ln for ln in out.splitlines() if ln.strip().startswith("DISCREPANCIES")]
      print(f"CLEAN {p}: exit {r.returncode}")
      print(disc[-1].strip() if disc else "DISCREPANCIES: (no line)")
      if r.returncode or not os.path.isfile(outs[p]) or not disc or "none" not in disc[-1].lower():
          sys.exit(f"ERROR: clean_3mf {p}\n{out[-2500:]}")
      print(f"WROTE {outs[p]}")
      print(scrub(outs[p]))
      for chk in (CHECK, VALID):
          r = subprocess.run([sys.executable, "-I", chk, outs[p]], capture_output=True, text=True); out = r.stdout + r.stderr
          keep = [ln for ln in out.splitlines() if re.search(r"RESULT|validation|PASS$|FAIL", ln)]
          print("\n".join(keep[-3:]))
          if r.returncode: sys.exit(f"ERROR: {os.path.basename(chk)} {p} exit {r.returncode}\n{out[-1500:]}")
      with zipfile.ZipFile(outs[p]) as zz:
          mm = zz.read("3D/3dmodel.model").decode(errors="replace")
          th = [n for n in zz.namelist() if n.startswith("Auxiliaries/.thumbnails/")]
      if 'name="Designer">TryCatch Designs' not in mm or "etsy.com" not in mm or len(th) < 3:
          sys.exit(f"ERROR: {p} missing designer/links/thumbnails")
      print(f"RELEASED {outs[p]} (designer TryCatch Designs, links, {len(th)} thumbnails = front+back pair hero)")
except BaseException:    # SystemExit included
  _rollback(); raise
print("DONE")
