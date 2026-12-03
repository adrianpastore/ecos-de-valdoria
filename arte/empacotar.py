# Ecos de Valdoria — junta os renders do Blender (arte/render/*.npz) em folhas de imagens para o jogo (img/arte/*.js).
# Rode a partir da pasta arte/:  python3 empacotar.py
# Cada folha vira um .js com o PNG em base64 e a tabela de quadros (veja js/39-arte.js).
import numpy as np, base64, io, json, os
from PIL import Image, ImageDraw
from pixelar import pixelate

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']
RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, '..', 'img', 'arte')

def quadros_anim(npz, prefixo=''):
    """8 direções x 5 quadros (parado + 4 andando), na ordem direção*5 + passo"""
    d = np.load(npz); mats = list(d['mats'])
    return [Image.fromarray(pixelate(d['%s%s_%d' % (prefixo, dn, f)].astype(np.float32), mats, 4)) for dn in DIRS for f in range(5)]

def quadro_parado(npz, chave, sombra=None):
    d = np.load(npz); mats = list(d['mats_' + chave])
    im = Image.fromarray(pixelate(d[chave].astype(np.float32), mats, 4))
    if sombra:
        w, h = im.size; s = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).ellipse((w/2 - w*sombra, h-9, w/2 + w*sombra, h-1), fill=(0, 0, 0, 70))
        im = Image.alpha_composite(s, im)
    return [im]

def folha(nome, itens):
    """itens: [(sprite, quadros, pe, base, d, f)] -> img/arte/<nome>.js"""
    blocos = []
    for spr, qs, pe, base, d, f in itens:
        w, h = qs[0].size; c = f
        blocos.append((spr, qs, w, h, c, (len(qs)+c-1)//c, pe, base, d, f))
    W = max(b[2]*b[4] for b in blocos); H = sum(b[3]*b[5] for b in blocos)
    atlas = Image.new('RGBA', (W, H), (0, 0, 0, 0)); defs = {}; y = 0
    for spr, qs, w, h, c, rows, pe, base, d, f in blocos:
        for i, q in enumerate(qs): atlas.paste(q, ((i % c)*w, y + (i//c)*h))
        defs[spr] = dict(w=w, h=h, pe=round(pe, 2), base=base, d=d, f=f, x=0, y=y, c=c); y += h*rows
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, nome + '.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir dos modelos do Blender (arte/modelos). Não edite à mão.\n')
        fh.write("ARTE.grupo('%s','%s',%s);\n" % (nome, url, json.dumps(defs, separators=(',', ':'))))
    print(nome, atlas.size, '%d KB' % (len(url)//1024), list(defs))

R = lambda n: os.path.join(RAIZ, 'render', n)
# pe = margem (em pixels do mundo) entre os pés e a borda de baixo; base = escala do MDEF em que o desenho foi medido
folha('monstros', [
    ('lobo', quadros_anim(R('lobo.npz')), 3.6, 1, 8, 5),
    ('wyrm', quadros_anim(R('wyrm.npz')), 20*1.15, 1.6, 8, 5),
    ('senhorOssos', quadros_anim(R('ossos.npz')), 4*1.35, 1.7, 8, 5),
    ('raposaAnc', quadros_anim(R('raposa.npz')), 5*1.25, 1.5, 8, 5),
])
folha('cenario', [('tree1_%d' % k, quadro_parado(R('cenario.npz'), 'arvore%d' % k, .36), 2.6, 1, 1, 1) for k in range(4)] +
                 [('rock1_%d' % k, quadro_parado(R('cenario.npz'), 'pedra%d' % k, .42), 2.2, 1, 1, 1) for k in range(4)])
