import json, math, subprocess, sys, os
from PIL import Image, ImageDraw
from scenes import *

FPS = 30
# Each segment: captions as list of chunks; '*' marks keyword (white bold) and '^' marks hook keyword (yellow)
SEGS = [
    ("tag",     ["¿Por qué todo", "cuesta ^$9.900^", "y no *$10.000*?"]),
    ("coin",    ["No es por los", "*cien pesos*"]),
    ("mall",    ["Vas al", "*centro comercial*", "ves unos tenis", "en *$199.900*"]),
    ("think",   ["y tu cabeza dice:", "“190 y *algo*”"]),
    ("reveal",  ["Pero no.", "Son *$200.000*", "Te faltan", "*cien pesos*"]),
    ("peor",    ["Y lo *PEOR:*", "tú ya lo sabes…", "y aun así *funciona*"]),
    ("brain",   ["Tu cerebro lee", "de *izquierda*", "a derecha", "y se queda con", "el *primer número*"]),
    ("scale",   ["*9 mil* se siente", "MUCHO menos", "que *10 mil*", "aunque la diferencia", "sea una *moneda*"]),
    ("title",   ["Se llama", "*efecto del*", "*dígito izquierdo*"]),
    ("mega",    ["Y hay más:", "un precio que", "termina en *9*", "grita *“oferta”*"]),
    ("luxe",    ["Por eso las marcas", "de *lujo*", "hacen lo contrario…", "precios *redondos*"]),
    ("round",   ["Un bolso de lujo", "no vale", "*$2.999.000*", "Vale *$3.000.000*", "Redondo se siente", "*EXCLUSIVO*"]),
    ("pacho1",  ["Si tienes un negocio:", "¿vendes por *precio*?", "Termina en *900*"]),
    ("pacho2",  ["¿Vendes", "*exclusividad*?", "*Redondea*"]),
    ("mix",     ["Pero nunca *mezcles*", "los dos", "en la misma *vitrina*"]),
    ("end",     ["*Dato…*", "la próxima vez", "que veas un *$9.900*", "vas a preguntarte", "otra vez:", "¿por qué no *$10.000*?"]),
]

def parse_chunk(ch):
    out = []; mode = None; buf = ""
    for c in ch:
        if c in "*^":
            if buf: out.append((buf, mode)); buf = ""
            mode = None if mode == c else c
        else: buf += c
    if buf: out.append((buf, mode))
    return out

def draw_caption(img, chunk, prog, big=False):
    parts = parse_chunk(chunk)
    words = []
    for txt, mode in parts:
        for w in txt.split(" "):
            if w: words.append((w, mode))
    sz = 92 if big else 80
    d = ImageDraw.Draw(img)
    widths = []
    for w, m in words:
        f = font(int(sz * (1.25 if m == "^" else 1)))
        bb = d.textbbox((0, 0), w, font=f); widths.append(bb[2] - bb[0])
    sp = int(sz * 0.28); total = sum(widths) + sp * (len(words) - 1)
    lines = [[]]; lw = 0
    for i, wd in enumerate(widths):
        if lw + wd > 940 and lines[-1]: lines.append([]); lw = 0
        lines[-1].append(i); lw += wd + sp
    y0 = 430 - (len(lines) - 1) * 55
    n = len(words)
    for li, line in enumerate(lines):
        lwid = sum(widths[i] for i in line) + sp * (len(line) - 1)
        x = (W - lwid) / 2; y = y0 + li * 112
        for i in line:
            w, m = words[i]
            appear = clamp((prog * (n + 1.5) - i) / 1.0)
            if appear <= 0: x += widths[i] + sp; continue
            s = ease_back(appear)
            f = font(max(8, int(sz * (1.25 if m == "^" else 1) * (0.6 + 0.4 * s))))
            col = YELLOW if m == "^" else (WHITE if m == "*" else (217, 217, 217))
            bb = d.textbbox((0, 0), w, font=f)
            cx = x + widths[i] / 2; ww = bb[2] - bb[0]; hh = bb[3] - bb[1]
            d.text((cx - ww / 2 - bb[0] + 4, y - hh / 2 - bb[1] + 6), w, font=f, fill=(0, 0, 0, 120))
            d.text((cx - ww / 2 - bb[0], y - hh / 2 - bb[1]), w, font=f, fill=col + (255,), stroke_width=3 if m else 0, stroke_fill=(0, 0, 0, 90))
            x += widths[i] + sp

# ---------- scene art: f(t, dur) -> RGBA image, cam(t) ----------
def S_tag(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110)
    particles(img, t)
    person(img, W / 2, 1300, 1.05, mouth="o", look=(0, -1), brows=1)
    sw = math.sin(t * 3) * 8
    p = ease_back(t / 0.35)
    paste_rot(img, price_tag("$9.900", 0.4 + 0.75 * p), W / 2 + 40, 820 + math.sin(t * 2.5) * 15, sw)

def S_coin(t, D, img):
    glow(img, W / 2, 1000, 700, (255, 200, 90), 90); particles(img, t)
    y = 650 + ease_out(t / D) * 500
    d = ImageDraw.Draw(img); shadow_ellipse(d, W / 2, 1450, 200 * (0.4 + 0.6 * ease_out(t / D)), 40)
    coin(img, W / 2, y, 230, t * 6)

def S_mall(t, D, img):
    split = 0.31
    if t < D * split:
        d = ImageDraw.Draw(img)
        # top-down mall floor
        for i in range(-2, 12):
            for j in range(-2, 18):
                c = (225, 220, 210) if (i + j) % 2 else (205, 200, 192)
                d.rectangle((i * 120, j * 120 - (t * 60) % 120, i * 120 + 120, j * 120 + 120 - (t * 60) % 120), fill=c + (255,))
        for k, (sx, sy, col) in enumerate([(150, 300, ORANGE), (930, 400, RED), (150, 1200, BLUE), (930, 1500, (90, 170, 110))]):
            d.rounded_rectangle((sx - 130, sy - 180, sx + 130, sy + 180), radius=20, fill=col + (255,))
            d.rectangle((sx - 110, sy - 160, sx + 110, sy + 160), fill=(255, 250, 235, 255))
        import random as R; R.seed(3)
        for k in range(16):
            px = 330 + R.random() * 420; py = (R.random() * H + t * (40 + k * 6) * (1 if k % 2 else -1)) % H
            d.ellipse((px - 32, py - 32, px + 32, py + 32), fill=[ORANGE, YELLOW, RED, BLUE, (90, 170, 110)][k % 5] + (255,))
            d.ellipse((px - 18, py - 18, px + 18, py + 18), fill=HAIR + (255,))
    else:
        t2 = t - D * split
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((90, 620, 990, 1640), radius=40, fill=(255, 250, 240, 255))
        d.rounded_rectangle((120, 650, 960, 1610), radius=30, fill=(230, 240, 255, 255))
        d.rectangle((120, 1380, 960, 1420), fill=(200, 210, 230, 255))
        glow(img, W / 2, 1100, 500, (255, 255, 255), 140)
        sneaker(img, W / 2, 1250, 1.35)
        p = ease_back(t2 / 0.4)
        paste_rot(img, price_tag("$199.900", 0.3 + 0.55 * p, fs=105, w=600), W / 2 + 140, 900, -8 + math.sin(t * 3) * 4)
        if t2 < 0.25:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - t2 / 0.25)))))

def S_think(t, D, img):
    rays(img, W / 2, 1300, 14, t * 0.1, (60, 120, 230), 30); particles(img, t)
    person(img, W / 2 - 120, 1350, 1.0, mouth="smile", look=(1, -1), brows=-1)
    p = ease_back(t / 0.4)
    d = ImageDraw.Draw(img)
    for i, (bx, by, r) in enumerate([(560, 960, 22), (620, 890, 34)]):
        if p > 0.2 * i: d.ellipse((bx - r, by - r, bx + r, by + r), fill=WHITE + (255,))
    if p > 0.3:
        s = clamp(p)
        cx, cy = 720, 720
        d.ellipse((cx - 300 * s, cy - 170 * s, cx + 300 * s, cy + 170 * s), fill=WHITE + (255,))
        if s > 0.6:
            text_c(img, "190 y algo", cx, cy - 20, int(76 * s), NAVY)
            text_c(img, "😎" if False else "¡barato!", cx, cy + 70, int(50 * s), ORANGE)

def S_reveal(t, D, img):
    glow(img, W / 2, 1050, 700, (255, 80, 80), 70); particles(img, t)
    k = clamp((t - 0.5) / 0.5)
    txt = "$199.900" if k < 0.5 else "$200.000"
    sh = (math.sin(t * 60) * 18 * (1 - clamp((t - 0.9) / 0.5))) if t > 0.7 else 0
    paste_rot(img, price_tag(txt, 1.1 + 0.15 * math.sin(k * math.pi), fs=105, w=600, red=k >= 0.5), W / 2 + sh, 1000, 0)
    if t > 2.5:
        p = ease_back((t - 2.5) / 0.4)
        coin(img, W / 2, 1450, int(120 * clamp(p, 0, 1.2)), t * 4)
        text_c(img, "- $100", W / 2, 1640, int(70 * clamp(p)), RED)

def S_peor(t, D, img):
    rays(img, W / 2, 1150, 20, t * 0.6, (255, 210, 63), 40)
    glow(img, W / 2, 1150, 600, (255, 180, 60), 90); particles(img, t)
    person(img, W / 2, 1320, 1.05, mouth="o" if t < D * 0.5 else "grin", look=(0, 0), brows=1.5 if t < D * 0.5 else -1)
    if t > D * 0.5:
        d = ImageDraw.Draw(img); p = ease_back((t - D * 0.5) / 0.35)
        cx, cy = 820, 1500
        d.rounded_rectangle((cx - 150 * p, cy - 95 * p, cx + 150 * p, cy + 95 * p), radius=int(22 * p) + 1, fill=(30, 30, 40, 255))
        d.rectangle((cx - 150 * p, cy - 50 * p, cx + 150 * p, cy - 20 * p), fill=(80, 80, 90, 255))
        d.rounded_rectangle((cx - 120 * p, cy + 10 * p, cx - 50 * p, cy + 55 * p), radius=8, fill=YELLOW + (255,))

def S_brain(t, D, img):
    glow(img, W / 2, 1000, 650, (255, 140, 180), 80); particles(img, t)
    look = math.sin(t * 2.2)
    brain(img, W / 2, 900, 1.15, look, t)
    # number being read
    d = ImageDraw.Draw(img); nums = "9.900"
    f = font(220); tw = d.textlength(nums, font=f); x0 = W / 2 - tw / 2
    hi = int(clamp(t / (D * 0.6)) * len(nums))
    x = x0
    for i, ch in enumerate(nums):
        col = YELLOW if i == 0 else ((255, 255, 255) if i < hi else (120, 140, 180))
        d.text((x, 1300), ch, font=f, fill=col); x += d.textlength(ch, font=f)
    ax = x0 + clamp(t / (D * 0.6)) * tw
    d.polygon([(ax, 1600), (ax - 40, 1660), (ax + 40, 1660)], fill=YELLOW)
    d.line((x0, 1630, ax, 1630), fill=YELLOW, width=10)

def S_scale(t, D, img):
    glow(img, W / 2, 1100, 700, (100, 150, 255), 90); particles(img, t)
    tilt = 18 * ease_out(t / 1.2) + math.sin(t * 3) * 1.5
    (lx, ly), (rx, ry) = scale_balance(img, W / 2, 820, tilt)
    text_c(img, "9", lx, ly - 70, 150, YELLOW, 6, NAVY)
    text_c(img, "10", rx, ry - 110, 260, WHITE, 8, NAVY)
    if t > D * 0.7:
        coin(img, W / 2, 1600, 100, t * 5)

def S_title(t, D, img):
    rays(img, W / 2, 1100, 18, -t * 0.2, (255, 210, 63), 30)
    glow(img, W / 2, 1100, 620, (255, 210, 90), 100); particles(img, t)
    d = ImageDraw.Draw(img); p = ease_back(t / 0.5)
    cx, cy = W / 2, 1150; r = 240 * p
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=max(1, int(30 * p)))
    d.line((cx + r * 0.7, cy + r * 0.7, cx + r * 1.5, cy + r * 1.5), fill=WHITE, width=max(1, int(46 * p)))
    text_c(img, "9", cx, cy - 10, int(300 * p) + 1, YELLOW)

def S_mega(t, D, img):
    rays(img, W / 2 + 200, 1150, 16, t * 0.4, (255, 90, 90), 40); particles(img, t)
    megaphone(img, W / 2 - 160, 1150, 1.15, math.sin(t * 40) * 6)
    import random as R
    for k in range(5):
        st = 0.3 + k * 0.35
        if t > st:
            p = ease_back((t - st) / 0.4); R.seed(k)
            x = 300 + R.random() * 520; y = 650 + k * 230
            lay = price_tag("OFERTA", 0.55 * p + 0.01, color=YELLOW, txtcol=RED, w=520, fs=110, red=True)
            paste_rot(img, lay, x + 100, y, R.uniform(-15, 15))

def S_luxe(t, D, img):
    shop_bg(img, t, luxe=True)
    bokeh(img, t, (212, 175, 55)); particles(img, t, (255, 230, 150), 120)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((280, 1300, 800, 1420), radius=20, fill=(60, 45, 70, 255))
    glow(img, W / 2, 1050, 500, (255, 220, 140), 120)
    handbag(img, W / 2, 1100, 1.0)
    p = ease_back((t - 0.4) / 0.4)
    if t > 0.4:
        paste_rot(img, price_tag("$3.000.000", 0.3 + 0.4 * clamp(p, 0, 1.1), color=(20, 15, 25), txtcol=(212, 175, 55), w=760, fs=110), W / 2 + 120, 760, -6)

def S_round(t, D, img):
    shop_bg(img, t, luxe=True); bokeh(img, t, (212, 175, 55)); particles(img, t, (255, 230, 150), 120)
    glow(img, W / 2, 1150, 600, (255, 220, 140), 110)
    handbag(img, W / 2, 1380, 0.8)
    a = clamp((t - D * 0.15) / (D * 0.25))
    paste_rot(img, price_tag("$2.999.000", 0.85, w=760, fs=110, strike=ease_out(a), color=(240, 235, 230)), W / 2, 820, 0)
    if t > D * 0.5:
        p = ease_back((t - D * 0.5) / 0.4)
        paste_rot(img, price_tag("$3.000.000", 0.3 + 0.62 * clamp(p, 0, 1.1), color=(20, 15, 25), txtcol=(212, 175, 55), w=760, fs=110), W / 2, 1060, -4)
    if t > D * 0.86:
        p = ease_back((t - D * 0.86) / 0.3); d = ImageDraw.Draw(img)
        for i in range(8):
            a2 = i * math.pi / 4 + t
            x = W / 2 + 430 * math.cos(a2); y = 1060 + 260 * math.sin(a2)
            r = 18 * p; d.polygon([(x, y - r * 2), (x + r * 0.6, y), (x, y + r * 2), (x - r * 0.6, y)], fill=(255, 230, 150, 255))

def S_pacho(t, D, img, mode):
    shop_bg(img, t); particles(img, t, (255, 240, 200), 90)
    person(img, W / 2 - 60, 1250, 1.0, mouth="smile", look=(1, 0), blink=(int(t * 10) % 30 == 0), jacket=(240, 240, 235),
           curly=False, mustache=True, apron=True, hair=(70, 60, 55), glasses=(mode == 2), brows=0.5)
    if mode == 1:
        for k, s in enumerate([2.6, 3.0, 3.4]):
            if t > s:
                p = ease_back((t - s) / 0.35)
                paste_rot(img, price_tag(["$4.900", "$9.900", "$19.900"][k], 0.32 + 0.18 * clamp(p, 0, 1.1), fs=110, w=540), 830, 1080 + k * 230 - 200, -10 + k * 8)
    else:
        if t > 0.4:
            p = ease_back((t - 0.4) / 0.4)
            paste_rot(img, price_tag("$50.000", 0.35 + 0.45 * clamp(p, 0, 1.1), color=(20, 15, 25), txtcol=(212, 175, 55), fs=120, w=560), 800, 920, -8)

def S_mix(t, D, img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W // 2, H), fill=(255, 200, 70, 255)); d.rectangle((W // 2, 0, W, H), fill=(28, 20, 35, 255))
    paste_rot(img, price_tag("$9.900", 0.55, color=WHITE, txtcol=RED, red=True), W / 4, 1050, -8)
    paste_rot(img, price_tag("$50.000", 0.5, color=(20, 15, 25), txtcol=(212, 175, 55), w=560), 3 * W / 4, 1150, 8)
    if t > D * 0.22:
        p = ease_back((t - D * 0.22) / 0.3); r = 330 * clamp(p, 0, 1.15)
        d = ImageDraw.Draw(img)
        d.line((W / 2 - r, 1100 - r, W / 2 + r, 1100 + r), fill=RED, width=60)
        d.line((W / 2 + r, 1100 - r, W / 2 - r, 1100 + r), fill=RED, width=60)

def S_end(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110); particles(img, t)
    person(img, W / 2, 1300, 1.05, mouth="o" if t > D * 0.6 else "smile", look=(0, -1), brows=1)
    paste_rot(img, price_tag("$9.900", 1.15), W / 2 + 40, 820 + math.sin(t * 2.5) * 15, math.sin(t * 3) * 8)
    if t > D * 0.55:
        p = clamp((t - D * 0.55) / 1.6)
        bx, by = W / 2, 1690
        follow_button(img, bx, by, p)
        cx = lerp(W / 2 + 300, bx + 60, ease_out(p / 0.45)); cy = lerp(1880, by + 10, ease_out(p / 0.45))
        cursor(img, cx, cy, 1.0)
    text_c(img, "EXTRATEGYX", W / 2, 1855, 34, (255, 255, 255, 170))

SCENES = {"tag": S_tag, "coin": S_coin, "mall": S_mall, "think": S_think, "reveal": S_reveal, "peor": S_peor,
          "brain": S_brain, "scale": S_scale, "title": S_title, "mega": S_mega, "luxe": S_luxe, "round": S_round,
          "pacho1": lambda t, D, i: S_pacho(t, D, i, 1), "pacho2": lambda t, D, i: S_pacho(t, D, i, 2), "mix": S_mix, "end": S_end}
BGS = {"luxe": ((30, 22, 38), (12, 8, 18)), "round": ((30, 22, 38), (12, 8, 18)), "pacho1": ((255, 236, 205), (245, 210, 170)),
       "pacho2": ((255, 236, 205), (245, 210, 170)), "brain": ((40, 20, 70), NAVY), "mall": ((230, 225, 215), (200, 195, 185)),
       "peor": ((20, 40, 90), NAVY), "mega": ((70, 15, 30), NAVY)}
IMPACT = {"tag", "reveal", "peor", "title", "mega", "mix"}

def frame(name, t, D, chunks, ctimes):
    top, bot = BGS.get(name, ((24, 60, 130), NAVY))
    img = vgrad(top, bot).convert("RGBA")
    SCENES[name](t, D, img)
    # camera: slow push + punch-in at start
    z = 1.0 + 0.06 * (t / max(D, 0.1)) + (0.10 * (1 - ease_out(t / 0.25)) if name in IMPACT else 0.04 * (1 - ease_out(t / 0.3)))
    sx = sy = 0
    if name in IMPACT and t < 0.3:
        sx = math.sin(t * 90) * 14 * (1 - t / 0.3); sy = math.cos(t * 70) * 10 * (1 - t / 0.3)
    cw, ch = W / z, H / z
    x0 = (W - cw) / 2 + sx; y0 = (H - ch) / 2 + sy
    img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    # vignette-ish top darkening for caption legibility
    img.alpha_composite(TOPSHADE)
    # caption
    for k, (cs, ce) in enumerate(ctimes):
        if cs <= t < ce:
            draw_caption(img, chunks[k], (t - cs) / max(0.35, min(0.8, ce - cs)), big=(name == "tag"))
    return img.convert("RGB")

TOPSHADE = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_d = ImageDraw.Draw(TOPSHADE)
for y in range(0, 760):
    _d.line((0, y, W, y), fill=(0, 0, 0, int(110 * (1 - y / 760) ** 1.5)))

def chunk_times(chunks, D, wts=None):
    L = [max(3, len(c.replace("*", "").replace("^", ""))) for c in chunks]
    tot = sum(L); out = []; acc = 0
    for l in L:
        out.append((acc / tot * D, (acc + l) / tot * D)); acc += l
    return out

def render_scene(idx, start, end, outdir, ctimes=None):
    name, chunks = SEGS[idx]; D = end - start
    if ctimes is None: ctimes = chunk_times(chunks, D)
    n = int(round(D * FPS))
    tmp = f"{outdir}/s{idx:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(frame(name, f / FPS, D, chunks, ctimes).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, f"{outdir}/s{idx:02d}.mp4")
    return n

if __name__ == "__main__":
    timing = json.load(open(sys.argv[1])); outdir = sys.argv[2]; idxs = [int(x) for x in sys.argv[3].split(",")]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        seg = timing[i]
        render_scene(i, seg["start"], seg["end"], outdir, [tuple(x) for x in seg["chunks"]] if seg.get("chunks") else None)
        print("done", i, flush=True)
