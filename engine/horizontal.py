"""Versión HORIZONTAL (1920x1080) de un video de Princesa ya hecho, redibujando sus escenas.

Las escenas se dibujaron para 1080x1920. Aquí se dibujan sobre un lienzo virtual de 2844x1920
(se muestra la franja 2844x1600 = 16:9): todo lo de la escena se desplaza al centro, y el fondo (degradado, rayos, partículas,
bandas de ancho completo) se extiende a todo el ancho. Princesa narra a la derecha.
Los tiempos de escenas y subtítulos se sacan del video vertical (cortes y cambios de subtítulo),
y el audio (voz + efectos) se reutiliza tal cual: 0 créditos.

Uso (desde engine/):
  python3 horizontal.py <num> <outdir> [escenas]     # num: 1, 3, 7, 16, 17 ...
  python3 horizontal.py <num> <outdir> sheet          # hoja de contacto
"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw

VW, VH = 1080, 1920            # coordenadas de las escenas (vertical)
Y0, YH = 210, 1600              # franja vertical que se muestra (recorta el sobrante de arriba y abajo)
WIDE = YH * 16 // 9             # lienzo virtual: 2844 x 1920, se muestra 2844 x 1600 (16:9)
DX = int(WIDE * 0.42) - VW // 2 # la escena queda un poco a la izquierda; Princesa narra a la derecha
OUT_W, OUT_H, FPS = 1920, 1080, 30

# ---------- 1. desplazamiento de todo lo que se dibuja sobre el lienzo principal ----------
_Draw = ImageDraw.Draw
def _shift_xy(xy, dx):
    if isinstance(xy, (list, tuple)) and xy and isinstance(xy[0], (list, tuple)):
        return [_shift_xy(p, dx) for p in xy]
    if isinstance(xy, (list, tuple)):
        v = list(xy)
        for i in range(0, len(v), 2): v[i] = v[i] + dx
        return type(xy)(v) if isinstance(xy, tuple) else v
    return xy
def _span_full(xy):
    """Rectángulos/líneas que cubren todo el ancho vertical se extienden a todo el ancho horizontal."""
    if isinstance(xy, (list, tuple)) and len(xy) == 4 and not isinstance(xy[0], (list, tuple)):
        x0, y0, x1, y1 = xy
        if min(x0, x1) <= 0 and max(x0, x1) >= VW:
            return (0, y0, WIDE, y1) if x0 <= x1 else (WIDE, y0, 0, y1)
    if isinstance(xy, (list, tuple)) and len(xy) == 2 and isinstance(xy[0], (list, tuple)):
        (x0, y0), (x1, y1) = xy
        if min(x0, x1) <= 0 and max(x0, x1) >= VW: return [(0, y0), (WIDE, y1)]
    return None

class OffsetDraw:
    SHAPES = {"line", "rectangle", "rounded_rectangle", "ellipse", "polygon", "text", "arc", "pieslice",
              "chord", "point", "multiline_text", "regular_polygon"}
    def __init__(self, d, dx): self._d, self._dx = d, dx
    def __getattr__(self, k):
        f = getattr(self._d, k)
        if k not in self.SHAPES: return f
        def g(xy, *a, **kw):
            full = _span_full(xy) if k in ("rectangle", "line") else None
            return f(full if full else _shift_xy(xy, self._dx), *a, **kw)
        return g
def Draw(im, mode=None):
    d = _Draw(im, mode)
    dx = getattr(im, "_dx", 0)
    return OffsetDraw(d, dx) if dx else d
ImageDraw.Draw = Draw

_ac, _paste = Image.Image.alpha_composite, Image.Image.paste
def alpha_composite(self, im, dest=(0, 0), source=(0, 0)):
    dx = getattr(self, "_dx", 0)
    if dx:
        if im.size == (VW, VH) and tuple(dest) == (0, 0):
            # capa de pantalla completa: se estira solo si es un "fondo" (lo marca _wide_layer)
            pass
        dest = (int(dest[0]) + dx, int(dest[1]))
        self._dx = 0                       # alpha_composite usa paste por dentro: no desplazar dos veces
        try: return _ac(self, im, dest, source)
        finally: self._dx = dx
    return _ac(self, im, dest, source)
def paste(self, im, box=None, mask=None):
    dx = getattr(self, "_dx", 0)
    if dx and isinstance(box, (tuple, list)):
        box = tuple(int(v) + (dx if i % 2 == 0 else 0) for i, v in enumerate(box))
    elif dx and box is None and hasattr(im, "size"):
        box = (dx, 0)
    return _paste(self, im, box, mask)
Image.Image.alpha_composite = alpha_composite
Image.Image.paste = paste

# ---------- 2. fondos que deben cubrir todo el ancho ----------
import scenes as SC
random.seed(7)
SC.PARTS[:] = [(random.uniform(-DX, WIDE - DX), random.random() * VH, random.uniform(2, 6), random.uniform(20, 60), random.random() * 6) for _ in range(190)]
SC.BOK[:] = [(random.uniform(-DX, WIDE - DX), random.random() * VH * 0.7, random.uniform(40, 110), random.random() * 6) for _ in range(36)]
def rays_wide(img, cx, cy, n, rot, color, alpha=40, length=3600):
    lay = Image.new("RGBA", (WIDE, VH), (0, 0, 0, 0)); d = _Draw(lay)
    ox = cx + getattr(img, "_dx", 0)
    for i in range(n):
        a0 = rot + i * 2 * math.pi / n; a1 = a0 + math.pi / n * 0.55
        d.polygon([(ox, cy), (ox + length * math.cos(a0), cy + length * math.sin(a0)),
                   (ox + length * math.cos(a1), cy + length * math.sin(a1))], fill=color + (alpha,))
    dx = getattr(img, "_dx", 0); img._dx = 0
    try: _ac(img, lay)
    finally: img._dx = dx
SC.rays = rays_wide

# ---------- 3. cargar el video y su configuración ----------
SCRIPTS = {1: ("render2", None), 3: ("video3", None), 7: ("video67", "7"), 16: ("video16", ()), 17: ("video17", ())}
FILES = {1: "princesa-001-precio-9900.mp4", 3: "princesa-003-cafe-mediano.mp4", 7: "princesa-007-menu-sin-signo.mp4",
         16: "princesa-016-plato-caro-ancla.mp4", 17: "princesa-017-mermeladas.mp4"}
num = int(sys.argv[1]); outdir = sys.argv[2]; which = sys.argv[3] if len(sys.argv) > 3 else "all"
modname, arg = SCRIPTS[num]
M = __import__(modname)
for m in list(sys.modules.values()):           # los módulos ya importados guardaron rays = scenes.rays
    if m and getattr(m, "rays", None) is not None and getattr(m, "__name__", "").startswith(("video", "render", "scenes")):
        m.rays = rays_wide
if arg is not None and hasattr(M, "setup"): M.setup(*([arg] if arg else []))
import render as R, render2 as V
if num == 1: V.SEGS[:] = M.SEGS

# ---------- 4. tiempos desde el video vertical ----------
VIDEO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "videos", FILES[num])
def timings():
    w, h = 135, 240
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", VIDEO, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3).astype(np.int16); n = len(a)
    g = a.mean(axis=3); diff = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)); med = np.median(diff)
    band = a[:, 25:75]
    white = ((band.min(axis=3) > 200) | ((band[..., 0] > 220) & (band[..., 1] > 180) & (band[..., 2] < 120))).sum(axis=(1, 2))
    drops = [i + 1 for i in range(n - 1) if white[i] > 40 and white[i + 1] < 0.35 * white[i]]
    cand = []                                    # posibles cortes: cambios fuertes, separados al menos 1 s
    for i in sorted(range(15, len(diff)), key=lambda i: -diff[i]):
        if diff[i] < 4 * med: break
        if all(abs(i + 1 - c) > 30 for c in cand): cand.append(i + 1)
    cand = sorted(cand[:14]); need = len(V.SEGS) - 1; dur = n / FPS
    from itertools import combinations
    def score(cuts):                              # cuántos subtítulos caen en cada escena vs. los del guion
        st = [0] + list(cuts) + [n]; err = 0
        for k in range(len(V.SEGS)):
            inside = sum(1 for d in drops if st[k] + 9 < d < st[k + 1] - 4)
            err += abs(inside + 1 - len(V.SEGS[k][1]))
        return err - 1e-4 * sum(diff[c - 1] for c in cuts)
    cuts = min(combinations(cand, need), key=score) if len(cand) >= need else cand
    starts = [0] + list(cuts)
    segs = []
    for k, (name, chunks) in enumerate(V.SEGS):
        s = starts[k] / FPS; e = (starts[k + 1] / FPS) if k + 1 < len(starts) else dur
        inner = [d / FPS for d in drops if s + 0.3 < d / FPS < e - 0.15]
        cs = [s] + inner
        while len(cs) > len(chunks):              # sobran: quita el par más cercano
            j = min(range(1, len(cs)), key=lambda j: cs[j] - cs[j - 1]); cs.pop(j)
        while len(cs) < len(chunks):              # faltan: parte el tramo más largo
            ext = cs + [e]; j = max(range(len(cs)), key=lambda j: ext[j + 1] - ext[j]); cs.insert(j + 1, (ext[j] + ext[j + 1]) / 2)
        segs.append({"start": s, "end": e, "chunks": cs})
    return segs, dur

# ---------- 5. fotograma horizontal ----------
_bgc = {}
def wide_bg(top, bot):
    k = (top, bot)
    if k not in _bgc:
        g = Image.new("RGB", (1, 256))
        for y in range(256):
            t = y / 255; g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
        _bgc[k] = g.resize((WIDE, VH), Image.BILINEAR).convert("RGBA")
    return _bgc[k].copy()
def shade(alpha_top, height):
    lay = Image.new("RGBA", (WIDE, VH), (0, 0, 0, 0)); d = _Draw(lay)
    for y in range(height): d.line((0, y, WIDE, y), fill=(0, 0, 0, int(alpha_top * (1 - y / height) ** 1.5)))
    return lay
TOP_W = shade(110, 760)
STRONG_W = Image.new("RGBA", (WIDE, VH), (0, 0, 0, 0)); _sd = _Draw(STRONG_W)
for y in range(0, 700): _sd.line((0, y, WIDE, y), fill=(10, 20, 45, int(215 * (1 - y / 700) ** 0.9)))

def frame(name, t, D, chunks, ctimes):
    V.EXPR["seg"], V.EXPR["t"] = name, t
    top, bot = R.BGS.get(name, ((24, 60, 130), SC.NAVY))
    img = wide_bg(top, bot); img._dx = DX
    R.SCENES[name](t, D, img)
    # cámara (igual que la vertical)
    z = 1.0 + 0.06 * (t / max(D, 0.1)) + (0.10 * (1 - SC.ease_out(t / 0.25)) if name in R.IMPACT else 0.04 * (1 - SC.ease_out(t / 0.3)))
    sx = sy = 0
    if name in R.IMPACT and t < 0.3:
        sx = math.sin(t * 90) * 14 * (1 - t / 0.3); sy = math.cos(t * 70) * 10 * (1 - t / 0.3)
    cw, ch = WIDE / z, VH / z; x0 = (WIDE - cw) / 2 + sx; y0 = (VH - ch) / 2 + sy
    img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((WIDE, VH), Image.BILINEAR)
    strong = name in ("pacho1", "pacho2", "tip") or name in V.STRONG_SHADE
    _ac(img, STRONG_W if strong else TOP_W)
    img._dx = DX
    for k, (cs, ce) in enumerate(ctimes):
        if cs <= t < ce:
            R.draw_caption(img, chunks[k], (t - cs) / max(0.35, min(0.8, ce - cs)), big=(name == V.SEGS[0][0]))
    if name not in V.MAIN:                      # Princesa narradora a la derecha
        p = SC.ease_back(SC.clamp(t / 0.3))
        img._dx = 0
        V.draw_princesa(img, int(WIDE * 0.80), 1430 + (1 - p) * 500, 0.82)
    img._dx = 0
    return img.convert("RGB").crop((0, Y0, WIDE, Y0 + YH)).resize((OUT_W, OUT_H), Image.LANCZOS)

def render_scene(idx, sg, outdir):
    name, chunks = V.SEGS[idx]; start, end = sg["start"], sg["end"]; D = end - start
    ct = [(sg["chunks"][k] - start, (sg["chunks"][k + 1] if k + 1 < len(sg["chunks"]) else end) - start) for k in range(len(sg["chunks"]))]
    n = int(round(D * FPS)); tmp = f"{outdir}/s{idx:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        V.STATE["T"] = start + f / FPS
        p.stdin.write(frame(name, f / FPS, D, chunks, ct).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, f"{outdir}/s{idx:02d}.mp4")

if __name__ == "__main__":
    os.makedirs(outdir, exist_ok=True)
    segs, dur = timings()
    json.dump({"segs": segs, "dur": dur}, open(f"{outdir}/plan.json", "w"), indent=1)
    if which == "sheet":
        ims = []
        for idx, sg in enumerate(segs):
            name, ch = V.SEGS[idx]; D = sg["end"] - sg["start"]
            ct = [(sg["chunks"][k] - sg["start"], (sg["chunks"][k + 1] if k + 1 < len(sg["chunks"]) else sg["end"]) - sg["start"]) for k in range(len(sg["chunks"]))]
            tt = D * 0.6; V.STATE["T"] = sg["start"] + tt
            ims.append(frame(name, tt, D, ch, ct).resize((480, 270)))
        cols = 3; sheet = Image.new("RGB", (480 * cols, 270 * math.ceil(len(ims) / cols)))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
        sheet.save(f"{outdir}/sheet.jpg", quality=85)
        print("segs", [(V.SEGS[i][0], round(s["start"], 2), len(s["chunks"])) for i, s in enumerate(segs)]); sys.exit()
    idxs = range(len(segs)) if which == "all" else [int(x) for x in which.split(",")]
    for i in idxs: render_scene(i, segs[i], outdir); print("done", i, flush=True)
