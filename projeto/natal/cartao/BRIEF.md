# Brief: cartão de Feliz Natal da família MRTI

Estilo: `livro-pop-up` (papel recortado pousando numa página creme), do repositório Felpborges/claude-video.
O motor é nosso, escrito do zero a partir da ficha do estilo. Só a cena é nova: uma casinha de papel com neve.

Objetivo: só desejar Feliz Natal, sem propaganda. Sem contatos, sem serviços, sem chamada para ação.

## Formato
- 1080 × 1920 (9:16, Reels e Stories), 20,0 s, 30 qps, sem loop. De 16,0 a 16,9 s o cartão se desmonta (cada camada cai, da frente para o fundo, power2.in); de 16,8 a 20,0 s entra a vinheta da logo enviada pelo cliente (brilho dourado em volta do brasão), encaixada com `python3 vinheta.py <quadros> <vinheta.mov>` e acelerada 1,4×. Paleta e logo da MRTI em tudo.
- Trilha: "Noite Feliz" (Franz Gruber, 1818, domínio público) em caixinha de música e piano, com sons de papel.
  Compassos 1–8 e o fecho (21–23), 3/4, semínima = 0,40 s, compasso = 1,20 s, melodia começa em 1,20 s.

## Palavras (no máximo 6 na tela ao mesmo tempo)
- Batida 1 (2,5 → 8,6 s): "Pra sua casa," / "sua família," (5 palavras)
- Batida 2 (8,6 s → fim): "Feliz" / "Natal!" e, pequeno, "da família MRTI" (5 palavras)
- Assinatura: etiqueta de presente de papel com o brasão da MRTI, pendurada num barbante (12,0 s).

## Paleta (tokens no topo do motor; cores da marca no lugar das do estilo)
- página creme `#F3EBDA`, neve `#FBF7EE`, areia `#E3CBA8`, sálvia `#9CB49A`, sálvia escura `#5E7F6A`,
  verde MRTI em papel `#24483A`, tinta `#2B2B2B`, luz da janela (papel) `#E9CB86`.
- Um acento só: vermelho de papel `#C4523E` (porta da casa, frutinhas do azevinho, laço da etiqueta).

## Tipo
- Cormorant Garamond itálico 600 (fonte da marca, no lugar da EB Garamond do estilo). Cada letra é papel e pousa com a própria sombra.
- 150 px na batida 1, 270 px na batida 2, 70 px na linha pequena. Texto pendurado na margem esquerda (x = 86).

## Batidas (tempo · o quê · duração · curva)
| Tempo | O que acontece | Duração | Curva |
|---|---|---|---|
| 0,0 / 0,3 / 0,6 | Três colinas pousam de baixo, do fundo para a frente | 0,8 s | back.out(1.2) |
| 0,8 / 1,0 / 1,15 | Pinheiros se levantam na dobra (−80° → 0°), como num livro pop-up | 0,7 s | back.out(1.2) |
| 1,2 | A casa sobe da dobra (escala vertical 0,55 → 1) | 0,8 s | back.out(1.2) |
| 1,6 / 1,9 / 2,2 | Três faixas de neve deslizam das laterais | 0,85 s | power3.out |
| 2,5 / 3,6 | Letras da batida 1, 0,045 s entre letras | 0,6 s por letra | back.out(1.2) |
| 4,8 | Azevinho gira do canto de cima (−105° → 0°) | 0,7 s | back.out(1.2) |
| 6,0 | As venezianas abrem e a janela acende (papel amarelo) | 0,5 s | power3.out |
| 6,4 → | Fumacinha de papel sobe da chaminé | contínuo | sine.inOut |
| 7,9 → 8,6 | Letras da batida 1 descolam e saem | 0,4 s por letra | power2.in |
| 8,6 / 9,6 | "Feliz" / "Natal!" pousam letra a letra | 0,6 s por letra | back.out(1.2) |
| 10,8 | "da família MRTI" | 0,6 s por letra | back.out(1.2) |
| 12,0 | A etiqueta com o brasão desce girando no barbante (−70° → 0°) | 0,9 s | back.out(1.2) |
| 13,0 → 15,4 | Respiração: colinas, casa e etiqueta levantam um pouco e assentam | 0,8–1,0 s cada | sine.inOut |

Durante todo o filme: flocos de papel caem devagar girando; câmera empurra 1,5 % × profundidade e balança 10 × 5 px.

## Proibido (sempre ligado)
Gradiente que muda de matiz · glow, bloom ou lens flare · movimento linear no que o olho acompanha · tudo
centralizado · nada cresce do zero (começa em 0,55 ou mais) · mais de 6 palavras · mais de uma cor de destaque ·
forma vetorial chapada sem sombra · borda geométrica perfeita · cor saturada · texto por cima da cena.
