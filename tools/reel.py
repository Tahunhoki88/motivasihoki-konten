"""Pembuat Reels @motivasihoki.

Pemakaian:  python3 -I tools/reel.py spec.json output.mp4
spec.json:
{
  "scenes": [
    {"lines": ["Berhenti scroll sebentar."], "accent": [0], "dur": 2.2, "big": true},
    {"num": "1", "lines": ["Kamu mulai capek", "jadi orang yang sama"], "accent": [1], "dur": 2.8},
    ...
  ],
  "seed": 3
}
- lines  : baris teks (dibungkus otomatis bila terlalu panjang)
- accent : indeks baris berwarna emas
- num    : (opsional) angka di lingkaran emas di atas teks
- big    : (opsional) teks lebih besar, untuk hook / penutup
Hasil: MP4 1080x1920, 30 fps, H.264 + AAC, latar musik ambient sintetis (bebas hak cipta).
"""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
NAVY = (14, 22, 48); NAVY2 = (28, 40, 82)
GOLD = (232, 184, 74); CREAM = (250, 243, 228); MUTED = (170, 180, 210)
PB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
IM = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
MARGIN = 100


def font(p, s):
    return ImageFont.truetype(p, s)


def base_bg():
    grad = np.linspace(0, 1, H)[:, None]
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for i in range(3):
        arr[:, :, i] = NAVY[i] * (1 - grad) + NAVY2[i] * grad
    return arr


def star_poly(cx, cy, R, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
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


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def render_scene_layers(scene):
    """Kembalikan list (img RGBA, y_target) per baris supaya bisa dianimasikan."""
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    big = scene.get("big", False)
    f = font(PB, 92 if big else 80)
    acc = set(scene.get("accent", []))
    rows = []  # (text, color)
    for i, ln in enumerate(scene["lines"]):
        for part in wrap(tmp, ln, f, W - 2 * MARGIN):
            rows.append((part, GOLD if i in acc else CREAM))
    lh = int(f.size * 1.28)
    num_h = 260 if scene.get("num") else 0
    total = num_h + lh * len(rows)
    y0 = (H - total) // 2 - 40
    layers = []
    if scene.get("num"):
        im = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([W / 2 - 105, 10, W / 2 + 105, 220], fill=GOLD + (255,))
        nf = font(PB, 130)
        tw = d.textlength(scene["num"], font=nf)
        d.text(((W - tw) / 2, 22), scene["num"], font=nf, fill=NAVY + (255,))
        layers.append((im, y0))
        y0 += num_h
    for text, col in rows:
        im = Image.new("RGBA", (W, lh + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=f)
        d.text(((W - tw) / 2 + 3, 5), text, font=f, fill=(0, 0, 0, 120))
        d.text(((W - tw) / 2, 2), text, font=f, fill=col + (255,))
        layers.append((im, y0))
        y0 += lh
    return layers


def make_audio(path, seconds):
    sr = 44100
    t = np.arange(int(sr * seconds)) / sr
    chords = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0],
              [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]]
    seg = seconds / len(chords)
    sig = np.zeros_like(t)
    for k, ch in enumerate(chords):
        a, b = k * seg, (k + 1) * seg
        env = np.clip((t - a) / 0.8, 0, 1) * np.clip((b + 0.8 - t) / 0.8, 0, 1)
        for fq in ch:
            sig += env * (np.sin(2 * np.pi * fq * t) + 0.3 * np.sin(2 * np.pi * fq * 2 * t)) / 4
    # lonceng lembut tiap pergantian adegan diatur dari luar? cukup kilau tinggi acak
    rng = np.random.default_rng(1)
    for _ in range(int(seconds * 1.2)):
        st = rng.uniform(0, seconds - 1)
        fq = rng.choice([1046.5, 1318.5, 1568.0, 1975.5])
        m = t >= st
        sig[m] += 0.12 * np.sin(2 * np.pi * fq * (t[m] - st)) * np.exp(-(t[m] - st) * 3)
    sig *= 0.5 + 0.5 * (0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t))
    fade = np.clip(t / 1.0, 0, 1) * np.clip((seconds - t) / 1.2, 0, 1)
    sig = sig * fade
    sig = sig / (np.abs(sig).max() + 1e-9) * 0.5
    data = (sig * 32767).astype(np.int16)
    st = np.stack([data, data], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(st.tobytes())


def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    scenes = spec["scenes"]
    rnd = random.Random(spec.get("seed", 3))
    bg = base_bg()
    stars = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([1.5, 2, 2.5, 3]),
              rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.6), rnd.uniform(-8, -20)) for _ in range(90)]
    total = sum(s["dur"] for s in scenes)
    nframes = int(total * FPS)
    tmpd = tempfile.mkdtemp()
    layers = [render_scene_layers(s) for s in scenes]
    handle_f = font(IM, 36)
    bg_img = Image.fromarray(bg.astype(np.uint8))

    starts = []
    acc = 0.0
    for s in scenes:
        starts.append(acc); acc += s["dur"]

    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                             os.path.join(tmpd, "v.mp4")], stdin=subprocess.PIPE)
    for fi in range(nframes):
        t = fi / FPS
        frame = bg_img.copy()
        d = ImageDraw.Draw(frame, "RGBA")
        # glow emas lembut yang bernapas
        g = 0.5 + 0.5 * math.sin(t * 1.2)
        for x, y, r, ph, sp, vy in stars:
            yy = (y + vy * t) % H
            a = int(90 + 120 * (0.5 + 0.5 * math.sin(ph + t * sp * 2)))
            d.ellipse([x - r, yy - r, x + r, yy + r], fill=(235, 220, 170, a))
        # bintang besar di atas
        R = 46 + 6 * g
        d.polygon(star_poly(W / 2, 330, R, R * 0.42), fill=GOLD + (255,))
        # adegan aktif
        si = max(i for i, s0 in enumerate(starts) if s0 <= t + 1e-6)
        lt = t - starts[si]
        dur = scenes[si]["dur"]
        out_a = 1.0 if si == len(scenes) - 1 else ease((dur - lt) / 0.25)
        for li, (im, yt) in enumerate(layers[si]):
            p = ease((lt - li * 0.12) / 0.45)
            a = p * out_a
            if a <= 0:
                continue
            dy = int((1 - p) * 60)
            lay = im
            if a < 1:
                lay = im.copy()
                alpha = lay.getchannel("A").point(lambda v: int(v * a))
                lay.putalpha(alpha)
            frame.paste(lay, (0, yt + dy), lay)
        # progres & handle
        d.rectangle([0, H - 14, int(W * t / total), H], fill=GOLD + (200,))
        tw = d.textlength("@motivasihoki", font=handle_f)
        d.text(((W - tw) / 2, H - 130), "@motivasihoki", font=handle_f, fill=MUTED + (255,))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close(); proc.wait()
    make_audio(os.path.join(tmpd, "a.wav"), total)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(tmpd, "v.mp4"),
                    "-i", os.path.join(tmpd, "a.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out_path], check=True)
    # cover: frame dari adegan pertama setelah teks muncul
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(min(1.5, total - 0.1)), "-i", out_path,
                    "-frames:v", "1", "-q:v", "2", os.path.splitext(out_path)[0] + "_cover.jpg"], check=True)
    print("ok", out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
