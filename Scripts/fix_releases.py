r"""Re-release the cups that failed release_audit.py (2026-12-01 queue): generic titles, correct descriptions, full picture sets.
usage: python -I fix_releases.py retire [--apply]   move the old release files to NewCupProject\Drafts\<Name>\retired\
                                                     (Capibara: also moves its real snap-in release from Drafts into Final)
       python -I fix_releases.py desc               write the new descriptions to NewCupProject\Drafts\<Name>\Release\
       python -I fix_releases.py release            run clean_3mf.py for every job (source = the retired file)
Without --apply, retire is a DRY RUN. Every step checks first; any problem -> REFUSED, nothing changed.
Prints one line per action, then <STEP> DONE <n> | DRY RUN <n>."""
import hashlib, os, shutil, subprocess, sys

B = r"G:\Blender\blender-mcp\Projects\NewCupProject"
AD = r"G:\gimp-mcp\Projects\Cup\Ad Images"
CLEAN = r"G:\gimp-mcp\Projects\Workflow\3MF_Release\clean_3mf.py"
FOOT = """<p><strong>TryCatch Designs</strong> &#8212; From Code to 3D Models</p>
<ul>
<li>Etsy: <a href="https://www.etsy.com/shop/TryCatchDesignsShop">etsy.com/shop/TryCatchDesignsShop</a></li>
<li>Cults3D: <a href="https://cults3d.com/en/users/trycatchdesigns">cults3d.com/en/users/trycatchdesigns</a></li>
<li>Patreon: <a href="https://www.patreon.com/TryCatchDesigns">patreon.com/TryCatchDesigns</a></li>
<li>MakerWorld: <a href="https://makerworld.com/en/@TryCatchDesigns">makerworld.com/en/@TryCatchDesigns</a></li>
<li>Facebook: <a href="https://www.facebook.com/profile.php?id=61595400764100">facebook.com/TryCatchDesigns</a></li>
</ul>
"""
DESC = {
 "holiday_suit": """<p><strong>Happy Blue Creature Holiday Suit Cooler Cup</strong></p>
<p>A mini sideline-cooler style can holder for a standard 12 oz can, with the happy blue creature in a green holiday suit, Santa hat and red bow on the front, and red ribs on the grips.</p>
<p>Includes two caps, a handle, spigot and pins. Uses 9 filaments, so it is set up for the X2D with multiple AMS units. The cup plate has a pause at 89 mm to switch blue for yellow.</p>
<p>Plates: cup; lid; handle; spigot + pins; cap.</p>
""",
 "happy_blue": """<p><strong>Happy Blue Creature Cooler Cup</strong></p>
<p>A mini sideline-cooler style can holder for a standard 12 oz can, with a multicolor happy blue creature in a Santa hat on the front and red ribs on the grips.</p>
<p>Includes two caps, a handle, spigot and pins. Uses 9 filaments, so it is set up for the X2D with multiple AMS units.</p>
<p>Plates: cup; cap; handle; spigot + pins; second cap.</p>
""",
 "capybara": """<p><strong>Capybara Cooler Cup</strong></p>
<p>A mini sideline-cooler style can holder for a standard 12 oz can, with a multicolor brown, tan and cream capybara on the front.</p>
<p>Includes two lid designs, a carry handle, handle pins and a spigot. Uses 6 filaments, so it is set up for the X2D.</p>
<p>Plates: cup; lid; pins + spigot; handle; second lid.</p>
""",
 "horn_a1mini": """<p><strong>Horn Texas Football Team Cooler Cup</strong></p>
<p>A cooler cup with bold navy, red and white horn-and-star artwork on a white body, and a matching lid. Set up for the Bambu Lab A1 mini (0.4 nozzle, 0.16mm High Quality).</p>
<p>Includes the lid, a carry handle, handle pins and a spigot.</p>
<p>Plates: cooler cup; lid, pins, handle and spigot.</p>
""",
 "purple_bird_snapin": """<p><strong>Purple Bird Football Cooler Cup - Snap-In Logo</strong></p>
<p>A cooler cup with a separate multicolor bird emblem and a matching round badge inlaid in the cap. The emblem prints flat with top-surface ironing and snaps into the cup.</p>
<p>The cup body prints separately, so you can choose its filament color. The cover shows a lavender example. The set includes a handle, two pins, and a spigot. The cap has a straw opening through the badge.</p>
<p>Plates: cooler cup; lid, pins, handle, and spigot; snap-in logo.</p>
""",
 "basketball_bw": """<p><strong>Texas Basketball Team BW Cooler Cup</strong></p>
<p>A sideline cooler-style can holder with black, white and gray Texas basketball artwork.</p>
<p>Includes two cup colorways, a cap, a carry handle, handle pins and a spigot.</p>
<p>Plates: cup; handle + spigot; cap; pins; second cup colorway.</p>
""",
 "basketball_color": """<p><strong>Texas Basketball Team Color Cooler Cup</strong></p>
<p>A sideline cooler-style can holder with multi-color Texas basketball artwork.</p>
<p>Includes a second cup body, a cap, a carry handle, handle pins and a spigot. Uses 8 filaments, so it is set up for the X2D.</p>
<p>Plates: cup body; spigot; cap and handle pins; second cup body; handle.</p>
""",
}
R_HBG = ["hero_cap", "hero_lid_pins_handle", "front", "left", "right", "back_three_q", "caps_top"]
R_HBS = ["hero_cap", "hero_cap_2", "front", "left", "right", "back_three_q", "caps_top"]
R_CAP = ["hero_lid_1", "hero_cap", "front", "left_profile", "right_profile", "rear_angle", "bathing_lid_detail", "paw_lid_detail"]
R_TEX = ["hero_cup", "front", "back_three_q", "caps_top", "left", "right"]
R_RAV = ["hero_cup", "front", "left", "right", "back_three_q", "caps_top"]
R_SBW = ["hero", "straight_on", "left_profile", "right_profile", "rear_angle", "lid_detail"]
R_SCO = ["hero_cup", "hero_cup_2", "pair_hero", "pair_front", "left", "right", "back_three_q", "caps_top"]
# (group, name, old file, new file, title, desc key, render dir, renders)
JOBS = [
 ("Characters", "Stitch Grinch", "Happy Blue Creature Grinch Cooler Cup X2D.3mf", "Happy Blue Creature Holiday Suit Cooler Cup X2D.3mf",
  "Happy Blue Creature Holiday Suit Cooler Cup", "holiday_suit", r"Happy Blue Creature\Grinch\Drafts", R_HBG),
 ("Characters", "Stitch", "Happy Blue Creature Cooler Cup X2D.3mf", "Happy Blue Creature Cooler Cup X2D.3mf",
  "Happy Blue Creature Cooler Cup", "happy_blue", r"Happy Blue Creature\Standard\Drafts", R_HBS),
 ("Characters", "Capibara", "Capibara Cooler Cup - Final.3mf", "Capybara Cooler Cup X2D.3mf",
  "Capybara Cooler Cup", "capybara", r"Capibara\Drafts", R_CAP),
 ("Teams", "Texans", "Horn Texas Football Team Cooler Cup A1 mini.3mf", "Horn Texas Football Team Cooler Cup A1 mini.3mf",
  "Horn Texas Football Team Cooler Cup", "horn_a1mini", r"Texans\Drafts", R_TEX),
 ("Teams", "Ravens", "Purple Bird Football Cooler Cup - Snap-In Logo X2D.3mf", "Purple Bird Football Cooler Cup - Snap-In Logo X2D.3mf",
  "Purple Bird Football Cooler Cup - Snap-In Logo", "purple_bird_snapin", r"Ravens\Drafts", R_RAV),
 ("Teams", "Spurs BW", "Texas Basketball Team BW Cooler Cup X2D.3mf", "Texas Basketball Team BW Cooler Cup X2D.3mf",
  "Texas Basketball Team BW Cooler Cup", "basketball_bw", r"Spurs BW\Drafts", R_SBW),
 ("Teams", "Spurs BW", "Texas Basketball Team BW Cooler Cup A1 mini.3mf", "Texas Basketball Team BW Cooler Cup A1 mini.3mf",
  "Texas Basketball Team BW Cooler Cup", "basketball_bw", r"Spurs BW\Drafts", R_SBW),
 ("Teams", "Spurs Color", "Texas Basketball Team Color Cooler Cup X2D.3mf", "Texas Basketball Team Color Cooler Cup X2D.3mf",
  "Texas Basketball Team Color Cooler Cup", "basketball_color", r"Spurs Color\Drafts", R_SCO),
]
EXTRA_RETIRE = [("Characters", "Capibara", "Capibara Cooler Cup - Snap-In Logo_x2d_optimized.3mf")]
EXTRA_MOVE = [(os.path.join(B, "Drafts", "Capibara", "Capybara Cooler Cup - Snap-In Logo X2D.3mf"),
               os.path.join(B, "Final", "Characters", "Capibara", "Capybara Cooler Cup - Snap-In Logo X2D.3mf"))]

def final(g, n, f): return os.path.join(B, "Final", g, n, f)
def retired(n, f): return os.path.join(B, "Drafts", n, "retired", f)
def desc_path(n, k): return os.path.join(B, "Drafts", n, "Release", k + ".html")
def refuse(errs):
    for e in errs: print("REFUSED:", e)
    sys.exit(1)

step = sys.argv[1] if len(sys.argv) > 1 else ""
APPLY = "--apply" in sys.argv
if step == "retire":
    plan = [(final(g, n, o), retired(n, o)) for g, n, o, *_ in JOBS] + [(final(g, n, f), retired(n, f)) for g, n, f in EXTRA_RETIRE] + EXTRA_MOVE
    errs = [f"missing {a}" for a, b in plan if not os.path.isfile(a)] + [f"exists {b}" for a, b in plan if os.path.exists(b)]
    if errs: refuse(errs)
    for a, b in plan:
        print(("" if APPLY else "DRY ") + "MOVE", a, "->", b)
        if APPLY: os.makedirs(os.path.dirname(b), exist_ok=True); shutil.move(a, b)
    print(f"RETIRE DONE {len(plan)}" if APPLY else f"DRY RUN {len(plan)}")
elif step == "desc":
    todo = sorted({(n, k) for g, n, o, nw, t, k, *_ in JOBS})
    errs = [f"exists {desc_path(n, k)}" for n, k in todo if os.path.exists(desc_path(n, k))]
    if errs: refuse(errs)
    for n, k in todo:
        p = desc_path(n, k); os.makedirs(os.path.dirname(p), exist_ok=True)
        x = (DESC[k] + FOOT).encode("utf8"); open(p, "wb").write(x)
        print("OK", p, hashlib.sha256(x).hexdigest()[:12])
    print(f"DESC DONE {len(todo)}")
elif step == "release":
    errs = []
    for g, n, o, nw, t, k, rd, rs in JOBS:
        if not os.path.isfile(retired(n, o)): errs.append(f"missing {retired(n, o)} (run retire first)")
        if not os.path.isfile(desc_path(n, k)): errs.append(f"missing {desc_path(n, k)} (run desc first)")
        if os.path.exists(final(g, n, nw)): errs.append(f"exists {final(g, n, nw)}")
        errs += [f"missing render {os.path.join(AD, rd, r + '_logo.png')}" for r in rs if not os.path.isfile(os.path.join(AD, rd, r + "_logo.png"))]
    if errs: refuse(errs)
    bad = 0
    for g, n, o, nw, t, k, rd, rs in JOBS:
        cmd = [sys.executable, "-I", CLEAN, retired(n, o), final(g, n, nw), t, desc_path(n, k)] + [os.path.join(AD, rd, r + "_logo.png") for r in rs]
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")
        lines = [l for l in out.stdout.splitlines() if l.startswith(("WROTE", "DISCREPANCIES", "  -"))]
        if out.returncode or not any(l == "DISCREPANCIES: none" for l in lines):
            bad += 1; lines += [l for l in (out.stdout + out.stderr).splitlines()[-3:]]
        for l in lines: print(l)
    print(f"RELEASE DONE {len(JOBS)}" if not bad else f"RELEASE FAIL {bad} of {len(JOBS)}")
else:
    sys.exit(__doc__)
