"""Video #10: ¿Por qué en el súper ponen música lenta? Uso: python3 video10.py plan|sheet|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video2 import cart  # noqa
import video8 as V8

def note(img, x, y, s, col=(255, 236, 170), a=230, double=False):
    d = ImageDraw.Draw(img); c = col + (a,)
    d.ellipse((x - 22 * s, y - 15 * s, x + 22 * s, y + 15 * s), fill=c)
    d.line((x + 19 * s, y, x + 19 * s, y - 90 * s), fill=c, width=max(2, int(8 * s)))
    if double:
        d.ellipse((x + 50 * s, y - 25 * s, x + 94 * s, y + 5 * s), fill=c)
        d.line((x + 91 * s, y - 10, x + 91 * s, y - 100 * s), fill=c, width=max(2, int(8 * s)))
        d.line((x + 19 * s, y - 90 * s, x + 91 * s, y - 100 * s), fill=c, width=max(2, int(12 * s)))
    else:
        d.line((x + 19 * s, y - 90 * s, x + 50 * s, y - 60 * s), fill=c, width=max(2, int(8 * s)))

def notes_flow(img, x0, y0, t, speed=1.0, n=6, spread=300, h=520):
    for k in range(n):
        u = ((t * 0.25 * speed + k / n) % 1.0)
        x = x0 + (k - n / 2) * spread / n + math.sin(u * 6 + k) * 40
        y = y0 - u * h
        a = int(230 * math.sin(u * math.pi))
        note(img, x, y, 0.7 + 0.3 * (k % 2), a=a, double=(k % 3 == 0))

def speaker(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(110), cy - S(160), cx + S(110), cy + S(160)), radius=int(S(26)), fill=(40, 52, 90, 255), outline=(255, 255, 255, 200), width=4)
    pulse = 1 + 0.06 * math.sin(t * 6)
    for r, yy in ((S(70) * pulse, S(50)), (S(32), -S(90))):
        d.ellipse((cx - r, cy + yy - r, cx + r, cy + yy + r), fill=(20, 26, 50, 255), outline=YELLOW + (255,), width=6)

def metronome(img, cx, cy, s, t, bpm_speed):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.polygon([(cx - S(150), cy + S(220)), (cx + S(150), cy + S(220)), (cx + S(70), cy - S(240)), (cx - S(70), cy - S(240))], fill=(140, 90, 60, 255))
    d.polygon([(cx - S(110), cy + S(180)), (cx + S(110), cy + S(180)), (cx + S(55), cy - S(200)), (cx - S(55), cy - S(200))], fill=(250, 240, 220, 255))
    ang = math.sin(t * bpm_speed) * 0.45
    px, py = cx, cy + S(150)
    ex, ey = px + math.sin(ang) * S(330), py - math.cos(ang) * S(330)
    d.line((px, py, ex, ey), fill=NAVY + (255,), width=int(S(14)))
    mx, my = px + math.sin(ang) * S(220), py - math.cos(ang) * S(220)
    d.rounded_rectangle((mx - S(34), my - S(24), mx + S(34), my + S(24)), radius=int(S(8)), fill=RED + (255,))

def bottle(img, cx, cy, s, flag, ang=0):
    lay = Image.new("RGBA", (int(160 * s), int(460 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); S = lambda v: v * s
    d.rounded_rectangle((S(10), S(160), S(150), S(450)), radius=int(S(30)), fill=(70, 20, 40, 255))
    d.rectangle((S(55), S(20), S(105), S(170)), fill=(70, 20, 40, 255))
    d.rectangle((S(52), S(10), S(108), S(50)), fill=(200, 170, 90, 255))
    w = S(120) / 3
    for i, c in enumerate(flag):
        if len(flag) == 3 and flag[0] == (0, 0, 0):  # bandas horizontales (Alemania)
            d.rectangle((S(20), S(250) + i * S(40), S(140), S(250) + (i + 1) * S(40)), fill=c + (255,))
        else:
            d.rectangle((S(20) + i * w, S(250), S(20) + (i + 1) * w, S(370)), fill=c + (255,))
    paste_rot(img, lay, cx, cy, ang)

FR = [(0, 85, 164), (255, 255, 255), (239, 65, 53)]
DE = [(0, 0, 0), (221, 0, 0), (255, 206, 0)]

def S_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿POR QUÉ LA MÚSICA", "DEL SÚPER ES LENTA?", t)
    speaker(img, 800, 1330, 0.9, t)
    notes_flow(img, 800, 1180, t, 0.6, 5, 280, h=260)
    V.draw_princesa(img, 290, 1400, 0.9)

def S_study(t, D, img):
    brand_bg(img, t, False, (255, 200, 120))
    metronome(img, W / 2, 1080, 1.0, t, 2.2)
    p = ease_back(clamp((t - D * 0.55) / 0.4))
    if p > 0: paste_rot(img, price_tag("9 SEMANAS", 0.2 + 0.32 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=560, fs=100), W / 2 - 40, 1490, -5)

def lane(img, y, t, speed, col, label):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((80, y - 70, W - 80, y + 70), radius=36, fill=(255, 255, 255, 40))
    for k in range(3):
        x = 140 + ((t * speed * 160 + k * 300) % (W - 280))
        d.ellipse((x - 26, y - 56, x + 26, y - 4), fill=col + (255,))
        d.rounded_rectangle((x - 30, y, x + 30, y + 52), radius=16, fill=col + (255,))
    text_c(img, label, 300, y - 105, 46, WHITE, 5, NAVY)

def S_result(t, D, img):
    brand_bg(img, t, False)
    lane(img, 860, t, 2.6, (150, 170, 220), "Música rápida")
    lane(img, 1130, t, 0.7, YELLOW, "Música lenta")
    p = ease_back(clamp((t - D * 0.55) / 0.4))
    if p > 0:
        s = clamp(p, 0, 1.15)
        text_c(img, "+38%", 400, 1450, int(180 * s) + 1, YELLOW, 10, NAVY)
        text_c(img, "en ventas", 400, 1580, int(58 * s) + 1, WHITE, 5, NAVY)
        cart(img, 790, 1500, 0.45 * s, 4, t)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    fr = t < D * 0.42
    flag = FR if fr else DE
    for i, c in enumerate(flag):
        d = ImageDraw.Draw(img)
        if flag is DE: d.rectangle((300, 720 + i * 50, 780, 770 + i * 50), fill=c + (255,))
        else: d.rectangle((300 + i * 160, 720, 460 + i * 160, 870), fill=c + (255,))
    notes_flow(img, W / 2, 1050, t, 1.0, 6, 600)
    flags = [FR, FR, DE] if fr else [FR, DE, DE]
    for i in range(3):
        big = (flags[i] is (FR if fr else DE))
        s = 0.95 if big else 0.6
        bob = math.sin(t * 5 + i) * 10 if big else 0
        bottle(img, 260 + i * 280, 1260 + bob, s, flags[i], math.sin(t * 2 + i) * 4)
    if t > D * 0.62:
        q = ease_back(clamp((t - D * 0.62) / 0.35))
        paste_rot(img, price_tag("NADIE LO NOTÓ", 0.2 + 0.28 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=700, fs=96), W / 2, 1620, -4)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    V.draw_princesa(img, 250, 1440, 0.8)
    speaker(img, 780, 1150, 0.75, t)
    notes_flow(img, 780, 1000, t, 0.5, 4, 220)
    d = ImageDraw.Draw(img)
    k = clamp((t - D * 0.3) / (D * 0.3))
    d.rounded_rectangle((560, 1420, 1000, 1450), radius=15, fill=(255, 255, 255, 120))
    kx = 980 - 400 * ease_out(k)
    d.ellipse((kx - 32, 1403, kx + 32, 1467), fill=YELLOW + (255,))
    text_c(img, "LENTA", 600, 1510, 40, YELLOW, 4, NAVY); text_c(img, "RÁPIDA", 960, 1510, 40, WHITE, 4, NAVY)
    p = ease_back(clamp((t - D * 0.65) / 0.4))
    if p > 0: paste_rot(img, price_tag("+ TIEMPO", 0.2 + 0.3 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=480, fs=100), 690, 820, 5)

def S_end(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.05)
    notes_flow(img, 170, 1450, t, 0.6, 3, 120); notes_flow(img, 910, 1450, t + 2, 0.6, 3, 120)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Qué música pondrías?", W / 2, 690, int(62 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.4); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("s_hook", ["¿Por qué en el súper", "ponen *música lenta*?", "No es para", "*relajarte*…", "es para que camines", "más ^despacio^"]),
    ("think", ["Un profesor", "llamado *Ronald Milliman*", "lo probó en un supermercado", "durante *nueve semanas*:"]),
    ("s_result", ["con *música lenta*,", "la gente caminaba", "más *despacio*…", "y las ventas subieron", "un ^38%^", "frente a los días", "de música *rápida*"]),
    ("peor", ["Y lo ^PEOR^…", "en otro estudio,", "cuando sonaba *música francesa*", "se vendía más *vino francés*,", "y con *música alemana*,", "más *vino alemán*", "Y casi nadie dijo", "que la música", "^influyó en su compra^"]),
    ("s_tip", ["¿Tienes un *negocio*?", "Elige la música", "a *propósito*:", "*lenta* para que se queden,", "y que *combine*", "con lo que vendes"]),
    ("end", ["Y cuéntame:", "¿qué música *pondrías*", "en tu negocio?", "comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "ponen", "No", "relajarte…", "es", "más"], ["Un", "llamado", "lo", "durante"],
         ["con", "la", "más", "y", "un", "frente", "de"],
         ["Y", "en", "cuando", "se", "y", "más", "Y", "que", "influyó"],
         ["¿Tienes", "Elige", "a", "lenta", "y", "con"], ["Y", "¿qué", "en", "Comenta", "y"]]
SCN = {"s_hook": S_hook, "think": S_study, "s_result": S_result, "peor": S_peor, "s_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"s_hook", "peor", "s_result"})
    V.MAIN = {"s_hook", "s_tip", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
