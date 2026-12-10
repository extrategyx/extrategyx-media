"""Video v2: Princesa como narradora con sincronía de labios. Reutiliza las escenas de render.py."""
import json, math, os, sys, subprocess
from PIL import Image
import render as R
from scenes import W, H, clamp, ease_back

FPS = 30
WORDS = []          # [(start, end)] palabras habladas, en segundos absolutos
STATE = {"T": 0.0}
_cache = {}

def sprite(name, k):
    key = (name, round(k, 3))
    if key not in _cache:
        im = Image.open(f"princesa/{name}.png")
        _cache[key] = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.LANCZOS)
    return _cache[key]

EXPR = {"seg": None, "t": 0.0}
def expression(T):
    """Expresión de perrita según el momento (sin mover la boca al hablar)."""
    if ((T + 1.8) % 3.7) < 0.12: return "blink"
    seg, t = EXPR["seg"], EXPR["t"]
    if seg == "peor" and t < 1.3: return "surprised"
    if seg == "think": return "curious"
    if seg in ("title",) and t < 1.0: return "curious"
    return "tongue"

def tilt_angle(T):
    seg, t = EXPR["seg"], EXPR["t"]
    if seg == "think": return 7 * ease_out(clamp(t / 0.5))
    return 2.0 * math.sin(T * 0.9)

def hop(T):
    seg, t = EXPR["seg"], EXPR["t"]
    if seg in ("end",) or (seg == "round" and t > 3.0):
        ph = (t * 2.2) % 1.0
        return -abs(math.sin(ph * math.pi)) * 22 if (t % 2.6) < 0.9 else 0
    return 0

def draw_tail(img, x, y, k, T):
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    wag = 1.0 if (T % 7.0) < 1.6 or EXPR['seg'] in ('end',) else 0.12  # mueve la cola a ratos, no todo el tiempo
    ang = math.radians(-60 + 28 * wag * math.sin(T * 9))
    L = 230 * k; pts = []
    for i in range(9):
        u = i / 8
        a2 = ang + 0.5 * u
        pts.append((x + L * u * math.cos(a2), y + L * u * math.sin(a2)))
    for i in range(len(pts) - 1):
        w = int((34 - 22 * i / 8) * k * 1.6) + 1
        d.line((pts[i], pts[i + 1]), fill=(110, 116, 125, 255), width=w)
        d.ellipse((pts[i + 1][0] - w / 2, pts[i + 1][1] - w / 2, pts[i + 1][0] + w / 2, pts[i + 1][1] + w / 2), fill=(110, 116, 125, 255))

def sprite_rot(name, k, ang):
    key = (name, round(k, 3), int(round(ang)))
    if key not in _cache:
        base = sprite(name, k)
        _cache[key] = base.rotate(int(round(ang)), resample=Image.BICUBIC, center=(base.width / 2, base.height * 0.38)) if round(ang) else base
    return _cache[key]

def draw_princesa(img, cx, cy, s=1.0, surprised=False, bob=True):
    T = STATE["T"]; k = 0.62 * s
    name = "surprised" if surprised and expression(T) != "blink" else expression(T)
    ang = tilt_angle(T)
    sp = sprite_rot(name, k, ang)
    hx, hy = 600 * k, 600 * k
    dy = (math.sin(T * 2.4) * 4 * s if bob else 0) + hop(T) * s
    x0, y0 = int(cx - hx), int(cy - hy + dy)
    draw_tail(img, x0 + 930 * k, y0 + 1480 * k, k, T)
    img.alpha_composite(sp, (x0, y0))

# reemplaza al personaje humano de las escenas por Princesa
def person_as_princesa(img, cx, cy, s=1.0, mouth="o", brows=0, **kw):
    draw_princesa(img, cx, cy - 40 * s, s * 1.05)
R.person = person_as_princesa

BASESHADE = R.TOPSHADE
STRONG = Image.new("RGBA", (W, H), (0, 0, 0, 0))
from PIL import ImageDraw as _ID
_sd = _ID.Draw(STRONG)
for y in range(0, 700):
    _sd.line((0, y, W, y), fill=(10, 20, 45, int(215 * (1 - y / 700) ** 0.9)))
STRONG_SHADE = set()
MAIN = {"tag", "think", "peor", "pacho1", "pacho2", "end"}
_orig_frame = R.frame
def frame(name, t, D, chunks, ctimes):
    EXPR["seg"], EXPR["t"] = name, t
    R.TOPSHADE = STRONG if (name in ("pacho1", "pacho2", "tip") or name in STRONG_SHADE) else BASESHADE
    img_rgb = _orig_frame(name, t, D, chunks, ctimes)
    if name in MAIN: return img_rgb
    img = img_rgb.convert("RGBA")
    p = ease_back(clamp(t / 0.3))
    draw_princesa(img, 880, 1640 + (1 - p) * 300, 0.42)
    return img.convert("RGB")

SEGS = [
    ("tag",    ["¿Por qué todo", "cuesta ^$9.900^", "y no *$10.000*?"]),
    ("coin",   ["No es por los", "*cien pesos*"]),
    ("mall",   ["Ves unos tenis", "en *$199.900*"]),
    ("think",  ["y tu cabeza dice:", "“190 y *algo*”"]),
    ("reveal", ["Pero no:", "son *$200.000*"]),
    ("peor",   ["Y lo *PEOR:*", "ya lo sabes…", "y aun así *funciona*"]),
    ("brain",  ["Tu cerebro lee", "de *izquierda*", "a derecha", "y se queda con", "el *primer número*"]),
    ("scale",  ["*9 mil* se siente", "MUCHO menos", "que *10 mil*"]),
    ("title",  ["Se llama", "*efecto del*", "*dígito izquierdo*"]),
    ("mega",   ["Y hay más:", "un precio que", "termina en *9*", "grita *“oferta”*"]),
    ("luxe",   ["Por eso las", "marcas de *lujo*", "usan precios *redondos*"]),
    ("round",  ["*$3.000.000*", "no *$2.999.000*", "Redondo se siente", "*EXCLUSIVO*"]),
    ("pacho1", ["¿Tienes un *negocio*?", "Si vendes por *precio*", "termina en *900*"]),
    ("pacho2", ["Si vendes", "*exclusividad*", "*redondea*"]),
    ("end",    ["*Dato…*", "la próxima vez", "que veas un *$9.900*", "te vas a preguntar:", "¿por qué no *$10.000*?"]),
]

def render_scene(idx, start, end, chunk_starts, outdir):
    name, chunks = SEGS[idx]; D = end - start
    ctimes = [(chunk_starts[k] - start, (chunk_starts[k + 1] if k + 1 < len(chunk_starts) else end) - start) for k in range(len(chunk_starts))]
    n = int(round(D * FPS)); tmp = f"{outdir}/s{idx:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        STATE["T"] = start + f / FPS
        p.stdin.write(frame(name, f / FPS, D, chunks, ctimes).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, f"{outdir}/s{idx:02d}.mp4")

# ---- ajustes de la auditoría (v2) ----
from scenes import *
def S_tag2(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110); particles(img, t)
    draw_princesa(img, W / 2, 1180, 1.25)
    paste_rot(img, price_tag("$9.900", 1.15 + 0.04 * math.sin(t * 5)), W / 2 + 40, 800 + math.sin(t * 2.5) * 15, math.sin(t * 3) * 8)
def S_mall2(t, D, img):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((90, 620, 990, 1640), radius=40, fill=(40, 60, 110, 255))
    d.rounded_rectangle((120, 650, 960, 1610), radius=30, fill=(28, 44, 86, 255))
    d.rectangle((120, 1380, 960, 1420), fill=(60, 80, 130, 255))
    glow(img, W / 2, 1100, 500, (255, 220, 150), 120)
    sneaker(img, W / 2, 1250, 1.35)
    p = ease_back(t / 0.4)
    paste_rot(img, price_tag("$199.900", 0.3 + 0.55 * clamp(p, 0, 1.1), fs=105, w=600), W / 2 + 140, 900, -8 + math.sin(t * 3) * 4)
def S_reveal2(t, D, img):
    glow(img, W / 2, 1050, 700, (255, 80, 80), 70); particles(img, t)
    k = clamp((t - 1.1) / 0.4)
    txt = "$199.900" if k < 0.5 else "$200.000"
    sh = (math.sin(t * 60) * 18 * (1 - clamp((t - 1.4) / 0.5))) if t > 1.25 else 0
    paste_rot(img, price_tag(txt, 1.1 + 0.15 * math.sin(k * math.pi), fs=105, w=600, red=k >= 0.5), W / 2 + sh, 1000, 0)
    if t > 1.7:
        p = ease_back((t - 1.7) / 0.4)
        text_c(img, "+ $100", W / 2, 1300, int(90 * clamp(p)) + 1, RED)
def S_round2(t, D, img):
    shop_bg(img, t, luxe=True); bokeh(img, t, (212, 175, 55)); particles(img, t, (255, 230, 150), 120)
    glow(img, W / 2, 1150, 600, (255, 220, 140), 110)
    handbag(img, W / 2, 1380, 0.8)
    p = ease_back(t / 0.35)
    paste_rot(img, price_tag("$3.000.000", 0.3 + 0.62 * clamp(p, 0, 1.1), color=(20, 15, 25), txtcol=(212, 175, 55), w=760, fs=110), W / 2, 820, -4)
    if t > 0.9:
        a = clamp((t - 1.6) / 0.8)
        q = ease_back((t - 0.9) / 0.35)
        paste_rot(img, price_tag("$2.999.000", 0.3 + 0.5 * clamp(q, 0, 1.1), w=760, fs=110, strike=ease_out(a), color=(240, 235, 230)), W / 2, 1060, 3)
    if t > D * 0.7:
        q = ease_back((t - D * 0.7) / 0.3); d = ImageDraw.Draw(img)
        for i in range(8):
            a2 = i * math.pi / 4 + t
            x = W / 2 + 430 * math.cos(a2); y = 900 + 260 * math.sin(a2)
            r = 18 * q; d.polygon([(x, y - r * 2), (x + r * 0.6, y), (x, y + r * 2), (x - r * 0.6, y)], fill=(255, 230, 150, 255))
R.SCENES.update({"tag": S_tag2, "mall": S_mall2, "reveal": S_reveal2, "round": S_round2})
R.BGS["mall"] = ((24, 60, 130), NAVY)

if __name__ == "__main__":
    plan = json.load(open(sys.argv[1])); outdir = sys.argv[2]; idxs = [int(x) for x in sys.argv[3].split(",")]
    WORDS[:] = [tuple(w) for w in plan["words"]]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        sg = plan["segs"][i]
        render_scene(i, sg["start"], sg["end"], sg["chunks"], outdir)
        print("done", i, flush=True)

