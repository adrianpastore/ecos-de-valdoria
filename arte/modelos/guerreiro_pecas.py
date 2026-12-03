# Ecos de Valdoria - teste com Blender: o Guerreiro com peças trocáveis (3 elmos, 3 peitos, 3 armas).
# Monta o corpo e todas as peças uma vez; cada combinação liga só as peças dela.
import bpy, bmesh, math, sys, os, itertools, numpy as np
from mathutils import Vector, Euler, noise

OUT = 'render'; os.makedirs(OUT, exist_ok=True)
UP = 8; ELEV = math.radians(18)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MATS, GRPS = [], []
def mid(n):
    if n not in MATS: MATS.append(n)
    return MATS.index(n)
def gid(n):
    if n not in GRPS: GRPS.append(n)
    return GRPS.index(n)
PECA = None  # peça sendo montada agora (None = corpo)

def ob_bm(name, bm, mat, parent=None, loc=(0,0,0), rot=(0,0,0), smooth=True, grp=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob['mat'] = mid(mat); ob.location = loc; ob.rotation_euler = rot
    if parent: ob.parent = parent
    ob['grp'] = gid(grp or (parent.name if parent else 'raiz'))
    ob['peca'] = PECA or ''
    for p in me.polygons: p.use_smooth = smooth
    return ob

def sph(name, r, loc, mat, parent=None, s=(1,1,1), cut=None, lumpy=0, seed=0, grp=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    if lumpy:
        bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*noise.noise(v.co*1.2 + Vector((seed, seed*2, 0)))
    if cut: bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context='VERTS')
    return ob_bm(name, bm, mat, parent, loc, grp=grp)

def box(name, size, loc, mat, parent=None, bevel=0.0, rot=(0,0,0), grp=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.verts[:]+bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    return ob_bm(name, bm, mat, parent, loc, rot, smooth=bevel > 0, grp=grp)

def cone(name, r1, r2, h, loc, mat, parent=None, rot=(0,0,0), seg=16, caps=True, grp=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r1, radius2=r2, depth=h)
    return ob_bm(name, bm, mat, parent, loc, rot, grp=grp)

def seg(name, a, b, r1, r2, mat, parent=None, grp=None):
    a, b = Vector(a), Vector(b); d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return cone(name, r1, r2, d.length, (a+b)/2, mat, parent, rot, grp=grp)

def emp(name, loc, parent=None, rot=(0,0,0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e

root = emp('raiz', (0,0,0))
# ---------- corpo (sempre visível)
hips = []
for s in (-1, 1):
    hip = emp('quadril%d' % s, (s*1.2, 0, 3.6), root)
    box('perna%d' % s, (1.7, 1.8, 2.4), (0, 0, -1.3), 'calca', hip)
    box('bota%d' % s, (2.1, 2.6, 1.5), (0, -0.3, -2.85), 'couro', hip, bevel=0.3)
    hips.append((hip, s))
body = emp('corpo', (0,0,0), root)
box('camisa', (5.0, 3.3, 3.6), (0, 0, 5.4), 'calca', body, bevel=0.6)
arms = {}
for s in (-1, 1):
    sh = emp('ombro%d' % s, (s*3.2, 0, 6.7), body)
    seg('braco%d' % s, (0, 0, 0), (0, 0, -3.0), 0.75, 0.7, 'pele', sh)
    sph('mao%d' % s, 0.85, (0, 0, -3.2), 'pele', sh)
    arms[s] = sh
head = emp('cabeca', (0, 0, 10.3), body)
sph('rosto', 2.9, (0, -0.35, -0.3), 'pele', head, s=(1, 1, 0.95))
for s in (-1, 1): box('olho%d' % s, (0.6, 0.4, 0.9), (s*1.1, -3.0, -0.6), 'olho', head)
hand = emp('mao_arma', (0.3, -0.9, -3.2), arms[1], rot=(math.radians(-20), math.radians(20), 0))
cape_e = emp('capa_piv', (0, 1.6, 7.0), body)

# ---------- elmos
PECA = 'elmo0'  # capuz de couro
sph('capuz', 3.35, (0, 0.15, 0.2), 'couro', head, s=(1.05, 1.05, 1.0), cut=lambda c: c.y < -0.3 and c.z < 1.9 and abs(c.x) < 2.75)
cone('gola', 3.0, 3.9, 1.4, (0, 0.6, -3.2), 'couro', head, seg=20)
seg('ponta_capuz', (0, 2.2, 2.0), (0, 4.2, 0.6), 1.3, 0.2, 'couro', head)
PECA = 'elmo1'  # elmo de aço
sph('elmo', 3.2, (0, 0.1, 0.35), 'aco', head, s=(1.04, 1, 0.95), cut=lambda c: c.z < (-1.8 if c.y > 0.6 else 0.6))
cone('aba', 3.35, 3.35, 0.5, (0, 0.1, 0.85), 'aco_esc', head)
box('nasal', (0.5, 0.5, 1.4), (0, -3.25, 0.2), 'aco', head)
PECA = 'elmo2'  # elmo cornudo de placas, com penacho
sph('elmo_fechado', 3.4, (0, 0, 0.1), 'aco', head, s=(1.02, 1.02, 1.08))
box('viseira', (3.8, 0.6, 0.55), (0, -3.35, -0.2), 'olho', head)
box('faixa', (0.7, 0.6, 3.8), (0, -3.2, 1.6), 'ouro', head, bevel=0.15)
for s in (-1, 1):
    pts = [(s*2.8, 0, 1.4), (s*4.4, 0.2, 2.6), (s*5.2, 0.4, 4.6), (s*5.0, 0.6, 6.4)]
    for i in range(3): seg('chifre%d%d' % (s, i), pts[i], pts[i+1], 0.9-i*0.28, 0.62-i*0.28 if i < 2 else 0.05, 'chifre', head)
for i, (y, z) in enumerate(((0.8, 3.8), (1.9, 4.2), (3.0, 3.9), (3.9, 3.0), (4.4, 1.8))):
    sph('pluma%d' % i, 1.3 - i*0.08, (0, y, z), 'capa', head, lumpy=0.25, seed=i)

# ---------- peitos
PECA = 'peito0'  # gibão de couro (braços de fora)
box('gibao', (5.5, 3.7, 3.8), (0, 0, 5.4), 'couro', body, bevel=0.6)
box('cinto0', (5.7, 3.9, 0.8), (0, 0, 4.3), 'couro_esc', body, bevel=0.2)
box('laco', (0.5, 0.3, 2.4), (0, -1.9, 6.0), 'couro_esc', body)
for s in (-1, 1):
    seg('pulseira%d' % s, (0, 0, -2.0), (0, 0, -2.8), 0.85, 0.85, 'couro_esc', arms[s])
PECA = 'peito1'  # cota de malha
box('tronco', (5.4, 3.6, 3.8), (0, 0, 5.4), 'malha', body, bevel=0.6)
box('saia', (5.0, 3.4, 1.4), (0, 0, 3.6), 'malha', body, bevel=0.4)
box('cinto1', (5.6, 3.8, 0.8), (0, 0, 4.3), 'couro', body, bevel=0.2)
box('fivela', (1.0, 0.4, 0.9), (0, -1.95, 4.3), 'ouro', body)
for s in (-1, 1):
    sph('ombreira%d' % s, 1.2, (0, 0, 0.3), 'aco', arms[s], s=(1.1, 1.1, 0.8))
    seg('manga%d' % s, (0, 0, 0.2), (0, 0, -2.4), 0.95, 0.85, 'malha', arms[s])
PECA = 'peito2'  # armadura de placas com capa
box('peitoral', (5.8, 3.9, 4.0), (0, 0, 5.5), 'aco', body, bevel=0.9)
box('tabardo', (2.4, 0.4, 3.6), (0, -2.0, 3.9), 'capa', body, bevel=0.1)
box('borda', (6.0, 4.1, 0.6), (0, 0, 7.3), 'ouro', body, bevel=0.2)
box('cinto2', (6.0, 4.1, 0.8), (0, 0, 4.2), 'aco_esc', body, bevel=0.2)
box('fivela2', (1.2, 0.4, 1.0), (0, -2.1, 4.2), 'ouro', body)
for s in (-1, 1):
    for i, (r, z) in enumerate(((1.9, 0.6), (1.6, -0.3), (1.3, -1.1))):
        sph('placa%d%d' % (s, i), r, (s*0.3, 0, z), 'aco', arms[s], s=(1.15, 1.15, 0.55))
    cone('aro%d' % s, 2.05, 2.05, 0.35, (s*0.3, 0, 0.95), 'ouro', arms[s], seg=20)
    seg('manopla%d' % s, (0, 0, -1.6), (0, 0, -3.0), 0.95, 1.05, 'aco', arms[s])
bmc = bmesh.new()
rows = 6; cols = 7
V = [[bmc.verts.new(((c/(cols-1)-0.5)*(5.4 + r*0.5), 0.25*r*r/rows + 0.3*math.cos((c/(cols-1)-0.5)*math.pi), -r*1.15))
      for c in range(cols)] for r in range(rows)]
for r in range(rows-1):
    for c in range(cols-1): bmc.faces.new((V[r][c], V[r][c+1], V[r+1][c+1], V[r+1][c]))
ob_bm('capa', bmc, 'capa', cape_e)

# ---------- armas (na mão direita da tela)
PECA = 'arma0'  # espada curta
box('lamina0', (1.3, 0.5, 6.0), (0, 0, 4.1), 'lamina', hand)
box('ponta0', (0.7, 0.5, 0.8), (0, 0, 7.4), 'lamina', hand)
box('guarda0', (3.0, 0.8, 0.6), (0, 0, 0.9), 'ouro', hand, bevel=0.15)
seg('cabo0', (0, 0, 0.6), (0, 0, -0.8), 0.35, 0.35, 'couro', hand)
sph('pomo0', 0.5, (0, 0, -0.9), 'ouro', hand)
PECA = 'arma1'  # machado de guerra
seg('cabo1', (0, 0, -2.2), (0, 0, 8.6), 0.42, 0.38, 'madeira', hand)
for s in (-1, 1):
    bmx = bmesh.new(); pts = []
    for k in range(9):
        a = math.radians(-70 + k*17.5); pts.append(bmx.verts.new((s*(0.4 + 3.4*math.cos(a)), 0, 6.8 + 3.0*math.sin(a))))
    c0 = bmx.verts.new((s*0.3, 0, 6.8)); geo = [c0] + pts
    for k in range(8): bmx.faces.new((c0, pts[k], pts[k+1]) if s > 0 else (c0, pts[k+1], pts[k]))
    ex = bmesh.ops.extrude_face_region(bmx, geom=bmx.faces[:])
    for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y += 0.6
    for v in bmx.verts: v.co.y -= 0.3
    ob_bm('lamina_mach%d' % s, bmx, 'lamina', hand, smooth=False)
box('nucleo', (1.0, 0.9, 1.8), (0, 0, 6.8), 'aco_esc', hand, bevel=0.15)
sph('ponta1', 0.5, (0, 0, 8.8), 'aco_esc', hand)
PECA = 'arma2'  # montante épico
box('lamina2', (2.0, 0.55, 10.5), (0, 0, 6.7), 'lamina_ep', hand, bevel=0.1)
box('canal', (0.5, 0.6, 8.5), (0, 0, 6.2), 'runa', hand)
box('ponta2', (1.1, 0.55, 1.1), (0, 0, 12.3), 'lamina_ep', hand)
for s in (-1, 1): seg('asa_guarda%d' % s, (0, 0, 1.2), (s*2.8, 0, 2.1), 0.65, 0.25, 'ouro', hand)
box('guarda2', (2.2, 1.0, 0.8), (0, 0, 1.1), 'ouro', hand, bevel=0.2)
seg('cabo2', (0, 0, 0.8), (0, 0, -1.4), 0.38, 0.38, 'couro_esc', hand)
sph('pomo2', 0.75, (0, 0, -1.6), 'gema', hand)
PECA = None

# ---------- render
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

W, H = 32, 30
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
look = Vector((0, 0, (H/2 - 3.0)/math.cos(ELEV)))
cam.location = look + Vector((0, -math.cos(ELEV), math.sin(ELEV)))*80; cam.rotation_euler = (math.pi/2 - ELEV, 0, 0)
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

def pose(t):
    for hip, s in hips: hip.rotation_euler = (0 if t is None else 0.55*math.sin(t + (0 if s < 0 else math.pi)), 0, 0)
    for s, sh in arms.items():
        sh.rotation_euler = (0 if t is None else 0.45*math.sin(t + (math.pi if s < 0 else 0))*(0.5 if s > 0 else 1), s*0.18, 0)
    cape_e.rotation_euler = (0.08 + (0 if t is None else 0.18 + 0.08*math.sin(t*2)), 0, 0)
    body.location.z = 0 if t is None else 0.35*abs(math.sin(t))

def setcombo(e, p, a):
    on = {'elmo%d' % e, 'peito%d' % p, 'arma%d' % a}
    for o in meshes: o.hide_render = bool(o['peca']) and o['peca'] not in on

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']; res = {}
for e, p, a in itertools.product(range(3), range(3), range(3)):
    setcombo(e, p, a)
    frames = (-1, 0, 1, 2, 3) if e == p == a else (-1,)
    for di, dn in enumerate(DIRS):
        root.rotation_euler = (0, 0, math.radians(45*di))
        for f in frames:
            pose(None if f < 0 else f/4*2*math.pi)
            setp('id'); A = rr('/tmp/_id.exr'); setp('luz'); B = rr('/tmp/_luz.exr')
            idm = np.where(A[..., 3] > .5, np.rint(A[..., 0]*32-1), -1); gm = np.where(A[..., 3] > .5, np.rint(A[..., 1]*64-1), -1)
            res['e%dp%da%d_%s_%d' % (e, p, a, dn, f+1)] = np.stack([idm, B[..., 0], A[..., 3], gm, A[..., 2]*100], -1).astype(np.float16)
np.savez_compressed(os.path.join(OUT, 'equip.npz'), mats=np.array(MATS), **res)
print('OK', MATS, len(res))
