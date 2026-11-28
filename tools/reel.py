"""Pembuat Reels @motivasihoki (v2: animasi kata-per-kata + musik berketukan + efek suara).

Pemakaian:  python3 -I tools/reel.py spec.json output.mp4 [voiceover.wav]
spec.json:
{
  "scenes": [
    {"lines": ["Kalau video ini lewat di berandamu,", "ini bukan kebetulan."], "accent": [1], "dur": 2.6, "big": true},
    {"num": "1", "lines": ["Kamu mulai capek", "jadi orang yang sama."], "accent": [1], "dur": 2.8},
    ...
  ],
  "seed": 3
}
- lines  : baris teks (dibungkus otomatis bila terlalu panjang)
- accent : indeks baris berwarna emas (diberi sorotan)
- num    : (opsional) angka di lingkaran emas, muncul dengan efek pop + percikan
- big    : (opsional) teks lebih besar, untuk hook / penutup
- voiceover.wav (opsional): narasi; musik otomatis dikecilkan di bawahnya.
Hasil: MP4 1080x1920, 30 fps, H.264 + AAC, musik & efek suara sintetis (bebas hak cipta),
plus <output>_cover.jpg.
"""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SR = 44100
NAVY = (14, 22, 48); NAVY2 = (28, 40, 82)
GOLD = (232, 184, 74); CREAM = (250, 243, 228); MUTED = (170, 180, 210)
PB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
IM = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
MARGIN = 100
BPM = 92


def font(p, s):
    return ImageFont.truetype(p, s)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def back_out(t, s=2.2):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def star_poly(cx, cy, R, r, rot=0.0):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + rot + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def glow_sprite(radius, color, strength):
    size = radius * 2
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([radius * 0.5, radius * 0.5, radius * 1.5, radius * 1.5], fill=color + (strength,))
    return im.filter(ImageFilter.GaussianBlur(radius * 0.35))


def layout_scene(scene):
    """Siapkan sprite per kata + posisi akhirnya."""
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    big = scene.get("big", False)
    f = font(PB, 94 if big else 82)
    acc = set(scene.get("accent", []))
    rows = []
    for i, ln in enumerate(scene["lines"]):
        for part in wrap(tmp, ln, f, W - 2 * MARGIN):
            rows.append((part, i in acc))
    lh = int(f.size * 1.3)
    num_h = 280 if scene.get("num") else 0
    total = num_h + lh * len(rows)
    y = (H - total) // 2 - 30
    num = None
    if scene.get("num"):
        num = (W // 2, y + 115)
        y += num_h
    words = []
    rows_out = []
    space = tmp.textlength(" ", font=f)
    for text, is_acc in rows:
        ws = text.split()
        widths = [tmp.textlength(w, font=f) for w in ws]
        x = (W - (sum(widths) + space * (len(ws) - 1))) / 2
        row_words = []
        for w, wd in zip(ws, widths):
            pad = 24
            im = Image.new("RGBA", (int(wd) + pad * 2, lh + pad * 2), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            col = GOLD if is_acc else CREAM
            d.text((pad + 4, pad + 6), w, font=f, fill=(0, 0, 0, 140))
            d.text((pad, pad), w, font=f, fill=col + (255,))
            im_hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(im_hl).text((pad, pad), w, font=f, fill=NAVY + (255,))
            words.append({"img": im, "img_hl": im_hl, "cx": x + wd / 2, "cy": y + lh / 2, "acc": is_acc,
                          "x0": x, "x1": x + wd, "yb": y + f.size * 1.12})
            row_words.append(words[-1])
            words[-1]["row"] = None
            x += wd + space
        rows_out.append({"acc": is_acc, "words": row_words, "x0": row_words[0]["x0"], "x1": row_words[-1]["x1"],
                         "y0": y + f.size * 0.08, "y1": y + f.size * 1.32})
        for rw in row_words:
            rw["row"] = rows_out[-1]
        y += lh
    return {"words": words, "num": num, "rows": rows_out}


# ---------------- audio ----------------
def synth_audio(total, scene_starts, scenes, word_times, voice_path=None):
    n = int(SR * total) + SR
    t = np.arange(n) / SR
    out = np.zeros(n)
    beat = 60.0 / BPM
    # pad akor
    chords = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0],
              [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]]
    bar = beat * 4
    pad = np.zeros(n)
    for k in range(int(total / bar) + 2):
        ch = chords[k % 4]
        a = k * bar
        env = np.clip((t - a) / 0.6, 0, 1) * np.clip((a + bar + 0.6 - t) / 0.6, 0, 1)
        for fq in ch:
            pad += env * (np.sin(2 * np.pi * fq * t) + 0.25 * np.sin(2 * np.pi * fq * 2.003 * t)) / 4
        # bass
        pad += env * 0.5 * np.sin(2 * np.pi * ch[0] / 2 * t)
    out += 0.35 * pad
    # ketukan: kick lembut + hi-hat
    rng = np.random.default_rng(2)
    kick_len = int(0.25 * SR)
    kt = np.arange(kick_len) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 14)
    hat = rng.standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90)
    hat = np.diff(hat, prepend=0)
    start_beats = 1.5  # musik masuk penuh setelah hook
    b = 0
    while b * beat < total:
        s = int(b * beat * SR)
        if b * beat >= start_beats:
            if b % 2 == 0:
                out[s:s + kick_len] += 0.55 * kick[:max(0, min(kick_len, n - s))]
            hs = int((b + 0.5) * beat * SR)
            out[hs:hs + len(hat)] += 0.08 * hat[:max(0, min(len(hat), n - hs))]
        b += 1
    # whoosh di setiap pergantian adegan
    wl = int(0.45 * SR)
    wt = np.arange(wl) / SR
    noise = rng.standard_normal(wl)
    # sapuan: low-pass sederhana dengan koefisien berubah
    sweep = np.zeros(wl); acc = 0.0
    for i in range(wl):
        a = 0.02 + 0.5 * (i / wl)
        acc += a * (noise[i] - acc)
        sweep[i] = acc
    whoosh = sweep * np.sin(np.pi * wt / wt[-1]) ** 2
    for st in scene_starts[1:]:
        s = int((st - 0.25) * SR)
        if s > 0:
            out[s:s + wl] += 0.5 * whoosh[:max(0, min(wl, n - s))]
    # lonceng saat angka muncul
    cl = int(1.2 * SR); ct = np.arange(cl) / SR
    chime = sum(np.sin(2 * np.pi * f * ct) * np.exp(-ct * d) for f, d in [(1567.98, 4), (2349.3, 6), (3135.9, 8)])
    for st, sc in zip(scene_starts, scenes):
        if sc.get("num"):
            s = int((st + 0.05) * SR)
            out[s:s + cl] += 0.18 * chime[:max(0, min(cl, n - s))]
    # tik halus per kata
    tl = int(0.03 * SR); tt = np.arange(tl) / SR
    tick = np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 180)
    for wt_ in word_times:
        s = int(wt_ * SR)
        out[s:s + tl] += 0.06 * tick[:max(0, min(tl, n - s))]
    out = out[:int(SR * total)]
    t = t[:len(out)]
    music = out * np.clip(t / 0.4, 0, 1) * np.clip((total - t) / 1.0, 0, 1)
    music /= (np.abs(music).max() + 1e-9)
    if voice_path:
        with wave.open(voice_path) as w:
            vsr, ch = w.getframerate(), w.getnchannels()
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
        if ch == 2:
            v = v.reshape(-1, 2).mean(axis=1)
        if vsr != SR:
            idx = np.arange(0, len(v), vsr / SR)
            v = np.interp(idx, np.arange(len(v)), v)
        v = v / (np.abs(v).max() + 1e-9)
        vv = np.zeros(len(music)); m = min(len(v), len(vv)); vv[:m] = v[:m]
        env = np.convolve(np.abs(vv), np.ones(int(0.2 * SR)) / int(0.2 * SR), mode="same")
        duck = 1 - 0.7 * np.clip(env * 6, 0, 1)
        mix = 0.9 * vv + 0.35 * music * duck
    else:
        mix = 0.8 * music
    mix = np.clip(mix, -1, 1) * 0.95
    data = (mix * 32767).astype(np.int16)
    return np.stack([data, data], axis=1)


def main(spec_path, out_path, voice=None):
    spec = json.load(open(spec_path))
    scenes = spec["scenes"]
    rnd = random.Random(spec.get("seed", 3))
    total = sum(s["dur"] for s in scenes)
    starts, acc = [], 0.0
    for s in scenes:
        starts.append(acc); acc += s["dur"]
    lays = [layout_scene(s) for s in scenes]

    # jadwal kemunculan kata
    word_times = []
    for si, (s, L) in enumerate(zip(scenes, lays)):
        nw = len(L["words"])
        base = 0.35 if s.get("num") else 0.12
        gap = min(0.16, (s["dur"] * 0.5) / max(1, nw))
        for wi, w in enumerate(L["words"]):
            w["t0"] = base + wi * gap
            word_times.append(starts[si] + w["t0"])
        for row in L["rows"]:
            row["t_end"] = row["words"][-1]["t0"] + 0.25

    # latar
    grad = np.linspace(0, 1, H)[:, None]
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for i in range(3):
        arr[:, :, i] = NAVY[i] * (1 - grad) + NAVY2[i] * grad
    bg = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    glow_gold = glow_sprite(520, GOLD, 70)
    glow_blue = glow_sprite(600, (90, 120, 230), 60)
    stars = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([1.5, 2, 2.5, 3.2]),
              rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.8), rnd.uniform(-10, -40)) for _ in range(110)]
    handle_f = font(IM, 36)

    tmpd = tempfile.mkdtemp()
    vpath = os.path.join(tmpd, "v.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", vpath],
                            stdin=subprocess.PIPE)
    beat = 60.0 / BPM
    nframes = int(total * FPS)
    for fi in range(nframes):
        t = fi / FPS
        frame = bg.copy()
        # cahaya bergerak
        gx = W / 2 + 260 * math.sin(t * 0.5); gy = 650 + 180 * math.cos(t * 0.37)
        frame.alpha_composite(glow_gold, (int(gx - 520), int(gy - 520)))
        bx = W / 2 - 300 * math.sin(t * 0.33); by = 1350 + 160 * math.sin(t * 0.45)
        frame.alpha_composite(glow_blue, (int(bx - 600), int(by - 600)))
        frame = frame.convert("RGB")
        d = ImageDraw.Draw(frame, "RGBA")
        pulse = max(0.0, 1 - ((t % beat) / beat) * 2.5) if t > 1.5 else 0.0
        for x, y, r, ph, sp, vy in stars:
            yy = (y + vy * t) % H
            a = int(80 + 150 * (0.5 + 0.5 * math.sin(ph + t * sp * 2)))
            rr = r * (1 + 0.5 * pulse)
            d.ellipse([x - rr, yy - rr, x + rr, yy + rr], fill=(240, 225, 175, a))

        si = max(i for i, s0 in enumerate(starts) if s0 <= t + 1e-6)
        lt = t - starts[si]; dur = scenes[si]["dur"]; L = lays[si]
        last = si == len(scenes) - 1
        out_p = 1.0 if last else ease_out((dur - lt) / 0.22)
        zoom_out = 1.0 if last else 1 + 0.06 * (1 - out_p)

        # bintang atas berputar pelan & berdenyut ikut ketukan
        R = 48 * (1 + 0.12 * pulse)
        d.polygon(star_poly(W / 2, 300, R, R * 0.42, rot=0.15 * math.sin(t)), fill=GOLD + (255,))

        # angka
        if L["num"]:
            p = back_out(lt / 0.4)
            cx, cy = L["num"]
            rr = 110 * p * zoom_out
            if rr > 2:
                a = int(255 * out_p)
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=GOLD + (a,))
                nf = font(PB, max(10, int(140 * p)))
                tw = d.textlength(scenes[si]["num"], font=nf)
                d.text((cx - tw / 2, cy - nf.size * 0.62), scenes[si]["num"], font=nf, fill=NAVY + (a,))
            # percikan
            if lt < 0.9:
                k = lt / 0.9
                for j in range(14):
                    ang = j * 2 * math.pi / 14
                    dist = 120 + 230 * ease_out(k)
                    sx, sy = cx + dist * math.cos(ang), cy + dist * math.sin(ang)
                    sr = 14 * (1 - k)
                    if sr > 1:
                        d.polygon(star_poly(sx, sy, sr, sr * 0.45, rot=ang), fill=GOLD + (int(255 * (1 - k)),))

        # sorotan stabilo di belakang baris emas
        for row in L["rows"]:
            row["hl_x"] = -1
            if not row["acc"]:
                continue
            k = ease_out((lt - row["t_end"]) / 0.35)
            if k <= 0:
                continue
            x0, x1 = row["x0"] - 16, row["x1"] + 16
            row["hl_x"] = x0 + (x1 - x0) * k
            d.rounded_rectangle([x0, row["y0"], row["hl_x"], row["y1"]], radius=14,
                                fill=GOLD + (int(255 * out_p),))
        # kata-kata
        for w in L["words"]:
            p = (lt - w["t0"]) / 0.28
            if p <= 0:
                continue
            sc = back_out(p) * zoom_out
            a = ease_out(p) * out_p
            im = w["img_hl"] if (w["acc"] and w["row"]["hl_x"] >= w["cx"]) else w["img"]
            if abs(sc - 1) > 0.01:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
            if a < 0.99:
                im = im.copy()
                im.putalpha(im.getchannel("A").point(lambda v, a=a: int(v * a)))
            cx = W / 2 + (w["cx"] - W / 2) * zoom_out
            cy = H / 2 + (w["cy"] - H / 2) * zoom_out
            frame.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

        # kilatan transisi
        if si > 0 and lt < 0.15:
            d.rectangle([0, 0, W, H], fill=(255, 245, 220, int(70 * (1 - lt / 0.15))))

        d.rectangle([0, H - 14, int(W * t / total), H], fill=GOLD + (220,))
        tw = d.textlength("@motivasihoki", font=handle_f)
        d.text(((W - tw) / 2, H - 130), "@motivasihoki", font=handle_f, fill=MUTED + (255,))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close(); proc.wait()

    audio = synth_audio(total, starts, scenes, word_times, voice)
    apath = os.path.join(tmpd, "a.wav")
    with wave.open(apath, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(audio.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vpath, "-i", apath, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    cover_t = starts[0] + min(scenes[0]["dur"] - 0.3, 1.8)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{cover_t:.2f}", "-i", out_path,
                    "-frames:v", "1", "-q:v", "2", os.path.splitext(out_path)[0] + "_cover.jpg"], check=True)
    print("ok", out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
