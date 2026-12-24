"""Encaixa a vinheta da logo MRTI (vídeo enviado pelo cliente, 736x400, brilho dourado em volta do brasão)
no fim do cartão, sobre a página verde: fundo da vinheta zerado e mistura em tela (screen), com bordas suavizadas.

uso: python3 vinheta.py <pasta_quadros> <vinheta.mov> [t0=16.8] [velocidade=1.4]
Reescreve no lugar os quadros f_XXXXX.jpg a partir de t0.
"""
import glob
import os
import subprocess
import sys

import numpy as np
from PIL import Image

pasta, mov = sys.argv[1], sys.argv[2]
T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 16.8
VEL = float(sys.argv[4]) if len(sys.argv) > 4 else 1.4
FPS, W, H = 30, 1080, 1920
ESC = 1.45                       # 736x400 -> 1067x580
CY = 930                         # centro vertical da logo na tela
quadros = sorted(glob.glob(os.path.join(pasta, 'f_*.jpg')))
i0 = int(round(T0 * FPS))
n = len(quadros) - i0
cw, ch = int(736 * ESC) // 2 * 2, int(400 * ESC) // 2 * 2

# quadros da vinheta já acelerados e no tamanho final
cmd = ['ffmpeg', '-v', 'error', '-i', mov, '-t', str(n / FPS * VEL + .2),
       '-vf', f'setpts=PTS/{VEL},fps={FPS},scale={cw}:{ch}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
raw = subprocess.run(cmd, capture_output=True, check=True).stdout
clip = np.frombuffer(raw, np.uint8).reshape(-1, ch, cw, 3)

# máscara: elipse com borda macia, para o retângulo da vinheta sumir na página
yy, xx = np.mgrid[:ch, :cw]
d = np.sqrt(((xx - cw / 2) / (cw * .5)) ** 2 + ((yy - ch / 2) / (ch * .5)) ** 2)
mascara = np.clip((1.0 - d) / .22, 0, 1) ** 1.5
PRETO = np.array([19, 26, 19], np.float32)    # tom do fundo da vinheta no centro: vira zero

def ease3(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3

for k in range(n):
    t = k / FPS
    f = clip[min(k, len(clip) - 1)].astype(np.float32)
    f = np.clip((f - PRETO) * 255 / (255 - PRETO), 0, 255)
    entra = ease3(t / .45)
    esc = .94 + .06 * entra
    if esc != 1:
        im = Image.fromarray(f.astype(np.uint8)).resize((int(cw * esc), int(ch * esc)), Image.LANCZOS)
        g = np.zeros_like(f); a = np.asarray(im, np.float32)
        oy, ox = (ch - a.shape[0]) // 2, (cw - a.shape[1]) // 2
        g[oy:oy + a.shape[0], ox:ox + a.shape[1]] = a; f = g
    f = f / 255 * (mascara * entra)[..., None]
    p = quadros[i0 + k]
    base = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255
    y0, x0 = CY - ch // 2, (W - cw) // 2
    reg = base[y0:y0 + ch, x0:x0 + cw]
    base[y0:y0 + ch, x0:x0 + cw] = 1 - (1 - reg) * (1 - f)
    Image.fromarray((base * 255 + .5).astype(np.uint8)).save(p, quality=95)
print('vinheta aplicada em', n, 'quadros a partir de', T0, 's')
