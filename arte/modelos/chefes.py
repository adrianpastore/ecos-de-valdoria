# Ecos de Valdoria - teste com Blender: três chefes (Wyrm Carmesim, Senhor dos Ossos, Raposa Anciã).
# 1 unidade = 1 pixel do mundo do jogo. Render 8 direções x (parado + 4 quadros andando).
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

def sph(name, r, loc, mat, parent=None, s=(1,1,1), lumpy=0, seed=0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    if lumpy:
        bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*noise.noise(v.co*0.6 + Vector((seed, seed*2, 0)))
    return ob_bm(name, bm, mat, parent, loc)

def box(name, size, loc, mat, parent=None, bevel=0.3, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.verts[:]+bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    return ob_bm(name, bm, mat, parent, loc, rot, smooth=bevel > 0)

def cone(name, r1, r2, h, loc, mat, parent=None, rot=(0,0,0), seg=16, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r1, radius2=r2, depth=h)
    return ob_bm(name, bm, mat, parent, loc, rot)

def seg(name, a, b, r1, r2, mat, parent=None):
    """cone de a até b (coordenadas locais do pai)"""
    a, b = Vector(a), Vector(b); d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return cone(name, r1, r2, d.length, (a+b)/2, mat, parent, rot)

def fan(name, pts, mat, parent=None):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]
    for i in range(1, len(vs)-1): bm.faces.new((vs[0], vs[i], vs[i+1]))
    return ob_bm(name, bm, mat, parent, smooth=False)

def emp(name, loc, parent=None, rot=(0,0,0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    e['r0'] = list(rot)
    return e

root = emp('raiz', (0,0,0))
ANIM = []   # funções f(t) chamadas a cada quadro (t = None parado)

def rest(e, dx=0, dy=0, dz=0):
    r = e['r0']; e.rotation_euler = (r[0]+dx, r[1]+dy, r[2]+dz)

if WHO == 'wyrm':
    ELEV, FRAME, MARGIN = 30, (90, 78), 20
    body = emp('corpo', (0,0,0), root)
    sph('tronco', 1, (0, 3, 10), 'escama', body, s=(7.5, 12.5, 6.8))
    sph('barriga', 1, (0, -1, 7.6), 'barriga', body, s=(5.8, 9.5, 4.6))
    for i in range(6):
        cone('espinho%d' % i, 1.4, 0.1, 3.2, (0, -4+i*3.6, 16.6-abs(i-2)*0.6), 'chifre', body, rot=(math.radians(25), 0, 0), seg=8)
    neck = emp('pescoco', (0, -8, 13), body)
    for i, (y, z, r) in enumerate(((-1, 1, 4.6), (-4, 3.5, 4.1), (-6.5, 6.5, 3.7), (-8, 9.5, 3.4))):
        sph('pesc%d' % i, r, (0, y, z), 'escama', neck)
    head = emp('cabeca', (0, -10, 11.5), neck)
    sph('cranio', 4.6, (0, 0, 0), 'escama', head, s=(1, 1.15, 0.9))
    box('focinho', (5.6, 7, 3.6), (0, -5.5, -1.2), 'escama', head, bevel=1.2)
    box('queixo', (4.6, 6, 1.8), (0, -4.8, -3.0), 'barriga', head, bevel=0.7)
    for s in (-1, 1):
        seg('chifre%d' % s, (s*2.2, 1.5, 2.8), (s*3.8, 6.5, 6.5), 1.3, 0.15, 'chifre', head)
        box('olho%d' % s, (1.8, 1.4, 1.3), (s*2.9, -2.6, 1.3), 'olho_am', head, bevel=0.2)
        box('narina%d' % s, (0.8, 0.6, 0.6), (s*1.3, -9.0, 0.2), 'olho', head, bevel=0.1)
    tail = emp('cauda', (0, 14, 9), body)
    pts = [(0, 0, 0), (0, 4, -1.5), (0.6, 8, -3), (2, 12, -4.3), (4, 15.5, -5), (6.5, 18.5, -5.3), (9, 20.5, -5.4)]
    for i, p in enumerate(pts):
        sph('cau%d' % i, 4.2 - i*0.5, p, 'escama', tail)
    seg('ponta', pts[-1], (12.5, 22, -5.4), 1.4, 0.1, 'chifre', tail)
    legs = []
    for nm, x, y in (('fe', -5.5, -5), ('fd', 5.5, -5), ('te', -5.5, 10), ('td', 5.5, 10)):
        h = emp('perna'+nm, (x, y, 8), body)
        sph('coxa'+nm, 3.2, (0, 0, 0), 'escama', h)
        seg('canela'+nm, (0, 0, -1), (0, -0.6, -6.6), 2.0, 1.6, 'escama', h)
        sph('pe'+nm, 1.9, (0, -1.2, -7.4), 'escama', h, s=(1, 1.4, 0.6))
        for c in (-0.9, 0, 0.9):
            cone('garra%s%s' % (nm, c), 0.45, 0.05, 1.4, (c, -3.1, -7.5), 'chifre', h, rot=(math.radians(90), 0, 0), seg=6)
        legs.append(h)
    wings = []
    for s in (-1, 1):
        w = emp('asa%d' % s, (s*5, -1, 15), body)
        P = [(0, 0, 0), (s*9, 1, 10), (s*21, 4, 8), (s*18, 10, 0), (s*12, 13, -2), (s*5, 11, -1)]
        fan('membrana%d' % s, P, 'asa', w)
        seg('osso1%d' % s, P[0], P[1], 1.3, 1.0, 'escama', w)
        seg('osso2%d' % s, P[1], P[2], 1.0, 0.4, 'escama', w)
        for q in (P[3], P[4]): seg('dedo%d%d' % (s, q[1]), P[1], q, 0.6, 0.3, 'escama', w)
        wings.append((w, s))
    def anim(t):
        tt = 0 if t is None else t
        for w, s in wings: rest(w, dy=s*(0.15 + (0.35*math.sin(tt*2) if t is not None else 0)))
        for i, h in enumerate(legs): rest(h, dx=0 if t is None else 0.4*math.sin(tt + (0 if i in (0, 3) else math.pi)))
        rest(tail, dz=0.15*math.sin(tt) if t is not None else 0)
        rest(neck, dx=0.06*math.sin(tt*2) if t is not None else 0)
        body.location.z = 0 if t is None else 0.5*abs(math.sin(tt))
    ANIM.append(anim)

elif WHO == 'ossos':
    ELEV, FRAME, MARGIN = 24, (52, 56), 4
    body = emp('corpo', (0,0,0), root)
    robe = emp('manto', (0,0,0), body)
    cone('saia', 9.5, 5.2, 18, (0, 0, 9), 'manto', robe, seg=24)
    cone('barra', 9.9, 9.6, 1.4, (0, 0, 0.7), 'ouro', robe, seg=24)
    sph('ombros', 1, (0, 0, 18), 'manto', body, s=(8.0, 5.6, 4.0))
    box('peito', (6, 1.6, 6.5), (0, -5.0, 13.5), 'osso', body, bevel=0.6)
    for i, z in enumerate((15.2, 13.5, 11.8)):
        box('costela%d' % i, (5.4, 0.8, 0.6), (0, -5.9, z), 'olho', body, bevel=0.1)
    box('cinto', (10.6, 7.6, 1.4), (0, 0, 9.8), 'ouro', body, bevel=0.4)
    head = emp('cabeca', (0, -0.5, 25), body)
    sph('cranio', 5.4, (0, 0, 0.6), 'osso', head, s=(1, 0.95, 1))
    box('mandibula', (5.8, 4.2, 2.4), (0, -2.4, -4.0), 'osso', head, bevel=0.8)
    box('dentes', (4.4, 0.4, 0.5), (0, -4.45, -3.2), 'olho', head, bevel=0)
    for s in (-1, 1):
        sph('orbita%d' % s, 1.6, (s*2.1, -4.2, 0.4), 'olho', head, s=(1, 0.6, 1.1))
        sph('brilho%d' % s, 0.75, (s*2.1, -5.0, 0.4), 'olho_roxo', head)
    box('nariz', (0.9, 0.6, 1.2), (0, -5.1, -1.5), 'olho', head, bevel=0)
    cone('coroa', 4.6, 4.9, 2.0, (0, 0, 4.6), 'ouro', head, seg=20, caps=False)
    for i in range(7):
        a = math.radians(-90 + (i-3)*30)
        cone('ponta%d' % i, 0.8, 0.1, 2.4, (math.cos(a)*4.6, math.sin(a)*4.6, 6.6), 'ouro', head, seg=6)
    sph('gema_coroa', 0.8, (0, -4.9, 4.6), 'gema', head)
    arms = []
    for s in (-1, 1):
        a = emp('braco%d' % s, (s*7.2, 0, 18), body, rot=(0, s*(0.45 if s > 0 else 0.2), 0))
        seg('manga%d' % s, (0, 0, 0), (0, -0.5, -8), 2.6, 3.6, 'manto', a)
        sph('mao%d' % s, 1.5, (0, -0.8, -9.2), 'osso', a)
        if s > 0:
            st = emp('cajado', (0, -1.6, -9.2), a, rot=(0, -0.45, 0))
            seg('vara', (0, 0, -10), (0, 0, 20), 0.8, 0.7, 'madeira', st)
            sph('gema', 2.4, (0, 0, 22.5), 'gema', st, s=(1, 1, 1.4))
            for k in range(3):
                b = math.radians(k*120)
                seg('garra_caj%d' % k, (0, 0, 19.5), (math.cos(b)*2.2, math.sin(b)*2.2, 23.5), 0.5, 0.2, 'ouro', st)
        arms.append((a, s))
    def anim(t):
        tt = 0 if t is None else t
        for a, s in arms: rest(a, dx=0 if t is None else 0.25*math.sin(tt + (0 if s < 0 else math.pi)) * (0.4 if s > 0 else 1))
        rest(robe, dy=0 if t is None else 0.05*math.sin(tt*2))
        body.location.z = 0 if t is None else 0.6*abs(math.sin(tt))
        rest(head, dz=0 if t is None else 0.05*math.sin(tt))
    ANIM.append(anim)

else:  # raposa
    ELEV, FRAME, MARGIN = 30, (66, 50), 5
    body = emp('corpo', (0,0,0), root)
    sph('tronco', 1, (0, 2, 9.5), 'creme', body, s=(5.4, 11, 5.4))
    sph('juba', 5.8, (0, -7.5, 11), 'creme', body, lumpy=0.9, seed=3)
    head = emp('cabeca', (0, -11, 16), body)
    sph('cranio', 4.4, (0, 0, 0), 'creme', head, s=(1, 1.05, 0.9))
    seg('focinho', (0, -2.5, -1.2), (0, -8.5, -1.8), 2.4, 0.7, 'creme', head)
    sph('nariz', 0.8, (0, -8.6, -1.6), 'olho', head)
    for s in (-1, 1):
        seg('orelha%d' % s, (s*2.3, 0.5, 2.6), (s*3.6, 1.2, 8.0), 1.9, 0.2, 'creme', head)
        seg('orelhap%d' % s, (s*3.3, 1.1, 6.6), (s*3.65, 1.2, 8.3), 0.7, 0.1, 'fogo', head)
        box('olho%d' % s, (1.2, 0.8, 0.8), (s*2.0, -3.4, 0.9), 'olho_verm', head, bevel=0.15)
        seg('marca%d' % s, (s*1.9, -1.0, 2.6), (s*0.7, -3.3, 3.2), 0.5, 0.3, 'fogo', head)
    legs = []
    for nm, x, y in (('fe', -3.4, -6), ('fd', 3.4, -6), ('te', -3.4, 9), ('td', 3.4, 9)):
        h = emp('perna'+nm, (x, y, 8), body)
        seg('perna'+nm, (0, 0, 0), (0, 0, -7), 1.4, 1.0, 'creme', h)
        sph('pata'+nm, 1.3, (0, -0.6, -7.4), 'fogo', h, s=(1, 1.4, 0.6))
        legs.append(h)
    tails = []
    for i in range(9):
        yaw = math.radians(-64 + i*16); pitch = math.radians(48 + 14*math.cos((i-4)/4*math.pi/2))
        tb = emp('cauda%d' % i, (0, 11.5, 11), body, rot=(pitch*0, 0, yaw))
        tp = emp('caudap%d' % i, (0, 0, 0), tb, rot=(pitch, 0, 0))
        R = (2.4, 3.2, 3.5, 3.2, 2.6, 1.6)
        for k, r in enumerate(R):
            mat = 'fogo' if k >= 4 else 'creme'
            sph('c%d_%d' % (i, k), r, (0, 2 + k*3.6, 0.6*k*k*0.3), mat, tp, lumpy=0.4, seed=i*7+k)
        tails.append((tp, i))
    def anim(t):
        tt = 0 if t is None else t
        for tp, i in tails: rest(tp, dx=0.12*math.sin(tt*2 + i*0.7) if t is not None else 0.04*math.sin(i))
        for i, h in enumerate(legs): rest(h, dx=0 if t is None else 0.55*math.sin(tt + (0 if i in (0, 3) else math.pi)))
        body.location.z = 0 if t is None else 0.5*abs(math.sin(tt*1))
    ANIM.append(anim)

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

K = {'wyrm': 1.15, 'ossos': 1.35, 'raposa': 1.25}[WHO]
root.scale = (K, K, K)
W, H = round(FRAME[0]*K) + 12, round(FRAME[1]*K) + 8  # folga para os quadros de ação
MARGIN *= K; E = math.radians(ELEV)
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W; cam_d.clip_end = 1000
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acoes import ACOES, aplica, bracos, ombros_de, bate, lados, caudas, repoe, atrasa, entre, rastro, SUBS
for fn in ANIM: fn(None)
OMB = ombros_de(sc); root['E'] = E; root['MG'] = MARGIN; TAILS = caudas(sc); BATE = bate(sc, OMB); LADO = lados(OMB, BATE)
def quadro(t, ac, yaw):
    repoe(TAILS)
    for fn in ANIM: fn(t)
    atrasa(TAILS, ac, root); bracos(OMB, ac, LADO); aplica(root, yaw, ac, K)
for di, dn in enumerate(DIRS):
    for f in (-1, 0, 1, 2, 3) + tuple(range(4, 4 + len(ACOES))):
        ac = ACOES[f-4] if f >= 4 else None
        t = None if f < 0 or ac else f/4*2*math.pi
        quadro(t, ac, math.radians(45*di))
        setp('id'); a = rr('/tmp/_id_%s.exr' % WHO); setp('luz'); b = rr('/tmp/_luz_%s.exr' % WHO); setp('nor'); N = rr('/tmp/_nor_%s.exr' % WHO)
        idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*32-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*64-1), -1)
        res['%s_%d' % (dn, f+1)] = np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100, N[..., 0], N[..., 1], N[..., 2]], -1).astype(np.float32)
        if ac == 'S' and BATE:  # o rastro (smear): o caminho do A1 até aqui, só do braço da arma
            vis = {o: o.hide_render for o in meshes}
            for o in meshes: o.hide_render = vis[o] or o not in BATE
            setp('id'); subs = []
            for u in SUBS:
                entre(u); quadro(None, '~', math.radians(45*di)); c = rr('/tmp/_sub_%s.exr' % WHO)
                subs.append((np.where(c[..., 3] > .5, np.rint(c[..., 0]*32-1), -1), c[..., 3], np.where(c[..., 3] > .5, np.rint(c[..., 1]*64-1), -1), c[..., 2]*100))
            for o in meshes: o.hide_render = vis[o]
            res['%s_%d' % (dn, f+1)] = rastro(res['%s_%d' % (dn, f+1)], subs, UP).astype(np.float32)
bd = [k for k, v in res.items() if (lambda m: m[0].any() or m[:, 0].any() or m[:, -1].any() or m[-1].any())(v[..., 2] > .5)]
if bd: print('AVISO borda', WHO, ' '.join(sorted(bd)))
# a Raposa Anciã sai como raposaAnc.npz: raposa.npz é a Raposa Espiritual do monstros.py (antes uma apagava a outra)
np.savez_compressed(os.path.join(OUT, {'raposa': 'raposaAnc'}.get(WHO, WHO) + '.npz'), mats=np.array(MATS), **res)
print('OK', WHO, MATS, len(GRPS))
