"""Reels "hitung-hitungan di buku catatan" @motivasihoki (gaya edukasi praktis).

Tulisan tangan muncul seperti sedang ditulis pena di kertas bergaris, angka penting dilingkari
merah, maskot Bintang menemani di pojok, dan subtitle karaoke tebal di bawah mengikuti narasi.

Pemakaian:
  python3 -I tools/voice.py spec.json spec_bersuara.json narasi.wav     # isi "dur" dari narasi
  python3 tools/explainer.py spec_bersuara.json output.mp4 narasi.wav

spec.json:
{
  "seed": 2,
  "hook": "GAJI 5 JUTA TAPI SELALU HABIS?",            # banner besar di adegan 1 (opsional)
  "scenes": [
    {"lines": [{"t": "Gaji  Rp5.000.000"},
               {"t": "Tgl 20 sudah habis?", "color": "red", "circle": "habis?"}],
     "say": "Gaji lima juta, tapi tanggal dua puluh sudah habis?", "mood": "surprised", "dur": 4},
    {"keep": true, "lines": [{"t": "20% Tabungan = Rp1.000.000", "circle": "Rp1.000.000", "underline": true}],
     "say": "...", "mood": "happy", "dur": 4}
  ]
}
- lines[].t        : teks tulisan tangan (maks ±20 karakter per baris agar muat)
- lines[].color    : ink (biru tua, default) | red | green | black
- lines[].circle   : potongan teks di baris itu yang dilingkari merah setelah ditulis
- lines[].underline: garis bawah merah di seluruh baris
- lines[].size     : ukuran huruf (default 84; judul/penutup boleh 100–110)
- keep             : true = lanjut menulis di halaman yang sama (baris lama tetap ada)
- mood             : ekspresi Bintang di pojok (neutral|happy|surprised|determined|sad)
- say              : narasi (wajib untuk subtitle karaoke & suara)
Hasil: MP4 1080x1920 30fps + <output>_cover.jpg.
"""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story import draw_star_char, ease, back_out  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
HAND = os.path.join(HERE, "fonts", "Kalam-Bold.ttf")
PB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
INK = {"ink": (28, 44, 110), "red": (205, 30, 40), "green": (20, 130, 70), "black": (25, 25, 30)}
PAPER = (250, 248, 240)
FIRST_RULE, LEFT, LINE_H = 500, 120, 120
MAX_SLOTS = 8


def font(p, s):
    return ImageFont.truetype(p, s)


def make_paper(rnd):
    arr = np.full((H + 200, W + 200, 3), PAPER, np.float32)
    noise = np.random.default_rng(rnd.randint(0, 999)).normal(0, 3.2, arr.shape[:2])
    arr += noise[:, :, None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in range(FIRST_RULE + 100 - LINE_H * 4, H + 200, LINE_H):
        d.line([(0, y), (W + 200, y)], fill=(170, 200, 230), width=3)
    d.line([(LEFT + 60, 0), (LEFT + 60, H + 200)], fill=(235, 150, 150), width=4)
    # vinyet halus
    v = Image.new("L", im.size, 0)
    ImageDraw.Draw(v).ellipse([-300, -200, W + 500, H + 400], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    shade = Image.new("RGB", im.size, (215, 205, 185))
    return Image.composite(im, shade, v)


def layout(scenes):
    """Tentukan posisi setiap baris di halaman (mengikuti keep / ganti halaman)."""
    pages, cur = [], []
    slot = 0
    def nslots(ln):
        return max(1, math.ceil(ln.get("size", 84) * 1.25 / LINE_H))
    for si, sc in enumerate(scenes):
        need = sum(nslots(ln) for ln in sc["lines"])
        if (not sc.get("keep") or si == 0 or slot + need > MAX_SLOTS) and cur:
            pages.append(cur); cur, slot = [], 0
        sc["_page"] = len(pages)
        for ln in sc["lines"]:
            f = font(HAND, ln.get("size", 84))
            slot += nslots(ln) - 1
            rule_y = FIRST_RULE + slot * LINE_H
            asc, _ = f.getmetrics()
            cur.append({"scene": si, "ln": ln, "font": f, "x": LEFT + 90, "y": int(rule_y - asc + 10)})
            slot += 1
    pages.append(cur)
    for pi, pg in enumerate(pages):
        for it in pg:
            it["page"] = pi
    return pages


def text_sprite(it):
    ln = it["ln"]; f = it["font"]
    col = INK.get(ln.get("color", "ink"), INK["ink"])
    tmp = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    w = int(tmp.textlength(ln["t"], font=f)) + 30
    h = int(f.size * 1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((6, 0), ln["t"], font=f, fill=col + (255,))
    it["sprite"] = im
    it["w"] = w
    if ln.get("circle") and ln["circle"] in ln["t"]:
        pre = ln["t"][:ln["t"].index(ln["circle"])]
        x0 = tmp.textlength(pre, font=f); x1 = x0 + tmp.textlength(ln["circle"], font=f)
        it["circ"] = (x0, x1)


def schedule(scenes, pages):
    for si, sc in enumerate(scenes):
        items = [it for pg in pages for it in pg if it["scene"] == si]
        span = max(0.8, sc["dur"] * 0.45)
        total_chars = sum(len(it["ln"]["t"]) for it in items) or 1
        t = 0.25
        for it in items:
            dt = span * len(it["ln"]["t"]) / total_chars
            it["t0"], it["t1"] = t, t + dt
            t += dt + 0.12


def caption_chunks(say, dur):
    words = say.replace("  ", " ").split()
    if not words:
        return []
    chunks, i = [], 0
    while i < len(words):
        n = 3 if len(words) - i != 4 else 2
        chunks.append(words[i:i + n]); i += n
    lead, speak = 0.25, max(0.5, dur - 0.6)
    nchar = sum(len(w) + 1 for w in words)
    out, t = [], lead
    for ch in chunks:
        c = sum(len(w) + 1 for w in ch)
        wt = []
        for w in ch:
            wt.append(t); t += speak * (len(w) + 1) / nchar
        out.append((ch, wt, t))
    return out


def draw_caption(frame, lt, chunks):
    cur = None
    for ch in chunks:
        if ch[1][0] <= lt:
            cur = ch
    if not cur:
        return
    words, wts, tend = cur
    f = font(PB, 64)
    d = ImageDraw.Draw(frame)
    up = [w.upper().strip(",.!?;:") for w in words]
    sp = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w in up]
    x = (W - (sum(widths) + sp * (len(up) - 1))) / 2
    y = 1560
    act = max(i for i, t in enumerate(wts) if t <= lt)
    for i, (w, ww) in enumerate(zip(up, widths)):
        if i == act:
            d.rounded_rectangle([x - 14, y - 4, x + ww + 14, y + 86], radius=14, fill=(110, 40, 200))
        d.text((x, y), w, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(15, 15, 20))
        x += ww + sp


def synth(total, scenes, starts, pages, voice):
    n = int(SR * total) + SR
    t = np.arange(n) / SR
    out = np.zeros(n)
    # musik lo-fi lembut: akor + ketukan pelan
    prog = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0],
            [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 349.23]]
    bar = 60 / 84 * 4
    for k in range(int(total / bar) + 2):
        ch = prog[k % 4]; a = k * bar
        env = np.clip((t - a) / 0.3, 0, 1) * np.clip((a + bar + 0.3 - t) / 0.4, 0, 1)
        for fq in ch:
            out += env * np.sin(2 * np.pi * fq * t) * np.exp(-((t - a) % bar) * 0.6) / 5
        out += env * 0.4 * np.sin(2 * np.pi * ch[0] / 2 * t)
    beat = 60 / 84
    kl = int(0.2 * SR); kt = np.arange(kl) / SR
    kick = np.sin(2 * np.pi * (45 + 70 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 16)
    rng = np.random.default_rng(5)
    hat = np.diff(rng.standard_normal(int(0.04 * SR)), prepend=0) * np.exp(-np.arange(int(0.04 * SR)) / SR * 100)
    b = 0
    while b * beat < total:
        s = int(b * beat * SR)
        if b % 2 == 0:
            e = min(kl, n - s); out[s:s + e] += 0.5 * kick[:e]
        hs = int((b + 0.5) * beat * SR); e = min(len(hat), n - hs)
        if e > 0:
            out[hs:hs + e] += 0.05 * hat[:e]
        b += 1
    music = out / (np.abs(out).max() + 1e-9)
    # suara pena menggores saat menulis
    scr = np.zeros(n)
    noise = rng.standard_normal(n)
    hp = noise - np.convolve(noise, np.ones(6) / 6, mode="same")
    for si, sc in enumerate(scenes):
        for pg in pages:
            for it in pg:
                if it["scene"] != si:
                    continue
                a, bb = starts[si] + it["t0"], starts[si] + it["t1"]
                m = (t >= a) & (t < bb)
                mod = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * t[m]))
                scr[m] += hp[m] * mod
    scr = scr / (np.abs(scr).max() + 1e-9)
    mix_m = 0.30 * music + 0.10 * scr
    if voice:
        with wave.open(voice) as w:
            vsr, chn = w.getframerate(), w.getnchannels()
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
        if chn == 2:
            v = v.reshape(-1, 2).mean(axis=1)
        if vsr != SR:
            v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
        v /= np.abs(v).max() + 1e-9
        vv = np.zeros(n); m = min(len(v), n); vv[:m] = v[:m]
        env = np.convolve(np.abs(vv), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
        mix = 0.95 * vv + mix_m * (1 - 0.6 * np.clip(env * 6, 0, 1))
    else:
        mix = mix_m * 2.2
    mix = mix[:int(total * SR)]
    tt = np.arange(len(mix)) / SR
    mix *= np.clip(tt / 0.3, 0, 1) * np.clip((total - tt) / 0.8, 0, 1)
    mix = np.clip(mix / (np.abs(mix).max() + 1e-9) * 0.95, -1, 1)
    d16 = (mix * 32767).astype(np.int16)
    return np.stack([d16, d16], axis=1)


def main(spec_path, out_path, voice=None):
    spec = json.load(open(spec_path))
    scenes = spec["scenes"]
    rnd = random.Random(spec.get("seed", 2))
    starts, acc = [], 0.0
    for s in scenes:
        starts.append(acc); acc += s["dur"]
    total = acc
    pages = layout(scenes)
    for pg in pages:
        for it in pg:
            text_sprite(it)
    schedule(scenes, pages)
    caps = [caption_chunks(s.get("say", ""), s["dur"]) for s in scenes]
    paper = make_paper(rnd)
    hook = spec.get("hook")
    hook_f = font(PB, 80)

    tmpd = tempfile.mkdtemp(); vpath = os.path.join(tmpd, "v.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "19", "-pix_fmt", "yuv420p", vpath], stdin=subprocess.PIPE)
    page_switch = {}
    for fi in range(int(total * FPS)):
        t = fi / FPS
        si = max(i for i, s0 in enumerate(starts) if s0 <= t + 1e-6)
        sc = scenes[si]; lt = t - starts[si]
        pi = sc["_page"]
        # kamera bergerak pelan (zoom & geser)
        z = 1.0 + 0.035 * (0.5 + 0.5 * math.sin(t * 0.35))
        ox = 100 + 40 * math.sin(t * 0.21); oy = 100 + 50 * math.sin(t * 0.17)
        cw, ch = int(W / z), int(H / z)
        big = paper.copy()
        d = ImageDraw.Draw(big, "RGBA")
        O = 100  # konten ditulis di koordinat kertas supaya ikut bergerak bersama kamera
        pen = None
        for it in pages[pi]:
            sstart = starts[it["scene"]]
            if t < sstart + it["t0"]:
                continue
            p = 1.0 if t >= sstart + it["t1"] else (t - sstart - it["t0"]) / (it["t1"] - it["t0"])
            spr = it["sprite"]
            wv = max(1, int(spr.width * p))
            big.paste(spr.crop((0, 0, wv, spr.height)), (it["x"] + O, it["y"] + O), spr.crop((0, 0, wv, spr.height)))
            if p < 1:
                pen = (it["x"] + O + wv, it["y"] + O + it["font"].size * 0.95)
            done_t = t - (sstart + it["t1"])
            fsz = it["font"].size
            if it["ln"].get("underline") and done_t > 0:
                k = ease(done_t / 0.35)
                yy = it["y"] + O + fsz * 1.22
                d.line([it["x"] + O, yy, it["x"] + O + (it["w"] - 20) * k, yy + 6 * k], fill=INK["red"] + (255,), width=8)
            if "circ" in it and done_t > 0:
                k = ease(done_t / 0.5)
                x0, x1 = it["circ"]
                cx = it["x"] + O + (x0 + x1) / 2 + 6; cy = it["y"] + O + fsz * 0.66
                rx = (x1 - x0) / 2 + 26; ry = fsz * 0.62
                d.arc([cx - rx, cy - ry, cx + rx, cy + ry], -100, -100 + 380 * k, fill=INK["red"] + (255,), width=9)
        # pena
        if pen:
            px, py = pen
            d.polygon([(px, py), (px + 22, py - 30), (px + 150, py - 250), (px + 128, py - 266), (px - 2, py - 48)],
                      fill=(40, 40, 48, 255))
            d.polygon([(px, py), (px + 22, py - 30), (px - 2, py - 48)], fill=(200, 160, 90, 255))
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=INK["ink"] + (255,))
        frame = big.crop((int(ox), int(oy), int(ox) + cw, int(oy) + ch)).resize((W, H), Image.BILINEAR)
        d = ImageDraw.Draw(frame, "RGBA")
        # banner hook
        if si == 0 and hook:
            # hook besar 1–2 baris, terlihat penuh sejak frame pertama (3 detik pertama menentukan)
            hf = font(PB, 92)
            words_h = hook.split(); lines_h, cur_h = [], ""
            for w_ in words_h:
                tt = (cur_h + " " + w_).strip()
                if d.textlength(tt, font=hf) <= W - 180:
                    cur_h = tt
                else:
                    lines_h.append(cur_h); cur_h = w_
            lines_h.append(cur_h)
            bh = len(lines_h) * 112 + 40
            fade = 1.0 if lt < max(0.5, sc["dur"] - 1.0) else ease((sc["dur"] - lt) / 1.0)
            d.rounded_rectangle([50, 90, W - 50, 90 + bh], radius=28, fill=(220, 35, 45, int(255 * fade)))
            yy = 108
            for ln_ in lines_h:
                tw = d.textlength(ln_, font=hf)
                d.text(((W - tw) / 2, yy), ln_, font=hf, fill=(255, 255, 255, int(255 * fade)))
                yy += 112
        # Bintang di pojok kanan bawah
        bob = 8 * math.sin(t * 3)
        pop = back_out(lt / 0.35) if si == 0 else 1.0
        draw_star_char(d, 930, 1430 + bob, 105 * pop, sc.get("mood", "neutral"), t, glow=0.25)
        draw_caption(frame, lt, caps[si])
        d.rectangle([0, H - 12, int(W * t / total), H], fill=(220, 35, 45))
        hf = font(PB, 32)
        d.text(((W - d.textlength("@motivasihoki", font=hf)) / 2, H - 120), "@motivasihoki", font=hf, fill=(120, 110, 100))
        proc.stdin.write(frame.tobytes())
    proc.stdin.close(); proc.wait()
    audio = synth(total, scenes, starts, pages, voice)
    apath = os.path.join(tmpd, "a.wav")
    with wave.open(apath, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vpath, "-i", apath, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{min(scenes[0]['dur'] - 0.2, 2.5):.2f}", "-i",
                    out_path, "-frames:v", "1", "-q:v", "2", os.path.splitext(out_path)[0] + "_cover.jpg"], check=True)
    print("ok", out_path, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
