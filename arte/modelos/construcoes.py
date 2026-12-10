# Ecos de Valdoria - construções e enfeites do mapa no Blender (etapa 3 da troca da arte).
# Uso (a partir de arte/):  python3 modelos/construcoes.py --who house0
# 1 unidade = 1 pixel do mundo. Uma direção só (frente para -Y), um quadro, sem animação.
import bpy, bmesh, math, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixelar import PAL as PALN
from mathutils import Vector, Euler, noise

WHO = sys.argv[sys.argv.index('--who')+1]
OUT = 'render'; os.makedirs(OUT, exist_ok=True)
UP = 8
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MATS, GRPS = [], []
REMAP = {}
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

def prisma(name, w, d, h, loc, mat, parent=None, cume=0.5):
    """telhado de quatro águas: base w x d, cumeeira na altura h com comprimento w*cume (frente = -Y)"""
    bm = bmesh.new(); r = w*cume/2
    vs = [bm.verts.new(p) for p in ((-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-r, 0, h), (r, 0, h))]
    for f in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)): bm.faces.new([vs[i] for i in f])
    bm.normal_update()
    return ob_bm(name, bm, mat, parent, loc, smooth=False)

def fileiras(nome, w, d, h, z0, mat, parent, n=5, y0=0, cume=0.5):
    """fileiras de telhas: sulcos na água da frente e nas laterais (dão a textura do telhado)"""
    for i in range(1, n):
        t = i/n; y = y0 - d/2*(1-t); z = z0 + h*t; ww = w*(1-t) + w*cume*t
        seg('%s%d' % (nome, i), (-ww/2, y - 0.25, z), (ww/2, y - 0.25, z), 0.32, 0.32, mat, parent, n=6)

def telhas(nome, w, d, h, mat, parent, n=6, cume=0.5, loc=(0, 0, 0), lab=0.55, passo=3.4, mat_e=None):
    mat_e = mat_e or mat + '_e'
    """telhado de quatro águas coberto de fiadas de telhas: cada fiada é uma faixa que dá a volta nas três águas visíveis,
    com a beirada de baixo saltada para fora (lab), e a água da frente é cortada em telhas desencontradas (passo)"""
    lx, ly, lz = loc; r = w*cume/2
    A, B = Vector((-w/2, -d/2, 0)), Vector((w/2, -d/2, 0)); C, D = Vector((r, 0, h)), Vector((-r, 0, h))
    Ab, Bb = Vector((-w/2, d/2, 0)), Vector((w/2, d/2, 0))
    faces = [(A, B, C, D), (Ab, A, D, D), (B, Bb, C, C)]
    lerp = lambda p, q, t: p + (q - p)*t
    for i in range(n):
        t0, t1 = i/n, (i + 1)/n + 0.02
        bm = bmesh.new()
        for (p0, p1, p2, p3) in faces:
            nrm = (p1 - p0).cross(p3 - p0) if (p3 - p0).length > 1e-6 else (p1 - p0).cross(p2 - p0)
            nrm.normalize()
            a0, b0, b1, a1 = lerp(p0, p3, t0), lerp(p1, p2, t0), lerp(p1, p2, t1), lerp(p0, p3, t1)
            a0o, b0o = a0 + nrm*lab, b0 + nrm*lab
            vs = [bm.verts.new(v) for v in (a0, b0, b0o, a0o, b1, a1)]
            if (b0 - a0).length > 1e-4: bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
            if (b0o - a0o).length > 1e-4 or (b1 - a1).length > 1e-4: bm.faces.new((vs[3], vs[2], vs[4], vs[5]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bm.normal_update()
        ob_bm('%s%d' % (nome, i), bm, mat, parent, loc, smooth=False)
        if i:   # risco escuro embaixo de cada fiada, nas três águas
            for (p0, p1, p2, p3) in faces:
                nrm = (p1 - p0).cross(p3 - p0) if (p3 - p0).length > 1e-6 else (p1 - p0).cross(p2 - p0)
                nrm.normalize(); a, b = lerp(p0, p3, t0) + nrm*0.2, lerp(p1, p2, t0) + nrm*0.2
                if (b - a).length > 0.5: seg('%s%d_r%d' % (nome, i, faces.index((p0, p1, p2, p3))), tuple(a + Vector(loc)), tuple(b + Vector(loc)), 0.34, 0.34, mat_e, parent, n=4)
        # cortes entre as telhas na água da frente
        nf = (B - A).cross(D - A).normalized(); tm = (t0 + t1)/2
        L0, R0 = lerp(A, D, t0), lerp(B, C, t0); L1, R1 = lerp(A, D, t1 - 0.02), lerp(B, C, t1 - 0.02)
        x = -w/2 + (passo/2 if i % 2 else 0) + passo
        while x < w/2 - 0.8:
            if L0.x + 0.6 < x < R0.x - 0.6 and L1.x + 0.6 < x < R1.x - 0.6:
                p0 = Vector((x, L0.y, L0.z)) + nf*(lab + 0.05); p1 = Vector((x, L1.y, L1.z)) + nf*0.12
                seg('%s%d_c%d' % (nome, i, int(x*2)), tuple(p0 + Vector(loc)), tuple(p1 + Vector(loc)), 0.24, 0.24, mat_e, parent, n=4)
            x += passo

def janela(nome, x, z, w, h, parent, mat='vidro', y=-0.2):
    box(nome, (w, 0.5, h), (x, y, z), mat, parent, bevel=0.05)
    box(nome+'m', (w+1.0, 0.6, h+1.0), (x, y + 0.15, z), 'madeira_esc', parent, bevel=0.05)
    box(nome+'c', (0.25, 0.7, h), (x, y - 0.1, z), 'madeira_esc', parent, bevel=0)
    box(nome+'h', (w, 0.7, 0.25), (x, y - 0.1, z), 'madeira_esc', parent, bevel=0)
    box(nome+'p', (w+1.4, 1.2, 0.5), (x, y - 0.4, z - h/2 - 0.5), 'madeira', parent, bevel=0.05)

def casa(telha, placa=None, Wd=28, D=16, Hw=16, Hr=12):
    b = emp('casa', (0, 0, 0), root)
    box('base', (Wd + 1, D + 1, 2.4), (0, D/2 + 0.5, 1.2), 'pedD', b, bevel=0)
    alvenaria('base_f', -Wd/2 - 0.5, Wd/2 + 0.5, 0, 2.4, 0, 3.6, 1.2, b, per=0)
    box('parede', (Wd, D, Hw - 2.2), (0, D/2, 2.2 + (Hw - 2.2)/2), 'reboco', b, bevel=0.15)
    for x in (-Wd/2 + 0.6, -Wd/6, Wd/6, Wd/2 - 0.6): box('viga%d' % x, (1.0, 0.6, Hw - 2.2), (x, -0.25, 2.2 + (Hw - 2.2)/2), 'madeira_esc', b, bevel=0.05)
    for z in (2.6, Hw - 0.5): box('travessa%d' % z, (Wd, 0.6, 0.9), (0, -0.25, z), 'madeira_esc', b, bevel=0.05)
    for k in (-1, 1): seg('diag%d' % k, (k*Wd/2.2, -0.3, 3.0), (k*Wd/5.2, -0.3, Hw - 1.0), 0.35, 0.35, 'madeira_esc', b, n=4)
    box('porta', (5.0, 0.6, 8.0), (0, -0.3, 2.4 + 4.0), 'madeira', b, bevel=0.1)
    box('portam', (6.2, 0.5, 8.8), (0, -0.15, 2.4 + 4.4), 'madeira_esc', b, bevel=0.05)
    for x in (-1.2, 1.2): box('tabua%d' % x, (0.2, 0.7, 7.4), (x, -0.4, 6.2), 'madeira_esc', b, bevel=0)
    sph('macaneta', 0.4, (1.6, -0.75, 6.2), 'ouro', b)
    box('degrau', (7.0, 2.0, 0.8), (0, -1.2, 0.4), 'pedra', b, bevel=0.2)
    for k in (-1, 1): janela('jan%d' % k, k*8.6, 9.2, 5.0, 5.0, b)
    for k in (-1, 1):
        box('vaso%d' % k, (5.4, 1.4, 1.2), (k*8.6, -0.9, 5.7), 'madeira', b, bevel=0.1)
        for j in range(3): sph('flor%d_%d' % (k, j), 0.6, (k*8.6 - 1.6 + j*1.6, -1.0, 6.6), 'vermelho' if j != 1 else 'amarelo', b)
    rf = emp('telhado', (0, D/2, Hw), b)
    prisma('telhado', Wd + 4, D + 5, Hr, (0, 0, 0), telha + '_e', rf, cume=0.45)
    telhas('fil', Wd + 4, D + 5, Hr, telha, rf, n=6, cume=0.45)
    chamine('chamine', Wd/2 - 5, 2.0, Hr - 6, 3.4, 8.4, rf)
    if placa:
        pl = emp('placa', (0, -2.4, Hw - 3.2), b)
        seg('suporte', (0, 1.8, 2.6), (0, 0, 2.6), 0.25, 0.25, 'ferro_esc', pl, n=4)
        box('tabua', (7.4, 0.6, 4.6), (0, 0, 0), placa[0], pl, bevel=0.15)
        box('molde', (8.2, 0.5, 5.4), (0, 0.2, 0), 'madeira_esc', pl, bevel=0.1)
        if placa[1] == 'estrela':
            for a in range(5):
                an = math.radians(90 + a*72); seg('raio%d' % a, (0, -0.45, 0), (math.cos(an)*1.8, -0.45, math.sin(an)*1.8), 0.55, 0.15, 'ouro', pl, n=4)
            sph('miolo', 0.7, (0, -0.5, 0), 'ouro', pl)
        else:   # bigorna
            box('big_t', (4.6, 0.5, 1.0), (0.2, -0.45, 0.8), 'aco', pl, bevel=0.1)
            cone('big_p', 1.0, 0.1, 1.6, (-2.6, -0.45, 0.8), 'aco', pl, rot=(0, math.pi/2, 0), seg=6)
            box('big_c', (1.6, 0.5, 1.4), (0.4, -0.45, -0.4), 'aco', pl, bevel=0.05)
            box('big_b', (3.4, 0.5, 0.7), (0.4, -0.45, -1.4), 'aco', pl, bevel=0.05)

def guilda(est=0):
    """est 0: Valdor (pedra, enxaimel, telhado roxo); est 1: Pinheiral (toras, tábuas, telhado verde-pinho)"""
    b = emp('guilda', (0, 0, 0), root); Wd, D = 52, 24
    TL = ('telha_roxo', 'telha_pinho', 'telha_noite', 'telha_az', 'telha_ard')[est]; RUS = est == 1; PD = ARC if est == 2 else ('pedGA', 'pedGB', 'pedGC', 'pedGA', 'pedGD')
    box('terreo', (Wd - 0.4, D - 1, 22), (0, D/2 + 0.5, 11), PD[4], b, bevel=0)
    if RUS: toras('terreo_f', -Wd/2, Wd/2, 0, 22, 1.7, b, r=1.4, d=D - 3)
    else: alvenaria('terreo_f', -Wd/2, Wd/2, 0, 22, 1.0, 6.5, 3.15, b, per=0, tons=PD)
    box('porta', (8.0, 0.8, 12.0), (0, -0.4, 6.0), 'madeira', b, bevel=0.1)
    sph('arco', 1, (0, -0.4, 12.0), 'madeira', b, s=(4.0, 0.4, 2.6), cut=lambda c: c.z < 0)
    for x in (-2, 0, 2): box('tab%d' % x, (0.25, 0.9, 13), (x, -0.5, 7.2), 'madeira_esc', b, bevel=0)
    sph('arco_p', 1, (0, -1.0, 12.0), 'madeira_esc' if RUS else PD[2], b, s=(5.6, 0.6, 3.9), cut=lambda c: c.z < 0)
    for k in (-1, 1):
        box('pilar%d' % k, (1.8, 1.6, 12.5), (k*4.8, -1.1, 6.2), 'madeira_esc' if RUS else PD[2], b, bevel=0.2)
        sph('argola%d' % k, 0.5, (k*1.6, -0.9, 6.0), 'ouro', b)
        box('estand%d' % k, (3.4, 0.5, 9), (k*9.0, -0.5, 13.5), 'roxo_g', b, bevel=0.1)
        cone('estand_p%d' % k, 1.7, 0.1, 2.2, (k*9.0, -0.5, 8.0), 'roxo_g', b, rot=(math.pi, 0, 0), seg=4)
        box('estand_o%d' % k, (3.8, 0.6, 0.6), (k*9.0, -0.6, 18.0), 'ouro', b, bevel=0.1)
        janela('jt%d' % k, k*19, 9.5, 5.0, 7.0, b, mat='janela_luz')
        box('degr%d' % k, (12, 2.5, 0.8), (0, -1.6, 0.4), PD[2], b, bevel=0.2)
    pl = emp('placa', (0, -1.3, 17.6), b)
    box('placa', (10, 0.6, 4.4), (0, 0, 0), 'madeira', pl, bevel=0.15)
    box('placa_m', (10.8, 0.5, 5.2), (0, 0.2, 0), 'madeira_esc', pl, bevel=0.1)
    for k in (-1, 1):
        seg('espada%d' % k, (k*-3.0, -0.4, -1.6), (k*3.0, -0.4, 1.8), 0.4, 0.25, 'aco', pl, n=4)
        seg('guarda%d' % k, (k*-2.4 - 1.0*k, -0.45, -0.4 + 0.2), (k*-2.4 + 1.0*k, -0.45, -1.6 - 0.4), 0.25, 0.25, 'ouro', pl, n=4)
    up = emp('andar', (0, 0, 22), b); D2 = D - 2  # térreo 22, andar 18
    box('beiral', (Wd + 2, D + 1, 1.2), (0, D/2, 0.4), 'madeira_esc', up, bevel=0.1)
    box('parede2', (Wd, D2, 18), (0, D/2, 9.6), 'madeira_cl' if RUS else 'caiado' if est == 3 else 'reboco', up, bevel=0.15)
    if RUS:
        for i, x in enumerate(range(-24, 25, 3)): box('ripa%d' % i, (0.3, 0.6, 18), (x, D/2 - D2/2 - 0.1, 9.6), 'madeira', up, bevel=0)
    for x in (-Wd/2 + 0.6, -Wd/2 + 13, -6.5, 6.5, Wd/2 - 13, Wd/2 - 0.6):
        box('viga%d' % x, (1.1, 0.6, 18), (x, D/2 - D2/2 - 0.2, 9.6), 'noite' if est == 2 else 'madeira_esc', up, bevel=0.05)
    for z in (1.2, 17.8): box('trav%d' % z, (Wd, 0.6, 1.0), (0, D/2 - D2/2 - 0.2, z), 'madeira_esc', up, bevel=0.05)
    for i, x in enumerate((-19.5, -10, 10, 19.5)):
        janela('j2_%d' % i, x, 8.6, 4.6, 6.0, up, mat='janela_luz', y=D/2 - D2/2 - 0.3)
        box('vaso2_%d' % i, (6, 1.4, 1.2), (x, D/2 - D2/2 - 1.0, 4.6), 'madeira', up, bevel=0.1)
        for j in range(3): sph('fl%d_%d' % (i, j), 0.6, (x - 1.8 + j*1.8, D/2 - D2/2 - 1.1, 5.5), 'vermelho' if (i + j) % 2 else 'amarelo', up)
    box('relogio', (5.4, 0.6, 5.4), (0, D/2 - D2/2 - 0.3, 9.0), 'madeira_esc', up, bevel=0.2)
    box('relogio_m', (4.4, 0.7, 4.4), (0, D/2 - D2/2 - 0.4, 9.0), 'janela_luz', up, bevel=0.2)
    rf = emp('telhado', (0, D/2, 40), b)
    prisma('telhado', Wd + 8, D + 8, 28, (0, 0, 0), TL + '_e', rf, cume=0.42)
    telhas('fil', Wd + 8, D + 8, 28, TL, rf, n=10, cume=0.42)
    for k in (-1, 1):   # águas-furtadas
        dm = emp('mansarda%d' % k, (k*15, -9.5, 5.0), rf)
        box('mans', (6, 5, 6), (0, 1.5, 0), 'reboco', dm, bevel=0.1)
        janela('mj%d' % k, 0, 0.2, 3.0, 3.6, dm, mat='janela_luz', y=-1.1)
        prisma('mans_t', 7.6, 6.6, 3.4, (0, 1.6, 3.0), TL + '_e', dm, cume=0.0)
        telhas('mans_tt', 7.6, 6.6, 3.4, TL, dm, n=2, cume=0.0, loc=(0, 1.6, 3.0), passo=2.6)
    tw = emp('torre', (0, 1.0, 23.0), rf)
    box('torre', (9, 8, 14), (0, 0.5, 7), 'madeira_esc' if RUS else PD[4], tw, bevel=0)
    if RUS: toras('torre_f', -4.5, 4.5, 0, 14, -3.2, tw, r=1.0, d=8)
    else: alvenaria('torre_f', -4.5, 4.5, 0, 14, -3.4, 3.0, 2.0, tw, per=0, esp=0.8, tons=PD)
    box('vao', (4.4, 0.6, 5.6), (0, -4.6, 8.4), 'void', tw, bevel=0.1)
    sph('sino', 1.6, (0, -3.4, 8.4), 'ouro', tw, s=(1, 1, 1.2), cut=lambda c: c.z < -1.0)
    prisma('torre_t', 11, 11, 9, (0, 0, 14), TL + '_e', tw, cume=0.0)
    telhas('torre_tt', 11, 11, 9, TL, tw, n=4, cume=0.0, loc=(0, 0, 14), passo=2.8)
    seg('mastro', (0, 0, 22), (0, 0, 29), 0.25, 0.25, 'ferro_esc', tw, n=4)
    box('bandeira', (5.0, 0.4, 3.0), (2.6, 0, 27.4), 'roxo_g', tw, bevel=0.05)
    sph('band_e', 0.6, (2.4, -0.3, 27.4), 'ouro', tw)
    chamine('chamine', Wd/2 - 4, 6.0, 7, 3.8, 10.4, rf)

PEDRAS = ('pedA', 'pedB', 'pedC', 'pedA', 'pedD')
def _h(*k):
    """sorteio fixo por posição (o mesmo bloco sai igual em toda peça, para o muro emendar de um tile ao outro)"""
    v = 0
    for i in k: v = (v*131 + int(round(i*2)) + 7) % 1000003
    return (v*2654435761 % 4294967296)/4294967296

def alvenaria(nome, x0, x1, z0, z1, y, bw, bh, parent, per=16, off=None, tons=PEDRAS, fundo=True, esp=1.2, gap=0.55, corta=None):
    """face de pedra bloco por bloco: fiadas desencontradas, juntas escuras entre os blocos, cada bloco com o seu tom e um
    pouco mais ou menos saliente (y = plano da face; os blocos saem para -Y)"""
    if fundo: box(nome + '_j', (x1 - x0, 2.0, z1 - z0), ((x0 + x1)/2, y + 1.0, (z0 + z1)/2), 'junta', parent, bevel=0)
    n = int(round((z1 - z0)/bh)); hh = (z1 - z0)/n
    for r in range(n):
        za = z0 + r*hh; o = (bw/2 if r % 2 else 0) if off is None else off[r % len(off)]
        x = x0 - ((x0 - o) % bw)
        while x < x1:
            a, b = max(x, x0) + gap/2, min(x + bw, x1) - gap/2
            if b - a > gap and not (corta and corta((a + b)/2, za + hh/2)):
                k = _h((x % per) if per else x, r, z0)
                box('%s%d_%d' % (nome, r, int(x*2)), (b - a, esp, hh - gap), ((a + b)/2, y - esp/2 + 0.2, za + hh/2),
                    tons[int(k*len(tons)) % len(tons)], parent, bevel=0.22)
            x += bw

def lajes(nome, x0, x1, y0, y1, z, bw, bd, parent, per=16, tons=('pedT',), gap=0.55, eixo='x'):
    """lajes vistas de cima (passarela do muro, alto da torre), também desencontradas"""
    box(nome + '_j', (x1 - x0, y1 - y0, 1.0), ((x0 + x1)/2, (y0 + y1)/2, z - 0.5), 'junta', parent, bevel=0)
    if eixo == 'x':
        n = max(1, int(round((y1 - y0)/bd))); dd = (y1 - y0)/n
        for r in range(n):
            ya = y0 + r*dd; x = x0 - ((x0 - (bw/2 if r % 2 else 0)) % bw)
            while x < x1:
                a, b = max(x, x0) + gap/2, min(x + bw, x1) - gap/2
                if b - a > gap: box('%s%d_%d' % (nome, r, int(x*2)), (b - a, dd - gap, 0.8), ((a + b)/2, ya + dd/2, z + 0.1),
                                    tons[int(_h((x % per) if per else x, r, 9)*len(tons)) % len(tons)], parent, bevel=0.18)
                x += bw
    else:
        n = max(1, int(round((x1 - x0)/bw))); ww = (x1 - x0)/n
        for c in range(n):
            xa = x0 + ww*c; y = y0 - ((y0 - (bd/2 if c % 2 else 0)) % bd)
            while y < y1:
                a, b = max(y, y0) + gap/2, min(y + bd, y1) - gap/2
                if b - a > gap: box('%s%d_%d' % (nome, c, int(y*2)), (ww - gap, b - a, 0.8), (xa + ww/2, (a + b)/2, z + 0.1),
                                    tons[int(_h(c, (y % per) if per else y, 9)*len(tons)) % len(tons)], parent, bevel=0.18)
                y += bd

def ameia(nome, x, y, w, d, z, h, parent, blocos=False):
    """ameia: pedra com a tampa mais clara por cima (com blocos, a frente é de dois blocos com junta no meio)"""
    box(nome, (w, d, h), (x, y, z + h/2), 'pedB' if blocos else 'pedT', parent, bevel=0.25)
    if blocos: alvenaria(nome + 'f', x - w/2, x + w/2, z, z + h, y - d/2, w/2 if w > 6 else w, h/2, parent, per=0,
                         off=(x - w/2, x - w/4), fundo=False, esp=0.6, tons=('pedA', 'pedC'))
    box(nome + 't', (w + 0.5, d + 0.5, 0.9), (x, y, z + h + 0.2), 'pedL', parent, bevel=0.2)

def chamine(nome, x, y, z, w, h, parent):
    """chaminé de tijolinhos com a boca mais larga em cima"""
    box(nome, (w, w, h), (x, y, z + h/2), 'pedD', parent, bevel=0)
    alvenaria(nome + 'f', x - w/2, x + w/2, z, z + h, y - w/2, w/2, 1.4, parent, per=0, esp=0.6)
    box(nome + 't', (w + 0.9, w + 0.9, 0.9), (x, y, z + h + 0.3), 'pedL', parent, bevel=0.15)
    box(nome + 'b', (w - 1.8, w - 1.8, 0.5), (x, y, z + h + 0.8), 'void', parent, bevel=0)

def toras(nome, x0, x1, z0, z1, y, parent, r=1.3, cantos=True, d=12):
    """parede de toras deitadas (frente em y), uma em cima da outra, com as pontas cruzadas saindo nos cantos"""
    n = max(1, int(round((z1 - z0)/(2*r*0.92)))); hh = (z1 - z0)/n
    box(nome + '_f', (x1 - x0, 1.0, z1 - z0), ((x0 + x1)/2, y + 0.4, (z0 + z1)/2), 'madeira_esc', parent, bevel=0)
    for i in range(n):
        z = z0 + hh*(i + 0.5)
        seg('%s%d' % (nome, i), (x0, y, z), (x1, y, z), r, r, 'tora1' if i % 2 else 'tora2', emp('%sg%d' % (nome, i), (0, 0, 0), parent), n=8)
        if cantos and i % 2 == 0:
            for k, xx in ((0, x0 - r*0.6), (1, x1 + r*0.6)):
                seg('%sp%d_%d' % (nome, i, k), (xx, y - r*1.4, z), (xx, y + d, z), r*1.05, r*1.05, 'tora2', parent, n=8)
                cone('%sc%d_%d' % (nome, i, k), r*0.8, r*0.8, 0.3, (xx, y - r*1.4 - 0.1, z), 'tora_c', parent, rot=(math.pi/2, 0, 0), seg=8)

def placa_de(placa, parent, y, z):
    pl = emp('placa', (0, y, z), parent)
    seg('suporte', (0, 1.8, 2.6), (0, 0, 2.6), 0.25, 0.25, 'ferro_esc', pl, n=4)
    box('tabua', (7.4, 0.6, 4.6), (0, 0, 0), placa[0], pl, bevel=0.15)
    box('molde', (8.2, 0.5, 5.4), (0, 0.2, 0), 'madeira_esc', pl, bevel=0.1)
    if placa[1] == 'estrela':
        for a in range(5):
            an = math.radians(90 + a*72); seg('raio%d' % a, (0, -0.45, 0), (math.cos(an)*1.8, -0.45, math.sin(an)*1.8), 0.55, 0.15, 'ouro', pl, n=4)
        sph('miolo', 0.7, (0, -0.5, 0), 'ouro', pl)
    else:
        box('big_t', (4.6, 0.5, 1.0), (0.2, -0.45, 0.8), 'aco', pl, bevel=0.1)
        cone('big_p', 1.0, 0.1, 1.6, (-2.6, -0.45, 0.8), 'aco', pl, rot=(0, math.pi/2, 0), seg=6)
        box('big_c', (1.6, 0.5, 1.4), (0.4, -0.45, -0.4), 'aco', pl, bevel=0.05)
        box('big_b', (3.4, 0.5, 0.7), (0.4, -0.45, -1.4), 'aco', pl, bevel=0.05)

def cabana(teto, placa=None, kaya=False, Wd=26, D=15, Hw=14, Hr=12):
    """cabana de toras de Pinheiral: paredes de toras, telhado alto em fiadas (palha, tábuas, ardósia ou musgo)"""
    b = emp('cabana', (0, 0, 0), root)
    box('base', (Wd + 2, D + 1, 1.2), (0, D/2 + 0.3, 0.6), 'pedD', b, bevel=0)
    alvenaria('base_f', -Wd/2 - 1, Wd/2 + 1, 0, 1.2, -0.2, 3.4, 1.2, b, per=0, esp=0.8)
    box('miolo', (Wd, D, Hw), (0, D/2 + 1.4, 1.2 + Hw/2), 'madeira_esc', b, bevel=0)
    toras('tora', -Wd/2, Wd/2, 1.2, 1.2 + Hw, 0.4, b, d=D)
    box('portam', (6.2, 1.4, 8.6), (0, -0.9, 1.2 + 4.3), 'madeira_esc', b, bevel=0.05)
    box('porta', (5.0, 1.4, 8.0), (0, -1.1, 1.2 + 4.0), 'madeira', b, bevel=0.1)
    for x in (-1.25, 0, 1.25): box('tabua%d' % int(x*4), (0.22, 0.4, 7.6), (x, -1.9, 5.2), 'madeira_esc', b, bevel=0)
    sph('macaneta', 0.4, (1.7, -2.0, 5.2), 'ouro', b)
    for k in (-1, 1): janela('jan%d' % k, k*8.2, 7.8, 4.2, 4.2, b, mat='janela_luz', y=-1.2)
    rf = emp('telhado', (0, D/2 + 0.6, 1.2 + Hw), b)
    m = teto
    prisma('telhado', Wd + 5, D + 6, Hr, (0, 0, 0), m + '_e', rf, cume=0.12)
    telhas('fil', Wd + 5, D + 6, Hr, m, rf, n=7, cume=0.12, passo=2.6)
    chamine('chamine', Wd/2 - 6, 1.0, Hr - 9, 3.2, 9.2, rf)
    if placa: placa_de(placa, b, -2.8, Hw - 1.2)
    if kaya:   # galhada sobre a porta e hera nas paredes, musgo e plantinhas no telhado
        g = emp('galhada', (0, -2.6, 11.4), b)
        sph('cranio', 0.9, (0, 0, 0), 'osso' if 'osso' in PALN else 'creme', g, s=(1, 0.7, 1.1))
        for k in (-1, 1):
            seg('gal%d' % k, (k*0.6, 0, 0.4), (k*3.4, 0, 2.2), 0.3, 0.2, 'creme', g, n=4)
            seg('gal%db' % k, (k*2.0, 0, 1.3), (k*2.2, 0, 3.0), 0.22, 0.15, 'creme', g, n=4)
            seg('gal%dc' % k, (k*3.0, 0, 1.9), (k*4.2, 0, 2.6), 0.2, 0.12, 'creme', g, n=4)
        import random; rnd = random.Random(7)
        for i in range(26):
            x = rnd.choice((-1, 1))*rnd.uniform(Wd/2 - 4.5, Wd/2 + 0.5); z = rnd.uniform(1.6, 1.2 + Hw - 2*(abs(x) < Wd/2 - 2))
            sph('hera%d' % i, rnd.uniform(0.7, 1.1), (x, -1.3, z), 'folha', b)
        for i in range(10):
            x = rnd.uniform(-Wd/2, Wd/2); t = rnd.uniform(0.1, 0.8)
            sph('tufo%d' % i, rnd.uniform(0.8, 1.3), (x*(1 - t*0.85), -(D + 6)/2*(1 - t) + D/2 + 0.6 - 0.2, 1.2 + Hw + Hr*t + 0.5), 'musgo', b)

def paliH():
    b = emp('pali', (0, 0, 0), root)
    for i, x in enumerate((-14, -10, -6, -2, 2, 6, 10, 14)):
        h = 15.5 + (0.8 if i % 2 else 0)
        seg('estaca%d' % i, (x, 1.8, 0), (x, 1.8, h - 2.2), 1.85, 1.85, 'tora1' if i % 2 else 'tora2', b, n=8)
        cone('ponta%d' % i, 1.85, 0.2, 2.6, (x, 1.8, h - 0.9), 'tora_c', b, seg=8)
    for z in (4.6, 11.4):
        seg('trave%d' % z, (-16, -0.3, z), (16, -0.3, z), 0.75, 0.75, 'madeira_esc', b, n=6)
        for x in (-14, -6, 2, 10): sph('cravo%d_%d' % (z, x), 0.35, (x + 2, -1.0, z), 'ferro_esc', b)

def paliV():
    """paliçada de lado: as estacas enfileiradas para o fundo; a gente vê as pontas uma atrás da outra"""
    b = emp('pali', (0, 0, 0), root)
    for i in range(10):
        y = -2.2 + i*4.4; h = 15.5 + (1.0 if i % 2 else 0)
        e = emp('est%d' % i, (0, 0, 0), b)
        seg('estaca%d' % i, (0, y, 0), (0, y, h - 3.4), 2.2, 2.2, 'tora1' if i % 2 else 'tora2', e, n=8)
        cone('ponta%d' % i, 2.2, 0.2, 4.0, (0, y, h - 1.4), 'tora_c' if i % 2 else 'madeira_cl', e, seg=8)
    for k in (-1, 1): seg('trave%d' % k, (k*2.5, -3, 8), (k*2.5, 42, 8), 0.7, 0.7, 'madeira_esc', b, n=6)

def torreM():
    b = emp('torreM', (0, 0, 0), root)
    for x in (-6.5, 6.5):
        for y in (0, 11): seg('poste%d_%d' % (x, y), (x, y, 0), (x*0.85, y, 22), 1.2, 1.1, 'tora2', b, n=8)
    for z0, z1 in ((2, 19), (19, 2)):
        seg('x%d' % z0, (-6.3, -0.8, z0), (6.3, -0.8, z1), 0.55, 0.55, 'madeira', b, n=4)
    seg('trav', (-7, -0.8, 10.5), (7, -0.8, 10.5), 0.6, 0.6, 'madeira_esc', b, n=4)
    box('piso', (17, 14, 1.4), (0, 5.5, 22.4), 'madeira_esc', b, bevel=0.1)
    cb = emp('cabine', (0, 0, 0), b)
    box('miolo', (14, 11, 8), (0, 6.5, 27.1), 'madeira_esc', cb, bevel=0)
    toras('tora', -7, 7, 23.1, 31.1, 0.6, cb, r=1.0, d=11)
    box('vao', (5, 0.6, 3.4), (0, -0.8, 27.6), 'void', cb, bevel=0.1)
    box('vao_m', (6, 0.6, 4.4), (0, -0.5, 27.6), 'madeira_esc', cb, bevel=0.05)
    rf = emp('telhado', (0, 6.0, 31.1), b)
    prisma('telhado', 19, 16, 9, (0, 0, 0), 'palha_e', rf, cume=0.0)
    telhas('fil', 19, 16, 9, 'palha', rf, n=4, cume=0.0, passo=2.6)
    seg('mastro', (1, 6, 38), (1, 6, 47), 0.3, 0.3, 'madeira_esc', b, n=4)
    box('bandeira', (6.4, 0.4, 4.0), (4.5, 6, 45.2), 'telha_pinho', b, bevel=0.05)
    sph('band_e', 0.8, (4.3, 5.6, 45.2), 'ouro', b)

def alvo():
    b = emp('alvo', (0, 0, 0), root)
    for k in (-1, 1): seg('perna%d' % k, (k*3.5, 1.5, 0), (k*1.6, 0.8, 11), 0.5, 0.45, 'madeira', b, n=4)
    seg('perna_t', (0, 4.5, 0), (0, 1.4, 10), 0.45, 0.4, 'madeira', b, n=4)
    cv = emp('disco', (0, -0.4, 9.2), b, rot=(math.radians(80), 0, 0))
    for i, (r, m) in enumerate(((5.2, 'palha'), (4.0, 'creme'), (2.9, 'vermelho'), (1.8, 'creme'), (0.9, 'vermelho'))):
        cone('anel%d' % i, r, r, 1.2 + i*0.18, (0, 0, i*0.18), m, cv, seg=20)
    for i, (x, z) in enumerate(((1.0, 10.2), (-1.6, 8.4))):
        seg('flecha%d' % i, (x, -1.0, z), (x + 3.4, -4.0, z + 0.6), 0.18, 0.18, 'madeira_cl', b, n=4)
        sph('pena%d' % i, 0.5, (x + 3.3, -3.9, z + 0.6), 'vermelho', b, s=(1.4, 1.4, 0.5))

def lenha():
    b = emp('lenha', (0, 0, 0), root)
    for r, n in ((0, 4), (1, 3), (2, 2)):
        for i in range(n):
            x = (i - (n - 1)/2)*3.1; z = 1.5 + r*2.6
            seg('tora%d_%d' % (r, i), (x, -1, z), (x, 7, z), 1.45, 1.45, 'tora1' if (r + i) % 2 else 'tora2', b, n=8)
            cone('corte%d_%d' % (r, i), 1.2, 1.2, 0.3, (x, -1.1, z), 'tora_c', b, rot=(math.pi/2, 0, 0), seg=8)
    for k in (-1, 1): seg('estaca%d' % k, (k*7, 0, 0), (k*7, 0, 7.5), 0.45, 0.45, 'madeira_esc', b, n=4)

def varal():
    b = emp('varal', (0, 0, 0), root)
    for k in (-1, 1): seg('poste%d' % k, (k*6, 1, 0), (k*6, 1, 16), 0.6, 0.55, 'madeira', b, n=6)
    seg('trave', (-6.6, 1, 15.2), (6.6, 1, 15.2), 0.5, 0.5, 'madeira_esc', b, n=4)
    for i, (x, w, h, m) in enumerate(((-3.0, 4.6, 8.0, 'couro'), (2.6, 4.2, 6.6, 'pele_pg' if 'pele_pg' in PALN else 'couro_esc'))):
        box('pele%d' % i, (w, 0.4, h), (x, 0.8, 15.2 - h/2), m, b, bevel=0.6)
        for j in (-1, 1): sph('prende%d_%d' % (i, j), 0.35, (x + j*w*0.35, 0.4, 15.0), 'madeira_cl', b)


def camada(name, r, h, loc, mat, parent, seg=12, ponta=0.9, rot=0):
    """um andar de galhos do pinheiro: cone com a barra de baixo recortada em pontas (os galhos caídos)"""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg*2, radius1=r, radius2=0.05, depth=h)
    zb = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        if abs(v.co.z - zb) < 1e-4 and v.co.xy.length > 0.1:
            a = math.atan2(v.co.y, v.co.x) + rot; i = int(round(a/(math.pi/seg)))
            if i % 2 == 0: v.co.z -= ponta; v.co.x *= 1.08; v.co.y *= 1.08
            else: v.co.x *= 0.86; v.co.y *= 0.86
    return ob_bm(name, bm, mat, parent, loc, smooth=True)

PINHO = {14: ('#1e4434', '#2e6448', '#5a9070'), 5: ('#1f4a30', '#2f6e44', '#5aa068'), 6: ('#224e34', '#347a4a', '#62a870'), 13: ('#244a36', '#3a7050', '#6aa070')}
def pinheiro(v, tema):
    """pinheiro de 3 ou 4 andares de galhos; cada andar é um grupo (ganha contorno por dentro, como no desenho antigo)"""
    b = emp('pinheiro', (0, 0, 0), root); cor = '#' + PINHO[tema][1][1:] + '*' if False else PINHO[tema][1]
    alt = (23, 25, 21, 24)[v]; n = (3, 4, 3, 4)[v]; rb = (8.4, 8.0, 8.8, 7.6)[v]; tr = (5.0, 4.6, 4.4, 5.2)[v]
    seg('tronco', (0, 0, 0), (0, 0, tr + 3), 1.4, 1.1, 'tronco', emp('tr', (0, 0, 0), b), n=8)
    z0 = tr + 1.4; H = alt - z0
    for i in range(n):
        t = i/n; r = rb*(1 - t*0.72); h = H/n*1.45
        z = z0 + H*t*0.95 + h/2
        cg = emp('c%d' % i, (0, 0, 0), b)
        camada('cam%d' % i, r, h, (0, 0, z), cor, cg, seg=6 + (n - i), ponta=1.6 - t*0.6, rot=i*0.7 + v)
        if tema == 14: camada('neve%d' % i, r*0.72, h*0.5, (0, 0, z + h*0.27), 'neve', cg, seg=6 + (n - i), ponta=0.9 - t*0.4, rot=i*0.7 + v + 0.3)
    cone('topo', 0.7, 0.05, 2.0, (0, 0, alt + 0.6), 'neve' if tema == 14 else cor, emp('tp', (0, 0, 0), b), seg=6)


GLIFOS = [[((-1, -1), (-1, 1)), ((-1, 1), (1, 0)), ((1, 0), (-1, -1))],
          [((0, -1), (0, 1)), ((-1, 0.4), (1, 0.4)), ((-1, -1), (1, -1))],
          [((-1, 1), (1, 1)), ((0, 1), (0, -1)), ((-1, -1), (1, -1)), ((-1, 0), (1, 0))],
          [((-1, -1), (0, 1)), ((0, 1), (1, -1)), ((-0.5, 0), (0.5, 0))],
          [((-1, 1), (-1, -1)), ((-1, 0), (1, 1)), ((-1, 0), (1, -1))]]
def glifo(nome, x, y, z, t, k, parent, mat='runa'):
    """runa acesa: traços finos na face (y), tamanho t"""
    g = emp(nome, (0, 0, 0), parent)
    for i, (a, b) in enumerate(GLIFOS[k % len(GLIFOS)]):
        seg('%s_%d' % (nome, i), (x + a[0]*t*0.6, y, z + a[1]*t), (x + b[0]*t*0.6, y, z + b[1]*t), 0.32, 0.32, mat, g, n=4)

def estrela(nome, loc, r, parent, mat='prata'):
    x, y, z = loc
    for a in range(4):
        an = math.radians(90*a); seg('%s%d' % (nome, a), (x, y, z), (x + math.cos(an)*r, y - 0.1, z + math.sin(an)*r), 0.55, 0.1, mat, parent, n=4)
    sph(nome + 'm', 0.5, (x, y - 0.2, z), mat, parent)

ARC = ('arcA', 'arcB', 'arcC', 'arcA', 'arcB')
def arcCasa(placa=None, v=0, Wd=26, D=15, Hw=15, Hr=11):
    """casa de estudioso de Arcádia: pedra clara em blocos, telhado azul-noite em fiadas, torrezinha redonda de ponta cônica com estrela"""
    b = emp('casa', (0, 0, 0), root)
    box('base', (Wd + 1.4, D + 1, 1.6), (0, D/2 + 0.6, 0.8), 'arcD', b, bevel=0)
    box('miolo', (Wd, D, Hw), (0, D/2 + 1.2, 1.6 + Hw/2), 'arcD', b, bevel=0)
    alvenaria('fc', -Wd/2, Wd/2, 1.6, 1.6 + Hw, 0.4, 4.4, 2.5, b, per=0, tons=ARC)
    alvenaria('base_f', -Wd/2 - 0.7, Wd/2 + 0.7, 0, 1.6, -0.3, 3.6, 1.6, b, per=0, tons=('arcD',), esp=0.8)
    box('portam', (6.0, 1.4, 9.0), (0, -0.7, 1.6 + 4.5), 'arcC', b, bevel=0.2)
    box('porta', (4.6, 1.4, 7.8), (0, -1.0, 1.6 + 3.9), 'telha_noite', b, bevel=0.1)
    sph('arcop', 1, (0, -0.95, 1.6 + 7.6), 'arcC', b, s=(3.0, 0.7, 1.8), cut=lambda c: c.z < 0)
    box('portaf', (0.25, 0.4, 7.4), (0, -1.8, 5.4), 'noite', b, bevel=0)
    for k in (-1, 1): sph('mac%d' % k, 0.35, (k*0.8, -1.9, 5.4), 'prata', b)
    for k in (-1, 1): janela('jan%d' % k, k*6.6 + (-1.2 if v % 2 == 0 else 1.2), 9.2, 3.8, 5.2, b, mat='vidro', y=-0.9)
    glifo('rp', 0, -1.6, 1.6 + 10.4, 1.0, v, b)
    rf = emp('telhado', (0, D/2 + 0.8, 1.6 + Hw), b)
    prisma('telhado', Wd + 4, D + 5, Hr, (0, 0, 0), 'telha_noite_e', rf, cume=0.4)
    telhas('fil', Wd + 4, D + 5, Hr, 'telha_noite', rf, n=6, cume=0.4)
    for k in (-1, 1): seg('beira%d' % k, (-(Wd + 4)/2*0 + k*0, 0, 0), (0, 0, 0), 0.01, 0.01, 'prata', rf, n=3) if False else None
    seg('beirada', (-(Wd + 4)/2, -(D + 5)/2 - 0.3, 0.1), ((Wd + 4)/2, -(D + 5)/2 - 0.3, 0.1), 0.45, 0.45, 'prata', rf, n=4)
    tw = emp('torrinha', (Wd/2 - 1.0 if v % 2 == 0 else -Wd/2 + 1.0, -1.6, 1.6), b)
    cone('torre_c', 3.4, 3.4, Hw + Hr*0.9, (0, 0, (Hw + Hr*0.9)/2), 'arcC', tw, seg=14)
    for z in range(3, int(Hw + Hr*0.9), 3): cone('anel%d' % z, 3.45, 3.45, 0.3, (0, 0, z), 'arcD', tw, seg=14)
    box('jt', (1.4, 0.6, 2.8), (0, -3.6, Hw + 2.5), 'vidro', tw, bevel=0.1)
    cone('torre_t', 4.4, 0.1, 9.5, (0, 0, Hw + Hr*0.9 + 4.75), 'telha_noite', tw, seg=14)
    seg('torre_p', (0, 0, Hw + Hr*0.9 + 9.3), (0, 0, Hw + Hr*0.9 + 12), 0.25, 0.25, 'prata', tw, n=4)
    estrela('torre_e', (0, -0.3, Hw + Hr*0.9 + 12.6), 1.3, tw)
    if placa: placa_de(placa, b, -2.9, Hw - 3.5)

def paredeRuna():
    """parede de runas das praças de Arcádia: degraus, três lousas fundas com runas acesas em moldura de prata, pilastras com
    pináculo e cristal, frontão em arco com a estrela de Astrael, e velas de chama azul no degrau"""
    b = emp('parede', (0, 0, 0), root)
    box('degrau1', (32, 8.6, 1.4), (0, 3.4, 0.7), 'arcD', b, bevel=0.2)
    lajes('dg', -16, 16, -0.9, 7.7, 1.4, 5.33, 4.3, b, per=0, tons=('arcC', 'arcB'))
    box('degrau2', (29, 6.6, 1.4), (0, 3.6, 2.1), 'arcC', b, bevel=0.2)
    box('miolo', (26, 5, 13), (0, 4.0, 9.3), 'arcD', b, bevel=0)
    alvenaria('fc', -13, 13, 2.8, 15.8, 1.5, 4.33, 2.6, b, per=0, tons=ARC)
    box('cimalha', (27.4, 6.2, 1.2), (0, 3.8, 16.3), 'arcC', b, bevel=0.2)
    ft = emp('frontao', (0, 0, 0), b)
    for i in range(14):
        t = math.pi*(i + 0.5)/14; x = math.cos(t)*7.2; z = 16.8 + math.sin(t)*5.6
        box('fr%d' % i, (1.9, 4.4, 2.0), (x, 3.6, z), 'arcA' if i % 2 else 'arcB', ft, bevel=0.15, rot=(0, math.pi/2 - t, 0))
    box('fr_m', (12, 3.6, 4.6), (0, 4.0, 18.6), 'arcD', ft, bevel=0)
    sph('selo', 1, (0, 1.4, 19.2), 'arcA', ft, s=(3.2, 0.8, 3.2))
    estrela('astrael', (0, 0.4, 19.2), 2.0, ft, 'prata')
    for i, x in enumerate((-8.2, 0, 8.2)):
        lz = emp('lz%d' % i, (0, 0, 0), b)
        box('moldura%d' % i, (6.4, 1.0, 9.0), (x, 0.9, 9.4), 'prata', lz, bevel=0.2)
        box('lousa%d' % i, (5.6, 1.0, 8.2), (x, 0.6, 9.4), 'telha_noite', lz, bevel=0.1)
        glifo('g%d' % i, x, 0.0, 9.6, 2.9, i + 1, lz)
        sph('gema%d' % i, 0.5, (x, 0.2, 14.4), 'runa', lz)
    for k in (-1, 1):
        pl = emp('pilastra%d' % k, (0, 0, 0), b)
        box('pil%d' % k, (4.2, 5.4, 16.6), (k*14.6, 3.8, 9.9), 'arcA', pl, bevel=0.25)
        alvenaria('pf%d' % k, k*14.6 - 2.1, k*14.6 + 2.1, 2.8, 17.6, 1.0, 4.2, 3.0, pl, per=0, tons=('arcA', 'arcB'), fundo=False, esp=0.6)
        box('capitel%d' % k, (5.2, 6.2, 1.2), (k*14.6, 3.8, 18.6), 'arcC', pl, bevel=0.2)
        cone('pinaculo%d' % k, 2.4, 0.3, 4.6, (k*14.6, 3.8, 21.5), 'telha_noite', pl, seg=4, rot=(0, 0, math.pi/4))
        sph('cristal%d' % k, 1, (k*14.6, 3.0, 25.4), 'cristal', b, s=(0.9, 0.9, 1.5))
        for j, dx in enumerate((-1.6, 1.2)):
            v = emp('vela%d_%d' % (k, j), (k*(11.4 + dx*0.5) + dx, -0.6, 2.8), b)
            seg('cera', (0, 0, 0), (0, 0, 1.8 + j*0.8), 0.55, 0.55, 'creme', v, n=6)
            sph('chama', 0.45, (0, 0, 2.4 + j*0.8), 'runa', v, s=(1, 1, 1.6))

def pedraRuna():
    b = emp('pedra', (0, 0, 0), root)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x*7, v.co.y*4, (v.co.z + 0.5)*17))
        if v.co.z > 10: v.co.x *= 0.8
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.6, segments=3, affect='EDGES')
    ob_bm('pedra', bm, 'pedGA', b, (0, 1, 0))
    sph('topo', 1, (0, 1, 15.6), 'pedGA', b, s=(2.8, 2.0, 2.6))
    glifo('g', 0, -1.2, 9.0, 2.6, 4, b)
    for i, x in enumerate((-3.4, 2.6, 3.6)): sph('musgo%d' % i, 0.9, (x, -1.0, 0.8 + i*0.4), 'musgo', b, s=(1.2, 0.8, 0.6))

def torreMagos():
    """a Torre dos Magos: cone de pedra clara em fiadas, faixa em espiral com runas, janelinhas, ameias, chapéu azul-noite com estrela,
    porta em arco ao sul, estandartes, braseiros azuis e o cristal flutuando no topo"""
    b = emp('torreMagos', (0, 0, 0), root)
    box('base', (74, 30, 4), (0, 14, 2), 'arcD', b, bevel=0.4)
    alvenaria('base_f', -37, 37, 0, 4, -1.0, 6, 2, b, per=0, tons=ARC)
    for i in range(3): box('degrau%d' % i, (24 - i*3, 3.0, 1.3), (0, -2.8 + i*1.0, 0.65 + i*1.3), 'arcC', b, bevel=0.2)
    R0, R1, Ht = 24, 10, 118
    tw = emp('fuste', (0, 14, 4), b)
    fi = 26
    for i in range(fi):
        z0 = Ht*i/fi; z1 = Ht*(i + 1)/fi; r0 = R0 + (R1 - R0)*i/fi; r1 = R0 + (R1 - R0)*(i + 1)/fi
        cone('fi%d' % i, r0, r1, z1 - z0 - 0.35, (0, 0, (z0 + z1)/2), ARC[i % 3], emp('f%d' % i, (0, 0, 0), tw), seg=40)
        nb = 10 if i < fi*0.6 else 7
        for k in range(nb):   # juntas entre as pedras da fiada (só na frente, que é o que aparece)
            an = math.pi*(1.08 + 0.84*(k + 0.5*(i % 2))/nb)
            rm = (r0 + r1)/2 + 0.05
            box('jv%d_%d' % (i, k), (0.45, 0.5, z1 - z0 - 0.3), (math.cos(an)*rm, math.sin(an)*rm, (z0 + z1)/2), 'junta', tw, bevel=0, rot=(0, 0, an + math.pi/2))
    # faixa em espiral com runas
    for j in range(150):
        t = j/150; a = -math.pi*0.15 + t*math.pi*5.2; z = 8 + t*(Ht - 22); r = R0 + (R1 - R0)*z/Ht + 0.6
        p0 = (math.cos(a)*r, math.sin(a)*r, z); t2 = (j + 1)/150; a2 = -math.pi*0.15 + t2*math.pi*5.2; z2 = 8 + t2*(Ht - 22); r2 = R0 + (R1 - R0)*z2/Ht + 0.6
        if j == 0: eg = emp('espg', (0, 0, 0), tw)
        seg('esp%d' % j, p0, (math.cos(a2)*r2, math.sin(a2)*r2, z2), 0.9, 0.9, 'arcD', eg, n=4)
        if j % 9 == 4 and math.sin(a) < -0.2: sph('rn%d' % j, 0.8, (math.cos(a)*(r + 0.5), math.sin(a)*(r + 0.5), z + 0.2), 'runa', tw)
    for i, z in enumerate((30, 52, 74, 92)):
        r = R0 + (R1 - R0)*z/Ht; x = (-8, 7, -5, 4)[i]; y = -math.sqrt(max(1, r*r - x*x))
        box('jan%d' % i, (3.2, 1.0, 5.4), (x, y - 0.2, z), 'vidro', tw, bevel=0.2)
        box('janm%d' % i, (4.4, 0.8, 6.6), (x, y + 0.1, z), 'arcD', tw, bevel=0.2)
    zc = 58; rc = R0 + (R1 - R0)*zc/Ht
    cone('cinta', rc + 2.2, rc + 1.4, 3.0, (0, 0, zc), 'arcC', emp('cg', (0, 0, 0), tw), seg=40)
    # topo: ameias e chapéu
    box('coroa_b', (1, 1, 1), (0, 0, Ht), 'arcD', tw, bevel=0) if False else cone('coroa', R1 + 2.4, R1 + 2.4, 3.0, (0, 0, Ht + 1.5), 'arcC', emp('cr', (0, 0, 0), tw), seg=40)
    am = emp('am', (0, 0, 0), tw)
    for k in range(12):
        a = k*math.pi*2/12
        box('ameia%d' % k, (3.4, 2.4, 3.2), (math.cos(a)*(R1 + 1.4), math.sin(a)*(R1 + 1.4), Ht + 4.6), 'arcA', am, bevel=0.2, rot=(0, 0, a + math.pi/2))
    ch = emp('chapeu', (0, 0, 0), tw)
    cone('chapeu', R1 + 3.6, 0.3, 26, (0, 0, Ht + 6 + 13), 'telha_noite', ch, seg=32)
    for k in range(5): cone('chf%d' % k, (R1 + 3.6)*(1 - k*0.18) + 0.2, (R1 + 3.6)*(1 - k*0.18) + 0.2, 0.5, (0, 0, Ht + 6 + k*26*0.18), 'telha_noite_e', ch, seg=32)
    cone('chb', R1 + 3.9, R1 + 3.9, 0.9, (0, 0, Ht + 6.2), 'prata', ch, seg=32)
    seg('ponta', (0, 0, Ht + 31), (0, 0, Ht + 34), 0.4, 0.2, 'prata', ch, n=4)
    estrela('ch_e', (0, -R1*0.45, Ht + 14), 2.0, ch)
    cr = emp('cristal', (0, 0, Ht + 40), tw)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=3.4, radius2=0, depth=5)
    ob_bm('cr_t', bm, 'cristal', cr, (0, 0, 2.5), smooth=False)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=3.4, radius2=0, depth=4)
    ob_bm('cr_b', bm, 'cristal', cr, (0, 0, -2.0), rot=(math.pi, 0, 0), smooth=False)
    # porta em arco, runa em cima, estandartes e braseiros
    pt = emp('porta', (0, 14 - R0 + 1.4, 4), b)
    box('portam', (13, 2.6, 16), (0, -0.6, 8), 'arcC', pt, bevel=0.3)
    sph('arcom', 1, (0, -0.6, 16), 'arcC', pt, s=(6.5, 1.3, 4.4), cut=lambda c: c.z < 0)
    box('porta', (9.4, 2.6, 13), (0, -1.0, 6.5), 'telha_noite', pt, bevel=0.15)
    sph('arcop', 1, (0, -1.0, 13), 'telha_noite', pt, s=(4.7, 1.3, 3.3), cut=lambda c: c.z < 0)
    seg('portaf', (0, -2.4, 0.3), (0, -2.4, 15.6), 0.25, 0.25, 'noite', pt, n=4)
    for k in (-1, 1): sph('mac%d' % k, 0.45, (k*1.4, -2.5, 7), 'prata', pt)
    glifo('rp', 0, -2.2, 20.6, 1.4, 0, pt)
    for k in (-1, 1):
        e = emp('est%d' % k, (k*12.5, -3.2, 4), pt)
        seg('haste', (-2.6, 0, 19), (2.6, 0, 19), 0.3, 0.3, 'prata', e, n=4)
        box('pano', (5.0, 0.5, 13), (0, 0, 12.4), 'telha_noite', e, bevel=0.1)
        cone('pano_p', 2.5, 0.05, 2.6, (0, 0, 4.6), 'telha_noite', e, rot=(math.pi, 0, 0), seg=4)
        estrela('pe', (0, -0.5, 14.5), 1.4, e)
        bz = emp('bras%d' % k, (k*21, 14 - R0 - 2, 4), b)
        seg('pe', (0, 0, 0), (0, 0, 4.4), 0.7, 0.5, 'ferro_esc', bz, n=6)
        cone('taca', 1.3, 2.4, 2.2, (0, 0, 5.4), 'ferro_esc', bz, seg=10)
        sph('chama', 1, (0, 0, 7.6), 'runa', bz, s=(1.7, 1.7, 2.4))


AREN = ('arenA', 'arenB', 'arenC', 'arenA', 'arenB')
GRANITO = {'pedA': 'pedGA', 'pedB': 'pedGB', 'pedC': 'pedGC', 'pedD': 'pedGD', 'pedE': 'pedGD', 'pedT': 'neve', 'pedL': 'neve'}
DESERTO = {'pedA': 'arenA', 'pedB': 'arenB', 'pedC': 'arenC', 'pedD': 'arenD', 'pedE': 'arenE', 'pedT': 'arenT', 'pedL': 'arenL'}

def casaBarro(v=0, placa=None, Wd=26, D=16, Hw=17):
    """casa de barro de Sahrem: paredes rebocadas de teto reto, parapeito, vigas de madeira saindo da parede, porta em arco"""
    b = emp('casa', (0, 0, 0), root); m = ('barro', 'cal', 'barro', 'barro')[v]
    box('base', (Wd + 1.2, D + 1, 1.4), (0, D/2 + 0.4, 0.7), 'arenD', b, bevel=0)
    alvenaria('base_f', -Wd/2 - 0.6, Wd/2 + 0.6, 0, 1.4, -0.2, 3.4, 1.4, b, per=0, tons=AREN, esp=0.8)
    box('parede', (Wd, D, Hw), (0, D/2 + 0.6, 1.4 + Hw/2), m, b, bevel=0.35)
    import random; rnd = random.Random(v + 5)
    for i in range(7):   # remendos de reboco
        box('rem%d' % i, (rnd.uniform(1.6, 3.4), 0.3, rnd.uniform(1.0, 2.0)), (rnd.uniform(-Wd/2 + 2, Wd/2 - 2), -0.45, rnd.uniform(3, Hw - 1)),
            'arenT' if m == 'barro' else 'arenL', emp('r%d' % i, (0, 0, 0), b) if False else b, bevel=0.2)
    pp = emp('parapeito', (0, 0, 0), b)
    box('parap', (Wd + 0.8, D + 0.8, 2.0), (0, D/2 + 0.6, 1.4 + Hw + 1.0), m, pp, bevel=0.3)
    box('teto', (Wd - 1.4, D - 1.4, 0.4), (0, D/2 + 0.6, 1.4 + Hw + 1.9), 'arenD', pp, bevel=0)
    for k in (-1, 1): box('merlao%d' % k, (2.4, 1.2, 1.4), (k*(Wd/2 - 1.2), -0.2, 1.4 + Hw + 2.6), m, pp, bevel=0.3)
    for i, x in enumerate(range(-int(Wd/2) + 3, int(Wd/2) - 1, 4)):   # vigas
        seg('viga%d' % i, (x, 0.6, Hw - 1.2), (x, -1.6, Hw - 1.2), 0.5, 0.5, 'madeira', b, n=6)
    pt = emp('porta', (0, -0.4, 1.4), b)
    box('portam', (6.6, 0.8, 8.8), (0, 0, 4.4), 'arenD', pt, bevel=0.2)
    sph('arcom', 1, (0, 0, 8.6), 'arenD', pt, s=(3.3, 0.4, 2.2), cut=lambda c: c.z < 0)
    box('porta', (5.0, 0.9, 7.6), (0, -0.2, 3.8), 'madeira', pt, bevel=0.1)
    sph('arcop', 1, (0, -0.2, 7.5), 'madeira', pt, s=(2.5, 0.45, 1.6), cut=lambda c: c.z < 0)
    for x in (-1.2, 1.2): box('tab%d' % x, (0.22, 0.5, 8.6), (x, -0.5, 4.6), 'madeira_esc', pt, bevel=0)
    for k in (-1, 1):
        box('jan%d' % k, (3.0, 0.5, 3.2), (k*7.6, -0.4, 10.6), 'void', b, bevel=0.1)
        box('janm%d' % k, (4.0, 0.6, 0.6), (k*7.6, -0.6, 8.8), 'madeira', b, bevel=0.1)
        for j in (-0.7, 0.7): box('grade%d_%d' % (k, int(j*10)), (0.25, 0.6, 3.2), (k*7.6 + j, -0.55, 10.6), 'madeira_esc', b, bevel=0)
    if v == 2:   # cúpula branca no terraço
        sph('cupula', 1, (Wd/2 - 7, D/2 + 3, 1.4 + Hw + 2.0), 'cal', emp('cp', (0, 0, 0), b), s=(4.6, 4.6, 4.2), cut=lambda c: c.z < 0)
    if v == 1:   # toldo
        tl = emp('toldo', (-7.6, -1.6, 13.2), b)
        for i in range(5): box('t%d' % i, (1.0, 3.2, 0.4), (-2 + i, -0.6, -0.8), 'vermelho' if i % 2 else 'cal', tl, bevel=0, rot=(math.radians(-25), 0, 0))
    if placa: placa_de(placa, b, -2.4, Hw - 3.6)

def tenda(cor):
    b = emp('tenda', (0, 0, 0), root)
    for x in (-12, 12):
        for y in (-1, 8): seg('poste%d_%d' % (x, y), (x, y, 0), (x, y, 14 - (y > 0)*0), 0.55, 0.5, 'madeira', b, n=6)
    tl = emp('toldo', (0, 0, 0), b)
    for i in range(8):
        x = -12 + i*3 + 1.5
        bm = bmesh.new()
        for v in bmesh.ops.create_cube(bm, size=1)['verts']: v.co = Vector((v.co.x*3.0, v.co.y*11, v.co.z*0.5))
        ob = ob_bm('lista%d' % i, bm, cor if i % 2 else 'cal', tl, (x, 3.4, 14.4), rot=(math.radians(16), 0, 0), smooth=False)
        cone('franja%d' % i, 1.4, 0.05, 1.6, (x, -2.2, 12.2), cor if i % 2 else 'cal', tl, rot=(math.pi, 0, 0), seg=3)
    box('balcao', (25, 7, 6), (0, 3.5, 3), 'madeira', b, bevel=0.2)
    for x in range(-11, 12, 3): box('tabb%d' % x, (0.25, 0.4, 5.6), (x, -0.1, 3), 'madeira_esc', b, bevel=0)
    box('tapete', (25.6, 7.2, 0.4), (0, 3.4, 6.2), 'vermelho', b, bevel=0.1)
    for i, (x, m) in enumerate(((-9, 'fogo'), (-4.5, 'amarelo'), (0, 'vermelho'), (4.5, 'folha'), (9, 'barro'))):
        sph('monte%d' % i, 1, (x, 3.2, 6.6), m if m in PALN else 'amarelo', b, s=(2.0, 2.0, 1.6), cut=lambda c: c.z < 0)
    for i, x in enumerate((-10.5, 10.5)): cone('pote%d' % i, 1.6, 1.0, 3.2, (x, -1.6, 1.6), 'barro', b, seg=10)

def obelisco():
    b = emp('obelisco', (0, 0, 0), root)
    box('base', (9, 9, 2.4), (0, 4, 1.2), 'arenD', b, bevel=0.2)
    bm = bmesh.new()
    for v in bmesh.ops.create_cube(bm, size=1)['verts']:
        t = v.co.z + 0.5; k = 1 - t*0.35; v.co = Vector((v.co.x*6.4*k, v.co.y*6.4*k, t*28))
    ob_bm('fuste', bm, 'arenC', emp('f', (0, 0, 0), b), (0, 4, 2.4), smooth=False)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=2.9, radius2=0, depth=4)
    ob_bm('ponta', bm, 'ouro', emp('p', (0, 0, 0), b), (0, 4, 32.4), rot=(0, 0, math.pi/4), smooth=False)
    for i, z in enumerate((8, 13, 18, 23)): glifo('g%d' % i, 0, 4 - 3.2*(1 - (z - 2.4)/28*0.35) - 0.1, z, 1.1 - i*0.1, i + 1, b, mat='arenE')

def palmeira(v=0):
    b = emp('palmeira', (0, 0, 0), root); s_ = -1 if v else 1
    pts = [(s_*0.4*t*t*6, 0, t*22) for t in [i/8 for i in range(9)]]
    for i in range(8):
        seg('tronco%d' % i, pts[i], pts[i + 1], 1.3 - i*0.06, 1.25 - i*0.06, 'tronco' if i % 2 else 'madeira', emp('tr%d' % i, (0, 0, 0), b), n=8)
    tx, _, tz = pts[-1]
    for k in range(7):
        a = k*math.pi*2/7 + 0.3; f = emp('folha%d' % k, (tx, 0, tz), b)
        for j in range(6):
            t0, t1 = j/6, (j + 1)/6; L = 11
            p0 = (math.cos(a)*L*t0, math.sin(a)*L*t0*0.7, 1.5 - (t0**2)*6); p1 = (math.cos(a)*L*t1, math.sin(a)*L*t1*0.7, 1.5 - (t1**2)*6)
            seg('f%d' % j, p0, p1, 1.4*(1 - t0*0.7), 1.4*(1 - t1*0.7), 'folha', f, n=4)
    for k in range(3): sph('coco%d' % k, 0.9, (tx + math.cos(k*2.1)*1.1, math.sin(k*2.1)*1.1 - 0.5, tz - 0.6), 'madeira', b)

def cacto(v):
    b = emp('cacto', (0, 0, 0), root)
    if v == 1:
        def galho(n, a, z0, h, r, par):
            seg(n, (a, 0, z0), (a, 0, z0 + h), r, r*0.95, '#4a8a3a', par, n=10); sph(n + 't', r*0.95, (a, 0, z0 + h), '#4a8a3a', par)
        galho('tr', 0, 0, 20, 2.6, emp('c0', (0, 0, 0), b))
        for k, (z, h) in ((-1, (6, 7)), (1, (10, 6))):
            e = emp('br%d' % k, (0, 0, 0), b)
            seg('bh%d' % k, (0, 0, z), (k*5, 0, z), 1.6, 1.6, '#4a8a3a', e, n=8); galho('bv%d' % k, k*5, z, h, 1.6, e)
        for i in range(10): sph('esp%d' % i, 0.25, (math.cos(i)*2.6, -2.4, 3 + i*1.7), 'creme', b)
        sph('flor', 0.9, (0, -0.4, 21.6), 'vermelho', b)
    elif v == 3:
        sph('corpo', 1, (0, 0, 4.2), '#4a8a3a', emp('c', (0, 0, 0), b), s=(5, 5, 4.4))
        for i in range(8):
            a = i*math.pi/4; seg('gomo%d' % i, (math.cos(a)*4.7, math.sin(a)*4.7, 1.2), (math.cos(a)*3.0, math.sin(a)*3.0, 8.0), 0.35, 0.35, '#2e6a2a', b, n=4)
        for k in range(3): sph('flor%d' % k, 0.9, (k - 1, -0.4, 8.6 + (k == 1)*0.4), '#e05a8a', b)
    else:   # arbusto seco
        import random; rnd = random.Random(3)
        for i in range(16):
            a = rnd.uniform(0, math.pi*2); h = rnd.uniform(4, 7)
            seg('g%d' % i, (0, 0, 0.3), (math.cos(a)*rnd.uniform(6, 10), math.sin(a)*rnd.uniform(3, 6), h*1.6), 0.5, 0.2, 'madeira' if i % 2 else 'tronco', b, n=4)
        sph('miolo', 1, (0, 0, 3), 'madeira_esc', b, s=(6, 4, 3.6))

def colunaT():
    b = emp('coluna', (0, 0, 0), root)
    box('base', (9, 9, 2), (0, 2, 1), 'arenD', b, bevel=0.2)
    box('fuste', (7, 7, 26), (0, 2, 15), 'arenC', emp('f', (0, 0, 0), b), bevel=0.3)
    box('capitel', (9.4, 9.4, 2.4), (0, 2, 29.2), 'arenT', emp('c', (0, 0, 0), b), bevel=0.25)
    for i, z in enumerate((6, 10.5, 15, 19.5, 24)): glifo('g%d' % i, -1.2 + (i % 2)*2.4, -1.6, z, 1.2, i, b, mat='turq')

def piramide():
    """a grande pirâmide: degraus de blocos de arenito, a porta escura com a laje caída e o selo partido, ponta dourada"""
    b = emp('piramide', (0, 0, 0), root)
    N, W0, D0, hh = 11, 172, 70, 8.6
    for i in range(N):
        w = W0*(1 - i/N); d = D0*(1 - i/N); z = i*hh
        e = emp('deg%d' % i, (0, 0, 0), b)
        box('miolo%d' % i, (w - 1, d - 1, hh), (0, D0/2, z + hh/2), 'arenD', e, bevel=0)
        alvenaria('fc%d' % i, -w/2, w/2, z, z + hh, D0/2 - d/2, 9, hh/2, e, per=0, tons=AREN, esp=0.9)
        box('topo%d' % i, (w - 0.4, d - 0.4, 0.5), (0, D0/2, z + hh + 0.1), 'arenT', e, bevel=0)
    cone('ponta', 8, 0.2, 10, (0, D0/2, N*hh + 5), 'ouro', emp('pt', (0, 0, 0), b), seg=4, rot=(0, 0, math.pi/4))
    # porta (na frente, nos 4 degraus de baixo)
    pt = emp('porta', (0, -0.5, 0), b)
    box('moldura', (30, 3, 34), (0, 2, 17), 'arenE', pt, bevel=0.3)
    box('lintel', (34, 4, 4), (0, 1.6, 35.5), 'arenT', pt, bevel=0.3)
    box('vao', (24, 3, 30), (0, 1.0, 15), 'void', pt, bevel=0.1)
    box('laje', (20, 4, 5), (8, -6, 2.5), 'arenC', pt, bevel=0.4, rot=(0, math.radians(8), math.radians(-12)))
    for k in (-1, 1): box('selo%d' % k, (4, 1, 4), (k*13, 0.2, 31), 'ouro', pt, bevel=0.3, rot=(0, k*0.3, 0))

def guildaDeserto():
    """Guilda de Sahrem: térreo de arenito, andar de cal com treliças, teto reto com parapeito, cúpula branca e minarete com a bandeira roxa"""
    b = emp('guilda', (0, 0, 0), root); Wd, D = 52, 24
    box('terreo', (Wd - 0.4, D - 1, 22), (0, D/2 + 0.5, 11), 'arenD', b, bevel=0)
    alvenaria('terreo_f', -Wd/2, Wd/2, 0, 22, 1.0, 6.5, 3.15, b, per=0, tons=AREN)
    pt = emp('porta', (0, 0, 0), b)
    box('portam', (11, 2.4, 15), (0, -0.6, 7.5), 'arenE', pt, bevel=0.2)
    sph('arcom', 1, (0, -0.6, 15), 'arenE', pt, s=(5.5, 1.2, 4), cut=lambda c: c.z < 0)
    box('porta', (8, 2.4, 12), (0, -0.9, 6), 'madeira', pt, bevel=0.1)
    sph('arcop', 1, (0, -0.9, 12), 'madeira', pt, s=(4, 1.2, 3), cut=lambda c: c.z < 0)
    for x in (-2, 0, 2): box('tab%d' % x, (0.25, 0.4, 13), (x, -2.2, 6.6), 'madeira_esc', pt, bevel=0)
    for k in (-1, 1):
        sph('argola%d' % k, 0.5, (k*1.4, -2.3, 6.0), 'ouro', pt)
        box('estand%d' % k, (3.4, 0.5, 9), (k*9.0, -0.5, 13.5), 'roxo_g', b, bevel=0.1)
        cone('estand_p%d' % k, 1.7, 0.1, 2.2, (k*9.0, -0.5, 8.0), 'roxo_g', b, rot=(math.pi, 0, 0), seg=4)
        box('estand_o%d' % k, (3.8, 0.6, 0.6), (k*9.0, -0.6, 18.0), 'ouro', b, bevel=0.1)
        tr = emp('trel%d' % k, (k*19, -0.4, 10), b)
        box('trel', (5.6, 0.5, 8), (0, 0, 0), 'janela_luz', tr, bevel=0.1)
        box('trelm', (6.8, 0.6, 9.2), (0, 0.2, 0), 'arenE', tr, bevel=0.1)
        for j in (-1.4, 0, 1.4): box('tv%d' % int(j*10), (0.3, 0.6, 8), (j, -0.2, 0), 'madeira_esc', tr, bevel=0)
        for j in (-2, 0, 2): box('th%d' % j, (5.6, 0.6, 0.3), (0, -0.2, j), 'madeira_esc', tr, bevel=0)
    pl = emp('placa', (0, -1.6, 17.6), b)
    box('placa', (10, 0.6, 4.4), (0, 0, 0), 'madeira', pl, bevel=0.15)
    for k in (-1, 1): seg('espada%d' % k, (k*-3.0, -0.4, -1.6), (k*3.0, -0.4, 1.8), 0.4, 0.25, 'aco', pl, n=4)
    up = emp('andar', (0, 0, 22), b); D2 = D - 2
    box('parede2', (Wd - 1, D2, 16), (0, D/2, 8), 'cal', up, bevel=0.3)
    box('friso', (Wd + 0.4, D2 + 0.6, 1.2), (0, D/2, 0.4), 'turq', up, bevel=0.1)
    for i in range(13): box('ft%d' % i, (1.4, 0.4, 0.8), (-24 + i*4, D/2 - D2/2 - 0.4, 0.5), 'ouro', up, bevel=0.1)
    for i, x in enumerate((-19, -10, 10, 19)):
        tr = emp('t2_%d' % i, (x, D/2 - D2/2 - 0.3, 8.4), up)
        box('t', (4.4, 0.5, 7), (0, 0, 0), 'janela_luz', tr, bevel=0.1)
        sph('ta', 1, (0, 0, 3.5), 'janela_luz', tr, s=(2.2, 0.25, 1.6), cut=lambda c: c.z < 0)
        box('tm', (5.4, 0.6, 7.8), (0, 0.2, 0), 'arenD', tr, bevel=0.1)
        for j in (-1, 0, 1): box('tv%d' % j, (0.3, 0.6, 7), (j*1.1, -0.2, 0), 'madeira_esc', tr, bevel=0)
    box('relogio', (4.8, 0.6, 4.8), (0, D/2 - D2/2 - 0.3, 9.0), 'turq', up, bevel=0.2)
    pp = emp('parap', (0, 0, 38), b)
    box('parap', (Wd + 0.6, D2 + 0.6, 2.4), (0, D/2, 1.2), 'cal', pp, bevel=0.3)
    for i in range(14): box('am%d' % i, (2.2, 1.0, 1.4), (-24 + i*3.7, D/2 - D2/2 - 0.2, 3.0), 'cal', pp, bevel=0.2)
    cp = emp('cupula', (-5, D/2 + 1, 38), b)
    cone('tamb', 10, 10, 4, (0, 0, 2), 'cal', cp, seg=28)
    sph('cupula', 1, (0, 0, 4), 'cal', emp('cpd', (0, 0, 0), cp), s=(10.4, 10.4, 17), cut=lambda c: c.z < 0)
    seg('haste', (0, 0, 20.6), (0, 0, 24), 0.4, 0.3, 'ouro', cp, n=4); sph('bola', 0.9, (0, 0, 24.4), 'ouro', cp)
    mn = emp('minarete', (17, D/2 - 4, 22), b)
    cone('fuste', 4.2, 3.6, 38, (0, 0, 19), 'cal', mn, seg=16)
    cone('anel', 5.0, 5.0, 1.4, (0, 0, 24), 'turq', mn, seg=16)
    cone('balc', 5.4, 4.2, 1.6, (0, 0, 38.6), 'cal', mn, seg=16)
    box('jm', (1.6, 0.6, 3.6), (0, -3.9, 30), 'void', mn, bevel=0.1)
    box('jm2', (1.6, 0.6, 3.0), (0, -3.6, 41.6), 'void', mn, bevel=0.1)
    cone('lanterna', 3.2, 3.2, 5.0, (0, 0, 42), 'cal', mn, seg=16)
    sph('topo', 1, (0, 0, 44.5), 'turq', mn, s=(3.4, 3.4, 5), cut=lambda c: c.z < 0)
    seg('mastro', (0, 0, 49), (0, 0, 55), 0.25, 0.25, 'ferro_esc', mn, n=4)
    box('bandeira', (4.6, 0.4, 2.8), (2.4, 0, 53.6), 'roxo_g', mn, bevel=0.05)


def torre(arc=False, band=None):
    b = emp('torre', (0, 0, 0), root)
    box('miolo', (15, 13, 31), (0, 7, 15.5), 'pedD', b, bevel=0)
    box('base', (17.4, 1.6, 2.4), (0, -0.4, 1.2), 'pedE', b, bevel=0.25)
    alvenaria('fc', -8, 8, 2.4, 29.6, 0, 5.33, 3.4, b, per=0)
    box('fresta_m', (3.4, 1.4, 6.4), (0, -1.0, 18.5), 'pedL', b, bevel=0.25)
    box('fresta', (1.4, 1.0, 4.6), (0, -1.6, 18.5), 'void', b, bevel=0.05)
    box('fresta_a', (4.4, 1.6, 1.2), (0, -1.1, 22.3), 'pedL', b, bevel=0.2)
    for i, x in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        box('misula%d' % i, (1.8, 2.2, 2.2), (x, -0.9, 30.6), 'pedD', b, bevel=0.2)
    box('coroa', (20, 16.5, 3.4), (0, 6.8, 33.4), 'pedE', b, bevel=0)
    alvenaria('cr', -10, 10, 31.7, 35.1, -1.6, 4.0, 3.4, b, per=0, fundo=False, esp=0.9,
              tons=('pedA', 'pedC'))
    box('alto', (19, 15.6, 0.6), (0, 6.6, 35.0), 'pedD', b, bevel=0)
    for x in (-7.6, 0, 7.6):
        ameia('ameia%d' % x, x, 0.2, 4.6, 3.2, 35.1, 3.6, emp('am%d' % x, (0, 0, 0), b))
        ameia('ameiat%d' % x, x, 13.2, 4.6, 3.2, 35.1, 3.6, b)
    seg('mastro', (3, 8, 36), (3, 8, 49), 0.3, 0.3, 'madeira_esc', b, n=4)
    box('bandeira', (7, 0.4, 4.4), (6.8, 8, 46.6), band or ('telha_noite' if arc else 'vermelho'), b, bevel=0.05)
    if arc: estrela('band_e', (6.8, 7.6, 46.6), 1.4, b, 'prata')
    else: sph('band_e', 0.9, (6.6, 7.6, 46.6), 'ouro', b)
    if arc:
        for i, x in enumerate((-4.5, 0, 4.5)): glifo('rt%d' % i, x, -1.3, 6.5, 1.6, i, b)

def muro(vert=False, arc=False):
    b = emp('muro', (0, 0, 0), root)
    if not vert:
        L = 26
        box('miolo', (L, 8, 14.0), (0, 4.6, 7.0), 'pedD', b, bevel=0)
        box('base', (L, 1.4, 1.6), (0, -0.3, 0.8), 'pedE', b, bevel=0)
        alvenaria('fc', -L/2, L/2, 1.6, 14.4, 0, 8, 3.2, b, off=(0, 4, 2, 6))
        box('cimalha', (L, 1.6, 1.0), (0, -0.2, 14.8), 'pedL', b, bevel=0.2)
        lajes('passa', -L/2, L/2, 0.4, 9.0, 14.8, 8, 4.3, b, tons=('pedD',))
        if arc: box('runa_p', (6.4, 1.0, 5.0), (0, -1.0, 7.8), 'arcD', b, bevel=0.2); glifo('rm', 0, -1.7, 7.8, 1.9, 2, b)
        for x in (-16, 0, 16): ameia('ameia%d' % x, x, 1.0, 10.0, 2.8, 15.2, 4.6, emp('am%d' % x, (0, 0, 0), b), blocos=True)
    else:
        L = 40.5; y0 = -2   # 40 de fundo = 17 px na tela: a passarela cobre o tile inteiro e esconde a face do tile de cima
        box('miolo', (9.4, L, 12.4), (0, y0 + L/2, 6.2), 'pedD', b, bevel=0)
        alvenaria('fc', -5, 5, 1.6, 12.6, y0, 5, 2.75, b, per=0, off=(0, 2.5))
        box('base', (10.4, 1.4, 1.6), (0, y0 - 0.3, 0.8), 'pedE', b, bevel=0)
        passarelaV(b, y0, L)

def passarelaV(b, y0, L, ameias=True):
    """alto do muro visto de lado: lajes no meio e ameias dos dois lados, num passo que divide o tile (40,5) para emendar sem costura"""
    lajes('passa', -3.2, 3.2, y0 + 0.4, y0 + L, 13.0, 3.2, 40.5/4, b, eixo='y', per=0)
    for k in (-1, 1):
        box('beira%d' % k, (1.8, L, 1.0), (k*4.1, y0 + L/2, 13.3), 'pedT', b, bevel=0)
        if not ameias: continue
        j = 0; yy = y0 + 3.4
        while yy < y0 + L - 2:
            ameia('am%d_%d' % (k, j), k*4.1, yy, 2.0, 5.6, 13.6, 3.0, emp('amg%d_%d' % (k, j), (0, 0, 0), b))
            yy += 40.5/3; j += 1

def arcoV(n, sty):
    """passarela por cima de um portão do muro do lado: o alto do muro seguindo por cima da estrada (pedra, arenito ou tábuas)"""
    b = emp('arcoV', (0, 0, 0), root); y0 = -2; L = (n*16 + 10 - 16)/math.sin(math.radians(25))
    if sty == 'madeira':
        box('vigas', (10, L, 3.0), (0, y0 + L/2, 10.5), 'madeira_esc', b, bevel=0)
        for i in range(int(L/3.0)):
            box('tabua%d' % i, (9.4, 2.6, 0.8), (0, y0 + 1.6 + i*3.0, 12.3), 'madeira' if i % 3 else 'madeira_cl', b, bevel=0.15)
        for k in (-1, 1):
            seg('corrimao%d' % k, (k*4.6, y0, 15.4), (k*4.6, y0 + L, 15.4), 0.8, 0.8, 'tora2', b, n=8)
            yy = y0 + 2; j = 0
            while yy < y0 + L:
                seg('poste%d_%d' % (k, j), (k*4.6, yy, 12), (k*4.6, yy, 16.6), 0.75, 0.75, 'tora1', b, n=6); yy += 40.5/3; j += 1
        box('frente', (10.4, 1.2, 4.0), (0, y0 - 0.2, 10.5), 'tora2', b, bevel=0.1)
        for k in (-1, 1): seg('pilar%d' % k, (k*3.6, y0 + 0.4, 0), (k*3.6, y0 + 0.4, 9), 1.3, 1.3, 'tora1', b, n=8)
        return
    box('miolo', (9.4, L, 12.4), (0, y0 + L/2, 6.2), 'pedD', b, bevel=0)
    alvenaria('fc', -5, 5, 1.6, 12.6, y0, 5, 2.75, b, per=0, off=(0, 2.5))
    box('base', (10.4, 1.4, 1.6), (0, y0 - 0.3, 0.8), 'pedE', b, bevel=0)
    passarelaV(b, y0, L)

def arcoH(n, sty):
    """arco de frente sobre um portão, de torre a torre: pilares, aduelas em volta do vão, pedra de fecho com o símbolo da cidade,
    ameias em cima (pedra, runa de Arcádia, arenito com a moeda de Fenna) ou pórtico de toras com a placa de pinheiro (madeira)"""
    b = emp('arcoH', (0, 0, 0), root); Wd = n*16 + 8; hw = Wd/2
    if sty == 'madeira':
        for k in (-1, 1):
            seg('poste%d' % k, (k*(hw - 3), 1.5, 0), (k*(hw - 3), 1.5, 34), 2.2, 2.0, 'tora2', emp('pg%d' % k, (0, 0, 0), b), n=8)
            seg('mao%d' % k, (k*(hw - 4), 0.2, 24), (k*(hw - 11), 0.2, 30.5), 0.7, 0.7, 'madeira_esc', b, n=6)
        for z, r, m in ((31.5, 1.9, 'tora1'), (36, 2.1, 'tora2')):
            seg('lintel%d' % z, (-hw - 1, 1.0, z), (hw + 1, 1.0, z), r, r, m, emp('lg%d' % z, (0, 0, 0), b), n=8)
            for k in (-1, 1): cone('ponta%d_%d' % (z, k), r*0.8, r*0.8, 0.3, (k*(hw + 1.1), 1.0, z), 'tora_c', b, rot=(0, math.pi/2, 0), seg=8)
        pl = emp('placa', (0, -1.2, 22.5), b)
        for k in (-1, 1): seg('corda%d' % k, (k*4, 0, 3.4), (k*4, 0, 8.4), 0.2, 0.2, 'ferro_esc', pl, n=4)
        box('tabua', (12.4, 0.8, 7.2), (0, 0, 0), 'madeira_cl', pl, bevel=0.2); box('molde', (13.4, 0.6, 8.2), (0, 0.4, 0), 'madeira_esc', pl, bevel=0.1)
        for i, (r, z) in enumerate(((2.6, -1.2), (2.0, 0.6), (1.3, 2.2))):
            cone('pinho%d' % i, r, 0.2, 2.6, (0, -0.6, z), 'folha', pl, rot=(0, 0, 0), seg=3)
        box('tronco', (0.8, 0.4, 1.4), (0, -0.6, -2.4), 'madeira_esc', pl, bevel=0)
        return
    D = 8.0; zs = 11.0; span = Wd - 12; ra = span/2; rise = min(16.0, ra*0.72); zw = 36.0
    zt = lambda x: zs + rise*math.sqrt(max(0.0, 1 - (x/ra)**2))
    dentro = lambda x, z: abs(x) < ra - 0.2 and z < zt(x) + 0.4
    for k in (-1, 1):
        box('pilar%d' % k, (6, D, zw), (k*(hw - 3), D/2, zw/2), 'pedD', b, bevel=0)
        box('soco%d' % k, (7, 1.4, 2.0), (k*(hw - 3), -0.3, 1.0), 'pedE', b, bevel=0.2)
    x = -ra
    while x < ra:
        z0 = zt(x + 0.5); box('timpano%d' % int((x + ra)*2), (1.02, D, zw - z0), (x + 0.5, D/2, (zw + z0)/2), 'pedD', b, bevel=0); x += 1
    for k in (-1, 1): alvenaria('fp%d' % k, min(k*hw, k*ra), max(k*hw, k*ra), 0, zw, 0, 3.0, 3.6, b, per=0, fundo=False, off=(0, 1.5))
    alvenaria('fc', -ra, ra, zs, zw, 0, 6, 3.6, b, per=0, fundo=False, corta=dentro, off=(0, 3, 1.5, 4.5))
    m = 11 if n == 3 else 13
    pts = [(math.cos(math.pi*i/m)*ra, zs + math.sin(math.pi*i/m)*rise) for i in range(m + 1)]
    for i in range(m):
        (xa, za), (xb, zb) = pts[i], pts[i + 1]; tl = math.hypot(xb - xa, zb - za); th = math.atan2(zb - za, xb - xa)
        nx, nz = -(zb - za)/tl, (xb - xa)/tl      # normal para fora do vão (lado de cima)
        if nz < 0: nx, nz = -nx, -nz
        if (xa + xb)/2*nx < 0 and abs(nx) > 0.2: nx, nz = -nx, -nz
        box('aduela%d' % i, (tl - 0.5, 1.8, 3.4), ((xa + xb)/2 + nx*1.7, -0.6, (za + zb)/2 + nz*1.7), 'pedL' if i % 2 else 'pedT',
            emp('ad%d' % i, (0, 0, 0), b), bevel=0.2, rot=(0, -th, 0))
    fe = emp('fecho', (0, -1.4, zs + rise + 2.0), b)
    box('fecho', (4.6, 2.0, 5.4), (0, 0, 0), 'pedL', fe, bevel=0.25)
    if sty == 'arcana':
        box('lousa', (3.4, 0.6, 4.0), (0, -1.0, 0), 'arcD', fe, bevel=0.1); glifo('rf', 0, -1.4, 0, 1.4, 3, fe)
        estrela('est', (0, -1.6, 8.5), 1.4, fe, 'prata')
    elif sty == 'granito':
        box('big_t', (3.4, 0.6, 0.8), (0.2, -1.1, 0.6), 'aco', fe, bevel=0.1); box('big_c', (1.2, 0.6, 1.0), (0.3, -1.1, -0.3), 'aco', fe, bevel=0.05)
        box('big_b', (2.4, 0.6, 0.6), (0.3, -1.1, -1.1), 'aco', fe, bevel=0.05); sph('brasa', 0.5, (0, -1.5, 1.9), 'fogo', fe)
    elif sty == 'arenito':
        cone('moeda', 1.9, 1.9, 0.6, (0, -1.2, 0.2), 'ouro', fe, rot=(math.pi/2, 0, 0), seg=14); sph('moeda_c', 0.6, (0, -1.6, 0.2), 'amarelo', fe)
    else:
        bz = emp('brasao', (0, -1.2, 0), fe)
        box('escudo', (2.8, 0.6, 2.4), (0, 0, 0.5), 'vermelho', bz, bevel=0.15); cone('escudo_p', 1.4, 0.2, 1.6, (0, 0, -1.2), 'vermelho', bz, rot=(math.pi, 0, 0), seg=4)
        sph('sol', 0.75, (0, -0.4, 0.4), 'ouro', bz)
    box('cimalha', (Wd, 1.8, 1.2), (0, -0.3, zw + 0.3), 'pedL', b, bevel=0.2)
    lajes('passa', -hw, hw, 0.6, D, zw + 0.6, 6, 3.7, b, tons=('pedD',))
    xs = [-hw + 3 + i*(Wd - 6)/max(1, round((Wd - 6)/8)) for i in range(int(round((Wd - 6)/8)) + 1)]
    for i, xx in enumerate(xs): ameia('ameia%d' % i, xx, 1.2, 4.6, 2.8, zw + 0.9, 4.0, emp('am%d' % i, (0, 0, 0), b), blocos=True)
    if sty == 'arcana':
        for k in (-1, 1): box('lr%d' % k, (3.6, 0.8, 5.0), (k*(hw - 3), -0.4, 22), 'arcD', b, bevel=0.15); glifo('rl%d' % k, k*(hw - 3), -0.9, 22, 1.6, 1 + k, b)

def duas_aguas(nome, S, L, h, mat, parent, loc=(0, 0, 0), n=5, passo=3.0, lab=0.55, oitao='caiado', beira='madeira_esc'):
    """telhado de duas águas com a cumeeira para o fundo (Y) e o oitão de frente: fiadas de telhas nas duas águas, cortes desencontrados,
    o triângulo da frente (oitão) e as tábuas da beirada"""
    lx, ly, lz = loc; O = Vector(loc); mat_e = mat + '_e'
    lerp = lambda p, q, t: p + (q - p)*t
    for k in (-1, 1):
        E0, E1 = Vector((k*S/2, -L/2, 0)), Vector((k*S/2, L/2, 0)); R0, R1 = Vector((0, -L/2, h)), Vector((0, L/2, h))
        nrm = (E1 - E0).cross(R0 - E0).normalized()
        if nrm.z < 0: nrm = -nrm
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in (E0 - nrm*0.6, E1 - nrm*0.6, R1 - nrm*0.6, R0 - nrm*0.6)]; bm.faces.new(vs); bm.normal_update()
        ob_bm('%s_base%d' % (nome, k), bm, mat_e, parent, loc, smooth=False)
        for i in range(n):
            t0, t1 = i/n, (i + 1)/n + 0.03
            a0, b0, b1, a1 = lerp(E0, R0, t0), lerp(E1, R1, t0), lerp(E1, R1, t1), lerp(E0, R0, t1)
            bm = bmesh.new(); q = [bm.verts.new(v) for v in (a0 + nrm*lab, b0 + nrm*lab, b1, a1)]; bm.faces.new(q)
            q2 = [bm.verts.new(v) for v in (a0, b0, b0 + nrm*lab, a0 + nrm*lab)]; bm.faces.new(q2)
            bm.normal_update(); ob_bm('%s%d_%d' % (nome, k, i), bm, mat, parent, loc, smooth=False)
            y = -L/2 + (passo/2 if i % 2 else 0) + passo
            while y < L/2 - 0.6:
                pa = lerp(a0, a1, 0) + Vector((0, y + L/2, 0)) + nrm*(lab + 0.05); pb = lerp(a0, a1, 0.92) + Vector((0, y + L/2, 0)) + nrm*0.15
                seg('%s%d_%d_c%d' % (nome, k, i, int(y*2)), tuple(pa + O), tuple(pb + O), 0.22, 0.22, mat_e, parent, n=4); y += passo
        seg('%s_beira%d' % (nome, k), tuple(E0 + O + Vector((0, -0.4, 0.3))), tuple(R0 + O + Vector((0, -0.4, 0.5))), 0.5, 0.5, beira, parent, n=4)
    bm = bmesh.new(); t = [bm.verts.new(v) for v in ((-S/2 + 1.0, -L/2 + 0.8, 0), (S/2 - 1.0, -L/2 + 0.8, 0), (0, -L/2 + 0.8, h - 1.0))]
    bm.faces.new(t); bm.normal_update(); ob_bm('%s_oitao' % nome, bm, oitao, parent, loc, smooth=False)
    seg('%s_cume' % nome, (lx, ly - L/2 - 0.2, lz + h + 0.3), (lx, ly + L/2, lz + h + 0.3), 0.6, 0.6, mat_e, parent, n=6)

def casaPorto(telha, porta='listra', placa=None, Wd=24, D=15, Hw=16, Hr=11):
    """casa do Porto de Maresia: socalco de pedra cinza, paredes caiadas, janelas com venezianas azuis, telhado azul com trapeira acesa"""
    b = emp('casa', (0, 0, 0), root)
    box('base', (Wd + 1, D + 1, 5.0), (0, D/2 + 0.5, 2.5), 'pedGD', b, bevel=0)
    alvenaria('base_f', -Wd/2 - 0.5, Wd/2 + 0.5, 0, 5.0, 0, 4.4, 1.67, b, per=0, tons=('pedGA', 'pedGB', 'pedGC', 'pedGA', 'pedGD'))
    box('parede', (Wd, D, Hw - 5), (0, D/2, 5 + (Hw - 5)/2), 'caiado', b, bevel=0.15)
    box('cinta', (Wd + 0.6, D + 0.6, 0.8), (0, D/2, 5.2), 'pedGC', b, bevel=0.1)
    for k in (-1, 1): box('cunhal%d' % k, (1.4, 0.8, Hw - 5), (k*(Wd/2 - 0.4), -0.3, 5 + (Hw - 5)/2), 'pedGC', b, bevel=0.1)
    box('porta', (4.6, 0.6, 7.4), (0, -0.3, 1.4 + 3.7), porta, b, bevel=0.1)
    box('portam', (5.8, 0.5, 8.2), (0, -0.15, 1.4 + 4.1), 'caiado', b, bevel=0.05)
    sph('macaneta', 0.4, (1.4, -0.75, 5.0), 'ouro', b)
    box('degrau', (7.0, 2.4, 1.4), (0, -1.2, 0.7), 'pedGC', b, bevel=0.2)
    for k in (-1, 1):
        janela('jan%d' % k, k*7.6, 9.4, 4.0, 4.6, b)
        for j in (-1, 1): box('venez%d_%d' % (k, j), (1.6, 0.6, 5.0), (k*7.6 + j*3.1, -0.5, 9.4), 'listra', b, bevel=0.1)
    # telhado de duas águas com o oitão (o triângulo caiado) virado para a rua, como as casas de beira-mar
    duas_aguas('tel', Wd + 4, D + 3, Hr, telha, b, loc=(0, D/2, Hw), n=5)
    sph('olho', 1, (0, -1.0, Hw + Hr*0.36), 'caiado', b, s=(2.2, 0.5, 2.2))
    sph('olho_l', 1, (0, -1.3, Hw + Hr*0.36), 'janela_luz', b, s=(1.5, 0.5, 1.5))
    chamine('chamine', Wd/2 - 4.5, D*0.7, Hw + Hr*0.35, 3.2, 8.4, b)
    if placa: placa_de(placa, b, -2.4, Hw - 2.6)

def farol():
    """farol de faixas brancas e vermelhas sobre base de pedra: galeria com grade, lanterna acesa e cúpula vermelha"""
    b = emp('farol', (0, 0, 0), root)
    box('base', (24, 18, 8), (0, 8, 4), 'pedGD', b, bevel=0)
    alvenaria('base_f', -12, 12, 0, 8, -1.0, 4.0, 2.0, b, per=0, tons=('pedGA', 'pedGB', 'pedGC', 'pedGA', 'pedGD'))
    lajes('base_t', -12, 12, -1, 17, 8, 4, 3.6, b, per=0, tons=('pedGC', 'pedGA'))
    zs = [8 + i*9.2 for i in range(6)]
    for i in range(5):
        r0 = 8.6 - i*0.75; r1 = 8.6 - (i + 1)*0.75
        cone('faixa%d' % i, r0, r1, 9.2, (0, 8, zs[i] + 4.6), 'vermelho' if i % 2 else 'caiado', emp('fx%d' % i, (0, 0, 0), b), seg=20)
    box('porta', (4.0, 1.0, 6.6), (0, -0.4, 11.3), 'casco', b, bevel=0.2)
    for i, z in enumerate((23, 41)): box('jan%d' % i, (2.0, 1.0, 3.2), (0, 8 - (8.6 - (1 + 2*i)*0.75) + 0.4, z), 'janela_luz', b, bevel=0.2)
    zg = zs[5]
    cone('galeria', 6.2, 6.2, 1.2, (0, 8, zg + 0.6), 'ferro_esc', b, seg=20)
    for a in range(14):
        t = a/14*2*math.pi; seg('grade%d' % a, (math.cos(t)*5.8, 8 + math.sin(t)*5.8, zg + 1.2), (math.cos(t)*5.8, 8 + math.sin(t)*5.8, zg + 3.4), 0.22, 0.22, 'ferro_esc', b, n=4)
    cone('corrimao', 5.9, 5.9, 0.35, (0, 8, zg + 3.4), 'ferro_esc', b, seg=24)
    cone('lanterna', 3.4, 3.4, 7.0, (0, 8, zg + 4.7), 'janela_luz', emp('lt', (0, 0, 0), b), seg=12)
    for a in range(6):
        t = a/6*2*math.pi + 0.3; seg('mont%d' % a, (math.cos(t)*3.5, 8 + math.sin(t)*3.5, zg + 1.2), (math.cos(t)*3.5, 8 + math.sin(t)*3.5, zg + 8.4), 0.3, 0.3, 'ferro_esc', b, n=4)
    cone('aba', 4.8, 4.6, 0.8, (0, 8, zg + 8.6), 'vermelho', b, seg=16)
    cone('cupula', 4.4, 0.5, 4.2, (0, 8, zg + 11.0), 'vermelho', emp('cp', (0, 0, 0), b), seg=16)
    sph('bola', 0.8, (0, 8, zg + 13.4), 'ouro', b)

def casco(nome, L, Wd, H, parent, mat='casco', proa=1.0):
    """casco de barco visto de lado: tábuas em fiadas, mais estreito em cima de proa e popa, a proa (para +X) em ponta"""
    g = emp(nome, (0, 0, 0), parent)
    for i in range(int(H/1.6)):
        z = 0.8 + i*1.6; f = 0.55 + 0.45*(i + 1)/(H/1.6); ll = L*f
        box('%s_t%d' % (nome, i), (ll, Wd*(0.5 + 0.5*f), 1.5), (L*(1 - f)*0.1*proa, Wd/2, z), mat if i % 2 else 'madeira', g, bevel=0.3)
    for i in range(int(H/1.6)):
        z = 0.8 + i*1.6; f = 0.55 + 0.45*(i + 1)/(H/1.6)
        seg('%s_proa%d' % (nome, i), (L*f/2 + L*(1 - f)*0.1*proa - 1, Wd/2, z), (L*f/2 + L*(1 - f)*0.1*proa + 2 + 4*f*proa, Wd/2, z + 0.5*f),
            Wd*(0.25 + 0.25*f), 0.5, mat if i % 2 else 'madeira', g, n=6)
    box('%s_borda' % nome, (L*1.02, Wd + 0.6, 0.9), (0, Wd/2, H + 0.4), 'madeira_esc', g, bevel=0.2)
    return g

def navio():
    """o navio do cais: casco com vigias douradas, dois mastros com velas brancas de listras azuis e a bandeira azul-noite com estrela"""
    b = emp('navio', (0, 0, 0), root)
    casco('casco', 58, 14, 14, b)
    for i, x in enumerate(range(-20, 24, 8)): sph('vigia%d' % i, 0.8, (x, -0.4, 7.2), 'ouro', b)
    box('castelo', (12, 12, 5), (-24, 7, 16.6), 'madeira', b, bevel=0.2)
    box('castelo_b', (12.6, 12.6, 0.8), (-24, 7, 19.4), 'madeira_esc', b, bevel=0.1)
    seg('gurupes', (28, 7, 13), (40, 7, 19), 0.6, 0.4, 'madeira_esc', b, n=4)
    for k, (x, h, w) in enumerate(((-8, 34, 17), (14, 30, 15))):
        m = emp('mastro%d' % k, (0, 0, 0), b)
        seg('m%d' % k, (x, 7, 14), (x, 7, 14 + h), 0.9, 0.6, 'madeira_esc', m, n=6)
        for j, (z, ww) in enumerate(((14 + h*0.42, w), (14 + h*0.78, w*0.8))):
            seg('verga%d_%d' % (k, j), (x - ww/2, 6, z + 6), (x + ww/2, 6, z + 6), 0.4, 0.4, 'madeira_esc', m, n=4)
            vg = emp('vg%d_%d' % (k, j), (0, 0, 0), m); hh = 11 if j == 0 else 8.5
            box('vela%d_%d' % (k, j), (ww*(0.95 if j == 0 else 0.85), 1.0, hh), (x, 5.0, z + 0.4), 'vela', vg, bevel=0.5)
            sph('bojo%d_%d' % (k, j), 1, (x, 4.6, z + 0.2), 'vela', vg, s=(ww*0.42, 0.9, hh*0.42))
            box('listra%d_%d' % (k, j), (ww*(0.95 if j == 0 else 0.85) + 0.2, 0.6, 1.0), (x, 3.6, z - hh*0.18), 'listra', m, bevel=0.1)
    bd = emp('bandeira', (0, 0, 0), b)
    seg('mb', (-8, 7, 48), (-8, 7, 52), 0.3, 0.3, 'madeira_esc', bd, n=4)
    box('band', (6, 0.4, 3.6), (-4.8, 7, 50.6), 'telha_noite', bd, bevel=0.05); estrela('band_e', (-4.4, 6.6, 50.6), 1.0, bd)
    for k in (-1, 1): seg('cabo%d' % k, (k*28, 7, 14.5), (-8 if k < 0 else 14, 7, 44 if k < 0 else 40), 0.15, 0.15, 'corda', b, n=3)

def barco():
    b = emp('barco', (0, 0, 0), root)
    casco('casco', 24, 9, 4.8, b)
    for x in (-4, 4): box('banco%d' % x, (2.4, 8, 0.6), (x, 4.5, 4.0), 'madeira_cl', b, bevel=0.1)
    seg('remo', (-2, 1, 5.6), (10, -3, 1.5), 0.3, 0.3, 'madeira_cl', b, n=4); box('pa', (3.4, 1.4, 0.4), (11.2, -3.4, 1.2), 'madeira_cl', b, bevel=0.1, rot=(0, 0.3, -0.3))
    seg('corda', (-12, 4.5, 4.4), (-15, 2, 0.4), 0.25, 0.25, 'corda', b, n=3)

def naufragio():
    """casco partido e meio enterrado na areia: costelas altas expostas, mastro quebrado com o resto da vela, tábuas soltas"""
    b = emp('naufragio', (0, 0, 0), root)
    sph('areia', 1, (0, 7, 0), 'arenB', b, s=(27, 10, 1.4))
    g = emp('casco', (0, 0, 0), b)
    for i in range(6):
        z = 0.8 + i*1.7; ll = 42 - i*2.4 - (10 if i > 2 else 0)
        box('t%d' % i, (ll, 1.6, 1.6), (-3 - (9 if i > 2 else 0) + i*1.2, 1.2 + i*0.2, z), 'casco' if i % 2 else 'madeira', g, bevel=0.3)
    for i in range(5):
        z = 0.8 + i*1.8; seg('proa%d' % i, (16, 1.4, z), (23 - i*0.6, 4.5, z + 1.2), 1.0, 0.5, 'casco' if i % 2 else 'madeira', g, n=6)
    box('fundo', (36, 9, 1.0), (-3, 6, 0.6), 'madeira_esc', b, bevel=0.2)
    for j, x in enumerate((-17, -11, -5, 1, 7, 12)):
        h = (16, 19, 14, 17, 12, 9)[j]
        for k, yy in ((0, 1.4), (1, 10.5)):
            c = emp('cost%d_%d' % (j, k), (0, 0, 0), b)
            seg('a', (x, yy, 0.6), (x + 0.4, (yy + 6)/2 + (-1.5 if k == 0 else 1.5), h*0.6), 0.75, 0.6, 'madeira_esc' if k else 'madeira', c, n=5)
            seg('b', (x + 0.4, (yy + 6)/2 + (-1.5 if k == 0 else 1.5), h*0.6), (x + 1.2, 6, h), 0.6, 0.4, 'madeira_esc' if k else 'madeira', c, n=5)
    m = emp('mastro', (0, 0, 0), b)
    seg('mastro', (-3, 6, 1), (0, 5, 24), 1.0, 0.7, 'madeira_esc', m, n=6)
    seg('ponta', (0, 5, 24), (6, 4, 21.5), 0.65, 0.45, 'madeira_esc', m, n=5)
    seg('verga', (-5, 4.6, 19), (5, 4.2, 17), 0.4, 0.35, 'madeira_esc', m, n=4)
    bm = emp('vela', (0, 0, 0), b); box('vela', (7.6, 0.6, 7.0), (2.4, 3.6, 13.6), 'vela', bm, bevel=0.15, rot=(0, 0.2, 0))
    box('rasgo', (2.4, 0.7, 2.6), (4.4, 3.4, 11.2), 'void', bm, bevel=0.3)
    for i, (x, y, r) in enumerate(((-22, -1, 0.5), (19, 11, -0.9), (-8, -2.5, 0.2))): box('tabua%d' % i, (6, 1.8, 0.7), (x, y, 0.6), 'madeira_cl', b, bevel=0.1, rot=(0, 0, r))
    sph('alga', 1, (-14, 0.2, 1.2), 'folha', b, s=(2.4, 0.8, 1.0))
    cone('bau', 0, 0, 0, (0, 0, 0), 'void', b) if False else None

def ancora():
    b = emp('ancora', (0, 0, 0), root)
    seg('haste', (0, 2, 1.6), (0, 2, 13), 0.8, 0.8, 'ferro_esc', b, n=6)
    seg('cepo', (-3.4, 2, 12), (3.4, 2, 12), 0.6, 0.6, 'madeira_esc', b, n=4)
    cone('argola', 1.5, 1.5, 0.6, (0, 2, 14.4), 'ferro_esc', b, rot=(math.pi/2, 0, 0), seg=10)
    for k in (-1, 1):
        seg('braco%d' % k, (0, 2, 1.8), (k*5, 2, 5.4), 0.7, 0.6, 'ferro_esc', b, n=6)
        cone('unha%d' % k, 1.3, 0.1, 2.2, (k*5.4, 2, 6.6), 'ferro_esc', b, seg=4)
    seg('corda', (0, 1.2, 14.4), (-5, 0, 0.6), 0.35, 0.35, 'corda', b, n=3)
    sph('rolo', 1, (-5, 0.5, 0.8), 'corda', b, s=(2.4, 2.4, 0.9))

def caixotes():
    b = emp('caixotes', (0, 0, 0), root)
    for i, (x, y, z, s) in enumerate(((-2.8, 2, 0, 7), (3.6, 3, 0, 6), (-0.6, 3, 7, 6.2))):
        c = emp('cx%d' % i, (x, y, z), b)
        tabuas('cx', s, s, s, (0, 0, s/2), 'madeira' if i % 2 else 'madeira_cl', c, 3, eixo='z')
        for k in (-1, 1): box('ripa%d' % k, (0.8, 0.5, s), (k*(s/2 - 0.4), -s/2 - 0.1, s/2), 'madeira_esc', c, bevel=0)
        seg('x', (-s/2 + 0.6, -s/2 - 0.2, 0.6), (s/2 - 0.6, -s/2 - 0.2, s - 0.6), 0.3, 0.3, 'madeira_esc', c, n=4)
    seg('corda', (-6, 0, 0.6), (-4, -0.5, 6), 0.3, 0.3, 'corda', b, n=3)

def redes():
    """varal de redes de pesca: dois postes, a rede em losangos com boias vermelhas"""
    b = emp('redes', (0, 0, 0), root)
    for k in (-1, 1): seg('poste%d' % k, (k*13, 2, 0), (k*13, 2, 17), 0.9, 0.8, 'madeira_esc', b, n=6)
    seg('trave', (-14, 2, 16.4), (14, 2, 16.4), 0.6, 0.6, 'madeira_esc', b, n=4)
    r = emp('rede', (0, 0, 0), b)
    for i in range(-11, 12, 2):
        seg('ra%d' % i, (i - 1.5, 1.8, 15.6), (i + 1.5, 1.8, 3.0), 0.16, 0.16, 'rede', r, n=3)
        seg('rb%d' % i, (i + 1.5, 1.8, 15.6), (i - 1.5, 1.8, 3.0), 0.16, 0.16, 'rede', r, n=3)
    seg('baixo', (-12, 1.8, 3.0), (12, 1.8, 3.0), 0.3, 0.3, 'corda', r, n=3)
    for j, (x, z) in enumerate(((-8, 12), (-2, 7), (5, 11), (9, 5))): sph('boia%d' % j, 0.9, (x, 1.2, z), 'vermelho', b)
    sph('cesto', 1, (8, -2, 1.4), 'madeira_cl', b, s=(3, 2.4, 1.6))

def bancaPeixe():
    """banca de peixe: balcão de tábuas com gelo e peixes, toldo de listras azuis e brancas"""
    b = emp('banca', (0, 0, 0), root)
    tabuas('balcao', 26, 9, 7, (0, 5, 3.5), 'madeira', b, 6)
    box('gelo', (24, 7, 1.0), (0, 5, 7.4), 'gelo', b, bevel=0.2)
    for i, x in enumerate(range(-10, 11, 4)):
        p = emp('peixe%d' % i, (x, 4 + (i % 2), 8.2), b)
        sph('corpo', 1, (0, 0, 0), 'peixe', p, s=(1.6, 0.9, 0.6)); cone('rabo', 0.8, 0.1, 1.2, (1.9, 0, 0), 'peixe', p, rot=(0, math.pi/2, 0), seg=4)
    for k in (-1, 1): seg('poste%d' % k, (k*12, 0, 0), (k*12, 0, 19), 0.5, 0.5, 'madeira_esc', b, n=4)
    for k in (-1, 1): seg('posteb%d' % k, (k*12, 9, 0), (k*12, 9, 21), 0.5, 0.5, 'madeira_esc', b, n=4)
    t = emp('toldo', (0, 4.5, 19.6), b)
    for i in range(8):
        box('lista%d' % i, (28/8, 12, 0.6), (-14 + 28/16 + i*28/8, 0, 0), 'listra' if i % 2 else 'branco', t, bevel=0.05, rot=(-0.28, 0, 0))
    for i in range(8): cone('franja%d' % i, 1.6, 0.1, 1.4, (-14 + 28/16 + i*28/8, -5.9, -1.5), 'listra' if i % 2 else 'branco', t, rot=(math.pi, 0, 0), seg=3)

def neve_em(nome, w, d, h, loc, parent, cume=0.45):
    """capa de neve no alto de um telhado de quatro águas (a parte de cima do prisma, um pouco acima das telhas)"""
    lx, ly, lz = loc; f = 0.62
    prisma(nome, w*(1 - f*(1 - cume)) + 0.6, d*(1 - f) + 0.6, h*(1 - f) + 0.5, (lx, ly, lz + h*f), 'neve', emp(nome + 'g', (0, 0, 0), parent), cume=cume/(1 - f*(1 - cume)))

def casaForja(telha, placa=None, Wd=26, D=15, Hw=13, Hr=11):
    """casa de Altaforja: paredes de granito bloco a bloco, janelas acesas, telhado de ardósia com neve, chaminé com brasa"""
    b = emp('casa', (0, 0, 0), root); G = ('pedGA', 'pedGB', 'pedGC', 'pedGA', 'pedGD')
    box('parede', (Wd, D, Hw), (0, D/2 + 0.6, Hw/2), 'pedGD', b, bevel=0)
    alvenaria('pf', -Wd/2, Wd/2, 0, Hw, 0.6, 4.4, 2.6, b, per=0, tons=G)
    for k in (-1, 1): alvenaria('cunhal%d' % k, k*Wd/2 - 1.2, k*Wd/2 + 1.2, 0, Hw, -0.1, 2.4, 2.6, b, per=0, off=(k*Wd/2 - 1.2, k*Wd/2 - 1.2), tons=('pedGC', 'pedGA'), fundo=False, esp=0.8)
    box('porta', (4.6, 0.6, 7.6), (0, -0.3, 3.8), 'madeira', b, bevel=0.1)
    box('portam', (6.0, 0.5, 8.4), (0, -0.15, 4.2), 'pedGC', b, bevel=0.1)
    for x in (-1.1, 1.1): box('tab%d' % x, (0.2, 0.7, 7.0), (x, -0.4, 3.8), 'madeira_esc', b, bevel=0)
    for y in (2.0, 5.6): box('ferragem%d' % y, (4.0, 0.8, 0.5), (0, -0.5, y), 'ferro_esc', b, bevel=0)
    box('degrau', (7.0, 2.0, 0.8), (0, -1.2, 0.4), 'pedGC', b, bevel=0.2)
    box('neve_d', (7.2, 2.0, 0.4), (0, -1.2, 0.9), 'neve', b, bevel=0.2)
    for k in (-1, 1):
        janela('jan%d' % k, k*8.0, 7.6, 4.0, 4.4, b, mat='janela_luz')
        box('neve_j%d' % k, (5.4, 1.6, 0.6), (k*8.0, -0.9, 5.0), 'neve', b, bevel=0.2)
    rf = emp('telhado', (0, D/2 + 0.6, Hw), b)
    prisma('telhado', Wd + 4, D + 5, Hr, (0, 0, 0), telha + '_e', rf, cume=0.45)
    telhas('fil', Wd + 4, D + 5, Hr, telha, rf, n=5, cume=0.45)
    neve_em('neve_t', Wd + 4, D + 5, Hr, (0, 0, 0.35), rf)
    for k in (-1, 1): box('beiral_n%d' % k, (Wd + 3, 1.2, 0.5), (0, -(D + 5)/2 + 0.6, 0.2), 'neve', rf, bevel=0.2) if k < 0 else None
    ch = emp('chamine', (Wd/2 - 5, 2.0, Hr - 6), rf)
    box('ch', (3.6, 3.6, 9), (0, 0, 4.5), 'pedGD', ch, bevel=0)
    alvenaria('chf', -1.8, 1.8, 0, 9, -1.8, 1.8, 1.5, ch, per=0, esp=0.6, tons=G)
    box('ch_t', (4.4, 4.4, 0.9), (0, 0, 9.3), 'neve', ch, bevel=0.15)
    box('brasa', (2.4, 2.4, 0.6), (0, 0, 9.6), 'fogo', ch, bevel=0.1)
    if placa: placa_de(placa, b, -2.4, Hw - 2.0)

def grandeForja():
    """a Grande Forja de Brannar: salão largo de granito, duas chaminés altas com brasa e neve, a boca da forja acesa no meio,
    bigorna de ferro no frontão, janelas acesas"""
    b = emp('forja', (0, 0, 0), root); G = ('pedGA', 'pedGB', 'pedGC', 'pedGA', 'pedGD'); Wd, D, Hw = 80, 26, 26
    box('base', (Wd + 8, D + 6, 2.0), (0, D/2, 1.0), 'pedGD', b, bevel=0.2)
    lajes('base_t', -Wd/2 - 4, Wd/2 + 4, -3, 0, 2.0, 6, 3, b, per=0, tons=('pedGC', 'pedGA'))
    box('parede', (Wd, D, Hw), (0, D/2 + 0.6, 2 + Hw/2), 'pedGD', b, bevel=0)
    alvenaria('pf', -Wd/2, Wd/2, 2, 2 + Hw, 0.6, 7, 3.2, b, per=0, tons=G, corta=lambda x, z: abs(x) < 12 and z < 2 + 17 + 9*math.sqrt(max(0, 1 - (x/12)**2)))
    bo = emp('boca', (0, 0, 0), b)
    box('fogo_f', (23, 0.4, 17), (0, 0.25, 2 + 8.5), 'fogo', bo, bevel=0)
    sph('fogo_a', 1, (0, 0.3, 19), 'fogo', bo, s=(11.5, 0.2, 8.5), cut=lambda c: c.z < 0)
    box('brilho', (14, 0.3, 6), (0, -0.1, 7.0), 'janela_luz', bo, bevel=0.1)
    box('bigorna_d', (6, 0.4, 2.0), (0, -0.4, 4.0), 'ferro_esc', bo, bevel=0.1)
    box('soleira', (26, 2.4, 1.0), (0, -0.6, 2.5), 'ferro_esc', b, bevel=0.1)
    for i in range(13):
        t = math.pi*(i + 0.5)/13; x = math.cos(t)*13.4; z = 19 + math.sin(t)*10.2
        box('ad%d' % i, (3.4, 1.6, 2.8), (x, -0.4, z), 'pedGC' if i % 2 else 'pedGA', emp('adg%d' % i, (0, 0, 0), b), bevel=0.2, rot=(0, math.pi/2 - t, 0))
    for k in (-1, 1):
        for j, x in enumerate((26, 34)):
            janela('jan%d_%d' % (k, j), k*x, 15, 4.4, 6.0, b, mat='janela_luz')
            box('nv%d_%d' % (k, j), (5.8, 1.6, 0.6), (k*x, -0.9, 11.6), 'neve', b, bevel=0.2)
    rf = emp('telhado', (0, D/2 + 0.6, 2 + Hw), b)
    prisma('telhado', Wd + 6, D + 6, 16, (0, 0, 0), 'telha_ard_e', rf, cume=0.6)
    telhas('fil', Wd + 6, D + 6, 16, 'telha_ard', rf, n=6, cume=0.6, passo=4.0)
    neve_em('neve_t', Wd + 6, D + 6, 16, (0, 0, 0.35), rf, cume=0.6)
    bg = emp('emblema', (0, -(D + 6)/2 + 5.5, 6.0), rf)
    box('placa', (14, 1.0, 6.4), (0, 0, 0), 'pedGD', bg, bevel=0.3, rot=(-0.6, 0, 0))
    box('big_t', (9, 1.2, 1.8), (0.4, -0.8, 1.2), 'aco', bg, bevel=0.15, rot=(-0.6, 0, 0))
    box('big_c', (3, 1.2, 2.2), (0.8, -0.4, -0.6), 'aco', bg, bevel=0.1, rot=(-0.6, 0, 0))
    for k in (-1, 1):
        ch = emp('chamine%d' % k, (k*30, D/2 + 4, 2 + Hw - 4), b)
        box('ch', (8, 8, 38), (0, 0, 19), 'pedGD', ch, bevel=0)
        alvenaria('chf', -4, 4, 0, 38, -4, 4, 2.4, ch, per=0, esp=0.7, tons=G)
        box('ch_t', (9.6, 9.6, 1.6), (0, 0, 38.6), 'neve', ch, bevel=0.2)
        box('brasa', (5.4, 5.4, 0.8), (0, 0, 39.4), 'fogo', ch, bevel=0.1)
        box('brasa2', (3, 3, 0.6), (0, 0, 39.8), 'janela_luz', ch, bevel=0.1)

def minaSelada():
    """a mina antiga selada: boca de madeira escorada num morro de pedra com neve, tábuas pregadas e o selo vermelho"""
    b = emp('mina', (0, 0, 0), root)
    for i, (x, y, z, s) in enumerate(((0, 14, 0, (24, 12, 18)), (-14, 12, 0, (12, 10, 12)), (15, 12, 0, (11, 10, 11)), (0, 18, 10, (16, 9, 12)))):
        pd = emp('pedra%d' % i, (0, 0, 0), b)
        rugo(sph('p%d' % i, 1, (x, y, z), 'pedGB' if i % 2 else 'pedGA', pd, s=s), 0.9, 0.35, seed=i)
        sph('n%d' % i, 1, (x, y - 1, z + s[2]*0.72), 'neve', pd, s=(s[0]*0.7, s[1]*0.7, s[2]*0.32))
    bo = emp('boca', (0, 0, 0), b)
    box('escuro', (12, 2, 14), (0, 2.5, 7), 'void', bo, bevel=0)
    for k in (-1, 1): seg('esteio%d' % k, (k*7, 0.5, 0), (k*6.6, 0.5, 15), 1.2, 1.1, 'tora2', bo, n=8)
    seg('viga', (-8.6, 0.3, 15.4), (8.6, 0.3, 15.4), 1.3, 1.3, 'tora1', bo, n=8)
    for i, z in enumerate((3.0, 6.6, 10.2)):
        box('tabua%d' % i, (13.4, 0.9, 2.6), (0, -0.4, z), 'madeira' if i % 2 else 'madeira_cl', bo, bevel=0.15, rot=(0, (0.08, -0.06, 0.05)[i], 0))
        for k in (-1, 1): sph('prego%d_%d' % (i, k), 0.35, (k*5.6, -0.9, z), 'ferro_esc', bo)
    sph('selo', 1, (0, -1.1, 8.2), 'vermelho', bo, s=(1.8, 0.5, 1.8)); sph('selo_c', 0.7, (0, -1.5, 8.2), 'ouro', bo)
    box('placa', (6, 0.6, 2.6), (0, -0.6, 17.8), 'madeira_cl', bo, bevel=0.15)
    seg('trilho', (-3, -6, 0.3), (-3, 2, 0.3), 0.3, 0.3, 'ferro_esc', b, n=4); seg('trilho2', (3, -6, 0.3), (3, 2, 0.3), 0.3, 0.3, 'ferro_esc', b, n=4)
    for i in range(4): box('dorm%d' % i, (8, 1.2, 0.5), (0, -5.5 + i*2.2, 0.2), 'madeira_esc', b, bevel=0.1)

def minaAberta():
    """a mina aberta: o mesmo morro de pedra com neve, as tábuas arrancadas por dentro e caídas, o selo partido e uma brasa lá no fundo"""
    b = emp('mina', (0, 0, 0), root)
    for i, (x, y, z, s) in enumerate(((0, 14, 0, (24, 12, 18)), (-14, 12, 0, (12, 10, 12)), (15, 12, 0, (11, 10, 11)), (0, 18, 10, (16, 9, 12)))):
        pd = emp('pedra%d' % i, (0, 0, 0), b)
        rugo(sph('p%d' % i, 1, (x, y, z), 'pedGB' if i % 2 else 'pedGA', pd, s=s), 0.9, 0.35, seed=i)
        sph('n%d' % i, 1, (x, y - 1, z + s[2]*0.72), 'neve', pd, s=(s[0]*0.7, s[1]*0.7, s[2]*0.32))
    bo = emp('boca', (0, 0, 0), b)
    box('escuro', (12, 2, 14), (0, 2.5, 7), 'void', bo, bevel=0)
    sph('brasa', 1, (0, 1.2, 2.4), 'fogo', bo, s=(1.4, 0.4, 1.0))
    for k in (-1, 1): seg('esteio%d' % k, (k*7, 0.5, 0), (k*6.6, 0.5, 15), 1.2, 1.1, 'tora2', bo, n=8)
    seg('viga', (-8.6, 0.3, 15.4), (8.6, 0.3, 15.4), 1.3, 1.3, 'tora1', bo, n=8)
    box('toco', (4.0, 0.9, 2.6), (-4.4, -0.4, 10.2), 'madeira', bo, bevel=0.15, rot=(0, 0.3, 0))
    for i, (x, y, r) in enumerate(((-5.5, -5.0, 0.4), (5.0, -3.4, -0.5), (1.0, -8.0, 0.9))):
        box('caida%d' % i, (11, 2.6, 0.8), (x, y, 0.5), 'madeira_cl' if i % 2 else 'madeira', emp('cd%d' % i, (0, 0, 0), b), bevel=0.15, rot=(0, 0, r))
    for k in (-1, 1): sph('selo%d' % k, 1, (k*1.2 + 2, -6.6, 0.4), 'vermelho', b, s=(1.0, 0.8, 0.4))
    seg('trilho', (-3, -6, 0.3), (-3, 2, 0.3), 0.3, 0.3, 'ferro_esc', b, n=4); seg('trilho2', (3, -6, 0.3), (3, 2, 0.3), 0.3, 0.3, 'ferro_esc', b, n=4)

def escora():
    """escora de mina: dois esteios de tora, a viga em cima e uma lamparina pendurada"""
    b = emp('escora', (0, 0, 0), root)
    for k in (-1, 1): seg('esteio%d' % k, (k*5.6, 3, 0), (k*5.4, 3, 20), 1.1, 1.0, 'tora2', b, n=8)
    seg('viga', (-7.4, 3, 20.6), (7.4, 3, 20.6), 1.3, 1.3, 'tora1', b, n=8)
    for k in (-1, 1): seg('mao%d' % k, (k*5.4, 3, 16.4), (k*2.6, 3, 20.0), 0.5, 0.5, 'madeira_esc', b, n=4)
    seg('fio', (0, 2.4, 19.6), (0, 2.4, 16.4), 0.15, 0.15, 'ferro_esc', b, n=4)
    lp = emp('lamparina', (0, 0, 0), b)
    box('lamp', (2.4, 2.4, 2.8), (0, 2.4, 14.8), 'ferro_esc', lp, bevel=0.3); sph('chama', 0.9, (0, 1.1, 14.8), 'janela_luz', lp, s=(1, 0.5, 1.2))

def carrinho():
    """carrinho de mina de ferro, cheio de minério com uma brasa e um cristal, sobre rodas"""
    b = emp('carrinho', (0, 0, 0), root)
    box('caixa', (14, 8, 6.4), (0, 3, 5.6), 'ferro_esc', b, bevel=0.5)
    box('aro', (14.4, 8.4, 0.8), (0, 3, 8.6), 'aco', b, bevel=0.2)
    for k in (-1, 1): box('reforco%d' % k, (0.8, 8.4, 6.4), (k*4.4, 3, 5.6), 'aco', b, bevel=0.1)
    mn = emp('minerio', (0, 0, 0), b)
    for i, (x, y, r) in enumerate(((-3.6, 3, 2.2), (0, 2.4, 2.6), (3.4, 3.4, 2.0), (-1.2, 4.2, 1.8))): rugo(sph('m%d' % i, r, (x, y, 9.0), 'pedGA', mn), 0.4, 0.5, seed=i)
    sph('brasa', 1.0, (1.6, 1.0, 10.0), 'fogo', b); sph('cristal', 0.9, (-2.6, 1.4, 10.4), 'celeste', b)
    for x in (-4.6, 4.6):
        for y in (0.4, 5.6): cone('roda%d_%d' % (x, y), 1.8, 1.8, 1.0, (x, y, 1.8), 'madeira_esc', b, rot=(0, math.pi/2, 0), seg=12)

def grutaMar():
    """a boca da Gruta do Silente: rochedo escuro com alga e cracas, o arco negro por onde a maré entra e uma luz verde lá no fundo"""
    b = emp('gruta', (0, 0, 0), root)
    for i, (x, y, z, s) in enumerate(((0, 14, 0, (24, 12, 18)), (-14, 12, 0, (12, 10, 12)), (15, 12, 0, (11, 10, 11)), (0, 18, 10, (16, 9, 12)))):
        pd = emp('pedra%d' % i, (0, 0, 0), b)
        rugo(sph('p%d' % i, 1, (x, y, z), '#4e5e64' if i % 2 else '#6a7a80', pd, s=s), 0.9, 0.35, seed=i + 3)
        sph('alga%d' % i, 1, (x, y - 1, z + s[2]*0.75), '#3a7a5a', pd, s=(s[0]*0.6, s[1]*0.6, s[2]*0.25))
    bo = emp('boca', (0, 0, 0), b)
    sph('escuro', 1, (0, 2.0, 6.0), 'void', bo, s=(7.0, 1.6, 8.0), cut=lambda c: c.z < -0.75)
    sph('luz', 1.0, (0, 1.4, 2.6), '#3aff9a', bo, s=(1.2, 0.4, 1.0))
    for i, (x, z) in enumerate(((-9, 4), (9, 7), (-8, 12), (8, 13), (-10, 9))): sph('craca%d' % i, 1.0, (x, -1.0, z), '#d8d0c0', bo, s=(1, 0.6, 1))
    sph('poca', 1, (0, -5, 0.1), 'agua', b, s=(6, 2.6, 0.25))

def coralRamo():
    """coral rosado sobre uma pedra, com conchas"""
    b = emp('coral', (0, 0, 0), root)
    rugo(sph('base', 1, (0, 3, 1.2), '#4a5a60', b, s=(6, 4, 2.2)), 0.3, 0.6, seed=4)
    for i, (x, y, h, r) in enumerate(((-3, 3, 8, -0.3), (0, 3.4, 11, 0.05), (3, 2.8, 7, 0.35), (4.6, 3.6, 5, 0.6))):
        g = emp('r%d' % i, (x, y, 2.2), b, rot=(0, r, 0)); seg('ramo%d' % i, (0, 0, 0), (0, 0, h), 0.8, 0.45, '#e86a7a', g, n=6)
        sph('pt%d' % i, 0.7, (0, 0, h), '#ffb0b0', g); seg('gal%d' % i, (0, 0, h*0.45), (1.6, 0, h*0.75), 0.45, 0.3, '#ff8a8a', g, n=5)
    sph('concha1', 1.0, (-4.4, 0.6, 0.6), '#f0e8d0', b, s=(1.2, 1, 0.6)); sph('concha2', 0.9, (4.6, 0.4, 0.5), '#e8c048', b, s=(1.2, 1, 0.6))

def destrocos():
    """destroços de navio: tábuas quebradas do casco, uma costela de madeira, um barril e corda"""
    b = emp('destrocos', (0, 0, 0), root)
    for i, (x, y, r) in enumerate(((-3, 2.6, 0.1), (-2, 5.0, -0.15), (-4, 7.4, 0.2))):
        box('tabua%d' % i, (12, 2.2, 0.9), (x, y, 0.5), 'madeira' if i % 2 else 'madeira_esc', emp('t%d' % i, (0, 0, 0), b), bevel=0.15, rot=(0, 0, r))
    for k, x in enumerate((-6, -1)): seg('costela%d' % k, (x, 6.5, 0.5), (x + 1.2, 6.0, 8.0), 0.8, 0.6, 'madeira_esc', b, n=6)
    br = emp('barril', (0, 0, 0), b); cone('barril', 2.6, 2.6, 6, (6, 4, 3.0), 'madeira', br, seg=12)
    for z in (1.2, 4.8): cone('aro%d' % z, 2.75, 2.75, 0.6, (6, 4, z), 'ferro_esc', br, seg=12)
    seg('corda', (-8, 1.0, 0.4), (2, 0.6, 0.4), 0.35, 0.35, 'corda', b, n=4)

def braseiro():
    b = emp('braseiro', (0, 0, 0), root)
    for a in range(3):
        t = a/3*2*math.pi + 0.5; seg('perna%d' % a, (math.cos(t)*3.4, 3 + math.sin(t)*3.4, 0), (math.cos(t)*1.6, 3 + math.sin(t)*1.6, 8), 0.4, 0.4, 'ferro_esc', b, n=4)
    cone('bacia', 2.6, 4.0, 3.4, (0, 3, 9.6), 'ferro_esc', emp('bc', (0, 0, 0), b), seg=12)
    cone('aro', 4.2, 4.2, 0.6, (0, 3, 11.4), 'aco', b, seg=12)
    fg = emp('fogo', (0, 0, 0), b)
    for i, (x, y, h) in enumerate(((0, 3, 6.5), (-1.6, 3.4, 4.4), (1.7, 2.6, 4.8))):
        cone('ch%d' % i, 1.6 if i == 0 else 1.1, 0.1, h, (x, y, 11.6 + h/2), 'fogo', fg, seg=8)
    cone('miolo', 1.0, 0.1, 3.4, (0, 2.6, 13.2), 'janela_luz', fg, seg=8)

RUI = ('#9a9282', '#8e8676', '#a49c8c', '#9a9282', '#86806f')
def pilar(quebrado=False):
    """coluna antiga das Ruínas: base e capitel em degraus, fuste liso com juntas entre os tambores e uma rachadura; quebrada, só o toco
    com a ponta lascada e pedaços no chão"""
    b = emp('pilar', (0, 0, 0), root)
    box('soco', (11, 9, 1.6), (0, 4, 0.8), '#86806f', b, bevel=0.2); box('base', (9.4, 7.6, 1.4), (0, 4, 2.3), '#b0a898', b, bevel=0.3)
    H = 6 if quebrado else 13
    f = emp('fuste', (0, 0, 0), b); cone('fuste', 3.4, 3.2, H, (0, 4, 3.0 + H/2), '#a49c8c', f, seg=14)
    for k in range(1, int(H/4.4) + 1): cone('junta%d' % k, 3.45, 3.45, 0.35, (0, 4, 3.0 + k*4.4), '#6e6858', b, seg=14)
    if quebrado:
        for i, (x, z, r) in enumerate(((-1.6, H + 3.4, 0.3), (1.4, H + 3.0, -0.4))): box('lasca%d' % i, (2.8, 5.0, 2.0), (x, 4, z), '#a49c8c', emp('ls%d' % i, (0, 0, 0), b), bevel=0.4, rot=(0, r, 0))
        for i, (x, y) in enumerate(((-5.6, 1.2), (5.4, 0.2))): box('caco%d' % i, (2.4, 2.0, 1.4), (x, y, 0.7), '#9a9282', emp('cc%d' % i, (0, 0, 0), b), bevel=0.4, rot=(0, 0, 0.7*i + 0.3))
    else:
        box('capitel', (9.4, 7.6, 1.4), (0, 4, H + 3.7), '#b0a898', b, bevel=0.3); box('abaco', (11, 9, 1.6), (0, 4, H + 5.2), '#c0b8a8', b, bevel=0.2)
        seg('racha', (1.4, 0.6, H + 1), (2.4, 0.9, H - 4), 0.25, 0.2, '#4a4438', b, n=3)
    sph('musgo', 1, (-3, 1.0, 2.8), 'musgo', b, s=(1.5, 0.7, 0.7))

def arvoreSeca():
    """árvore seca do Pântano: tronco torto e rachado, galhos pelados que se abrem para cima, raízes à mostra"""
    b = emp('seca', (0, 0, 0), root); tr = emp('tronco', (0, 0, 0), b)
    seg('t0', (0, 3, 0), (0.6, 3, 8), 1.4, 1.0, '#4e3a2c', tr, n=8); seg('t1', (0.6, 3, 8), (-0.4, 3, 13), 1.0, 0.7, '#4e3a2c', tr, n=8)
    for i, a in enumerate((20, 140, 260)):
        t = math.radians(a); seg('raiz%d' % i, (0, 3, 1.0), (math.cos(t)*3.4, 3 + math.sin(t)*2.4, 0.1), 0.8, 0.3, '#43352a', b, n=5)
    for i, (p0, p1, r) in enumerate((((0.4, 3, 7), (5.4, 2.6, 12.5), 0.6), ((0, 3, 9.5), (-5.2, 2.8, 15), 0.55), ((-0.4, 3, 13), (1.6, 2.8, 18.5), 0.5),
                                     ((-0.4, 3, 12.5), (-3, 3.4, 17.4), 0.4), ((3.6, 2.7, 11), (6.4, 2.6, 14.6), 0.35), ((-3.4, 2.9, 13.4), (-6.8, 3, 13.8), 0.3))):
        seg('galho%d' % i, p0, p1, r, r*0.45, '#5e4a36', emp('g%d' % i, (0, 0, 0), b), n=5)
    box('oco', (1.2, 0.6, 2.0), (0.3, 1.6, 5.4), 'void', tr, bevel=0.3)

def estalagmite():
    b = emp('estal', (0, 0, 0), root)
    for i, (x, y, r, h) in enumerate(((0, 4, 4.2, 12), (-4.2, 3.2, 2.2, 6), (4.0, 2.8, 2.0, 5), (2.2, 5.6, 1.8, 7.5))):
        g = emp('e%d' % i, (0, 0, 0), b); cone('c%d' % i, r, 0.25, h, (x, y, h/2), '#64564a', g, seg=9)
        for k in range(1, int(h/2.6)): cone('anel%d_%d' % (i, k), r*(1 - k*2.6/h) + 0.2, r*(1 - k*2.6/h) + 0.1, 0.5, (x, y, k*2.6), '#8a7a6a', g, seg=9)
    sph('poca', 1, (-1.6, 0.4, 0.1), 'agua', b, s=(2.2, 1.0, 0.25))

def urna():
    """urna da tumba: barro cozido com faixa dourada e hieróglifos, tampa com pegador e a sombra do pó em volta"""
    b = emp('urna', (0, 0, 0), root)
    corpo = emp('corpo', (0, 0, 0), b)
    sph('bojo', 1, (0, 3, 5.0), '#b8642a', corpo, s=(4.2, 3.6, 4.4)); cone('pe', 2.4, 3.0, 1.2, (0, 3, 0.6), '#b8642a', corpo, seg=12)
    cone('colo', 2.4, 2.0, 2.0, (0, 3, 9.6), '#b8642a', corpo, seg=12)
    cone('faixa', 4.25, 4.25, 1.4, (0, 3, 5.6), 'ouro', b, seg=16)
    for i, x in enumerate((-2.2, 0, 2.2)): box('hier%d' % i, (0.8, 0.5, 1.2), (x, -0.7, 3.2), '#5a3a20', b, bevel=0.1)
    tp = emp('tampa', (0, 0, 0), b); cone('tampa', 2.7, 2.2, 1.2, (0, 3, 11.2), 'ouro', tp, seg=12); sph('pega', 0.9, (0, 3, 12.4), 'ouro', tp)

def colunaRuna():
    """coluna do Arquivo Selado: pedra azul-noite com base e capitel em degraus, juntas entre os blocos, a runa acesa numa lousa e uma fissura"""
    b = emp('coluna', (0, 0, 0), root)
    box('soco', (14, 10, 2.4), (0, 4, 1.2), '#3a4458', b, bevel=0.25); box('base', (12, 8.6, 1.4), (0, 4, 3.1), '#5a6888', b, bevel=0.25)
    f = emp('fuste', (0, 0, 0), b); box('fuste', (10, 7, 31), (0, 4, 19.3), '#4a5670', f, bevel=0.2)
    for k in (1, 2, 4, 5): box('junta%d' % k, (10.2, 7.2, 0.4), (0, 4, 3.8 + k*5.2), '#2e3648', b, bevel=0)
    box('capitel', (12, 8.6, 1.4), (0, 4, 35.5), '#5a6888', b, bevel=0.25); box('abaco', (14, 10, 2.2), (0, 4, 37.3), '#3a4458', b, bevel=0.25)
    box('lousa', (5.6, 1.0, 9.0), (0, 0.2, 19.5), '#2a3246', b, bevel=0.2)
    glifo('runa', 0, -0.4, 19.5, 4.2, 1, b)
    seg('fissura', (3.4, 0.4, 32), (2.2, 0.4, 27), 0.25, 0.2, '#1e2434', b, n=3)

def livros():
    """pilha de livros do Arquivo: capas de cores diferentes, um aberto em cima e uma vela acesa ao lado"""
    b = emp('livros', (0, 0, 0), root)
    for i, (w, d, h, c, r) in enumerate(((13, 8, 2.2, 'vermelho', 0.05), (12, 7.4, 1.8, 'telha_az', -0.08), (11.4, 7, 2.0, 'telha_pinho', 0.1), (10.4, 6.6, 1.6, 'roxo_g', -0.04))):
        z = 1.1 + sum((2.2, 1.8, 2.0, 1.6)[:i]); g = emp('l%d' % i, (0, 0, 0), b)
        box('capa%d' % i, (w, d, h), (-1.6 + i*0.3, 4, z), c, g, bevel=0.2, rot=(0, 0, r))
        box('folhas%d' % i, (w - 0.8, d - 1.2, h - 0.6), (-1.6 + i*0.3, 3.2, z), 'creme', g, bevel=0.05, rot=(0, 0, r))
        box('lombo%d' % i, (w*0.3, 0.4, 0.5), (-1.6 + i*0.3, 0.6 - d/2 + 4 - 4, z), 'ouro', g, bevel=0.05, rot=(0, 0, r)) if False else None
    ab = emp('aberto', (0, 0, 0), b)
    for k in (-1, 1): box('pag%d' % k, (4.6, 6, 0.8), (-1.0 + k*2.5, 4, 9.2 + 0.0), 'creme', ab, bevel=0.15, rot=(0, k*-0.15, 0))
    for j in range(3): box('linha%d' % j, (3.4, 0.3, 0.3), (-3.6, 2.6 + j*1.3, 9.8), '#7a6a50', ab, bevel=0)
    v = emp('vela', (6.2, 3, 0), b); cone('pires', 2.0, 2.0, 0.6, (0, 0, 0.3), 'ouro', v, seg=10)
    seg('cera', (0, 0, 0.6), (0, 0, 7.6), 0.9, 0.9, 'creme', v, n=8); sph('chama', 0.6, (0, 0, 8.6), 'fogo', v, s=(1, 1, 1.7))

def bau(t, aberto=False):
    """baú do chão: corpo de tábuas ou metal com cintas, fechadura na frente; aberto, a tampa em pé atrás e o brilho do tesouro dentro"""
    C, F, L = {1: ('madeira', 'ferro_esc', 'ouro'), 2: ('#9aa8b8', '#dfe6ee', 'ouro'), 3: ('#d8a828', '#fff0a8', 'creme'), 4: ('#7a3ab8', 'ouro', 'rubi')}[t]
    b = emp('bau', (0, 0, 0), root); c = emp('corpo', (0, 0, 0), b)
    if t == 1:
        for k in range(3): box('tab%d' % k, (14, 9, 2.0), (0, 4.5, 1.0 + k*2.0), 'madeira' if k % 2 else 'madeira_cl', c, bevel=0.2)
    else: box('corpo', (14, 9, 6), (0, 4.5, 3), C, c, bevel=0.3)
    if aberto: box('fundo', (12.4, 7.4, 0.6), (0, 4.5, 5.8), 'vazio', b, bevel=0)
    for x in (-4.5, 4.5): box('cinta%d' % x, (1.6, 9.4, 6.2), (x, 4.5, 3.05), F, b, bevel=0.15)
    box('aro', (14.4, 9.4, 1.0), (0, 4.5, 0.5), F, b, bevel=0.15)
    tp = emp('tampa', (0, 9.0, 6.0) if aberto else (0, 0, 0), b, rot=(math.radians(-128), 0, 0) if aberto else (0, 0, 0))
    o = (0, -4.5, 0) if aberto else (0, 4.5, 6)
    def L_(n, sz, d, m, bev=0.3):
        box(n, sz, (o[0] + d[0], o[1] + d[1], o[2] + d[2]), m, tp, bevel=bev)
    L_('tampa', (14.2, 9.2, 2.2), (0, 0, 1.1), C if t > 1 else 'madeira_cl')
    seg('arco', (-7.1, o[1], o[2] + 2.2), (7.1, o[1], o[2] + 2.2), 4.4, 4.4, C if t > 1 else 'madeira_cl', tp, n=12) if False else None
    L_('topo', (13.6, 7.6, 1.4), (0, 0, 2.6), C if t > 1 else 'madeira')
    for x in (-4.5, 4.5): L_('cintaT%d' % x, (1.6, 9.4, 3.8), (x, 0, 1.8), F, 0.15)
    if not aberto:
        box('placa', (3.0, 0.8, 3.2), (0, -0.2, 5.6), L, b, bevel=0.2); box('furo', (0.7, 0.4, 1.2), (0, -0.65, 5.2), 'vazio', b, bevel=0)
        if t == 4: sph('gema', 0.8, (0, -0.7, 6.4), 'rubi', b)
    else:
        box('placa', (3.0, 0.8, 2.0), (0, -0.2, 5.0), L, b, bevel=0.2)
        if t >= 2:
            for i, (x, y) in enumerate(((-3, 3), (-0.5, 5), (2.5, 3.5), (4.5, 5.5), (-5, 5.8), (1, 2.6))): cone('moeda%d' % i, 1.2, 1.2, 0.5, (x, y, 6.1 + (i % 2)*0.4), 'ouro', b, seg=10)
            if t >= 3: sph('joia', 1.0, (1.0, 4.8, 6.9), 'rubi' if t == 4 else 'jade', b)

def saco(r):
    """saco de loot: lona amarrada com cordão na cor da raridade"""
    b = emp('saco', (0, 0, 0), root); c = emp('lona', (0, 0, 0), b)
    sph('bojo', 1, (0, 3, 3.2), '#a0703c', c, s=(4.8, 3.6, 3.4), lumpy=0.25, seed=3)
    cone('colo', 2.0, 1.0, 2.0, (0, 3, 6.4), '#a0703c', c, seg=10)
    cone('boca', 1.2, 2.0, 1.4, (0, 3, 8.0), '#8a5e30', c, seg=10)
    cone('cordao', 1.6, 1.6, 1.5, (0, 3, 7.0), ['#e2e2e2', '#3ddc5a', '#4a9bff', '#c05cff', '#ff9a1f'][r] + '*', b, seg=12)
    sph('no', 0.9, (1.3, 1.4, 6.6), ['#e2e2e2', '#3ddc5a', '#4a9bff', '#c05cff', '#ff9a1f'][r] + '*', b)
    for i, (x, y) in enumerate(((-2.4, 0.4), (2.0, 0.0), (0, -0.4))): box('rem%d' % i, (1.0, 0.3, 1.0), (x, y, 2.6 + i*0.6), '#7a5228', b, bevel=0.1)

def moeda():
    """moeda de ouro em pé, com a borda e o desenho da moeda de duas faces de Fenna"""
    b = emp('moeda', (0, 0, 0), root)
    cone('disco', 3.6, 3.6, 1.0, (0, 0, 3.8), 'ouro', b, rot=(math.pi/2, 0, 0), seg=16)
    cone('miolo', 2.4, 2.4, 0.3, (0, -0.6, 3.8), '#ffe070', b, rot=(math.pi/2, 0, 0), seg=14)
    box('risco', (0.5, 0.3, 2.6), (0, -0.8, 3.8), '#c8901a', b, bevel=0)

def pocao(cor):
    """poção: frasco redondo de vidro com o líquido, gargalo, rolha e o brilho no vidro"""
    b = emp('pocao', (0, 0, 0), root); f = emp('frasco', (0, 0, 0), b)
    sph('liq', 1, (0, 3, 4.6), cor, f, s=(4.6, 4.2, 4.4))
    cone('garg', 1.6, 1.4, 3.2, (0, 3, 9.6), '#c8e0f0', b, seg=10); cone('aro', 1.9, 1.9, 0.7, (0, 3, 11.0), '#c8e0f0', b, seg=10)
    cone('rolha', 1.3, 1.5, 1.8, (0, 3, 12.2), 'madeira', b, seg=8)
    sph('brilho', 0.9, (-1.8, -1.0, 6.2), 'branco', b, s=(1, 0.6, 1.4))

def banca(cor):
    b = emp('banca', (0, 0, 0), root)
    box('balcao', (26, 9, 7), (0, 5, 3.5), 'madeira', b, bevel=0.2)
    for x in (-8, 0, 8): box('tab%d' % x, (0.3, 0.6, 6.4), (x, 0.4, 3.4), 'madeira_esc', b, bevel=0)
    box('tampo', (27, 10, 0.8), (0, 5, 7.2), 'madeira_cl', b, bevel=0.1)
    cores = ('vermelho', 'amarelo', 'folha', 'fogo', 'vermelho', 'amarelo')
    for i, c in enumerate(cores):
        for j in range(3): sph('fruta%d_%d' % (i, j), 1.1, (-10.5 + i*4.2 + (j - 1)*1.0, 3.0 + j*1.6, 8.4 + (j == 1)*0.6), c, b)
    for x in (-12.5, 12.5):
        for y in (1, 9.5): seg('poste%d_%d' % (x, y), (x, y, 0), (x, y, 15 if y > 5 else 13), 0.45, 0.45, 'madeira_esc', b, n=6)
    tl = emp('toldo', (0, 5, 14.2), b, rot=(math.radians(-14), 0, 0))
    for i in range(8):
        box('faixa%d' % i, (3.6, 12, 0.6), (-12.6 + i*3.6, 0, 0), cor if i % 2 == 0 else 'branco', tl, bevel=0.05)
    for i in range(8): cone('franja%d' % i, 1.8, 0.1, 1.6, (-12.6 + i*3.6, -6.0, -0.7), cor if i % 2 == 0 else 'branco', tl, rot=(math.pi, 0, 0), seg=3)

def lampiao():
    b = emp('lamp', (0, 0, 0), root)
    cone('base', 1.6, 1.2, 1.0, (0, 0, 0.5), 'ferro_esc', b, seg=8)
    seg('poste', (0, 0, 1), (0, 0, 11), 0.45, 0.4, 'ferro_esc', b, n=6)
    box('lanterna', (3.2, 3.2, 3.8), (0, 0, 12.6), 'luz', b, bevel=0.2)
    for x in (-1.3, 1.3): box('grade%d' % x, (0.3, 3.4, 3.8), (x, 0, 12.6), 'ferro_esc', b, bevel=0)
    cone('chapeu', 2.6, 0.3, 1.8, (0, 0, 15.4), 'ferro_esc', b, seg=4, rot=(0, 0, math.pi/4))

def fonte():
    b = emp('fonte', (0, 0, 0), root)
    rugo(cone('bacia', 7.6, 7.2, 3.4, (0, 3.5, 1.7), 'pedra', b, seg=24), 0.15, 1.6)
    cone('agua', 6.6, 6.6, 0.4, (0, 3.5, 3.2), 'agua', b, seg=24)
    cone('borda', 7.7, 7.7, 0.6, (0, 3.5, 3.5), 'pedra', b, seg=24, caps=False)
    seg('coluna', (0, 3.5, 3), (0, 3.5, 7), 1.0, 0.8, 'pedra', b, n=8)
    cone('pratinho', 2.6, 2.0, 0.8, (0, 3.5, 7.2), 'pedra', b, seg=12)
    sph('jato', 1.0, (0, 3.5, 8.4), 'agua', b, s=(1, 1, 1.4))

def poco():
    b = emp('poco', (0, 0, 0), root)
    rugo(cone('borda', 5.6, 5.6, 6, (0, 4, 3), 'pedra', b, seg=20), 0.3, 1.3, seed=6)
    cone('agua', 4.4, 4.4, 0.3, (0, 4, 5.6), 'void', b, seg=20)
    for k in (-1, 1): seg('poste%d' % k, (k*4.6, 4, 5), (k*4.6, 4, 15), 0.5, 0.5, 'madeira', b, n=6)
    seg('eixo', (-4.6, 4, 12.5), (4.6, 4, 12.5), 0.4, 0.4, 'madeira_esc', b, n=6)
    seg('corda', (0.6, 4, 12.4), (0.6, 4, 8.6), 0.15, 0.15, 'corda', b, n=4)
    cone('balde', 1.2, 1.0, 1.6, (0.6, 4, 7.8), 'madeira', b, seg=8)
    prisma('telhadinho', 13, 9, 4.0, (0, 4, 15), 'telha_r', b, cume=0.7)

# ================= móveis dos interiores (etapa 3, parte 2)
def tabuas(nome, w, d, h, loc, mat, parent, n, eixo='x', esc='madeira_esc'):
    """um bloco de madeira com frestas entre as tábuas"""
    rugo(box(nome, (w, d, h), loc, mat, parent, bevel=0.15), 0.08, 1.3, seed=len(nome))
    for i in range(1, n):
        if eixo == 'x': box('%s_f%d' % (nome, i), (0.25, d + 0.1, h - 0.2), (loc[0] - w/2 + w*i/n, loc[1], loc[2]), esc, parent, bevel=0)
        else: box('%s_f%d' % (nome, i), (w - 0.2, d + 0.1, 0.25), (loc[0], loc[1], loc[2] - h/2 + h*i/n), esc, parent, bevel=0)
def barril():
    b = emp('barril', (0, 0, 0), root)
    rugo(cone('aduelas', 5.6, 5.6, 12, (0, 5, 6), 'madeira', b, seg=16), 0.12, 1.2, sul=0.25, nsul=14, seed=3)
    sph('bojo', 6.1, (0, 5, 6), 'madeira', b, s=(1, 1, 1.05), cut=lambda c: abs(c.z) > 4.6)
    for z in (1.6, 10.4): cone('aro%d' % z, 5.95, 5.95, 0.9, (0, 5, z), 'ferro_esc', b, seg=16, caps=False)
    for z in (4.2, 7.8): cone('aro%d' % z, 6.3, 6.3, 0.9, (0, 5, z), 'ferro_esc', b, seg=16, caps=False)
    cone('tampa', 5.3, 5.3, 0.4, (0, 5, 12.0), 'madeira_cl', b, seg=16)
    box('torneira', (1.0, 1.6, 0.8), (0, -1.2, 3.2), 'ouro', b, bevel=0.1)
def mesa(enfeite=True):
    b = emp('mesa', (0, 0, 0), root)
    tabuas('tampo', 15, 9, 1.4, (0, 4.5, 8.4), 'madeira', b, 4)
    for x in (-6, 6):
        for y in (1.2, 7.8): box('perna%d_%d' % (x, y), (1.3, 1.3, 7.8), (x, y, 3.9), 'madeira_esc', b, bevel=0.1)
    box('travessa', (12, 0.8, 0.8), (0, 1.2, 2.2), 'madeira_esc', b, bevel=0.05)
    if enfeite:
        o = emp('sobre_mesa', (0, 0, 0), b)
        cone('caneca', 1.2, 1.2, 2.2, (-3, 3.5, 10.2), 'madeira_cl', o, seg=10); cone('espuma', 1.25, 1.25, 0.5, (-3, 3.5, 11.4), 'branco', o, seg=10)
        cone('vela', 0.7, 0.7, 2.6, (3.5, 5, 10.4), 'creme', o, seg=8); sph('chama', 0.6, (3.5, 5, 12.2), 'luz', o, s=(1, 1, 1.5))
        cone('pires', 1.4, 1.4, 0.3, (3.5, 5, 9.2), 'ouro', o, seg=10)
def mural():
    b = emp('mural', (0, 0, 0), root)
    for x in (-13, 13): box('poste%d' % x, (1.6, 1.6, 24), (x, 3, 12), 'madeira_esc', b, bevel=0.15)
    tabuas('quadro', 26, 1.4, 17, (0, 2.6, 14.5), 'madeira_cl', b, 5)
    box('moldura', (28, 1.2, 18.6), (0, 3.2, 14.5), 'madeira_esc', b, bevel=0.2)
    box('telhadinho', (30, 4, 1.2), (0, 2.6, 24.2), 'madeira_esc', b, bevel=0.3, rot=(0.15, 0, 0))
    pp = emp('papeis', (0, 0, 0), b)
    for i, (x, z, w, h, r, pin) in enumerate(((-9, 18, 6, 7, 0.06, 'vermelho'), (-1.5, 19, 5, 6, -0.05, 'agua'), (6.5, 18.5, 6, 6.5, 0.04, 'folha'),
                                              (-6, 10.5, 7, 5.5, -0.04, 'amarelo'), (3.5, 10, 5.5, 6, 0.07, 'vermelho'), (10, 9.5, 3.5, 4.5, -0.1, 'agua'))):
        box('papel%d' % i, (w, 0.4, h), (x, 1.7, z), 'pagina', pp, bevel=0.05, rot=(0, r, 0))
        for k in range(3): box('linha%d_%d' % (i, k), (w*0.65, 0.45, 0.35), (x, 1.6, z + h*0.25 - k*1.3), 'tronco', pp, bevel=0, rot=(0, r, 0))
        sph('pino%d' % i, 0.55, (x, 1.3, z + h/2 - 0.6), pin, pp)
def prateleira(cores=('vermelho', 'agua', 'folha', 'amarelo', 'roxo', 'fogo')):
    b = emp('prat', (0, 0, 0), root)
    tabuas('fundo', 28, 1.2, 22, (0, 5.4, 11), 'madeira_esc', b, 6)
    for x in (-14, 14): box('lado%d' % x, (1.2, 5.6, 23), (x, 3.4, 11.5), 'madeira', b, bevel=0.15)
    gs = emp('garrafas', (0, 0, 0), b)
    for k, z in enumerate((1.0, 8.0, 15.0)):
        box('tabua%d' % k, (28, 5.4, 1.0), (0, 3.4, z), 'madeira', b, bevel=0.1)
        for i in range(7):
            c = cores[(i + k*2) % len(cores)]; x = -11.5 + i*3.8; alt = 3.6 + (i*7 + k*3) % 3*0.7
            cone('garrafa%d_%d' % (k, i), 1.1, 1.1, alt, (x, 2.6, z + 0.5 + alt/2), c, gs, seg=10)
            seg('gargalo%d_%d' % (k, i), (x, 2.6, z + 0.5 + alt), (x, 2.6, z + 1.7 + alt), 0.45, 0.4, c, gs, n=6)
            sph('rolha%d_%d' % (k, i), 0.45, (x, 2.6, z + 1.9 + alt), 'madeira_cl', gs)
    box('topo', (30, 6, 1.2), (0, 3.2, 22.6), 'madeira', b, bevel=0.2)
def balcao():
    b = emp('balcao', (0, 0, 0), root)
    tabuas('frente', 30, 8, 9, (0, 4.6, 4.5), 'madeira', b, 6)
    box('rodape', (30.4, 8.4, 1.0), (0, 4.6, 0.5), 'madeira_esc', b, bevel=0.1)
    tabuas('tampo', 32, 10, 1.4, (0, 4.6, 9.6), 'madeira_cl', b, 5)
    o = emp('sobre_balcao', (0, 0, 0), b)
    for i, x in enumerate((-9, -4.5, 6)):
        cone('caneca%d' % i, 1.3, 1.3, 2.6, (x, 4, 11.6), 'ouro' if i < 2 else 'madeira_cl', o, seg=10)
        cone('espuma%d' % i, 1.35, 1.35, 0.6, (x, 4, 13.0), 'branco', o, seg=10)
    cone('garrafa', 1.1, 1.1, 3.6, (10.5, 5.5, 12.1), 'folha', o, seg=10); seg('gargalo', (10.5, 5.5, 13.9), (10.5, 5.5, 15.4), 0.45, 0.4, 'folha', o, n=6)
def estante(seed=0):
    b = emp('estante', (0, 0, 0), root)
    box('caixa', (14, 6, 25), (0, 3.6, 12.5), 'madeira', b, bevel=0.2)
    box('miolo', (12, 5, 23), (0, 2.6, 12.5), 'madeira_esc', b, bevel=0.05)
    cores = ('vermelho', 'folha', 'agua', 'amarelo', 'roxo', 'tronco', 'telha_az', 'creme')
    lv = emp('livros', (0, 0, 0), b)
    for k, z in enumerate((1.4, 9.4, 17.4)):
        box('prat%d' % k, (12.6, 5.6, 0.9), (0, 3.0, z - 0.45), 'madeira', b, bevel=0.05); x = -5.6
        for i in range(6):
            w = 1.4 + ((i*5 + k*3 + seed) % 3)*0.35; h = 5.0 + ((i*3 + k + seed) % 4)*0.55; c = cores[(i*3 + k*5 + seed) % len(cores)]
            box('livro%d_%d' % (k, i), (w, 4.0, h), (x + w/2, 1.8, z + h/2), c, lv, bevel=0.1); x += w + 0.25
    box('topo', (15, 6.6, 1.0), (0, 3.4, 25.2), 'madeira', b, bevel=0.2)
def mesaCristal():
    b = emp('mesaC', (0, 0, 0), root)
    for x in (-11, 11):
        for y in (1.5, 8): box('perna%d_%d' % (x, y), (1.4, 1.4, 9), (x, y, 4.5), 'madeira_esc', b, bevel=0.1)
    box('tampo', (27, 10, 1.2), (0, 4.8, 9.4), 'madeira', b, bevel=0.15)
    rugo(box('toalha', (27.6, 10.6, 3.0), (0, 4.8, 8.6), 'roxo_g', b, bevel=0.3), 0.08, 1.2, sul=0.15, nsul=12)
    box('barra', (28, 11, 0.7), (0, 4.8, 7.3), 'ouro', b, bevel=0.1)
    o = emp('sobre_mesaC', (0, 0, 0), b)
    cone('suporte', 2.2, 1.6, 1.2, (0, 4.5, 10.6), 'ouro', o, seg=12)
    sph('bola', 3.0, (0, 4.5, 13.8), 'cristal', o)
    for x in (-10, 10):
        cone('vela%d' % x, 0.75, 0.75, 3.2, (x, 4, 11.6), 'creme', o, seg=8); sph('chama%d' % x, 0.65, (x, 4, 13.8), 'luz', o, s=(1, 1, 1.5))
    for i, x in enumerate((-5.5, 5.5)): box('livro%d' % i, (3.4, 2.4, 0.8), (x, 5.5, 10.4), 'vermelho' if i else 'telha_az', o, bevel=0.1, rot=(0, 0, 0.3*(i*2 - 1)))
def bigorna():
    b = emp('bigorna', (0, 0, 0), root)
    rugo(cone('toco', 4.4, 4.8, 5, (0, 4, 2.5), 'madeira', b, seg=14), 0.15, 1.1, sul=0.15, nsul=10)
    cone('topo_toco', 4.3, 4.3, 0.3, (0, 4, 5.1), 'madeira_cl', b, seg=14)
    a = emp('ferro', (0, 0, 0), b)
    box('base_b', (6, 4.4, 1.6), (0, 4, 6.0), 'aco_esc', a, bevel=0.2)
    box('cintura', (3.2, 3.0, 2.2), (0, 4, 7.6), 'aco_esc', a, bevel=0.2)
    box('mesa_b', (9.6, 4.0, 2.2), (0.8, 4, 9.6), 'aco', a, bevel=0.25)
    cone('chifre', 2.0, 0.2, 4.4, (-5.8, 4, 9.6), 'aco', a, rot=(0, -math.pi/2, 0), seg=10)
    m = emp('martelo_b', (0, 0, 0), b)
    seg('cabo_m', (2.2, 2.6, 11.0), (6.0, 1.4, 11.4), 0.4, 0.4, 'madeira', m, n=6)
    box('cabeca_m', (1.8, 1.8, 2.6), (2.0, 2.7, 11.6), 'aco_esc', m, bevel=0.2)
def forja():
    b = emp('forja', (0, 0, 0), root)
    rugo(box('fornalha', (26, 12, 13), (0, 6.5, 6.5), 'pedra', b, bevel=0.6), 0.35, 1.2, seed=2)
    for i in range(8): box('junta%d' % i, (0.35, 0.6, 12), (-11 + i*3.2 + (i % 2)*0.6, 0.35, 6.5), 'junta', b, bevel=0)
    box('boca', (11, 1.2, 6.6), (0, 0.2, 5.0), 'void', b, bevel=0.6)
    f = emp('fogo_f', (0, 0, 0), b)
    for i, (x, z, r) in enumerate(((-3, 3.4, 1.9), (0, 4.2, 2.4), (3, 3.4, 1.9), (-1.4, 6.0, 1.3), (1.6, 6.1, 1.2))):
        sph('chama%d' % i, r, (x, -0.3, z), 'fogo', f, s=(1, 0.6, 1.3), lumpy=0.2, seed=i)
    sph('brasa', 4.6, (0, -0.2, 2.2), 'brasa', f, s=(1.2, 0.5, 0.35))
    box('arco', (13.4, 1.4, 1.6), (0, -0.2, 8.9), 'pedra_az', b, bevel=0.3)
    cp = emp('coifa', (0, 6, 13), b)
    cone('coifa', 11, 4.5, 5, (0, 0, 2.5), 'pedra', cp, seg=4, rot=(0, 0, math.pi/4))
    rugo(box('chamine', (5.5, 5.5, 8), (0, 1, 8.5), 'pedra', cp, bevel=0.3), 0.25, 1.4, seed=5)
    box('fole', (5, 3, 2.4), (11, -1.4, 3.2), 'couro', b, bevel=0.6)
    seg('bico', (8.4, -1.4, 3.4), (6.2, -1.4, 3.8), 0.5, 0.3, 'ferro_esc', b, n=6)
    tg = emp('tenaz', (0, 0, 0), b)
    for k in (-1, 1): seg('tenaz%d' % k, (-11, -0.6, 13.6), (-9.6 + k*0.6, -0.6, 7.4), 0.3, 0.3, 'ferro_esc', tg, n=4)
def cristalP():
    b = emp('cristalP', (0, 0, 0), root)
    rugo(cone('pedestal', 4.6, 3.4, 4, (0, 4, 2), 'pedra_az', b, seg=12), 0.15, 1.3)
    cone('aro', 3.6, 3.6, 0.6, (0, 4, 4.2), 'prata', b, seg=12, caps=False)
    for k in range(4):
        an = math.radians(45 + k*90); seg('runa%d' % k, (math.cos(an)*4.0, 4 + math.sin(an)*4.0, 1.2), (math.cos(an)*3.6, 4 + math.sin(an)*3.6, 3.2), 0.35, 0.3, 'runa', b, n=4)
    c = emp('cristal_f', (0, 4, 12), b)
    cone('cima', 3.2, 0.0, 7.5, (0, 0, 3.75), 'cristal', c, seg=6)
    cone('baixo', 3.2, 0.0, 5.0, (0, 0, -2.5), 'cristal', c, seg=6, rot=(math.pi, 0, 0))
    for k, (x, z) in enumerate(((-4.6, 2), (4.4, -1.5), (-3.6, -4.6), (3.8, 4.4))): sph('faisca%d' % k, 0.45, (x, -0.5, z), 'esp_azul', c)
def armeiro():
    b = emp('armeiro', (0, 0, 0), root)
    for x in (-6, 6): box('lado%d' % x, (1.4, 4, 24), (x, 3, 12), 'madeira', b, bevel=0.15)
    for z in (6, 17, 23): box('trav%d' % z, (13.4, 2.2, 1.2), (0, 4, z), 'madeira_esc', b, bevel=0.1)
    a = emp('arcos', (0, 0, 0), b)
    for i, x in enumerate((-3.4, 0, 3.4)):
        pts = [(x - 1.2*math.cos(math.radians(t)) + 1.2, 2.4, 14.5 + 8.4*math.sin(math.radians(t))*0.5) for t in range(-70, 71, 35)]
        for j in range(len(pts) - 1): seg('arco%d_%d' % (i, j), pts[j], pts[j+1], 0.5, 0.5, 'madeira_cl' if i != 1 else 'tronco', a, n=6)
        seg('corda%d' % i, pts[0], pts[-1], 0.12, 0.12, 'creme', a, n=4)
    f = emp('aljavas', (0, 0, 0), b)
    for i, x in enumerate((-3, 3)):
        cone('aljava%d' % i, 1.6, 1.4, 5.5, (x, 2.0, 3.0), 'couro', f, seg=10)
        for k in range(3): seg('flecha%d_%d' % (i, k), (x - 0.6 + k*0.6, 2.0, 5.0), (x - 0.8 + k*0.8, 2.0, 7.6), 0.18, 0.18, 'madeira_cl', f, n=4)
        for k in range(3): sph('pena%d_%d' % (i, k), 0.55, (x - 0.8 + k*0.8, 2.0, 7.9), 'vermelho', f, s=(0.6, 0.4, 1.2))
def lareira():
    b = emp('lareira', (0, 0, 0), root)
    rugo(box('pedras', (28, 8, 16), (0, 5, 8), 'pedra', b, bevel=0.8), 0.45, 1.0, seed=4)
    box('boca', (14, 1.0, 9), (0, 0.8, 5.0), 'void', b, bevel=0.8)
    box('consolo', (30, 4, 1.6), (0, 2.6, 16.6), 'madeira_esc', b, bevel=0.3)
    rugo(box('chamine', (11, 6, 8), (0, 5.8, 21), 'pedra', b, bevel=0.5), 0.35, 1.2, seed=6)
    f = emp('fogo_l', (0, 0, 0), b)
    for i, x in enumerate((-2.6, 0, 2.6)): seg('lenha%d' % i, (x - 2.2, -0.2, 1.2 + (i == 1)*1.0), (x + 2.2, 0.8, 1.2 + (i != 1)*0.6), 0.75, 0.75, 'madeira', f, n=8)
    for i, (x, z, r) in enumerate(((-2.4, 4.0, 1.6), (0.3, 4.9, 2.1), (2.6, 3.9, 1.5), (-0.6, 7.0, 1.1))):
        sph('chama%d' % i, r, (x, 0.2, z), 'fogo', f, s=(1, 0.6, 1.4), lumpy=0.2, seed=i)
    o = emp('sobre_lareira', (0, 0, 0), b)
    for i, x in enumerate((-9, 9)): cone('pote%d' % i, 1.4, 1.1, 2.4, (x, 2.2, 18.6), 'telha_r' if i else 'creme', o, seg=8)
    sph('cranio', 1.8, (0, 2.6, 18.8), 'osso', o, s=(1.2, 1, 0.9))
    for k in (-1, 1): seg('galhada%d' % k, (k*0.8, 2.6, 19.8), (k*4.4, 2.6, 23.4), 0.4, 0.2, 'osso', o, n=4)
def mesaFlechas():
    b = emp('mesaF', (0, 0, 0), root)
    tabuas('tampo', 28, 9, 1.4, (0, 4.5, 8.6), 'madeira', b, 6)
    for x in (-12, 12):
        for y in (1.2, 7.8): box('perna%d_%d' % (x, y), (1.4, 1.4, 8), (x, y, 4), 'madeira_esc', b, bevel=0.1)
    o = emp('flechas', (0, 0, 0), b)
    for i in range(7):
        y = 2.2 + i*0.75; seg('haste%d' % i, (-11, y, 9.6), (2, y + 0.3, 9.6), 0.34, 0.34, 'madeira_cl', o, n=4)
        cone('ponta%d' % i, 0.45, 0, 1.2, (2.6, y + 0.3, 9.6), 'aco', o, rot=(0, math.pi/2, 0), seg=4)
        sph('pena%d' % i, 0.85, (-10.6, y, 10.0), 'vermelho' if i % 2 else 'branco', o, s=(1.6, 0.4, 0.6))
    box('faca_f', (4, 0.8, 0.4), (7, 3, 9.5), 'aco', o, bevel=0.05); box('cabo_ff', (2, 1, 0.8), (9.6, 3, 9.6), 'madeira_esc', o, bevel=0.1)
    cone('pote_f', 1.6, 1.4, 2.4, (10, 6.4, 10.6), 'creme', o, seg=10)
    for k in range(3): sph('peninha%d' % k, 0.5, (9.4 + k*0.6, 6.4, 12.2 + k*0.3), 'vermelho', o, s=(0.5, 0.5, 1.5))

# materiais, itens de pedido e consumíveis (etapa 5) ficam no itens.py, que usa as peças daqui
if WHO.startswith(('mat_', 'con_', 'anel_')): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'itens.py')).read())
ELEV, MARGIN = 25, 1.5
if WHO.startswith(('mat_', 'con_', 'anel_')): FRAME = (18, 18); _it = emp('item', (0, 0, 0), root); _it.scale = (1.22, 1.22, 1.22); ITENS[WHO](_it)
elif WHO.startswith('house') or WHO in ('casaElara', 'ferraria'):
    FRAME = (34, 42)
    T = {'house0': 'telha_r', 'house1': 'telha_az', 'house2': 'telha_v', 'house3': 'telha_ard', 'house4': 'telha_m', 'house5': 'telha_c',
         'house6': 'telha_c2', 'casaElara': 'telha_v', 'ferraria': 'telha_az'}[WHO]
    casa(T, placa={'casaElara': ('roxo_g', 'estrela'), 'ferraria': ('madeira', 'bigorna')}.get(WHO))
elif WHO in ('guilda', 'guilda2', 'guilda3'): FRAME, MARGIN = (70, 114), 2; guilda({'guilda': 0, 'guilda2': 1, 'guilda3': 2}[WHO])
elif WHO in ('cabana1', 'cabana2', 'ferrariaR', 'cabanaKaya'):
    FRAME = (34, 42)
    cabana({'cabana1': 'palha', 'cabana2': 'colmo', 'ferrariaR': 'telha_ard', 'cabanaKaya': 'telha_musgo'}[WHO],
           placa=('madeira', 'bigorna') if WHO == 'ferrariaR' else None, kaya=WHO == 'cabanaKaya')
elif WHO == 'paliH': FRAME = (16, 24); paliH()
elif WHO == 'paliV': FRAME = (16, 32); paliV()
elif WHO == 'torreM': FRAME = (26, 52); torreM()
elif WHO.startswith('tree') and WHO[4:].split('_')[0] in ('5', '6', '13', '14'):
    ELEV = 25; FRAME = (20, 32); t, v = WHO[4:].split('_'); pinheiro(int(v), int(t))
elif WHO == 'alvo': FRAME = (18, 22); alvo()
elif WHO == 'lenha': FRAME = (18, 14); lenha()
elif WHO == 'varalPeles': FRAME = (18, 24); varal()
elif WHO == 'torre': FRAME = (26, 52); torre()
elif WHO in ('muroHD', 'muroVD', 'torreD'):
    REMAP.update(DESERTO)
    if WHO == 'torreD': FRAME = (26, 52); torre(band='fogo')
    else: FRAME = (16, 22) if WHO == 'muroHD' else (16, 32); muro(WHO == 'muroVD')
elif WHO in ('deserto1', 'deserto2', 'deserto3', 'ferrariaD'):
    FRAME = (34, 42); casaBarro({'deserto1': 0, 'deserto2': 1, 'deserto3': 2, 'ferrariaD': 3}[WHO], ('madeira', 'bigorna') if WHO == 'ferrariaD' else None)
elif WHO in ('tenda1', 'tenda2'): FRAME = (34, 30); tenda('fogo' if WHO == 'tenda1' else 'turq')
elif WHO == 'obelisco': FRAME = (14, 40); obelisco()
elif WHO in ('tree11_0', 'palma2'): FRAME = (26, 34); palmeira(WHO == 'palma2')
elif WHO in ('tree11_1', 'tree11_2', 'tree11_3'): FRAME = (26, 34); cacto(int(WHO[-1]))
elif WHO == 'colunaT': FRAME = (18, 38); colunaT()
elif WHO == 'piramide': FRAME, MARGIN = (180, 130), 2; piramide()
elif WHO == 'guilda4': FRAME, MARGIN = (70, 120), 2; guildaDeserto()
elif WHO == 'torreA': FRAME = (26, 52); torre(True)
elif WHO == 'muroHA': FRAME = (16, 22); muro(arc=True)
elif WHO in ('arcCasa1', 'arcCasa2', 'ferrariaA'): FRAME = (34, 50); arcCasa(('madeira', 'bigorna') if WHO == 'ferrariaA' else None, v={'arcCasa1': 0, 'arcCasa2': 1, 'ferrariaA': 2}[WHO])
elif WHO in ('portoCasa1', 'portoCasa2', 'portoCasa3', 'ferrariaP'):
    FRAME = (34, 42); casaPorto({'portoCasa1': 'telha_az', 'portoCasa2': 'telha_mar', 'portoCasa3': 'telha_noite', 'ferrariaP': 'telha_az'}[WHO],
                                {'portoCasa1': 'listra', 'portoCasa2': 'vermelho', 'portoCasa3': 'telha_pinho', 'ferrariaP': 'casco'}[WHO],
                                ('madeira', 'bigorna') if WHO == 'ferrariaP' else None)
elif WHO == 'guilda5': FRAME, MARGIN = (70, 114), 2; guilda(3)
elif WHO == 'farol': FRAME = (30, 80); farol()
elif WHO == 'navio': FRAME = (76, 62); navio()
elif WHO == 'barco': FRAME = (34, 18); barco()
elif WHO == 'naufragio': FRAME = (60, 40); naufragio()
elif WHO == 'ancora': FRAME = (16, 20); ancora()
elif WHO == 'caixotes': FRAME = (18, 20); caixotes()
elif WHO == 'redes': FRAME = (34, 24); redes()
elif WHO == 'bancaPeixe': FRAME = (34, 30); bancaPeixe()
elif WHO in ('forjaCasa1', 'forjaCasa2', 'forjaCasa3', 'ferrariaM'):
    FRAME = (34, 42); casaForja({'forjaCasa1': 'telha_ard', 'forjaCasa2': 'telha_c2', 'forjaCasa3': 'telha_m', 'ferrariaM': 'telha_noite'}[WHO],
                                ('madeira', 'bigorna') if WHO == 'ferrariaM' else None)
elif WHO == 'guilda6': FRAME, MARGIN = (70, 114), 2; guilda(4)
elif WHO == 'grandeForja': FRAME, MARGIN = (100, 88), 2; grandeForja()
elif WHO == 'minaSelada': FRAME = (50, 44); minaSelada()
elif WHO == 'minaAberta': FRAME = (50, 44); minaAberta()
elif WHO == 'escora': FRAME = (18, 28); escora()
elif WHO == 'grutaMar': FRAME = (50, 44); grutaMar()
elif WHO == 'coral': FRAME = (18, 18); coralRamo()
elif WHO == 'destrocos': FRAME = (22, 18); destrocos()
elif WHO == 'carrinho': FRAME = (20, 16); carrinho()
elif WHO == 'braseiro': FRAME = (16, 22); braseiro()
elif WHO == 'bigornaG': FRAME = (24, 20); bigorna()
elif WHO in ('muroHG', 'muroVG', 'torreG'):
    REMAP.update(GRANITO)
    if WHO == 'torreG': FRAME = (26, 52); torre(band='brasa')
    else: FRAME = (16, 22) if WHO == 'muroHG' else (16, 32); muro(WHO == 'muroVG')
elif WHO.startswith('chesto'): FRAME = (18, 22); bau(int(WHO[-1]), True)
elif WHO.startswith('chest'): FRAME = (18, 16); bau(int(WHO[-1]))
elif WHO.startswith('bag'): FRAME = (14, 12); saco(int(WHO[-1]))
elif WHO == 'coin': FRAME = (10, 10); moeda()
elif WHO in ('pothp', 'potmp'): FRAME = (14, 16); pocao('#e03040*' if WHO == 'pothp' else '#3070e0*')
elif WHO == 'pillar': FRAME = (16, 24); pilar()
elif WHO == 'pillar2': FRAME = (16, 18); pilar(True)
elif WHO == 'dead': FRAME = (18, 24); arvoreSeca()
elif WHO == 'estalagmite': FRAME = (16, 16); estalagmite()
elif WHO == 'urna': FRAME = (16, 18); urna()
elif WHO == 'colunaR': FRAME = (18, 44); colunaRuna()
elif WHO == 'livros': FRAME = (18, 16); livros()
elif WHO == 'paredeRuna': FRAME = (34, 38); paredeRuna()
elif WHO.startswith('arcoH_'):
    _, sty, n = WHO.split('_'); n = int(n); FRAME = (n*16 + 8, 46)
    if sty == 'arenito': REMAP.update(DESERTO)
    if sty == 'granito': REMAP.update(GRANITO)
    arcoH(n, sty)
elif WHO.startswith('arcoV_'):
    _, sty, n = WHO.split('_'); n = int(n); FRAME = (16, n*16 + 10)
    if sty == 'arenito': REMAP.update(DESERTO)
    if sty == 'granito': REMAP.update(GRANITO)
    arcoV(n, sty)
elif WHO == 'runa': FRAME = (18, 26); pedraRuna()
elif WHO == 'torreMagos': FRAME, MARGIN = (84, 190), 2; torreMagos()
elif WHO == 'muroH': FRAME = (16, 22); muro()
elif WHO == 'muroV': FRAME = (16, 32); muro(True)
elif WHO in ('banca', 'banca2'): FRAME = (34, 30); banca('vermelho' if WHO == 'banca' else 'telha_az')
elif WHO == 'lampiao': FRAME = (12, 20); lampiao()
elif WHO == 'fountain': FRAME = (18, 16); fonte()
elif WHO == 'poco': FRAME = (16, 26); poco()
elif WHO == 'barril': FRAME = (18, 20); barril()
elif WHO == 'mesa': FRAME = (20, 20); mesa()
elif WHO == 'mural': FRAME = (34, 32); mural()
elif WHO == 'prateleira': FRAME = (34, 30); prateleira()
elif WHO == 'balcao': FRAME = (36, 24); balcao()
elif WHO == 'estante': FRAME = (18, 30); estante()
elif WHO == 'mesaCristal': FRAME = (34, 26); mesaCristal()
elif WHO == 'bigorna': FRAME = (20, 18); bigorna()
elif WHO == 'forja': FRAME = (34, 34); forja()
elif WHO == 'cristal': FRAME = (18, 34); cristalP()
elif WHO == 'armeiro': FRAME = (18, 30); armeiro()
elif WHO == 'lareira': FRAME = (34, 34); lareira()
elif WHO == 'mesaFlechas': FRAME = (34, 24); mesaFlechas()
else: raise SystemExit('desconhecido: ' + WHO)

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


res = {}
setp('id'); a = rr('/tmp/_c_%s_id.exr' % WHO); setp('luz'); b = rr('/tmp/_c_%s_luz.exr' % WHO)
idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*32-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*64-1), -1)
res['S_0'] = np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100], -1).astype(np.float32)
m = res['S_0'][..., 2] > .5
if m[0].any(): print('AVISO borda de cima', WHO)
np.savez_compressed(os.path.join(OUT, 'c_' + WHO + '.npz'), mats=np.array(MATS), **res)
print('OK', WHO, MATS, len(GRPS))
