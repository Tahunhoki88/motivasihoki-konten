"""Slide feed/carousel 1080x1350 (gaya merek) untuk "Hasil Semalam", klasemen, fakta.

Pemakaian: python3 -I tools/sport_card.py spec.json outdir/
spec.json: {"username":"motivasihoki", "slides":[ {...}, ... ]}  -> outdir/slide_01.jpg dst.
Jenis slide ("type"):
 - cover : {"sport","label","title":[baris,..],"date","home":[nama,inisial],"away":[..],"score":"2-2","note"}
 - match : {"sport","label","home":[nama,inisial],"away":[..],"score","goals":[["34'","Haaland","away"],..],"note","note2"}
           goals side: "home"/"away"; menit boleh "" atau teks bebas.
 - list  : {"sport","label","title","rows":[["Everton","1-1","Liverpool","catatan kecil"],..],"note"}
 - fact  : {"sport","label","title":[..],"bullets":[..],"cta"}
Tim = lingkaran warna netral + inisial (tanpa logo). Semua teks penting di y 90..1260.
"""
import json, os, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sport_common import WHITE, GREY, DARK, font, accent_for, background, text_w, center, wrap, team_badge

W, H = 1080, 1350
NEUTRAL = [(44, 52, 68), (58, 50, 70)]


def fit(d, s, weight, size, maxw, minsize=24):
    f = font(size, weight)
    while text_w(d, s, f) > maxw and size > minsize:
        size -= 2
        f = font(size, weight)
    return f


def label(d, s, acc, y=95):
    f = font(30, "Bold")
    tw = text_w(d, s, f)
    d.rounded_rectangle([(W - tw) // 2 - 24, y, (W + tw) // 2 + 24, y + 56], radius=28, outline=acc, width=3)
    center(d, y + 9, s, f, acc)


def footer(d, user, page, total):
    center(d, 1262, "@" + user, font(30, "pop-m"), GREY)
    if total > 1:
        t = f"{page}/{total}"
        d.text((W - 80 - text_w(d, t, font(26, "pop-m")), 1265), t, font=font(26, "pop-m"), fill=(110, 118, 130))


def scoreline(d, y, home, away, score, acc, r=95):
    team_badge(d, 210, y, r, home[1], NEUTRAL[0])
    team_badge(d, W - 210, y, r, away[1], NEUTRAL[1])
    fs = font(170, "Black")
    center(d, y - 112, score, fs, WHITE)
    for cx, nm in ((210, home[0]), (W - 210, away[0])):
        f = fit(d, nm, "Bold", 38, 330)
        d.text((cx - text_w(d, nm, f) // 2, y + r + 22), nm, font=f, fill=WHITE)


def slide_cover(d, s, acc):
    label(d, s["label"], acc)
    y = 190
    for i, t in enumerate(s["title"]):
        center(d, y, t, fit(d, t, "Black", 118, 960), acc if i == len(s["title"]) - 1 else WHITE)
        y += 128
    center(d, y + 6, s["date"], font(40, "pop-m"), GREY)
    d.line([300, y + 90, W - 300, y + 90], fill=(50, 56, 70), width=3)
    scoreline(d, y + 300, s["home"], s["away"], s["score"], acc)
    yy = y + 480
    for ln in wrap(d, s.get("note", ""), font(44, "Bold"), 900):
        center(d, yy, ln, font(44, "Bold"), acc)
        yy += 58


def slide_match(d, s, acc):
    label(d, s["label"], acc)
    scoreline(d, 380, s["home"], s["away"], s["score"], acc)
    y = 580
    d.rounded_rectangle([70, y, W - 70, y + 90 + 78 * len(s["goals"])], radius=28, fill=(22, 26, 36), outline=(40, 46, 58), width=2)
    center(d, y + 24, "PENCETAK GOL", font(30, "Bold"), GREY)
    y += 90
    for mn, who, side in s["goals"]:
        fm = font(44, "Black")
        fw = fit(d, who, "Bold", 42, 520)
        if side == "home":
            d.text((110, y), mn, font=fm, fill=acc)
            d.text((110 + 150, y + 2), who, font=fw, fill=WHITE)
        else:
            tw = text_w(d, mn, fm)
            d.text((W - 110 - tw, y), mn, font=fm, fill=acc)
            d.text((W - 110 - 150 - text_w(d, who, fw), y + 2), who, font=fw, fill=WHITE)
        y += 78
    y += 40
    for key, col, sz in (("note", WHITE, 42), ("note2", GREY, 36)):
        for ln in wrap(d, s.get(key, ""), font(sz, "Bold" if key == "note" else "pop-m"), 920):
            center(d, y, ln, font(sz, "Bold" if key == "note" else "pop-m"), col)
            y += sz + 16
        y += 10


def slide_list(d, s, acc):
    label(d, s["label"], acc)
    center(d, 180, s["title"], fit(d, s["title"], "Black", 72, 940), WHITE)
    y = 300
    n = len(s["rows"])
    rh = min(190, int(840 / max(n, 1)))
    for row in s["rows"]:
        h1, sc, a1 = row[0], row[1], row[2]
        sub = row[3] if len(row) > 3 else ""
        d.rounded_rectangle([70, y, W - 70, y + rh - 20], radius=24, fill=(22, 26, 36), outline=(40, 46, 58), width=2)
        cy = y + (rh - 20) // 2 - (16 if sub else 0)
        fs = font(64, "Black")
        sw = text_w(d, sc, fs)
        d.text(((W - sw) // 2, cy - 40), sc, font=fs, fill=acc)
        fn = fit(d, h1, "Bold", 40, 330)
        d.text(((W - sw) // 2 - 30 - text_w(d, h1, fn), cy - 24), h1, font=fn, fill=WHITE)
        fn = fit(d, a1, "Bold", 40, 330)
        d.text(((W + sw) // 2 + 30, cy - 24), a1, font=fn, fill=WHITE)
        if sub:
            f = fit(d, sub, "pop-m", 30, 900)
            center(d, cy + 38, sub, f, GREY)
        y += rh
    if s.get("note"):
        for ln in wrap(d, s["note"], font(38, "Bold"), 920):
            center(d, y + 10, ln, font(38, "Bold"), WHITE)
            y += 52


def slide_fact(d, s, acc):
    label(d, s["label"], acc)
    y = 190
    for i, t in enumerate(s["title"]):
        center(d, y, t, fit(d, t, "Black", 96, 960), acc if i == len(s["title"]) - 1 else WHITE)
        y += 108
    y += 30
    for b in s["bullets"]:
        lines = wrap(d, b, font(42, "Bold"), 840)
        d.ellipse([90, y + 16, 112, y + 38], fill=acc)
        for ln in lines:
            d.text((140, y), ln, font=font(42, "Bold"), fill=WHITE)
            y += 56
        y += 34
    if s.get("cta"):
        y = max(y + 10, 1040)
        d.rounded_rectangle([110, y, W - 110, y + 150], radius=34, fill=acc)
        lines = wrap(d, s["cta"], font(40, "Black"), 780)
        yy = y + 75 - 26 * len(lines)
        for ln in lines:
            center(d, yy, ln, font(40, "Black"), (12, 14, 20))
            yy += 52


def main(spec_path, outdir):
    spec = json.load(open(spec_path))
    os.makedirs(outdir, exist_ok=True)
    tot = len(spec["slides"])
    paths = []
    for i, s in enumerate(spec["slides"], 1):
        sport = s.get("sport", "bola")
        acc = accent_for(sport)
        im = background(W, H, sport).convert("RGBA")
        d = ImageDraw.Draw(im)
        {"cover": slide_cover, "match": slide_match, "list": slide_list, "fact": slide_fact}[s["type"]](d, s, acc)
        footer(d, spec.get("username", "motivasihoki"), i, tot)
        p = os.path.join(outdir, f"slide_{i:02d}.jpg")
        im.convert("RGB").save(p, quality=92)
        paths.append(p)
    print("\n".join(paths))


if __name__ == "__main__":
    main(*sys.argv[1:3])
