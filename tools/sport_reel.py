"""Reel olahraga 1080x1920 (gaya merek: arang + aksen neon), animasi + subtitle karaoke + beat sintetis.

Pemakaian:
  python3 -I tools/voice.py spec.json spec_v.json narasi.wav        # Piper (voice_style komentator)
  python3 -I tools/sport_reel.py spec_v.json reel.mp4 narasi.wav
  (atau narasi ElevenLabs: tools/voice_files.py lalu tools/sport_reel.py)

spec.json:
{
 "sport": "bola" | "basket",          # menentukan warna aksen & garis latar
 "username": "motivasihoki",
 "label": "LIGA INGGRIS · PEKAN 12",  # label kompetisi kecil di atas (default tiap adegan)
 "voice_style": "komentator",
 "scenes": [
  {"type":"hook", "lines":["MAN CITY","CUMA 1 POIN"], "accent":[1], "sub":"dari 4 laga terakhir", "say":"..."},
  {"type":"matchup", "home":["ARS","Arsenal",[150,40,48]], "away":["MCI","Man City",[70,130,190]],
       "big":"23.30 WIB", "sub":"Minggu, 29 Nov · Emirates Stadium", "say":"..."},
  {"type":"bars", "title":"KLASEMEN", "items":[["Arsenal",28],["Man City",22]], "unit":"poin", "note":"...", "say":"..."},
  {"type":"stat", "kicker":"FAKTA 1", "num":"5/5", "lines":["menang di kandang"], "sub":"10 gol, kebobolan 2", "say":"..."},
  {"type":"score", "home":[...], "away":[...], "hs":2, "as":1, "events":[["23'","Saka"],...], "say":"..."},
  {"type":"cta", "lines":["SIAPA MENANG?"], "sub":"Tulis di komentar", "say":"..."}
 ]
}
"dur" & "speech" diisi oleh voice.py / voice_files.py; tanpa narasi, isi "dur" sendiri (subtitle berjalan merata).
"instant": true -> adegan langsung tampil penuh di frame pertama (wajib untuk hook).
v2 (4 Des 2026, permintaan pemilik "harus ada suara, slide jangan terlalu cepat, pakai animasi"):
  - Lapisan gerak AKTIF default ("motion": false untuk mematikan): latar bergeser pelan, partikel, cahaya aksen berdenyut
    ikut beat, adegan masuk geser+pop, zoom pelan (Ken Burns), keluar zoom+fade, bola (gambar sendiri) terbang + kilatan
    di tiap pergantian, efek suara whoosh/impact sintetis.
  - Adegan minimal 3,6 dtk (hook 2,6 dtk); "min_dur" per adegan bisa diisi. Reel ideal 25-35 dtk.
  - WAJIB ada narasi: ElevenLabs Reyy -> tools/voice_files.py; bila unduhan audio gagal -> Piper voice_style "komentator".
Zona aman: teks penting di y 200..1670. Render ~3 dtk per detik video.
Hasil: MP4 H.264/AAC 30 fps + <output>_cover.jpg (adegan "cover_scene", default 1).
"""
import json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sport_common import (WHITE, GREY, DARK, font, accent_for, background, text_w, center, wrap, team_badge)

W, H, FPS, SR = 1080, 1920, 30, 44100
SAFE_TOP, SAFE_BOT = 200, 1670


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    x = max(0.0, min(1.0, x))
    return 1 + 0.12 * math.sin(math.pi * x) if x < 1 else 1.0


def alpha_text(base, xy, s, f, fill, a):
    """Teks dengan transparansi a (0..1)."""
    if a <= 0:
        return
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).text(xy, s, font=f, fill=fill + (int(255 * a),))
    base.alpha_composite(ov)


def header(im, d, label, acc, t):
    a = ease(t / 0.3)
    f = font(34, "Bold")
    tw = text_w(d, label, f)
    x = (W - tw) // 2
    y = 235
    d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + 52], radius=30, outline=acc + (int(200 * a),), width=3)
    alpha_text(im, (x, y - 2), label, f, acc, a)


def footer(im, d, user):
    f = font(34, "pop-m")
    s = "@" + user
    alpha_text(im, ((W - text_w(d, s, f)) // 2, 1590), s, f, GREY, 0.9)


def karaoke(im, d, sc, t, acc):
    say = sc.get("say", "")
    sp = sc.get("speech")
    if not say or not sp:
        return
    words = say.split()
    st, ln = sp
    lens = np.array([len(w) + 1 for w in words], dtype=float)
    starts = st + ln * np.concatenate([[0], np.cumsum(lens)[:-1]]) / lens.sum()
    cur = int(np.searchsorted(starts, t, side="right")) - 1
    if t < st - 0.05:
        cur = -1
    # potong menjadi kelompok <= 5 kata
    groups, g = [], []
    for i, w in enumerate(words):
        g.append(i)
        if len(g) == 5 or w.endswith((".", ",", "?", "!")):
            groups.append(g); g = []
    if g:
        groups.append(g)
    gi = 0
    for k, grp in enumerate(groups):
        if cur >= grp[0]:
            gi = k
    grp = groups[gi]
    f = font(46, "ExtraBold")
    parts = [words[i] for i in grp]
    total = sum(text_w(d, p + " ", f) for p in parts)
    x = (W - total) // 2
    y = 1440
    pad = 22
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([x - pad, y - 14, x + total + pad - 12, y + 64], radius=18, fill=(0, 0, 0, 150))
    im.alpha_composite(ov)
    for i, p in zip(grp, parts):
        col = acc if i == cur else (WHITE if i < cur else (120, 126, 138))
        d.text((x, y), p, font=f, fill=col)
        x += text_w(d, p + " ", f)


def draw_lines(im, d, lines, accent, acc, y0, size, t, stagger=0.12, maxw=920):
    yy = y0
    for i, ln in enumerate(lines):
        f = font(size, "Black")
        sub = wrap(d, ln, f, maxw)
        for s in sub:
            a = ease((t - i * stagger) / 0.3)
            dy = int((1 - a) * 40)
            col = acc if i in accent else WHITE
            alpha_text(im, ((W - text_w(d, s, f)) // 2, yy + dy), s, f, col, a)
            yy += int(size * 1.12)
    return yy


def scene_hook(im, d, sc, t, acc):
    lines = sc["lines"]
    size = sc.get("size", 150)
    n = sum(1 for _ in lines)
    y0 = 760 - n * size * 0.56
    yy = draw_lines(im, d, lines, sc.get("accent", []), acc, int(y0), size, t)
    if sc.get("sub"):
        a = ease((t - 0.35) / 0.3)
        f = font(50, "pop-m")
        for s in wrap(d, sc["sub"], f, 900):
            alpha_text(im, ((W - text_w(d, s, f)) // 2, yy + 30), s, f, GREY, a)
            yy += 64


def scene_matchup(im, d, sc, t, acc):
    for k, (side, cx) in enumerate(((sc["home"], 300), (sc["away"], 780))):
        a = ease((t - 0.1 * k) / 0.35)
        cy = 640
        r = int(150 * (0.6 + 0.4 * a) * pop(t / 0.5))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        team_badge(od, cx, cy, r, side[0], tuple(side[2]) + (int(255 * a),), ring=(255, 255, 255, int(70 * a)))
        im.alpha_composite(ov)
        f = font(44, "Bold")
        alpha_text(im, (cx - text_w(d, side[1], f) // 2, cy + 180), side[1], f, WHITE, a)
    f = font(70, "Black")
    alpha_text(im, ((W - text_w(d, "VS", f)) // 2, 600), "VS", f, acc, ease((t - 0.2) / 0.3))
    a = ease((t - 0.35) / 0.35)
    f = font(150, "Black")
    alpha_text(im, ((W - text_w(d, sc["big"], f)) // 2, 930 + int((1 - a) * 40)), sc["big"], f, WHITE, a)
    if sc.get("sub"):
        f = font(44, "pop-m")
        alpha_text(im, ((W - text_w(d, sc["sub"], f)) // 2, 1120), sc["sub"], f, GREY, ease((t - 0.5) / 0.3))


def scene_bars(im, d, sc, t, acc):
    f = font(64, "Black")
    alpha_text(im, ((W - text_w(d, sc["title"], f)) // 2, 420), sc["title"], f, WHITE, ease(t / 0.3))
    items = sc["items"]
    mx = max(v for _, v in items) * 1.08
    y = 600
    for i, (name, v) in enumerate(items):
        p = ease((t - 0.2 - i * 0.15) / 0.7)
        fn = font(46, "Bold")
        alpha_text(im, (110, y), name, fn, WHITE, ease((t - i * 0.1) / 0.3))
        bw = int(860 * (v / mx) * p)
        col = acc if i == 0 else (120, 128, 142)
        d.rounded_rectangle([110, y + 70, 110 + max(bw, 8), y + 150], radius=16, fill=DARK)
        if bw > 8:
            d.rounded_rectangle([110, y + 70, 110 + bw, y + 150], radius=16, fill=col)
        val = f"{round(v * p):,}".replace(",", ".")
        fv = font(64, "Black")
        unit = " " + sc.get("unit", "") if sc.get("unit") else ""
        alpha_text(im, (110 + max(bw, 8) + 20 if bw < 700 else 110 + bw - text_w(d, val, fv) - 24, y + 76), val,
                   fv, WHITE if bw < 700 else (12, 14, 20), ease((t - 0.2) / 0.3))
        if unit and i == 0:
            fu = font(36, "pop-m")
            alpha_text(im, (110 + text_w(d, name, fn) + 20, y + 8), unit.strip(), fu, GREY, ease(t / 0.3))
        y += 230
    if sc.get("note"):
        fnote = font(54, "Black")
        yy = y + 30
        for s in wrap(d, sc["note"], fnote, 900):
            alpha_text(im, ((W - text_w(d, s, fnote)) // 2, yy), s, fnote, acc, ease((t - 0.9) / 0.3))
            yy += 66


def count_text(num, p):
    """Animasikan angka di dalam teks (mis. '5/5', '28', '1')."""
    out, buf = "", ""
    for ch in num + " ":
        if ch.isdigit():
            buf += ch
        else:
            if buf:
                out += str(round(int(buf) * p))
                buf = ""
            out += ch
    return out.strip()


def scene_stat(im, d, sc, t, acc):
    if sc.get("kicker"):
        f = font(44, "Bold")
        alpha_text(im, ((W - text_w(d, sc["kicker"], f)) // 2, 430), sc["kicker"], f, acc, ease(t / 0.3))
    p = ease((t - 0.1) / 0.8)
    s = count_text(sc["num"], p)
    size = sc.get("size", 300)
    f = font(size, "Black")
    sc_ = pop((t - 0.1) / 0.6)
    tw = text_w(d, s, f)
    alpha_text(im, ((W - tw) // 2, 520 - int((sc_ - 1) * 200)), s, f, WHITE, ease((t - 0.05) / 0.25))
    yy = draw_lines(im, d, sc.get("lines", []), sc.get("accent", []), acc, 520 + int(size * 1.1), 76, t - 0.3)
    if sc.get("sub"):
        f2 = font(48, "pop-m")
        for s2 in wrap(d, sc["sub"], f2, 900):
            alpha_text(im, ((W - text_w(d, s2, f2)) // 2, yy + 24), s2, f2, GREY, ease((t - 0.6) / 0.3))
            yy += 62


def scene_score(im, d, sc, t, acc):
    for k, (side, cx) in enumerate(((sc["home"], 260), (sc["away"], 820))):
        a = ease((t - 0.1 * k) / 0.3)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        team_badge(ImageDraw.Draw(ov), cx, 520, 100, side[0], tuple(side[2]) + (int(255 * a),))
        im.alpha_composite(ov)
        f = font(40, "Bold")
        alpha_text(im, (cx - text_w(d, side[1], f) // 2, 640), side[1], f, WHITE, a)
    p = ease((t - 0.2) / 0.8)
    s = f"{round(sc['hs'] * p)}-{round(sc['as'] * p)}"
    f = font(230, "Black")
    alpha_text(im, ((W - text_w(d, s, f)) // 2, 720), s, f, WHITE, ease((t - 0.1) / 0.3))
    y = 1010
    for i, (mn, who) in enumerate(sc.get("events", [])):
        a = ease((t - 0.6 - i * 0.25) / 0.3)
        fm = font(44, "Black"); fw = font(44, "pop-m")
        alpha_text(im, (200, y), mn, fm, acc, a)
        alpha_text(im, (340, y), who, fw, WHITE, a)
        y += 66


def scene_cta(im, d, sc, t, acc):
    yy = draw_lines(im, d, sc["lines"], sc.get("accent", []), acc, 560, sc.get("size", 120), t)
    if sc.get("sub"):
        f = font(52, "pop-m")
        for s in wrap(d, sc["sub"], f, 900):
            alpha_text(im, ((W - text_w(d, s, f)) // 2, yy + 40), s, f, GREY, ease((t - 0.4) / 0.3))
            yy += 66
    a = ease((t - 0.7) / 0.3)
    f = font(46, "Bold")
    s = "FOLLOW  @" + sc.get("_user", "")
    tw = text_w(d, s, f)
    x = (W - tw) // 2
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([x - 40, yy + 120, x + tw + 40, yy + 220], radius=50, fill=acc + (int(255 * a),))
    im.alpha_composite(ov)
    alpha_text(im, (x, yy + 142), s, f, (12, 14, 20), a)


def scene_quarters(im, d, sc, t, acc):
    """Papan skor per kuarter: {"type":"quarters","title":"...","rows":[["LAL",[30,33,29,37]],["NOP",[35,34,29,25]]],
    "hl":3 (indeks kolom disorot), "note":"..."}; kolom muncul berurutan, total berjalan."""
    if sc.get("title"):
        f = font(64, "Black")
        alpha_text(im, ((W - text_w(d, sc["title"], f)) // 2, 420), sc["title"], f, WHITE, ease(t / 0.3))
    rows = sc["rows"]
    nq = len(rows[0][1])
    x0, cw, y0, rh = 250, 140, 600, 170
    hdr = font(40, "Bold")
    hl = sc.get("hl", -1)
    for q in range(nq):
        lab = f"Q{q + 1}"
        cx = x0 + q * cw + cw // 2
        alpha_text(im, (cx - text_w(d, lab, hdr) // 2, y0), lab, hdr, acc if q == hl else GREY, ease((t - q * 0.18) / 0.3))
    lab = "TOTAL"
    cx = x0 + nq * cw + 90
    alpha_text(im, (cx - text_w(d, lab, hdr) // 2, y0), lab, hdr, GREY, ease(t / 0.3))
    if hl >= 0:
        a = ease((t - hl * 0.18) / 0.3)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        hx = x0 + hl * cw
        ImageDraw.Draw(ov).rounded_rectangle([hx + 8, y0 - 20, hx + cw - 8, y0 + 70 + rh * len(rows)], radius=20,
                                             outline=acc + (int(230 * a),), width=4)
        im.alpha_composite(ov)
    for r, (code, qs) in enumerate(rows):
        y = y0 + 80 + r * rh
        fn = font(60, "Black")
        alpha_text(im, (60, y + 20), code, fn, WHITE, ease(t / 0.3))
        tot = 0
        for q, v in enumerate(qs):
            p = ease((t - 0.2 - q * 0.18) / 0.4)
            tot += v * p
            s = str(round(v * p))
            fq = font(64, "Black")
            cx = x0 + q * cw + cw // 2
            alpha_text(im, (cx - text_w(d, s, fq) // 2, y + 18), s, fq, acc if q == hl else WHITE, ease((t - 0.2 - q * 0.18) / 0.3))
        s = str(round(tot))
        ft = font(80, "Black")
        cx = x0 + nq * cw + 90
        alpha_text(im, (cx - text_w(d, s, ft) // 2, y + 8), s, ft, WHITE, ease(t / 0.3))
    if sc.get("note"):
        fnote = font(54, "Black")
        yy = y0 + 110 + rh * len(rows)
        for s in wrap(d, sc["note"], fnote, 900):
            alpha_text(im, ((W - text_w(d, s, fnote)) // 2, yy), s, fnote, acc, ease((t - 1.0) / 0.3))
            yy += 66


DRAW = {"hook": scene_hook, "matchup": scene_matchup, "bars": scene_bars, "stat": scene_stat,
        "score": scene_score, "cta": scene_cta, "quarters": scene_quarters}


# ---------- lapisan gerak (v2, 4 Des 2026: pemilik minta lebih banyak animasi & tempo lebih pelan) ----------
TIN, TOUT = 0.45, 0.22          # durasi transisi masuk / keluar adegan
MIN_DUR = 3.6                   # adegan minimal 3,6 dtk agar sempat dibaca
BPM = 112


def ball_sprite(sport, r, ang):
    """Bola digambar sendiri (bukan foto): sepak bola (panel) atau basket (garis)."""
    S = r * 2 + 8
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    if sport == "basket":
        d.ellipse([c - r, c - r, c + r, c + r], fill=(235, 110, 20, 255), outline=(40, 20, 10, 255), width=4)
        for k in range(2):
            a = math.radians(ang + 90 * k)
            dx, dy = math.cos(a) * r, math.sin(a) * r
            d.line([c - dx, c - dy, c + dx, c + dy], fill=(40, 20, 10, 255), width=4)
        d.arc([c - r * 1.6, c - r, c - r * 0.2, c + r], -60 + ang, 60 + ang, fill=(40, 20, 10, 255), width=4)
        d.arc([c + r * 0.2, c - r, c + r * 1.6, c + r], 120 + ang, 240 + ang, fill=(40, 20, 10, 255), width=4)
    else:
        d.ellipse([c - r, c - r, c + r, c + r], fill=(245, 247, 250, 255), outline=(30, 30, 30, 255), width=3)
        pr = r * 0.36
        pts = [(c + pr * math.cos(math.radians(ang + 72 * k - 90)), c + pr * math.sin(math.radians(ang + 72 * k - 90))) for k in range(5)]
        d.polygon(pts, fill=(25, 25, 30, 255))
        for k in range(5):
            a = math.radians(ang + 72 * k - 90)
            x1, y1 = c + pr * math.cos(a), c + pr * math.sin(a)
            x2, y2 = c + r * 0.95 * math.cos(a), c + r * 0.95 * math.sin(a)
            d.line([x1, y1, x2, y2], fill=(30, 30, 30, 255), width=3)
    return im


class Motion:
    """Latar bergerak + partikel + cahaya berdenyut ikut beat + bola terbang saat transisi."""

    def __init__(self, sport, acc, seed=1):
        from sport_common import background as bgf
        self.big = bgf(W + 120, H + 120, sport).convert("RGBA")
        self.acc, self.sport = acc, sport
        rng = np.random.default_rng(seed)
        self.parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(20, 70), rng.uniform(0, 6.28))
                      for _ in range(46)]
        # cahaya radial aksen (pra-hitung 6 tingkat)
        g = Image.new("L", (W, H), 0)
        ImageDraw.Draw(g).ellipse([W // 2 - 520, 520, W // 2 + 520, 1480], fill=255)
        g = g.filter(ImageFilter.GaussianBlur(170))
        self.glows = []
        for lv in range(6):
            a = g.point(lambda v, lv=lv: int(v * (0.10 + 0.05 * lv)))
            gl = Image.new("RGBA", (W, H), acc + (0,))
            gl.putalpha(a)
            self.glows.append(gl)
        self.balls = [ball_sprite(sport, 46, a) for a in range(0, 360, 15)]

    def frame(self, T, scene_t):
        ox = int(60 + 50 * math.sin(T * 0.25)); oy = int(60 + 50 * math.cos(T * 0.19))
        im = self.big.crop((ox, oy, ox + W, oy + H))
        beat = 60.0 / BPM
        ph = (T % beat) / beat
        lv = min(5, int(5 * math.exp(-ph * 5)))
        im.alpha_composite(self.glows[lv])
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for x, y, r, sp, phs in self.parts:
            yy = (y - T * sp) % H
            xx = x + 14 * math.sin(T * 0.8 + phs)
            a = int(40 + 50 * (0.5 + 0.5 * math.sin(T * 2 + phs)))
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=self.acc + (a,))
        im.alpha_composite(ov)
        return im

    def transition_fx(self, im, scene_t, idx):
        """Bola melintas + kilatan garis aksen pada awal adegan (kecuali adegan pertama)."""
        if idx == 0 or scene_t > 0.6:
            return
        p = ease(scene_t / 0.6)
        y = 470 if idx % 2 else 1320
        x0, x1 = (-120, W + 120) if idx % 2 else (W + 120, -120)
        x = x0 + (x1 - x0) * p
        yy = y - math.sin(math.pi * p) * 140
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for k in range(1, 7):     # jejak gerak
            q = max(0.0, p - 0.035 * k)
            tx = x0 + (x1 - x0) * q; ty = y - math.sin(math.pi * q) * 140
            r = 40 - 5 * k
            d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=self.acc + (int(120 / k),))
        # garis kilat menyapu
        sx = int(-300 + (W + 600) * ease(scene_t / 0.4))
        d.polygon([(sx, 0), (sx + 90, 0), (sx - 260, H), (sx - 350, H)], fill=(255, 255, 255, int(40 * (1 - scene_t / 0.6))))
        im.alpha_composite(ov)
        b = self.balls[int(scene_t * 40) % len(self.balls)]
        im.alpha_composite(b, (int(x - b.width / 2), int(yy - b.height / 2)))


def render_frame(bg, spec, sc, t, acc, motion=None, T=0.0, idx=0):
    if motion is None:                      # sampul / mode lama: latar statis
        im = bg.copy().convert("RGBA")
    else:
        im = motion.frame(T, t)
    tt = t + (1.5 if sc.get("instant") else 0)
    sc["_user"] = spec.get("username", "")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    DRAW[sc["type"]](layer, ImageDraw.Draw(layer), sc, max(0.0, t - (0.15 if motion and idx else 0)) + (1.5 if sc.get("instant") else 0), acc)
    if motion is not None:
        dur = sc["dur"]
        pin = ease(t / TIN) if idx else 1.0
        pout = ease((t - (dur - TOUT)) / TOUT) if t > dur - TOUT else 0.0
        scale = (0.90 + 0.10 * pin) * (1 + 0.035 * t / dur) * (1 + 0.08 * pout)   # pop masuk + zoom pelan (Ken Burns)
        dx = int((1 - pin) * (W * 0.45) * (1 if idx % 2 else -1))
        alpha = pin * (1 - pout)
        if abs(scale - 1) > 0.002:
            nw, nh = int(W * scale), int(H * scale)
            ly = layer.resize((nw, nh), Image.BILINEAR)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            layer.alpha_composite(ly.crop((max(0, (nw - W) // 2), max(0, (nh - H) // 2), max(0, (nw - W) // 2) + min(W, nw), max(0, (nh - H) // 2) + min(H, nh))),
                                  (max(0, (W - nw) // 2), max(0, (H - nh) // 2)))
        if dx:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.alpha_composite(layer, (dx, 0)) if dx > 0 else sh.alpha_composite(layer.crop((-dx, 0, W, H)), (0, 0))
            layer = sh
        if alpha < 0.999:
            a = layer.getchannel("A").point(lambda v: int(v * alpha))
            layer.putalpha(a)
        im.alpha_composite(layer)
        motion.transition_fx(im, t, idx)
    else:
        im.alpha_composite(layer)
    d = ImageDraw.Draw(im)
    header(im, d, sc.get("label", spec.get("label", "")), acc, tt)
    karaoke(im, d, sc, t, acc)
    footer(im, d, spec.get("username", ""))
    return im.convert("RGB")


def sfx_track(scenes, total):
    """Efek suara sintetis: whoosh tiap pergantian adegan, impact saat angka besar mendarat."""
    n = int(total * SR); out = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(3)
    L = int(0.5 * SR); tw = np.arange(L) / SR
    noise = rng.standard_normal(L).astype(np.float32)
    # whoosh: noise disaring dengan low-pass yang menyapu (perkiraan via rata-rata bergerak bertingkat)
    env = np.sin(np.pi * np.clip(tw / 0.5, 0, 1)) ** 2
    k = np.ones(6) / 6
    wh = np.convolve(noise, k, "same") * env * 0.5
    wh += np.sin(2 * np.pi * (300 + 900 * tw) * tw) * env * 0.08
    Li = int(0.6 * SR); ti = np.arange(Li) / SR
    imp = (np.sin(2 * np.pi * (42 + 70 * np.exp(-ti * 18)) * ti) * np.exp(-ti * 7) * 0.9
           + rng.standard_normal(Li) * np.exp(-ti * 40) * 0.25)
    t = 0.0
    for i, sc in enumerate(scenes):
        if i:
            s = int(max(0, t - 0.15) * SR); e = min(n, s + L); out[s:e] += wh[:e - s]
        if sc["type"] in ("hook", "stat", "score", "cta"):
            s = int((t + (0.25 if i else 0.0)) * SR); e = min(n, s + Li); out[s:e] += imp[:e - s] * 0.8
        t += sc["dur"]
    return out

def synth_music(total, bpm=118, seed=1):
    """Beat ringan sintetis (kick, hi-hat, bass) — bebas hak cipta."""
    n = int(total * SR)
    out = np.zeros(n, dtype=np.float32)
    beat = 60.0 / bpm
    tk = np.arange(int(0.25 * SR)) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 12)
    rng = np.random.default_rng(seed)
    th = np.arange(int(0.05 * SR)) / SR
    hat = rng.standard_normal(len(th)) * np.exp(-th * 90) * 0.25
    roots = [55.0, 55.0, 43.65, 49.0]
    i = 0
    while i * beat < total:
        s = int(i * beat * SR)
        e = min(n, s + len(kick)); out[s:e] += kick[:e - s] * 0.9
        s2 = int((i + 0.5) * beat * SR)
        if s2 < n:
            e2 = min(n, s2 + len(hat)); out[s2:e2] += hat[:e2 - s2]
        f0 = roots[(i // 4) % 4]
        tb = np.arange(int(beat * SR)) / SR
        bass = np.sin(2 * np.pi * f0 * tb) * np.exp(-tb * 3) * 0.35
        e3 = min(n, s + len(bass)); out[s:e3] += bass[:e3 - s]
        i += 1
    fade = int(0.8 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / (np.abs(out).max() + 1e-9)


def read_wav(p):
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ac", "1", "-ar", str(SR), tmp], check=True)
    with wave.open(tmp) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
    os.remove(tmp)
    return x


def main(spec_path, out, voice=None):
    spec = json.load(open(spec_path))
    acc = accent_for(spec.get("sport", "bola"))
    bg = background(W, H, spec.get("sport", "bola"))
    scenes = spec["scenes"]
    for sc in scenes:
        sc.setdefault("dur", 3.0)
        if spec.get("motion", True):
            sc["dur"] = max(sc["dur"], sc.get("min_dur", MIN_DUR if sc["type"] != "hook" else 2.6))
        if not voice and sc.get("say") and not sc.get("speech"):
            sc["speech"] = [0.15, max(0.5, sc["dur"] - 0.5)]   # tanpa narasi: subtitle berjalan merata
    total = sum(sc["dur"] for sc in scenes)
    tmpd = tempfile.mkdtemp()
    # audio
    music = synth_music(total, bpm=BPM, seed=spec.get("seed", 1))
    mix = music * (0.10 if voice else 0.25)
    if spec.get("motion", True):
        mix += sfx_track(scenes, total) * (0.22 if voice else 0.35)
    if voice:
        v = read_wav(voice)[:len(mix)]
        mix[:len(v)] += v * 0.95
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.89   # puncak ±-1 dB
    wav = os.path.join(tmpd, "a.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    # video
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    motion = Motion(spec.get("sport", "bola"), acc, spec.get("seed", 1)) if spec.get("motion", True) else None
    T = 0.0
    for idx, sc in enumerate(scenes):
        nf = int(round(sc["dur"] * FPS))
        for k in range(nf):
            p.stdin.write(render_frame(bg, spec, sc, k / FPS, acc, motion, T + k / FPS, idx).tobytes())
        T += nf / FPS
    p.stdin.close(); p.wait()
    ci = spec.get("cover_scene", 1)
    cs = dict(scenes[ci]); cs.pop("say", None); cs["dur"] = 99
    render_frame(bg, spec, cs, 5.0, acc, Motion(spec.get("sport", "bola"), acc) if motion else None, 1.0, 0).save(os.path.splitext(out)[0] + "_cover.jpg", quality=92)
    print("ok", out, f"{total:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
