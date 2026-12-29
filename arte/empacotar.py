# Ecos de Valdoria — junta os renders do Blender (arte/render/*.npz) em folhas de imagens para o jogo (img/arte/*.js).
# Rode a partir da pasta arte/:  python3 empacotar.py
# Cada folha vira um .js com o PNG em base64 e a tabela de quadros (veja js/39-arte.js).
import numpy as np, base64, io, json, os
from PIL import Image, ImageDraw
from pixelar import pixelate, PAL, TH_M

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']
RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, '..', 'img', 'arte')

def nquadros(d, prefixo=''):
    """5 (parado + 4 andando), 10 (mais as ações de arte/modelos/acoes.py: preparar, golpe, golpe sofrido, caindo, caído)
    ou 11 (mais o rastro do golpe, S, da etapa 6)"""
    return 11 if '%sS_10' % prefixo in d.files else 10 if '%sS_9' % prefixo in d.files else 5
def px(a, mats):
    """um quadro pixelado; se o render tem o passe do relevo, a imagem leva junto o relevo (.nm) para a luz da noite"""
    a = a.astype(np.float32)
    if a.shape[-1] < 8: return Image.fromarray(pixelate(a, mats, 4))
    o, n = pixelate(a, mats, 4, nor=True); im = Image.fromarray(o); im.nm = Image.fromarray(n); return im
def png(atlas):
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
def relevo(nome, natlas):
    """o relevo de uma folha vai num arquivo à parte (img/arte/relevo_<nome>.js), que o jogo só carrega quando anoitece (47)"""
    url = png(natlas)
    with open(os.path.join(SAIDA, 'relevo_' + nome + '.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py: o relevo (normal em RGB) da folha %s, para a luz dos lampiões à noite. Não edite à mão.\n' % nome)
        fh.write("ARTE.relevoFolha('%s','%s');\n" % (nome, url))
    print('  relevo_' + nome, '%d KB' % (len(url)//1024))
def quadros_anim(npz, prefixo=''):
    """8 direções x 5 ou 10 quadros, na ordem direção*f + quadro"""
    d = np.load(npz); mats = list(d['mats']); nf = nquadros(d, prefixo)
    return [px(d['%s%s_%d' % (prefixo, dn, f)], mats) for dn in DIRS for f in range(nf)]

def quadro_parado(npz, chave, sombra=None, ren=None):
    d = np.load(npz); mats = [ren.get(m, m) if ren else m for m in d['mats_' + chave]]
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
    nat = Image.new('RGBA', (W, H), (0, 0, 0, 0)) if any(hasattr(b[1][0], 'nm') for b in blocos) else None
    for spr, qs, w, h, c, rows, pe, base, d, f in blocos:
        for i, q in enumerate(qs):
            atlas.paste(q, ((i % c)*w, y + (i//c)*h))
            if nat and hasattr(q, 'nm'): nat.paste(q.nm, ((i % c)*w, y + (i//c)*h))
        defs[spr] = dict(w=w, h=h, pe=round(pe, 2), base=base, d=d, f=f, x=0, y=y, c=c); y += h*rows
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, nome + '.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir dos modelos do Blender (arte/modelos). Não edite à mão.\n')
        fh.write("ARTE.grupo('%s','%s',%s);\n" % (nome, url, json.dumps(defs, separators=(',', ':'))))
    print(nome, atlas.size, '%d KB' % (len(url)//1024), list(defs))
    if nat: relevo(nome, nat)

def folha_herois(cls, sexo=None):
    """corpo e peças da classe, cada um em 8 direções x 5 quadros -> img/arte/herois_<cls>.js (ARTE.camadas)"""
    nome = 'herois_%s' % cls + ('_' + sexo if sexo else '')  # com sexo: só o corpo da outra versão (herois.py --sexo)
    npz = R(nome + '.npz')
    if not os.path.exists(npz): return
    d = np.load(npz); mats = list(d['mats']); pecas = list(d['pecas']); nf = nquadros(d, 'corpo|')
    blocos = {}
    for p in pecas:
        blocos[p] = [px(d['%s|%s_%d' % (p, dn, f)], mats) for dn in DIRS for f in range(nf)]
    w, h = blocos[pecas[0]][0].size; PC = 4; cw, ch = w*nf, h*8
    rows = (len(pecas)+PC-1)//PC; atlas = Image.new('RGBA', (cw*PC, ch*rows), (0, 0, 0, 0)); defs = {}
    nat = Image.new('RGBA', atlas.size, (0, 0, 0, 0)) if hasattr(blocos[pecas[0]][0], 'nm') else None
    def prof(p, dn):  # profundidade mediana do que aparece (para saber se a arma fica atrás do corpo)
        a = d['%s|%s_0' % (p, dn)].astype(np.float32); m = a[..., 2] > .5
        return float(np.median(a[..., 4][m])) if m.any() else 0
    for n, p in enumerate(pecas):
        ox, oy = (n % PC)*cw, (n//PC)*ch
        for i, q in enumerate(blocos[p]):
            atlas.paste(q, (ox + (i % nf)*w, oy + (i//nf)*h))
            if nat: nat.paste(q.nm, (ox + (i % nf)*w, oy + (i//nf)*h))
        key = (p+':'+cls+(':'+sexo if sexo else '')) if p in ('corpo', 'cabelo') else p
        defs[key] = dict(x=ox, y=oy)
        if p.startswith('arma:'): defs[key]['tr'] = [1 if prof(p, dn) > prof('corpo', dn) + 0.4 else 0 for dn in DIRS]
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    info = dict(w=w, h=h, c=nf, f=nf, pe=3.0)
    with open(os.path.join(SAIDA, nome + '.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir de arte/modelos/herois.py. Não edite à mão.\n')
        fh.write("ARTE.camadas('%s','%s',%s,%s);\n" % (nome, url, json.dumps(info), json.dumps(defs, separators=(',', ':'))))
    print(nome, atlas.size, '%d KB' % (len(url)//1024), len(defs), 'camadas')
    if nat: relevo(nome, nat)

R = lambda n: os.path.join(RAIZ, 'render', n)
# pe = margem (em pixels do mundo) entre os pés e a borda de baixo; base = escala do MDEF em que o desenho foi medido
import sys
if '--corpos' in sys.argv:  # só os corpos da outra versão de cada classe (Guerreira, Maga, Arqueiro)
    for c, sx in (('guerreiro', 'f'), ('mago', 'f'), ('arqueira', 'm')): folha_herois(c, sx)
    sys.exit()
if '--herois' in sys.argv:
    for c in ('guerreiro', 'mago', 'arqueira'): folha_herois(c)
    for c, sx in (('guerreiro', 'f'), ('mago', 'f'), ('arqueira', 'm')): folha_herois(c, sx)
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
           'gruta': [('enguia', 5), ('marujoF', 2.2), ('coralV', 2.4), ('eremita', 4.5)],
           'mina': [('ratazana', 2.5), ('mineiroA', 2.2), ('besouroP', 3.5), ('escoria', 2), ('sentinelaF', 2.4)],
           # chefes: (sprite, pe, base = escala do MDEF, render); o clone do Mestre usa o mesmo desenho
           'chefes': [('mestreMasc', 3, 1.3), ('mascaraClone', 3, 1.3, 'mestreMasc'), ('totemAnciao', 3, 1.25),
                      ('reiSethkar', 3, 1.5), ('ozren', 3, 1.5), ('korvath', 9, 1.6), ('morvane', 3, 1.5)]}
ALTMAX = 4600
def monstros():
    def um(n, arq, pe, base):
        q = quadros_anim(R(arq)); return (n, q, pe, base, 8, len(q)//8)
    folha('monstros', [um('lobo', 'lobo.npz', 3.6, 1), um('wyrm', 'wyrm.npz', 20*1.15, 1.6),
                       um('senhorOssos', 'ossos.npz', 4*1.35, 1.7), um('raposaAnc', 'raposaAnc.npz', 5*1.25, 1.5)])
    for reg, lista in COMUNS.items():
        itens = []
        for e in lista:
            n, pe = e[0], e[1]; base = e[2] if len(e) > 2 else 1; arq = R((e[3] if len(e) > 3 else n) + '.npz')
            if os.path.exists(arq): q = quadros_anim(arq); itens.append((n, q, pe, base, 8, len(q)//8))
        # folha alta demais falha em alguns celulares: passou de ALTMAX, continua em monstros_<região>2, 3…
        partes, alt = [[]], 0
        for it in itens:
            h = it[1][0].size[1]*8
            if partes[-1] and alt + h > ALTMAX: partes.append([]); alt = 0
            partes[-1].append(it); alt += h
        for i, pt in enumerate(partes): folha('monstros_' + reg + (str(i + 1) if i else ''), pt)
if '--monstros' in sys.argv: monstros(); sys.exit()
# a montaria do herói (js/49-montaria.js): o cavalo de arte/modelos/monstros.py --who cavalo
if '--montaria' in sys.argv: folha('montaria', [('cavalo', quadros_anim(R('cavalo.npz')), 2.4, 1, 8, 10)]); sys.exit()
# construções e enfeites do mapa (arte/modelos/construcoes.py): uma folha por cidade; (sprite, pe = MARGIN do modelo)
ITC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'itens_cores.json')))
CONSTR = {'valdor': [('house0', 1.5), ('house3', 1.5), ('house4', 1.5), ('house5', 1.5), ('house6', 1.5), ('casaElara', 1.5),
                     ('ferraria', 1.5), ('guilda', 2), ('torre', 1.5), ('muroH', 1.5), ('muroV', 1.5), ('banca', 1.5), ('banca2', 1.5),
                     ('lampiao', 1.5), ('fountain', 1.5), ('poco', 1.5)] + [('arco%s_pedra_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'pinheiral': [('tree%d_%d' % (t, v), 1.5) for t in (5, 6) for v in range(4)] + [('tree13_0', 1.5), ('tree13_1', 1.5)] + [(n, 1.5) for n in ('cabana1', 'cabana2', 'ferrariaR', 'cabanaKaya', 'torreM', 'paliH', 'paliV', 'alvo', 'lenha', 'varalPeles')] + [('guilda2', 2)] + [('arco%s_madeira_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'arcadia': [(n, 1.5) for n in ('arcCasa1', 'arcCasa2', 'ferrariaA', 'muroHA', 'torreA', 'paredeRuna', 'runa')] + [('guilda3', 2), ('torreMagos', 2), ('arcoH_arcana_3', 1.5), ('arcoH_arcana_4', 1.5)],
          'sahrem': [(n, 1.5) for n in ('deserto1', 'deserto2', 'deserto3', 'ferrariaD', 'tenda1', 'tenda2', 'obelisco', 'muroHD', 'muroVD', 'torreD', 'tree11_0', 'palma2', 'tree11_1', 'tree11_2', 'tree11_3', 'colunaT')] + [('guilda4', 2), ('piramide', 2)] + [('arco%s_arenito_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'porto': [(n, 1.5) for n in ('portoCasa1', 'portoCasa2', 'portoCasa3', 'ferrariaP', 'farol', 'navio', 'barco', 'naufragio', 'ancora', 'caixotes', 'redes', 'bancaPeixe', 'grutaMar')] + [('guilda5', 2)],
          'altaforja': [(n, 1.5) for n in ('forjaCasa1', 'forjaCasa2', 'forjaCasa3', 'ferrariaM', 'minaSelada', 'minaAberta', 'braseiro', 'bigornaG', 'muroHG', 'muroVG', 'torreG')] + [('tree14_%d' % v, 1.5) for v in range(4)] + [('guilda6', 2), ('grandeForja', 2)] + [('arco%s_granito_%d' % (o, n), 1.5) for o, ns in (('H', (3, 4)), ('V', (3, 4, 5))) for n in ns],
          'loot': [(n, 1.5) for n in ['chest%d' % t for t in range(1, 5)] + ['chesto%d' % t for t in range(1, 5)] + ['bag%d' % r for r in range(5)] + ['coin', 'pothp', 'potmp']],
          **{'itens_%s%d' % (t, i + 1): [(n, 1.5) for n in L[i*36:(i + 1)*36]] for t, L in (('mat', ['mat_' + k for k in ITC['m']]), ('con', ['con_' + k for k in ITC['c']])) for i in range((len(L) + 35)//36)},
          'itens_aneis': [('anel_%d' % i, 1.5) for i in range(6)],
          'campos': [(n, 1.5) for n in ('pillar', 'pillar2', 'dead', 'estalagmite', 'urna', 'colunaR', 'livros', 'escora', 'carrinho', 'coral', 'destrocos')],
          'interiores': [(n, 1.5) for n in ('barril', 'mesa', 'mural', 'prateleira', 'balcao', 'estante', 'mesaCristal', 'bigorna', 'forja',
                                            'cristal', 'armeiro', 'lareira', 'mesaFlechas')]}
def quadro_um(npz):
    d = np.load(npz); return [Image.fromarray(pixelate(d['S_0'].astype(np.float32), list(d['mats']), 4))]
def construcoes():
    for cid, lista in CONSTR.items():
        itens = [(n, quadro_um(R('c_%s.npz' % n)), pe, 1, 1, 1) for n, pe in lista if os.path.exists(R('c_%s.npz' % n))]
        folha('construcoes_' + cid, itens)
# cores de cada tema, as mesmas do desenho antigo (TPAL e RPAL, no 01 e nas cidades): as árvores e pedras do cenario.npz trocam de cor
TPAL = {2: ('#384826', '#566b36', '#7a8f4a', '#43352a', '#5e4a36'), 3: ('#7a3a1c', '#b86a2a', '#e0a040', '#4a3222', '#6a4a32'),
        4: ('#2a1c16', '#4a3228', '#6a4a3a', '#2a1e18', '#3a2a22'), 13: ('#3a6a3a', '#6a9a48', '#a8cc6a', '#5e4428', '#8a6a42')}
RPAL = {0: ('#6e6a63', '#a29d94', '#d0ccc4', None), 2: ('#4a4a40', '#707062', '#9c9c8a', ('#44602e', '#5f7a3c')), 3: ('#867452', '#bca87c', '#e4d4a8', None),
        4: ('#3c2a24', '#62483e', '#8e6e5e', None), 5: ('#64605a', '#96918a', '#c8c4bc', ('#3e7a44', '#5a9a52')), 6: ('#64605a', '#96918a', '#c8c4bc', ('#3e7a44', '#5a9a52')),
        7: ('#463a32', '#64564a', '#8a7a6a', None), 11: ('#9a7a4e', '#cfb07a', '#f0dcae', None), 13: ('#5e6464', '#8e9494', '#c4c8c8', ('#2e6a50', '#4a8a6a')),
        14: ('#5a5e6a', '#8a8e9c', '#c8ccd8', ('#c8d4e4', '#ffffff'))}
def clareia(h, f=1.35):
    c = [min(255, int(int(h[i:i + 2], 16)*f)) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(c)
def ren_arvore(t):
    d, m, l, t2, t1 = TPAL[t]; PAL['folha_t%d' % t] = [d, m, l]; PAL['tronco_t%d' % t] = [t2, t1, clareia(t1)]; TH_M['folha_t%d' % t] = TH_M['folha']
    return {'folha': 'folha_t%d' % t, 'tronco': 'tronco_t%d' % t}
def ren_pedra(t):
    d, m, l, g = RPAL[t]; PAL['pedra_t%d' % t] = [d, m, l]
    PAL['musgo_t%d' % t] = [g[0], g[1], clareia(g[1], 1.25)] if g else [d, m, l]; TH_M['musgo_t%d' % t] = TH_M['musgo']
    return {'pedra': 'pedra_t%d' % t, 'musgo': 'musgo_t%d' % t}
def cenario():
    folha('cenario', [('tree%d_%d' % (t, k), quadro_parado(R('cenario.npz'), 'arvore%d' % k, .36), 2.6, 1, 1, 1) for t in (0, 1) for k in range(4)] +
                     [('rock1_%d' % k, quadro_parado(R('cenario.npz'), 'pedra%d' % k, .42), 2.2, 1, 1, 1) for k in range(4)] +
                     [('tree13_%d' % k, quadro_parado(R('cenario.npz'), 'arvore%d' % (k - 1), .36, ren_arvore(13)), 2.6, 1, 1, 1) for k in (2, 3)] +
                     [('tree%d_%d' % (t, k), quadro_parado(R('cenario.npz'), 'arvore%d' % k, .36, ren_arvore(t)), 2.6, 1, 1, 1) for t in (2, 3, 4) for k in range(4)] +
                     [])
    # pedras de cada tema numa folha à parte (folha alta demais falha em alguns celulares)
    folha('cenario_pedras', [('rock%d_%d' % (t, k), quadro_parado(R('cenario.npz'), 'pedra%d' % k, .42, ren_pedra(t)), 2.2, 1, 1, 1) for t in sorted(RPAL) for k in range(4)])
# gente das cidades (arte/modelos/gente.py): uma linha por pessoa, com 5 direções (S, SE, E, O, SO) x 6 quadros
# (parado, respirando, 2 de conversa, 2 do ofício); o jogo escolhe o quadro no 45 (npcQuadro)
def gente():
    nomes = sorted(f[2:-4] for f in os.listdir(os.path.join(RAIZ, 'render')) if f.startswith('g_') and f.endswith('.npz'))
    if not nomes: return
    linhas = []
    for n in nomes:
        d = np.load(R('g_%s.npz' % n)); mats = list(d['mats'])
        linhas.append([px(d['%s_%d' % (dn, k)], mats) for dn in ('S', 'SE', 'E', 'O', 'SO') for k in range(6)])
    w, h = linhas[0][0].size; C = 30
    atlas = Image.new('RGBA', (w*C, h*len(nomes)), (0, 0, 0, 0)); defs = {}
    nat = Image.new('RGBA', atlas.size, (0, 0, 0, 0)) if all(hasattr(l[0], 'nm') for l in linhas) else None
    for r, (n, ims) in enumerate(zip(nomes, linhas)):
        for i, im in enumerate(ims):
            atlas.paste(im, (i*w, r*h))
            if nat: nat.paste(im.nm, (i*w, r*h))
        defs[n] = dict(w=w, h=h, pe=3.0, base=1, d=5, f=6, x=0, y=r*h, c=C, npc=1)
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    with open(os.path.join(SAIDA, 'gente.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir de arte/modelos/gente.py. Não edite à mão.\n')
        fh.write("ARTE.grupo('gente','%s',%s);\n" % (url, json.dumps(defs, separators=(',', ':'))))
    print('gente', atlas.size, '%d KB' % (len(url)//1024), len(defs))
    if nat: relevo('gente', nat)
if '--gente' in sys.argv: gente(); sys.exit()
# retratos das conversas (js/51-retratos.js): gente.py --who <pessoa> --retrato; um quadro 48×48 por pessoa, ret_<sprite>, em grade de 8
def retratos():
    import re
    nomes = re.findall(r"^ '(\w+)': dict", open(os.path.join(RAIZ, 'modelos', 'gente.py')).read().split('GENTE = {')[1], re.M)
    qs = []
    for n in nomes:
        f = R('r_%s.npz' % n)
        if os.path.exists(f): d = np.load(f); qs.append((n, Image.fromarray(pixelate(d['R'].astype(np.float32), list(d['mats']), 4))))
    w, h = qs[0][1].size; C = 8; atlas = Image.new('RGBA', (w*C, h*((len(qs)+C-1)//C)), (0, 0, 0, 0)); defs = {}
    for i, (n, q) in enumerate(qs):
        x, y = (i % C)*w, (i//C)*h; atlas.paste(q, (x, y)); defs['ret_' + n] = dict(w=w, h=h, pe=0, base=1, d=1, f=1, x=x, y=y, c=1)
    url = png(atlas)
    with open(os.path.join(SAIDA, 'retratos.js'), 'w') as fh:
        fh.write('// Gerado por arte/empacotar.py a partir de arte/modelos/gente.py --retrato. Não edite à mão.\n')
        fh.write("ARTE.retratos('retratos','%s',%s);\n" % (url, json.dumps(defs, separators=(',', ':'))))
    print('retratos', atlas.size, '%d KB' % (len(url)//1024), len(defs))
if '--retratos' in sys.argv: retratos(); sys.exit()
# efeitos das habilidades (arte/modelos/efeitos.py): orbe de magia, explosão e corte em tons de cinza (o jogo pinta com a cor
# de cada habilidade, no 46: R = claridade, A = opacidade) e a flecha em 16 ângulos (0 = para a direita, girando para cima)
def efeitos():
    d = np.load(R('efeitos.npz')); mats = list(d['mats'])
    def cinza(k):
        a = d[k].astype(np.float32); L = (a[..., 0]*255).astype(np.uint8)
        return Image.fromarray(np.dstack([L, L, L, (a[..., 1]*255).astype(np.uint8)]))
    def ob(k): return Image.fromarray(pixelate(d[k].astype(np.float32), mats, 4))
    folha('efeitos', [('ef_orbe', [cinza('orbe_%d' % i) for i in range(4)], 0, 1, 1, 4),
                      ('ef_boom', [cinza('boom_%d' % i) for i in range(7)], 0, 1, 1, 7),
                      ('ef_corte', [cinza('corte_%d' % i) for i in range(5)], 0, 1, 1, 5),
                      ('ef_flecha', [Image.fromarray(pixelate(d['flecha_%d' % k].astype(np.float32), mats, 4)) for k in range(16)], 0, 1, 1, 16),
                      ('ef_anel', [cinza('anel_%d' % i) for i in range(6)], 0, 1, 1, 6),
                      ('ef_raio', [cinza('raio_%d' % i) for i in range(4)], 0, 1, 1, 4),
                      ('ef_meteoro', [cinza('meteoro_%d' % i) for i in range(4)], 0, 1, 1, 4),
                      ('ef_escudo', [cinza('escudo_%d' % i) for i in range(4)], 0, 1, 1, 4),
                      ('ef_cura', [cinza('cura_%d' % i) for i in range(6)], 0, 1, 1, 6),
                      ('ef_maldicao', [cinza('maldicao_%d' % i) for i in range(4)], 0, 1, 1, 4),
                      ('ef_adaga', [ob('adaga_%d' % k) for k in range(16)], 0, 1, 1, 16),
                      ('ef_estandarte', [ob('estandarte_%d' % k) for k in range(4)], 0, 1, 1, 4),
                      ('ef_armadilha', [ob('armadilha_0')], 0, 1, 1, 1),
                      ('ef_raizes', [ob('raizes_%d' % k) for k in range(4)], 0, 1, 1, 4),
                      ('pool0', [ob('nasc0')], 0, 1, 1, 1), ('pool1', [ob('nasc1')], 0, 1, 1, 1)])
    q = quadros_anim(R('urso.npz')); folha('urso', [('urso', q, 2.5, 1, 8, len(q)//8)])  # a Forma de Urso do Druida
# só a Forma de Urso do Druida (o urso também sai no fim do efeitos(), mas aquele precisa do efeitos.npz)
if '--urso' in sys.argv: q = quadros_anim(R('urso.npz')); folha('urso', [('urso', q, 2.5, 1, 8, len(q)//8)]); sys.exit()
if '--efeitos' in sys.argv: efeitos(); sys.exit()
if '--construcoes' in sys.argv: construcoes(); cenario(); sys.exit()
if '--cenario' in sys.argv: cenario(); sys.exit()
if '--so' in sys.argv:
    k = sys.argv[sys.argv.index('--so') + 1]; CONSTR = {k: CONSTR[k]}; construcoes(); sys.exit()
monstros()
construcoes(); cenario(); gente()
for c in ('guerreiro', 'mago', 'arqueira'): folha_herois(c)
for c, sx in (('guerreiro', 'f'), ('mago', 'f'), ('arqueira', 'm')): folha_herois(c, sx)
