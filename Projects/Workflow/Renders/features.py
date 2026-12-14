"""Hero ad with a TryCatch-style feature panel (dark navy card, cyan->purple gradient icons, like the banner).
The finished render shrinks to the left, its own blurred set fills the gap, the panel goes on the right.
usage: python -I features.py <in.png> <out.png> [--items <json file>] [--side r|l]
Default items = digital download / tested Bambu / customize colors / 3MF / commercial use (no "quick print")."""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ICONS = r"C:\Windows\Fonts\SegoeIcons.ttf"
BOLD, REG = r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\segoeui.ttf"
CYAN, BLUE, PURPLE = (0, 200, 245), (0, 110, 230), (120, 40, 230)
NAVY = (8, 12, 40)
ITEMS = [
    ["\uE896", "DIGITAL DOWNLOAD ONLY", "No physical product will be shipped."],
    ["\uE749", "TESTED & READY TO PRINT", "Tested on Bambu Lab printers."],
    ["\uE790", "CUSTOMIZE COLORS", "Pick any filament colors you like."],
    ["3MF", "INCLUDES 3MF FILES", "Plates + settings, ready to slice."],
    ["\uE719", "COMMERCIAL USE ALLOWED", "Print and sell the items you make."],
]


def font(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f


def gradient(w, h, c0=CYAN, c1=PURPLE, diag=True):
    g = Image.new("RGB", (w, h))
    px = g.load()
    for y in range(h):
        for x in range(w):
            t = ((x / max(w - 1, 1)) * 0.7 + (y / max(h - 1, 1)) * 0.3) if diag else x / max(w - 1, 1)
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))
    return g


def paint(base, mask, xy, glow=0):
    """Fill mask (L) with the cyan->purple gradient at xy, optional soft glow behind."""
    w, h = mask.size
    if glow:
        gl = Image.new("RGBA", base.size, (0, 0, 0, 0))
        gm = Image.new("L", base.size, 0); gm.paste(mask, xy)
        gm = gm.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.8))
        col = Image.new("RGBA", base.size, CYAN + (0,)); col.putalpha(gm)
        base.alpha_composite(col)
    g = gradient(w, h).convert("RGBA"); g.putalpha(mask)
    base.alpha_composite(g, xy)


def text_mask(txt, f, pad=4):
    l, t, r, b = f.getbbox(txt)
    m = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), txt, font=f, fill=255)
    return m


def product_box(src, W, H):
    """Product bbox from the render's fg layer (..\\layers\\<name>_fg.png, alpha); fallback = middle 70%."""
    n = os.path.splitext(os.path.basename(src))[0]
    fg = os.path.join(os.path.dirname(os.path.dirname(src)), "layers", f"{n}_fg.png")
    if os.path.exists(fg):
        a = Image.open(fg).convert("RGBA").getchannel("A").point(lambda v: 255 if v > 20 else 0)
        if a.size == (W, H) and a.getbbox(): return a.getbbox()
    return (int(W * 0.15), int(H * 0.15), int(W * 0.85), int(H * 0.95))


def edge_fill(im):
    """Set-only background: per row, blend the leftmost and rightmost 6% colors across, then blur (no product ghost)."""
    W, H = im.size; e = max(4, W // 16)
    sm = im.convert("RGB").resize((64, H // 4))
    L = sm.crop((0, 0, max(1, 64 * e // W), sm.height)).resize((1, sm.height), Image.BOX)
    R = sm.crop((64 - max(1, 64 * e // W), 0, 64, sm.height)).resize((1, sm.height), Image.BOX)
    row = Image.new("RGB", (64, sm.height)); p = row.load(); lp, rp = L.load(), R.load()
    for y in range(sm.height):
        for x in range(64):
            t = x / 63; p[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(lp[0, y], rp[0, y]))
    return row.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(W // 60)).convert("RGBA")


def compose(src, out, items=ITEMS, side="r"):
    im = Image.open(src).convert("RGBA"); W, H = im.size
    pw, m = int(W * 0.40), int(W * 0.03)
    # 1. product (with its local set + shadow) moved/shrunk into the free side; set-only fill behind, feathered seam
    bx0, by0, bx1, by1 = product_box(src, W, H)
    pad = int(W * 0.06)
    cx0, cy0, cx1, cy1 = max(0, bx0 - pad), max(0, by0 - pad), min(W, bx1 + pad), min(H, by1 + pad)
    area_w, area_h = W - pw - 2 * m, H - 2 * m
    S = min(1.0, area_w / (cx1 - cx0), area_h / (cy1 - cy0))
    crop = im.crop((cx0, cy0, cx1, cy1)); crop = crop.resize((int(crop.width * S), int(crop.height * S)), Image.LANCZOS)
    canvas = edge_fill(im)
    ax0 = m if side == "r" else pw + m
    ox = int(ax0 + (area_w - crop.width) / 2)
    oy = int(min(H - crop.height, (cy0 * S + (H - crop.height)) / 2 + (H - (cy1 - cy0) * S) * 0.15))
    fm = Image.new("L", crop.size, 0); F = int(pad * S * 0.9)
    ImageDraw.Draw(fm).rounded_rectangle((F, F, crop.width - F, crop.height - F), F, fill=255)
    fm = fm.filter(ImageFilter.GaussianBlur(F / 2.2))
    canvas.paste(crop, (ox, oy), fm)
    # 2. panel geometry
    px0 = W - pw - m if side == "r" else m
    head_h, row_h = int(H * 0.085), int(H * 0.118)
    ph = head_h + row_h * len(items) + int(H * 0.02)
    py0 = (H - ph) // 2  # centered top to bottom
    rad = int(W * 0.022)
    # shadow + navy card + gradient border
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((px0 + 8, py0 + 14, px0 + pw + 8, py0 + ph + 14), rad, fill=(0, 0, 0, 150))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    bw = max(3, W // 500)
    border = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(border).rounded_rectangle((0, 0, pw - 1, ph - 1), rad, fill=255)
    paint(canvas, border, (px0, py0))
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((px0 + bw, py0 + bw, px0 + pw - bw, py0 + ph - bw), rad - bw, fill=NAVY + (244,))
    canvas.alpha_composite(card)
    # 3. header: "WHAT YOU GET" white/cyan/purple, spaced, with gradient rules
    fh = font(BOLD, int(H * 0.030), "Bold")
    parts = [("WHAT ", (255, 255, 255)), ("YOU ", CYAN), ("GET", (175, 90, 255))]
    sp = int(H * 0.006)
    def spaced_w(s): return sum(fh.getlength(c) + sp for c in s)
    tw = sum(spaced_w(s) for s, _ in parts) - sp
    x = px0 + (pw - tw) / 2; y = py0 + (head_h - fh.size) / 2 - 2
    dr = ImageDraw.Draw(canvas)
    for s, c in parts:
        for ch in s:
            dr.text((x, y), ch, font=fh, fill=c); x += fh.getlength(ch) + sp
    ry = int(py0 + head_h / 2 + 2)
    for x0, x1 in ((px0 + m, px0 + (pw - tw) / 2 - m * 0.6), (px0 + (pw + tw) / 2 + m * 0.6, px0 + pw - m)):
        if x1 > x0:
            lm = Image.new("L", (int(x1 - x0), 3), 255); paint(canvas, lm, (int(x0), ry))
    # 4. rows: gradient icon (glow), white title, soft-blue subtitle, thin dividers
    icx = px0 + int(pw * 0.13); tx = px0 + int(pw * 0.25); room = px0 + pw - m * 0.8 - tx
    fi = font(ICONS, int(row_h * 0.46))
    ts, ss = row_h * 0.235, row_h * 0.185          # shrink title/subtitle sizes together until every line fits
    while True:
        ft, fs = font(BOLD, int(ts), "Bold"), font(REG, int(ss))
        if max(max(ft.getlength(t), fs.getlength(s)) for _, t, s in items) <= room or ts < 10: break
        ts *= 0.96; ss *= 0.96
    for i, (ic, title, sub) in enumerate(items):
        y0 = py0 + head_h + i * row_h
        if i:
            dv = Image.new("RGBA", (pw - 2 * m, 2), (120, 140, 255, 60)); canvas.alpha_composite(dv, (px0 + m, y0))
        if ic == "3MF":   # file outline with "3MF" inside
            s = int(row_h * 0.52); mk = Image.new("L", (int(s * 0.82), s), 0); dm = ImageDraw.Draw(mk)
            lw = max(3, s // 14); fo = s // 4
            dm.polygon([(0, 0), (mk.width - fo, 0), (mk.width - 1, fo), (mk.width - 1, s - 1), (0, s - 1)], fill=255)
            dm.polygon([(lw, lw), (mk.width - fo - lw // 2, lw), (mk.width - 1 - lw, fo + lw // 2), (mk.width - 1 - lw, s - 1 - lw), (lw, s - 1 - lw)], fill=0)
            t3 = text_mask("3MF", font(BOLD, int(s * 0.30), "Bold"), 0)
            mk.paste(255, (int((mk.width - t3.width) / 2), int(s * 0.55 - t3.height / 2)), t3)
        else:
            mk = text_mask(ic, fi)
        paint(canvas, mk, (int(icx - mk.width / 2), int(y0 + row_h / 2 - mk.height / 2)), glow=int(row_h * 0.09))
        dr = ImageDraw.Draw(canvas)
        dr.text((tx, y0 + row_h * 0.20), title, font=ft, fill=(255, 255, 255))
        dr.text((tx, y0 + row_h * 0.53), sub, font=fs, fill=(170, 190, 235))
    canvas.convert("RGB").save(out); print("WROTE", out)


if __name__ == "__main__":
    a = sys.argv[1:]; items, side = ITEMS, "r"
    if "--items" in a: i = a.index("--items"); items = json.load(open(a[i + 1], encoding="utf-8")); del a[i:i + 2]
    if "--side" in a: i = a.index("--side"); side = a[i + 1]; del a[i:i + 2]
    compose(a[0], a[1], items, side)
