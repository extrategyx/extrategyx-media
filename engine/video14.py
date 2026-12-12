"""Video #14: ¿Por qué quieres más lo que armas tú mismo? (efecto IKEA). Uso: python3 video14.py plan|sheet|render ...
Mejora visual vs #13: piezas que vuelan y encajan con un destello (el mueble se arma en pantalla) y
barras de precio que crecen con contador +63 %. Zona x>750, y>1400 libre en escenas con Princesa en la esquina."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video13 import burst, eq_bars, GREEN  # noqa
import video8 as V8

WOOD = (214, 160, 102); WOOD_D = (170, 115, 65); WOOD_L = (235, 190, 135)

def snap_flash(img, x, y, p):
    if 0 < p < 1:
        d = ImageDraw.Draw(img); r = 30 + 90 * p; a = int(230 * (1 - p))
        for k in range(8):
            ang = k / 8 * 2 * math.pi
            d.line((x + math.cos(ang) * r * 0.5, y + math.sin(ang) * r * 0.5, x + math.cos(ang) * r, y + math.sin(ang) * r), fill=YELLOW + (a,), width=8)

def cabinet(img, cx, by, s, prog, t=0.0):
    """Mueble que se arma: 5 piezas entran desde fuera y encajan. prog 0..1 (cada pieza 1/5)."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    w, h = S(300), S(380)
    parts = [  # (rect relativo, origen de vuelo)
        ((-w / 2, -S(30), w / 2, 0), (-S(500), S(200))),            # base
        ((-w / 2, -h, -w / 2 + S(30), -S(30)), (-S(600), -S(300))),   # lado izq
        ((w / 2 - S(30), -h, w / 2, -S(30)), (S(600), -S(300))),      # lado der
        ((-w / 2, -h - S(30), w / 2, -h), (0, -S(700))),              # techo
        ((-w / 2 + S(40), -h + S(30), w / 2 - S(40), -S(60)), (S(500), S(250))),  # puerta
    ]
    for i, (rc, (ox, oy)) in enumerate(parts):
        lp = clamp(prog * 5 - i)
        if lp <= 0: continue
        e = ease_back(lp); dx, dy = ox * (1 - e), oy * (1 - e)
        x0, y0, x1, y1 = cx + rc[0] + dx, by + rc[1] + dy, cx + rc[2] + dx, by + rc[3] + dy
        col = WOOD_L if i == 4 else WOOD
        d.rectangle((x0, y0, x1, y1), fill=col + (255,), outline=WOOD_D + (255,), width=max(2, int(S(6))))
        if i == 4:
            d.ellipse(((x0 + x1) / 2 + S(70) - S(12), (y0 + y1) / 2 - S(12), (x0 + x1) / 2 + S(70) + S(12), (y0 + y1) / 2 + S(12)), fill=NAVY + (255,))
            d.line((x0 + S(20), y0 + S(20), x1 - S(20), y0 + S(20)), fill=(255, 255, 255, 70), width=max(2, int(S(8))))
        snap_flash(img, (x0 + x1) / 2, (y0 + y1) / 2, clamp((lp - 0.75) / 0.25) if lp < 1 else 0)

def screw(img, x, y, s, t):
    d = ImageDraw.Draw(img)
    d.ellipse((x - 18 * s, y - 18 * s, x + 18 * s, y + 18 * s), fill=(190, 195, 210, 255))
    a = t * 6
    d.line((x - math.cos(a) * 12 * s, y - math.sin(a) * 12 * s, x + math.cos(a) * 12 * s, y + math.sin(a) * 12 * s), fill=NAVY + (255,), width=max(2, int(5 * s)))

def box(img, cx, cy, s, label, taped=False, sub=None):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(150), cy - S(120), cx + S(150), cy + S(120)), fill=WOOD + (255,), outline=WOOD_D + (255,), width=6)
    d.polygon([(cx - S(150), cy - S(120)), (cx - S(110), cy - S(170)), (cx + S(190), cy - S(170)), (cx + S(150), cy - S(120))], fill=WOOD_L + (255,), outline=WOOD_D + (255,))
    d.polygon([(cx + S(150), cy - S(120)), (cx + S(190), cy - S(170)), (cx + S(190), cy + S(70)), (cx + S(150), cy + S(120))], fill=WOOD_D + (255,))
    if taped:
        d.polygon([(cx - S(130), cy - S(100)), (cx + S(120), cy + S(90)), (cx + S(100), cy + S(110)), (cx - S(150), cy - S(80))], fill=(230, 220, 190, 230))
        d.polygon([(cx + S(120), cy - S(110)), (cx - S(130), cy + S(80)), (cx - S(110), cy + S(100)), (cx + S(140), cy - S(90))], fill=(230, 220, 190, 230))
    text_c(img, label, cx, cy + S(200), max(8, int(S(44))), WHITE, 5, NAVY)

def bar(img, x, ybase, hmax, p, col, val):
    d = ImageDraw.Draw(img); h = hmax * ease_out(p)
    if h > 4: d.rounded_rectangle((x - 85, ybase - h, x + 85, ybase), radius=26, fill=col + (255,))
    if p > 0: text_c(img, val, x, ybase - h - 55, 64, WHITE, 6, NAVY)

def crane(img, cx, cy, s, col, crooked=0.0, ang=0):
    lay = Image.new("RGBA", (int(420 * s) + 2, int(320 * s) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); S = lambda v: v * s
    c = crooked
    body = [(S(210), S(130)), (S(290), S(250)), (S(130), S(250))]
    wingL = [(S(210), S(160)), (S(30 + 40 * c), S(40 + 60 * c)), (S(160), S(230))]
    wingR = [(S(210), S(160)), (S(390 - 60 * c), S(60 + 90 * c)), (S(260), S(230))]
    neck = [(S(150), S(240)), (S(70), S(110 + 80 * c)), (S(95), S(105 + 80 * c)), (S(175), S(235))]
    tail = [(S(270), S(240)), (S(380), S(150 - 30 * c)), (S(360), S(140 - 30 * c)), (S(250), S(230))]
    dark = tuple(int(v * 0.78) for v in col)
    for poly, cc in ((wingL, dark), (wingR, col), (neck, col), (tail, dark), (body, col)): d.polygon(poly, fill=cc + (255,), outline=dark + (255,))
    paste_rot(img, lay, cx, cy, ang)

def scale(img, cx, cy, tilt, t):
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 60, cy + 260), (cx + 60, cy + 260), (cx, cy)], fill=(200, 205, 220, 255))
    a = math.radians(tilt); L = 330
    x0, y0 = cx - math.cos(a) * L, cy - math.sin(a) * L; x1, y1 = cx + math.cos(a) * L, cy + math.sin(a) * L
    d.line((x0, y0, x1, y1), fill=(200, 205, 220, 255), width=14)
    for x, y in ((x0, y0), (x1, y1)):
        d.line((x, y, x - 80, y + 120), fill=(200, 205, 220, 200), width=4); d.line((x, y, x + 80, y + 120), fill=(200, 205, 220, 200), width=4)
        d.chord((x - 120, y + 60, x + 120, y + 180), 0, 180, fill=(200, 205, 220, 255))
    return (x0, y0 + 60), (x1, y1 + 60)

def swatches(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); cols = [RED, YELLOW, GREEN, PINK]
    sel = int(t * 2) % 4
    for i, c in enumerate(cols):
        x = cx + (i - 1.5) * 62 * s; r = (30 if i != sel else 38) * s
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=c + (255,), outline=WHITE + (255,) if i == sel else None, width=5)

def mug(img, cx, cy, s, t, name="TU NOMBRE"):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(90), cy - S(100), cx + S(90), cy + S(100)), radius=int(S(20)), fill=WHITE + (255,))
    d.arc((cx + S(60), cy - S(50), cx + S(150), cy + S(50)), -90, 90, fill=WHITE + (255,), width=int(S(22)))
    n = int(clamp((t % 2.5) / 1.5) * len(name))
    text_c(img, name[:n] or " ", cx, cy, max(8, int(S(34))), PINK)

def card(img, cx, cy, p, label, draw_fn, t):
    if p <= 0: return
    s = clamp(p, 0, 1.12); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 132 * s, cy - 190 * s, cx + 132 * s, cy + 190 * s), radius=int(34 * s) + 1, fill=(255, 255, 255, 40), outline=(255, 255, 255, 170), width=4)
    img.alpha_composite(lay)
    draw_fn(img, cx, cy - 30 * s, s, t)
    text_c(img, label, cx, cy + 140 * s, int(42 * s) + 1, WHITE, 5, NAVY)

def red_tag(txt, q, w=700, fs=96):
    return price_tag(txt, 0.2 + 0.3 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=w, fs=fs, red=True)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    brand_bg(img, t, True, (255, 170, 100)); headline(img, "¿POR QUÉ QUIERES MÁS", "LO QUE ARMAS TÚ?", t)
    cabinet(img, 790, 1600, 1.15, clamp(0.45 + t / (D * 0.8)), t)
    screw(img, 580, 1660, 1.3, t)
    V.draw_princesa(img, 300, 1420, 0.9)
    if t > D * 0.62:
        paste_rot(img, red_tag("EFECTO IKEA", ease_back(clamp((t - D * 0.62) / 0.3)), 640, 100), 560, 1030, -6)

def S_study(t, D, img):
    brand_bg(img, t, False, (255, 200, 120))
    pb = ease_back(clamp((t - D * 0.08) / 0.35))
    if pb > 0:
        box(img, 270, 930, 0.75 * clamp(pb, 0, 1.1), "ARMADA POR TI", taped=True)
        box(img, 720, 930, 0.75 * clamp(pb, 0, 1.1), "YA ARMADA")
    pa = clamp((t - D * 0.4) / (D * 0.35))
    bar(img, 270, 1560, 330, pa, YELLOW, "+%d%%" % int(round(63 * ease_out(pa))))
    bar(img, 620, 1560, 200, pa, (170, 180, 205), "")
    if pa > 0: text_c(img, "PRECIO QUE PAGARÍAN", 450, 1630, 40, WHITE, 4, NAVY)
    if t > D * 0.15:
        paste_rot(img, price_tag("HARVARD", 0.2 + 0.22 * clamp(ease_back(clamp((t - D * 0.15) / 0.3)), 0, 1.1), color=WHITE, txtcol=NAVY, w=560, fs=100), 760, 1260, 5)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    tilt = 12 * (1 - ease_out(clamp((t - D * 0.3) / (D * 0.4)))) * math.cos(t * 3)
    (lx, ly), (rx, ry) = scale(img, W / 2, 1000, tilt, t)
    crane(img, lx, ly + 20, 0.55, (255, 160, 190), crooked=1.0, ang=12)
    crane(img, rx, ry + 20, 0.55, (140, 210, 255), crooked=0.0)
    text_c(img, "TUYA", lx, ly + 190, 46, WHITE, 5, NAVY); text_c(img, "EXPERTO", rx, ry + 190, 46, WHITE, 5, NAVY)
    if t > D * 0.7:
        q = ease_back(clamp((t - D * 0.7) / 0.3))
        text_c(img, "≈", W / 2, 1400, int(160 * clamp(q, 0, 1.1)) + 1, YELLOW, 8, NAVY)
        paste_rot(img, red_tag("¡CASI IGUAL!", q, 640, 100), 430, 1640, -4)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    if t < D * 0.3:
        q = ease_back(clamp((t - D * 0.02) / 0.35))
        cabinet(img, W / 2, 1450, 0.9 * clamp(q, 0, 1.1), 1.0, t)
        paste_rot(img, price_tag("QUE PARTICIPE", 0.2 + 0.3 * clamp(q, 0, 1.1), color=YELLOW, txtcol=NAVY, w=760, fs=96), W / 2, 880, -3)
        return
    card(img, 230, 1050, ease_back(clamp((t - D * 0.32) / 0.3)), "ELIGE", lambda im, x, y, s, tt: swatches(im, x, y, s, tt), t)
    card(img, 540, 1050, ease_back(clamp((t - D * 0.55) / 0.3)), "PERSONALIZA", lambda im, x, y, s, tt: mug(im, x - 15 * s, y, 0.8 * s, tt), t)
    card(img, 850, 1050, ease_back(clamp((t - D * 0.78) / 0.3)), "ARMA", lambda im, x, y, s, tt: cabinet(im, x, y + 110 * s, 0.45 * s, clamp((tt - D * 0.78) / 0.8)), t)

def S_end(t, D, img):
    brand_bg(img, t, True, (255, 170, 100))
    cabinet(img, 800, 1560, 0.85, 1.0, t)
    V.draw_princesa(img, 340, 1330, 1.0)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Qué has armado tú?", W / 2, 690, int(64 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    snap_flash(img, 800, 1300, (t * 0.8) % 1)
    comment_pill(img, t, D, 0.45, y=1720); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("ikea_hook", ["¿Por qué *quieres más*", "lo que ^armas tú mismo^?", "No es *nostalgia*:", "se llama ^efecto IKEA^"]),
    ("think", ["En un estudio de *Harvard*,", "quienes *armaron* su propia caja", "estaban dispuestos a pagar", "^sesenta y tres por ciento^ más", "que quienes la recibieron *armada*"]),
    ("peor", ["Y lo ^PEOR^…", "valoraban sus *figuritas de papel*", "mal ^dobladas^", "casi como las de un *experto*"]),
    ("ikea_tip", ["¿Tienes un *negocio*?", "Deja que tu cliente ^participe^: que", "*elija*,", "*personalice*", "o ^arme^"]),
    ("end", ["Y cuéntame:", "¿qué has *armado* tú?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "lo", "No", "se"], ["En", "quienes", "estaban", "sesenta", "que"], ["Y", "valoraban", "mal", "casi"],
         ["¿Tienes", "Deja", "elija,", "personalice", "o"], ["Y", "¿qué", "Comenta", "y"]]
SCN = {"ikea_hook": S_hook, "think": S_study, "peor": S_peor, "ikea_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"ikea_hook", "peor", "ikea_tip"})
    V.MAIN = {"ikea_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
