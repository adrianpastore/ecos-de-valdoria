# Ecos de Valdoria - a gente das cidades no Blender (etapa 4 da troca da arte).
# Uma pessoa só, montada por uma receita (GENTE, no fim): corpo do mesmo tamanho do herói, roupa, cabelo, barba,
# chapéu e o que leva na mão. As cores vêm direto do desenho antigo ('#rrggbb'; o pixelar.py faz os 3 tons).
# Uso (a partir de arte/):  python3 modelos/gente.py --who npc
# 1 unidade = 1 pixel do mundo. 5 direções (S, SE, E, O, SO: a pessoa vira para o herói, sem sair do lugar), 6 quadros cada:
# parado, respirando, 2 de gesto de conversa e 2 do ofício (ergue e baixa o que tem na mão; sem nada, olha para os lados).
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler, noise

WHO = sys.argv[sys.argv.index('--who')+1]
OUT = 'render'; os.makedirs(OUT, exist_ok=True)
UP = 8
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MATS, GRPS = [], []
def mid(n):
    if n not in MATS: MATS.append(n)
    return MATS.index(n)
def gid(n):
    if n not in GRPS: GRPS.append(n)
    return GRPS.index(n)
def ob_bm(name, bm, mat, parent=None, loc=(0,0,0), rot=(0,0,0), smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob['mat'] = mid(mat); ob.location = loc; ob.rotation_euler = rot
    if parent: ob.parent = parent
    ob['grp'] = gid(parent.name if parent else 'raiz')
    for p in me.polygons: p.use_smooth = smooth
    return ob
def sph(name, r, loc, mat, parent=None, s=(1,1,1), lumpy=0, seed=0, cut=None, rot=(0,0,0), sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    if cut: bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context='VERTS')
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    if lumpy:
        bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*noise.noise(v.co*0.6 + Vector((seed, seed*2, 0)))
    return ob_bm(name, bm, mat, parent, loc, rot)
def box(name, size, loc, mat, parent=None, bevel=0.3, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.verts[:]+bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    return ob_bm(name, bm, mat, parent, loc, rot, smooth=bevel > 0)
def rugo(ob, amp=0.3, freq=0.9, sul=0, nsul=0, cuts=2, seed=0):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True); bm.normal_update()
    for v in bm.verts:
        a = math.atan2(v.co.y, v.co.x); o = Vector((seed, seed*1.7, seed*0.3))
        d = amp*noise.noise(v.co*freq + o)
        if nsul: d += sul*math.sin(a*nsul + 2.2*noise.noise(v.co*0.35 + o))
        v.co += v.normal*d
    bm.to_mesh(ob.data); bm.free()
    for f in ob.data.polygons: f.use_smooth = True
    return ob
def cone(name, r1, r2, h, loc, mat, parent=None, rot=(0,0,0), seg=16, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r1, radius2=r2, depth=h)
    return ob_bm(name, bm, mat, parent, loc, rot)
def seg(name, a, b, r1, r2, mat, parent=None, n=12):
    a, b = Vector(a), Vector(b); d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return cone(name, r1, r2, d.length, (a+b)/2, mat, parent, rot, seg=n)
def chain(name, pts, rs, mat, parent=None):
    for i in range(len(pts)-1): seg('%s%d' % (name, i), pts[i], pts[i+1], rs[i], rs[i+1], mat, parent)
    for i, p in enumerate(pts): sph('%s_j%d' % (name, i), rs[i], p, mat, parent, sub=2)
def emp(name, loc, parent=None, rot=(0,0,0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e

# ================= a pessoa
def pessoa(G):
    pele = G.get('pele', '#f1c7a0'); fem = G.get('f', 0); sz = G.get('tam', 1.0)
    root = emp('raiz', (0, 0, 0)); root.scale = (sz, sz, sz)
    top = G.get('top', '#8a7c62'); baixo = G.get('baixo', '#4a3f58'); sap = G.get('sap', '#4a3222')
    larg = 4.5 if fem else 5.0
    # pernas (somem sob a saia ou o manto)
    longo = G.get('saia') or G.get('manto')
    if not longo:
        for s in (-1, 1):
            hip = emp('perna%d' % s, (s*1.15, 0, 3.6), root)
            box('coxa%d' % s, (1.7, 1.8, 2.4), (0, 0, -1.3), baixo, hip)
            box('sapato%d' % s, (2.0, 2.5, 1.4), (0, -0.3, -2.85), sap, hip, bevel=0.3)
    else:
        for s in (-1, 1):
            hip = emp('perna%d' % s, (s*1.2, 0, 0.7), root)
            box('sapato%d' % s, (1.9, 2.4, 1.3), (0, -1.2, 0), sap, hip, bevel=0.3)
    body = emp('corpo', (0, 0, 0), root)
    tronco = box('tronco', (larg, 3.3, 3.7), (0, 0, 5.45), top, body, bevel=0.6)
    if fem: sph('busto', 1.0, (0, -1.25, 6.0), top, body, s=(2.0, 0.6, 0.9))
    if G.get('barriga'): sph('barriga', 2.4, (0, -0.9, 5.0), top, body, s=(1.05, 0.9, 0.95))
    if G.get('listras'):
        for i, z in enumerate((4.4, 5.3, 6.2)): box('listra%d' % i, (larg + 0.12, 3.42, 0.42), (0, 0, z), G['listras'], body, bevel=0.1)
    if G.get('pintas'):
        for i, (x, z) in enumerate(((-1.4, 6.3), (0.9, 6.6), (-0.4, 5.3), (1.6, 5.0), (-1.7, 4.4), (0.5, 4.2))):
            sph('pinta%d' % i, 0.42, (x, -1.75, z), G['pintas'], body, s=(1, 0.4, 1), sub=2)
    saia = G.get('saia'); manto = G.get('manto')
    if saia:
        rugo(cone('saia', 2.35 if fem else 2.55, 3.2, 3.5, (0, 0, 2.3), saia, body, seg=24), 0.12, 0.8, sul=0.18, nsul=9, seed=3)
        if G.get('barra'): cone('barra', 3.18, 3.28, 0.45, (0, 0, 0.75), G['barra'], body, seg=24, caps=False)
    if manto:
        rugo(cone('manto', 2.6, 3.3, 3.9, (0, 0, 2.15), manto, body, seg=24), 0.12, 0.8, sul=0.2, nsul=11, seed=5)
        cone('manto_c', 2.55, 2.6, 1.0, (0, 0, 4.6), manto, body, seg=24)
        if G.get('barra'): cone('barra', 3.28, 3.38, 0.5, (0, 0, 0.45), G['barra'], body, seg=24, caps=False)
        if G.get('frente'): box('frente', (1.3, 0.3, 5.6), (0, -1.75 - 0.1, 3.3), G['frente'], body, bevel=0.1, rot=(-0.17, 0, 0))
    if G.get('colete'):
        for s in (-1, 1): box('colete%d' % s, (1.9, 3.45, 3.6), (s*(larg/2 - 0.9), 0, 5.5), G['colete'], body, bevel=0.4)
    if G.get('avental'):
        av = G['avental']; alto = 5.4 if longo else 4.6
        box('avental', (3.4, 0.35, alto), (0, -1.75, 6.7 - alto/2), av, body, bevel=0.15)
        box('peitilho', (2.4, 0.35, 1.4), (0, -1.75, 6.5), av, body, bevel=0.15)
    if G.get('xale'):
        rugo(cone('xale', 2.2, 3.5, 1.7, (0, 0, 6.6), G['xale'], body, seg=20), 0.1, 0.9, sul=0.12, nsul=7, seed=2)
    if G.get('gola'): cone('gola', 1.6, 2.4, 0.6, (0, 0, 7.4), G['gola'], body, seg=20)
    cint = G.get('cinto', '#3a2410')
    if cint: box('cinto', (larg + 0.15, 3.45, 0.6), (0, 0, 4.0), cint, body, bevel=0.15)
    if G.get('fivela'): box('fivela', (0.8, 0.3, 0.7), (0, -1.8, 4.0), G['fivela'] + '*', body, bevel=0.1)
    if G.get('bolsa'): box('bolsa', (1.3, 0.9, 1.3), (-larg/2 + 0.3, -1.4, 3.5), G['bolsa'], body, bevel=0.3)
    if G.get('capa'):
        c = G['capa']; e = emp('capa_e', (0, 1.75, 7.2), body, rot=(0.12, 0, 0))
        rugo(box('capa', (5.6, 0.45, 6.4), (0, 0.25, -3.1), c, e, bevel=0.2), 0.08, 0.9, sul=0.15, nsul=6, seed=4)
        for s in (-1, 1): sph('broche%d' % s, 0.45, (s*1.9, -1.8, 7.1), G.get('broche', '#c8a040') + '*', body, sub=2)
    if G.get('detalhe'):  # um enfeite no peito (medalha, estrela, emblema)
        sph('detalhe', 0.55, (0, -1.85, 6.4), G['detalhe'] + '*', body, s=(1, 0.5, 1), sub=2)
    # braços
    manga = G.get('manga', top); arms = {}
    for s in (-1, 1):
        sh = emp('ombro%d' % s, (s*(larg/2 + 0.65), 0, 6.7), body, rot=(0, s*0.16, 0))
        if G.get('mangona'):  # manga larga de manto
            cone('manga%d' % s, 0.85, 1.35, 2.9, (0, 0, -1.45), manga, sh)
        else:
            seg('manga%d' % s, (0, 0, 0.2), (0, 0, -1.9 if G.get('curta') else -2.7), 0.85, 0.8, manga, sh)
        if G.get('curta'): seg('braco%d' % s, (0, 0, -1.8), (0, 0, -3.0), 0.7, 0.7, pele, sh)
        if G.get('luva'): seg('luva%d' % s, (0, 0, -2.4), (0, 0, -3.1), 0.88, 0.95, G['luva'], sh)
        sph('mao%d' % s, 0.85, (0, 0, -3.25), G.get('luva') or pele, sh, sub=2)
        arms[s] = sh
    # cabeça
    head = emp('cabeca', (0, 0, 10.3), body)
    sph('rosto', 2.9, (0, -0.35, -0.3), pele, head, s=(1, 1, 0.95))
    olho = G.get('olho', '#1b1320')
    for s in (-1, 1): box('olho%d' % s, (0.6, 0.4, 0.9), (s*1.1, -3.0, -0.6), 'olho' if olho == '#1b1320' else olho + '*', head, bevel=0)
    if '--retrato' in sys.argv:   # no retrato o rosto aparece de perto: branco dos olhos, sobrancelhas, nariz, boca (e bochecha nelas)
        sb = G.get('cab') or '#3a2a1a'
        for s in (-1, 1):
            box('branco%d' % s, (1.0, 0.3, 0.95), (s*1.1, -2.98, -0.6), '#f4f0e8*', head, bevel=0)
            if not G.get('velho'): box('sobr%d' % s, (1.05, 0.3, 0.3), (s*1.1, -3.0, 0.25), sb + '*', head, bevel=0)
            if G.get('f'): sph('boch%d' % s, 0.42, (s*1.65, -2.72, -1.35), '#e8907a', head, s=(1, 0.35, 0.65), sub=2)
        sph('nariz_r', 0.42, (0, -3.12, -1.1), pele, head, s=(0.8, 0.9, 1), sub=2)
        box('boca_r', (0.95, 0.3, 0.22), (0, -2.9, -1.85), '#7a2a2a*', head, bevel=0)
    if G.get('velho'):
        for s in (-1, 1): box('sobr%d' % s, (1.0, 0.35, 0.3), (s*1.1, -2.95, 0.15), G.get('cab', '#d8d8d8'), head, bevel=0)
    if G.get('oculos'):
        oc = G['oculos'] + '*'
        for s in (-1, 1):
            box('aro_c%d' % s, (1.3, 0.3, 0.25), (s*1.1, -3.12, 0.0), oc, head, bevel=0)
            box('aro_b%d' % s, (1.3, 0.3, 0.25), (s*1.1, -3.12, -1.2), oc, head, bevel=0)
            box('aro_l%d' % s, (0.25, 0.3, 1.4), (s*1.75, -3.05, -0.6), oc, head, bevel=0)
        box('ponte', (0.9, 0.3, 0.25), (0, -3.15, -0.3), oc, head, bevel=0)
    cab = G.get('cab'); est = G.get('cab_e', 'curto')
    hr = emp('cabelo_e', (0, 0, 0), head)
    if cab and est != 'careca':
        frente = -0.8 if est != 'franja' else -1.6
        sph('cabelo', 3.15, (0, 0.25, 0.05), cab, hr, s=(1.03, 1.03, 1.0), cut=lambda c: c.y < frente and c.z < (1.5 if est != 'franja' else 0.6), lumpy=0.18, seed=3)
        if est in ('longo', 'tranca', 'solto'):
            rugo(box('cabelo_atras', (5.6, 1.8, 5.2 if est == 'longo' else 3.6), (0, 1.9, -1.6 if est == 'longo' else -0.8), cab, hr, bevel=0.7), 0.15, 1.2, sul=0.2, nsul=10, seed=8)
            for s in (-1, 1): box('mecha%d' % s, (1.0, 1.4, 3.6), (s*2.75, -0.9, -1.4), cab, hr, bevel=0.4)
        if est == 'tranca':
            for s in (-1, 1): chain('tranca%d' % s, [(s*2.6, -1.2, -1.6), (s*2.4, -1.8, -3.5), (s*2.2, -2.0, -5.0)], [0.7, 0.6, 0.45], cab, hr)
        if est == 'coque': sph('coque', 1.45, (0, 1.6, 2.6), cab, hr, lumpy=0.1)
        if est == 'rabo': chain('rabo', [(0, 3.0, 0.4), (0, 3.9, -1.4), (0, 4.1, -3.4), (0, 3.7, -5.0)], [1.0, 0.9, 0.7, 0.3], cab, hr)
    elif cab and est == 'careca' and G.get('laterais', 1):
        for s in (-1, 1): sph('lateral%d' % s, 1.3, (s*2.6, 0.9, -0.6), cab, hr, s=(0.6, 1.1, 1.0), lumpy=0.1)
    if G.get('barba'):
        b = G['barba']; be = G.get('barba_e', 'cheia'); bm = emp('barba_e', (0, 0, 0), head)
        if be in ('cheia', 'longa'):
            sph('barba', 2.25, (0, -2.0, -1.9), b, bm, s=(1.1, 0.7, 0.85), cut=lambda c: c.z > 0.9, lumpy=0.15, seed=5)
            if be == 'longa': rugo(cone('barba_l', 1.9, 0.7, 3.4, (0, -2.6, -4.2), b, bm, rot=(-0.25, 0, 0), seg=12), 0.12, 1.4, sul=0.15, nsul=6, seed=2)
        if be in ('cheia', 'longa', 'bigode', 'cavanhaque'):
            for s in (-1, 1): seg('bigode%d' % s, (0, -3.15, -1.3), (s*1.5, -2.85, -1.75), 0.42, 0.28, b, bm, n=8)
        if be == 'cavanhaque': sph('cavanhaque', 0.75, (0, -2.75, -2.6), b, bm, s=(1, 0.8, 1.3), sub=2)
    # chapéu ou o que vai na cabeça
    ch = G.get('chapeu')
    if ch:
        tipo, cor = ch[0], ch[1]; extra = ch[2] if len(ch) > 2 else None; hat = emp('chapeu_e', (0, 0, 0), head)
        if tipo == 'aba':  # chapéu de aba larga
            cone('aba', 4.9, 4.9, 0.45, (0, 0.1, 1.7), cor, hat, seg=24)
            cone('copa', 3.0, 2.6, 2.4, (0, 0.2, 3.0), cor, hat, seg=20)
            if extra: cone('fita', 3.03, 2.9, 0.6, (0, 0.2, 2.25), extra + '*', hat, seg=20)
        elif tipo == 'palha':
            rugo(cone('aba', 5.0, 4.6, 0.5, (0, 0.1, 1.6), cor, hat, seg=24), 0.08, 1.6, sul=0.06, nsul=24)
            cone('copa', 2.9, 2.3, 2.0, (0, 0.2, 2.8), cor, hat, seg=20)
            if extra: cone('fita', 2.93, 2.8, 0.55, (0, 0.2, 2.1), extra + '*', hat, seg=20)
        elif tipo == 'gorro':  # gorro de lã ou boné de tecido
            sph('gorro', 3.3, (0, 0.2, 0.7), cor, hat, s=(1.02, 1.02, 0.95), cut=lambda c: c.z < 0.2)
            cone('dobra', 3.38, 3.38, 0.8, (0, 0.2, 1.0), extra or cor, hat, seg=24)
        elif tipo == 'pompom':
            sph('gorro', 3.3, (0, 0.2, 0.7), cor, hat, s=(1.02, 1.02, 1.1), cut=lambda c: c.z < 0.2)
            cone('dobra', 3.38, 3.38, 0.8, (0, 0.2, 1.0), cor, hat, seg=24)
            sph('pompom', 0.95, (0, 0.2, 4.4), extra or '#f4ecd8', hat, lumpy=0.12)
        elif tipo == 'pena':  # boné de caçador com pena
            sph('bone', 3.3, (0, 0.3, 0.8), cor, hat, s=(1.02, 1.05, 0.85), cut=lambda c: c.z < 0.1)
            box('pala', (3.8, 2.0, 0.35), (0, -3.0, 1.0), cor, hat, bevel=0.15, rot=(0.15, 0, 0))
            seg('pena', (1.8, 0.8, 2.0), (3.3, 2.0, 5.6), 0.55, 0.12, extra or '#c83a2a', hat, n=8)
        elif tipo == 'capuz':
            sph('capuz', 3.65, (0, 0.35, 0.35), cor, hat, s=(1.02, 1.05, 1.03), cut=lambda c: c.y < -1.4 and -2.6 < c.z < 1.9 and abs(c.x) < 2.9)
            rugo(cone('capuz_ombro', 2.8, 3.9, 1.6, (0, 0.2, -3.6), cor, hat, seg=20), 0.08, 1, sul=0.1, nsul=8)
            if extra: seg('ponta', (0, 3.2, 1.6), (0, 5.0, -0.8), 0.9, 0.2, cor, hat, n=8)
            if G.get('orelhas'):  # capuz feito de pele de bicho, com as orelhas
                for s in (-1, 1): cone('orelha%d' % s, 1.0, 0.05, 2.2, (s*2.0, 0.4, 3.6), cor, hat, rot=(0, s*0.35, 0), seg=4)
        elif tipo == 'turbante':
            rugo(sph('turbante', 3.45, (0, 0.2, 1.1), cor, hat, s=(1.04, 1.04, 0.82), cut=lambda c: c.z < -0.9), 0.15, 1.1, sul=0.22, nsul=5, seed=7)
            if extra: sph('joia', 0.6, (0, -3.2, 1.1), extra + '*', hat, s=(1, 0.6, 1.2), sub=2)
        elif tipo == 'lenco':  # lenço amarrado na cabeça
            sph('lenco', 3.25, (0, 0.25, 0.2), cor, hat, s=(1.04, 1.04, 1.0), cut=lambda c: c.y < -0.9 and c.z < 1.3)
            sph('no', 0.8, (0, 3.2, -0.3), cor, hat, sub=2)
            for s in (-1, 1): seg('ponta%d' % s, (0, 3.3, -0.4), (s*0.8, 3.8, -2.4), 0.5, 0.2, cor, hat, n=6)
        elif tipo == 'veu':  # véu que cobre a cabeça e cai nas costas
            sph('veu', 3.4, (0, 0.3, 0.3), cor, hat, s=(1.04, 1.04, 1.02), cut=lambda c: c.y < -1.2 and c.z < 1.6)
            rugo(box('veu_atras', (6.0, 1.2, 5.6), (0, 2.6, -2.4), cor, hat, bevel=0.5), 0.1, 1, sul=0.12, nsul=8)
            if extra: cone('tiara', 3.45, 3.45, 0.45, (0, 0.3, 1.3), extra + '*', hat, seg=24, caps=False)
        elif tipo == 'bandana':
            cone('bandana', 3.25, 3.25, 1.1, (0, 0.15, 0.9), cor, hat, seg=24)
            sph('topo_b', 3.1, (0, 0.2, 0.9), cor, hat, cut=lambda c: c.z < 0.3)
            for s in (-1, 1): seg('rabo%d' % s, (0, 3.2, 0.8), (s*1.0, 4.3, -1.2), 0.45, 0.2, cor, hat, n=6)
        elif tipo == 'mago':
            cone('aba', 4.7, 4.7, 0.4, (0, 0.1, 1.6), cor, hat, seg=24)
            e = emp('ponta_e', (0, 0.3, 1.8), hat, rot=(0.25, 0, 0))
            cone('cone', 2.9, 0.15, 6.5, (0, 0, 3.25), cor, e, seg=20)
            if extra:
                cone('fita', 2.75, 2.4, 0.7, (0, 0, 0.5), extra + '*', e, seg=20)
                sph('estrela', 0.55, (0, -2.0, 2.0), extra + '*', e, s=(1, 0.5, 1), sub=2)
        elif tipo == 'tricornio':
            cone('copa', 3.0, 2.7, 2.0, (0, 0.2, 2.6), cor, hat, seg=20)
            for k in range(3):
                a = math.radians(90 + k*120); x, y = math.cos(a)*0, 0
                e = emp('aba_e%d' % k, (0, 0.2, 1.7), hat, rot=(0, 0, a + math.pi/2))
                box('aba%d' % k, (6.4, 0.5, 2.0), (0, -2.9, 0.6), cor, e, bevel=0.25, rot=(-0.35, 0, 0))
            if extra: sph('caveira', 0.65, (0, -3.6, 2.2), extra + '*', hat, s=(1, 0.5, 1), sub=2)
        elif tipo == 'capacete':  # capacete de mineiro com lanterna
            sph('capacete', 3.35, (0, 0.2, 0.6), cor, hat, cut=lambda c: c.z < 0.1)
            cone('aba', 3.9, 3.9, 0.35, (0, 0.1, 0.75), cor, hat, seg=24)
            box('suporte', (1.0, 0.6, 1.0), (0, -3.2, 1.6), '#5a4a3a', hat, bevel=0.2)
            sph('lanterna', 0.62, (0, -3.55, 1.6), '#fff4b0*', hat, sub=2)
        elif tipo == 'elmo':  # elmo da guarda
            sph('elmo', 3.3, (0, 0.1, 0.35), cor, hat, s=(1.04, 1, 0.98), cut=lambda c: c.z < (-1.8 if c.y > 0.6 else 0.6))
            cone('aro', 3.42, 3.42, 0.5, (0, 0.1, 0.85), cor, hat, seg=24)
            box('nasal', (0.55, 0.5, 1.6), (0, -3.35, 0.1), cor, hat, bevel=0.1)
            if extra: seg('crista', (0, -1.0, 3.3), (0, 2.6, 2.8), 0.6, 0.4, extra, hat, n=8)
        elif tipo == 'touca':  # touca de padeira
            sph('touca', 3.2, (0, 0.3, 1.0), cor, hat, s=(1.08, 1.08, 0.9), lumpy=0.25, seed=2, cut=lambda c: c.z < -0.3)
            cone('faixa_t', 3.3, 3.3, 0.7, (0, 0.2, 0.6), extra or cor, hat, seg=24)
        elif tipo == 'tiara':
            cone('tiara', 3.3, 3.3, 0.5, (0, 0.2, 1.1), cor + '*', hat, seg=24, caps=False)
            sph('gema_t', 0.5, (0, -3.2, 1.3), (extra or '#6ad8ff') + '*', hat, sub=2)
    # o que leva na mão (direita = x positivo; esquerda = x negativo)
    for pr in G.get('mao', []):
        nome, lado = pr[0], pr[1]; cor = pr[2] if len(pr) > 2 else None
        pz = POSE.get(nome, 'ferr'); ax, ay, cx = {'alto': (-0.3, 0.5, 1), 'frente': (-1.05, 0.08, 1), 'ferr': (-0.55, 0.5, 0.75), 'lado': (-0.1, 0.38, 1)}[pz]
        arms[lado].rotation_euler = (ax, lado*ay, 0)
        h = emp('obj_' + nome, (0, -0.2, -3.3), arms[lado]); h.rotation_euler = (-ax*cx, -lado*ay*cx, 0)
        objeto(nome, h, lado, cor)
    PARTE.update(root=root, body=body, head=head, arms=arms, lado=(G['mao'][0][1] if G.get('mao') else 0))
    return root
PARTE = {}

POSE = {'cajado': 'alto', 'lanca': 'alto', 'bengala': 'alto', 'remo': 'alto', 'pa_padeiro': 'alto',
        'caneca': 'frente', 'frasco': 'frente', 'livro': 'frente', 'pergaminho': 'frente', 'gema': 'frente', 'bandeja': 'frente',
        'alaude': 'frente', 'tapete': 'frente', 'garrafa': 'frente',
        'cesta': 'lado', 'lanterna': 'lado', 'peixe': 'lado', 'rede': 'lado', 'escudo': 'lado'}
def objeto(nome, h, lado, cor):
    if nome == 'martelo':
        seg('cabo', (0, -0.3, -0.3), (0, -0.3, 3.4), 0.45, 0.45, '#7a5230', h)
        box('cabeca_m', (3.0, 1.6, 1.7), (0, -0.3, 3.7), cor or '#5d6679', h, bevel=0.2)
    elif nome == 'machado':
        seg('cabo', (0, -0.3, -1.0), (0, -0.3, 4.4), 0.45, 0.45, '#7a5230', h)
        box('lamina', (0.4, 2.2, 2.5), (lado*1.1, -0.3, 3.6), cor or '#98a4b8', h, bevel=0.15)
        box('lamina2', (1.9, 0.4, 2.5), (lado*1.1, -0.3, 3.6), cor or '#98a4b8', h, bevel=0.1)
    elif nome == 'picareta':
        seg('cabo', (0, -0.3, -0.6), (0, -0.3, 4.4), 0.45, 0.45, '#7a5230', h)
        seg('ponta', (-2.6, -0.3, 3.9), (2.6, -0.3, 3.9), 0.5, 0.5, cor or '#98a4b8', h, n=8)
        for s in (-1, 1): seg('bico%d' % s, (s*2.2, -0.3, 3.7), (s*2.9, -0.3, 3.0), 0.3, 0.08, cor or '#98a4b8', h, n=6)
    elif nome == 'cajado':
        seg('cajado', (0, -0.3, -3.6), (0, -0.3, 10.6), 0.5, 0.45, '#6a4526', h)
        if cor: sph('orbe', 1.2, (0, -0.3, 11.6), cor + '*', h, sub=2)
        else: sph('no', 0.75, (0, -0.3, 10.7), '#4a2c18', h, sub=2)
    elif nome == 'bengala':
        seg('bengala', (0, -0.3, -3.6), (0, -0.3, 2.4), 0.45, 0.45, cor or '#6a4526', h)
        seg('curva', (0, -0.3, 2.4), (-lado*0.9, -0.3, 3.0), 0.45, 0.45, cor or '#6a4526', h, n=8)
    elif nome == 'tocha':
        seg('cabo', (0, -0.3, -0.6), (0, -0.3, 3.4), 0.45, 0.55, '#6a4526', h)
        sph('chama', 0.9, (0, -0.3, 4.2), '#ffc040*', h, s=(1, 1, 1.4), lumpy=0.15)
    elif nome == 'livro':
        box('livro', (0.9, 2.2, 2.6), (lado*0.3, -0.8, 0.3), cor or '#7a2a3a', h, bevel=0.15)
        box('folhas', (0.95, 1.9, 2.3), (lado*0.35, -0.95, 0.3), '#f0e8d0', h, bevel=0.05)
    elif nome == 'pergaminho':
        seg('rolo', (-1.4, -0.9, 0.2), (1.4, -0.9, 0.2), 0.55, 0.55, '#f0e8d0', h, n=10)
        for s in (-1, 1): sph('ponta%d' % s, 0.4, (s*1.45, -0.9, 0.2), cor or '#8a5a30', h, sub=2)
    elif nome == 'caneca':
        cone('caneca', 0.85, 0.85, 1.6, (lado*0.2, -0.9, 0.5), cor or '#8a5a30', h, seg=12)
        cone('espuma', 0.9, 0.9, 0.4, (lado*0.2, -0.9, 1.4), '#fff4e0', h, seg=12)
    elif nome == 'garrafa':
        cone('garrafa', 0.75, 0.75, 1.8, (0, -0.9, 0.6), cor or '#3a7a4a', h, seg=12)
        seg('gargalo', (0, -0.9, 1.5), (0, -0.9, 2.5), 0.3, 0.25, cor or '#3a7a4a', h, n=8)
    elif nome == 'frasco':
        sph('frasco', 0.95, (0, -0.9, 0.5), (cor or '#6ad8ff') + '*', h, sub=2)
        seg('gargalo', (0, -0.9, 1.3), (0, -0.9, 2.1), 0.3, 0.3, '#f0e8d0', h, n=8)
    elif nome == 'alaude':
        e = emp('alaude_e', (0, -1.3, 1.6), h, rot=(0, lado*0.9, 0))
        sph('corpo_al', 1.6, (0, 0, -1.2), cor or '#c8904a', e, s=(1, 0.5, 1.15))
        seg('braco_al', (0, 0, 0), (0, 0, 3.4), 0.35, 0.3, '#5a3a20', e, n=8)
        sph('boca', 0.45, (0, -0.8, -0.9), '#2a1c12', e, s=(1, 0.3, 1), sub=2)
    elif nome == 'espada':
        box('lamina', (0.95, 0.4, 5.0), (0, -0.3, 3.2), cor or '#c4cedc', h, bevel=0.05)
        box('guarda', (2.4, 0.7, 0.55), (0, -0.3, 0.6), '#c8a040', h, bevel=0.1)
    elif nome == 'faca':
        box('lamina', (0.5, 0.25, 1.8), (0, -0.3, 1.5), cor or '#c4cedc', h, bevel=0.05)
        box('cabo_f', (0.6, 0.6, 0.9), (0, -0.3, 0.2), '#5a3a20', h, bevel=0.1)
    elif nome == 'arco':
        e = emp('arco_e', (0, -0.6, 0), h)
        pts = [(math.sin(math.radians(a))*0 - lado*(1.4*math.cos(math.radians(a)) - 1.4), 0, 4.6*math.sin(math.radians(a))) for a in range(-70, 71, 20)]
        chain('arco', pts, [0.35, 0.4, 0.42, 0.45, 0.45, 0.42, 0.4, 0.35], cor or '#7a5230', e)
        seg('corda', pts[0], pts[-1], 0.08, 0.08, '#e8dcc0', e, n=4)
    elif nome == 'lanterna':
        seg('alca', (0, -0.6, 0.4), (0, -0.6, -0.6), 0.12, 0.12, '#3a3a48', h, n=4)
        box('lanterna', (1.3, 1.3, 1.6), (0, -0.6, -1.5), '#3a3a48', h, bevel=0.2)
        box('luz_l', (1.0, 1.4, 1.2), (0, -0.6, -1.5), (cor or '#ffd86a') + '*', h, bevel=0.1)
    elif nome == 'cesta':
        cone('cesta', 1.3, 1.6, 1.4, (lado*0.3, -1.0, -0.6), '#b0884a', h, seg=12)
        seg('alca', (lado*0.3 - 1.2, -1.0, 0.1), (lado*0.3 + 1.2, -1.0, 0.1), 0.15, 0.15, '#8a6a3a', h, n=4)
        sph('conteudo', 1.1, (lado*0.3, -1.0, 0.1), cor or '#d8743a', h, s=(1, 1, 0.5), lumpy=0.2)
    elif nome == 'rede':
        rugo(sph('rede', 1.6, (lado*0.4, -0.9, -1.4), cor or '#c8b088', h, s=(0.9, 0.6, 1.3), lumpy=0.25), 0.12, 2.5)
    elif nome == 'peixe':
        sph('peixe', 1.0, (lado*0.2, -0.9, -1.2), cor or '#8ab0c8', h, s=(0.5, 0.5, 1.6))
        cone('cauda', 0.7, 0.05, 0.9, (lado*0.2, -0.9, -2.9), cor or '#8ab0c8', h, rot=(math.pi, 0, 0), seg=6)
    elif nome == 'luneta':
        seg('luneta', (0, -0.6, 0), (lado*0.7, -0.9, 3.4), 0.6, 0.45, cor or '#c8a040', h, n=10)
    elif nome == 'bandeja':
        cone('bandeja', 1.8, 1.8, 0.25, (lado*0.4, -1.2, 0.6), cor or '#c8c4bc', h, seg=16)
        sph('pao', 0.8, (lado*0.4, -1.2, 1.0), '#d8a050', h, s=(1.2, 1, 0.6))
    elif nome == 'escudo':
        sph('escudo', 2.2, (lado*0.6, -1.0, 0.8), cor or '#a83030', h, s=(1, 0.3, 1.2))
        sph('umbo', 0.6, (lado*0.6, -1.65, 0.8), '#c8a040', h, s=(1, 0.5, 1), sub=2)
    elif nome == 'lanca':
        seg('haste', (0, -0.3, -3.6), (0, -0.3, 10.0), 0.42, 0.42, '#7a5230', h)
        cone('ponta', 0.8, 0.0, 2.2, (0, -0.3, 11.1), cor or '#c4cedc', h, seg=8)
    elif nome == 'chave':
        seg('chave', (0, -0.6, 0), (0, -0.6, 1.8), 0.2, 0.2, cor or '#c8a040', h, n=6)
        cone('argola', 0.6, 0.6, 0.2, (0, -0.6, 2.2), cor or '#c8a040', h, rot=(math.pi/2, 0, 0), seg=10, caps=False)
    elif nome == 'gema':
        sph('gema_m', 0.8, (0, -0.9, 0.6), (cor or '#6ad8ff') + '*', h, sub=1)
    elif nome == 'pena':
        seg('pena_e', (0, -0.6, 0), (lado*0.5, -0.6, 2.8), 0.35, 0.08, cor or '#f4ecd8', h, n=6)
    elif nome == 'tapete':
        e = emp('tapete_e', (0, -1.2, 0.8), h)
        seg('rolo', (-0.3, 0, -2.0), (0.3, 0, 2.0), 1.0, 1.0, cor or '#a83030', e, n=12)
        for z in (-1.2, 0, 1.2): cone('faixa%d' % (z*10), 1.05, 1.05, 0.35, (0, 0, z), '#e8c048', e, seg=12)
    elif nome == 'remo':
        seg('remo', (0, -0.3, -3.0), (0, -0.3, 7.5), 0.42, 0.42, '#8a6a42', h)
        box('pa', (1.6, 0.4, 3.0), (0, -0.3, 8.6), '#8a6a42', h, bevel=0.2)
    elif nome == 'pa_padeiro':
        seg('cabo_p', (0, -0.3, -3.0), (0, -0.3, 5.0), 0.25, 0.25, '#a07a4a', h)
        box('pa', (2.0, 0.25, 1.8), (0, -0.3, 5.8), '#a07a4a', h, bevel=0.3)
    elif nome == 'chicote':
        chain('chicote', [(0, -0.4, 0.2), (lado*0.8, -0.8, -0.8), (lado*1.6, -0.6, -2.0), (lado*1.4, -0.8, -3.2)], [0.25, 0.2, 0.16, 0.12], cor or '#5a3a20', h)
    else: raise SystemExit('objeto desconhecido: ' + nome)

# ================= receitas (cores tiradas do desenho antigo de cada um)
P = '#f1c7a0'  # pele clara
GENTE = {
 # ---- Valdor
 'npc': dict(pele=P, cab='#eeeeee', barba='#eeeeee', barba_e='longa', chapeu=('aba', '#6a3a2a', '#e8b43c'), top='#8a5a2e', baixo='#4a3222',
             cinto='#4a3222', fivela='#e8b43c', bolsa='#6a4226', colete='#6a3a2a'),
 'ferreiro': dict(pele='#e0a878', cab='#8a4a22', cab_e='careca', barba='#8a4a22', chapeu=('bandana', '#b8423a'), top='#5a3a22', baixo='#3a3552',
                  avental='#4a3222', curta=1, barriga=1, mao=[('martelo', 1)]),
 'brigida': dict(f=1, pele='#e8b088', cab='#c8602a', cab_e='coque', top='#f4ecd8', saia='#7a2a3a', avental='#f4ecd8', colete='#3a7a4a', curta=1,
                 mao=[('caneca', 1)]),
 'freya': dict(f=1, pele='#f0c8a0', cab='#f0d060', cab_e='longo', top='#3a5aa8', saia='#3a5aa8', gola='#f4ecd8', avental='#f4ecd8', cinto=None,
               mao=[('pergaminho', -1)]),
 'darian': dict(pele='#d8a070', cab='#b8b8b0', cab_e='curto', barba='#b8b8b0', barba_e='cavanhaque', top='#7a5230', baixo='#4a4038', sap='#2a1c12',
                capa='#b8423a', colete='#4a4038', fivela='#c8a040', mao=[('espada', 1)]),
 'lexus': dict(pele='#e8b088', cab='#6a3a1a', chapeu=('pena', '#6a3a8a', '#f4ecd8'), top='#b8423a', baixo='#3a5a3a', colete='#c8904a',
               mao=[('alaude', -1)]),
 'rosa': dict(f=1, pele='#e0a878', cab='#8a4a2a', cab_e='coque', chapeu=('touca', '#f0ece0'), top='#f0ece0', saia='#c84a4a', avental='#f0ece0',
              curta=1, mao=[('bandeja', 1)]),
 'otto': dict(pele='#e0a878', cab='#c8d8e8', cab_e='careca', top='#3a6a4a', manto='#3a6a4a', gola='#9ac87a', oculos='#c8d8e8', velho=1,
              cinto='#9ac87a', mao=[('frasco', -1, '#c84ac8')]),
 'aldo': dict(pele='#d89868', chapeu=('elmo', '#9aa4b0', '#a83030'), barba='#5a3a2a', barba_e='bigode', top='#a83030', baixo='#9aa4b0',
              manga='#9aa4b0', luva='#9aa4b0', sap='#5a3a20', fivela='#c8a040', detalhe='#e8c048', mao=[('lanca', 1)]),
 'mentora': dict(f=1, pele=P, cab='#e8e0f0', cab_e='longo', velho=1, chapeu=('mago', '#4a2a6a', '#e8c048'), top='#7a4ab0', manto='#7a4ab0',
                 mangona=1, cinto='#4a2a6a', barra='#4a2a6a', mao=[('cajado', 1, '#d0a0ff')]),
 # ---- Pinheiral
 'hilda': dict(f=1, pele=P, cab='#c87a3a', cab_e='tranca', chapeu=('lenco', '#5a8a3a'), top='#3e6e3a', saia='#7a4a2a', avental='#b88a4a',
               mao=[('cesta', 1, '#c83a2a')]),
 'ulric': dict(pele='#d8a070', cab='#c8603a', barba='#c8603a', top='#4a5a3a', baixo='#4a5a3a', avental='#7a5230', curta=1, mao=[('machado', 1)]),
 'marta': dict(f=1, pele=P, cab='#7a4a2a', cab_e='coque', chapeu=('lenco', '#e8dcc0'), top='#f0e8d0', saia='#8a6a3a', xale='#6a8a4a',
               mao=[('caneca', 1)]),
 'liane': dict(f=1, pele=P, cab='#c8984a', cab_e='rabo', top='#5a8a4a', baixo='#5a4a3a', colete='#7a4a2a', sap='#3a2a1a', mao=[('arco', 1)]),
 'velhoBastiao': dict(pele='#c89060', chapeu=('capuz', '#8a8a94', 1), orelhas=1, barba='#e8e4dc', barba_e='longa', cab='#e8e4dc', velho=1, top='#5a6a3a',
                      baixo='#4a3a2a', sap='#2a1c12', mao=[('bengala', 1)]),
 'pipo': dict(tam=0.82, pele=P, cab='#c8904a', chapeu=('pena', '#6a8a3a', '#d0383a'), top='#e0c090', baixo='#3a5a3a', listras='#c8904a'),
 'osvaldo': dict(pele='#d89868', cab='#6a3a1a', barba='#6a3a1a', top='#c83a2a', listras='#7a1a1a', baixo='#3a4a6a', sap='#5a3a20',
                 chapeu=('gorro', '#7a4a2a'), mao=[('machado', 1)]),
 'ilka': dict(f=1, pele='#e8b088', cab='#a8582a', cab_e='longo', top='#eae4d4', saia='#eae4d4', cinto='#4a9a4a', barra='#4a9a4a',
              mao=[('frasco', -1, '#4a9a4a')]),
 'joca': dict(pele='#c88858', cab='#4a3a2a', barba='#4a3a2a', barba_e='cheia', chapeu=('capacete', '#e8c030'), top='#4a5a7a', baixo='#4a5a7a',
              colete='#8a6a4a', sap='#5a3a20', mao=[('picareta', 1)]),
 'kaya': dict(f=1, pele='#e8b088', cab='#b8562a', cab_e='rabo', chapeu=('capuz', '#3e6a32'), top='#8a5a32', baixo='#4a5a32', colete='#5a3820',
              sap='#3a2a1a', mao=[('arco', 1, '#a0703a')]),
 # ---- Arcádia
 'teodoro': dict(pele='#e8c0a0', cab='#8a7a6a', cab_e='curto', top='#2a3a6a', manto='#2a3a6a', frente='#c8d4ec', gola='#c8d4ec', mangona=1,
                 cinto='#7a5230', mao=[('frasco', 1, '#6ad8ff')]),
 'isolde': dict(f=1, pele='#e8c0a0', cab='#2a2030', cab_e='rabo', top='#2a3a6a', baixo='#2a3a6a', avental='#5a4a3a', sap='#2a2016',
                detalhe='#6ad8ff', mao=[('martelo', 1, '#c8d4ec')]),
 'celeste': dict(f=1, pele=P, cab='#e8e0c8', cab_e='longo', top='#1c2850', saia='#1c2850', pintas='#e8f0ff', cinto='#e8f0ff', mao=[('caneca', 1, '#c8d4ec')]),
 'aurelio': dict(pele='#e8c0a0', chapeu=('capuz', '#3a5aa8'), top='#3a5aa8', manto='#3a5aa8', mangona=1, cinto='#c8d4ec', mao=[('pergaminho', 1)]),
 'magnus': dict(pele='#e0b890', barba='#f0f0f0', barba_e='longa', cab='#f0f0f0', velho=1, chapeu=('mago', '#2a3a6a', '#c8d4ec'), top='#2a4a7a',
                manto='#2a4a7a', mangona=1, cinto='#8a6a4a', mao=[('cajado', 1)]),
 'elio': dict(pele=P, cab='#c8a060', top='#3a5aa8', baixo='#2a2a4a', sap='#2a2016', capa='#2a2a4a', detalhe='#c8d4ec', mao=[('gema', 1, '#9fe8ff')]),
 'tobias': dict(tam=0.88, pele='#e8b088', cab='#d8a040', chapeu=('mago', '#3a5aa8', '#e8c048'), top='#3a5aa8', baixo='#3a5aa8', sap='#5a3a20',
                cinto='#c8d4ec', mao=[('livro', -1, '#a83a3a')]),
 'odete': dict(f=1, pele='#e0a878', cab='#b8b8b8', cab_e='coque', velho=1, oculos='#e8f0ff', top='#2a5a5a', saia='#2a5a5a', gola='#f0ece0',
               mao=[('livro', 1, '#7a2a3a')]),
 'benedito': dict(pele='#e0a878', cab='#f0f0f0', barba='#f0f0f0', barba_e='longa', velho=1, chapeu=('mago', '#2a3a6a', '#e8e0a0'), top='#2a3a6a',
                  manto='#2a3a6a', pintas='#c8a048', mangona=1, cinto='#c8a048', mao=[('luneta', 1)]),
 'selene': dict(f=1, pele='#f0c8a8', cab='#e8ecf4', cab_e='longo', chapeu=('capuz', '#34458a'), top='#34458a', manto='#34458a', frente='#c8d4ec',
                barra='#c8d4ec', mangona=1, cinto='#c8d4ec', mao=[('cajado', 1, '#6ad8ff')]),
 # ---- Sahrem
 'kassim': dict(pele='#c88a5a', barba='#2a1c12', barba_e='cheia', chapeu=('turbante', '#c8323a', '#e8c048'), top='#2a5a8a', colete='#2a5a8a',
                manga='#f0e8d8', baixo='#e8dcc0', cinto='#c8323a', sap='#6a4a2a', mao=[('tapete', 1)]),
 'nadira': dict(f=1, pele='#b87a4a', cab='#2a1c12', chapeu=('lenco', '#d8c090'), top='#a87a4a', saia='#a87a4a', avental='#6a4a2a', cinto='#c8862a',
                curta=1, mao=[('martelo', 1, '#c8862a')]),
 'samira': dict(f=1, pele='#c88a5a', cab='#2a1c12', chapeu=('veu', '#c83a7a', '#e8c048'), top='#e07a2a', saia='#e07a2a', cinto='#c8862a',
                mao=[('caneca', 1, '#a8e0e8')]),
 'farid': dict(pele='#b87a4a', chapeu=('turbante', '#f0ece0'), barba='#2a1c12', barba_e='cavanhaque', top='#c8b088', manto='#c8b088',
               cinto='#7a4a2a', mao=[('faca', 1)]),
 'tarek': dict(pele='#a8703a', chapeu=('capuz', '#c8a46a'), orelhas=1, barba='#e8dcc0', barba_e='cheia', top='#6a5a4a', baixo='#8a7a5a', capa='#c8a46a',
               sap='#4a3020', broche='#c8862a', mao=[('lanca', 1)]),
 'zuri': dict(f=1, pele='#8a5a3a', cab='#1c1410', chapeu=('turbante', '#2a8a7a', '#e8c048'), top='#d8a030', saia='#d8a030', pintas='#c8323a',
              cinto='#c8323a', mao=[('frasco', 1, '#e8c048')]),
 'jamila': dict(f=1, pele='#a8703a', velho=1, cab='#c8c8c0', chapeu=('veu', '#3a7a5a'), top='#7a5a3a', saia='#7a5a3a', cinto='#8a6a3a',
                mao=[('bengala', 1, '#8a6a3a')]),
 'idris': dict(tam=0.78, pele='#b07040', cab='#1c1410', chapeu=('turbante', '#e8e0c8'), top='#3a8ac8', baixo='#e8dcc0', cinto='#e8c048', sap='#5a3a20'),
 'yasmin': dict(f=1, pele='#b87a4a', cab='#2a1c12', chapeu=('veu', '#7a3a8a'), top='#e07a2a', saia='#e07a2a', cinto='#e8c048', barra='#e8c048',
                mao=[('tapete', 1, '#3aa0a8')]),
 'omar': dict(pele='#b87a4a', chapeu=('turbante', '#f0ece0', '#3a6ab8'), barba='#d8d0c0', barba_e='cheia', top='#2a4a8a', manto='#2a4a8a',
              gola='#f4ecd0', cinto='#f4ecd0', mao=[('pergaminho', 1)]),
 # ---- Porto de Maresia
 'ruy': dict(pele='#e0a878', cab='#5a3a22', barba='#5a3a22', barba_e='bigode', chapeu=('palha', '#c8a060', '#2a5a8a'), top='#f4f0e4',
             listras='#2a5a8a', baixo='#3a3a4a', sap='#4a3020', mao=[('peixe', 1)]),
 'tristao': dict(pele='#c88858', cab='#3a2a1a', cab_e='careca', barba='#3a2a1a', barba_e='longa', top='#6a6e72', baixo='#3a3a4a', avental='#8a5a30',
                 sap='#4a3020', curta=1, mao=[('martelo', 1)]),
 'leonor': dict(f=1, pele='#e0a878', cab='#8a3a2a', cab_e='longo', top='#f4f0e4', saia='#2a6a7a', avental='#f2eee4', curta=1, mao=[('caneca', 1)]),
 'iara': dict(f=1, pele='#b07a50', cab='#2a1a14', cab_e='solto', top='#2a7a8a', saia='#1c5a6a', cinto='#c8a048', mao=[('rede', 1, '#c8a048')]),
 'gaspar': dict(pele='#e0a878', chapeu=('tricornio', '#2a2a3a', '#d8d8d8'), barba='#c8c8c8', barba_e='cheia', top='#2a3a6a', baixo='#2a3a6a',
                capa='#2a2a3a', fivela='#c8a048', sap='#4a3020', mao=[('luneta', 1)]),
 'quim': dict(pele='#e0a878', cab='#6a4a2a', chapeu=('bandana', '#d0403a'), top='#f4f0e4', listras='#2a5a8a', baixo='#5a4a3a', sap='#4a3020',
              mao=[('remo', 1)]),
 'marina': dict(f=1, pele='#e0a878', cab='#a85a2a', cab_e='rabo', chapeu=('bandana', '#2a6a8a'), top='#e8dcc0', baixo='#5a7a8a', sap='#4a3020',
                mao=[('peixe', 1, '#9ab8c8')]),
 'anselmo': dict(pele='#e0a878', barba='#e8e8e8', barba_e='cheia', cab='#d8d8d8', velho=1, chapeu=('gorro', '#2a3a5a', '#1c2840'), top='#3a4a5a',
                 baixo='#3a4a5a', sap='#4a3020', mao=[('lanterna', 1, '#ffe070')]),
 'ondina': dict(f=1, pele='#c88858', cab='#1a1414', cab_e='longo', chapeu=('tricornio', '#8a2a2a'), top='#f4f0e4', baixo='#2a2a3a', cinto='#e8c048',
                sap='#4a3020', mao=[('espada', 1)]),
 # ---- Altaforja
 'greta': dict(f=1, pele=P, cab='#c8501a', cab_e='tranca', chapeu=('pompom', '#c8501a', '#e8c048'), top='#6a4a3a', baixo='#4a5a6a', sap='#4a3020',
               xale='#8a3010'),
 'ferraz': dict(pele='#c88858', cab='#6a6a72', cab_e='careca', barba='#8a8a94', barba_e='longa', top='#5a4a3a', baixo='#3a3a42', avental='#6a4224',
                barriga=1, sap='#4a3020', mao=[('martelo', 1)]),
 'tereza': dict(f=1, pele='#e0a878', cab='#c8a050', cab_e='tranca', top='#f0e8d8', saia='#5a4a3a', colete='#8a3a2a', avental='#f0e8d8',
                mao=[('caneca', 1)]),
 'agnes': dict(f=1, pele='#e0a878', cab='#3a2a1a', cab_e='coque', top='#4a5a7a', saia='#3a4a6a', cinto='#5a3a22', mao=[('livro', 1, '#c8501a')]),
 'baldo': dict(pele='#d8a070', cab='#7a6a5a', cab_e='careca', barba='#d8d8d8', barba_e='longa', velho=1, top='#5a4a3a', baixo='#5a4a3a',
               capa='#5a3a22', sap='#4a3020', mao=[('picareta', 1, '#9aa4b0')]),
 'tilo': dict(pele='#e0a878', cab='#5a3a22', chapeu=('pompom', '#2a5a3a', '#1c3e28'), top='#8a6a3a', baixo='#4a3a2a', colete='#5a3a22', sap='#4a3020',
              mao=[('chicote', 1, '#5a3a22')]),
 'pedrinho': dict(tam=0.8, pele='#e0a878', cab='#a85a2a', top='#6a8aa8', baixo='#4a4a5a', avental='#8a5a30', sap='#4a3020', mao=[('martelo', 1)]),
 'dora': dict(f=1, pele='#c88858', cab='#3a2a1a', cab_e='rabo', chapeu=('capacete', '#e8c048'), top='#7a5a3a', baixo='#3a3a48', colete='#5a3a22',
              sap='#4a3020', mao=[('picareta', 1, '#9aa4b0')]),
 'clotilde': dict(f=1, pele='#e8b088', chapeu=('capuz', '#8a3a1a'), top='#a84a1a', manto='#a84a1a', mangona=1, cinto='#5a3a22',
                  mao=[('tocha', 1)]),
}

G = GENTE.get(WHO)
if not G: raise SystemExit('desconhecido: ' + WHO)
pessoa(G)

# ----- passes de ID (material + grupo + profundidade) e de luz
def mk_emit(i, g):
    m = bpy.data.materials.new('id%d_%d' % (i, g)); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    cc = nt.nodes.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = (i+1)/64.0; cc.inputs[1].default_value = (g+1)/128.0
    cd = nt.nodes.new('ShaderNodeCameraData'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.01
    nt.links.new(cd.outputs['View Z Depth'], mt.inputs[0]); nt.links.new(mt.outputs[0], cc.inputs[2])
    nt.links.new(cc.outputs[0], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
DF = bpy.data.materials.new('luz'); DF.use_nodes = True; nt = DF.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
EM = {}; meshes = [o for o in sc.objects if o.type == 'MESH']
assert len(MATS) < 64 and len(GRPS) < 128

W, H = 28, 32; E = math.radians(18); MARGIN = 3.0
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W; cam_d.sensor_fit = 'HORIZONTAL'; cam_d.clip_end = 1000
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
look = Vector((0, 0, (H/2 - MARGIN)/math.cos(E)))
cam.location = look + Vector((0, -math.cos(E), math.sin(E)))*80; cam.rotation_euler = (math.pi/2 - E, 0, 0)
sun_d = bpy.data.lights.new('sol', 'SUN'); sun_d.energy = 2.6; sun_d.angle = 0
sun = bpy.data.objects.new('sol', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(40), math.radians(-35), math.radians(-20)))
sc.world = bpy.data.worlds.new('mundo'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.32, 0.32, 0.34, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 1; sc.cycles.filter_width = 0.01; sc.render.film_transparent = True
sc.render.resolution_x = W*UP; sc.render.resolution_y = H*UP
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
sc.view_settings.view_transform = 'Standard'
# passe do relevo: a normal de cada ponto, vista pela câmera (x direita, y cima, z para a tela), guardada como cor
NM = bpy.data.materials.new('nor'); NM.use_nodes = True; _nt = NM.node_tree
for _n in list(_nt.nodes): _nt.nodes.remove(_n)
_g = _nt.nodes.new('ShaderNodeNewGeometry'); _vt = _nt.nodes.new('ShaderNodeVectorTransform'); _vt.vector_type = 'NORMAL'; _vt.convert_from = 'WORLD'; _vt.convert_to = 'CAMERA'
_ma = _nt.nodes.new('ShaderNodeVectorMath'); _ma.operation = 'MULTIPLY_ADD'; _ma.inputs[1].default_value = (0.5, 0.5, 0.5); _ma.inputs[2].default_value = (0.5, 0.5, 0.5)
_e = _nt.nodes.new('ShaderNodeEmission'); _o = _nt.nodes.new('ShaderNodeOutputMaterial')
_nt.links.new(_g.outputs['Normal'], _vt.inputs[0]); _nt.links.new(_vt.outputs[0], _ma.inputs[0]); _nt.links.new(_ma.outputs[0], _e.inputs['Color']); _nt.links.new(_e.outputs[0], _o.inputs[0])
def setp(p):
    for o in meshes:
        k = (o['mat'], o['grp'])
        if k not in EM: EM[k] = mk_emit(*k)
        m = EM[k] if p == 'id' else NM if p == 'nor' else DF
        if len(o.data.materials): o.data.materials[0] = m
        else: o.data.materials.append(m)
    bg.inputs['Strength'].default_value = 0 if p in ('id', 'nor') else 1; sun.hide_render = p in ('id', 'nor')
def rr(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path); a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
    bpy.data.images.remove(img); os.remove(path); return a
# ----- poses: cada quadro parte da pose parada (guardada aqui) e mexe só o que precisa
root, body, head, arms, lado = (PARTE[k] for k in ('root', 'body', 'head', 'arms', 'lado'))
BASE = {o.name: (tuple(o.rotation_euler), tuple(o.location)) for o in (body, head, arms[1], arms[-1])}
livre = -lado if lado else -1  # o braço do gesto de conversa: o que não segura nada
def quadro(k):
    for o in (body, head, arms[1], arms[-1]): o.rotation_euler, o.location = BASE[o.name][0], BASE[o.name][1]
    if k == 1:  # respira: o peito sobe um pouco e os braços abrem
        body.location.z += 0.35; head.rotation_euler.x -= 0.06
        for s in (-1, 1): arms[s].rotation_euler.y += s*0.06
    elif k in (2, 3):  # fala: a mão livre se abre para a frente, a cabeça acompanha
        a = arms[livre]; a.rotation_euler = (-2.0 if k == 2 else -1.3, livre*(0.85 if k == 2 else 0.35), 0)
        head.rotation_euler = (0.08 if k == 3 else -0.05, 0, livre*0.12)
    elif k in (4, 5):  # o ofício: ergue e baixa o que tem na mão (martelo bate, caneca sobe); sem nada, olha para os lados
        if lado:
            a = arms[lado]; r = a.rotation_euler; a.rotation_euler = (r.x - (1.9 if k == 4 else 0.3), r.y, r.z)
            head.rotation_euler = (0.1 if k == 5 else -0.08, 0, 0)
        else: head.rotation_euler = (0, 0, 0.45 if k == 4 else -0.45)
# retrato para as conversas (js/51-retratos.js, 24/12/2026): cabeça e ombros, de 3/4, com o quádruplo de detalhe (48×48 depois do pixelar)
if '--retrato' in sys.argv:
    RW, RUP, ER = 13, 15, math.radians(6)
    bpy.context.view_layer.update(); hz = head.matrix_world.translation.z
    cam_d.ortho_scale = RW; sc.render.resolution_x = sc.render.resolution_y = RW*RUP
    tgt = Vector((0, 0, hz - 1.4))
    cam.location = tgt + Vector((0, -math.cos(ER), math.sin(ER)))*80; cam.rotation_euler = (math.pi/2 - ER, 0, 0)
    root.rotation_euler = (0, 0, math.radians(22)); quadro(0)
    setp('id'); a = rr('/tmp/_r_%s_id.exr' % WHO); setp('luz'); b = rr('/tmp/_r_%s_luz.exr' % WHO)
    idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*64-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*128-1), -1)
    S = np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100], -1).astype(np.float16)
    np.savez_compressed(os.path.join(OUT, 'r_' + WHO + '.npz'), mats=np.array(MATS), R=S); print('OK retrato', WHO); sys.exit()
DIRS5 = [('S', 0), ('SE', 1), ('E', 2), ('O', 6), ('SO', 7)]; res = {}
for dn, di in DIRS5:
    root.rotation_euler = (0, 0, math.radians(45*di))
    for k in range(6):
        quadro(k)
        setp('id'); a = rr('/tmp/_g_%s_id.exr' % WHO); setp('luz'); b = rr('/tmp/_g_%s_luz.exr' % WHO); setp('nor'); N = rr('/tmp/_g_%s_nor.exr' % WHO)
        idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*64-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*128-1), -1)
        S = np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100, N[..., 0], N[..., 1], N[..., 2]], -1).astype(np.float16)
        m = S[..., 2] > .5
        if m[0].any() or m[:, 0].any() or m[:, -1].any(): print('AVISO borda', WHO, dn, k)
        res['%s_%d' % (dn, k)] = S
np.savez_compressed(os.path.join(OUT, 'g_' + WHO + '.npz'), mats=np.array(MATS), **res)
print('OK', WHO, len(MATS), len(GRPS))
