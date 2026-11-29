"""Bagian bersama untuk visual olahraga (gaya merek): warna, font, latar lapangan/ring, util teks.

Dipakai oleh tools/sport_reel.py, tools/sport_story.py, tools/sport_card.py.
Semua visual digambar sendiri (tanpa logo, foto, atau grafis siaran).
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = (12, 14, 20)
GREEN = (0, 230, 118)      # aksen sepak bola
ORANGE = (255, 122, 0)     # aksen basket
WHITE = (245, 247, 250)
GREY = (160, 168, 180)
DARK = (30, 34, 44)

MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
POP_B = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
POP_M = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_cache = {}


def font(size, weight="ExtraBold"):
    """weight: ExtraBold/Black/Bold (Montserrat) atau 'pop-b' / 'pop-m' (Poppins)."""
    key = (size, weight)
    if key not in _cache:
        if weight == "pop-b":
            f = ImageFont.truetype(POP_B, size)
        elif weight == "pop-m":
            f = ImageFont.truetype(POP_M, size)
        else:
            f = ImageFont.truetype(MONT, size)
            try:
                f.set_variation_by_name(weight)
            except Exception:
                pass
        _cache[key] = f
    return _cache[key]


def accent_for(sport):
    return ORANGE if sport == "basket" else GREEN


def background(w, h, sport="bola"):
    """Latar hitam-arang + garis lapangan (bola) atau ring/lapangan basket (basket) sangat samar."""
    im = Image.new("RGB", (w, h), BG)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    c = (255, 255, 255, 16)
    lw = 4
    m = 70
    d.rectangle([m, m, w - m, h - m], outline=c, width=lw)
    d.line([m, h // 2, w - m, h // 2], fill=c, width=lw)
    r = int(w * 0.17)
    d.ellipse([w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r], outline=c, width=lw)
    if sport == "basket":
        # area kunci + busur tiga angka di atas & bawah
        for top in (True, False):
            y0 = m if top else h - m
            sgn = 1 if top else -1
            kw, kh = int(w * 0.30), int(h * 0.20)
            d.rectangle([w // 2 - kw // 2, min(y0, y0 + sgn * kh), w // 2 + kw // 2, max(y0, y0 + sgn * kh)], outline=c, width=lw)
            R = int(w * 0.40)
            box = [w // 2 - R, y0 - R, w // 2 + R, y0 + R]
            d.arc(box, 0 if top else 180, 180 if top else 360, fill=c, width=lw)
    else:
        bw, bh = int(w * 0.55), int(h * 0.12)
        sw, sh = int(w * 0.26), int(h * 0.045)
        d.rectangle([w // 2 - bw // 2, m, w // 2 + bw // 2, m + bh], outline=c, width=lw)
        d.rectangle([w // 2 - sw // 2, m, w // 2 + sw // 2, m + sh], outline=c, width=lw)
        d.rectangle([w // 2 - bw // 2, h - m - bh, w // 2 + bw // 2, h - m], outline=c, width=lw)
        d.rectangle([w // 2 - sw // 2, h - m - sh, w // 2 + sw // 2, h - m], outline=c, width=lw)
    # vignette lembut
    vg = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vg)
    for i in range(40):
        a = int(90 * (i / 40) ** 2)
        vd.rectangle([i * 6, i * 6, w - i * 6, h - i * 6], outline=255 - a)
    vg = vg.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(im, Image.new("RGB", (w, h), (6, 7, 10)), vg)
    im.paste(ov, (0, 0), ov)
    return im


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def center(d, y, s, f, fill, w=1080):
    d.text(((w - text_w(d, s, f)) // 2, y), s, font=f, fill=fill)


def wrap(d, s, f, maxw):
    out, cur = [], ""
    for wd in s.split():
        t = (cur + " " + wd).strip()
        if text_w(d, t, f) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = wd
    if cur:
        out.append(cur)
    return out


def team_badge(d, cx, cy, r, initials, color, ring=None):
    """Tim diwakili lingkaran warna netral + inisial (bukan lambang asli)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=ring or (255, 255, 255, 60), width=6)
    f = font(int(r * 0.62))
    tw = text_w(d, initials, f)
    b = d.textbbox((0, 0), initials, font=f)
    d.text((cx - tw // 2 - b[0], cy - (b[3] + b[1]) // 2), initials, font=f, fill=WHITE)
