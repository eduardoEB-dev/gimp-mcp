"""Audit cup release 3MFs against the 3MF Release Workflow rules. Read-only: never writes anything.

usage: python -I release_audit.py <release folder or .3mf> [more ...] [--pictures N]
  folder  -> every .3mf in it (and its Etsy\\ subfolder)
  --pictures N -> require exactly N model pictures (default: at least 1)

Checks per file: location (NewCupProject\\Final\\<Teams|Characters>\\<Name>[\\Etsy]), file name = "<Title> X2D|A1 mini.3mf",
no draft names (_optimized, Painted, - Etsy, - Final), Title generic (has "Cooler Cup", no internal/team/character names,
no "Coozie"), Designer, no leftover MakerWorld IDs, description starts with the title + has all 5 brand links + no other links,
snap-in title/plate/description match, pictures + thumbnails + cover, no foreign names (animuL67), size <= 20 MB (WARN).
Prints FAIL / WARN lines, OK <file> per clean file, then AUDIT PASS <n> files | AUDIT FAIL <k> problems in <n> files."""
import html, os, re, sys, zipfile

FINAL = os.path.normcase(r"G:\Blender\blender-mcp\Projects\NewCupProject\Final")
DESIGNER = "TryCatch Designs"
OUR_URLS = ("https://www.etsy.com/shop/TryCatchDesignsShop", "https://cults3d.com/en/users/trycatchdesigns",
            "https://www.patreon.com/TryCatchDesigns", "https://makerworld.com/en/@TryCatchDesigns",
            "https://www.facebook.com/profile.php?id=61595400764100")
LEFTOVER = ("DesignerUserId", "DesignerCover", "DesignModelId", "DesignProfileId", "DesignRegion", "ProfileCover",
            "ProfileUserId", "ProfileUserName", "ProfileDescription", "ProfileTitle", "Origin", "License")
FOREIGN = (r"animul",)
GENERIC = {"color", "bw", "v2", "cooler", "cup", "team"}   # folder-name words that may appear in titles
DRAFT_BITS = ("_optimized", "painted", " - etsy", " - final", "_x2d", "_a1mini")
PRINTERS = (" X2D.3mf", " A1 mini.3mf")
MAX_MB = 20

args, want_pics = [], None
it = iter(sys.argv[1:])
for a in it:
    if a == "--pictures": want_pics = int(next(it))
    else: args.append(a)
if not args: sys.exit(__doc__)

def banned_names():
    out = {"coozie"}
    for g in ("Teams", "Characters"):
        d = os.path.join(FINAL, g)
        for n in (os.listdir(d) if os.path.isdir(d) else []):
            out |= {w.lower() for w in re.split(r"[\s_\-]+", n) if len(w) >= 3 and w.lower() not in GENERIC}
    return out
BANNED = banned_names()

files = []
for a in args:
    a = os.path.realpath(a)
    if os.path.isdir(a):
        for root in (a, os.path.join(a, "Etsy")):
            if os.path.isdir(root):
                files += sorted(os.path.join(root, f) for f in os.listdir(root) if f.lower().endswith(".3mf"))
                other = [f for f in os.listdir(root) if os.path.isfile(os.path.join(root, f)) and not f.lower().endswith(".3mf")]
                if other: print(f"WARN {root}: non-3MF files in release folder: {other}")
    elif os.path.isfile(a): files.append(a)
    else: print(f"FAIL {a}: not found")
if not files: print("AUDIT FAIL 1 problems in 0 files (no .3mf found)"); sys.exit(1)

problems = 0
for p in files:
    name, errs, warns = os.path.basename(p), [], []
    rel = os.path.normcase(os.path.dirname(p))
    parts = os.path.relpath(rel, FINAL).split(os.sep) if rel.startswith(FINAL + os.sep) else None
    if not parts or parts[0].lower() not in ("teams", "characters") or len(parts) not in (2, 3) or (len(parts) == 3 and parts[2] != "etsy"):
        errs.append(r"location: must be NewCupProject\Final\<Teams|Characters>\<Name>\ (or its Etsy\)")
    if any(b in name.lower() for b in DRAFT_BITS): errs.append("file name looks like a draft (optimized/Painted/Etsy/Final)")
    stem = next((name[:-len(s)] for s in PRINTERS if name.endswith(s)), None)
    if stem is None: errs.append('file name must end " X2D.3mf" or " A1 mini.3mf"')
    try:
        z = zipfile.ZipFile(p)
        model = z.read("3D/3dmodel.model").decode("utf8", "replace")
        cfg = z.read("Metadata/model_settings.config").decode("utf8", "replace")
    except Exception as e:
        print(f"FAIL {name}: cannot read 3MF ({e})"); problems += 1; continue
    meta = {k: v for k, v in re.findall(r'<metadata name="([^"]+)">([^<]*)</metadata>', model)}
    title = html.unescape(meta.get("Title", ""))
    if not title: errs.append("no Title")
    else:
        if stem is not None and title not in (stem, f"{stem} ({name[len(stem)+1:-4]})"): errs.append(f'title "{title}" != file name "{stem}"')
        if "Cooler Cup" not in title: errs.append(f'title "{title}" has no "Cooler Cup" (internal name?)')
        hit = sorted(w for w in re.findall(r"[A-Za-z]+", title) if w.lower() in BANNED)
        if hit: errs.append(f"title uses internal/brand names: {hit}")
    if html.unescape(meta.get("Designer", "")) != DESIGNER: errs.append(f'Designer is "{meta.get("Designer")}"')
    left = [k for k in LEFTOVER if meta.get(k)]
    if left: errs.append(f"leftover MakerWorld metadata: {left}")
    desc = meta.get("Description", "")
    for _ in range(5): desc = html.unescape(desc)   # Bambu stores it escaped 3x
    if not desc: errs.append("no Description")
    else:
        if title and not desc.lstrip().startswith(f"<p><strong>{title}</strong></p>"): errs.append("description does not start with <p><strong>Title</strong></p>")
        miss = [u for u in OUR_URLS if u not in desc]
        if miss: errs.append(f"description missing brand links: {miss}")
        extra = sorted(set(u for u in re.findall(r'https?://[^\s"\'<>]+', desc) if u not in OUR_URLS))
        if extra: errs.append(f"description has foreign links: {extra}")
        hit = sorted(set(w for w in re.findall(r"[A-Za-z]+", desc.split("TryCatch Designs</strong>")[0]) if w.lower() in BANNED))
        if hit: errs.append(f"description uses internal/brand names: {hit}")
        if "�" in desc or "�" in title: errs.append("broken character (U+FFFD) in title/description: bad encoding")
        mine = "A1 mini" if name.endswith(" A1 mini.3mf") else "X2D" if name.endswith(" X2D.3mf") else None
        other = {"A1 mini": "X2D", "X2D": "A1 mini"}.get(mine)
        if other and other.lower() in desc.lower() and mine.lower() not in desc.lower():
            errs.append(f"description names the {other}, but this is the {mine} file")
    plates = [html.unescape(x) for x in re.findall(r'plater_name" value="([^"]*)', cfg)]
    snap_t, snap_p = title.endswith(" - Snap-In Logo"), any("snap-in" in x.lower() for x in plates)
    if snap_t != snap_p: errs.append(f"snap-in mismatch: title {'has' if snap_t else 'lacks'} ' - Snap-In Logo', plates {plates}")
    if snap_t and "snap-in logo" not in desc.lower(): errs.append("snap-in file: description lacks 'snap-in logo'")
    names = z.namelist()
    pics = [n for n in names if n.startswith("Auxiliaries/Model Pictures/")]
    if want_pics is not None and len(pics) != want_pics: errs.append(f"{len(pics)} pictures, expected {want_pics}")
    if not pics: errs.append("no model pictures")
    if sum(n.startswith("Auxiliaries/.thumbnails/") for n in names) < 3: errs.append("missing thumbnails")
    if not any(n.startswith("Auxiliaries/Profile Pictures/") for n in names): errs.append("missing cover (Profile Pictures)")
    for n in names:
        if n.startswith("Auxiliaries/") or n.endswith((".png", ".webp", ".jpg")): continue
        d = z.read(n)
        for f in FOREIGN:
            if re.search(f.encode(), d, re.I): errs.append(f"foreign name {f!r} in {n}")
    mb = os.path.getsize(p) / 2**20
    if mb > MAX_MB: warns.append(f"{mb:.1f} MB > {MAX_MB} MB (Etsy limit; make an Etsy\\ copy)")
    for w in warns: print(f"WARN {name}: {w}")
    for e in errs: print(f"FAIL {name}: {e}")
    problems += len(errs)
    if not errs: print(f'OK {name} | "{title}" | {len(pics)} pictures | {mb:.1f} MB')
print(f"AUDIT PASS {len(files)} files" if not problems else f"AUDIT FAIL {problems} problems in {len(files)} files")
sys.exit(1 if problems else 0)
