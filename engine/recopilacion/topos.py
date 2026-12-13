"""Panel derecho animado para las recopilaciones horizontales: Princesa caza topos-"cliente".
Uso: python3 topos.py <duracion_s> <salida.mp4>   (656x1080, 30 fps; se pone en x=1264)
"""
import sys, math, random, subprocess
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 656, 1080, 30
R = __file__.rsplit("/engine/", 1)[0] + "/"
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
NAVY, YEL, RED = (11, 30, 63), (255, 210, 63), (230, 57, 70)
HOLES = [(150, 620), (500, 620), (330, 780), (150, 950), (500, 950)]
CYCLE = 3.2  # segundos por "intento"

def ease_out(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

# ---------- fondo fijo (una sola vez) ----------
def background():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 600); g.add_color_stop_rgb(0, 11/255, 30/255, 63/255); g.add_color_stop_rgb(1, 30/255, 79/255, 163/255)
    c.set_source(g); c.paint()
    random.seed(3)
    for _ in range(40):
        c.set_source_rgba(1, 1, 1, random.uniform(.3, .8)); c.arc(random.uniform(0, W), random.uniform(0, 520), random.uniform(1, 2.5), 0, 6.3); c.fill()
    # colinas
    c.set_source_rgb(.16, .45, .30); c.move_to(0, 470); c.curve_to(200, 400, 420, 440, W, 400); c.line_to(W, H); c.line_to(0, H); c.fill()
    c.set_source_rgb(.22, .58, .36); c.move_to(0, 520); c.curve_to(220, 470, 450, 510, W, 470); c.line_to(W, H); c.line_to(0, H); c.fill()
    # hoyos
    for x, y in HOLES:
        c.set_source_rgb(.30, .19, .10); c.save(); c.translate(x, y); c.scale(1, .32); c.arc(0, 0, 78, 0, 6.3); c.restore(); c.fill()
        c.set_source_rgb(.12, .07, .03); c.save(); c.translate(x, y + 4); c.scale(1, .26); c.arc(0, 0, 64, 0, 6.3); c.restore(); c.fill()
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W, :3][:, :, ::-1]
    im = Image.fromarray(buf.copy()); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 46); t = "¡Atrapa clientes!"
    d.text(((W - d.textlength(t, font=f)) / 2, 70), t, font=f, fill=YEL)
    return im

def mole_layer(x, y, up, label, caught, t):
    """Dibuja un topo que sale 'up' (0..1) del hoyo; devuelve RGBA del tamaño del panel."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    if up > 0:
        c.save(); c.rectangle(0, 0, W, y + 6); c.clip()   # se esconde dentro del hoyo
        top = y + 10 - 150 * up
        c.translate(x, top)
        c.set_source_rgb(.45, .31, .20); c.save(); c.scale(1, 1.25); c.arc(0, 60, 58, 0, 6.3); c.restore(); c.fill()
        c.set_source_rgb(.82, .68, .52); c.save(); c.scale(1, 1.2); c.arc(0, 78, 38, 0, 6.3); c.restore(); c.fill()
        for sx in (-1, 1):
            c.set_source_rgb(.1, .08, .06); c.arc(sx * 20, 28, 6, 0, 6.3); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(sx * 20 + 2, 26, 2, 0, 6.3); c.fill()
        c.set_source_rgb(.95, .45, .55); c.save(); c.scale(1.3, 1); c.arc(0, 46, 10, 0, 6.3); c.restore(); c.fill()
        # cartel "CLIENTE"
        c.set_source_rgb(1, 1, 1); c.rectangle(-52, 80, 104, 34); c.fill()
        c.set_source_rgb(*[v / 255 for v in RED]); c.select_font_face("Sans", 0, 1); c.set_font_size(20)
        e = c.text_extents(label); c.move_to(-e[2] / 2 - e[0], 104); c.show_text(label)
        c.restore()
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W]
    rgba = buf[:, :, [2, 1, 0, 3]].copy()
    return Image.fromarray(rgba, "RGBA")

PR = Image.open(R + "assets/princesa-ceo.png").convert("RGBA"); PR.thumbnail((150, 235))
PRF = PR.transpose(Image.FLIP_LEFT_RIGHT)

def main(dur, out):
    bg = background(); f_cnt = ImageFont.truetype(FB, 34); f_pop = ImageFont.truetype(FB, 40)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    rnd = random.Random(7)
    plan = []; prev = 1
    for i in range(int(dur / CYCLE) + 2):
        h = rnd.choice([k for k in range(len(HOLES)) if k != prev]); prev = h
        plan.append((h, i % 3 == 2))   # cada 3er intento lo atrapa
    px, py = HOLES[1][0], HOLES[1][1]
    n = int(dur * FPS)
    for fi in range(n):
        t = fi / FPS; k = int(t / CYCLE); u = (t % CYCLE) / CYCLE
        h, caught = plan[k]; hx, hy = HOLES[h]
        ph, _ = plan[k - 1] if k else (1, False); sx, sy = HOLES[ph]
        caught_before = sum(1 for j in range(k) if plan[j][1]) + (1 if caught and u > .62 else 0)
        im = bg.copy()
        # topo: sube 0-.25, espera, baja .55-.7 (si no lo atrapa)
        if caught: up = ease_out(u / .25) if u < .62 else max(0, 1 - (u - .62) / .12)
        else: up = ease_out(u / .25) if u < .5 else max(0, 1 - (u - .5) / .1)
        # Princesa corre del hoyo anterior al nuevo (u .15-.55) con saltitos
        side = lambda X: X + (-120 if X > W / 2 else 120) if X != 330 else X - 125
        m = ease_out((u - .15) / .4)
        x = side(sx) + (side(hx) - side(sx)) * m; y = sy + (hy - sy) * m
        hop = abs(math.sin(t * 10)) * 26 if .15 < u < .55 else abs(math.sin(t * 3)) * 6
        spr = PR if hx >= x else PRF
        ox = int(x - spr.width / 2); oy = int(y - spr.height + 30 - hop)
        ox = max(-40, min(W - spr.width + 40, ox))
        im.paste(spr, (ox, oy), spr)
        if up > 0:
            ml = mole_layer(hx, hy, up, "CLIENTE", caught, t); im.paste(ml, (0, 0), ml)
        d = ImageDraw.Draw(im)
        if not caught and .55 < u < .85:
            d.text((hx - 55, hy - 210), "¡Casi!", font=f_pop, fill=(255, 255, 255), stroke_width=4, stroke_fill=NAVY)
        if caught and .62 < u < .95:
            a = (u - .62) / .33
            d.text((hx - 95, hy - 210 - 60 * a), "+1 cliente", font=f_pop, fill=YEL, stroke_width=4, stroke_fill=NAVY)
        txt = f"Clientes atrapados: {caught_before}"
        d.rounded_rectangle((60, 150, W - 60, 210), 18, fill=(255, 255, 255))
        d.text(((W - d.textlength(txt, font=f_cnt)) / 2, 158), txt, font=f_cnt, fill=NAVY)
        d.text(((W - d.textlength("extrategyx.com", font=f_cnt)) / 2, 236), "extrategyx.com", font=f_cnt, fill=YEL)
        p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    import os; os.replace(out + ".tmp.mp4", out)

if __name__ == "__main__":
    main(float(sys.argv[1]), sys.argv[2])
