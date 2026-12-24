"""Soundtrack for the MRTI Christmas reel: Jingle Bells (public domain, J. L. Pierpont 1857), synthesized,
plus sleigh bells and interface/magic sound design synced to video.html.

usage: python3 music.py <out.wav>
"""
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

OUT = sys.argv[1]
SR = 48000
TOTAL = 19.9
NT = int(TOTAL * SR) + SR
rng = np.random.default_rng(12)

# same grid as video.html
BEAT = 60 / 140; BAR = 4 * BEAT; M0 = 2.6
bar = lambda n: M0 + (n - 1) * BAR
beat = lambda n, b: bar(n) + (b - 1) * BEAT
T = dict(zoom=1.7, B=M0, C=bar(5), D=bar(8), E=17.6, ho=bar(3), go=bar(4), toast=beat(4, 3),
         ticks=[beat(1, 2), beat(1, 3), beat(1, 4), beat(2, 1), beat(2, 2)],
         lights=[beat(6, 3), beat(6, 4), beat(7, 1), beat(7, 2), beat(7, 3)], pop=beat(8, 4) + .2)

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


def flt(x, kind, f):
    return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)


def bell(f, d=1.6):
    t = tt(d); y = np.zeros(len(t))
    for ratio, a, dec in ((1, 1, 3.0), (2.76, .45, 5), (5.4, .22, 8), (8.93, .1, 12)):
        y += a * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * dec)
    return (y * np.minimum(1, t / .002)).astype(np.float32)


def flute(f, d):
    t = tt(d + .15); vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.sin(ph) + .18 * np.sin(2 * ph) + .06 * np.sin(3 * ph)
    env = np.minimum(1, t / .03) * np.clip((d + .15 - t) / .15, 0, 1) * (1 - .25 * np.minimum(1, t / max(d, .1)))
    return (y * env).astype(np.float32)


def piano(f, d=.6):
    t = tt(d); y = np.zeros(len(t))
    for n in range(1, 7):
        y += np.sin(2 * np.pi * f * n * t * (1 + .0004 * n * n)) * np.exp(-t * (3 + 2.2 * n)) / n ** 1.2
    return (y * np.minimum(1, t / .003)).astype(np.float32)


def bass(f, d=.42):
    t = tt(d); y = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)
    return (np.tanh(1.4 * y) * np.exp(-t * 5) * np.minimum(1, t / .004)).astype(np.float32)


def pad(notes, d, g=.05):
    t = tt(d); y = np.zeros((len(t), 2))
    for m in notes:
        for ch, det in ((0, -3), (1, 3)):
            for c in (-5, 5):
                ff = hz(m) * 2 ** ((c + det) / 1200)
                y[:, ch] += sum(np.sin(2 * np.pi * ff * n * t + rng.uniform(0, 6)) / n ** 1.5 for n in range(1, 5))
    env = np.minimum(1, t / .8) * np.minimum(1, (d - t) / 1.0)
    return (y * env[:, None] * g).astype(np.float32)


def jingle(g, n=6, spread=.03):
    out = np.zeros(int(.25 * SR))
    for _ in range(n):
        o = int(rng.uniform(0, spread) * SR); t = tt(.2); f = rng.uniform(4200, 9000)
        y = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.48 * t)) * np.exp(-t * rng.uniform(25, 45))
        out[o:o + len(y)] += y[: len(out) - o]
    out += flt(rng.standard_normal(len(out)), "high", 6000) * np.exp(-np.arange(len(out)) / SR * 40) * .4
    return (out * g / n).astype(np.float32)


# ---- melody: bars 1-4 + 13-16 of the chorus, then bars 3-4 again as a soft music-box coda ----
B4, A4, G4, C5, D5 = 71, 69, 67, 72, 74
MEL = [[(B4, 2), (B4, 2), (B4, 4)], [(B4, 2), (B4, 2), (B4, 4)], [(B4, 2), (D5, 2), (G4, 3), (A4, 1)], [(B4, 8)],
       [(C5, 2), (C5, 2), (C5, 2), (C5, 2)], [(C5, 2), (B4, 2), (B4, 2), (B4, 1), (B4, 1)], [(D5, 2), (D5, 2), (C5, 2), (A4, 2)], [(G4, 8)]]
CHORD = {"G": ([55, 59, 62, 67], 43, 50), "C": ([55, 60, 64, 67], 48, 43), "D7": ([54, 57, 60, 62], 50, 45)}
PROG = ["G", "G", "G", "G", "C", "G", "D7", "G"]
E8 = BEAT / 2
for i, (notes, ch) in enumerate(zip(MEL, PROG)):
    t0 = bar(i + 1); o = 0
    for m, n8 in notes:
        d = n8 * E8
        add(music, t0 + o * E8, bell(hz(m + 12), 1.4 + d), .30, -.15)
        add(music, t0 + o * E8, flute(hz(m), d * .92), .16, .1)
        o += n8
    voic, root, fifth = CHORD[ch]
    add(music, t0, bass(hz(root)), .34); add(music, t0 + 2 * BEAT, bass(hz(fifth)), .3)
    for b in (1, 3):
        for k, m in enumerate(voic):
            add(music, t0 + b * BEAT + k * .006, piano(hz(m)), .07, (-.3, -.1, .1, .3)[k])
    add(music, t0 - .1, pad([m + 12 for m in voic[:3]], BAR + .6, .022))
# final chord on the last G, held under the coda
add(music, bar(8) + 4 * E8 * 0, pad([67, 71, 74, 79], 5.3, .03))
CODA = bar(9)
for j, (notes) in enumerate(MEL[2:4]):
    o = 0
    for m, n8 in notes:
        add(music, CODA + j * BAR + o * E8, bell(hz(m + 24), 2.0), .13, .25 * (1 if o % 4 else -1))
        o += n8
add(music, CODA, bass(hz(43), 2.5), .22); add(music, CODA - .05, pad([55, 59, 62, 67, 71], TOTAL - CODA + .3, .03))
# sleigh bells: every eighth while the song plays, accents on the beat
t = M0
while t < bar(9) - .01:
    q = round((t - M0) / E8)
    add(music, t, jingle(.5 if q % 2 == 0 else .3), 1, .2 if q % 2 else -.2)
    t += E8
for k in range(14):                                   # crescendo in the intro
    add(music, .4 + k * E8 * 1.0, jingle(.06 + .25 * k / 14), 1, -.2 + .4 * (k % 2))
for k in range(16):                                   # sparse jingles in the coda
    add(music, CODA + k * E8 * 1.5, jingle(.18 * (1 - k / 16)), 1, .3 if k % 2 else -.3)
# intro: music box arpeggio over a warm pad, wind underneath
add(music, 0.0, pad([55, 59, 62, 67], 3.2, .03))
arp = [79, 83, 86, 91, 86, 83, 79, 83, 86, 91, 95]
for k, m in enumerate(arp):
    add(music, .12 + k * .22, bell(hz(m), 1.2), .07 + .06 * k / len(arp), (-.4, .4)[k % 2])
wind = flt(rng.standard_normal(at(3.0)), "band", [200, 900]).astype(np.float32)
add(music, 0, wind * np.minimum(1, tt(3.0)[:len(wind)] / .5) * np.clip((3.0 - tt(3.0)[:len(wind)]) / .6, 0, 1), .05)


# ---- sound design ----
def whoosh(t0, d, g, pan=0):
    t = tt(d); x = t / d; n = rng.standard_normal(len(t))
    y = (flt(n, "band", [250, 2500]) * (1 - x) + flt(n, "band", [1800, 9000]) * x) * np.sin(np.pi * x) ** 2
    add(sfx, t0, (y / (np.abs(y).max() + 1e-6) * g).astype(np.float32), pan=pan)


def boom(t0, g):
    t = tt(1.6); f = 70 * np.exp(-t * 2.5) + 36
    add(sfx, t0, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8) * g).astype(np.float32))


def chime(t0, g, base=72):
    for k, m in enumerate((base, base + 4, base + 7, base + 12, base + 16)):
        add(sfx, t0 + k * .05, bell(hz(m + 12), 2.2), g * (1 - k * .1), (-.3, .3)[k % 2])


def shimmer(t0, g, d=1.4):
    for _ in range(14):
        add(sfx, t0 + rng.uniform(0, d * .5), bell(rng.uniform(2500, 6500), .8), g / 6, rng.uniform(-.6, .6))


def popsnd(t0, g, f=620):
    t = tt(.16); add(sfx, t0, (np.sin(2 * np.pi * (f + 600 * np.exp(-t * 40)) * t) * np.exp(-t * 26) * g).astype(np.float32))


def ding(t0, g):
    add(sfx, t0, bell(hz(88), 1.0), g, .3); add(sfx, t0 + .09, bell(hz(95), 1.0), g * .7, .3)


def riser(t0, d, g):
    t = tt(d); x = t / d
    y = flt(rng.standard_normal(len(t)), "band", [500, 7000]) * x ** 2 + np.sin(2 * np.pi * np.cumsum(300 + 1500 * x ** 2) / SR) * .2 * x ** 2
    add(sfx, t0, (y * g).astype(np.float32))


riser(T["zoom"] - .2, T["B"] - T["zoom"] + .2, .25); whoosh(T["B"] - .4, .45, .35)
chime(T["B"], .16); boom(T["B"], .35); shimmer(T["B"], .12)
for a in T["ticks"]:
    add(sfx, a, bell(hz(96), .5), .1, .25); popsnd(a, .08, 900)
popsnd(T["ho"], .3, 520); shimmer(T["ho"], .1, .8)
for k in range(3):                                   # a little "ho ho ho" bounce on bells
    add(sfx, T["ho"] + .05 + k * .18, bell(hz(67 + 12 - k * 2), .8), .12)
popsnd(T["go"], .26, 600); ding(T["toast"], .16)
whoosh(T["C"] - .35, .45, .35); chime(T["C"], .1, 79)
for k in range(24):                                  # the sleigh passing, left to right
    pk = np.sin(np.pi * k / 24)
    add(sfx, T["C"] + .1 + k * .12, jingle(.35 * pk + .05, 8), 1, -.8 + 1.6 * k / 24)
whoosh(T["C"] + 1.0, 1.4, .12, .2)
for a in T["lights"]:
    add(sfx, a - .45, bell(hz(98), .6), .05, .2)
    for k, m in enumerate((84, 88, 91)):
        add(sfx, a + k * .04, bell(hz(m + 12), 1.0), .05, rng.uniform(-.4, .4))
whoosh(T["D"] - .35, .4, .3); boom(T["D"], .5); chime(T["D"], .2, 67); shimmer(T["D"] + .1, .18, 1.8)
popsnd(T["pop"], .28, 480); add(sfx, T["pop"] + .1, bell(hz(91), 1.0), .08)
shimmer(T["E"], .12); chime(T["E"] + .05, .07, 79)

# ---- mix ----
ir_t = tt(2.4)
ir = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.6) for _ in range(2)], 1).astype(np.float32)
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(music[:, c] + sfx[:, c] * .5, ir[:, c])[:NT] for c in range(2)], 1).astype(np.float32)
mix = music + sfx + wet * .28
tax = np.arange(NT) / SR
mix *= np.clip((TOTAL - tax) / .6, 0, 1)[:, None]
mix = mix[: int(TOTAL * SR)]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=disabled", "-ar", str(SR), OUT],
               input=np.clip(mix, -4, 4).astype(np.float32).tobytes(), check=True)
print("music done", round(len(mix) / SR, 2), "s")
