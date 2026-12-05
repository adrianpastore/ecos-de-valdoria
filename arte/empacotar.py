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

def folha_herois(cls):
    """corpo e peças da classe, cada um em 8 direções x 5 quadros -> img/arte/herois_<cls>.js (ARTE.camadas)"""
    npz = R('herois_%s.npz' % cls)
    if not os.path.exists(npz): return
    d = np.load(npz); mats = list(d['mats']); pecas = list(d['pecas'])
    blocos = {}
    for p in pecas:
        blocos[p] = [pixelate(d['%s|%s_%d' % (p, dn, f)].astype(np.float32), mats, 4) for dn in DIRS for f in range(5)]
    h, w = blocos[pecas[0]][0].shape[:2]; PC = 4; cw, ch = w*5, h*8
    rows = (len(pecas)+PC-1)//PC; atlas = Image.new('RGBA', (cw*PC, ch*rows), (0, 0, 0, 0)); defs = {}
    def prof(p, dn):  # profundidade mediana do que aparece (para saber se a arma fica atrás do corpo)
        a = d['%s|%s_0' % (p, dn)].astype(np.float32); m = a[..., 2] > .5
        return float(np.median(a[..., 4][m])) if m.any() else 0
    for n, p in enumerate(pecas):
        ox, oy = (n % PC)*cw, (n//PC)*ch
        for i, q in enumerate(blocos[p]): atlas.paste(Image.fromarray(q), (ox + (i % 5)*w, oy + (i//5)*h))
        key = 'corpo:'+cls if p == 'corpo' else p
        defs[key] = dict(x=ox, y=oy)
        if p.startswith('arma:'): defs[key]['tr'] = [1 if prof(p, dn) > prof('corpo', dn) + 0.4 else 0 for dn in DIRS]
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    info = dict(w=w, h=h, c=5, pe=3.0)
    with open(os.path.join(SAIDA, 'herois_%s.js' % cls), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir de arte/modelos/herois.py. Não edite à mão.\n')
        fh.write("ARTE.camadas('herois_%s','%s',%s,%s);\n" % (cls, url, json.dumps(info), json.dumps(defs, separators=(',', ':'))))
    print('herois_'+cls, atlas.size, '%d KB' % (len(url)//1024), len(defs), 'camadas')

R = lambda n: os.path.join(RAIZ, 'render', n)
# pe = margem (em pixels do mundo) entre os pés e a borda de baixo; base = escala do MDEF em que o desenho foi medido
import sys
if '--herois' in sys.argv:
    for c in ('guerreiro', 'mago', 'arqueira'): folha_herois(c)
    sys.exit()
# monstros comuns de arte/modelos/monstros.py: (sprite, pe = MARGIN do modelo)
# uma folha por região (folhas muito altas falham em alguns celulares); cada uma vira img/arte/monstros_<região>.js
COMUNS = {'valdor': [('slime', 2), ('esporinho', 2), ('esporov', 2), ('esquilo', 2.5), ('verme', 5), ('aranha', 3),
                     ('esqueleto', 2.2), ('orc', 2.2), ('golem', 2.4), ('mimico', 2.4)],
           'pinheiral': [('salgueiro', 2.4), ('salgueiroA', 2.4), ('guaxinim', 2.5), ('raposa', 2.5), ('jiboia', 5),
                         ('pegrande', 2.4), ('lanterna', 2), ('duende', 2.2), ('totem', 2.2)],
           'caverna': [('esqArq', 2.2), ('morcego', 2), ('zumbi', 2.2)],
           'deserto': [('lagarto', 3), ('abutre', 2), ('cacto', 2.2), ('chacal', 2.5), ('escorpiao', 3.5), ('serpente', 2.4),
                       ('escaravelho', 3.5), ('saqueador', 2.2), ('besouroT', 4.5), ('mumia', 2.2), ('sentinela', 2.2), ('sacerdote', 2.2)],
           'porto': [('caranguejo', 3), ('gaivota', 2), ('aguaviva', 2), ('corsario', 2.2), ('polvo', 3)],
           'altaforja': [('cabra', 2.5), ('loboN', 2.5), ('ursoB', 2.5), ('gaviao', 2), ('nevasca', 2)],
           'arquivo': [('grimorio', 2), ('fagulha', 1.5), ('sentinelaR', 2.4), ('aprendiz', 2.2), ('ecoF', 2)],
           # chefes: (sprite, pe, base = escala do MDEF, render); o clone do Mestre usa o mesmo desenho
           'chefes': [('mestreMasc', 3, 1.3), ('mascaraClone', 3, 1.3, 'mestreMasc'), ('totemAnciao', 3, 1.25),
                      ('reiSethkar', 3, 1.5), ('ozren', 3, 1.5)]}
def monstros():
    folha('monstros', [
    ('lobo', quadros_anim(R('lobo.npz')), 3.6, 1, 8, 5),
    ('wyrm', quadros_anim(R('wyrm.npz')), 20*1.15, 1.6, 8, 5),
    ('senhorOssos', quadros_anim(R('ossos.npz')), 4*1.35, 1.7, 8, 5),
    ('raposaAnc', quadros_anim(R('raposa.npz')), 5*1.25, 1.5, 8, 5),
    ])
    for reg, lista in COMUNS.items():
        itens = []
        for e in lista:
            n, pe = e[0], e[1]; base = e[2] if len(e) > 2 else 1; arq = R((e[3] if len(e) > 3 else n) + '.npz')
            if os.path.exists(arq): itens.append((n, quadros_anim(arq), pe, base, 8, 5))
        folha('monstros_' + reg, itens)
if '--monstros' in sys.argv: monstros(); sys.exit()
# construções e enfeites do mapa (arte/modelos/construcoes.py): uma folha por cidade; (sprite, pe = MARGIN do modelo)
CONSTR = {'valdor': [('house0', 1.5), ('house3', 1.5), ('house4', 1.5), ('house5', 1.5), ('house6', 1.5), ('casaElara', 1.5),
                     ('ferraria', 1.5), ('guilda', 2), ('torre', 1.5), ('muroH', 1.5), ('muroV', 1.5), ('banca', 1.5), ('banca2', 1.5),
                     ('lampiao', 1.5), ('fountain', 1.5), ('poco', 1.5)] + [('arco%s_pedra_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'pinheiral': [('tree%d_%d' % (t, v), 1.5) for t in (5, 6) for v in range(4)] + [('tree13_0', 1.5), ('tree13_1', 1.5)] + [(n, 1.5) for n in ('cabana1', 'cabana2', 'ferrariaR', 'cabanaKaya', 'torreM', 'paliH', 'paliV', 'alvo', 'lenha', 'varalPeles')] + [('guilda2', 2)] + [('arco%s_madeira_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'arcadia': [(n, 1.5) for n in ('arcCasa1', 'arcCasa2', 'ferrariaA', 'muroHA', 'torreA', 'paredeRuna', 'runa')] + [('guilda3', 2), ('torreMagos', 2), ('arcoH_arcana_3', 1.5), ('arcoH_arcana_4', 1.5)],
          'sahrem': [(n, 1.5) for n in ('deserto1', 'deserto2', 'deserto3', 'ferrariaD', 'tenda1', 'tenda2', 'obelisco', 'muroHD', 'muroVD', 'torreD', 'tree11_0', 'palma2', 'tree11_1', 'tree11_2', 'tree11_3', 'colunaT')] + [('guilda4', 2), ('piramide', 2)] + [('arco%s_arenito_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'porto': [(n, 1.5) for n in ('portoCasa1', 'portoCasa2', 'portoCasa3', 'ferrariaP', 'farol', 'navio', 'barco', 'naufragio', 'ancora', 'caixotes', 'redes', 'bancaPeixe')] + [('guilda5', 2)],
          'altaforja': [(n, 1.5) for n in ('forjaCasa1', 'forjaCasa2', 'forjaCasa3', 'ferrariaM', 'minaSelada', 'braseiro', 'bigornaG', 'muroHG', 'muroVG', 'torreG')] + [('tree14_%d' % v, 1.5) for v in range(4)] + [('guilda6', 2), ('grandeForja', 2)] + [('arco%s_granito_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'interiores': [(n, 1.5) for n in ('barril', 'mesa', 'mural', 'prateleira', 'balcao', 'estante', 'mesaCristal', 'bigorna', 'forja',
                                            'cristal', 'armeiro', 'lareira', 'mesaFlechas')]}
def quadro_um(npz):
    d = np.load(npz); return [Image.fromarray(pixelate(d['S_0'].astype(np.float32), list(d['mats']), 4))]
def construcoes():
    for cid, lista in CONSTR.items():
        itens = [(n, quadro_um(R('c_%s.npz' % n)), pe, 1, 1, 1) for n, pe in lista if os.path.exists(R('c_%s.npz' % n))]
        folha('construcoes_' + cid, itens)
def cenario():
    folha('cenario', [('tree%d_%d' % (t, k), quadro_parado(R('cenario.npz'), 'arvore%d' % k, .36), 2.6, 1, 1, 1) for t in (0, 1) for k in range(4)] +
                     [('rock1_%d' % k, quadro_parado(R('cenario.npz'), 'pedra%d' % k, .42), 2.2, 1, 1, 1) for k in range(4)] +
                     [('tree13_%d' % k, quadro_parado(R('cenario.npz'), 'arvore%d' % (k - 1), .36), 2.6, 1, 1, 1) for k in (2, 3)] +
                     [('rock%d_%d' % (t, k), quadro_parado(R('cenario.npz'), 'pedra%d' % k, .42), 2.2, 1, 1, 1) for t in (13, 14) for k in range(4)])
# gente das cidades (arte/modelos/gente.py): todos numa folha em grade (folha alta demais falha em alguns celulares)
def gente():
    nomes = sorted(f[2:-4] for f in os.listdir(os.path.join(RAIZ, 'render')) if f.startswith('g_') and f.endswith('.npz'))
    if not nomes: return
    ims = [quadro_um(R('g_%s.npz' % n))[0] for n in nomes]; w, h = ims[0].size; C = 10
    atlas = Image.new('RGBA', (w*C, h*((len(ims)+C-1)//C)), (0, 0, 0, 0)); defs = {}
    for i, (n, im) in enumerate(zip(nomes, ims)):
        x, y = (i % C)*w, (i//C)*h; atlas.paste(im, (x, y)); defs[n] = dict(w=w, h=h, pe=3.0, base=1, d=1, f=1, x=x, y=y, c=1)
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    with open(os.path.join(SAIDA, 'gente.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir de arte/modelos/gente.py. Não edite à mão.\n')
        fh.write("ARTE.grupo('gente','%s',%s);\n" % (url, json.dumps(defs, separators=(',', ':'))))
    print('gente', atlas.size, '%d KB' % (len(url)//1024), len(defs))
if '--gente' in sys.argv: gente(); sys.exit()
if '--construcoes' in sys.argv: construcoes(); cenario(); sys.exit()
monstros()
construcoes(); cenario(); gente()
for c in ('guerreiro', 'mago', 'arqueira'): folha_herois(c)
