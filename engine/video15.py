"""Video #15: ¿Cuánto espera alguien a que cargue tu página web? (velocidad web, serie clientes). Uso: python3 video15.py plan|sheet|render ...
Mejora visual vs #14: cronómetro con aguja real que se pone roja al pasar 3 s, barra de carga sincronizada con el tiempo,
multitud de visitantes que se van UNO A UNO (salen caminando de la pantalla) y velocímetro con puntaje que sube.
Final = el mismo celular cargando del inicio (loop). Zona x>750, y>1400 libre en escenas con Princesa en la esquina."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video13 import GREEN, counter, person_icon  # noqa
from video9 import bill  # noqa
import video8 as V8

GREY = (170, 180, 205)

def spinner(img, cx, cy, r, t, col=BLUE):
    d = ImageDraw.Draw(img); a0 = (t * 400) % 360
    d.arc((cx - r, cy - r, cx + r, cy + r), 0, 360, fill=(200, 210, 230, 255), width=max(3, int(r * 0.22)))
    d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 100, fill=col + (255,), width=max(3, int(r * 0.22)))

def phone_load(img, cx, cy, s, t, prog, label="Cargando…"):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(190), cy - S(340), cx + S(190), cy + S(340)), radius=int(S(46)), fill=(20, 22, 30, 255))
    d.rounded_rectangle((cx - S(168), cy - S(310), cx + S(168), cy + S(310)), radius=int(S(32)), fill=(245, 247, 252, 255))
    d.rounded_rectangle((cx - S(150), cy - S(285), cx + S(150), cy - S(235)), radius=int(S(25)), fill=(215, 222, 238, 255))
    d.text((cx - S(125), cy - S(260)), "tunegocio.com", font=font(max(8, int(S(30)))), fill=(90, 100, 130, 255), anchor="lm")
    # esqueleto gris de la página (aún sin cargar)
    for k in range(4):
        d.rounded_rectangle((cx - S(140), cy - S(190) + k * S(48), cx + S(140 - k * 45), cy - S(160) + k * S(48)), radius=int(S(10)), fill=(225, 229, 238, 255))
    spinner(img, cx, cy + S(80), S(52), t)
    fs = max(8, int(S(38)))
    while fs > 8 and d.textlength(label, font=font(fs)) > S(290): fs -= 2
    text_c(img, label, cx, cy + S(175), fs, (90, 100, 130, 255))
    # barra de carga
    d.rounded_rectangle((cx - S(140), cy + S(240), cx + S(140), cy + S(266)), radius=int(S(13)), fill=(215, 222, 238, 255))
    if prog > 0.02:
        d.rounded_rectangle((cx - S(140), cy + S(240), cx - S(140) + S(280) * clamp(prog), cy + S(266)), radius=int(S(13)), fill=BLUE + (255,))

def stopwatch(img, cx, cy, r, secs, limit=3.0, show_txt=True):
    d = ImageDraw.Draw(img); late = secs >= limit
    col = RED if late else YELLOW
    d.rounded_rectangle((cx - r * 0.18, cy - r * 1.32, cx + r * 0.18, cy - r * 1.08), radius=int(r * 0.06) + 1, fill=WHITE + (255,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE + (255,), outline=col + (255,), width=max(4, int(r * 0.12)))
    # zona límite (0..limit) marcada
    d.pieslice((cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82), -90, -90 + 360 * min(secs, limit) / 6.0, fill=col + (110,))
    for k in range(12):
        a = math.radians(k * 30 - 90)
        d.line((cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72, cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86), fill=NAVY + (255,), width=max(2, int(r * 0.04)))
    a = math.radians(secs / 6.0 * 360 - 90)
    d.line((cx, cy, cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78), fill=(RED if late else NAVY) + (255,), width=max(3, int(r * 0.07)))
    d.ellipse((cx - r * 0.08, cy - r * 0.08, cx + r * 0.08, cy + r * 0.08), fill=NAVY + (255,))
    if show_txt: text_c(img, ("%.1f s" % secs).replace(".", ","), cx, cy + r * 1.3, int(r * 0.42) + 1, col, 6, NAVY)

def crowd(img, t, D, leave_from, cy=1080, n=10, gone=6):
    """10 visitantes; los primeros `gone` se van uno a uno (caminan fuera y se ponen rojos)."""
    for i in range(n):
        row, col = divmod(i, 5)
        x = 190 + col * 175 + row * 40; y = cy + row * 230
        order = [1, 7, 3, 9, 5, 0, 2, 4, 6, 8].index(i)
        if order < gone:
            lp = clamp((t - leave_from - order * 0.32) / 0.7)
            colr = tuple(int(lerp(a, b, clamp(lp * 3))) for a, b in zip(WHITE, RED))
            dx = (-1 if col < 2 or (col == 2 and row == 0) else 1) * 900 * ease_out(clamp((lp - 0.25) / 0.75))
            if abs(dx) < 880: person_icon(img, x + dx, y + math.sin(t * 9 + i) * 6 * (lp > 0.25), 1.25, colr)
        else:
            person_icon(img, x, y, 1.25, WHITE)

def gauge(img, cx, cy, r, score):
    if r < 8: return
    d = ImageDraw.Draw(img)
    for a0, a1, c in ((180, 252, RED), (252, 306, YELLOW), (306, 360, GREEN)):
        d.arc((cx - r, cy - r, cx + r, cy + r), a0, a1, fill=c + (255,), width=int(r * 0.2))
    a = math.radians(180 + 180 * score / 100)
    d.line((cx, cy, cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78), fill=WHITE + (255,), width=int(r * 0.07))
    d.ellipse((cx - r * 0.1, cy - r * 0.1, cx + r * 0.1, cy + r * 0.1), fill=WHITE + (255,))
    c = RED if score < 50 else (YELLOW if score < 90 else GREEN)
    text_c(img, str(int(score)), cx, cy + r * 0.42, int(r * 0.5) + 1, c, 8, NAVY)

def photo(img, cx, cy, s, label):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(150), cy - S(115), cx + S(150), cy + S(115)), radius=int(S(18)) + 1, fill=(120, 190, 240, 255), outline=WHITE + (255,), width=max(2, int(S(8))))
    d.ellipse((cx + S(50), cy - S(85), cx + S(110), cy - S(25)), fill=YELLOW + (255,))
    d.polygon([(cx - S(140), cy + S(105)), (cx - S(40), cy - S(30)), (cx + S(40), cy + S(60)), (cx + S(80), cy + S(10)), (cx + S(140), cy + S(105))], fill=(70, 150, 90, 255))
    if label: text_c(img, label, cx, cy + S(175), max(8, int(S(48))), WHITE, 5, NAVY)

def red_tag(txt, q, w=700, fs=96):
    return price_tag(txt, 0.2 + 0.3 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=w, fs=fs, red=True)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿CUÁNTO ESPERAN A", "QUE CARGUE TU WEB?", t)
    phone_load(img, 790, 1440, 0.9, t, clamp(0.15 + t / (D * 1.6)))
    V.draw_princesa(img, 280, 1450, 0.85)
    sw = clamp((t - D * 0.55) / (D * 0.4)) * 3.0
    if t > D * 0.55:
        q = ease_back(clamp((t - D * 0.55) / 0.3))
        stopwatch(img, 560, 1060, 95 * clamp(q, 0, 1.1), sw, show_txt=False)

def S_stat(t, D, img):
    brand_bg(img, t, False)
    if t > D * 0.02:
        paste_rot(img, price_tag("GOOGLE", 0.2 + 0.22 * clamp(ease_back(clamp((t - D * 0.02) / 0.3)), 0, 1.1), color=WHITE, txtcol=NAVY, w=560, fs=100), 330, 820, -4)
    secs = clamp((t - D * 0.12) / (D * 0.7)) * 3.6
    stopwatch(img, 800, 830, 105, secs)
    crowd(img, t, D, D * 0.55, cy=1180)
    pa = clamp((t - D * 0.5) / 1.2)
    counter(img, 300, 1640, "%d %%" % int(round(53 * ease_out(pa))), "SE VAN", ease_back(clamp((t - D * 0.5) / 0.35)), RED)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    # línea de tiempo 1 s → 3 s con el riesgo que sube
    d = ImageDraw.Draw(img)
    p = ease_out(clamp((t - 0.25) / (D * 0.35)))
    x0, x1, y = 170, 910, 1060
    d.rounded_rectangle((x0, y - 16, x1, y + 16), radius=16, fill=(255, 255, 255, 60))
    d.rounded_rectangle((x0, y - 16, x0 + (x1 - x0) * p + 1, y + 16), radius=16, fill=RED + (255,))
    for k, lab in ((0, "1 s"), (1, "3 s")):
        xx = x0 + (x1 - x0) * k
        d.ellipse((xx - 34, y - 34, xx + 34, y + 34), fill=(WHITE if k == 0 or p > 0.98 else (200, 205, 220)) + (255,))
        text_c(img, lab, xx, y + 90, 56, WHITE, 5, NAVY)
    stopwatch(img, x0 + (x1 - x0) * p, y - 210, 80, 1 + 2 * p, show_txt=False)
    pc = ease_back(clamp((t - D * 0.2) / 0.35))
    pv = clamp((t - D * 0.2) / 1.0)
    if pc > 0:
        text_c(img, "+%d %%" % int(round(32 * ease_out(pv))), W / 2, 1330, int(170 * clamp(pc, 0, 1.1)) + 1, YELLOW, 10, NAVY)
        text_c(img, "SE VAN MÁS", W / 2, 1450, int(52 * clamp(pc, 0, 1.1)) + 1, WHITE, 5, NAVY)
    if t > D * 0.72:  # cada segundo cuesta clientes: billetes que se van volando
        for k in range(4):
            q = clamp((t - D * 0.72 - k * 0.18) / 0.9)
            if 0 < q < 1: bill(img, 200 + k * 170 + q * 620, 980 - q * 330 - k * 25, 0.5, q * 160 - 20)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    q = ease_back(clamp((t - D * 0.05) / 0.35))
    if t < D * 0.62:
        sc = clamp((t - D * 0.3) / (D * 0.3))
        gauge(img, W / 2, 1180, 260 * clamp(q, 0, 1.1), lerp(28, 95, ease_out(sc)))
        if t > D * 0.3:
            paste_rot(img, price_tag("PAGESPEED", 0.2 + 0.26 * clamp(ease_back(clamp((t - D * 0.3) / 0.3)), 0, 1.1), color=YELLOW, txtcol=NAVY, w=700, fs=96), W / 2, 820, -3)
        if t > D * 0.42: text_c(img, "GRATIS", W / 2, 1460, 64, GREEN, 6, NAVY)
        return
    c = clamp((t - D * 0.62) / (D * 0.3))
    photo(img, 300, 1080, 1.0, "ANTES")
    p2 = ease_back(clamp((t - D * 0.66) / 0.3))
    if p2 > 0:
        photo(img, 720, 1080, lerp(1.0, 0.55, ease_out(c)) * clamp(p2, 0, 1.1), "")
        text_c(img, "LIVIANA", 720, 1255, int(48 * clamp(p2, 0, 1.1)) + 1, WHITE, 5, NAVY)
        d = ImageDraw.Draw(img)
        d.polygon([(470, 1060), (530, 1060), (530, 1030), (580, 1080), (530, 1130), (530, 1100), (470, 1100)], fill=YELLOW + (255,))
    if c > 0.5: text_c(img, "CARGA MÁS RÁPIDO", W / 2, 1420, 54, YELLOW, 6, NAVY)

def S_end(t, D, img):
    brand_bg(img, t)
    phone_load(img, 790, 1440, 0.9, t, clamp(t / D), label="¿Cuántos segundos?")
    V.draw_princesa(img, 280, 1450, 0.85)
    stopwatch(img, 560, 1060, 95, min(t, 6.0) % 6.0, show_txt=False)
    comment_pill(img, t, D, 0.45, y=1780); text_c(img, "EXTRATEGYX", W / 2, 1890, 34, (255, 255, 255, 170))

SEGS = [
    ("web_hook", ["¿Cuánto *espera* alguien", "a que ^cargue tu página web^?", "Menos de lo que *crees*:", "^tres segundos^"]),
    ("think", ["Según *Google*,", "más de ^la mitad^", "de las visitas desde el *celular*", "se *van* si tarda", "más de ^tres segundos^"]),
    ("peor", ["Y lo ^PEOR^:", "pasar de *1 a 3 segundos*", "sube un ^32 %^", "la probabilidad de que se *vayan*", "Cada segundo *cuesta clientes*"]),
    ("web_tip", ["¿Tienes un *negocio*?", "*Mide* tu página gratis", "en ^PageSpeed Insights^", "y *comprime* las fotos"]),
    ("end", ["¿Cuántos *segundos*", "tarda ^la tuya^?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Cuánto", "a", "Menos", "tres"], ["Según", "más", "las", "se", "más"], ["Y", "pasar", "sube", "la", "Cada"],
         ["¿Tienes", "Mide", "en", "y"], ["¿Cuántos", "tarda", "Comenta", "y"]]
SCN = {"web_hook": S_hook, "think": S_stat, "peor": S_peor, "web_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"web_hook", "peor", "web_tip"})
    V.MAIN = {"web_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
