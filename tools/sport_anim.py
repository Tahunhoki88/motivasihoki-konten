"""Replay animasi 2D (digambar sendiri, bebas hak cipta): gol sepak bola tampak samping.

Pemakaian:
  python3 -I tools/sport_anim.py goal.json out.mp4
goal.json:
{
 "username": "motivasihoki",
 "label": "CONTOH · REPLAY ANIMASI",
 "kicker": "MENIT 88'",                   # teks kecil di atas (menit / konteks)
 "scorer": {"name": "PENYERANG", "num": "9", "color": [200, 40, 50], "short": [240,240,240]},
 "keeper": {"color": [230, 200, 40]},
 "shot": "luar_kotak" | "dalam_kotak",     # posisi tendangan
 "target": "atas" | "bawah",               # pojok atas / bawah
 "caption": "Tendangan luar kotak",        # teks setelah GOL
 "voice": true,                            # narasi Piper (voice_style komentator)
 "lines": [[0.3, "Bola dikuasai di depan kotak penalti."], [2.3, "Tendangan keras!"], [3.6, "Gol! Masuk pojok atas!"]]
}
Aturan: figur generik (tanpa wajah/ciri pemain asli, tanpa logo). Gerakan hanya mengikuti fakta yang tertulis di sumber.
"""
import json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sport_common import WHITE, GREY, GREEN, font, text_w, background
import sport_reel as SR_

W, H, FPS, SR = 1080, 1920, 30, 44100
GROUND = 1300
SKIN = (176, 132, 100)
DUR = 8.0


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def lerp(a, b, p):
    return a + (b - a) * p


# ---------------- figur pemain ----------------
def figure_points(hx, hy, Hh, pose, face=1, rot=0.0):
    """pose: lean, l1(thigh), s1(shin abs), l2, s2, a1(upper), f1(fore abs), a2, f2 (radian, 0 = lurus ke bawah, + = ke depan)."""
    T, Lt, Ls, Ua, Fa = 0.30 * Hh, 0.25 * Hh, 0.25 * Hh, 0.15 * Hh, 0.14 * Hh
    P = {"hip": (0.0, 0.0)}
    lean = pose.get("lean", 0.1)
    P["neck"] = (T * math.sin(lean), -T * math.cos(lean))
    P["head"] = (P["neck"][0] + 0.09 * Hh * math.sin(lean), P["neck"][1] - 0.09 * Hh * math.cos(lean))
    for k in ("1", "2"):
        a, s = pose["l" + k], pose["s" + k]
        P["knee" + k] = (Lt * math.sin(a), Lt * math.cos(a))
        P["foot" + k] = (P["knee" + k][0] + Ls * math.sin(s), P["knee" + k][1] + Ls * math.cos(s))
        sh = (P["neck"][0] * 0.92, P["neck"][1] * 0.92)
        P["sh" + k] = sh
        a, f = pose["a" + k], pose["f" + k]
        P["elb" + k] = (sh[0] + Ua * math.sin(a), sh[1] + Ua * math.cos(a))
        P["hand" + k] = (P["elb" + k][0] + Fa * math.sin(f), P["elb" + k][1] + Fa * math.cos(f))
    out = {}
    cr, sr = math.cos(rot), math.sin(rot)
    for k, (x, y) in P.items():
        x *= face
        out[k] = (hx + x * cr - y * sr, hy + x * sr + y * cr)
    return out


def draw_figure(d, P, Hh, jersey, shorts, num, back_dark=0.7, sock=None):
    w = max(4, int(0.075 * Hh))
    dk = lambda c: tuple(int(v * back_dark) for v in c)
    sock = sock or jersey
    # tungkai/lengan belakang (2) lebih gelap
    d.line([P["sh2"], P["elb2"], P["hand2"]], fill=dk(SKIN), width=int(w * 0.8), joint="curve")
    d.line([P["hip"], P["knee2"]], fill=dk(shorts), width=w)
    d.line([P["knee2"], P["foot2"]], fill=dk(sock), width=int(w * 0.85))
    for k in ("knee2", "foot2", "hand2"):
        x, y = P[k]; r = w * 0.45
        d.ellipse([x - r, y - r, x + r, y + r], fill=dk(sock if k != "hand2" else SKIN))
    # badan
    hx, hy = P["hip"]; nx, ny = P["neck"]
    d.line([P["hip"], P["neck"]], fill=jersey, width=int(w * 2.1))
    for (x, y) in (P["hip"], P["neck"]):
        r = w * 1.05; d.ellipse([x - r, y - r, x + r, y + r], fill=jersey)
    d.line([P["hip"], P["knee1"]], fill=shorts, width=w)
    d.line([P["knee1"], P["foot1"]], fill=sock, width=int(w * 0.85))
    for k in ("knee1",):
        x, y = P[k]; r = w * 0.45; d.ellipse([x - r, y - r, x + r, y + r], fill=sock)
    fx, fy = P["foot1"]; r = w * 0.55
    d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(30, 30, 34))
    fx, fy = P["foot2"]; d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(20, 20, 24))
    # kepala
    x, y = P["head"]; r = 0.085 * Hh
    d.ellipse([x - r, y - r, x + r, y + r], fill=SKIN)
    d.chord([x - r, y - r, x + r, y + r * 0.2], 180, 360, fill=(40, 30, 26))
    # nomor punggung
    if num:
        f = font(int(Hh * 0.11), "Black")
        cx, cy = (hx + nx) / 2, (hy + ny) / 2
        d.text((cx - text_w(d, num, f) / 2, cy - Hh * 0.075), num, font=f, fill=(255, 255, 255))
    d.line([P["sh1"], P["elb1"], P["hand1"]], fill=SKIN, width=int(w * 0.8), joint="curve")
    x, y = P["hand1"]; r = w * 0.45; d.ellipse([x - r, y - r, x + r, y + r], fill=SKIN)


def run_pose(ph, lean=0.25):
    return {"lean": lean, "l1": 0.7 * math.sin(ph), "s1": 0.7 * math.sin(ph) - 1.1 * (0.5 + 0.5 * math.sin(ph - 1.2)),
            "l2": 0.7 * math.sin(ph + math.pi), "s2": 0.7 * math.sin(ph + math.pi) - 1.1 * (0.5 + 0.5 * math.sin(ph + math.pi - 1.2)),
            "a1": -0.7 * math.sin(ph), "f1": -0.7 * math.sin(ph) + 1.3, "a2": 0.7 * math.sin(ph), "f2": 0.7 * math.sin(ph) + 1.3}


def mix_pose(a, b, p):
    return {k: lerp(a[k], b[k], p) for k in a}


STAND = {"lean": 0.05, "l1": 0.08, "s1": 0.05, "l2": -0.08, "s2": -0.05, "a1": 0.25, "f1": 0.4, "a2": -0.2, "f2": 0.1}
BACKSWING = {"lean": -0.05, "l1": -0.8, "s1": -2.0, "l2": 0.15, "s2": 0.1, "a1": 1.5, "f1": 1.7, "a2": -1.2, "f2": -1.0}
STRIKE = {"lean": -0.25, "l1": 1.35, "s1": 1.45, "l2": 0.05, "s2": 0.0, "a1": 1.3, "f1": 1.6, "a2": -1.3, "f2": -1.6}
JOY = {"lean": -0.1, "l1": 0.5, "s1": -0.3, "l2": -0.1, "s2": -0.6, "a1": 2.7, "f1": 2.9, "a2": 2.5, "f2": 2.8}
KEEP_READY = {"lean": 0.25, "l1": 0.45, "s1": -0.1, "l2": -0.35, "s2": 0.05, "a1": 1.0, "f1": 1.6, "a2": 0.8, "f2": 1.4}
KEEP_DIVE = {"lean": -0.1, "l1": -0.3, "s1": -0.5, "l2": -0.6, "s2": -0.9, "a1": 3.0, "f1": 3.05, "a2": 2.8, "f2": 2.9}


# ---------------- pemandangan ----------------
class Scene:
    def __init__(self, spec):
        self.spec = spec
        rng = np.random.default_rng(5)
        self.bg = background(W, H, "bola").convert("RGBA")
        d = ImageDraw.Draw(self.bg)
        # tribun
        d.polygon([(0, 560), (W, 500), (W, 840), (0, 840)], fill=(20, 23, 32))
        self.fans = []
        for row in range(7):
            y = 545 + row * 40
            for i in range(30):
                x = i * 37 + (row % 2) * 18 + rng.uniform(-5, 5)
                c = tuple(int(v) for v in rng.choice([[70, 76, 90], [90, 96, 110], [120, 40, 48], [60, 60, 70], [140, 140, 150]]))
                self.fans.append((x, y + (W - x) * 0.055 * (500 / W) * 0 , c, rng.uniform(0, 6.28)))
        # lapangan
        for i in range(12):
            col = (18, 52, 34) if i % 2 else (22, 60, 40)
            d.rectangle([i * 90, 840, i * 90 + 90, 1400], fill=col)
        g = Image.new("L", (W, H), 0)
        ImageDraw.Draw(g).rectangle([0, 840, W, 1400], fill=255)
        d.line([(0, GROUND + 18), (W, GROUND + 18)], fill=(230, 235, 230), width=5)
        bx = 560 if spec.get("shot", "luar_kotak") == "luar_kotak" else 380
        self.box_x = 640
        d.line([(self.box_x, GROUND - 4), (self.box_x, GROUND + 40)], fill=(230, 235, 230), width=5)
        fl = font(28, "Bold")
        d.text((self.box_x - 70, GROUND + 50), "kotak penalti", font=fl, fill=(150, 175, 160))
        # gradasi bawah
        fade = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fade)
        for i in range(260):
            fd.line([(0, i), (W, i)], fill=(12, 14, 20, int(255 * (i / 260) ** 1.2)))
        self.bg.alpha_composite(fade, (0, 1180 + 140))
        self.post_x, self.back_x, self.bar_y = 905, 1020, 975

    def crowd(self, d, t, excite):
        for x, y, c, ph in self.fans:
            amp = 3 + 14 * excite
            yy = y - abs(math.sin(t * (4 + 6 * excite) + ph)) * amp
            d.ellipse([x - 13, yy - 13, x + 13, yy + 13], fill=c)
            d.rectangle([x - 16, yy + 10, x + 16, yy + 40], fill=tuple(int(v * 0.7) for v in c))
            if excite > 0.3 and int(ph * 10) % 3 == 0:
                d.line([(x + 12, yy + 14), (x + 26, yy - 26 - 10 * math.sin(t * 9 + ph))], fill=c, width=6)

    def net(self, d, hit, t_hit):
        px, bx, by = self.post_x, self.back_x, self.bar_y
        def disp(x, y):
            if hit is None:
                return x, y
            dt = t_hit
            dd = math.hypot(x - hit[0], y - hit[1])
            a = 70 * math.exp(-dd ** 2 / 9000) * math.exp(-dt * 2.2) * math.cos(dt * 14)
            return x + a, y + a * 0.15
        col = (200, 205, 215)
        n = 9
        for i in range(n + 1):     # garis vertikal jaring
            x = lerp(px, bx, i / n); ytop = lerp(by, by + 35, i / n)
            pts = [disp(x, lerp(ytop, GROUND + 15, j / 12)) for j in range(13)]
            d.line(pts, fill=col + (110,), width=2)
        for j in range(13):        # garis horizontal
            pts = [disp(lerp(px, bx, i / n), lerp(lerp(by, by + 35, i / n), GROUND + 15, j / 12)) for i in range(n + 1)]
            d.line(pts, fill=col + (110,), width=2)
        d.line([(bx, by + 35), (bx, GROUND + 15)], fill=(180, 185, 195), width=6)
        d.line([(px, by), (bx, by + 35)], fill=(180, 185, 195), width=6)

    def posts(self, d):
        px, by = self.post_x, self.bar_y
        d.line([(px, by), (px, GROUND + 18)], fill=(250, 250, 252), width=14)
        d.line([(px - 7, by), (px + 40, by + 6)], fill=(250, 250, 252), width=14)


def ball(d, x, y, r, ang):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(245, 247, 250), outline=(30, 30, 30), width=3)
    pr = r * 0.4
    pts = [(x + pr * math.cos(ang + 1.2566 * k), y + pr * math.sin(ang + 1.2566 * k)) for k in range(5)]
    d.polygon(pts, fill=(25, 25, 30))


def frame(sc, spec, t, sub):
    S = spec
    im = sc.bg.copy()
    T_KICK, T_HIT = 2.55, 3.45
    excite = 0.0 if t < T_HIT else max(0.0, 1 - (t - T_HIT) / 4.5) * 1.0 + 0.15
    d = ImageDraw.Draw(im, "RGBA")
    sc.crowd(d, t, excite)
    # --- penyerang ---
    Hh = 300
    sx0, sx_kick = 120, 520
    if t < 2.2:
        p = t / 2.2
        hx = lerp(sx0, sx_kick - 10, p); ph = t * 11
        pose = run_pose(ph); hy = GROUND - 0.5 * Hh - 8 * abs(math.sin(ph))
    elif t < T_KICK:
        p = (t - 2.2) / (T_KICK - 2.2)
        hx = sx_kick - 10 + 10 * p; hy = GROUND - 0.5 * Hh
        pose = mix_pose(BACKSWING, STRIKE, ease(p) ** 2) if p > 0.45 else mix_pose(run_pose(2.2 * 11), BACKSWING, ease(p / 0.45))
    elif t < 3.6:
        p = (t - T_KICK) / (3.6 - T_KICK)
        hx = sx_kick + 30 * p; hy = GROUND - 0.5 * Hh
        pose = mix_pose(STRIKE, STAND, ease(p))
    else:
        p = (t - 3.6)
        hx = sx_kick + 30 - min(p, 1.6) * 160
        jump = abs(math.sin(p * 3.2)) * 70 if p > 1.0 else 0
        hy = GROUND - 0.5 * Hh - jump
        pose = run_pose(p * 12, lean=0.1) if p < 1.0 else mix_pose(run_pose(12, 0.1), JOY, ease((p - 1.0) / 0.3))
        face_back = True
    face = -1 if t >= 3.6 else 1
    # --- bola ---
    tgt = (sc.post_x + 60, sc.bar_y + 40) if S.get("target", "atas") == "atas" else (sc.post_x + 60, GROUND - 10)
    br = 17
    if t < 2.2:
        ph = t * 11
        bxp = hx + 70 + 10 * math.sin(ph); byp = GROUND - br + 4 - abs(math.sin(ph)) * 10; ang = t * 8
    elif t < T_KICK:
        bxp, byp, ang = sx_kick + 75, GROUND - br + 4, 0
    elif t < T_HIT:
        p = (t - T_KICK) / (T_HIT - T_KICK)
        p0 = (sx_kick + 75, GROUND - br + 4); c = ((p0[0] + tgt[0]) / 2, min(p0[1], tgt[1]) - 220); p1 = tgt
        bxp = (1 - p) ** 2 * p0[0] + 2 * (1 - p) * p * c[0] + p ** 2 * p1[0]
        byp = (1 - p) ** 2 * p0[1] + 2 * (1 - p) * p * c[1] + p ** 2 * p1[1]
        ang = t * 30
    else:
        p = min(1.0, (t - T_HIT) / 0.6)
        bxp = tgt[0] + 25 * ease(p); byp = lerp(tgt[1], GROUND - br + 8, p ** 2); ang = 0
    # jejak bola
    if T_KICK <= t < T_HIT + 0.1:
        for k in range(1, 9):
            tt = t - k * 0.025
            if tt < T_KICK:
                break
            p = min(1, (tt - T_KICK) / (T_HIT - T_KICK))
            p0 = (sx_kick + 75, GROUND - br + 4); c = ((p0[0] + tgt[0]) / 2, min(p0[1], tgt[1]) - 220)
            x = (1 - p) ** 2 * p0[0] + 2 * (1 - p) * p * c[0] + p ** 2 * tgt[0]
            y = (1 - p) ** 2 * p0[1] + 2 * (1 - p) * p * c[1] + p ** 2 * tgt[1]
            r = br * (1 - k / 10)
            d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN + (int(140 / k),))
    # --- jaring (di belakang bola & kiper) ---
    sc.net(d, tgt if t >= T_HIT else None, t - T_HIT)
    # --- kiper ---
    Hk = 300
    kx0 = 840
    if t < 2.75:
        kp = mix_pose(STAND, KEEP_READY, ease(t / 1.0)); kx, ky, rot = kx0 + 6 * math.sin(t * 5), GROUND - 0.5 * Hk + 15, 0.0
        kp["lean"] = 0.25
    elif t < 3.5:
        p = ease((t - 2.75) / 0.75)
        kp = mix_pose(KEEP_READY, KEEP_DIVE, p); kx = kx0 + 30 * p; ky = GROUND - 0.5 * Hk + 15 - 140 * math.sin(math.pi * p * 0.8); rot = 1.15 * p
    else:
        p = ease(min(1, (t - 3.5) / 0.5))
        kp = KEEP_DIVE; kx = kx0 + 30; ky = lerp(GROUND - 0.5 * Hk + 15 - 140 * math.sin(math.pi * 0.8), GROUND - 25, p); rot = lerp(1.15, 1.45, p)
    kc = tuple(S.get("keeper", {}).get("color", [230, 200, 40]))
    # gambar figur di kanvas 2x (antialias)
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    KP = figure_points(kx * 2, ky * 2, Hk * 2, kp, face=-1, rot=rot)
    draw_figure(ld, KP, Hk * 2, kc, (30, 30, 36), "1")
    sc_ = S.get("scorer", {})
    P = figure_points(hx * 2, hy * 2, Hh * 2, pose, face=face)
    draw_figure(ld, P, Hh * 2, tuple(sc_.get("color", [200, 40, 50])), tuple(sc_.get("short", [240, 240, 240])), sc_.get("num", "9"),
                sock=tuple(sc_.get("color", [200, 40, 50])))
    ball(ld, bxp * 2, byp * 2, br * 2, ang)
    lay = lay.resize((W, H), Image.LANCZOS)
    # bayangan
    sh = ImageDraw.Draw(im, "RGBA")
    for (x, w_) in ((hx, 70), (kx, 70), (bxp, 22)):
        sh.ellipse([x - w_, GROUND + 6, x + w_, GROUND + 26], fill=(0, 0, 0, 90))
    im.alpha_composite(lay)
    sc.posts(ImageDraw.Draw(im))
    d = ImageDraw.Draw(im, "RGBA")
    # --- teks ---
    acc = GREEN
    f = font(34, "Bold"); lab = S.get("label", "")
    tw = text_w(d, lab, f); x = (W - tw) // 2
    d.rounded_rectangle([x - 26, 223, x + tw + 26, 287], radius=30, outline=acc + (200,), width=3)
    d.text((x, 233), lab, font=f, fill=acc)
    fk = font(60, "Black"); k = S.get("kicker", "")
    d.text(((W - text_w(d, k, fk)) // 2, 330), k, font=fk, fill=WHITE)
    fn = font(40, "pop-m"); nm = sc_.get("name", "")
    d.text(((W - text_w(d, nm, fn)) // 2, 410), nm, font=fn, fill=GREY)
    if t >= T_HIT:
        p = t - T_HIT
        s = 1 + 0.5 * math.exp(-p * 6) * math.cos(p * 18)
        fg = font(int(260 * min(1.0, p / 0.12 + 0.3) * s), "Black")
        txt = "GOL!"
        tw = text_w(d, txt, fg)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.text(((W - tw) // 2 + 8, 560 + 8), txt, font=fg, fill=(0, 0, 0, 160))
        od.text(((W - tw) // 2, 560), txt, font=fg, fill=acc + (255,))
        im.alpha_composite(ov)
        if p > 0.8 and S.get("caption"):
            fc = font(52, "Black"); a = ease((p - 0.8) / 0.4)
            cap = S["caption"]
            d.text(((W - text_w(d, cap, fc)) // 2, 860 - int((1 - a) * 30)), cap, font=fc, fill=(255, 255, 255, int(255 * a)))
        # konfeti
        rng = np.random.default_rng(9)
        for i in range(120):
            x0 = rng.uniform(0, W); vy = rng.uniform(250, 520); vx = rng.uniform(-80, 80); c = [acc, WHITE, (255, 200, 40)][i % 3]
            x = x0 + vx * p + 20 * math.sin(p * 6 + i); y = 300 + vy * p - 60
            if y < 1400:
                a_ = rng.uniform(0, 3.14) + p * 8
                d.polygon([(x + 10 * math.cos(a_), y + 4 * math.sin(a_)), (x - 10 * math.cos(a_), y - 4 * math.sin(a_)),
                           (x - 10 * math.cos(a_) + 4, y - 4 * math.sin(a_) + 8), (x + 10 * math.cos(a_) + 4, y + 4 * math.sin(a_) + 8)], fill=c)
        # kilatan
        if p < 0.15:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - p / 0.15))))
            im.alpha_composite(fl)
    # subtitle
    if sub:
        fs = font(46, "ExtraBold"); tw = text_w(d, sub, fs)
        d.rounded_rectangle([(W - tw) // 2 - 22, 1426, (W + tw) // 2 + 22, 1504], radius=18, fill=(0, 0, 0, 160))
        d.text(((W - tw) // 2, 1440), sub, font=fs, fill=WHITE)
    fu = font(34, "pop-m"); u = "@" + S.get("username", "")
    d.text(((W - text_w(d, u, fu)) // 2, 1590), u, font=fu, fill=GREY)
    # guncangan kamera saat gol
    if T_HIT <= t < T_HIT + 0.35:
        a = (1 - (t - T_HIT) / 0.35) * 18
        ox, oy = int(a * math.sin(t * 90)), int(a * math.cos(t * 70))
        im2 = Image.new("RGBA", (W, H), (12, 14, 20, 255)); im2.alpha_composite(im, (ox, oy)); im = im2
    return im.convert("RGB")


def audio(spec, total, tmpd):
    n = int(total * SR); out = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(2)
    music = SR_.synth_music(total, bpm=112, seed=3) * 0.10
    out += music
    def put(sig, t0, g=1.0):
        s = int(t0 * SR); e = min(n, s + len(sig)); out[s:e] += sig[:e - s] * g
    tk = np.arange(int(0.25 * SR)) / SR
    put(np.sin(2 * np.pi * (90 + 120 * np.exp(-tk * 40)) * tk) * np.exp(-tk * 25), 2.55, 0.9)     # tendangan
    tn = np.arange(int(0.6 * SR)) / SR
    put(np.convolve(rng.standard_normal(len(tn)), np.ones(4) / 4, "same") * np.exp(-tn * 6) * 0.5, 3.45, 0.8)  # jaring
    # gemuruh penonton (noise disaring, membesar lalu mereda)
    tr = np.arange(int(4.5 * SR)) / SR
    roar = np.convolve(rng.standard_normal(len(tr)), np.ones(40) / 40, "same") * 6
    env = np.minimum(1, tr / 0.3) * np.exp(-tr * 0.45)
    put(roar * env * 0.55, 3.45)
    base = np.convolve(rng.standard_normal(n), np.ones(60) / 60, "same") * 6 * 0.06
    out += base
    voice_w = np.zeros(n, dtype=np.float32)
    subs = []
    if spec.get("voice", True):
        import voice as V
        V.ensure_model()
        for i, (t0, text) in enumerate(spec.get("lines", [])):
            sr, data = V.say(text, os.path.join(tmpd, f"v{i}.wav"), "komentator")
            x = data / 32767.0
            idx = np.linspace(0, len(x) - 1, int(len(x) * SR / sr))
            x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
            s = int(t0 * SR); e = min(n, s + len(x)); voice_w[s:e] += x[:e - s]
            subs.append((t0, t0 + len(x) / SR, text))
    if np.abs(voice_w).max() > 0:
        voice_w = voice_w / np.abs(voice_w).max() * 0.9
        out = out * 0.55 + voice_w
    out = out / (np.abs(out).max() + 1e-9) * 0.89
    p = os.path.join(tmpd, "a.wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return p, subs


def main(spec_path, out):
    spec = json.load(open(spec_path))
    total = spec.get("dur", DUR)
    tmpd = tempfile.mkdtemp()
    wav, subs = audio(spec, total, tmpd)
    sc = Scene(spec)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for k in range(int(total * FPS)):
        t = k / FPS
        sub = next((s for a, b, s in subs if a - 0.05 <= t <= b + 0.3), "")
        pr.stdin.write(frame(sc, spec, t, sub).tobytes())
    pr.stdin.close(); pr.wait()
    frame(sc, spec, 4.6, "").save(os.path.splitext(out)[0] + "_cover.jpg", quality=92)
    print("ok", out, total)


if __name__ == "__main__":
    main(*sys.argv[1:3])
