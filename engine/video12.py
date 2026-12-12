"""Video #12: ¿Con qué IA se hacen videos como este? Uso: python3 video12.py plan|sheet|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
import video8 as V8

def sparkle(img, x, y, s, t, a=230):
    d = ImageDraw.Draw(img); r = s * (0.7 + 0.3 * math.sin(t * 6 + x))
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=YELLOW + (a,))

def layer(img, cy, p, title, sub, col):
    if p <= 0: return
    s = clamp(p, 0, 1.1); d = ImageDraw.Draw(img); w = 860 * s
    d.rounded_rectangle((W / 2 - w / 2, cy - 95 * s, W / 2 + w / 2, cy + 95 * s), radius=int(30 * s) + 1, fill=col + (255,))
    text_c(img, title, W / 2, cy - 25 * s, int(52 * s) + 1, NAVY if col != NAVY else WHITE)
    text_c(img, sub, W / 2, cy + 40 * s, int(40 * s) + 1, (30, 79, 163) if col != NAVY else YELLOW)

def wave(img, cx, cy, s, t):
    d = ImageDraw.Draw(img)
    for i in range(13):
        h = (40 + 90 * abs(math.sin(t * 5 + i * 0.7))) * s
        x = cx + (i - 6) * 26 * s
        d.rounded_rectangle((x - 9 * s, cy - h / 2, x + 9 * s, cy + h / 2), radius=int(8 * s) + 1, fill=YELLOW + (255,))

def robot(img, cx, cy, s):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - 60 * s, cy - 55 * s, cx + 60 * s, cy + 55 * s), radius=int(16 * s) + 1, fill=(170, 180, 205, 255))
    for ex in (-25, 25): d.rectangle((cx + ex * s - 11 * s, cy - 18 * s, cx + ex * s + 11 * s, cy + 2 * s), fill=NAVY + (255,))
    d.line((cx - 25 * s, cy + 28 * s, cx + 25 * s, cy + 28 * s), fill=NAVY + (255,), width=max(2, int(6 * s)))
    d.line((cx, cy - 55 * s, cx, cy - 80 * s), fill=(170, 180, 205, 255), width=max(2, int(6 * s)))
    d.ellipse((cx - 10 * s, cy - 92 * s, cx + 10 * s, cy - 72 * s), fill=RED + (255,))

def S_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿CON QUÉ IA SE", "HACEN ESTOS VIDEOS?", t)
    V.draw_princesa(img, W / 2 + 120, 1420, 0.95)
    for k in range(6):
        a = k / 6 * 2 * math.pi + t * 0.8
        sparkle(img, W / 2 + 120 + math.cos(a) * 330, 1180 + math.sin(a) * 260, 30, t + k)
    if t > D * 0.55:
        p = ease_back(clamp((t - D * 0.55) / 0.35))
        paste_rot(img, price_tag("HECHO CON IA", 0.2 + 0.28 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=760, fs=96), 420, 1060, -8)

def S_stack(t, D, img):
    brand_bg(img, t, False, (160, 120, 255))
    layer(img, 820, ease_back(clamp((t - D * 0.05) / 0.35)), "VOZ", "ElevenLabs", YELLOW)
    layer(img, 1060, ease_back(clamp((t - D * 0.38) / 0.35)), "GUION + ANIMACIÓN", "Claude", WHITE)
    layer(img, 1300, ease_back(clamp((t - D * 0.7) / 0.35)), "DATOS", "Fuentes reales verificadas", (140, 220, 160))
    if t > D * 0.82:
        d = ImageDraw.Draw(img); cx, cy = W / 2 + 360, 1300
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=(255, 255, 255, 255))
        d.line((cx - 24, cy, cx - 6, cy + 20, cx + 26, cy - 22), fill=(40, 160, 80, 255), width=12, joint="curve")

def S_tools(t, D, img):
    brand_bg(img, t, False)
    p1 = ease_back(clamp((t - D * 0.2) / 0.35)); p2 = ease_back(clamp((t - D * 0.45) / 0.35)); p3 = ease_back(clamp((t - D * 0.68) / 0.35))
    d = ImageDraw.Draw(img)
    if p1 > 0: wave(img, W / 2, 820, clamp(p1, 0, 1.1), t); text_c(img, "VOCES", W / 2, 960, 52, WHITE, 5, NAVY)
    if p2 > 0:
        s = clamp(p2, 0, 1.1); cx, cy = W / 2, 1150
        d.rounded_rectangle((cx - 160 * s, cy - 100 * s, cx + 160 * s, cy + 100 * s), radius=int(20 * s) + 1, fill=(30, 79, 163, 255), outline=WHITE + (255,), width=5)
        d.polygon([(cx - 35 * s, cy - 50 * s), (cx - 35 * s, cy + 50 * s), (cx + 55 * s, cy)], fill=YELLOW + (255,))
        text_c(img, "ANIMACIONES", W / 2, 1300, 52, WHITE, 5, NAVY)
    if p3 > 0:
        V.draw_princesa(img, W / 2, 1640, 0.5 * clamp(p3, 0, 1.1))
        sparkle(img, W / 2 - 200, 1480, 34, t); sparkle(img, W / 2 + 200, 1500, 28, t + 1)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    n = int(clamp(t / (D * 0.7)) * 15.99)
    for i in range(n):
        c, r = i % 4, i // 4
        robot(img, 230 + c * 210, 820 + r * 230, 0.95)
    if t > D * 0.72:
        q = ease_back(clamp((t - D * 0.72) / 0.3))
        paste_rot(img, price_tag("TODOS IGUALES", 0.2 + 0.3 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=700, fs=96), W / 2, 1700, -4)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    d = ImageDraw.Draw(img)
    if D * 0.08 < t < D * 0.72:
        q0 = ease_back(clamp((t - D * 0.08) / 0.35))
        text_c(img, "ESTRATEGIA", W / 2, 960, int(110 * clamp(q0, 0, 1.1)) + 1, YELLOW, 10, NAVY)
        text_c(img, "> herramienta", W / 2, 1080, int(60 * clamp(q0, 0, 1.1)) + 1, WHITE, 5, NAVY)
    labels = [("PERSONAJE", 0.3), ("FÓRMULA", 0.42), ("CONSTANCIA", 0.54)]
    for i, (lab, at) in enumerate(labels):
        g = ease_out(clamp((t - D * at) / 0.5))
        if g <= 0: continue
        x = 200 + i * 280; h = (180 + i * 80) * g
        d.rounded_rectangle((x - 110, 1500 - h, x + 110, 1500), radius=24, fill=(YELLOW if i == 2 else WHITE) + (255,))
        text_c(img, lab, x, 1550, 40, WHITE, 4, NAVY)
    if t > D * 0.72:
        q = ease_back(clamp((t - D * 0.72) / 0.35))
        paste_rot(img, price_tag("IA × TU MARCA", 0.2 + 0.3 * clamp(q, 0, 1.1), color=YELLOW, txtcol=NAVY, w=820, fs=100), W / 2, 1000, -4)

def S_end(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.05)
    for k in range(4): sparkle(img, 180 + k * 240, 1520 + (k % 2) * 60, 26, t + k)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Te muestro cómo me crearon?", W / 2, 690, int(56 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.4); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("ai_hook", ["¿Con qué *inteligencia artificial*", "se hacen *videos* como este?", "Te cuento un ^secreto^:", "este video está hecho", "con *inteligencia artificial*"]),
    ("think", ["Mi *voz*", "la crea *ElevenLabs*,", "mis guiones y animaciones", "los arma *Claude*,", "y cada dato se verifica", "con *fuentes reales*"]),
    ("ai_tools", ["Hoy hay herramientas", "que crean *voces* en segundos,", "*animaciones*", "y hasta ^personajes completos^"]),
    ("peor", ["Y lo ^PEOR^…", "la mayoría las usa *mal*:", "copian lo que hace", "todo el mundo", "y terminan sonando", "como ^robots^"]),
    ("ai_tip", ["El secreto", "no es la *herramienta*,", "es la ^estrategia^:", "un *personaje propio*,", "una *fórmula* clara", "y *constancia*", "¿Tienes un negocio?", "La IA no *reemplaza* tu marca:", "la ^multiplica^"]),
    ("end", ["Y cuéntame:", "¿quieres que te muestre", "cómo me *crearon*?", "comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Con", "se", "Te", "este", "con"], ["Mi", "la", "mis", "los", "y", "con"],
         ["Hoy", "que", "animaciones", "y"], ["Y", "la", "copian", "todo", "y", "como"],
         ["El", "no", "estrategia:", "un", "una", "y", "¿Tienes", "La", "la"], ["Y", "¿quieres", "cómo", "Comenta", "y"]]
SCN = {"ai_hook": S_hook, "think": S_stack, "ai_tools": S_tools, "peor": S_peor, "ai_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"ai_hook", "peor", "ai_tip"})
    V.MAIN = {"ai_hook", "ai_tools", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
