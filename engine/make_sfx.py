"""SFX sintéticos: whoosh al cambiar de escena, pop en palabras clave, ding al final. Uso: make_sfx.py plan.json out.wav [pops_seg_idx,...]"""
import json, sys, numpy as np, wave
SR = 44100
plan = json.load(open(sys.argv[1])); dur = plan["segs"][-1]["end"] + 0.3
out = np.zeros(int(dur * SR))
rng = np.random.default_rng(1)
def add(sig, t):
    i = int(t * SR); j = min(len(out), i + len(sig)); out[i:j] += sig[:j - i]
def whoosh(L=0.45):
    n = int(L * SR); x = rng.standard_normal(n); env = np.sin(np.linspace(0, np.pi, n)) ** 2
    # filtro paso bajo móvil simple
    k = 40; x = np.convolve(x, np.ones(k) / k, mode="same"); return x * env * 0.35
def pop():
    n = int(0.09 * SR); t = np.arange(n) / SR; f = 900 - 5000 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45) * 0.28
def ding():
    n = int(0.9 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-t * 5) * 0.18
def impact():
    """Golpe de arranque (regla de oro 14 dic): whoosh corto + pop grave en 0,0 s."""
    n = int(0.35 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (160 - 220 * t) * t) * np.exp(-t * 14) * 0.45
    w = whoosh(0.35)[:n] * 1.2; return boom + w
add(impact(), 0.0)
for k, s in enumerate(plan["segs"]):
    if k: add(whoosh(), max(0, s["start"] - 0.2))
    for c in s["chunks"][1::2]: add(pop(), c)
add(ding(), plan["segs"][-1]["start"] + 0.3)
out = np.clip(out, -1, 1)
with wave.open(sys.argv[2], "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
