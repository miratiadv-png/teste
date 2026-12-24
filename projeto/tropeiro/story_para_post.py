"""Converte o story de Natal da Tropeiro Reposição (1080x1920) em post do feed (1080x1350, 4:5).

O fundo do story é uma cor lisa (42, 26, 18), então o post é montado com as próprias partes do story:
  - topo (linhas 0-600): a luz do canto, a borda de cima e os cantos;
  - laterais (linhas 600-1230): as bordas laterais, nas mesmas linhas, sem quebrar o tracejado;
  - base (linhas 1800-1920 do story): o site e a borda de baixo (1800 - 1230 = 570, múltiplo do passo 5 do tracejado);
  - conteúdo (logo, Feliz Natal e a frase, linhas 640-1460) sobe 400 px e é somado como diferença sobre o fundo,
    para não apagar a luz do canto onde a logo passa a ficar.

uso: python3 story_para_post.py story.png post.png
"""
import sys

import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.int32)
assert a.shape == (1920, 1080, 3), a.shape
C0 = np.array([42, 26, 18], np.int32)
assert (a[1500:1800, 60:1020] == C0).all(), 'fundo do story não é liso como esperado'

H, SOBE, LAT = 1350, 400, (60, 1020)
p = np.empty((H, 1080, 3), np.int32); p[:] = C0
p[0:600] = a[0:600]                                   # topo com a luz e a borda
p[600:1230, :LAT[0]] = a[600:1230, :LAT[0]]           # bordas laterais
p[600:1230, LAT[1]:] = a[600:1230, LAT[1]:]
p[1230:H] = a[1800:1920]                              # site e borda de baixo
y0, y1 = 640, 1460                                    # conteúdo
p[y0 - SOBE:y1 - SOBE, LAT[0]:LAT[1]] += a[y0:y1, LAT[0]:LAT[1]] - C0
Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).save(out)
print('post salvo', out, (1080, H))
