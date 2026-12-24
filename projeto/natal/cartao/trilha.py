"""Trilha do cartão de Natal (20 s, o fim acompanha a vinheta da logo): "Noite Feliz" (Franz Gruber, 1818, domínio público) em caixinha de música e piano,
com sons de papel sincronizados com index.html. Compassos 1-8 e o fecho (21-23), 3/4, semínima = 0,40 s.

uso: python3 trilha.py <saida.wav>
"""
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

OUT = sys.argv[1]
SR = 48000
TOTAL = 20.0
NT = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)
Q = 0.40
BAR = 3 * Q
M0 = 1.2

tt = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
at = lambda t: int(max(0.0, t) * SR)
music = np.zeros((NT, 2), np.float32)
sfx = np.zeros((NT, 2), np.float32)


def add(buf, t0, sig, g=1.0, pan=0.0):
    o = at(t0)
    if o >= len(buf):
        return
    sig = sig[: len(buf) - o]
    if sig.ndim == 2:
        buf[o:o + len(sig)] += sig * g
        return
    l, r = np.sqrt(.5 * (1 - pan)) * 1.414, np.sqrt(.5 * (1 + pan)) * 1.414
    buf[o:o + len(sig), 0] += sig * g * l
    buf[o:o + len(sig), 1] += sig * g * r


def flt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)


def caixinha(f, d=2.2):
    """music box tine: bright attack, inharmonic partials, long gentle decay"""
    t = tt(d)
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.6) + .32 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 5)
         + .12 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t * 9) + .05 * np.sin(2 * np.pi * f * 8.2 * t) * np.exp(-t * 16))
    clk = flt(rng.standard_normal(len(t)), "high", 3000) * np.exp(-t * 400) * .15
    return ((y + clk) * np.minimum(1, t / .0015)).astype(np.float32)


def piano(f, d=1.6, vel=1.0):
    t = tt(d)
    y = np.zeros(len(t))
    for n in range(1, 8):
        y += np.sin(2 * np.pi * f * n * t * (1 + .0003 * n * n)) * np.exp(-t * (1.4 + 1.3 * n)) / n ** 1.3
    y = flt(y, "low", 2200 + 2500 * vel)
    return (y * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .2)).astype(np.float32)


def pad(notes, d, g=.04):
    t = tt(d)
    y = np.zeros((len(t), 2))
    for m in notes:
        for ch, det in ((0, -4), (1, 4)):
            ff = hz(m) * 2 ** (det / 1200)
            y[:, ch] += sum(np.sin(2 * np.pi * ff * n * t + rng.uniform(0, 6)) / n ** 1.8 for n in range(1, 5))
    env = np.minimum(1, t / .9) * np.minimum(1, np.maximum(0, d - t) / 1.2)
    y = np.stack([flt(y[:, c], "low", 1400) for c in range(2)], 1)
    return (y * env[:, None] * g).astype(np.float32)


# ---- melodia (em Dó): compassos 1-8 e 21-23
G4, A4, E4, D5, B4, C5, F4, D4, C4 = 67, 69, 64, 74, 71, 72, 65, 62, 60
MEL = [[(G4, 1.5), (A4, .5), (G4, 1)], [(E4, 3)], [(G4, 1.5), (A4, .5), (G4, 1)], [(E4, 3)],
       [(D5, 2), (D5, 1)], [(B4, 3)], [(C5, 2), (C5, 1)], [(G4, 3)],
       [(C5, 1.5), (G4, .5), (E4, 1)], [(G4, 1.5), (F4, .5), (D4, 1)], [(C4, 3)]]
CH = {"C": (48, [60, 64, 67]), "G7": (43, [59, 62, 65]), "F": (41, [60, 65, 69])}
PROG = ["C", "C", "C", "C", "G7", "G7", "C", "C", "C", "G7", "C"]
for i, (notas, ch) in enumerate(zip(MEL, PROG)):
    t0 = M0 + i * BAR
    o = 0
    for m, q in notas:
        add(music, t0 + o * Q, caixinha(hz(m + 12), 2.4 + q * Q), .34, -.1)
        add(music, t0 + o * Q, piano(hz(m), q * Q + 1.0, .8), .10, .1)
        o += q
    root, voic = CH[ch]
    last = i == len(MEL) - 1
    add(music, t0, piano(hz(root), 3.5 if last else 1.6, .6), .22, -.05)
    if not last:
        for b in (1, 2):
            for k, m in enumerate(voic):
                add(music, t0 + b * Q + k * .012, piano(hz(m), 1.0, .5), .055, (-.25, 0, .25)[k])
    else:
        for k, m in enumerate([48, 55, 60, 64, 67, 72]):
            add(music, t0 + k * .05, piano(hz(m), 3.4, .6), .07, -.3 + .12 * k)
    add(music, t0 - .1, pad([v + 12 for v in voic], BAR + 1.0, .028))
# intro: arpejo de caixinha enquanto o cenário se monta
for k, m in enumerate([72, 76, 79, 84, 79, 76]):
    add(music, .05 + k * .19, caixinha(hz(m + 12), 1.8), .12 + .03 * k, (-.4, .4)[k % 2])
add(music, 0, pad([60, 64, 67], 1.8, .03))
# fecho: brilho de caixinha sobre o acorde final
for k, m in enumerate([84, 88, 91, 96]):
    add(music, M0 + 10 * BAR + .9 + k * .22, caixinha(hz(m + 12), 2.0), .07, (-.3, .3)[k % 2])


# ---- sons de papel
def fwip(t0, g, d=.22, f0=900, f1=3500, pan=0.0):
    t = tt(d)
    x = t / d
    n = rng.standard_normal(len(t))
    y = flt(n, "band", [f0, f1]) * (x ** .4) * (1 - x) ** 2.2
    add(sfx, t0, (y / (np.abs(y).max() + 1e-6) * g).astype(np.float32), pan=pan)


def tap(t0, g, pan=0.0):
    t = tt(.12)
    y = flt(rng.standard_normal(len(t)), "band", [180, 1400]) * np.exp(-t * 60) + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 40) * .6
    add(sfx, t0, (y / (np.abs(y).max() + 1e-6) * g).astype(np.float32), pan=pan)


def deslize(t0, g, d=.7, pan=0.0):
    t = tt(d)
    x = t / d
    y = flt(rng.standard_normal(len(t)), "band", [300, 2400]) * np.sin(np.pi * x) ** 1.5 * (1 + .3 * np.sin(2 * np.pi * 23 * t))
    add(sfx, t0, (y / (np.abs(y).max() + 1e-6) * g).astype(np.float32), pan=pan)


def guizo(t0, g):
    for k in range(4):
        t = tt(.3)
        f = rng.uniform(4800, 8200)
        y = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.47 * t)) * np.exp(-t * 30)
        add(sfx, t0 + k * .035, y.astype(np.float32), g / 4, rng.uniform(-.4, .4))


for k, t0 in enumerate((0.0, 0.3, 0.6)):
    fwip(t0, .22, .3, 400, 2000, -.2 + .2 * k)
    tap(t0 + .5, .16)
for t0, pan in ((0.8, -.6), (1.0, .6)):
    fwip(t0, .2, .26, 700, 3000, pan)
    tap(t0 + .45, .12, pan)
fwip(1.2, .26, .3, 500, 2600)
tap(1.7, .2)
fwip(1.5, .12, .25)
for t0, pan in ((1.6, .7), (1.9, -.7), (2.2, .7)):
    deslize(t0 - .05, .14, .75, pan)
fwip(2.0, .24, .28, 600, 2800, -.4)
tap(2.5, .18, -.4)
guizo(2.55, .12)
# letras: um toque de papel por letra
LINHAS = [("Pra sua casa,", 2.5, .045), ("sua família,", 3.6, .045), ("Feliz", 8.6, .06), ("Natal!", 9.6, .06), ("da família MRTI", 10.8, .035)]
for txt, t0, passo in LINHAS:
    k = 0
    for ch in txt:
        if ch != " ":
            tap(t0 + k * passo + .3, .035, -.5 + .06 * k)
            k += 1
for k, t0 in enumerate((4.8, 4.92, 5.04)):
    fwip(t0, .16, .26, 800, 3600, .6)
for k in range(3):
    tap(5.45 + k * .06, .06, .6)
# venezianas abrindo e a janela acendendo
fwip(6.0, .14, .14, 1200, 4500, .25)
fwip(6.06, .14, .14, 1200, 4500, .45)
for k, m in enumerate((91, 95, 98)):
    add(sfx, 6.05 + k * .07, caixinha(hz(m + 12), 1.4), .05, .4)
# frase 1 descolando, frase 2 chegando
deslize(7.85, .12, .8, -.4)
# etiqueta com a logo
deslize(11.95, .16, .7, .6)
tap(12.6, .14, .6)
guizo(12.62, .1)

# saída do cartão (16 s): papéis caindo
for k, t0 in enumerate((15.95, 16.05, 16.15, 16.25, 16.35)):
    fwip(t0, .12 + .02 * k, .28, 500, 2600, (-.5, .5)[k % 2])
deslize(16.1, .12, .8)
# vinheta da logo (16,8 s): acorde grave de piano e brilho subindo na caixinha, acompanhando o contorno dourado
LT = 16.8
for k, m in enumerate([36, 43, 48, 52, 55, 60]):
    add(music, LT + k * .03, piano(hz(m), 3.4, .55), .09 if k < 2 else .06, -.25 + .1 * k)
add(music, LT - .2, pad([60, 64, 67, 72], 3.6, .03))
for k, m in enumerate([84, 86, 88, 91, 93, 96, 98, 100]):
    add(music, LT + .12 + k * .26, caixinha(hz(m + 12), 1.8), .05 + .006 * k, (-.35, .35)[k % 2])
guizo(LT + .1, .06)
guizo(LT + 2.2, .05)

# ---- mixagem
ir_t = tt(2.6)
ir = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.2) for _ in range(2)], 1).astype(np.float32)
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(music[:, c] + sfx[:, c] * .25, ir[:, c])[:NT] for c in range(2)], 1).astype(np.float32)
mix = music + sfx + wet * .3
tax = np.arange(NT) / SR
mix *= np.clip((TOTAL - tax) / .8, 0, 1)[:, None]
mix = mix[: int(TOTAL * SR)]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled", "-ar", str(SR), OUT],
               input=np.clip(mix, -4, 4).astype(np.float32).tobytes(), check=True)
print("trilha pronta", round(len(mix) / SR, 2), "s")
