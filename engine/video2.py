"""Video #2: ¿Por qué el supermercado pone la leche al fondo? (Princesa, ~40 s)"""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *

MILK_BLUE = (52, 120, 220)

def milk_carton(img, cx, cy, s=1.0, ang=0):
    S = lambda v: int(v * s)
    lay = Image.new("RGBA", (S(320), S(460)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S(160), S(120)
    d.polygon([(ox - S(100), oy), (ox, oy - S(90)), (ox + S(100), oy)], fill=(235, 240, 248, 255))
    d.rectangle((ox - S(18), oy - S(112), ox + S(18), oy - S(80)), fill=(220, 226, 236, 255))
    d.rounded_rectangle((ox - S(100), oy, ox + S(100), oy + S(300)), radius=S(10), fill=(248, 250, 253, 255))
    d.rectangle((ox + S(60), oy, ox + S(100), oy + S(300)), fill=(222, 228, 238, 255))
    d.rectangle((ox - S(100), oy + S(70), ox + S(100), oy + S(160)), fill=MILK_BLUE + (255,))
    f = font(max(8, S(46))); bb = d.textbbox((0, 0), "LECHE", font=f)
    d.text((ox - (bb[2] - bb[0]) / 2 - S(10), oy + S(115) - (bb[3] - bb[1]) / 2 - bb[1]), "LECHE", font=f, fill=WHITE)
    for (x, y, r) in [(-55, 205, 22), (-10, 240, 16), (30, 200, 14)]:
        d.ellipse((ox + S(x) - S(r), oy + S(y) - S(r * 0.8), ox + S(x) + S(r), oy + S(y) + S(r * 0.8)), fill=(40, 40, 50, 255))
    if ang: lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

AISLES = [(190, 900, 290, 1450), (420, 900, 520, 1450), (650, 900, 750, 1450), (880, 900, 960, 1450)]
SHELF_COLS = [ORANGE, RED, (90, 170, 110), YELLOW, (150, 110, 220)]
def store_map(img, t, prog, milk_back=True, show_path=True):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((90, 640, 990, 1760), radius=36, fill=(20, 38, 80, 255), outline=(60, 90, 150, 255), width=6)
    # back wall fridges
    d.rectangle((110, 660, 970, 780), fill=(140, 200, 245, 255))
    for i in range(8):
        x = 120 + i * 106; d.rectangle((x, 668, x + 96, 772), outline=(220, 240, 255, 255), width=4)
    # aisles
    for k, (x0, y0, x1, y1) in enumerate(AISLES):
        d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=(44, 62, 110, 255))
        for j in range(8):
            c = SHELF_COLS[(k + j) % 5]
            d.rectangle((x0 + 12, y0 + 14 + j * 66, x1 - 12, y0 + 56 + j * 66), fill=c + (255,))
    # entrance
    d.rectangle((440, 1735, 640, 1765), fill=YELLOW + (255,))
    text_c(img, "ENTRADA", 540, 1700, 40, YELLOW)
    # milk location
    mx, my = (540, 720) if milk_back else (540, 1640)
    milk_carton(img, mx, my + (0 if milk_back else -40), 0.42)
    if show_path:
        if milk_back:
            pts = [(540, 1700), (590, 1600), (590, 1480), (335, 1480), (335, 860), (565, 860), (565, 1480), (800, 1480), (800, 860), (540, 840), (540, 790)]
        else:
            pts = [(540, 1700), (540, 1680)]
        segs = list(zip(pts, pts[1:])); total = sum(math.dist(a, b) for a, b in segs)
        rem = prog * total; cur = pts[0]
        for a, b in segs:
            L = math.dist(a, b)
            if rem <= 0: break
            u = min(1, rem / L); e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            n = int(L * u / 30)
            for i in range(n):
                q0 = i / max(n, 1) * u; q1 = q0 + 0.5 / max(n, 1) * u
                d.line((a[0] + (b[0] - a[0]) * q0, a[1] + (b[1] - a[1]) * q0, a[0] + (b[0] - a[0]) * q1, a[1] + (b[1] - a[1]) * q1), fill=YELLOW + (255,), width=12)
            cur = e; rem -= L
        d.ellipse((cur[0] - 26, cur[1] - 26, cur[0] + 26, cur[1] + 26), fill=(255, 255, 255, 255), outline=YELLOW + (255,), width=8)

def cart(img, cx, cy, s, n_items, t):
    d = ImageDraw.Draw(img); S = lambda v: int(v * s)
    import random as RR; RR.seed(5)
    items = []
    for i in range(14):
        items.append((RR.uniform(-150, 150), RR.uniform(-40, 60) - (i // 5) * 70, SHELF_COLS[i % 5] if i % 3 else (245, 245, 250), RR.choice(["box", "bottle", "round"])))
    for i in range(min(n_items, len(items))):
        x, y, c, kind = items[i]
        p = clamp((t - i * 0.18) / 0.3); sc = ease_back(p)
        if sc <= 0: continue
        X, Y = cx + S(x), cy - S(140) + S(y) - (1 - clamp(p)) * 200
        w = S(70) * sc
        if kind == "box": d.rounded_rectangle((X - w / 2, Y - w * 0.7, X + w / 2, Y + w * 0.7), radius=8, fill=c + (255,))
        elif kind == "bottle": d.rounded_rectangle((X - w * 0.28, Y - w, X + w * 0.28, Y + w * 0.6), radius=14, fill=c + (255,))
        else: d.ellipse((X - w / 2, Y - w / 2, X + w / 2, Y + w / 2), fill=c + (255,))
    # basket
    d.polygon([(cx - S(230), cy - S(150)), (cx + S(230), cy - S(150)), (cx + S(185), cy + S(90)), (cx - S(185), cy + S(90))], fill=(190, 200, 215, 170), outline=(230, 236, 245, 255))
    for i in range(1, 6):
        x = cx - S(230) + i * S(77)
        d.line((x, cy - S(150), x - S(8) * (1 if x < cx else -1), cy + S(90)), fill=(230, 236, 245, 255), width=S(6))
    for j in range(1, 3):
        y = cy - S(150) + j * S(80); k = j * 80 / 240
        d.line((cx - S(230) + S(45) * k, y, cx + S(230) - S(45) * k, y), fill=(230, 236, 245, 255), width=S(6))
    d.line((cx + S(230), cy - S(150), cx + S(300), cy - S(230)), fill=(230, 236, 245, 255), width=S(14))
    d.line((cx - S(185), cy + S(90), cx - S(170), cy + S(160)), fill=(230, 236, 245, 255), width=S(10))
    d.line((cx - S(170), cy + S(160), cx + S(170), cy + S(160)), fill=(230, 236, 245, 255), width=S(10))
    for x in (-150, 150):
        d.ellipse((cx + S(x) - S(30), cy + S(170), cx + S(x) + S(30), cy + S(230)), fill=(40, 40, 50, 255))

def S_milkhook(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110); particles(img, t)
    V.draw_princesa(img, W / 2 - 70, 1230, 1.2)
    milk_carton(img, 830, 990 + math.sin(t * 2.5) * 14, 0.95, math.sin(t * 3) * 8)
    sc = 1 + 0.03 * math.sin(t * 5)
    text_c(img, "¿LECHE", W / 2, 660, int(150 * sc), YELLOW, 10, NAVY)
    text_c(img, "AL FONDO?", W / 2, 810, int(150 * sc), WHITE, 10, NAVY)

def S_carton(t, D, img):
    glow(img, W / 2, 1050, 650, (120, 180, 255), 100); particles(img, t)
    milk_carton(img, W / 2, 1060, 1.3 + 0.05 * math.sin(t * 6), math.sin(t * 4) * 10)
    p = ease_back(clamp((t - 0.3) / 0.4))
    text_c(img, "?", W / 2 + 270, 760, int(220 * clamp(p, 0, 1.2)) + 1, YELLOW, 8, NAVY)

def S_list(t, D, img):
    glow(img, W / 2, 1100, 650, (100, 150, 255), 90); particles(img, t)
    text_c(img, "Lo que más compramos", W / 2, 780, 58, WHITE)
    data = [("Leche", 1.0, YELLOW), ("Pan", 0.82, (120, 150, 210)), ("Huevos", 0.74, (120, 150, 210)), ("Arroz", 0.62, (120, 150, 210))]
    d = ImageDraw.Draw(img)
    for i, (lab, v, c) in enumerate(data):
        y = 900 + i * 180; p = ease_out(clamp((t - 0.15 * i) / 0.6))
        d.rounded_rectangle((300, y, 300 + 600 * v * p, y + 110), radius=24, fill=c + (255,))
        text_c(img, lab, 190, y + 55, 50, WHITE)
    if t > 0.8: milk_carton(img, 300 + 600 + 40, 960, 0.4, -10)

def S_entrance(t, D, img):
    store_map(img, t, 0, milk_back=False, show_path=False)
    p = ease_back(clamp(t / 0.4))
    d = ImageDraw.Draw(img); cx, cy, r = 760, 1180, int(140 * clamp(p, 0, 1.1)) + 1
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=YELLOW + (255,), width=12)
    a = -math.pi / 2 + t * 2.5
    d.line((cx, cy, cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)), fill=RED + (255,), width=10)
    text_c(img, "1 min", cx, cy + r + 50, 56, YELLOW)

def S_maze(t, D, img):
    store_map(img, t, ease_out(clamp(t / (D * 0.9))), milk_back=True, show_path=True)

def S_cart(t, D, img):
    glow(img, W / 2, 1150, 650, (255, 170, 80), 90); particles(img, t)
    cart(img, W / 2, 1250, 1.35, int(t / 0.18) + 1, t)

def S_truck(t, D, img):
    d = ImageDraw.Draw(img)
    # fridge wall (left)
    d.rounded_rectangle((70, 640, 560, 1640), radius=24, fill=(150, 205, 245, 255))
    for i in range(3):
        y = 680 + i * 310
        d.rectangle((100, y, 530, y + 280), fill=(200, 232, 252, 255), outline=(240, 250, 255, 255), width=6)
        for k in range(4):
            milk_carton(img, 160 + k * 100, y + 150, 0.32)
    # wall + dock door (right)
    d.rectangle((580, 640, 1010, 1640), fill=(40, 52, 80, 255))
    up = ease_out(clamp(t / 0.8))
    d.rectangle((630, 900, 960, 1500), fill=(20, 26, 40, 255))
    d.rectangle((630, 900, 960, 900 + 600 * (1 - up)), fill=(120, 130, 150, 255))
    for j in range(int(600 * (1 - up) / 40)):
        d.line((630, 920 + j * 40, 960, 920 + j * 40), fill=(95, 105, 125, 255), width=4)
    if up > 0.6:
        tx = 795 + (1 - ease_out(clamp((t - 0.6) / 0.8))) * 300
        d.rounded_rectangle((tx - 150, 1080, tx + 150, 1440), radius=18, fill=(240, 240, 245, 255))
        d.rectangle((tx - 150, 1080, tx + 150, 1130), fill=RED + (255,))
        d.ellipse((tx - 120, 1420, tx - 60, 1480), fill=(30, 30, 35, 255)); d.ellipse((tx + 60, 1420, tx + 120, 1480), fill=(30, 30, 35, 255))
    text_c(img, "BODEGA", 795, 860, 48, YELLOW)
    # arrow fridge <- dock
    if t > 1.4:
        p = ease_out(clamp((t - 1.4) / 0.5))
        d.line((620, 1560, 620 - 260 * p, 1560), fill=YELLOW + (255,), width=16)
        d.polygon([(620 - 260 * p - 40, 1560), (620 - 260 * p, 1530), (620 - 260 * p, 1590)], fill=YELLOW + (255,))

def S_tip(t, D, img):
    shop_bg(img, t); particles(img, t, (255, 240, 200), 90)
    V.draw_princesa(img, W / 2 - 120, 1230, 1.0)
    d = ImageDraw.Draw(img)
    if t > 1.0:
        p = ease_back(clamp((t - 1.0) / 0.4))
        paste_rot(img, price_tag("AL FONDO", 0.3 + 0.35 * clamp(p, 0, 1.1), color=(255, 255, 255), txtcol=NAVY, w=640, fs=96), 800, 900, -6)
    if t > 2.4:
        p = ease_back(clamp((t - 2.4) / 0.4))
        paste_rot(img, price_tag("EN EL CAMINO", 0.3 + 0.35 * clamp(p, 0, 1.1), color=YELLOW, txtcol=RED, w=740, fs=90, red=True), 800, 1130, 5)

def S_end2(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110); particles(img, t)
    V.draw_princesa(img, W / 2 - 200, 1240, 1.0)
    cart(img, 790, 1330, 0.75, int(t / 0.15) + 1, t)
    milk_carton(img, 860, 760 + math.sin(t * 2.5) * 12, 0.7, math.sin(t * 3) * 8)
    if t > D * 0.6:
        p = clamp((t - D * 0.6) / 1.6)
        follow_button(img, W / 2, 1720, p)
        cx = lerp(W / 2 + 300, W / 2 + 60, ease_out(p / 0.45)); cy = lerp(1880, 1730, ease_out(p / 0.45))
        cursor(img, cx, cy, 1.0)
    text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

R.SCENES.update({"milkhook": S_milkhook, "carton": S_carton, "list": S_list, "entrance": S_entrance, "maze": S_maze,
                 "cart": S_cart, "truck": S_truck, "tip": S_tip, "end2": S_end2})
R.BGS.update({"tip": ((255, 236, 205), (245, 210, 170)), "maze": ((18, 34, 72), (10, 22, 50)), "entrance": ((18, 34, 72), (10, 22, 50)),
              "truck": ((22, 40, 82), (12, 24, 52))})
R.IMPACT.update({"milkhook", "maze"})
V.MAIN = {"milkhook", "tip", "end2"}

V.SEGS[:] = [
    ("milkhook", ["¿Por qué el súper", "pone la ^leche^", "hasta el *fondo*?"]),
    ("carton",   ["No es *casualidad*"]),
    ("list",     ["La leche es", "de lo que *más*", "compras"]),
    ("entrance", ["Si estuviera", "en la *entrada*", "entrarías y saldrías", "en *un minuto*"]),
    ("maze",     ["Pero *al fondo*…", "tienes que atravesar", "*TODO* el súper:", "pasillos, *ofertas*", "*antojos*"]),
    ("cart",     ["Y terminas comprando", "cosas que", "*no buscabas*"]),
    ("truck",    ["Y hay más:", "una razón *práctica*", "las neveras quedan", "cerca de la *bodega*", "donde llegan", "los *camiones*"]),
    ("tip",      ["¿Tienes un *negocio*?", "Pon lo que más buscan", "*al fondo*…", "y en el camino", "lo que quieres *vender*"]),
    ("end2",     ["*Dato…*", "la próxima vez", "que vayas por *leche*", "mira cuántas cosas", "llevas en el *carrito*"]),
]
FIRST = [["¿Por", "pone", "hasta"], ["No"], ["La", "de", "compras."], ["Si", "en", "entrarías", "en"],
         ["Pero", "tienes", "TODO", "pasillos,", "antojos."], ["Y", "cosas", "no"],
         ["Y", "también", "Las", "cerca", "donde", "los"], ["¿Tienes", "Pon", "al", "y", "lo"],
         ["Dato...", "la", "que", "mira", "llevas"]]

def build_plan(words_json, sp, out):
    raw = json.load(open(words_json)); ws = raw if isinstance(raw, list) else raw.get("words", raw)
    words = [(w["text"], w["start"] / sp, w["end"] / sp) for w in ws if w.get("type", "word") == "word" and not w["text"].startswith("[")
             and not w["text"].endswith("]") and w["text"] not in ("tono",)]
    i = 0; segs = []
    for chunks in FIRST:
        st = []
        for cw in chunks:
            while words[i][0] != cw: i += 1
            st.append(round(words[i][1], 3)); i += 1
        segs.append({"chunks": st})
    end = words[-1][2] + 0.9
    for k, s in enumerate(segs): s["start"] = 0.0 if k == 0 else round(s["chunks"][0] - 0.12, 3)
    for k, s in enumerate(segs):
        s["end"] = segs[k + 1]["start"] if k + 1 < len(segs) else round(end, 3)
        s["chunks"][0] = max(s["chunks"][0], s["start"])
    json.dump({"words": [(a, b) for _, a, b in words], "segs": segs}, open(out, "w"))
    return segs

if __name__ == "__main__":
    plan = json.load(open(sys.argv[1])); outdir = sys.argv[2]; idxs = [int(x) for x in sys.argv[3].split(",")]
    V.WORDS[:] = [tuple(w) for w in plan["words"]]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        sg = plan["segs"][i]
        V.render_scene(i, sg["start"], sg["end"], sg["chunks"], outdir)
        print("done", i, flush=True)
