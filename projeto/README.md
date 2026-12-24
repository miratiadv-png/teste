# MRTI · fontes das artes e vídeos

Arquivos-fonte para refazer ou ajustar as peças em `../artes/`.

| Pasta | Conteúdo |
|---|---|
| `brand/` | Brasão (`crest.png`) e logo completo (`lockup.png`) com fundo transparente |
| `fonts/` | Fontes da marca (Cormorant Garamond, Playfair Display, Inter, JetBrains Mono) |
| `post13/` | Carrossel "13º salário: 6 dúvidas" + story (`post.html`, render com `node render.js post.html out`) |
| `feriado/` | Aviso de feriado 20/11 (feed + story) |
| `natal/` | Aviso de recesso de Natal 23 a 25/12 (`natal.html`, render com `node render.js natal.html out`) e vídeo Feliz Natal de 20 s (`video.html` gravado com `node rec2.js video.html timeline.json frames 30 4`, trilha com `python3 music.py musica.wav`). Em `natal/cartao/`: cartão de papel pop-up de 20 s, só votos de Natal, com Papai Noel e vinheta da logo MRTI no fim (`index.html` gravado com `node rec2.js index.html timeline.json frames 30 4`, vinheta com `python3 vinheta.py frames vinheta.mov`, trilha "Noite Feliz" com `python3 trilha.py trilha.wav`). Em `natal/diretor/`: post de Natal com o diretor (`post.html`, render com `node shot.js post.html saida.png`) |
| `tropeiro/` | Tropeiro Reposição: story de Feliz Natal convertido em post 4:5 (`python3 story_para_post.py story-feliz-natal.png post.png`) |
| `screens/` | Vídeo "Cadê o dinheiro?": v2 (`full.html`), v4 serviço por serviço (`full4.html`), v5 com abertura nova do organograma (`full5.html`), capa da v4 (`capa4.html`, render com `node shot_capa.js capa4.html capa.png`) e prévia da abertura (`screens.html`) |
| `v5/` | Vídeos originais enviados (`src/`), transcrições, recortes usados (`clips.json`, `clips_v4.json`, `clips_v5.json`) e linhas do tempo (`timeline.json`, `timeline_v4.json`, `timeline_v5.json`) |
| `scripts/` | Transcrição, plano de cortes (`plan_screens.py`, `plan_v4.py`, `plan_v5.py`) e mixagem de áudio (`audio_screens.py`, `audio_v4.py`, `audio_v5.py`) |

Renderização (Playwright + ffmpeg): os HTML expõem `window.render(t)` e são gravados quadro a quadro.
