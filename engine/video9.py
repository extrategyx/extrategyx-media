"""Video #9: ¿Por qué tu página web no aparece en Google? Uso: python3 video9.py plan|sheet|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
import video8 as V8

def search_bar(img, cx, cy, w, text, t, cursor_on=True, s=1.0):
    d = ImageDraw.Draw(img); h = 120 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(h / 2), fill=(255, 255, 255, 255), outline=(200, 210, 230, 255), width=4)
    mx, my, r = cx - w / 2 + 70 * s, cy - 6 * s, 24 * s
    d.ellipse((mx - r, my - r, mx + r, my + r), outline=(110, 120, 140, 255), width=int(7 * s))
    d.line((mx + r * 0.7, my + r * 0.7, mx + r * 1.5, my + r * 1.5), fill=(110, 120, 140, 255), width=int(8 * s))
    f = font(int(52 * s)); tx = cx - w / 2 + 130 * s
    d.text((tx, cy), text, font=f, fill=NAVY + (255,), anchor="lm")
    if cursor_on and int(t * 2.5) % 2 == 0:
        x2 = tx + d.textlength(text, font=f) + 6
        d.line((x2, cy - 32 * s, x2, cy + 32 * s), fill=NAVY + (255,), width=5)

def browser(img, cx, cy, s, t, ghost=0.0):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    a = int(255 * (1 - ghost * 0.75))
    d.rounded_rectangle((cx - S(300), cy - S(220), cx + S(300), cy + S(220)), radius=int(S(26)), fill=(250, 250, 255, a))
    d.rounded_rectangle((cx - S(300), cy - S(220), cx + S(300), cy - S(150)), radius=int(S(26)), fill=(210, 220, 240, a))
    for k, c in enumerate(((230, 57, 70), (255, 210, 63), (90, 200, 120))):
        d.ellipse((cx - S(270) + k * S(40), cy - S(198), cx - S(244) + k * S(40), cy - S(172)), fill=c + (a,))
    d.rounded_rectangle((cx - S(250), cy - S(110), cx + S(250), cy - S(40)), radius=int(S(12)), fill=(30, 79, 163, a))
    for k in range(3): d.rounded_rectangle((cx - S(250), cy - S(10) + k * S(55), cx + S(150 - k * 60), cy + S(20) + k * S(55)), radius=int(S(8)), fill=(200, 205, 220, a))
    text_c(img, "TU WEB", cx, cy - S(75), max(8, int(S(40))), (255, 255, 255, a))

def step_cards(img, t, D, active):
    d = ImageDraw.Draw(img)
    labs = ["ENCUENTRA", "GUARDA", "MUESTRA"]
    for i, lab in enumerate(labs):
        p = ease_back(clamp((t - (0.6 + i * 0.25)) / 0.35))
        if p <= 0: continue
        s = clamp(p, 0, 1.1); cy = 820 + i * 300; on = (i == active)
        col = YELLOW if on else (255, 255, 255)
        d.rounded_rectangle((W / 2 - 330 * s, cy - 110 * s, W / 2 + 330 * s, cy + 110 * s), radius=int(30 * s) + 1, fill=col + (255,))
        d.ellipse((W / 2 - 300 * s, cy - 70 * s, W / 2 - 160 * s, cy + 70 * s), fill=NAVY + (255,))
        text_c(img, str(i + 1), W / 2 - 230 * s, cy, int(80 * s) + 1, YELLOW)
        text_c(img, lab, W / 2 + 80 * s, cy, int(70 * s) + 1, NAVY)
        if i < 2 and s > 0.9:
            d.polygon([(W / 2 - 24, cy + 125), (W / 2 + 24, cy + 125), (W / 2, cy + 165)], fill=(255, 255, 255, 200))

def bill(img, cx, cy, s, ang):
    lay = Image.new("RGBA", (int(320 * s), int(160 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, 320 * s - 1, 160 * s - 1), radius=int(16 * s), fill=(110, 190, 120, 255), outline=(60, 130, 70, 255), width=int(6 * s))
    d.ellipse((115 * s, 35 * s, 205 * s, 125 * s), fill=(80, 160, 90, 255))
    d.text((160 * s, 80 * s), "$", font=font(int(70 * s)), fill=(230, 255, 230, 255), anchor="mm")
    paste_rot(img, lay, cx, cy, ang)

def S_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿POR QUÉ NO SALES", "EN GOOGLE?", t, y=760)
    search_bar(img, W / 2 + 60, 1080, 760, "tu negocio", t, s=0.95)
    p = ease_back(clamp((t - D * 0.5) / 0.4))
    if p > 0: text_c(img, "0 resultados", 760, 1240, int(64 * clamp(p, 0, 1.1)) + 1, RED, 6, NAVY)
    V.draw_princesa(img, 280, 1420, 0.85)

def S_think(t, D, img):
    brand_bg(img, t, False)
    active = 0 if t < D * 0.48 else (1 if t < D * 0.75 else 2)
    step_cards(img, t, D, active)

def S_none(t, D, img):
    brand_bg(img, t, False, (160, 120, 255))
    gh = clamp((t - D * 0.15) / (D * 0.3))
    browser(img, W / 2, 1000 + math.sin(t * 2) * 12, 1.15, t, gh)
    if gh > 0.6: text_c(img, "INVISIBLE", W / 2, 1000, 110, WHITE, 8, NAVY)
    q = ease_back(clamp((t - D * 0.55) / 0.4))
    if q > 0:
        s = clamp(q, 0, 1.1)
        paste_rot(img, price_tag("DÍAS", 0.2 + 0.28 * s, color=WHITE, txtcol=NAVY, w=380, fs=110), 300, 1400, -6)
        dd = ImageDraw.Draw(img); dd.line((450, 1400, 540, 1400), fill=YELLOW + (255,), width=int(16 * s) + 1); dd.polygon([(540, 1370), (580, 1400), (540, 1430)], fill=YELLOW + (255,))
        if t > D * 0.78: paste_rot(img, price_tag("SEMANAS", 0.2 + 0.3 * clamp((t - D * 0.78) / 0.3 * 1.5, 0, 1.1), color=YELLOW, txtcol=NAVY, w=480, fs=96), 720, 1400, 5)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 110, 110))
    for k in range(5):
        x = 200 + k * 170; y = 900 + ((t * 260 + k * 170) % 600)
        bill(img, x, y, 0.8, math.sin(t * 3 + k) * 25)
    p = ease_back(clamp((t - D * 0.2) / 0.35))
    if p > 0:
        s = clamp(p, 0, 1.15); d = ImageDraw.Draw(img)
        d.line((W / 2 - 300 * s, 900 - 300 * s, W / 2 + 300 * s, 1500 + 0 * s), fill=RED + (255,), width=int(40 * s) + 1)
        d.line((W / 2 + 300 * s, 900 - 300 * s, W / 2 - 300 * s, 1500), fill=RED + (255,), width=int(40 * s) + 1)
    if t > D * 0.72:
        q = ease_back(clamp((t - D * 0.72) / 0.3))
        paste_rot(img, price_tag("MENTIRA", 0.2 + 0.4 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=560, fs=120), W / 2, 1600, -8)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    full = "site:tudominio.com"
    k = int(len(full) * clamp((t - D * 0.3) / (D * 0.2)))
    search_bar(img, W / 2, 900, 900, full[:k] if k else "", t, s=1.0)
    p = ease_back(clamp((t - D * 0.62) / 0.4))
    if p > 0:
        s = clamp(p, 0, 1.1); d = ImageDraw.Draw(img)
        d.rounded_rectangle((W / 2 - 380 * s, 1150 - 90 * s, W / 2 + 380 * s, 1150 + 90 * s), radius=int(40 * s) + 1, fill=(255, 255, 255, 240))
        d.ellipse((W / 2 - 350 * s, 1150 - 55 * s, W / 2 - 240 * s, 1150 + 55 * s), fill=(90, 200, 120, 255))
        d.line((W / 2 - 322 * s, 1150, W / 2 - 300 * s, 1150 + 24 * s, W / 2 - 262 * s, 1150 - 26 * s), fill=(255, 255, 255, 255), width=int(12 * s) + 1, joint="curve")
        text_c(img, "Search Console", W / 2 + 60 * s, 1150, int(58 * s) + 1, NAVY)
    V.draw_princesa(img, 270, 1500, 0.7)

def S_end(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.05)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Ya sales en Google?", W / 2, 690, int(64 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.4); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("g_hook", ["¿Por qué tu página web", "no aparece en *Google*?", "No es que Google", "te *odie*…", "es que ni sabe que ^existes^"]),
    ("think", ["Google trabaja", "en *tres pasos*:", "*encuentra* tu página,", "la *guarda* en su índice,", "y solo después", "la *muestra*"]),
    ("g_none", ["Si no pasó", "por los dos primeros,", "para Google", "^no existes^", "Y eso puede tardar", "de unos *días*", "a unas *semanas*"]),
    ("peor", ["Y lo ^PEOR^…", "Google *no acepta pagos*", "para ponerte *primero*", "en los resultados normales", "Si alguien te lo promete,", "te está ^mintiendo^"]),
    ("g_tip", ["¿Quieres saber", "si ya *estás*?", "Busca en Google:", "^site:tudominio.com^", "Si no sale nada,", "entra a *Search Console*", "y pide que te *indexen*"]),
    ("end", ["Y cuéntame:", "¿tu negocio ya sale", "en *Google*?", "comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "no", "No", "te", "es"], ["Google", "en", "encuentra", "la", "y", "la"],
         ["Si", "por", "para", "no", "Y", "de", "a"], ["Y", "Google", "para", "en", "Si", "está"],
         ["¿Quieres", "si", "Busca", "site,", "Si", "entra", "y"], ["Y", "¿tu", "en", "Comenta", "y"]]
SCN = {"g_hook": S_hook, "think": S_think, "g_none": S_none, "peor": S_peor, "g_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"g_hook", "peor", "g_none"})
    V.MAIN = {"g_hook", "g_tip", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    import runpy
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
