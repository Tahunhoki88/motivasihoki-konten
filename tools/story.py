"""Reels animasi BERCERITA @motivasihoki, dengan maskot "Bintang" (bintang kecil berwajah).

Pemakaian:
  python3 tools/story.py spec.json output.mp4 [narasi.wav]
(narasi.wav dari tools/voice.py; voice.py juga menyesuaikan "dur" tiap adegan)

spec.json:
{
  "seed": 4,
  "hook": "Ada satu bintang yang hampir padam tahun ini.",      # judul besar di adegan 1 (opsional)
  "scenes": [
    {"bg": "night", "mood": "sad", "action": "idle", "friends": 0,
     "text": "Ada satu bintang yang hampir padam.", "accent": ["padam"],
     "say": "Ada satu bintang, yang hampir padam tahun ini.", "dur": 3.5},
    ...
  ]
}
bg     : night | rain | hill | city | dawn | sunrise
mood   : sad | neutral | determined | happy | surprised
action : idle | walk | jump | fall | rise | shine | hug
friends: jumlah bintang kecil teman (0-6) yang muncul
text   : teks subtitle di bawah (muncul kata per kata); accent = kata yang diberi warna emas
say    : kalimat narasi (dipakai tools/voice.py)
Struktur cerita yang disarankan (5-7 adegan, total 20-35 detik):
  hook/masalah -> titik terendah -> titik balik -> bangkit -> pelajaran -> ajakan share/save.
Hasil: MP4 1080x1920 30fps + <output>_cover.jpg. Musik & efek suara sintetis (bebas hak cipta).
"""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
GOLD = (245, 192, 70); GOLD_D = (214, 150, 40); CREAM = (250, 243, 228); NAVY = (14, 22, 48)
PB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
IM = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"

BG = {  # (atas, bawah, bukit-jauh, bukit-dekat, kepadatan bintang)
    "night":   ((10, 16, 38), (30, 42, 88), (24, 32, 66), (16, 22, 46), 1.0),
    "rain":    ((22, 26, 38), (48, 56, 74), (34, 40, 54), (24, 28, 40), 0.15),
    "hill":    ((14, 24, 58), (52, 66, 128), (30, 44, 92), (20, 30, 64), 0.8),
    "city":    ((16, 18, 44), (60, 48, 98), (36, 34, 70), (22, 22, 48), 0.6),
    "dawn":    ((40, 44, 104), (232, 140, 110), (70, 58, 104), (44, 38, 74), 0.35),
    "sunrise": ((92, 140, 214), (255, 206, 140), (122, 128, 170), (86, 92, 140), 0.0),
}


def font(p, s):
    return ImageFont.truetype(p, s)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t); return 1 - (1 - t) ** 3


def back_out(t, s=2.0):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1


def star_pts(cx, cy, R, r, rot=0.0, sx=1.0, sy=1.0):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + rot + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a) * sx, cy + rr * math.sin(a) * sy))
    return pts


# ---------------------------------------------------------------- latar
def make_bg(kind, rnd):
    top, bot, far, near, dens = BG[kind]
    g = np.linspace(0, 1, H)[:, None]
    arr = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        arr[:, :, i] = top[i] * (1 - g) + bot[i] * g
    base = Image.fromarray(arr.astype(np.uint8))
    # bukit / kota sebagai lapisan terpisah (untuk paralaks)
    def hills(color, y0, amp, freq, seed, city=False):
        im = Image.new("RGBA", (W + 300, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        r = random.Random(seed)
        if city:
            x = 0
            while x < W + 300:
                bw = r.randint(70, 150); bh = r.randint(180, 520)
                d.rectangle([x, y0 - bh, x + bw, H], fill=color + (255,))
                for wy in range(y0 - bh + 30, y0 - 20, 46):
                    for wx in range(x + 16, x + bw - 20, 34):
                        if r.random() < 0.35:
                            d.rectangle([wx, wy, wx + 14, wy + 20], fill=(255, 214, 120, 200))
                x += bw + r.randint(4, 20)
        else:
            pts = [(0, H)]
            ph = r.uniform(0, 6)
            for x in range(0, W + 301, 20):
                y = y0 + amp * math.sin(x * freq + ph) + amp * 0.4 * math.sin(x * freq * 2.7 + ph * 2)
                pts.append((x, y))
            pts.append((W + 300, H))
            d.polygon(pts, fill=color + (255,))
        return im
    far_l = hills(far, 1380, 70, 0.006, rnd.random(), city=(kind == "city"))
    near_l = hills(near, 1560, 50, 0.009, rnd.random())
    stars = [(rnd.uniform(0, W), rnd.uniform(0, 1250), rnd.choice([1.5, 2, 2.6, 3.2]), rnd.uniform(0, 6.3))
             for _ in range(int(120 * dens))]
    return {"kind": kind, "base": base, "far": far_l, "near": near_l, "stars": stars}


def draw_bg(bg, t, lt):
    im = bg["base"].copy()
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, ph in bg["stars"]:
        a = int(100 + 140 * (0.5 + 0.5 * math.sin(ph + t * 2.2)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 200, a))
    k = bg["kind"]
    if k in ("dawn", "sunrise"):
        rise = ease(lt / 4.0) if k == "sunrise" else 0.3 * ease(lt / 4.0)
        sy = 1500 - 420 * rise
        for rr, a in ((380, 30), (280, 50), (200, 90)):
            d.ellipse([W / 2 - rr, sy - rr, W / 2 + rr, sy + rr], fill=(255, 220, 150, a))
        d.ellipse([W / 2 - 150, sy - 150, W / 2 + 150, sy + 150], fill=(255, 232, 170, 255))
    if k in ("night", "hill", "city"):
        d.ellipse([850, 560, 960, 670], fill=(250, 240, 210, 235))  # bulan
    off = int(150 + 60 * math.sin(t * 0.25))
    im.paste(bg["far"].crop((off, 0, off + W, H)), (0, 0), bg["far"].crop((off, 0, off + W, H)))
    off2 = int(150 + 110 * math.sin(t * 0.25))
    im.paste(bg["near"].crop((off2, 0, off2 + W, H)), (0, 0), bg["near"].crop((off2, 0, off2 + W, H)))
    if k == "rain":
        d = ImageDraw.Draw(im, "RGBA")
        rr = random.Random(int(t * FPS))
        for _ in range(140):
            x = rr.uniform(-100, W); y = rr.uniform(0, H)
            d.line([x, y, x + 14, y + 52], fill=(190, 205, 235, 120), width=3)
    return im


# ---------------------------------------------------------------- maskot
def draw_star_char(d, cx, cy, R, mood, t, sx=1.0, sy=1.0, glow=0.0, dim=0.0, rot=0.0, blink_seed=0.0):
    col = tuple(int(c * (1 - 0.45 * dim) + 60 * 0.45 * dim) for c in GOLD)
    if glow > 0:
        for k, a in ((2.3, 25), (1.8, 45), (1.4, 70)):
            rr = R * k * (1 + 0.04 * math.sin(t * 4))
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 220, 120, int(a * glow)))
    d.polygon(star_pts(cx, cy + 6, R, R * 0.5, rot, sx, sy), fill=GOLD_D + (255,))
    d.polygon(star_pts(cx, cy, R, R * 0.5, rot, sx, sy), fill=col + (255,))
    # pipi
    er = R * 0.07
    d.ellipse([cx - R * 0.34 - er * 1.6, cy + R * 0.12 - er, cx - R * 0.34 + er * 1.6, cy + R * 0.12 + er], fill=(255, 140, 120, 150))
    d.ellipse([cx + R * 0.34 - er * 1.6, cy + R * 0.12 - er, cx + R * 0.34 + er * 1.6, cy + R * 0.12 + er], fill=(255, 140, 120, 150))
    # mata (berkedip)
    blink = ((t + blink_seed) % 3.2) < 0.12
    ex, ey, ew, eh = R * 0.2, cy - R * 0.06 * sy, R * 0.085, R * 0.13
    for s in (-1, 1):
        x = cx + s * ex
        if blink or mood == "happy" and int(t * 2) % 7 == 0:
            d.line([x - ew, ey, x + ew, ey], fill=NAVY + (255,), width=max(3, int(R * 0.03)))
        elif mood == "happy":
            d.arc([x - ew, ey - eh * 0.6, x + ew, ey + eh * 0.6], 200, 340, fill=NAVY + (255,), width=max(4, int(R * 0.04)))
        else:
            d.ellipse([x - ew, ey - eh, x + ew, ey + eh], fill=NAVY + (255,))
            d.ellipse([x - ew * 0.2, ey - eh * 0.6, x + ew * 0.45, ey - eh * 0.1], fill=(255, 255, 255, 230))
        # alis
        if mood == "sad":
            d.line([x - ew * 1.4, ey - eh * 1.4 - s * 0, x + ew * 1.2, ey - eh * 1.4 - (8 if s < 0 else -8) * -1],
                   fill=NAVY + (255,), width=max(3, int(R * 0.025)))
        if mood == "determined":
            d.line([x - ew * 1.3 * s, ey - eh * 1.8, x + ew * 1.3 * s, ey - eh * 1.2], fill=NAVY + (255,), width=max(4, int(R * 0.03)))
    # mulut
    my = cy + R * 0.2; mw = R * 0.13
    wcol = NAVY + (255,); lw = max(4, int(R * 0.035))
    if mood == "happy":
        d.chord([cx - mw * 1.3, my - mw * 0.8, cx + mw * 1.3, my + mw * 1.2], 0, 180, fill=(120, 40, 50, 255))
    elif mood == "sad":
        d.arc([cx - mw, my, cx + mw, my + mw * 1.2], 200, 340, fill=wcol, width=lw)
    elif mood == "surprised":
        d.ellipse([cx - mw * 0.45, my - mw * 0.2, cx + mw * 0.45, my + mw * 0.8], fill=(120, 40, 50, 255))
    elif mood == "determined":
        d.line([cx - mw * 0.8, my + mw * 0.3, cx + mw * 0.8, my + mw * 0.3], fill=wcol, width=lw)
    else:
        d.arc([cx - mw, my - mw * 0.6, cx + mw, my + mw * 0.6], 20, 160, fill=wcol, width=lw)


def char_pose(sc, lt, dur):
    """Posisi & transformasi maskot menurut action."""
    a = sc.get("action", "idle")
    cx, cy, R = W / 2, 980, 190
    sx = sy = 1.0; glow = 0.0; dim = 0.0; rot = 0.0
    bob = 10 * math.sin(lt * 3)
    if a == "idle":
        cy += bob
    elif a == "walk":
        p = lt / dur
        cx = 260 + 560 * p
        cy += -abs(26 * math.sin(lt * 7))
        rot = 0.08 * math.sin(lt * 7)
    elif a == "jump":
        ph = (lt % 1.1) / 1.1
        h = 4 * ph * (1 - ph)
        cy -= 260 * h
        sq = 1 - 0.18 * max(0, 1 - ph * 6) - 0.12 * max(0, ph * 6 - 5)
        sy, sx = sq, 2 - sq
    elif a == "fall":
        p = ease(lt / 1.2)
        cy = 820 + 300 * p
        sy = 1 - 0.15 * max(0, p - 0.9) * 10 if p > 0.9 else 1
        rot = 0.35 * p
        dim = 0.8 * p
        R = 190 - 30 * p
    elif a == "rise":
        p = ease(lt / dur)
        cy = 1150 - 300 * p + bob
        glow = p; dim = 0.6 * (1 - p)
        R = 160 + 40 * p
    elif a == "shine":
        cy = 900 + bob
        glow = 1.0; R = 210 + 8 * math.sin(lt * 4)
    elif a == "hug":
        cy += bob; glow = 0.5
    return cx, cy, R, sx, sy, glow, dim, rot


# ---------------------------------------------------------------- teks
def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            out.append(cur); cur = w
    if cur:
        out.append(cur)
    return out


def subtitle_layout(text, accent, size=72):
    tmp = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    f = font(PB, size)
    lines = wrap(tmp, text, f, W - 220)
    lh = int(size * 1.32)
    y0 = 1500 - (len(lines) * lh) / 2 + 40
    words, sp = [], tmp.textlength(" ", font=f)
    acc = set(a.lower().strip(".,!?") for a in accent)
    for li, ln in enumerate(lines):
        ws = ln.split(); wd = [tmp.textlength(w, font=f) for w in ws]
        x = (W - (sum(wd) + sp * (len(ws) - 1))) / 2
        for w, ww in zip(ws, wd):
            words.append((w, x, y0 + li * lh, w.lower().strip(".,!?") in acc))
            x += ww + sp
    box = (90, y0 - 34, W - 90, y0 + len(lines) * lh + 20)
    return f, words, box


# ---------------------------------------------------------------- audio
def synth(total, starts, scenes, voice=None):
    n = int(SR * total) + SR
    t = np.arange(n) / SR
    out = np.zeros(n)
    major = [[261.63, 329.63, 392.0], [196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]]
    minor = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 233.08, 293.66], [164.81, 196.0, 246.94]]
    for i, (st, sc) in enumerate(zip(starts, scenes)):
        prog = minor if sc.get("mood") in ("sad",) or sc.get("bg") == "rain" else major
        ch = prog[i % 4]
        a, b = st, st + sc["dur"]
        env = np.clip((t - a + 0.3) / 0.6, 0, 1) * np.clip((b + 0.3 - t) / 0.6, 0, 1)
        for fq in ch:
            out += env * (np.sin(2 * np.pi * fq * t) + 0.3 * np.sin(2 * np.pi * 2.002 * fq * t)) / 5
        out += env * 0.35 * np.sin(2 * np.pi * ch[0] / 2 * t)
        # arpeggio piano lembut
        step = 0.36
        k = 0
        while a + k * step < b:
            s = int((a + k * step) * SR); L = int(0.9 * SR)
            fq = ch[k % 3] * 2
            tt = np.arange(L) / SR
            note = (np.sin(2 * np.pi * fq * tt) + 0.4 * np.sin(4 * np.pi * fq * tt)) * np.exp(-tt * 4)
            e = min(L, n - s)
            if e > 0:
                out[s:s + e] += 0.09 * note[:e]
            k += 1
    rng = np.random.default_rng(3)
    # efek suara per adegan
    def add(st, sig, g):
        s = int(st * SR); e = min(len(sig), n - s)
        if s >= 0 and e > 0:
            out[s:s + e] += g * sig[:e]
    wl = int(0.5 * SR); wt = np.arange(wl) / SR
    nz = rng.standard_normal(wl); sw = np.zeros(wl); acc = 0.0
    for i in range(wl):
        acc += (0.02 + 0.5 * i / wl) * (nz[i] - acc); sw[i] = acc
    whoosh = sw * np.sin(np.pi * wt / wt[-1]) ** 2
    cl = int(1.4 * SR); ct = np.arange(cl) / SR
    sparkle = sum(np.sin(2 * np.pi * f * ct) * np.exp(-ct * dd) for f, dd in [(1567.98, 3), (2093.0, 4), (2637.0, 5), (3136.0, 6)])
    bl = int(0.35 * SR); bt = np.arange(bl) / SR
    boing = np.sin(2 * np.pi * (300 + 500 * bt) * bt) * np.exp(-bt * 9)
    thud = np.sin(2 * np.pi * (90 * np.exp(-bt * 4)) * bt) * np.exp(-bt * 10)
    pl = int(0.12 * SR); pt = np.arange(pl) / SR
    pop = np.sin(2 * np.pi * (900 - 2500 * pt) * pt) * np.exp(-pt * 40)
    for i, (st, sc) in enumerate(zip(starts, scenes)):
        if i > 0:
            add(st - 0.3, whoosh, 0.45)
        a = sc.get("action")
        if a in ("shine", "rise"):
            add(st + 0.2, sparkle, 0.16)
        if a == "jump":
            j = 0.0
            while j < sc["dur"]:
                add(st + j + 0.05, boing, 0.12); j += 1.1
        if a == "fall":
            add(st + 1.15, thud, 0.6)
        for k in range(int(sc.get("friends", 0))):
            add(st + 0.5 + k * 0.18, pop, 0.12)
    if any(sc.get("bg") == "rain" for sc in scenes):
        rain = rng.standard_normal(n)
        lp = np.convolve(rain, np.ones(8) / 8, mode="same")
        for st, sc in zip(starts, scenes):
            if sc.get("bg") == "rain":
                env = np.clip((t - st) / 0.5, 0, 1) * np.clip((st + sc["dur"] - t) / 0.5, 0, 1)
                out += 0.05 * lp * env
    out = out[:int(SR * total)]; t = t[:len(out)]
    music = out * np.clip(t / 0.5, 0, 1) * np.clip((total - t) / 1.2, 0, 1)
    music /= np.abs(music).max() + 1e-9
    if voice:
        with wave.open(voice) as w:
            vsr, chn = w.getframerate(), w.getnchannels()
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
        if chn == 2:
            v = v.reshape(-1, 2).mean(axis=1)
        if vsr != SR:
            v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
        v /= np.abs(v).max() + 1e-9
        vv = np.zeros(len(music)); m = min(len(v), len(vv)); vv[:m] = v[:m]
        env = np.convolve(np.abs(vv), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
        duck = 1 - 0.72 * np.clip(env * 6, 0, 1)
        mix = 0.92 * vv + 0.38 * music * duck
    else:
        mix = 0.85 * music
    mix = np.clip(mix, -1, 1) * 0.95
    d16 = (mix * 32767).astype(np.int16)
    return np.stack([d16, d16], axis=1)


# ---------------------------------------------------------------- utama
def main(spec_path, out_path, voice=None):
    spec = json.load(open(spec_path))
    scenes = spec["scenes"]
    rnd = random.Random(spec.get("seed", 4))
    starts, acc = [], 0.0
    for s in scenes:
        starts.append(acc); acc += s["dur"]
    total = acc
    bgs = {}
    for s in scenes:
        if s["bg"] not in bgs:
            bgs[s["bg"]] = make_bg(s["bg"], rnd)
    subs = [subtitle_layout(s.get("text", ""), s.get("accent", [])) for s in scenes]
    hook = spec.get("hook")
    hook_f = font(PB, 88)
    tmp = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    hook_lines = wrap(tmp, hook, hook_f, W - 160) if hook else []
    handle_f = font(IM, 34)
    friends_pos = [(200, 640), (880, 600), (150, 1140), (930, 1120), (330, 440), (760, 420)]

    tmpd = tempfile.mkdtemp(); vpath = os.path.join(tmpd, "v.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "20", "-pix_fmt", "yuv420p", vpath], stdin=subprocess.PIPE)
    for fi in range(int(total * FPS)):
        t = fi / FPS
        si = max(i for i, s0 in enumerate(starts) if s0 <= t + 1e-6)
        sc = scenes[si]; lt = t - starts[si]; dur = sc["dur"]
        frame = draw_bg(bgs[sc["bg"]], t, lt)
        if si > 0 and lt < 0.45 and scenes[si - 1]["bg"] != sc["bg"]:
            prev = draw_bg(bgs[scenes[si - 1]["bg"]], t, scenes[si - 1]["dur"] + lt)
            frame = Image.blend(prev, frame, ease(lt / 0.45))
        d = ImageDraw.Draw(frame, "RGBA")
        # teman-teman
        nf = int(sc.get("friends", 0))
        for k in range(nf):
            p = back_out((lt - 0.5 - k * 0.18) / 0.4)
            if p <= 0:
                continue
            fx, fy = friends_pos[k % len(friends_pos)]
            fy += 14 * math.sin(t * 3 + k)
            draw_star_char(d, fx, fy, 62 * p, "happy", t, glow=0.6, blink_seed=k * 0.7)
        # maskot
        cx, cy, R, sx, sy, glow, dim, rot = char_pose(sc, lt, dur)
        if sc.get("action") == "shine":
            for k in range(12):
                ang = k * math.pi / 6 + t * 0.6
                d.polygon([(cx, cy), (cx + 700 * math.cos(ang - 0.06), cy + 700 * math.sin(ang - 0.06)),
                           (cx + 700 * math.cos(ang + 0.06), cy + 700 * math.sin(ang + 0.06))], fill=(255, 225, 140, 40))
        # bayangan
        if sc["bg"] not in ("dawn", "sunrise"):
            d.ellipse([cx - R * 0.7, 1240, cx + R * 0.7, 1270], fill=(0, 0, 0, 50))
        draw_star_char(d, cx, cy, R, sc.get("mood", "neutral"), t, sx, sy, glow, dim, rot)
        # percikan saat rise/shine
        if sc.get("action") in ("rise", "shine"):
            rr = random.Random(si)
            for k in range(18):
                ph = (t * 0.6 + k / 18) % 1
                px = cx + rr.uniform(-380, 380); py = cy + 260 - 700 * ph
                s = 12 * (1 - ph)
                d.polygon(star_pts(px, py, s, s * 0.45), fill=(255, 235, 170, int(220 * (1 - ph))))
        # judul hook (adegan pertama)
        if si == 0 and hook_lines:
            a = 1.0  # hook terlihat penuh sejak frame pertama
            y = 230
            hh = len(hook_lines) * int(88 * 1.25) + 50
            d.rounded_rectangle([50, y - 30, W - 50, y - 30 + hh], radius=36, fill=(0, 0, 0, 110))
            for ln in hook_lines:
                tw = d.textlength(ln, font=hook_f)
                d.text(((W - tw) / 2 + 4, y + 5), ln, font=hook_f, fill=(0, 0, 0, int(140 * a)))
                d.text(((W - tw) / 2, y), ln, font=hook_f, fill=CREAM + (int(255 * a),))
                y += int(88 * 1.25)
        # subtitle
        f, words, box = subs[si]
        if words:
            ba = ease(lt / 0.25) * (1 if si == len(scenes) - 1 else ease((dur - lt) / 0.2))
            d.rounded_rectangle(box, radius=34, fill=(8, 12, 30, int(170 * ba)))
            speak = max(0.6, dur - 0.9)
            for k, (w, x, y, is_acc) in enumerate(words):
                wt = 0.15 + speak * k / max(1, len(words))
                p = ease((lt - wt) / 0.2)
                if p <= 0:
                    continue
                a = int(255 * p * ba)
                yy = y + 18 * (1 - p)
                d.text((x + 3, yy + 4), w, font=f, fill=(0, 0, 0, int(a * 0.6)))
                d.text((x, yy), w, font=f, fill=(GOLD if is_acc else CREAM) + (a,))
        if si > 0 and lt < 0.12:
            d.rectangle([0, 0, W, H], fill=(255, 245, 225, int(60 * (1 - lt / 0.12))))
        d.rectangle([0, H - 12, int(W * t / total), H], fill=GOLD + (220,))
        tw = d.textlength("@motivasihoki", font=handle_f)
        d.text(((W - tw) / 2, H - 110), "@motivasihoki", font=handle_f, fill=(225, 228, 245, 200))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close(); proc.wait()
    audio = synth(total, starts, scenes, voice)
    apath = os.path.join(tmpd, "a.wav")
    with wave.open(apath, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vpath, "-i", apath, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{min(1.6, scenes[0]['dur'] - 0.2):.2f}", "-i",
                    out_path, "-frames:v", "1", "-q:v", "2", os.path.splitext(out_path)[0] + "_cover.jpg"], check=True)
    print("ok", out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
