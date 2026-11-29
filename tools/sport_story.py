"""Story jadwal laga 1080x1920 (gaya merek).

Pemakaian: python3 -I tools/sport_story.py spec.json out.jpg
spec.json:
{"sport":"bola","username":"motivasihoki","label":"LIGA INGGRIS","title":["JADWAL","MALAM INI"],
 "date":"Minggu, 29 November 2026",
 "matches":[["19.00","Everton","Liverpool"], ["23.30","Arsenal","Man City",true]],   # true = disorot
 "foot":"Semua jam dalam WIB"}
Zona aman: isi di y 200..1670.
"""
import json, os, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sport_common import WHITE, GREY, DARK, font, accent_for, background, text_w, center

W, H = 1080, 1920


def main(spec_path, out):
    s = json.load(open(spec_path))
    acc = accent_for(s.get("sport", "bola"))
    im = background(W, H, s.get("sport", "bola")).convert("RGBA")
    d = ImageDraw.Draw(im)
    f = font(34, "Bold")
    lab = s.get("label", "")
    tw = text_w(d, lab, f)
    d.rounded_rectangle([(W - tw) // 2 - 26, 223, (W + tw) // 2 + 26, 287], radius=30, outline=acc, width=3)
    center(d, 233, lab, f, acc)
    y = 330
    for i, t in enumerate(s["title"]):
        center(d, y, t, font(110, "Black"), acc if i == 1 else WHITE)
        y += 120
    center(d, y + 10, s.get("date", ""), font(42, "pop-m"), GREY)
    y += 110
    n = len(s["matches"])
    rh = min(150, int((1490 - y) / max(n, 1)))
    for m in s["matches"]:
        hi = len(m) > 3 and m[3]
        box = [70, y, W - 70, y + rh - 22]
        d.rounded_rectangle(box, radius=26, fill=(24, 28, 38) if not hi else (18, 52, 36),
                            outline=acc if hi else (40, 46, 58), width=4 if hi else 2)
        cy = (box[1] + box[3]) // 2
        ft = font(52, "Black")
        d.text((110, cy - 32), m[0], font=ft, fill=acc)
        fn = font(44 if not hi else 46, "Bold")
        txt = f"{m[1]}  vs  {m[2]}"
        while text_w(d, txt, fn) > 640 and fn.size > 30:
            fn = font(fn.size - 2, "Bold")
        d.text((330, cy - 28), txt, font=fn, fill=WHITE)
        y += rh
    center(d, y + 20, s.get("foot", ""), font(38, "pop-m"), GREY)
    center(d, 1590, "@" + s.get("username", ""), font(34, "pop-m"), GREY)
    im.convert("RGB").save(out, quality=92)
    print("ok", out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
