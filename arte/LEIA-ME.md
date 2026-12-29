# Arte do Blender (visual novo)

Decidido pelo dono em 03/12/2026: toda a arte do jogo vai ser refeita no Blender e virar pixel art com o dobro de detalhe.
Enquanto a troca acontece, o visual novo é uma opção (ajuda ❓ → Visual: Clássico / Novo). O que ainda não tem desenho novo usa o antigo.

## Folha de estilo (o que não pode mudar entre um desenho e outro)
- **Dobro de detalhe:** cada pixel do jogo vira 2×2. O render sai 8× maior e o `pixelar.py` reduz para 2×.
- **Câmera ortográfica**, olhando de cima em 3/4: 18° para heróis e gente (o rosto aparece), 30° para bichos e cenário, 24° para chefes em pé altos.
- **Luz** de sol do alto à esquerda (a mesma dos desenhos antigos) e luz ambiente cinza.
- **3 tons por material** (paletas em `PAL`, no `pixelar.py`), sem degradê. Material novo = 3 cores novas em `PAL`.
- **Contorno escuro `#1b1320`** por fora e linhas internas onde uma peça fica na frente de outra.
- **Personagens (heróis, monstros, chefes, gente), desde 23/12/2026:** cada render tem também o **passe do relevo** (`'nor'`: a normal de cada ponto vista pela câmera, canais 5 a 7 do `.npz`). Com ele, o `pixelate` liga a **luz de borda** (a beirada virada para a direita e para trás acende um pouco) e o **contorno colorido** (o contorno e as linhas internas puxam a cor escura do material, mais claros do lado da luz), e o `empacotar.py` grava o relevo em `img/arte/relevo_<folha>.js`, que o jogo usa para a luz dos lampiões à noite (`js/47`). Render sem esse passe continua com o contorno de antes.
- **8 direções** (S, SE, E, NE, N, NO, O, SO) para quem anda, com 11 quadros cada (parado + 4 passos + as 6 ações de combate de `modelos/acoes.py`: prepara, golpe, apanha, caindo, caído e, por último, o rastro do golpe, S, da etapa 6; folha antiga com 10 quadros usa o golpe no lugar do rastro). Nas sombras, o `pixelar.py` puxa o tom escuro de cada material para o azul e o claro para o amarelo (`cor`, `HS`), menos nas cores-chave `R_*` e no que brilha sozinho (`SEM_HS`). Os quadros têm folga em volta (o golpe e a queda não podem sair do quadro: o roteiro avisa `AVISO borda`). Cenário: 1 direção, 1 quadro, com sombra no chão.
- **Tamanho na tela** igual ao do desenho antigo (chefes medidos na `scale` do `MDEF`).

## Como gerar (na nuvem: `pip install bpy pillow numpy`)
```
cd arte
python3 modelos/heroi_e_lobo.py --who lobo
python3 modelos/chefes.py --who wyrm    # e ossos, raposa
python3 modelos/cenario.py
python3 empacotar.py                     # junta tudo em img/arte/*.js
```
Os renders brutos ficam em `arte/render/` (fora do git). As folhas prontas (`img/arte/*.js`) vão para o git: o jogo não precisa do Blender.

## Desenho novo
1. Modele em `modelos/` (peças simples por roteiro, cada parte com um material de `PAL`).
2. Acrescente em `empacotar.py`, com o **mesmo nome do sprite antigo** (`SPR`): é ele que é trocado.
3. Rode o teste de fumaça: ele confere que todo desenho novo tem um antigo de mesmo nome e desenha sem erro.
