# Ecos de Valdoria - monstros comuns no Blender (etapa 2 da troca da arte).
# Uso (a partir de arte/):  python3 modelos/monstros.py --who slime
# 1 unidade = 1 pixel do mundo do jogo. Render 8 direções x (parado + 4 quadros andando), frente virada para -Y.
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler, noise

WHO = sys.argv[sys.argv.index('--who')+1]
OUT = 'render'; os.makedirs(OUT, exist_ok=True)
UP = 8
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MATS, GRPS = [], []
# variantes: o mesmo modelo com outras cores (material antigo -> novo)
REMAP = {'urso': {'branco_n': '#8a5a30'},  # Forma de Urso do Druida (28/12/2026): o Urso Branco em marrom
         'sentinelaR': {'pedra': 'pedra_az', 'musgo': 'pedra_az'},
         'gaivota': {'abutre': 'cinza', 'abutre_cl': 'asa_br', 'pele_ab': 'asa_br'},
         'gaviao': {'abutre': 'gaviao', 'abutre_cl': 'asa_br', 'pele_ab': 'asa_br'},
         'loboN': {'chacal': 'branco_n', 'esq_claro': 'branco_n', 'roupa': 'cinza', 'olho_am': 'celeste'},
         'cabra': {'chacal': 'branco_n', 'esq_claro': 'branco_n', 'roupa': 'pelo_pg'},
         'aprendiz': {'manto_k': 'robe_az', 'ouro': 'cinza', 'olho_verm': 'eco_br', 'orbe': 'eco_br', 'void': 'void', 'madeira': 'madeira_esc'},
         'ratazana': {'guax': '#6a5e58', 'guax_cl': '#8a7e76', 'mascara': '#4a3e38'},
         'mineiroA': {'zumbi': '#8ac8c0', 'roupa': '#4a7a78', 'couro_esc': '#2a4a4a', 'olho_am': '#ffffff', 'capacete': '#6a7a5a', 'madeira': '#5a6a6a'},
         'besouroP': {'escar': '#7a5a2a', 'amarelo': '#ff9a3a'},
         'escoria': {'geleia': '#c84a1a', 'geleia_br': '#ffd060', 'olho': '#2a1410'},
         'sentinelaF': {'pedra': '#6a6e7a', 'musgo': '#5a3a22', 'runa_c': '#ff9a3a'},
         'korvath': {'pedra': '#7a6a5e', 'musgo': '#5a5e6a', 'runa_c': '#ff8a2a'},
         'enguia': {'jiboia': '#2a8ab0', 'amarelo': '#7ae8ff', 'esq_claro': '#a8d8e8'},
         'eremita': {'carang': '#d85a3a', 'esq_claro': '#e8b090'},
         'coralV': {'pedra': '#e86a7a', 'musgo': '#ff9a9a', 'runa_c': '#3a1a2a'},
         'marujoF': {'veu': '#5a9a98', 'turbante': '#3a6a6a', 'pele_pg': '#a8e0d8', 'vermelho': '#2a4a4a', 'olho_am': '#ffffff', 'mascara': '#2a3a3a', 'couro': '#3a5a58', 'musgo': '#4a8a6a', 'ouro': '#8ac8c0', 'aco': '#8ab0b0', 'osso': '#c8e8e0'},
         'morvane': {'veu': '#1e2e48', 'turbante': '#2a2a34', 'pele_pg': '#a8e0d8', 'vermelho': '#8a2a2a', 'olho_am': '#7affe8', 'mascara': '#1a1a24', 'musgo': '#3a7a6a', 'ouro': '#e8c048', 'couro': '#3a2a22'},
         'corsario': {'veu': 'capa', 'turbante': 'roupa', 'pele_pg': 'pele_af', 'vermelho': 'couro_esc', 'olho_am': 'olho_verm'}}.get(WHO, {})
def mid(n):
    n = REMAP.get(n, n)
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

def sph(name, r, loc, mat, parent=None, s=(1,1,1), lumpy=0, seed=0, cut=None, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    if cut: bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context='VERTS')
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    if lumpy:
        bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*noise.noise(v.co*0.6 + Vector((seed, seed*2, 0)))
    return ob_bm(name, bm, mat, parent, loc, rot)

def box(name, size, loc, mat, parent=None, bevel=0.3, rot=(0,0,0), lumpy=0, seed=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.verts[:]+bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    if lumpy:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*noise.noise(v.co*0.5 + Vector((seed, seed*3, 1)))
    return ob_bm(name, bm, mat, parent, loc, rot, smooth=bevel > 0)

def rugo(ob, amp=0.3, freq=0.9, sul=0, nsul=0, cuts=2, seed=0):
    """textura no próprio modelo: subdivide e mexe a superfície (ruído fino e, com nsul, sulcos em volta do eixo z, como casca ou dobras de pano)"""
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

def emp(name, loc, parent=None, rot=(0,0,0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    e['r0'] = list(rot); e['l0'] = list(loc)
    return e

def rest(e, dx=0, dy=0, dz=0):
    r = e['r0']; e.rotation_euler = (r[0]+dx, r[1]+dy, r[2]+dz)
def lift(e, z):
    l = e['l0']; e.location = (l[0], l[1], l[2]+z)

root = emp('raiz', (0,0,0))
ANIM = []
W_ = lambda t: 0 if t is None else t
def andar(legs, amp=0.5, body=None, bob=0.3, ax=0):
    """legs: [(empty, fase)] balançam em X; body sobe e desce"""
    def f(t):
        for h, ph in legs:
            v = 0 if t is None else amp*math.sin(t + ph)
            rest(h, dx=v) if ax == 0 else rest(h, dy=v)
        if body is not None: lift(body, 0 if t is None else bob*abs(math.sin(t)))
    ANIM.append(f)

def olhos(head, y, z, dx, r, mat='olho', s=(1, 0.6, 1.2)):
    for k in (-1, 1): sph('olho%d' % k, r, (k*dx, y, z), mat, head, s=s)

def humanoide(pele, tronco_mat, h_perna=4.6, larg=5.6, alt_tronco=5.2, braco=4.6, cabeca_r=3.0, grosso=1.0):
    """corpo básico de pé (pernas, tronco, braços e cabeça); devolve as partes para enfeitar"""
    body = emp('corpo', (0, 0, 0), root); legs = []; arms = {}
    for k in (-1, 1):
        hp = emp('quadril%d' % k, (k*larg*0.24, 0, h_perna), body)
        seg('perna%d' % k, (0, 0, 0), (0, 0, -h_perna+0.8), 1.0*grosso, 0.85*grosso, pele, hp)
        legs.append((hp, 0 if k < 0 else math.pi)); arms['pe%d' % k] = hp
    tr = emp('tronco', (0, 0, h_perna), body)
    for k in (-1, 1):
        sh_ = emp('ombro%d' % k, (k*(larg/2+0.4), 0, alt_tronco-0.6), tr, rot=(0, k*0.12, 0))
        seg('braco%d' % k, (0, 0, 0), (0, 0, -braco), 0.85*grosso, 0.75*grosso, pele, sh_)
        sph('mao%d' % k, 0.85*grosso, (0, 0, -braco-0.3), pele, sh_)
        legs.append((sh_, math.pi if k < 0 else 0)); arms[k] = sh_
    head = emp('cabeca', (0, 0, alt_tronco + cabeca_r*0.9), tr)
    return body, tr, head, legs, arms

# =====================================================================================
if WHO in ('slime', 'escoria'):        # Geleia (e a Escória Viva, da mina): gota verde que pula
    ELEV, FRAME, MARGIN = 30, (20, 18), 2
    body = emp('corpo', (0, 0, 0), root)
    gel = emp('gel', (0, 0, 0), body)
    sph('gota', 6.6, (0, 0, 4.6), 'geleia', gel, s=(1, 0.95, 0.78), cut=lambda c: c.z < -4.6/0.78)
    sph('topo', 2.2, (0, 0.8, 10.2), 'geleia', gel, s=(1, 1, 0.9))
    sph('brilho', 1.3, (-2.8, -3.4, 7.6), 'geleia_br', gel, s=(1, 0.6, 1.3))
    sph('brilho2', 0.6, (-1.6, -4.4, 6.3), 'geleia_br', gel)
    olhos(gel, -5.6, 5.2, 1.9, 0.9, s=(0.9, 0.5, 1.4))
    seg('boca', (-0.9, -5.7, 3.4), (0.9, -5.7, 3.4), 0.35, 0.35, 'olho', gel)
    def f(t):
        a = 0 if t is None else math.sin(t*2)
        gel.scale = (1 + 0.08*a, 1 + 0.08*a, 1 - 0.12*a)
        lift(body, 0 if t is None else 1.6*max(0, -a))
    ANIM.append(f)

elif WHO in ('esporinho', 'esporov'):   # cogumelos andantes
    vv = WHO == 'esporov'
    ELEV, FRAME, MARGIN = 30, (26, 30) if not vv else (30, 34), 2
    capm, pm = ('esp_roxo', 'esp_luz') if vv else ('cogumelo', 'branco')
    K = 1.35 if vv else 1.25
    body = emp('corpo', (0, 0, 0), root)
    legs = []
    for k in (-1, 1):
        h = emp('pe%d' % k, (k*1.4*K, 0, 1.4), body)
        sph('pezinho%d' % k, 1.1*K, (0, -0.4, -0.6), 'caule', h, s=(1, 1.4, 0.7)); legs.append((h, 0 if k < 0 else math.pi))
    sph('caule', 2.7*K, (0, 0, 4.2*K), 'caule', body, s=(1, 0.95, 1.4))
    olhos(body, -2.5*K, 3.7*K, 1.05*K, 0.6*K, s=(0.9, 0.5, 1.5))
    seg('boca', (-0.5*K, -2.55*K, 2.4*K), (0.5*K, -2.55*K, 2.4*K), 0.25, 0.25, 'olho', body)
    cap = emp('chapeu', (0, 0, 9.0*K), body)
    sph('chapeu', 6.0*K, (0, 0, 0), capm, cap, s=(1, 1, 0.62), cut=lambda c: c.z < -1.2)
    sph('aba', 5.5*K, (0, 0, -0.4), 'caule', cap, s=(1, 1, 0.22))
    import random; rnd = random.Random(7 if vv else 3)
    for i in range(9 if vv else 7):
        a = rnd.uniform(0, 2*math.pi); el = rnd.uniform(0.25, 1.1)
        p = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el)))
        sph('pinta%d' % i, rnd.uniform(0.8, 1.2)*K, (p.x*5.75*K, p.y*5.75*K, p.z*6.0*K*0.62), pm, cap, s=(1, 1, 0.5),
            rot=Vector((0, 0, 1)).rotation_difference(p).to_euler())
    if vv:
        for i, (x, y, z) in enumerate(((-6, -2, 9), (6.5, 1, 11), (-3, 3, 14), (4, -4, 13.5))):
            sph('esporo%d' % i, 0.6, (x, y, z), 'esp_luz', body)
    andar(legs, 0.6, body, 0.5)
    ANIM.append(lambda t: rest(cap, dy=0 if t is None else 0.08*math.sin(t)))

elif WHO == 'esquilo':    # Esquilo Ruivo, com o rabo enorme
    ELEV, FRAME, MARGIN = 30, (22, 21), 2.5
    body = emp('corpo', (0, 0, 0), root)
    sph('tronco', 1, (0, 0.6, 4.4), 'esquilo', body, s=(2.6, 3.6, 2.8))
    sph('barriga', 1, (0, -1.2, 3.9), 'esq_claro', body, s=(1.9, 2.0, 2.2))
    head = emp('cabeca', (0, -2.8, 7.2), body)
    sph('cranio', 2.5, (0, 0, 0), 'esquilo', head, s=(1, 1.05, 0.95))
    sph('focinho', 1.3, (0, -2.0, -0.7), 'esq_claro', head, s=(1.1, 1, 0.8))
    sph('nariz', 0.45, (0, -3.2, -0.4), 'olho', head)
    box('dentes', (0.9, 0.3, 0.7), (0, -3.0, -1.5), 'dente', head, bevel=0.05)
    olhos(head, -1.8, 0.6, 1.25, 0.55, s=(1, 0.6, 1.2))
    for k in (-1, 1):
        seg('orelha%d' % k, (k*1.3, 0.3, 1.6), (k*1.9, 0.6, 3.8), 0.8, 0.15, 'esquilo', head)
        seg('tufo%d' % k, (k*1.9, 0.6, 3.6), (k*2.1, 0.7, 4.4), 0.35, 0.05, 'esq_claro', head)
    tail = emp('rabo', (0, 3.6, 3.8), body)
    pts = [(0, 0, 0), (0, 2, 1.8), (0, 3.2, 4.6), (0, 3.0, 7.6), (0, 1.6, 10.0), (0, 0.4, 11.0)]
    for i, p in enumerate(pts):
        sph('cau%d' % i, (1.6, 2.4, 2.9, 2.9, 2.5, 1.8)[i], p, 'esquilo' if i < 5 else 'esq_claro', tail, lumpy=0.5, seed=i*3)
    legs = []
    for nm, x, y, z, ph in (('fe', -1.3, -1.6, 3.2, 0), ('fd', 1.3, -1.6, 3.2, math.pi), ('te', -1.8, 2.0, 3.0, math.pi), ('td', 1.8, 2.0, 3.0, 0)):
        h = emp('perna'+nm, (x, y, z), body)
        seg('perna'+nm, (0, 0, 0), (0, -0.3, -z+0.6), 0.75, 0.55, 'esquilo', h)
        sph('pata'+nm, 0.65, (0, -0.6, -z+0.5), 'esq_claro', h, s=(1, 1.4, 0.6)); legs.append((h, ph))
    andar(legs, 0.7, body, 0.8)
    ANIM.append(lambda t: rest(tail, dx=0 if t is None else 0.15*math.sin(t*2)))

elif WHO == 'verme':      # Verme-de-Cauda: anéis rosados que ondulam
    ELEV, FRAME, MARGIN = 32, (30, 26), 5
    body = emp('corpo', (0, -5.0, 0), root)
    SEGS = []
    for i in range(7):
        r = (3.4, 3.7, 3.6, 3.3, 2.9, 2.4, 1.8)[i]
        e = emp('anel%d' % i, (0, -3.0 + i*2.5 - (1.2 if i == 0 else 0), r*0.85 + (4.2 if i == 0 else 1.4 if i == 1 else 0)), body)
        sph('seg%d' % i, r, (0, 0, 0), 'verme' if i % 2 == 0 else 'verme_esc', e, s=(1, 0.7, 0.9))
        if i > 0: sph('dorso%d' % i, r*0.45, (0, 0, r*0.75), 'verme_esc' if i % 2 == 0 else 'verme', e, s=(1.2, 0.8, 0.5))
        SEGS.append((e, i))
    seg('ferrao', (0, 14.2, 1.6), (0, 16.8, 3.8), 1.0, 0.1, 'dente', body)
    hd = SEGS[0][0]
    sph('boca', 1.6, (0, -2.4, 0.2), 'lingua', hd, s=(1, 0.4, 0.9))
    for k in range(5):
        a = math.radians(k*72 + 36)
        cone('dente%d' % k, 0.35, 0.05, 0.9, (math.cos(a)*1.4, -2.55, math.sin(a)*1.3 + 0.2), 'dente', hd, rot=(math.radians(90), 0, 0), seg=6)
    olhos(hd, -1.9, 1.6, 1.4, 0.5, s=(1, 0.6, 1))
    def f(t):
        for e, i in SEGS:
            l = e['l0']
            if t is None: e.location = l; continue
            e.location = (l[0] + 0.9*math.sin(t + i*0.9), l[1], l[2] + 0.5*max(0, math.sin(t*1 - i*0.9)))
    ANIM.append(f)

elif WHO == 'aranha':     # Aranha do Pântano
    ELEV, FRAME, MARGIN = 34, (30, 25), 3
    body = emp('corpo', (0, 0, 0), root)
    sph('abdome', 1, (0, 4.0, 4.6), 'aranha', body, s=(3.9, 4.6, 3.6))
    for i, (x, y) in enumerate(((0, 2.0), (0, 4.2), (0, 6.4))):
        sph('marca%d' % i, 0.8 - i*0.15, (x, y, 8.1 - abs(i-1)*0.3), 'lingua', body, s=(1.4, 1, 0.4))
    sph('torax', 2.5, (0, -1.6, 4.2), 'aranha', body, s=(1, 1.1, 0.85))
    for k in (-1, 1):
        seg('quelicera%d' % k, (k*0.8, -3.6, 3.6), (k*0.6, -4.6, 2.2), 0.55, 0.15, 'dente', body)
        for j, (ex, ez) in enumerate(((0.9, 5.4), (0.4, 5.8))):
            sph('olho%d_%d' % (k, j), 0.55 - j*0.15, (k*ex, -3.6 + j*0.5, ez), 'olho_verm', body)
    legs = []
    for k in (-1, 1):
        for j in range(4):
            ang = math.radians((-50, -15, 15, 50)[j])
            h = emp('pata%d_%d' % (k, j), (k*1.8, -1.6 + j*0.9 - 1.2, 4.6), body, rot=(0, 0, k*ang*-1))
            seg('coxa%d%d' % (k, j), (0, 0, 0), (k*4.2, 0, 2.4), 0.6, 0.5, 'aranha', h)
            seg('canela%d%d' % (k, j), (k*4.2, 0, 2.4), (k*6.8, 0, -4.4), 0.5, 0.2, 'aranha', h)
            legs.append((h, (j % 2)*math.pi + (0 if k < 0 else math.pi)))
    def f(t):
        for h, ph in legs: rest(h, dy=0 if t is None else 0.25*math.sin(t*2 + ph), dz=0 if t is None else 0.25*math.cos(t*2 + ph))
        lift(body, 0 if t is None else 0.3*abs(math.sin(t*2)))
    ANIM.append(f)

elif WHO in ('esqueleto', 'esqArq'):  # Esqueleto Guerreiro (escudo e espada) e Esqueleto Arqueiro (capuz, arco e aljava)
    arq = WHO == 'esqArq'
    ELEV, FRAME, MARGIN = 20, (26, 26), 2.2
    body = emp('corpo', (0, 0, 0), root); legs = []
    for k in (-1, 1):
        hp = emp('quadril%d' % k, (k*1.3, 0, 7.0), body)
        seg('femur%d' % k, (0, 0, 0), (0, 0, -3.4), 0.5, 0.45, 'osso', hp)
        sph('joelho%d' % k, 0.65, (0, 0, -3.5), 'osso', hp)
        seg('tibia%d' % k, (0, 0, -3.5), (0, 0, -6.4), 0.45, 0.4, 'osso', hp)
        sph('pe%d' % k, 0.7, (0, -0.5, -6.6), 'osso', hp, s=(1, 1.6, 0.6)); legs.append((hp, 0 if k < 0 else math.pi))
    sph('bacia', 1, (0, 0, 7.2), 'osso', body, s=(2.3, 1.3, 1.0))
    tr = emp('tronco', (0, 0, 7.4), body)
    seg('espinha', (0, 0.6, 0), (0, 0.6, 5.6), 0.45, 0.45, 'osso', tr)
    for i in range(4):
        z = 2.4 + i*1.1; r = (1.9, 2.3, 2.4, 2.2)[i]
        cone('costela%d' % i, r, r, 0.45, (0, 0.2, z), 'osso', tr, seg=18, caps=False)
    box('esterno', (0.6, 0.5, 3.6), (0, -2.0, 4.0), 'osso', tr, bevel=0.15)
    box('clavicula', (5.6, 0.7, 0.6), (0, 0, 6.2), 'osso', tr, bevel=0.2)
    head = emp('cabeca', (0, 0, 9.4), tr)
    sph('cranio', 2.6, (0, 0, 0.2), 'osso', head, s=(1, 1.05, 1))
    box('maxila', (2.8, 2.2, 1.4), (0, -1.4, -2.0), 'osso', head, bevel=0.4)
    box('dentes', (2.2, 0.3, 0.4), (0, -2.55, -1.8), 'olho', head, bevel=0)
    for k in (-1, 1):
        sph('orbita%d' % k, 0.85, (k*1.0, -2.2, 0.3), 'olho', head, s=(1, 0.6, 1.1))
        sph('brilho%d' % k, 0.35, (k*1.0, -2.6, 0.3), 'celeste' if arq else 'olho_verm', head)
    box('nariz', (0.5, 0.4, 0.7), (0, -2.6, -0.8), 'olho', head, bevel=0)
    arms = {}
    for k in (-1, 1):
        sh_ = emp('ombro%d' % k, (k*3.0, 0, 6.0), tr, rot=(0, k*0.1, 0))
        seg('umero%d' % k, (0, 0, 0), (0, 0, -3.0), 0.45, 0.4, 'osso', sh_)
        seg('radio%d' % k, (0, 0, -3.0), (0, -1.2, -5.4), 0.4, 0.35, 'osso', sh_)
        sph('mao%d' % k, 0.6, (0, -1.3, -5.7), 'osso', sh_)
        legs.append((sh_, math.pi if k < 0 else 0)); arms[k] = sh_
    if arq:
        sph('capuz', 2.95, (0, 0.35, 0.4), 'capuz', head, s=(1.05, 1.05, 1.08), cut=lambda c: c.y < -1.2 and c.z < 2.0)
        cone('ponta_c', 1.2, 0.1, 2.0, (0, 2.4, 1.0), 'capuz', head, rot=(math.radians(-70), 0, 0), seg=10)
        sph('capa', 1, (0, 0.8, 5.4), 'capuz', tr, s=(3.2, 2.2, 1.6))
        seg('capa_c', (0, 1.6, 5.4), (0, 2.2, 0.6), 2.6, 3.0, 'capuz', tr)
        aj = emp('aljava', (1.2, 2.4, 4.0), tr, rot=(math.radians(-15), math.radians(20), 0))
        seg('aljava', (0, 0, -2.0), (0, 0, 2.6), 0.9, 1.0, 'couro', aj)
        for i in range(3): seg('flecha%d' % i, (0.3*(i-1), 0, 2.4), (0.35*(i-1), 0, 3.8), 0.2, 0.25, 'osso', aj, n=5)
        bw = emp('arco', (0, -1.4, -5.7), arms[-1], rot=(0, 0, 0))
        pts = [(0, -2.4*math.sin(math.radians(-60 + k*15)) + 2.6, 0) for k in range(9)]
        pts = [(0, -0.8 - 1.4*math.cos(math.radians(-60 + k*15)), 4.2*math.sin(math.radians(-60 + k*15))) for k in range(9)]
        for i in range(8): seg('arco%d' % i, pts[i], pts[i+1], 0.35, 0.35, 'madeira', bw, n=6)
        seg('corda', pts[0], pts[-1], 0.1, 0.1, 'osso', bw, n=4)
        andar(legs, 0.45, body, 0.3)
if WHO == 'esqueleto':
    sw = emp('espada', (0, -1.4, -5.7), arms[1], rot=(math.radians(-60), 0, 0))
    box('lamina', (0.9, 0.35, 6.8), (0, 0, 4.2), 'aco', sw, bevel=0.1)
    box('guarda', (2.4, 0.6, 0.5), (0, 0, 0.7), 'ferro_esc', sw, bevel=0.1)
    seg('cabo', (0, 0, -0.6), (0, 0, 0.5), 0.3, 0.3, 'couro', sw)
    shd = emp('escudo', (-0.6, -1.6, -4.4), arms[-1], rot=(0, 0, math.radians(-20)))
    cone('escudo', 3.0, 3.0, 0.6, (0, 0, 0), 'madeira', shd, rot=(math.radians(90), 0, 0), seg=20)
    cone('aro', 3.2, 3.2, 0.7, (0, 0.05, 0), 'ferro_esc', shd, rot=(math.radians(90), 0, 0), seg=20, caps=False)
    sph('umbo', 1.0, (0, -0.4, 0), 'aco', shd, s=(1, 0.6, 1))
    andar(legs, 0.45, body, 0.3)

if WHO in ('esqueleto', 'esqArq', 'slime', 'escoria', 'esporinho', 'esporov', 'esquilo', 'verme', 'aranha'): pass
elif WHO == 'orc':        # Orc Saqueador: verde, presas e machado
    ELEV, FRAME, MARGIN = 20, (28, 26), 2.2
    body, tr, head, legs, arms = humanoide('orc', 'couro', h_perna=4.4, larg=6.4, alt_tronco=5.4, braco=4.6, cabeca_r=2.6, grosso=1.25)
    for k in (-1, 1):
        sph('bota%d' % k, 1.4, (0, -0.4, -3.9), 'couro_esc', arms['pe%d' % k], s=(1, 1.4, 0.8))
        sph('ombreira%d' % k, 1.6, (0, 0, 0.2), 'ferro_esc', arms[k], s=(1.1, 1.1, 0.8))
    box('barriga', (6.6, 4.4, 4.6), (0, 0, 2.4), 'orc', tr, bevel=1.3)
    box('colete', (7.0, 4.6, 3.2), (0, 0.15, 3.6), 'couro', tr, bevel=1.0)
    box('tanga', (5.6, 3.8, 2.0), (0, 0, 0.0), 'couro_esc', tr, bevel=0.6)
    box('cinto', (6.8, 4.6, 0.8), (0, 0, 1.2), 'couro_esc', tr, bevel=0.3)
    box('fivela', (1.0, 0.4, 0.8), (0, -2.35, 1.2), 'ouro', tr, bevel=0.1)
    sph('cranio', 2.7, (0, 0, 0), 'orc', head, s=(1.05, 1, 0.92))
    box('mandibula', (3.8, 2.6, 1.8), (0, -1.4, -1.6), 'orc', head, bevel=0.7)
    for k in (-1, 1):
        seg('presa%d' % k, (k*1.2, -2.6, -1.6), (k*1.4, -2.9, 0.0), 0.4, 0.08, 'dente', head, n=8)
        seg('orelha%d' % k, (k*2.4, 0, 0.4), (k*4.0, 0.6, 1.0), 0.8, 0.1, 'orc', head)
        box('olho%d' % k, (0.7, 0.4, 0.5), (k*1.0, -2.45, 0.5), 'olho_am', head, bevel=0.05)
        box('sobr%d' % k, (1.4, 0.6, 0.5), (k*1.0, -2.4, 1.2), 'couro_esc', head, bevel=0.1, rot=(0, k*0.3, 0))
    sph('topete', 1.2, (0, 0.6, 2.6), 'couro_esc', head, s=(0.6, 1.6, 0.8))
    ax_ = emp('machado', (0, -0.8, -4.9), arms[1], rot=(math.radians(-55), 0, 0))
    seg('cabo', (0, 0, -1.0), (0, 0, 6.8), 0.4, 0.4, 'madeira', ax_)
    box('lamina', (0.5, 3.2, 3.4), (0, 1.4, 5.8), 'aco', ax_, bevel=0.2)
    box('nuca', (0.8, 1.0, 1.4), (0, -0.6, 5.8), 'ferro_esc', ax_, bevel=0.1)
    andar(legs, 0.4, body, 0.35)

elif WHO in ('golem', 'sentinelaR', 'sentinelaF', 'korvath', 'coralV'):      # Golem de Pedra: blocos e runas acesas
    ELEV, FRAME, MARGIN = 22, (30, 30), 2.4
    body = emp('corpo', (0, 0, 0), root); legs = []
    for k in (-1, 1):
        hp = emp('quadril%d' % k, (k*2.2, 0, 4.4), body)
        box('perna%d' % k, (2.6, 2.8, 3.6), (0, 0, -1.6), 'pedra', hp, bevel=0.6, lumpy=0.25, seed=k)
        box('pe%d' % k, (3.0, 3.6, 1.4), (0, -0.4, -3.7), 'pedra', hp, bevel=0.5, lumpy=0.2, seed=k+5)
        legs.append((hp, 0 if k < 0 else math.pi))
    tr = emp('tronco', (0, 0, 4.4), body)
    box('torso', (8.4, 5.6, 6.4), (0, 0.3, 4.0), 'pedra', tr, bevel=1.4, lumpy=0.45, seed=2)
    box('ventre', (5.6, 4.6, 2.8), (0, 0, 0.6), 'pedra', tr, bevel=0.9, lumpy=0.3, seed=3)
    for i, (a, b) in enumerate((((-1.6, -3.0, 5.6), (0.4, -3.0, 3.6)), ((0.4, -3.0, 3.6), (-0.6, -3.0, 1.8)), ((0.4, -3.0, 3.6), (2.2, -3.0, 4.6)))):
        seg('racha%d' % i, a, b, 0.35, 0.35, 'runa_c', tr, n=6)
    sph('nucleo', 0.9, (0.4, -3.05, 3.6), 'runa_c', tr, s=(1, 0.5, 1))
    sph('musgo', 1, (-2.0, 0.6, 7.3), 'musgo', tr, s=(2.4, 2.4, 0.6), lumpy=0.4)
    head = emp('cabeca', (0, -0.6, 8.0), tr)
    box('cabeca', (3.6, 3.4, 2.8), (0, 0, 0.6), 'pedra', head, bevel=0.7, lumpy=0.2, seed=8)
    for k in (-1, 1):
        box('olho%d' % k, (0.9, 0.4, 0.5), (k*0.85, -1.75, 0.8), 'runa_c', head, bevel=0.05)
    arms = {}
    for k in (-1, 1):
        sh_ = emp('ombro%d' % k, (k*5.4, 0, 6.2), tr, rot=(0, k*0.15, 0))
        box('ombro%d' % k, (3.2, 3.4, 2.8), (0, 0, 0.2), 'pedra', sh_, bevel=0.8, lumpy=0.3, seed=k*4)
        box('braco%d' % k, (2.4, 2.4, 3.6), (0, 0, -2.6), 'pedra', sh_, bevel=0.6, lumpy=0.25, seed=k*6)
        box('punho%d' % k, (3.2, 3.2, 3.0), (0, -0.3, -5.6), 'pedra', sh_, bevel=0.8, lumpy=0.3, seed=k*9)
        legs.append((sh_, math.pi if k < 0 else 0)); arms[k] = sh_
    andar(legs, 0.3, body, 0.25)
    if WHO == 'sentinelaF':   # Sentinela de Ferro: autômato da forja, com uma besta no braço
        bs = emp('besta', (0, -1.4, -5.6), arms[-1])
        box('coronha', (1.0, 4.4, 0.9), (0, -1.6, 0), 'madeira', bs, bevel=0.2)
        seg('arco_b', (-2.6, -3.4, 0.2), (2.6, -3.4, 0.2), 0.35, 0.35, 'aco', bs, n=6)
        for k in (-1, 1): seg('chamine%d' % k, (k*2.4, 1.6, 7.0), (k*2.4, 2.0, 9.6), 0.7, 0.6, 'aco', tr, n=8)
    if WHO == 'coralV':       # Golem de Coral: galhos de coral saindo das costas e dos ombros
        for i, (x, y, z, h, r) in enumerate(((-2.4, 1.6, 7.0, 4.0, -0.3), (0.6, 2.0, 7.4, 5.0, 0.1), (2.8, 1.4, 6.8, 3.4, 0.4), (-1.0, 2.4, 6.6, 3.0, -0.6))):
            g = emp('coral%d' % i, (x, y, z), tr, rot=(0.2, r, 0)); seg('ramo%d' % i, (0, 0, 0), (0, 0, h), 0.6, 0.35, 'musgo', g, n=6)
            sph('ponta%d' % i, 0.6, (0, 0, h), 'musgo', g); seg('galho%d' % i, (0, 0, h*0.5), (0.9, 0, h*0.8), 0.35, 0.25, 'musgo', g, n=5)
    if WHO == 'korvath':      # Korvath, o Colosso de Escória: golem de escória com rachaduras de brasa, martelo e o lingote de Vorhan no peito
        ELEV, FRAME, MARGIN = 22, (66, 72), 9
        root.scale = (2.2, 2.2, 2.2)
        for i, (a, b) in enumerate((((-3.4, -3.1, 6.6), (-2.0, -3.1, 4.4)), ((2.6, -3.1, 1.2), (3.6, -3.1, 3.4)), ((-3.6, -3.0, 2.0), (-2.4, -3.0, 0.4)))):
            seg('brasa%d' % i, a, b, 0.5, 0.5, 'runa_c', tr, n=6)
        box('lingote', (2.6, 0.6, 2.0), (0, -3.1, 5.0), '#2a2a30', tr, bevel=0.2)
        sph('circulo', 1, (0, -3.45, 5.0), '#8a4ad8', tr, s=(0.8, 0.25, 0.8))
        sph('vazio_k', 1, (0, -3.6, 5.0), 'void', tr, s=(0.5, 0.2, 0.5))
        for k in (-1, 1): box('ombreira%d' % k, (3.6, 3.8, 1.0), (0, 0, 1.8), '#5a5e6a', arms[k], bevel=0.3)
        mt = emp('martelo', (0, -0.3, -6.8), arms[1], rot=(math.radians(15), 0, 0))
        seg('cabo_m', (0, 0, 0), (0, 0, -1.6), 0.5, 0.5, 'madeira', mt, n=6)
        box('cabeca_m', (4.6, 2.6, 2.4), (0, 0, -2.6), '#5a5e6a', mt, bevel=0.4)
        box('face_m', (0.6, 2.7, 2.5), (2.3, 0, -2.6), '#9aa4b0', mt, bevel=0.1)
        for k in (-1, 1): cone('chifre_k%d' % k, 0.6, 0.1, 2.0, (k*1.6, 0.2, 2.2), '#2a2a30', head, rot=(0, k*0.5, 0), seg=6)

elif WHO == 'mimico':     # Mímico: o baú que morde
    ELEV, FRAME, MARGIN = 30, (25, 28), 2.4
    body = emp('corpo', (0, 0, 0), root); legs = []
    for nm, x, y, ph in (('fe', -3.4, -2.0, 0), ('fd', 3.4, -2.0, math.pi), ('te', -3.4, 2.0, math.pi), ('td', 3.4, 2.0, 0)):
        h = emp('perna'+nm, (x, y, 2.4), body)
        seg('perna'+nm, (0, 0, 0), (0, -0.2, -2.0), 0.6, 0.45, 'lingua', h)
        sph('garra'+nm, 0.6, (0, -0.5, -2.1), 'dente', h, s=(1, 1.5, 0.6)); legs.append((h, ph))
    cx = emp('caixa', (0, 0, 2.2), body)
    box('caixa', (10.0, 7.0, 5.0), (0, 0, 2.5), 'madeira', cx, bevel=0.4)
    for x in (-3.4, 3.4):
        box('cinta%d' % x, (1.0, 7.3, 5.2), (x, 0, 2.5), 'ferro_esc', cx, bevel=0.15)
    box('borda', (10.3, 7.3, 0.7), (0, 0, 4.7), 'ferro_esc', cx, bevel=0.15)
    box('boca_in', (9.0, 6.0, 0.6), (0, 0, 4.8), 'lingua', cx, bevel=0.1)
    for i in range(6):
        cone('dente_b%d' % i, 0.45, 0.05, 1.3, (-3.8 + i*1.5, -3.0, 5.6), 'dente', cx, seg=6)
    lid = emp('tampa', (0, 3.5, 5.0), cx, rot=(math.radians(-50), 0, 0))
    box('tampa', (10.0, 7.0, 1.6), (0, -3.5, 0.8), 'madeira', lid, bevel=0.4)
    sph('abobada', 1, (0, -3.5, 1.6), 'madeira', lid, s=(5.0, 3.5, 1.6), cut=lambda c: c.z < 0)
    for x in (-3.4, 3.4):
        box('cintat%d' % x, (1.0, 7.3, 1.8), (x, -3.5, 0.9), 'ferro_esc', lid, bevel=0.15)
    box('fecho', (1.6, 0.6, 1.8), (0, -7.1, 0.2), 'ouro', lid, bevel=0.15)
    for i in range(6):
        cone('dente_t%d' % i, 0.45, 0.05, 1.3, (-3.8 + i*1.5, -6.4, -0.6), 'dente', lid, rot=(math.radians(180), 0, 0), seg=6)
    for k in (-1, 1):
        sph('olho%d' % k, 0.8, (k*2.0, -6.4, 2.4), 'olho_am', lid, s=(1, 0.5, 0.8))
        sph('pupila%d' % k, 0.35, (k*2.0, -6.8, 2.4), 'olho', lid)
    lng = emp('lingua', (0, -1.0, 5.0), cx, rot=(math.radians(25), 0, 0))
    for i, (y, z, r) in enumerate(((-1, 0.3, 1.4), (-3.2, 0.0, 1.2), (-5.0, -0.8, 1.0), (-6.2, -2.0, 0.8))):
        sph('lin%d' % i, r, (0, y, z), 'lingua', lng, s=(1.3, 1, 0.5))
    def f(t):
        rest(lid, dx=0 if t is None else 0.3*math.sin(t*2))
        rest(lng, dx=0 if t is None else 0.2*math.sin(t*2 + 1))
    ANIM.append(f)
    andar(legs, 0.6, body, 0.6)
elif WHO in ('salgueiro', 'salgueiroA'):   # árvores que andam
    vel = WHO == 'salgueiroA'
    ELEV, FRAME, MARGIN = 26, (28, 30) if not vel else (32, 34), 2.4
    folh = 'salg_v' if vel else 'salg'; fesc = folh + 'e'; K = 1.12 if vel else 1.0
    import random; rnd = random.Random(4 if not vel else 9)
    body = emp('corpo', (0, 0, 0), root); legs = []
    for i, (x, y, ph) in enumerate(((-2.0, -0.6, 0), (2.0, -0.6, math.pi), (0, 1.8, math.pi/2))):
        h = emp('raiz%d' % i, (x*K, y*K, 2.6*K), body)
        rugo(seg('raiz%d' % i, (0, 0, 0), (x*0.5*K, y*0.5*K - 0.6, -2.4*K), 1.1*K, 0.5*K, 'tronco', h), 0.18, 1.4, 0.15, 5, seed=i)
        legs.append((h, ph))
    tr = emp('tronco', (0, 0, 2.2*K), body)
    rugo(seg('tronco', (0, 0, 0), (0, 0.3, 9.0*K), 2.6*K, 1.9*K, 'tronco', tr, n=20), 0.22, 1.3, 0.32, 9, cuts=3, seed=3 if vel else 1)
    for i in range(9):   # sulcos escuros da casca
        a = i/9*2*math.pi + 0.3; rr_ = 2.45*K
        seg('sulco%d' % i, (math.cos(a)*rr_, math.sin(a)*rr_, 0.4), (math.cos(a + 0.25)*1.85*K, math.sin(a + 0.25)*1.85*K + 0.3, 8.4*K), 0.28, 0.2, 'madeira_esc', tr, n=4)
    for i, (x, z, r) in enumerate(((-1.7, 6.6, 0.6), (1.9, 1.2, 0.5), (1.2, 7.8, 0.45))):   # nós da casca
        sph('no%d' % i, r*K, (x*K, -1.9*K, z*K), 'madeira_esc', tr, s=(1, 0.5, 1.3))
    for k in (-1, 1):
        sph('cova%d' % k, 1, (k*0.95*K, -2.0*K, 3.6*K), 'madeira_esc', tr, s=(0.85*K, 0.5, 0.65*K))
        box('olho%d' % k, (0.8, 0.5, 0.55), (k*0.95*K, -2.3*K, 3.6*K), 'olho_verm' if vel else 'olho_am', tr, bevel=0.1)
        seg('sobr%d' % k, (k*0.3*K, -2.35*K, 4.5*K), (k*1.8*K, -2.2*K, 4.1*K + (0.5 if vel else 0.2)), 0.42, 0.3, 'tronco', tr, n=6)
        rugo(seg('galho%d' % k, (k*1.4*K, 0, 5.8*K), (k*4.4*K, -0.6, 7.6*K), 0.7*K, 0.3*K, 'tronco', tr), 0.12, 1.5, seed=k+5)
        seg('galhinho%d' % k, (k*3.4*K, -0.4, 7.1*K), (k*4.0*K, -1.2, 8.6*K), 0.3, 0.12, 'tronco', tr, n=5)
        sph('folhag%d' % k, 1.0, (k*4.6*K, -0.8, 7.9*K), folh, tr, s=(1.1, 0.9, 0.8), lumpy=0.3, seed=k)
    sph('boca', 1, (0, -2.2*K, 2.3*K), 'olho', tr, s=(0.95*K, 0.4, 0.42*K))
    for i, (x, z) in enumerate(((-1.5, 0.6), (1.4, 5.6), (-0.3, 8.4))):   # musgo na casca
        sph('musgo%d' % i, 0.7*K, (x*K, -1.95*K, z*K), 'musgo', tr, s=(1.3, 0.5, 0.8), lumpy=0.2, seed=i)
    cp = emp('copa', (0, 1.0, 11.2*K), tr)
    rugo(sph('copa', 1, (0, 0, 0), fesc, cp, s=(6.2*K, 5.2*K, 3.3*K), lumpy=0.6, seed=11 if vel else 5), 0.35, 1.8, seed=2)
    for i in range(26):   # tufos de folhas por cima da copa
        a = rnd.uniform(0, 2*math.pi); u = rnd.uniform(0.25, 1.0)
        x, y = math.cos(a)*u*5.0*K, math.sin(a)*u*4.2*K
        z = 3.3*K*math.sqrt(max(0, 1 - u*u*0.8)) - 0.6
        te = emp('tufo%d' % i, (x, y, z), cp)   # cada tufo num grupo próprio: ganha contorno por dentro da copa
        rugo(sph('tufo%d' % i, rnd.uniform(1.5, 2.2)*K, (0, 0, 0), folh if i % 3 else fesc, te, s=(1, 1, 0.75), lumpy=0.3, seed=i),
             0.45, 2.3, seed=i*3)
    for i in range(20):
        a = i/20*2*math.pi; r = 5.5*K
        x, y = math.cos(a)*r, math.sin(a)*r*0.85
        if math.sin(a) < -0.55: continue
        L = rnd.uniform(4.0, 6.8)*K; m = folh if i % 2 else fesc
        seg('fio%d' % i, (x, y, -0.4), (x*1.08, y*1.08, -L), 0.7*K, 0.3*K, m, cp, n=6)
        for j in range(2): sph('fol%d_%d' % (i, j), 0.55*K, (x*(1.02 + 0.03*j), y*(1.02 + 0.03*j), -L*(0.35 + 0.35*j)), folh, cp, s=(1, 1, 1.4))
    if vel:
        for i, (x, y, z) in enumerate(((-2.5, -4.4, 1.2), (3.0, -3.6, 2.0), (0.8, -4.8, 0.4), (-4.2, -2.0, 0.8), (1.9, -3.0, 3.2))):
            sph('baga%d' % i, 0.65, (x, y, z), 'vermelho', cp)
        rugo(sph('barba', 1, (0, -2.3*K, 1.0*K), 'musgo', tr, s=(1.6, 0.7, 1.4), lumpy=0.3), 0.15, 2.0)
        for k in (-1, 1): seg('barbaf%d' % k, (k*0.8, -2.4*K, 0.2*K), (k*1.0, -2.6*K, -1.2*K), 0.35, 0.15, 'musgo', tr, n=5)
    andar(legs, 0.35, body, 0.3)
    ANIM.append(lambda t: rest(cp, dy=0 if t is None else 0.05*math.sin(t)))

elif WHO in ('guaxinim', 'raposa', 'ratazana'):   # quadrúpedes pequenos
    gx = WHO in ('guaxinim', 'ratazana')
    ELEV, FRAME, MARGIN = 30, (24, 22) if gx else (26, 23), 2.5
    pel, cl = ('guax', 'guax_cl') if gx else ('espirito', 'espirito')
    body = emp('corpo', (0, 0, 0), root)
    sph('tronco', 1, (0, 0.6, 4.6), pel, body, s=(2.5, 4.4, 2.5) if gx else (2.1, 4.6, 2.2))
    if gx: sph('barriga', 1, (0, -0.6, 4.0), cl, body, s=(1.8, 2.6, 1.8))
    head = emp('cabeca', (0, -3.8, 6.6 if gx else 7.4), body)
    sph('cranio', 2.4 if gx else 2.2, (0, 0, 0), pel, head, s=(1.05, 1, 0.92))
    if gx:
        seg('focinho', (0, -1.6, -0.6), (0, -3.6, -0.9), 1.2, 0.5, cl, head)
        for k in (-1, 1): sph('masc%d' % k, 1.0, (k*1.05, -1.9, 0.4), 'mascara', head, s=(1.2, 0.5, 0.8))
        sph('testa', 0.8, (0, -2.0, 1.3), cl, head, s=(0.7, 0.4, 1))
        olhos(head, -2.3, 0.45, 1.05, 0.4, mat='guax_cl', s=(1, 0.5, 1))
    else:
        seg('focinho', (0, -1.4, -0.5), (0, -4.6, -1.0), 1.3, 0.4, pel, head)
        for k in (-1, 1):
            box('olho%d' % k, (0.8, 0.5, 0.5), (k*1.0, -1.9, 0.5), 'vermelho', head, bevel=0.1)
            seg('marca%d' % k, (k*0.8, -0.8, 1.6), (k*0.3, -2.4, 1.0), 0.35, 0.2, 'esp_azul', head, n=6)
    sph('nariz', 0.45, (0, -3.7 if gx else -4.7, -0.8), 'olho', head)
    for k in (-1, 1):
        seg('orelha%d' % k, (k*1.3, 0.3, 1.5), (k*1.9, 0.5, 3.6 if gx else 4.0), 0.9, 0.12, pel, head)
        if not gx: seg('orelhap%d' % k, (k*1.8, 0.5, 3.2), (k*1.95, 0.5, 4.1), 0.4, 0.05, 'esp_azul', head, n=6)
    legs = []
    for nm, x, y, ph in (('fe', -1.3, -2.2, 0), ('fd', 1.3, -2.2, math.pi), ('te', -1.4, 3.0, math.pi), ('td', 1.4, 3.0, 0)):
        h = emp('perna'+nm, (x, y, 3.8), body)
        seg('perna'+nm, (0, 0, 0), (0, 0, -3.3), 0.7, 0.5, pel if gx or True else pel, h)
        sph('pata'+nm, 0.6, (0, -0.4, -3.3), 'mascara' if gx else 'esp_azul', h, s=(1, 1.4, 0.6)); legs.append((h, ph))
    caudas = []
    if gx:
        tl = emp('rabo', (0, 4.6, 5.0), body, rot=(math.radians(-35), 0, 0))
        for i in range(6): sph('anel%d' % i, 1.5 - i*0.08, (0, 0, 0.6 + i*1.25), 'mascara' if i % 2 else pel, tl)
        caudas.append((tl, 0))
    else:
        for i, yaw in enumerate((-0.45, 0, 0.45)):
            tb = emp('cauda%d' % i, (0, 4.8, 5.0), body, rot=(0, 0, yaw))
            tp = emp('caudap%d' % i, (0, 0, 0), tb, rot=(math.radians(-50), 0, 0))
            for k, r in enumerate((1.2, 1.6, 1.7, 1.4, 0.9)):
                sph('c%d_%d' % (i, k), r, (0, 0, 0.8 + k*1.5), 'esp_azul' if k >= 3 else pel, tp, lumpy=0.25, seed=i*5+k)
            caudas.append((tp, i))
    andar(legs, 0.65, body, 0.6)
    ANIM.append(lambda t: [rest(tp, dy=0 if t is None else 0.18*math.sin(t*2 + i)) for tp, i in caudas])

elif WHO in ('jiboia', 'enguia'):     # Jiboia (e a Enguia Faiscante): cobra verde de manchas amarelas
    ELEV, FRAME, MARGIN = 32, (28, 26), 5
    if WHO == 'enguia': FRAME = (FRAME[0] + 6, FRAME[1] + 4)
    body = emp('corpo', (0, -5.5, 0), root); SEGS = []
    for i in range(10):
        r = (1.9, 2.0, 2.0, 1.95, 1.85, 1.7, 1.5, 1.25, 1.0, 0.7)[i]
        e = emp('anel%d' % i, (0, -2.0 + i*1.6, r), body)
        sph('seg%d' % i, r, (0, 0, 0), 'jiboia', e, s=(1, 0.95, 0.85))
        if i % 2 == 0 and i < 9: sph('mancha%d' % i, r*0.55, (0, 0, r*0.72), 'amarelo', e, s=(1.2, 1, 0.45))
        SEGS.append((e, i))
    hd = emp('cabeca', (0, -3.6, 6.4), body, rot=(math.radians(10), 0, 0))
    seg('pescoco', (0, 1.6, -4.4), (0, 0.6, -2.2), 1.9, 1.8, 'jiboia', hd)
    seg('pescoco2', (0, 0.6, -2.4), (0, 0.2, -0.4), 1.8, 1.7, 'jiboia', hd)
    sph('cranio', 1, (0, -0.8, 0), 'jiboia', hd, s=(2.0, 2.6, 1.3))
    sph('queixo', 1, (0, -1.0, -0.6), 'amarelo', hd, s=(1.5, 2.0, 0.6))
    olhos(hd, -1.9, 0.7, 1.35, 0.45, mat='olho_am', s=(1, 0.8, 1))
    seg('lingua', (0, -3.2, -0.3), (0, -4.6, -0.6), 0.22, 0.15, 'vermelho', hd, n=6)
    for k in (-1, 1): seg('forq%d' % k, (0, -4.5, -0.6), (k*0.5, -5.2, -0.7), 0.15, 0.1, 'vermelho', hd, n=6)
    def f(t):
        for e, i in SEGS:
            l = e['l0']; e.location = (l[0] + (0 if t is None else 1.2*math.sin(t - i*0.7)) + 0.7*math.sin(i*0.7), l[1], l[2])
        rest(hd, dz=0 if t is None else 0.12*math.sin(t))
    ANIM.append(f)

elif WHO == 'pegrande':   # Pé-Grande: macacão peludo de pés enormes
    ELEV, FRAME, MARGIN = 22, (28, 28), 2.4
    body, tr, head, legs, arms = humanoide('pelo_pg', 'pelo_pg', h_perna=4.2, larg=7.0, alt_tronco=5.6, braco=6.0, cabeca_r=2.6, grosso=1.45)
    for k in (-1, 1):
        sph('pe%d' % k, 1, (0, -1.0, -3.7), 'pele_pg', arms['pe%d' % k], s=(1.6, 2.6, 0.75))
        sph('mao%dg' % k, 1.3, (0, -0.2, -6.3), 'pele_pg', arms[k])
        sph('ombro%d' % k, 1.6, (0, 0, 0), 'pelo_pg', arms[k], lumpy=0.4, seed=k)
    sph('torso', 1, (0, 0.3, 3.4), 'pelo_pg', tr, s=(3.9, 3.0, 3.6), lumpy=0.5, seed=2)
    sph('peito', 1, (0, -2.0, 3.6), 'pele_pg', tr, s=(2.4, 1.0, 2.0))
    sph('cranio', 2.8, (0, 0.3, 0), 'pelo_pg', head, s=(1, 1, 1.05), lumpy=0.35, seed=4)
    sph('cara', 1, (0, -2.0, -0.5), 'pele_pg', head, s=(2.1, 1.3, 2.0))
    box('sobrancelha', (3.4, 0.8, 0.6), (0, -2.6, 0.9), 'pelo_pg', head, bevel=0.25)
    olhos(head, -3.15, 0.2, 0.85, 0.42, s=(1, 0.5, 1.1))
    sph('nariz', 0.45, (0, -3.3, -0.6), 'pelo_pg', head, s=(1.5, 0.6, 0.8))
    andar(legs, 0.4, body, 0.4)

elif WHO == 'lanterna':   # Lanterna Errante: lanterna de papel viva que flutua
    ELEV, FRAME, MARGIN = 26, (20, 28), 2
    body = emp('corpo', (0, 0, 6.0), root)
    sph('papel', 1, (0, 0, 4.4), 'papel', body, s=(4.3, 4.3, 5.0))
    for z in (1.5, 4.4, 7.3):
        cone('faixa%d' % z, 4.3*math.sqrt(1 - ((z - 4.4)/5.0)**2) + 0.15, 4.3*math.sqrt(1 - ((z - 4.4)/5.0)**2) + 0.15, 0.55, (0, 0, z),
             'ouro' if z != 4.4 else 'luz', body, seg=20, caps=False)
    cone('tampa', 2.2, 1.6, 1.0, (0, 0, 9.6), 'madeira', body, seg=14)
    cone('base', 1.8, 2.3, 0.9, (0, 0, -0.7), 'madeira', body, seg=14)
    seg('borla', (0, 0, -1.2), (0, 0, -3.4), 0.5, 0.2, 'ouro', body, n=8)
    seg('chama', (0, 0, 10.1), (0, 0, 12.0), 0.7, 0.05, 'luz', body, n=8)
    for k in (-1, 1): sph('olho%d' % k, 0.85, (k*1.45, -3.95, 5.6), 'olho', body, s=(1, 0.5, 1.4))
    sph('boca', 1, (0, -4.05, 3.0), 'luz', body, s=(1.6, 0.5, 0.8))
    def f(t):
        lift(body, 0 if t is None else 0.8*math.sin(t))
        rest(body, dy=0 if t is None else 0.1*math.sin(t*1 + 1))
    ANIM.append(f)

elif WHO == 'duende':     # Duende do Porrete: gorro vermelho e porrete
    ELEV, FRAME, MARGIN = 22, (26, 26), 2.2
    body, tr, head, legs, arms = humanoide('duende', 'couro', h_perna=3.0, larg=4.4, alt_tronco=3.8, braco=3.4, cabeca_r=2.4, grosso=0.95)
    for k in (-1, 1): sph('bota%d' % k, 1.0, (0, -0.4, -2.5), 'couro_esc', arms['pe%d' % k], s=(1, 1.5, 0.7))
    box('tunica', (4.6, 3.4, 4.0), (0, 0, 1.6), 'jiboia', tr, bevel=1.0)
    box('cinto', (4.8, 3.6, 0.6), (0, 0, 0.9), 'couro_esc', tr, bevel=0.2)
    sph('cranio', 2.5, (0, 0, 0), 'duende', head, s=(1.1, 1, 0.95))
    seg('nariz', (0, -2.2, -0.2), (0, -3.6, -0.6), 0.75, 0.3, 'duende', head)
    for k in (-1, 1):
        seg('orelha%d' % k, (k*2.3, 0, 0.2), (k*4.2, 0.4, 1.2), 0.8, 0.1, 'duende', head)
        box('olho%d' % k, (0.6, 0.4, 0.6), (k*0.95, -2.25, 0.5), 'olho_am', head, bevel=0.05)
    sph('barba', 1, (0, -1.6, -1.8), 'guax_cl', head, s=(1.6, 0.9, 1.4), lumpy=0.2)
    gor = emp('gorro', (0, 0.2, 1.4), head, rot=(math.radians(20), 0, 0))
    cone('gorro', 2.7, 0.2, 5.0, (0, 0, 2.2), 'gorro', gor, seg=16)
    cone('aba_g', 2.8, 2.8, 0.7, (0, 0, -0.1), 'gorro', gor, seg=16)
    cl = emp('porrete', (0, -0.7, -3.6), arms[1], rot=(math.radians(-50), 0, 0))
    seg('cabo', (0, 0, -0.6), (0, 0, 2.5), 0.45, 0.6, 'madeira', cl)
    sph('maca', 1, (0, 0, 4.0), 'madeira', cl, s=(1.4, 1.4, 2.0), lumpy=0.3)
    for i in range(4):
        a = i*math.pi/2; cone('prego%d' % i, 0.25, 0.02, 0.9, (math.cos(a)*1.5, math.sin(a)*1.5, 4.2), 'aco', cl, rot=(0, math.pi/2, a), seg=5)
    andar(legs, 0.55, body, 0.4)

elif WHO in ('totem', 'totemAnciao'):   # Totem Guardião e o Grande Totem Ancião (chefe: 3 rostos, cocar e olhos acesos)
    anc = WHO == 'totemAnciao'
    ELEV, FRAME, MARGIN = 22, (26, 32) if not anc else (44, 50), 2.2 if not anc else 3
    body = emp('corpo', (0, 0, 0), root)
    if anc: body.scale = (1.35, 1.35, 1.35)
    box('base', (6.0, 6.0, 2.0), (0, 0, 1.0), 'pedra', body, bevel=0.5, lumpy=0.2)
    for i, (z, cor) in enumerate(((5.0, 'totem_m'), (11.0, 'totem_m')) + (((17.0, 'totem_m'),) if anc else ())):
        box('bloco%d' % i, (4.6, 4.2, 5.6), (0, 0, z), 'totem_m', body, bevel=0.8)
        for k in (-1, 1):
            box('olho%d_%d' % (i, k), (1.1, 0.4, 0.8), (k*1.1, -2.15, z + 1.0), 'celeste' if anc else 'olho_am', body, bevel=0.1)
            box('sob%d_%d' % (i, k), (1.6, 0.6, 0.5), (k*1.1, -2.2, z + 1.9), 'vermelho', body, bevel=0.1, rot=(0, k*0.25, 0))
        box('boca%d' % i, (2.6, 0.4, 1.0), (0, -2.15, z - 1.2), 'vermelho', body, bevel=0.1)
        box('dentes%d' % i, (2.0, 0.45, 0.35), (0, -2.2, z - 1.0), 'dente', body, bevel=0)
        box('faixa%d' % i, (4.8, 4.4, 0.5), (0, 0, z - 2.6), 'vermelho', body, bevel=0.1)
    TZ = 6.0 if anc else 0.0
    box('topo', (4.4, 4.0, 3.4), (0, 0, 15.6 + TZ), 'teal', body, bevel=0.8)
    cone('bico', 1.0, 0.1, 2.2, (0, -2.6, 15.2 + TZ), 'amarelo', body, rot=(math.radians(100), 0, 0), seg=8)
    for k in (-1, 1):
        box('olhot%d' % k, (0.9, 0.4, 0.9), (k*1.1, -2.05, 16.4 + TZ), 'amarelo', body, bevel=0.1)
        asa = emp('asa%d' % k, (k*2.2, 0, 15.2 + TZ), body, rot=(0, -k*0.35, 0))
        box('asa%d' % k, (5.0, 1.0, 2.2), (k*2.6, 0, 1.0), 'teal', asa, bevel=0.4)
        box('pena%d' % k, (2.4, 1.1, 1.4), (k*4.6, 0, 2.6), 'teal', asa, bevel=0.3, rot=(0, k*0.5, 0))
    if anc:
        for i in range(7):
            a = math.radians(-90 + (i-3)*25 + 180)
            seg('pena_c%d' % i, (math.cos(a)*1.0, math.sin(a)*1.0 + 0.6, 23.0), (math.cos(a)*2.6, math.sin(a)*2.6 + 1.6, 27.0 - abs(i-3)*0.6), 0.6, 0.3, 'abutre_cl' if i % 2 else 'vermelho', body, n=6)
        for k in (-1, 1): sph('brilho%d' % k, 0.7, (k*1.1, -2.4, 22.4), 'celeste', body)
    ANIM.append(lambda t: None)
elif WHO == 'morcego':    # Morcego da Caverna: asas batendo
    ELEV, FRAME, MARGIN = 30, (30, 22), 2
    body = emp('corpo', (0, 0, 7.0), root)
    sph('tronco', 1, (0, 0.4, 0), 'morcego', body, s=(2.0, 2.2, 2.4))
    head = emp('cabeca', (0, -1.4, 2.6), body)
    sph('cranio', 1.9, (0, 0, 0), 'morcego', head)
    seg('focinho', (0, -1.4, -0.3), (0, -2.4, -0.6), 0.9, 0.5, 'asa_m', head)
    for k in (-1, 1):
        seg('orelha%d' % k, (k*1.0, 0, 1.2), (k*1.7, 0.2, 3.6), 0.8, 0.1, 'morcego', head)
        sph('olho%d' % k, 0.45, (k*0.75, -1.65, 0.4), 'olho_verm', head)
        cone('presa%d' % k, 0.2, 0.02, 0.7, (k*0.35, -2.3, -1.1), 'dente', head, rot=(math.radians(180), 0, 0), seg=5)
    asas = []
    for k in (-1, 1):
        w = emp('asa%d' % k, (k*1.6, 0.2, 0.8), body)
        P = [(0, 0, 0), (k*4.5, 0.4, 2.6), (k*10, 1.0, 1.0), (k*8.5, 1.6, -2.6), (k*5.6, 1.0, -1.8), (k*3.4, 1.2, -3.4), (k*1.2, 0.8, -1.6)]
        bm = bmesh.new(); vs = [bm.verts.new(q) for q in P]
        for i in range(1, len(vs)-1): bm.faces.new((vs[0], vs[i], vs[i+1]))
        ob_bm('memb%d' % k, bm, 'asa_m', w, smooth=False)
        seg('osso%d' % k, P[0], P[1], 0.45, 0.35, 'morcego', w); seg('osso2%d' % k, P[1], P[2], 0.35, 0.15, 'morcego', w)
        for q in (P[3], P[5]): seg('dedo%d%d' % (k, q[2]), P[1], q, 0.2, 0.12, 'morcego', w, n=5)
        asas.append((w, k))
    for k in (-1, 1): seg('pe%d' % k, (k*0.8, 0.8, -2.0), (k*0.9, 1.0, -3.2), 0.35, 0.25, 'asa_m', body, n=6)
    def f(t):
        tt = 0 if t is None else t
        for w, k in asas: rest(w, dy=-k*(0.55*math.sin(tt*2) if t is not None else 0.15))
        lift(body, 0 if t is None else 1.0*math.sin(tt*2 + 0.8))
    ANIM.append(f)

elif WHO in ('zumbi', 'mineiroA', 'saqueador', 'corsario', 'marujoF', 'morvane', 'mumia', 'sentinela', 'sacerdote', 'aprendiz'):   # gente que anda (morta ou viva)
    ELEV, FRAME, MARGIN = 20, (26, 28), 2.2
    if WHO in ('zumbi', 'mineiroA'):
        body, tr, head, legs, arms = humanoide('zumbi', 'roupa', h_perna=4.0, larg=5.4, alt_tronco=5.0, braco=4.6, cabeca_r=2.6, grosso=1.05)
        for k in (-1, 1):
            seg('calca%d' % k, (0, 0, 0.2), (0, 0, -3.0), 1.25, 1.15, 'roupa', arms['pe%d' % k])
            sph('bota%d' % k, 1.2, (0, -0.4, -3.5), 'couro_esc', arms['pe%d' % k], s=(1, 1.4, 0.7))
        box('camisa', (5.6, 3.8, 5.0), (0, 0, 2.4), 'roupa', tr, bevel=1.0)
        box('rasgo', (2.0, 0.4, 1.6), (0.8, -1.95, 1.8), 'zumbi', tr, bevel=0.2)
        box('suspensor', (0.6, 3.9, 4.6), (-1.4, 0, 2.6), 'couro_esc', tr, bevel=0.1)
        sph('cranio', 2.6, (0, 0, 0), 'zumbi', head, s=(1, 1, 0.98))
        for k in (-1, 1): box('olho%d' % k, (0.8, 0.4, 0.6), (k*1.0, -2.45, 0.2), 'olho_am', head, bevel=0.05)
        box('boca', (1.8, 0.4, 0.5), (0, -2.45, -1.2), 'olho', head, bevel=0.05)
        cap = emp('capacete', (0, 0, 0.9), head)
        sph('capacete', 2.95, (0, 0, 0), 'capacete', cap, s=(1, 1.05, 0.8), cut=lambda c: c.z < 0)
        cone('aba_c', 3.4, 3.4, 0.4, (0, 0, 0.1), 'capacete', cap, seg=20)
        box('lampada', (1.2, 0.6, 1.0), (0, -2.9, 1.0), 'luz', cap, bevel=0.15)
        for k in (-1, 1): rest(arms[k], dx=math.radians(-70)); arms[k]['r0'] = list(arms[k].rotation_euler)
        pk = emp('picareta', (0, -0.3, -4.9), arms[1], rot=(math.radians(10), 0, 0))
        seg('cabo', (0, 0, -1.0), (0, 0, 5.0), 0.35, 0.35, 'madeira', pk)
        seg('ferro', (0, -3.0, 4.8), (0, 3.0, 4.8), 0.5, 0.15, 'aco', pk, n=6)
        andar([(h, ph) for h, ph in legs if 'quadril' in h.name], 0.35, body, 0.3)
    elif WHO in ('saqueador', 'corsario', 'marujoF', 'morvane'):
        body, tr, head, legs, arms = humanoide('veu', 'veu', h_perna=4.4, larg=5.4, alt_tronco=5.2, braco=4.6, cabeca_r=2.5, grosso=1.0)
        for k in (-1, 1):
            seg('calca%d' % k, (0, 0, 0.2), (0, 0, -3.4), 1.3, 1.0, 'turbante', arms['pe%d' % k])
            sph('bota%d' % k, 1.1, (0, -0.4, -3.9), 'couro', arms['pe%d' % k], s=(1, 1.5, 0.7))
            sph('mao%dp' % k, 0.85, (0, 0, -4.9), 'pele_pg', arms[k])
        box('tunica', (5.6, 3.8, 5.4), (0, 0, 2.4), 'veu', tr, bevel=1.0)
        box('faixa', (5.8, 4.0, 1.0), (0, 0, 1.0), 'vermelho', tr, bevel=0.3)
        seg('bandoleira', (-2.6, -1.95, 4.8), (2.4, -1.95, 1.0), 0.45, 0.45, 'couro', tr, n=6)
        sph('cranio', 2.5, (0, 0, 0), 'pele_pg', head)
        if WHO == 'saqueador':
            sph('turbante', 2.75, (0, 0.3, 1.5), 'turbante', head, s=(1.05, 1.05, 0.7), lumpy=0.25, cut=lambda c: c.z < -0.9)
            sph('veu', 1, (0, -1.2, -1.1), 'veu', head, s=(2.5, 1.6, 1.3))
        else:   # corsário: chapéu de três pontas e barba de alga
            ch = emp('chapeu', (0, 0, 1.8), head)
            cone('copa', 2.4, 2.0, 1.8, (0, 0, 0.6), 'mascara', ch, seg=16)
            cone('aba', 3.8, 3.8, 0.45, (0, 0, -0.2), 'mascara', ch, seg=3, rot=(0, 0, math.radians(-90)))
            box('caveira', (0.9, 0.3, 0.8), (0, -2.15, 0.6), 'osso', ch, bevel=0.1)
            sph('barba', 1, (0, -1.6, -1.6), 'musgo', head, s=(1.6, 0.9, 1.3), lumpy=0.3)
            box('botoes', (0.5, 0.4, 3.6), (0, -1.95, 2.8), 'ouro', tr, bevel=0.1)
        for k in (-1, 1): box('olho%d' % k, (0.8, 0.4, 0.55), (k*0.95, -2.5, 0.3), 'olho_am', head, bevel=0.05)
        sw = emp('cimitarra', (0, -0.8, -4.9), arms[1], rot=(math.radians(-60), 0, 0))
        pts = [(0, 0.25*i*i*0.1, 0.9 + i*1.2) for i in range(6)]
        for i in range(5): seg('lamina%d' % i, pts[i], pts[i+1], 0.55 - i*0.05, 0.5 - i*0.06, 'aco', sw, n=6)
        box('guarda', (1.8, 0.5, 0.4), (0, 0, 0.6), 'ouro', sw, bevel=0.1)
        if WHO == 'morvane':   # Capitão Morvane: maior, casaco comprido, lanterna de luz fria e o broche do círculo vazio
            ELEV, FRAME, MARGIN = 20, (44, 46), 3
            root.scale = (1.55, 1.55, 1.55)
            box('casaco', (6.2, 4.2, 6.6), (0, 0.1, 1.4), 'veu', tr, bevel=1.0)
            for k in (-1, 1): box('aba_c%d' % k, (2.6, 3.8, 4.4), (k*1.8, 0.2, -2.0), 'veu', tr, bevel=0.6)
            sph('broche', 0.7, (-1.6, -2.25, 4.0), '#8a4ad8', tr, s=(1, 0.4, 1)); sph('vazio_b', 0.4, (-1.6, -2.45, 4.0), 'void', tr, s=(1, 0.4, 1))
            for k in (-1, 1): box('dragona%d' % k, (2.2, 2.6, 0.6), (0, 0, 0.4), 'ouro', arms[k], bevel=0.2)
            lt = emp('lanterna', (0, -0.6, -5.4), arms[-1])
            seg('alca_l', (0, 0, 0.2), (0, 0, -0.8), 0.15, 0.15, 'aco', lt, n=4)
            box('lant', (1.6, 1.6, 2.2), (0, 0, -2.0), '#2a2a34', lt, bevel=0.2); sph('luz_l', 0.6, (0, -0.85, -2.0), '#7affe8', lt, s=(1, 0.4, 1.2))
        andar(legs, 0.45, body, 0.35)
    elif WHO == 'mumia':
        body, tr, head, legs, arms = humanoide('faixa', 'faixa', h_perna=4.4, larg=5.0, alt_tronco=5.2, braco=4.6, cabeca_r=2.5, grosso=1.1)
        box('torso', (5.0, 3.4, 5.4), (0, 0, 2.6), 'faixa', tr, bevel=1.2)
        for i in range(6): seg('ata%d' % i, (-2.6, -1.8, 0.6 + i*0.9), (2.6, -1.8, 1.0 + i*0.9 + (0.4 if i % 2 else -0.3)), 0.25, 0.25, 'tan', tr, n=5)
        sph('cranio', 2.6, (0, 0, 0), 'faixa', head)
        for i in range(4): cone('ata_c%d' % i, 2.65 - abs(i-1.5)*0.3, 2.65 - abs(i-1.5)*0.3, 0.3, (0, 0, -1.5 + i*1.0), 'tan', head, rot=(0.1*(i-1.5), 0, 0), seg=18, caps=False)
        for k in (-1, 1): sph('olho%d' % k, 0.5, (k*0.9, -2.35, 0.3), 'olho_verde', head, s=(1, 0.5, 0.8))
        seg('solta', (1.6, -1.6, -1.0), (2.4, -2.0, -3.4), 0.3, 0.2, 'faixa', head, n=5)
        rest(arms[1], dx=math.radians(-75)); arms[1]['r0'] = list(arms[1].rotation_euler)
        andar([(h, ph) for h, ph in legs if 'quadril' in h.name], 0.3, body, 0.25)
    elif WHO == 'sentinela':
        body, tr, head, legs, arms = humanoide('chacal_n', 'chacal_n', h_perna=4.8, larg=5.0, alt_tronco=5.4, braco=4.8, cabeca_r=2.3, grosso=1.0)
        box('saiote', (5.0, 3.6, 2.4), (0, 0, 0.4), 'abutre_cl', tr, bevel=0.5)
        box('cinto', (5.2, 3.8, 0.7), (0, 0, 1.6), 'ouro', tr, bevel=0.2)
        box('torso', (4.8, 3.2, 3.6), (0, 0, 3.4), 'chacal_n', tr, bevel=1.0)
        sph('colar', 1, (0, 0, 5.0), 'ouro', tr, s=(3.0, 2.2, 0.8))
        for k in (-1, 1): cone('bracel%d' % k, 1.0, 1.0, 1.0, (0, 0, -3.6), 'ouro', arms[k], seg=12)
        sph('cranio', 2.3, (0, 0.2, 0), 'chacal_n', head)
        seg('focinho', (0, -1.2, -0.4), (0, -4.0, -0.9), 1.3, 0.5, 'chacal_n', head)
        for k in (-1, 1):
            seg('orelha%d' % k, (k*1.1, 0.4, 1.4), (k*1.4, 0.8, 5.0), 0.9, 0.1, 'chacal_n', head)
            seg('orelhad%d' % k, (k*1.3, 0.6, 3.6), (k*1.42, 0.7, 4.8), 0.4, 0.1, 'ouro', head, n=5)
            box('olho%d' % k, (0.7, 0.4, 0.4), (k*0.85, -1.9, 0.5), 'olho_am', head, bevel=0.05)
        lc = emp('lanca', (0, -0.4, -5.0), arms[1], rot=(math.radians(-10), 0, 0))
        seg('haste', (0, 0, -4.0), (0, 0, 9.0), 0.3, 0.3, 'madeira', lc, n=6)
        cone('ponta', 0.7, 0.05, 2.0, (0, 0, 10.0), 'ouro', lc, seg=6)
        andar(legs, 0.4, body, 0.3)
    else:  # sacerdote (e o aprendiz, que usa o mesmo corpo com outras cores e roupa rasgada)
        apr = WHO == 'aprendiz'
        body = emp('corpo', (0, 0, 0), root); legs = []
        robe = emp('manto', (0, 0, 0), body)
        rugo(cone('saia', 4.2, 2.6, 8.0, (0, 0, 4.0), 'manto_k', robe, seg=32, caps=False), 0.14, 1.4, 0.42, 11, cuts=3, seed=4)
        sl = math.atan((4.2-2.6)/8)
        if not apr:
            cone('barra', 4.35, 4.3, 0.6, (0, 0, 0.3), 'ouro', robe, seg=32, caps=False)
            cone('barra2', 4.2, 4.15, 0.4, (0, 0, 1.0), 'vermelho', robe, seg=32, caps=False)
            # painel da frente com hieróglifos de ouro
            pn = emp('painel', (0, -3.55, 3.7), robe, rot=(-sl, 0, 0))
            box('painel', (2.4, 0.3, 7.0), (0, 0, 0), 'manto_e', pn, bevel=0.1)
            for k in (-1, 1): box('borda%d' % k, (0.35, 0.4, 7.0), (k*1.3, 0, 0), 'ouro', pn, bevel=0.05)
            box('hier1', (1.2, 0.45, 0.45), (0, -0.05, 2.2), 'ouro', pn, bevel=0.05)
            sph('hier2', 0.4, (0, -0.1, 2.2), 'olho_verde', pn)
            cone('hier3', 0.55, 0.55, 0.4, (0, -0.1, 0.4), 'ouro', pn, rot=(math.pi/2, 0, 0), seg=10)
            for i in range(3): box('hier4_%d' % i, (0.35, 0.45, 0.35), (-0.5 + i*0.5, -0.05, -1.4 + (i % 2)*0.4), 'ouro', pn, bevel=0.05)
            cone('hier5', 0.6, 0.05, 0.9, (0, -0.1, -2.8), 'ouro', pn, rot=(0, 0, 0), seg=3)
            pc = emp('costas', (0, 3.55, 3.7), robe, rot=(sl, 0, 0))   # costas: faixa escura com a coroa de Kharzen
            box('faixa_c', (2.0, 0.3, 7.0), (0, 0, 0), 'manto_e', pc, bevel=0.1)
            for k in (-1, 1): box('bordac%d' % k, (0.3, 0.4, 7.0), (k*1.1, 0, 0), 'ouro', pc, bevel=0.05)
            box('coroa_c', (1.4, 0.45, 0.5), (0, 0.05, 1.8), 'ouro', pc, bevel=0.05)
            for i in range(3): cone('pontacc%d' % i, 0.3, 0.05, 0.7, (-0.5 + i*0.5, 0.05, 2.35), 'ouro', pc, seg=4)
        else:
            for i, (x, z, z2) in enumerate(((1.2, 1.4, 3.6), (-1.0, 4.2, 6.6))):   # rachaduras nas costas
                seg('rachac%d' % i, (x, 3.9 - z*0.2, z), (x - 0.5, 3.9 - z2*0.2, z2), 0.18, 0.12, 'orbe', robe, n=4)
            box('remendo2', (1.2, 0.4, 1.0), (-1.3, 3.4, 2.4), 'cinza', robe, bevel=0.1, rot=(sl, 0, -0.3))
            for i in range(14):   # barra rasgada
                a = i/14*2*math.pi; r = 4.0
                cone('trapo%d' % i, 0.75, 0.05, 1.2 + 0.6*(i % 3 == 0), (math.cos(a)*r, math.sin(a)*r, 0.4), 'manto_k', robe, rot=(math.pi, 0, 0), seg=4)
            box('remendo', (1.4, 0.4, 1.2), (1.4, -3.3, 3.0), 'cinza', robe, bevel=0.1, rot=(-sl, 0, 0.35))
            for i, (x, z, z2) in enumerate(((-1.6, 2.2, 4.6), (1.0, 5.0, 6.8), (-0.4, 0.8, 1.8))):   # rachaduras de eco no pano
                seg('racha%d' % i, (x, -3.9 + z*0.2, z), (x + 0.6, -3.9 + z2*0.2, z2), 0.18, 0.12, 'orbe', robe, n=4)
        tr = emp('tronco', (0, 0, 8.0), body)
        rugo(sph('ombros', 1, (0, 0, 0.6), 'manto_k', tr, s=(3.4, 2.4, 1.8)), 0.1, 1.6, seed=7)
        if not apr:
            sph('colar', 1, (0, -0.2, 1.4), 'ouro', tr, s=(2.9, 2.2, 0.55), cut=lambda c: c.z < -0.2)
            for i in range(9):
                a = math.radians(-90 + (i-4)*20); sph('conta%d' % i, 0.32, (math.cos(a)*2.6, math.sin(a)*1.9 - 0.2, 1.25), 'gema' if i % 2 else 'vermelho', tr)
            sph('escaravelho', 1, (0, -2.25, -0.2), 'gema', tr, s=(0.7, 0.35, 0.85))
            for k in (-1, 1): seg('asaesc%d' % k, (k*0.4, -2.3, -0.1), (k*1.3, -2.25, 0.3), 0.25, 0.12, 'ouro', tr, n=5)
            cone('cinto', 2.85, 2.85, 0.6, (0, 0, -0.3), 'ouro', tr, seg=24, caps=False)
        else:
            cone('cinto', 2.8, 2.8, 0.45, (0, 0, -0.3), 'corda', tr, seg=20, caps=False)
            seg('ponta_c', (0.9, -2.6, -0.4), (1.1, -2.9, -2.4), 0.2, 0.2, 'corda', tr, n=4)
            lv = emp('livro', (-2.4, -1.6, -1.4), tr, rot=(0, 0, 0.4))
            box('capa_l', (1.6, 0.8, 2.0), (0, 0, 0), 'couro', lv, bevel=0.1)
            box('folhas_l', (1.3, 0.85, 1.7), (0.15, 0, 0), 'papel', lv, bevel=0.05)
            sph('vazio', 1, (0, -2.2, 0.6), 'void', tr, s=(0.9, 0.4, 0.9))
        head = emp('cabeca', (0, 0, 3.4), tr)
        rugo(sph('capuz', 2.7, (0, 0.2, 0.2), 'manto_k', head, s=(1, 1.05, 1.1)), 0.12, 1.5, 0.12, 6, seed=9)
        seg('ponta_cap', (0, 1.6, 2.2), (0, 3.2, 0.8), 0.9, 0.2, 'manto_k', head)
        sph('rosto', 1, (0, -1.9, -0.2), 'void', head, s=(1.7, 0.8, 1.6))
        for i in range(12):   # beira do capuz
            a = i/12*2*math.pi; sph('beira%d' % i, 0.32, (math.cos(a)*1.85, -2.35 - 0.15*abs(math.cos(a)), -0.2 + math.sin(a)*1.75), 'ouro' if not apr else 'manto_k', head)
        for k in (-1, 1): sph('olho%d' % k, 0.4, (k*0.7, -2.55, 0.1), 'olho_verm', head)
        if not apr:
            cone('coroa', 1.8, 2.0, 1.0, (0, 0.2, 2.6), 'ferro_esc', head, seg=12, caps=False)
            for i in range(5):
                a = math.radians(-90 + (i-2)*35); cone('pontac%d' % i, 0.35, 0.05, 1.0, (math.cos(a)*1.9, math.sin(a)*1.9 + 0.2, 3.5), 'ferro_esc', head, seg=5)
            sph('rubi_c', 0.35, (0, -1.85, 2.7), 'rubi', head)
        arms = {}
        for k in (-1, 1):
            sh_ = emp('ombro%d' % k, (k*3.0, 0, 0.6), tr, rot=(0, k*0.15, 0))
            rugo(seg('manga%d' % k, (0, 0, 0), (0, -0.3, -4.0), 1.1, 1.5, 'manto_k', sh_, n=16), 0.08, 1.6, 0.15, 6, seed=k+2)
            cone('punho%d' % k, 1.55, 1.55, 0.5, (0, -0.3, -3.8), 'ouro' if not apr else 'corda', sh_, seg=16, caps=False)
            sph('mao%d' % k, 0.7, (0, -0.4, -4.4), 'pele_pg', sh_)
            legs.append((sh_, math.pi if k < 0 else 0)); arms[k] = sh_
        st = emp('cajado', (0, -0.5, -4.4), arms[1], rot=(math.radians(-8), 0, 0))
        seg('vara', (0, 0, -4.0), (0, 0, 7.0), 0.35, 0.3, 'madeira', st, n=6)
        for z in (1.5, 4.5): cone('anel%d' % z, 0.45, 0.45, 0.4, (0, 0, z), 'ouro', st, seg=8)
        sph('orbe', 1.2, (0, 0, 8.0), 'orbe', st)
        for kk in range(3):
            b = math.radians(kk*120); seg('garra%d' % kk, (0, 0, 6.8), (math.cos(b)*1.1, math.sin(b)*1.1, 8.6), 0.25, 0.1, 'ouro', st, n=5)
        def f(t):
            for h, ph in legs: rest(h, dx=0 if t is None else 0.2*math.sin(t + ph))
            rest(robe, dy=0 if t is None else 0.04*math.sin(t*2)); lift(body, 0 if t is None else 0.4*abs(math.sin(t)))
        ANIM.append(f)

elif WHO in ('lagarto', 'chacal', 'loboN', 'cabra'):   # quadrúpedes do deserto
    lz = WHO == 'lagarto'
    ELEV, FRAME, MARGIN = 30, (28, 20) if lz else (26, 22), 3 if lz else 2.5
    pel = 'lagarto' if lz else 'chacal'
    body = emp('corpo', (0, -1.0 if lz else 0, 0), root)
    if lz:
        sph('tronco', 1, (0, 0.6, 2.4), pel, body, s=(2.2, 4.2, 1.4))
        for i in range(5): cone('crista%d' % i, 0.6, 0.05, 1.4, (0, -1.6 + i*1.2, 3.8 - abs(i-2)*0.15), 'crista', body, seg=6)
        head = emp('cabeca', (0, -4.0, 3.0), body)
        sph('cranio', 1, (0, -0.4, 0), pel, head, s=(1.6, 2.2, 1.1))
        sph('queixo', 1, (0, -0.6, -0.4), 'esq_claro', head, s=(1.2, 1.8, 0.6))
        olhos(head, -0.8, 0.7, 1.15, 0.45, mat='olho_am', s=(1, 1, 1))
        tl = emp('rabo', (0, 4.6, 2.2), body)
        for i in range(6): sph('cau%d' % i, 1.2 - i*0.17, (0, 0.2 + i*1.4, -0.3 - i*0.25), pel, tl, s=(1, 1.3, 0.8))
        leg_z, leg_x = 1.8, 2.4
    else:
        sph('tronco', 1, (0, 0.4, 4.8), pel, body, s=(2.0, 4.4, 2.1))
        sph('barriga', 1, (0, 0.4, 4.0), 'esq_claro', body, s=(1.5, 3.4, 1.4))
        sph('lombo', 1, (0, 0.6, 5.8), 'roupa', body, s=(1.4, 3.6, 0.9))
        head = emp('cabeca', (0, -4.2, 7.0), body)
        sph('cranio', 2.0, (0, 0, 0), pel, head, s=(1, 1.05, 0.95))
        seg('focinho', (0, -1.2, -0.5), (0, -4.2, -1.0), 1.2, 0.45, pel, head)
        sph('nariz', 0.4, (0, -4.3, -0.9), 'olho', head)
        for k in (-1, 1):
            seg('orelha%d' % k, (k*1.0, 0.3, 1.2), (k*1.5, 0.5, 4.4), 0.95, 0.12, pel, head)
            box('olho%d' % k, (0.6, 0.4, 0.4), (k*0.9, -1.75, 0.5), 'olho_am', head, bevel=0.05)
        tl = emp('rabo', (0, 4.6, 5.2), body, rot=(math.radians(-120), 0, 0))
        seg('rabo', (0, 0, 0), (0, 0, 4.0), 0.9, 0.5, pel, tl); sph('ponta_r', 0.6, (0, 0, 4.2), 'roupa', tl)
        leg_z, leg_x = 4.0, 1.2
    legs = []
    for nm, x, y, ph in (('fe', -leg_x, -2.2, 0), ('fd', leg_x, -2.2, math.pi), ('te', -leg_x, 2.8, math.pi), ('td', leg_x, 2.8, 0)):
        h = emp('perna'+nm, (x, y, leg_z), body)
        if lz:
            seg('perna'+nm, (0, 0, 0), (x*0.5, -0.4, -leg_z + 0.4), 0.6, 0.45, pel, h)
            sph('pata'+nm, 0.55, (x*0.5, -0.8, -leg_z + 0.4), pel, h, s=(1.2, 1.3, 0.5))
        else:
            seg('perna'+nm, (0, 0, 0), (0, 0, -leg_z + 0.5), 0.65, 0.42, pel, h)
            sph('pata'+nm, 0.5, (0, -0.4, -leg_z + 0.5), 'roupa', h, s=(1, 1.4, 0.6))
        legs.append((h, ph))
    if WHO == 'cabra':
        for k in (-1, 1):
            pts = [(k*0.8, 0.2, 1.4), (k*1.6, 1.2, 2.6), (k*2.4, 2.6, 2.4), (k*2.6, 3.2, 1.2)]
            for i in range(3): seg('chifre%d%d' % (k, i), pts[i], pts[i+1], 0.6 - i*0.15, 0.45 - i*0.15, 'chifre', head, n=8)
        seg('barbicha', (0, -3.0, -1.2), (0, -3.2, -2.8), 0.5, 0.1, 'branco_n', head, n=6)
    andar(legs, 0.7 if lz else 0.65, body, 0.25 if lz else 0.5)
    ANIM.append(lambda t: rest(tl, dz=0 if t is None else 0.2*math.sin(t)))

elif WHO in ('abutre', 'gaivota', 'gaviao'):     # Abutre Carniceiro: voa em bando
    ELEV, FRAME, MARGIN = 30, (32, 24), 2
    body = emp('corpo', (0, 0, 8.0), root)
    sph('tronco', 1, (0, 0.6, 0), 'abutre', body, s=(2.2, 3.4, 2.0))
    sph('gola', 1, (0, -1.8, 1.0), 'abutre_cl', body, s=(1.9, 1.3, 1.4), lumpy=0.3)
    head = emp('cabeca', (0, -2.8, 2.4), body)
    seg('pescoco', (0, 0.8, -1.0), (0, 0, 0), 0.8, 0.7, 'pele_ab', head)
    sph('cranio', 1.3, (0, -0.2, 0.2), 'pele_ab', head)
    cone('bico', 0.6, 0.1, 1.8, (0, -1.8, -0.1), 'capacete', head, rot=(math.radians(100), 0, 0), seg=8)
    olhos(head, -1.0, 0.6, 0.65, 0.3, s=(1, 0.6, 1))
    asas = []
    for k in (-1, 1):
        w = emp('asa%d' % k, (k*1.6, 0.4, 0.6), body)
        P = [(0, -1.0, 0), (k*5.5, -0.6, 1.2), (k*11, 0.6, 0.4), (k*10, 2.6, -0.2), (k*5, 3.2, -0.2), (0, 2.0, 0)]
        bm = bmesh.new(); vs = [bm.verts.new(q) for q in P]
        for i in range(1, len(vs)-1): bm.faces.new((vs[0], vs[i], vs[i+1]))
        ob_bm('asa%d' % k, bm, 'abutre', w, smooth=False)
        for i in range(4): seg('pena%d%d' % (k, i), (k*(7 + i*1.0), 0.6 + i*0.5, 0.3), (k*(8.5 + i*1.0), 3.2 + i*0.4, -0.3), 0.4, 0.2, 'abutre', w, n=5)
        asas.append((w, k))
    cone('cauda', 1.4, 0.4, 2.6, (0, 4.6, -0.3), 'abutre', body, rot=(math.radians(-80), 0, 0), seg=8)
    for k in (-1, 1): seg('garra%d' % k, (k*0.8, 1.0, -1.6), (k*0.9, 1.4, -2.8), 0.3, 0.2, 'capacete', body, n=5)
    def f(t):
        tt = 0 if t is None else t
        for w, k in asas: rest(w, dy=-k*(0.45*math.sin(tt*2) if t is not None else 0.1))
        lift(body, 0 if t is None else 0.8*math.sin(tt*2 + 0.8))
    ANIM.append(f)

elif WHO == 'cacto':      # Cacto Andante: braços e flor na cabeça
    ELEV, FRAME, MARGIN = 24, (26, 28), 2.2
    body = emp('corpo', (0, 0, 0), root); legs = []
    for k in (-1, 1):
        h = emp('pe%d' % k, (k*1.6, 0, 2.0), body)
        seg('pe%d' % k, (0, 0, 0), (0, -0.2, -1.6), 1.2, 1.0, 'cacto', h); legs.append((h, 0 if k < 0 else math.pi))
    tr = emp('tronco', (0, 0, 1.8), body)
    seg('tronco', (0, 0, 0), (0, 0, 10.0), 3.0, 2.8, 'cacto', tr, n=10)
    sph('topo', 2.8, (0, 0, 10.0), 'cacto', tr, s=(1, 1, 0.8))
    for k in (-1, 1):
        a = emp('braco%d' % k, (k*2.6, 0, 5.4 + (k > 0)*1.2), tr, rot=(0, k*0.05, 0))
        seg('braco%d' % k, (0, 0, 0), (k*2.6, 0, 0), 1.2, 1.2, 'cacto', a, n=10)
        seg('braco_up%d' % k, (k*2.6, 0, -0.4), (k*2.6, 0, 3.6), 1.15, 1.0, 'cacto', a, n=10)
        sph('braco_t%d' % k, 1.0, (k*2.6, 0, 3.6), 'cacto', a)
        legs.append((a, math.pi if k < 0 else 0))
    import random; rnd = random.Random(9)
    for i in range(14):
        an = rnd.uniform(0, 2*math.pi); z = rnd.uniform(1.0, 10.5)
        cone('esp%d' % i, 0.18, 0.02, 0.9, (math.cos(an)*3.0, math.sin(an)*3.0, z), 'dente', tr, rot=(0, math.pi/2, an), seg=4)
    for k in (-1, 1): box('olho%d' % k, (0.8, 0.4, 0.9), (k*1.0, -2.85, 7.4), 'olho', tr, bevel=0.1)
    seg('boca', (-0.9, -2.9, 5.6), (0.9, -2.9, 5.6), 0.3, 0.3, 'olho', tr)
    for i in range(5):
        a = i/5*2*math.pi; sph('petala%d' % i, 0.9, (math.cos(a)*1.0, math.sin(a)*1.0, 12.1), 'flor', tr, s=(1, 1, 0.5))
    sph('miolo', 0.6, (0, 0, 12.4), 'amarelo', tr)
    andar(legs, 0.3, body, 0.3)

elif WHO == 'escorpiao':  # Escorpião Rubro: cauda erguida com ferrão
    ELEV, FRAME, MARGIN = 32, (30, 26), 3.5
    body = emp('corpo', (0, -1.0, 0), root)
    sph('torax', 1, (0, 0, 2.6), 'escorp', body, s=(2.6, 3.6, 1.4))
    for i in range(3): cone('placa%d' % i, 2.5 - i*0.2, 2.4 - i*0.2, 0.4, (0, -1.4 + i*1.4, 3.6), 'escorp', body, seg=14)
    head = emp('cabeca', (0, -3.6, 2.6), body)
    sph('cabeca', 1, (0, 0, 0), 'escorp', head, s=(2.0, 1.4, 1.0))
    for k in (-1, 1): sph('olho%d' % k, 0.35, (k*0.6, -0.8, 0.8), 'olho_am', head)
    pincas = []
    for k in (-1, 1):
        pc = emp('pinca%d' % k, (k*1.8, -0.6, 0), head, rot=(0, 0, k*0.3))
        seg('braco%d' % k, (0, 0, 0), (k*1.4, -2.6, 0.4), 0.6, 0.6, 'escorp', pc)
        sph('garra%d' % k, 1, (k*1.6, -3.8, 0.4), 'escorp', pc, s=(1.3, 1.6, 0.9))
        seg('dedo%d' % k, (k*1.0, -4.6, 0.4), (k*0.6, -6.0, 0.4), 0.5, 0.15, 'escorp', pc, n=6)
        seg('dedo2%d' % k, (k*2.1, -4.6, 0.4), (k*1.6, -5.9, 0.4), 0.45, 0.12, 'escorp', pc, n=6)
        pincas.append((pc, k))
    tl = emp('cauda', (0, 3.2, 3.0), body)
    pts = [(0, 0, 0), (0, 1.4, 1.6), (0, 1.8, 3.6), (0, 1.2, 5.6), (0, -0.2, 7.0), (0, -1.8, 7.4)]
    for i, q in enumerate(pts): sph('cau%d' % i, 1.2 - i*0.1, q, 'escorp', tl, s=(1, 1, 1))
    seg('ferrao', pts[-1], (0, -3.2, 6.4), 0.6, 0.05, 'capacete', tl, n=8)
    legs = []
    for k in (-1, 1):
        for j in range(4):
            h = emp('pata%d_%d' % (k, j), (k*2.0, -1.4 + j*1.1, 2.4), body, rot=(0, 0, -k*math.radians((-30, -10, 10, 30)[j])))
            seg('coxa%d%d' % (k, j), (0, 0, 0), (k*2.4, 0, 0.8), 0.4, 0.35, 'escorp', h, n=6)
            seg('canela%d%d' % (k, j), (k*2.4, 0, 0.8), (k*3.6, 0, -2.2), 0.35, 0.15, 'escorp', h, n=6)
            legs.append((h, (j % 2)*math.pi + (0 if k < 0 else math.pi)))
    def f(t):
        for h, ph in legs: rest(h, dz=0 if t is None else 0.25*math.sin(t*2 + ph))
        for pc, k in pincas: rest(pc, dz=0 if t is None else k*0.1*math.sin(t*2))
        rest(tl, dx=0 if t is None else 0.08*math.sin(t*2))
    ANIM.append(f)

elif WHO == 'serpente':   # Serpente das Dunas: naja de capuz aberto
    ELEV, FRAME, MARGIN = 26, (26, 30), 2.4
    body = emp('corpo', (0, 0, 0), root); SEGS = []
    for i in range(9):
        a = i*0.75; r = 3.6 - i*0.18
        e = emp('anel%d' % i, (math.cos(a)*r*0.9, math.sin(a)*r*0.9 + 0.6, 1.3 + i*0.12), body)
        sph('seg%d' % i, 1.5 - i*0.08, (0, 0, 0), 'serp' if i % 2 else 'roupa', e, s=(1, 1, 0.85)); SEGS.append((e, i))
    nk = emp('pescoco', (0, -2.4, 1.6), body)
    pts = [(0, 0.4, 0), (0, 0.2, 2.4), (0, -0.1, 4.8), (0, -0.4, 7.0)]
    for i in range(3): seg('pesc%d' % i, pts[i], pts[i+1], 1.5, 1.4, 'serp', nk)
    sph('capuz', 1, (0, 0.4, 6.2), 'serp', nk, s=(4.0, 0.8, 3.2))
    sph('capuz_f', 1, (0, -0.2, 6.0), 'turbante', nk, s=(2.8, 0.5, 2.4))
    for k in (-1, 1): sph('marca%d' % k, 0.6, (k*1.6, -0.55, 6.6), 'roupa', nk, s=(1, 0.4, 1))
    hd = emp('cabeca', (0, -1.6, 8.6), nk)
    sph('cranio', 1, (0, -0.6, 0), 'serp', hd, s=(1.5, 2.0, 1.1))
    olhos(hd, -1.7, 0.5, 0.95, 0.35, mat='vermelho', s=(1, 0.8, 1))
    seg('lingua', (0, -2.5, -0.3), (0, -3.6, -0.6), 0.2, 0.15, 'vermelho', hd, n=5)
    def f(t):
        rest(nk, dx=0 if t is None else 0.1*math.sin(t), dy=0 if t is None else 0.08*math.sin(t*2))
        lift(body, 0)
    ANIM.append(f)

elif WHO in ('escaravelho', 'besouroT', 'besouroP'):   # besouros (o enxame são três juntos)
    enx = WHO == 'besouroT'
    ELEV, FRAME, MARGIN = 32, (30, 24) if not enx else (28, 22), 3.5 if not enx else 4.5
    corC = 'besouro' if enx else 'escar'
    root_b = emp('bando', (0, 0, 0), root)
    lista = [(0, 0, 1.0)] if not enx else [(-3.6, 1.6, 0.62), (3.4, 1.2, 0.58), (0, -2.6, 0.66)]
    legs = []; KS = []
    for n, (ox, oy, Kb) in enumerate(lista):
        b = emp('besouro%d' % n, (ox, oy, 0), root_b); b.scale = (Kb, Kb, Kb); KS.append(b)
        sph('casco', 1, (0, 1.4, 2.8), corC, b, s=(3.4, 4.2, 2.3), cut=lambda c: c.z < -0.3)
        seg('risca', (0, -2.4, 5.0), (0, 5.4, 3.6), 0.2, 0.2, 'olho', b, n=4)
        sph('pronoto', 1, (0, -3.0, 2.8), corC, b, s=(2.4, 1.6, 1.5))
        sph('cabeca', 1, (0, -4.6, 2.4), 'olho', b, s=(1.5, 1.2, 1.0))
        pts = [(0, -5.0, 2.8), (0, -6.4, 3.8), (0, -7.2, 5.4), (0, -7.0, 6.8)]
        for i in range(3): seg('chifre%d' % i, pts[i], pts[i+1], 0.8 - i*0.22, 0.6 - i*0.22, corC, b, n=8)
        for k in (-1, 1): sph('olho%d' % k, 0.35, (k*1.0, -5.4, 2.6), 'amarelo', b)
        for k in (-1, 1):
            for j in range(3):
                h = emp('pata%d%d%d' % (n, k, j), (k*2.8, -1.4 + j*2.0, 2.0), b, rot=(0, 0, -k*math.radians((-25, 0, 25)[j])))
                seg('pata%d%d%d' % (n, k, j), (0, 0, 0), (k*2.2, 0, -2.0), 0.4, 0.25, 'olho', h, n=5)
                legs.append((h, (j % 2)*math.pi + (0 if k < 0 else math.pi) + n))
    def f(t):
        for h, ph in legs: rest(h, dz=0 if t is None else 0.3*math.sin(t*2 + ph))
        for n, b in enumerate(KS): lift(b, 0 if t is None else 0.3*abs(math.sin(t*2 + n)))
    ANIM.append(f)
elif WHO in ('caranguejo', 'eremita'):  # Caranguejo Couraçado (e o Caranguejo-Eremita, que mora numa concha)
    ELEV, FRAME, MARGIN = (32, (32, 26), 3) if WHO == 'caranguejo' else (32, (34, 34), 4.5)
    body = emp('corpo', (0, 0, 0), root)
    sph('casco', 1, (0, 0.4, 3.0), 'carang', body, s=(4.6, 3.4, 1.9), lumpy=0.2, cut=lambda c: c.z < -0.5)
    sph('barriga', 1, (0, 0.4, 2.4), 'esq_claro', body, s=(3.8, 2.8, 0.8))
    for k in (-1, 1):
        seg('haste%d' % k, (k*1.2, -2.6, 3.8), (k*1.4, -3.0, 5.6), 0.3, 0.3, 'carang', body, n=6)
        sph('olho%d' % k, 0.55, (k*1.4, -3.0, 5.8), 'olho', body)
    pincas = []
    for k in (-1, 1):
        pc = emp('pinca%d' % k, (k*3.6, -2.0, 3.0), body, rot=(0, 0, k*0.2))
        seg('braco%d' % k, (0, 0, 0), (k*1.2, -2.2, 0.6), 0.7, 0.7, 'carang', pc)
        sph('garra%d' % k, 1, (k*1.6, -3.6, 0.8), 'carang', pc, s=(1.6, 1.9, 1.2))
        seg('dedo%d' % k, (k*0.8, -4.8, 0.8), (k*0.4, -6.2, 1.0), 0.6, 0.15, 'carang', pc, n=6)
        seg('dedo2%d' % k, (k*2.3, -4.9, 0.8), (k*1.8, -6.0, 1.0), 0.5, 0.12, 'carang', pc, n=6)
        pincas.append((pc, k))
    if WHO == 'eremita':
        cc = emp('concha', (0, 1.4, 4.4), body, rot=(math.radians(-20), 0, 0))
        for i in range(6):
            a = i*1.1; r = 3.2 - i*0.45; sph('volta%d' % i, r, (math.cos(a)*0.8, math.sin(a)*0.6, i*1.0), '#e8d8a8' if i % 2 else '#c8b078', cc)
    legs = []
    for k in (-1, 1):
        for j in range(3):
            h = emp('pata%d_%d' % (k, j), (k*3.6, -0.4 + j*1.4, 2.6), body, rot=(0, 0, -k*math.radians((-20, 5, 30)[j])))
            seg('coxa%d%d' % (k, j), (0, 0, 0), (k*2.0, 0, 1.0), 0.45, 0.4, 'carang', h, n=6)
            seg('canela%d%d' % (k, j), (k*2.0, 0, 1.0), (k*3.0, 0, -2.6), 0.4, 0.15, 'carang', h, n=6)
            legs.append((h, (j % 2)*math.pi + (0 if k < 0 else math.pi)))
    def f(t):
        for h, ph in legs: rest(h, dz=0 if t is None else 0.25*math.sin(t*2 + ph))
        for pc, k in pincas: rest(pc, dx=0 if t is None else 0.15*math.sin(t*2 + k))
    ANIM.append(f)

elif WHO in ('aguaviva', 'nevasca', 'ecoF'):   # coisas que flutuam
    ELEV, FRAME, MARGIN = 26, (22, 26), 2
    body = emp('corpo', (0, 0, 5.0), root); TT = []
    if WHO == 'aguaviva':
        sph('cupula', 1, (0, 0, 5.0), 'aguav', body, s=(4.4, 4.4, 3.4), cut=lambda c: c.z < -0.35)
        sph('miolo', 1, (0, 0, 5.2), 'rosa', body, s=(2.2, 2.2, 1.6))
        for k in (-1, 1): sph('olho%d' % k, 0.5, (k*1.3, -4.0, 5.6), 'olho', body, s=(1, 0.5, 1.2))
        for i in range(8):
            a = i/8*2*math.pi; x, y = math.cos(a)*3.0, math.sin(a)*3.0
            t_ = emp('tent%d' % i, (x, y, 4.0), body)
            pts = [(0, 0, 0), (0.3, 0, -2.0), (-0.2, 0, -4.0), (0.3, 0, -5.6)]
            for j in range(3): seg('t%d_%d' % (i, j), pts[j], pts[j+1], 0.45 - j*0.1, 0.35 - j*0.1, 'aguav', t_, n=6)
            TT.append((t_, i))
    elif WHO == 'nevasca':
        sph('corpo', 1, (0, 0, 4.4), 'gelo', body, s=(3.6, 3.4, 4.0), cut=lambda c: c.z < -0.6)
        for i in range(8):
            a = i/8*2*math.pi; cone('franja%d' % i, 1.2, 0.1, 3.0, (math.cos(a)*2.6, math.sin(a)*2.4, 0.6), 'gelo', body, rot=(math.pi, 0, 0), seg=6)
        for i in range(5):
            a = math.radians(-90 + (i-2)*40); cone('cristal%d' % i, 0.6, 0.05, 2.4, (math.cos(a)*2.0, math.sin(a)*2.0, 8.6), 'cristal', body, seg=5, rot=(math.sin(a)*-0.3, math.cos(a)*0.3, 0))
        for k in (-1, 1): sph('olho%d' % k, 0.6, (k*1.2, -3.1, 5.2), 'olho', body, s=(1, 0.5, 1.3))
        sph('boca', 1, (0, -3.2, 3.6), 'olho', body, s=(0.8, 0.4, 0.5))
        for k in (-1, 1):
            a_ = emp('braco%d' % k, (k*3.2, 0, 4.4), body, rot=(0, k*0.6, 0))
            seg('braco%d' % k, (0, 0, 0), (k*0.5, -0.6, -3.4), 1.0, 0.3, 'gelo', a_); TT.append((a_, k))
    else:  # ecoF
        sph('corpo', 1, (0, 0, 4.0), 'eco', body, s=(4.2, 3.8, 3.6), lumpy=0.7, seed=4)
        sph('boca', 1, (0, -2.9, 3.4), 'void', body, s=(2.4, 1.2, 1.6))
        for i in range(5): cone('dente%d' % i, 0.35, 0.05, 1.0, (-1.6 + i*0.8, -3.6, 4.6), 'dente', body, rot=(math.pi, 0, 0), seg=5)
        for k in (-1, 1): sph('olho%d' % k, 0.55, (k*1.8, -3.1, 5.8), 'eco_br', body, s=(1, 0.5, 1))
        for i in range(6):
            a = i/6*2*math.pi; t_ = emp('fio%d' % i, (math.cos(a)*2.8, math.sin(a)*2.6, 1.6), body)
            seg('fio%d' % i, (0, 0, 0), (math.cos(a)*1.0, math.sin(a)*1.0, -2.6), 1.0, 0.2, 'eco', t_); TT.append((t_, i))
    def f(t):
        lift(body, 0 if t is None else 0.8*math.sin(t))
        for t_, i in TT: rest(t_, dx=0 if t is None else 0.15*math.sin(t*2 + i), dy=0 if t is None else 0.1*math.cos(t*2 + i))
    ANIM.append(f)

elif WHO == 'polvo':      # Polvo da Maré
    ELEV, FRAME, MARGIN = 30, (30, 26), 3
    body = emp('corpo', (0, 0, 0), root)
    sph('cabeca', 1, (0, 0.8, 6.4), 'polvo', body, s=(3.0, 3.2, 3.6))
    sph('manto', 1, (0, -0.2, 3.4), 'polvo', body, s=(3.0, 3.0, 1.8))
    for k in (-1, 1):
        sph('olho%d' % k, 0.9, (k*1.6, -2.6, 4.6), 'amarelo', body, s=(1, 0.6, 1.1))
        box('pupila%d' % k, (0.9, 0.3, 0.35), (k*1.6, -3.15, 4.6), 'olho', body, bevel=0.05)
    for i in range(6): sph('pinta%d' % i, 0.5, (math.cos(i)*2.6, math.sin(i)*2.4 + 0.8, 7.6 + (i % 3)*0.8), 'roxo', body, s=(1, 1, 0.4))
    TT = []
    for i in range(8):
        a = i/8*2*math.pi + math.pi/8; t_ = emp('tent%d' % i, (math.cos(a)*2.0, math.sin(a)*2.0, 2.4), body, rot=(0, 0, a + math.pi/2))
        pts = [(0, 0, 0), (0, -1.6, -1.6), (0, -3.4, -2.0), (0, -4.8, -1.4), (0, -5.4, -0.4)]
        for j in range(4): seg('t%d_%d' % (i, j), pts[j], pts[j+1], 0.9 - j*0.18, 0.75 - j*0.18, 'polvo', t_, n=8)
        TT.append((t_, i))
    def f(t):
        for t_, i in TT: rest(t_, dx=0 if t is None else 0.2*math.sin(t*2 + i*0.8))
        lift(body, 0 if t is None else 0.4*abs(math.sin(t)))
    ANIM.append(f)

elif WHO in ('ursoB', 'urso'):  # Urso Branco (e o urso da Forma de Urso do Druida)
    ELEV, FRAME, MARGIN = 28, (30, 26), 2.5
    body = emp('corpo', (0, 0, 0), root)
    sph('tronco', 1, (0, 0.8, 5.8), 'branco_n', body, s=(3.6, 6.0, 3.4), lumpy=0.3)
    sph('ombros', 1, (0, -2.6, 6.6), 'branco_n', body, s=(3.4, 2.8, 3.0), lumpy=0.3, seed=3)
    head = emp('cabeca', (0, -5.6, 6.6), body)
    sph('cranio', 2.4, (0, 0, 0), 'branco_n', head, s=(1, 1.1, 0.9))
    seg('focinho', (0, -1.6, -0.6), (0, -3.6, -0.9), 1.4, 1.0, 'branco_n', head)
    sph('nariz', 0.55, (0, -3.9, -0.6), 'olho', head)
    olhos(head, -2.1, 0.5, 1.0, 0.35, s=(1, 0.6, 1))
    for k in (-1, 1): sph('orelha%d' % k, 0.8, (k*1.6, 0.4, 1.8), 'branco_n', head, s=(1, 0.6, 1))
    legs = []
    for nm, x, y, ph in (('fe', -2.0, -3.0, 0), ('fd', 2.0, -3.0, math.pi), ('te', -2.0, 3.6, math.pi), ('td', 2.0, 3.6, 0)):
        h = emp('perna'+nm, (x, y, 4.8), body)
        seg('perna'+nm, (0, 0, 0), (0, 0, -4.2), 1.5, 1.3, 'branco_n', h)
        sph('pata'+nm, 1.3, (0, -0.4, -4.3), 'branco_n', h, s=(1.1, 1.4, 0.6))
        for c in (-0.6, 0, 0.6): cone('unha%s%s' % (nm, c), 0.2, 0.02, 0.6, (c, -1.9, -4.4), 'olho', h, rot=(math.radians(90), 0, 0), seg=4)
        legs.append((h, ph))
    andar(legs, 0.45, body, 0.4)

elif WHO == 'grimorio':   # Grimório Errante: livro que voa batendo as capas
    ELEV, FRAME, MARGIN = 30, (34, 28), 2
    body = emp('corpo', (0, 0, 7.0), root); body.scale = (1.5, 1.5, 1.5)
    seg('lombada', (0, 2.8, 0), (0, -2.8, 0), 0.6, 0.6, 'capa_l', body, n=8)
    capas = []
    for k in (-1, 1):
        c = emp('capa%d' % k, (0, 0, 0), body, rot=(0, k*math.radians(-25), 0))
        box('capa%d' % k, (4.6, 6.0, 0.5), (k*2.4, 0, 0), 'capa_l', c, bevel=0.15)
        box('folhas%d' % k, (4.2, 5.6, 0.7), (k*2.2, 0, 0.55), 'pagina', c, bevel=0.1)
        box('canto%d' % k, (1.0, 1.0, 0.6), (k*4.4, -2.7, -0.05), 'ouro', c, bevel=0.1)
        for i in range(3): seg('linha%d%d' % (k, i), (k*0.8, -1.6 + i*1.4, 0.95), (k*3.6, -1.6 + i*1.4, 0.95), 0.12, 0.12, 'roupa', c, n=4)
        capas.append((c, k))
    sph('olho', 1, (0, -0.4, 1.2), 'abutre_cl', body, s=(1.2, 1.0, 0.6))
    sph('pupila', 0.55, (0, -0.6, 1.7), 'orbe', body)
    for i, (x, y, z) in enumerate(((-3.0, -2, 3.2), (3.4, 1, 2.6))): box('pag%d' % i, (1.6, 2.0, 0.15), (x, y, z), 'pagina', body, bevel=0.02, rot=(0.3*i, 0.5, 0.4))
    def f(t):
        for c, k in capas: rest(c, dy=k*(math.radians(-25) + (0 if t is None else 0.45*math.sin(t*2))) - c['r0'][1])
        lift(body, 0 if t is None else 0.8*math.sin(t*2))
    ANIM.append(f)

elif WHO == 'fagulha':    # Fagulha Arcana: faísca azul que zune em bando
    ELEV, FRAME, MARGIN = 28, (20, 20), 1.5
    body = emp('corpo', (0, 0, 4.0), root); body.scale = (1.4, 1.4, 1.4)
    sph('nucleo', 1.6, (0, 0, 2.0), 'cristal', body)
    for i, d in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
        seg('raio%d' % i, (d[0]*1.0, d[1]*1.0, 2.0 + d[2]*1.0), (d[0]*3.2, d[1]*3.2, 2.0 + d[2]*3.0), 0.6, 0.05, 'esp_azul', body, n=6)
    for k in (-1, 1): sph('olho%d' % k, 0.35, (k*0.6, -1.5, 2.2), 'noite', body)
    orb = emp('orbita', (0, 0, 2.0), body)
    for i in range(3):
        a = i/3*2*math.pi; sph('fa%d' % i, 0.45, (math.cos(a)*3.6, math.sin(a)*3.6, math.sin(a*2)*0.8), 'estrela', orb)
    def f(t):
        rest(orb, dz=0 if t is None else t)
        lift(body, 0 if t is None else 0.6*math.sin(t*2))
    ANIM.append(f)
elif WHO == 'mestreMasc':  # Mestre das Máscaras: manto roxo flutuante, máscara rachada e máscaras douradas em volta
    ELEV, FRAME, MARGIN = 24, (44, 42), 3
    body = emp('corpo', (0, 0, 2.0), root)
    robe = emp('manto', (0, 0, 0), body)
    cone('saia', 9.0, 4.6, 13, (0, 0, 6.5), 'manto', robe, seg=24)
    for i in range(10):
        a = i/10*2*math.pi; cone('franja%d' % i, 1.6, 0.1, 3.0, (math.cos(a)*8.0, math.sin(a)*8.0, 0.4), 'manto', robe, rot=(math.pi, 0, 0), seg=6)
    cone('barra', 9.1, 8.9, 0.8, (0, 0, 1.2), 'ouro', robe, seg=24, caps=False)
    sph('ombros', 1, (0, 0, 13.4), 'manto', body, s=(6.4, 4.6, 3.0))
    head = emp('cabeca', (0, -0.4, 18.6), body)
    sph('capuz', 5.0, (0, 0.4, 0.4), 'manto', head, s=(1, 1.05, 1.1))
    cone('ponta', 2.4, 0.2, 4.0, (0, 2.6, 4.6), 'manto', head, rot=(math.radians(-40), 0, 0), seg=12)
    sph('sombra', 1, (0, -3.0, 0), 'void', head, s=(3.4, 1.8, 3.6))
    ms = emp('mascara', (0, -4.4, 0), head)
    sph('mascara_b', 1, (-1.2, 0, 0), 'branco', ms, s=(1.6, 0.8, 3.0), cut=lambda c: c.x > 0.05)
    sph('mascara_p', 1, (-1.15, 0, 0), 'mascara', ms, s=(1.6, 0.8, 3.0), cut=lambda c: c.x < -0.05, rot=(0, 0, 0))
    box('olho_b', (1.0, 0.5, 0.6), (-1.4, -0.7, 0.8), 'olho', ms, bevel=0.1)
    sph('olho_v', 0.55, (1.2, -0.7, 0.8), 'olho_verm', ms)
    seg('racha', (0.0, -0.75, 2.6), (-0.6, -0.75, -2.2), 0.18, 0.18, 'olho', ms, n=4)
    seg('boca', (-2.0, -0.75, -1.4), (0.2, -0.75, -1.6), 0.25, 0.25, 'olho', ms, n=4)
    arms = []
    for k in (-1, 1):
        a = emp('braco%d' % k, (k*6.0, 0, 13.0), body, rot=(0, k*0.35, 0))
        seg('manga%d' % k, (0, 0, 0), (0, -0.8, -6.0), 2.0, 3.0, 'manto', a)
        sph('mao%d' % k, 1.1, (0, -1.2, -6.8), 'branco', a)
        arms.append((a, k))
    orb = emp('orbita', (0, 0, 12.0), body)
    for i in range(3):
        a = i/3*2*math.pi + 0.5; m_ = emp('mask%d' % i, (math.cos(a)*11.5, math.sin(a)*8.0, 1.0 + 1.5*math.sin(a*2)), orb)
        sph('m%d' % i, 1, (0, 0, 0), 'ouro', m_, s=(1.8, 0.7, 2.3))
        for k in (-1, 1): box('mo%d%d' % (i, k), (0.7, 0.5, 0.5), (k*0.7, -0.6, 0.5), 'olho', m_, bevel=0.05)
        seg('mb%d' % i, (-0.6, -0.65, -0.8), (0.6, -0.65, -0.8), 0.2, 0.2, 'olho', m_, n=4)
    def f(t):
        tt = 0 if t is None else t
        lift(body, 0 if t is None else 0.8*math.sin(tt))
        rest(orb, dz=0 if t is None else tt*0.5)
        rest(robe, dy=0 if t is None else 0.05*math.sin(tt*2))
        for a, k in arms: rest(a, dx=0 if t is None else 0.15*math.sin(tt + k))
    ANIM.append(f)

elif WHO == 'reiSethkar':  # Rei Sethkar, o Soberano Enfaixado
    ELEV, FRAME, MARGIN = 22, (46, 48), 3
    body, tr, head, legs, arms = humanoide('faixa', 'faixa', h_perna=7.0, larg=8.4, alt_tronco=8.4, braco=7.6, cabeca_r=3.6, grosso=1.6)
    box('saiote', (8.6, 5.6, 4.4), (0, 0, 0.6), 'faixa', tr, bevel=1.0)
    box('cinto', (8.8, 5.8, 1.0), (0, 0, 2.6), 'ouro', tr, bevel=0.3)
    box('avental', (2.6, 0.6, 5.2), (0, -2.9, 0.2), 'noite', tr, bevel=0.2)
    for i in range(4): box('listra%d' % i, (2.7, 0.65, 0.4), (0, -2.95, -1.8 + i*1.3), 'ouro', tr, bevel=0.05)
    box('torso', (7.6, 5.0, 6.0), (0, 0, 5.4), 'faixa', tr, bevel=1.6)
    for i in range(5): seg('ata%d' % i, (-3.9, -2.55, 3.0 + i*1.1), (3.9, -2.55, 3.4 + i*1.1 + (0.5 if i % 2 else -0.4)), 0.3, 0.3, 'tan', tr, n=5)
    sph('colar', 1, (0, -0.4, 8.2), 'ouro', tr, s=(5.4, 3.6, 1.6), cut=lambda c: c.z < -0.4)
    for i in range(7):
        a = math.radians(-90 + (i-3)*22); sph('gema%d' % i, 0.55, (math.cos(a)*4.4, math.sin(a)*3.0 - 0.4, 8.4), 'noite' if i % 2 else 'jade', tr)
    cp = emp('capa', (0, 2.4, 8.0), tr)
    seg('capa', (0, 0, 0), (0, 1.4, -13.0), 3.4, 4.8, 'manto', cp)
    sph('cranio', 3.6, (0, 0, 0), 'faixa', head)
    for i in range(3): cone('ata_c%d' % i, 3.65, 3.65, 0.4, (0, 0, -2.0 + i*1.2), 'tan', head, rot=(0.1*(i-1), 0, 0), seg=20, caps=False)
    for k in (-1, 1): sph('olho%d' % k, 0.7, (k*1.3, -3.3, 0.3), 'olho_verde', head, s=(1.2, 0.5, 0.8))
    nm = emp('nemes', (0, 0.4, 1.2), head)
    sph('nemes', 4.1, (0, 0, 0), 'ouro', nm, s=(1.05, 1.0, 0.9), cut=lambda c: c.y < -2.2 and c.z < 2.5)
    for k in (-1, 1):
        seg('aba%d' % k, (k*3.4, -0.6, -0.6), (k*3.6, -1.6, -6.2), 1.6, 1.8, 'ouro', nm)
        for i in range(3): seg('fx%d%d' % (k, i), (k*3.9, -1.0 - i*0.25, -1.4 - i*1.6), (k*4.0, -1.2 - i*0.25, -2.2 - i*1.6), 1.0, 1.0, 'noite', nm, n=8)
    for i in range(3): cone('fxn%d' % i, 4.15 - i*0.3, 4.15 - i*0.3, 0.6, (0, 0.2, 0.6 + i*1.3), 'noite', nm, seg=24, caps=False)
    cone('coroa', 3.0, 3.2, 1.4, (0, 0.2, 4.0), 'ferro_esc', nm, seg=16, caps=False)
    for i in range(7):
        a = math.radians(-90 + (i-3)*30); cone('pontac%d' % i, 0.55, 0.05, 1.8, (math.cos(a)*3.1, math.sin(a)*3.1 + 0.2, 5.5), 'ferro_esc', nm, seg=5)
    cone('serpe', 0.5, 0.2, 2.0, (0, -3.9, 2.4), 'ouro', nm, rot=(math.radians(-15), 0, 0), seg=8)
    st = emp('cetro', (0, -1.0, -7.8), arms[1], rot=(math.radians(-8), 0, 0))
    seg('vara', (0, 0, -6.0), (0, 0, 10.0), 0.6, 0.5, 'ouro', st, n=8)
    pts = [(0, 0, 10.0), (0, -1.0, 11.6), (0, -2.4, 12.0), (0, -3.4, 11.0)]
    for i in range(3): seg('gancho%d' % i, pts[i], pts[i+1], 0.6, 0.55, 'ouro', st, n=8)
    sph('gema_c', 1.3, (0, 0, 9.6), 'jade', st)
    rest(arms[-1], dx=math.radians(-55)); arms[-1]['r0'] = list(arms[-1].rotation_euler)
    andar([(h, ph) for h, ph in legs if 'quadril' in h.name], 0.3, body, 0.4)

elif WHO == 'ozren':      # Mestre Ozren, o Faminto: mago velho, manto azul-noite rasgado e o vazio no peito
    ELEV, FRAME, MARGIN = 22, (44, 48), 3
    body = emp('corpo', (0, 0, 1.5), root)
    robe = emp('manto', (0, 0, 0), body)
    cone('saia', 7.8, 4.2, 14, (0, 0, 7.0), 'noite', robe, seg=24)
    for i in range(12):
        a = i/12*2*math.pi; cone('rasgo%d' % i, 1.4, 0.1, 2.0 + (i % 3)*1.0, (math.cos(a)*7.0, math.sin(a)*7.0, 0.2), 'noite', robe, rot=(math.pi, 0, 0), seg=5)
    for k in (-1, 1): seg('faixa%d' % k, (k*1.6, -4.3, 13.5), (k*2.6, -7.2, 0.6), 0.4, 0.4, 'prata', robe, n=6)
    sph('ombros', 1, (0, 0, 14.2), 'noite', body, s=(5.6, 4.0, 2.6))
    sph('vazio_borda', 1, (0, -4.9, 11.4), 'roxo', body, s=(2.6, 0.8, 2.6))
    sph('vazio', 1, (0, -5.4, 11.4), 'void', body, s=(2.0, 0.6, 2.0))
    head = emp('cabeca', (0, -0.4, 18.6), body)
    sph('capuz', 4.4, (0, 0.5, 0.6), 'noite', head, s=(1, 1.05, 1.15))
    sph('rosto', 1, (0, -3.0, -0.2), 'cabelo_m', head, s=(2.4, 1.6, 2.6))
    for k in (-1, 1): sph('olho%d' % k, 0.65, (k*0.9, -4.5, 0.4), 'estrela', head, s=(1.1, 0.5, 0.7))
    seg('barba', (0, -3.2, -1.4), (0, -3.6, -7.0), 1.8, 0.3, 'cabelo_m', head)
    arms = []
    for k in (-1, 1):
        a = emp('braco%d' % k, (k*5.6, 0, 14.0), body, rot=(0, k*0.3, 0))
        seg('manga%d' % k, (0, 0, 0), (0, -0.6, -6.4), 1.6, 2.8, 'noite', a)
        sph('mao%d' % k, 1.0, (0, -0.9, -7.2), 'cabelo_m', a)
        arms.append((a, k))
    st = emp('cajado', (0, -1.0, -7.2), arms[1][0], rot=(math.radians(-6), -0.3, 0))
    seg('vara', (0, 0, -8.0), (0, 0, 10.0), 0.55, 0.45, 'madeira', st, n=8)
    sph('orbe', 1.6, (0, 0, 11.4), 'celeste', st)
    for kk in range(3):
        b = math.radians(kk*120); seg('garra%d' % kk, (0, 0, 9.6), (math.cos(b)*1.5, math.sin(b)*1.5, 12.0), 0.35, 0.15, 'prata', st, n=5)
    def f(t):
        tt = 0 if t is None else t
        lift(body, 0 if t is None else 0.7*math.sin(tt))
        rest(robe, dy=0 if t is None else 0.05*math.sin(tt*2))
        for a, k in arms: rest(a, dx=0 if t is None else 0.12*math.sin(tt + k))
    ANIM.append(f)
elif WHO == 'cavalo':    # a montaria do herói (24/12/2026): cavalo baio com sela, crina e rabo escuros
    ELEV, FRAME, MARGIN = 30, (40, 42), 2.4
    PL, CR, CS = '#9a6236', '#2e1c14', '#5a3a22'
    body = emp('corpo', (0, 0, 0), root)
    sph('tronco', 1, (0, 0.4, 9.4), PL, body, s=(2.5, 5.6, 2.6))
    sph('peito', 1, (0, -4.0, 9.8), PL, body, s=(2.3, 2.4, 2.7))
    sph('garupa', 1, (0, 4.4, 10.0), PL, body, s=(2.6, 2.6, 2.6))
    sph('barriga', 1, (0, 0.4, 8.2), '#c89060', body, s=(1.9, 4.4, 1.4))
    seg('pescoco', (0, -4.8, 10.8), (0, -7.0, 14.6), 1.9, 1.3, PL, body)
    head = emp('cabeca', (0, -7.6, 15.2), body)
    sph('cranio', 1, (0, -0.8, 0.1), PL, head, s=(1.2, 2.4, 1.3))
    sph('focinho', 1, (0, -2.9, -0.6), CS, head, s=(0.95, 1.2, 0.9))
    sph('mancha', 0.5, (0, -1.6, 1.05), '#f0e0c8', head, s=(0.7, 1.6, 0.4))
    olhos(head, -1.0, 0.5, 1.05, 0.35)
    for k in (-1, 1): cone('orelha%d' % k, 0.45, 0.05, 1.5, (k*0.6, 0.6, 1.2), PL, head, seg=6)
    for i in range(6):
        t = i/5; sph('crina%d' % i, 0.75 - 0.2*t, (0, -4.9 - 2.3*t, 12.2 + 3.6*t), CR, body, s=(0.7, 1.1, 1.2))
    sph('topete', 0.6, (0, 0.2, 1.4), CR, head, s=(0.8, 1.0, 0.8))
    tl = emp('rabo', (0, 6.8, 10.6), body, rot=(math.radians(-150), 0, 0))
    seg('rabo', (0, 0, 0), (0, 0, 5.4), 0.9, 0.5, CR, tl); sph('ponta_r', 0.6, (0, 0, 5.6), CR, tl)
    box('manta', (5.6, 5.4, 0.3), (0, 0.4, 11.9), '#8a2a2a', body, bevel=0.15)
    box('sela', (4.4, 4.4, 1.0), (0, 0.4, 12.3), 'couro', body, bevel=0.4)
    box('patilha', (2.6, 0.7, 1.1), (0, -1.6, 13.0), 'couro', body, bevel=0.3)
    for k in (-1, 1):
        seg('loro%d' % k, (k*2.3, 0.4, 12.0), (k*2.5, 0.4, 7.6), 0.15, 0.15, 'couro_esc', body, n=4)
        box('estribo%d' % k, (0.5, 1.0, 0.5), (k*2.5, 0.4, 7.4), 'ferro_esc', body, bevel=0.1)
    seg('redea', (0, -2.2, 12.8), (0, -8.6, 14.6), 0.12, 0.12, 'couro_esc', body, n=4)
    legs = []
    for nm, x, y, ph in (('fe', -1.3, -3.8, 0), ('fd', 1.3, -3.8, math.pi), ('te', -1.3, 4.4, math.pi), ('td', 1.3, 4.4, 0)):
        h = emp('perna'+nm, (x, y, 8.0), body)
        seg('coxa'+nm, (0, 0, 0), (0, 0.2, -4.0), 0.95, 0.6, PL, h)
        seg('canela'+nm, (0, 0.2, -4.0), (0, 0, -7.0), 0.55, 0.45, PL, h)
        sph('casco'+nm, 0.55, (0, -0.1, -7.5), CS, h, s=(1, 1.2, 0.8))
        legs.append((h, ph))
    andar(legs, 0.55, body, 0.45)
    ANIM.append(lambda t: rest(tl, dx=0 if t is None else 0.15*math.sin(t)))
else:
    raise SystemExit('monstro desconhecido: ' + WHO)

# ----- passes de ID (material + grupo + profundidade) e de luz
def mk_emit(i, g):
    m = bpy.data.materials.new('id%d_%d' % (i, g)); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    cc = nt.nodes.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = (i+1)/32.0; cc.inputs[1].default_value = (g+1)/64.0
    cd = nt.nodes.new('ShaderNodeCameraData'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.01
    nt.links.new(cd.outputs['View Z Depth'], mt.inputs[0]); nt.links.new(mt.outputs[0], cc.inputs[2])
    nt.links.new(cc.outputs[0], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
DF = bpy.data.materials.new('luz'); DF.use_nodes = True; nt = DF.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
EM = {}; meshes = [o for o in sc.objects if o.type == 'MESH']
assert len(MATS) < 32 and len(GRPS) < 64

W, H = FRAME[0] + 10, FRAME[1] + 8; E = math.radians(ELEV)  # folga para os quadros de ação (golpe e queda); os pés continuam a MARGIN da borda de baixo
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W; cam_d.sensor_fit = 'HORIZONTAL'; cam_d.clip_end = 1000
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
look = Vector((0, 0, (H/2 - MARGIN)/math.cos(E)))
cam.location = look + Vector((0, -math.cos(E), math.sin(E)))*150; cam.rotation_euler = (math.pi/2 - E, 0, 0)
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

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']; res = {}
tmp = '/tmp/_m_%s_' % WHO
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acoes import ACOES, aplica, bracos, ombros_de, bate, lados, caudas, repoe, atrasa, entre, rastro, SUBS
for fn in ANIM: fn(None)
OMB = ombros_de(sc); RS = root.scale[0]; TAILS = caudas(sc); BATE = bate(sc, OMB); LADO = lados(OMB, BATE)
root['E'] = E; root['MG'] = MARGIN
def quadro(t, ac, yaw):
    repoe(TAILS)
    for fn in ANIM: fn(t)
    atrasa(TAILS, ac, root); bracos(OMB, ac, LADO); aplica(root, yaw, ac, RS)
for di, dn in enumerate(DIRS):
    for f in (-1, 0, 1, 2, 3) + tuple(range(4, 4 + len(ACOES))):
        ac = ACOES[f-4] if f >= 4 else None
        t = None if f < 0 or ac else f/4*2*math.pi
        quadro(t, ac, math.radians(45*di))
        setp('id'); a = rr(tmp + 'id.exr'); setp('luz'); b = rr(tmp + 'luz.exr'); setp('nor'); N = rr(tmp + 'nor.exr')
        idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*32-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*64-1), -1)
        res['%s_%d' % (dn, f+1)] = np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100, N[..., 0], N[..., 1], N[..., 2]], -1).astype(np.float32)
        if ac == 'S' and BATE:  # o rastro (smear): o caminho do A1 até aqui, só do braço da arma
            vis = {o: o.hide_render for o in meshes}
            for o in meshes: o.hide_render = vis[o] or o not in BATE
            setp('id'); subs = []
            for u in SUBS:
                entre(u); quadro(None, '~', math.radians(45*di)); c = rr(tmp + 'sub.exr')
                subs.append((np.where(c[..., 3] > .5, np.rint(c[..., 0]*32-1), -1), c[..., 3], np.where(c[..., 3] > .5, np.rint(c[..., 1]*64-1), -1), c[..., 2]*100))
            for o in meshes: o.hide_render = vis[o]
            res['%s_%d' % (dn, f+1)] = rastro(res['%s_%d' % (dn, f+1)], subs, UP).astype(np.float32)
# borda: avisa se o desenho encosta na borda do quadro (precisa de quadro maior)
bd = [k for k, v in res.items() if (lambda m: m[0].any() or m[:, 0].any() or m[:, -1].any() or m[-1].any())(v[..., 2] > .5)]
if bd: print('AVISO borda', WHO, ' '.join(sorted(bd)))
np.savez_compressed(os.path.join(OUT, WHO + '.npz'), mats=np.array(MATS), **res)
print('OK', WHO, MATS, len(GRPS))
