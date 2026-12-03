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
if WHO == 'slime':        # Geleia: gota verde que pula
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

elif WHO == 'esqueleto':  # Esqueleto Guerreiro: escudo e espada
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
        sph('brilho%d' % k, 0.35, (k*1.0, -2.6, 0.3), 'olho_verm', head)
    box('nariz', (0.5, 0.4, 0.7), (0, -2.6, -0.8), 'olho', head, bevel=0)
    arms = {}
    for k in (-1, 1):
        sh_ = emp('ombro%d' % k, (k*3.0, 0, 6.0), tr, rot=(0, k*0.1, 0))
        seg('umero%d' % k, (0, 0, 0), (0, 0, -3.0), 0.45, 0.4, 'osso', sh_)
        seg('radio%d' % k, (0, 0, -3.0), (0, -1.2, -5.4), 0.4, 0.35, 'osso', sh_)
        sph('mao%d' % k, 0.6, (0, -1.3, -5.7), 'osso', sh_)
        legs.append((sh_, math.pi if k < 0 else 0)); arms[k] = sh_
    sw = emp('espada', (0, -1.4, -5.7), arms[1], rot=(math.radians(-60), 0, 0))
    box('lamina', (0.9, 0.35, 6.8), (0, 0, 4.2), 'aco', sw, bevel=0.1)
    box('guarda', (2.4, 0.6, 0.5), (0, 0, 0.7), 'ferro_esc', sw, bevel=0.1)
    seg('cabo', (0, 0, -0.6), (0, 0, 0.5), 0.3, 0.3, 'couro', sw)
    shd = emp('escudo', (-0.6, -1.6, -4.4), arms[-1], rot=(0, 0, math.radians(-20)))
    cone('escudo', 3.0, 3.0, 0.6, (0, 0, 0), 'madeira', shd, rot=(math.radians(90), 0, 0), seg=20)
    cone('aro', 3.2, 3.2, 0.7, (0, 0.05, 0), 'ferro_esc', shd, rot=(math.radians(90), 0, 0), seg=20, caps=False)
    sph('umbo', 1.0, (0, -0.4, 0), 'aco', shd, s=(1, 0.6, 1))
    andar(legs, 0.45, body, 0.3)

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

elif WHO == 'golem':      # Golem de Pedra: blocos e runas acesas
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

W, H = FRAME; E = math.radians(ELEV)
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

def setp(p):
    for o in meshes:
        k = (o['mat'], o['grp'])
        if k not in EM: EM[k] = mk_emit(*k)
        m = EM[k] if p == 'id' else DF
        if len(o.data.materials): o.data.materials[0] = m
        else: o.data.materials.append(m)
    bg.inputs['Strength'].default_value = 0 if p == 'id' else 1; sun.hide_render = p == 'id'
def rr(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path); a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
    bpy.data.images.remove(img); os.remove(path); return a

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']; res = {}
tmp = '/tmp/_m_%s_' % WHO
for di, dn in enumerate(DIRS):
    root.rotation_euler = (0, 0, math.radians(45*di))
    for f in (-1, 0, 1, 2, 3):
        t = None if f < 0 else f/4*2*math.pi
        for fn in ANIM: fn(t)
        setp('id'); a = rr(tmp + 'id.exr'); setp('luz'); b = rr(tmp + 'luz.exr')
        idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*32-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*64-1), -1)
        res['%s_%d' % (dn, f+1)] = np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100], -1).astype(np.float32)
# borda: avisa se o desenho encosta na borda do quadro (precisa de quadro maior)
for k, v in res.items():
    m = v[..., 2] > .5
    if m[0].any() or m[:, 0].any() or m[:, -1].any() or m[-1].any(): print('AVISO borda', WHO, k); break
np.savez_compressed(os.path.join(OUT, WHO + '.npz'), mats=np.array(MATS), **res)
print('OK', WHO, MATS, len(GRPS))
