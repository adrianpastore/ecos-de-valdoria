# Ecos de Valdoria - teste com Blender: modela o Guerreiro e o Lobo com peças simples,
# renderiza 8 direções x (parado + 4 passos) em dois passes: ID de material e luz.
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler

OUT = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else 'render'
WHO = sys.argv[sys.argv.index('--who')+1] if '--who' in sys.argv else 'hero'
os.makedirs(OUT, exist_ok=True)
ELEV = math.radians(18 if WHO == 'hero' else 30)  # câmera de cima, 3/4 como o jogo
UP = 8                   # render 8x maior que o sprite final

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
reset()
sc = bpy.context.scene
MATS = []  # nomes de material, índice = ID
GRPS = []
def grp_id(n):
    if n not in GRPS: GRPS.append(n)
    return GRPS.index(n)
def mat_id(name):
    if name not in MATS: MATS.append(name)
    return MATS.index(name)

def obj_from_bm(name, bm, mat, parent=None, loc=(0,0,0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob['mat'] = mat_id(mat); ob.location = loc
    if parent: ob.parent = parent
    ob['grp'] = grp_id(parent.name if parent else 'raiz')
    for p in me.polygons: p.use_smooth = True
    return ob

def box(name, size, loc, mat, parent=None, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.verts[:]+bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    ob = obj_from_bm(name, bm, mat, parent, loc)
    for p in ob.data.polygons: p.use_smooth = bevel > 0
    return ob

def sphere(name, r, loc, mat, parent=None, scale=(1,1,1), cut=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*scale[0], v.co.y*scale[1], v.co.z*scale[2]))
    if cut:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context='VERTS')
    return obj_from_bm(name, bm, mat, parent, loc)

def cyl(name, r1, r2, h, loc, mat, parent=None, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r1, radius2=r2, depth=h)
    ob = obj_from_bm(name, bm, mat, parent, loc); ob.rotation_euler = rot
    return ob

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

root = empty('raiz', (0,0,0))
LIMBS = {}
SPLAY = {}  # nome -> (empty, eixo, amplitude, fase)

if WHO == 'hero':
    # ----- Guerreiro (1 unidade = 1 pixel do sprite final), olhando para -Y (para a câmera)
    for side, s in (('E', -1), ('D', 1)):
        hip = empty('quadril'+side, (s*1.2, 0, 3.6), root)
        box('perna'+side, (1.7, 1.8, 2.4), (0, 0, -1.3), 'calca', hip)
        box('bota'+side, (2.1, 2.6, 1.5), (0, -0.3, -2.85), 'couro', hip, bevel=0.3)
        LIMBS['quadril'+side] = (hip, 0, 0.55, 0 if s < 0 else math.pi)
    body = empty('corpo', (0, 0, 0), root)
    box('tronco', (5.4, 3.6, 3.8), (0, 0, 5.4), 'malha', body, bevel=0.6)
    box('saia', (5.0, 3.4, 1.4), (0, 0, 3.6), 'malha', body, bevel=0.4)
    box('cinto', (5.6, 3.8, 0.8), (0, 0, 4.3), 'couro', body, bevel=0.2)
    box('fivela', (1.0, 0.4, 0.9), (0, -1.95, 4.3), 'ouro', body)
    for side, s in (('E', -1), ('D', 1)):
        sh = empty('ombro'+side, (s*3.3, 0, 6.7), body)
        sphere('ombreira'+side, 1.2, (0, 0, 0.3), 'aco', sh, scale=(1.1, 1.1, 0.8))
        cyl('braco'+side, 0.85, 0.75, 3.0, (0, 0, -1.6), 'malha', sh)
        sphere('mao'+side, 0.85, (0, 0, -3.2), 'pele', sh)
        LIMBS['ombro'+side] = (sh, 0, 0.45, math.pi if s < 0 else 0); SPLAY[sh.name] = s*0.18
        if s > 0:  # espada na mão direita da tela
            sw = empty('espada', (0.3, -0.9, -3.2), sh); sw.rotation_euler = (math.radians(-20), math.radians(20), 0)
            box('lamina', (1.3, 0.5, 7.0), (0, 0, 4.6), 'lamina', sw)
            box('ponta', (0.7, 0.5, 0.8), (0, 0, 8.4), 'lamina', sw)
            box('guarda', (3.0, 0.8, 0.6), (0, 0, 0.9), 'ouro', sw, bevel=0.15)
            cyl('cabo', 0.35, 0.35, 1.6, (0, 0, 0), 'couro', sw)
            sphere('pomo', 0.5, (0, 0, -0.9), 'ouro', sw)
    head = empty('cabeca', (0, 0, 10.3), body)
    sphere('rosto', 2.9, (0, -0.35, -0.3), 'pele', head, scale=(1, 1.0, 0.95))
    sphere('elmo', 3.2, (0, 0.1, 0.35), 'aco', head, scale=(1.04, 1.0, 0.95),
           cut=lambda c: c.z < (-1.8 if c.y > 0.6 else 0.6))
    cyl('aba', 3.35, 3.35, 0.5, (0, 0.1, 0.85), 'aco_esc', head)
    box('nasal', (0.5, 0.5, 1.4), (0, -3.25, 0.2), 'aco', head)
    for s in (-1, 1):
        box('olho', (0.6, 0.4, 0.9), (s*1.1, -3.0, -0.6), 'olho', head)
    BOB = 0.35
    FRAME = (24, 22)
else:
    # ----- Lobo Cinzento: corpo ao longo de Y, cabeça em -Y
    body = empty('corpo', (0, 0, 0), root)
    sphere('tronco', 1, (0, 0.6, 4.3), 'pelo', body, scale=(2.3, 5.0, 2.2))
    sphere('peito', 1, (0, -2.6, 4.0), 'pelo_claro', body, scale=(2.0, 1.8, 2.0))
    sphere('lombo', 1, (0, 0.6, 5.2), 'pelo_esc', body, scale=(1.7, 4.4, 1.2))
    head = empty('cabeca', (0, -4.6, 6.0), body)
    sphere('cranio', 2.2, (0, 0, 0), 'pelo', head, scale=(1.0, 1.05, 0.95))
    box('focinho', (1.7, 2.6, 1.4), (0, -2.3, -0.6), 'pelo_claro', head, bevel=0.5)
    sphere('nariz', 0.5, (0, -3.6, -0.2), 'olho', head)
    for s in (-1, 1):
        cyl('orelha', 0.8, 0.05, 2.0, (s*1.2, 0.3, 2.2), 'pelo_esc', head, rot=(math.radians(-10), math.radians(s*15), 0))
        box('olho', (0.6, 0.4, 0.5), (s*0.95, -1.95, 0.5), 'olho_am', head)
    tail = empty('cauda', (0, 5.2, 5.0), body); tail.rotation_euler = (math.radians(-55), 0, 0)
    cyl('rabo', 0.9, 0.2, 4.2, (0, 0, 2.0), 'pelo_esc', tail)
    LIMBS['cauda'] = (tail, 1, 0.35, 0)
    for nm, x, y, ph in (('pFE', -1.3, -2.6, 0), ('pFD', 1.3, -2.6, math.pi),
                         ('pTE', -1.3, 3.4, math.pi), ('pTD', 1.3, 3.4, 0)):
        hip = empty(nm, (x, y, 4.0), body)
        cyl('perna'+nm, 0.75, 0.55, 3.8, (0, 0, -1.9), 'pelo', hip)
        sphere('pata'+nm, 0.65, (0, -0.3, -3.8), 'pelo_esc', hip, scale=(1, 1.3, 0.6))
        LIMBS[nm] = (hip, 0, 0.6, ph)
    BOB = 0.3
    FRAME = (26, 20)

# ----- materiais: passe de ID (emissão) e passe de luz (difuso branco)
def mk_emit(i, g):
    m = bpy.data.materials.new('id%d_%d' % (i, g)); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    cc = nt.nodes.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = (i+1)/32.0; cc.inputs[1].default_value = (g+1)/32.0
    cd = nt.nodes.new('ShaderNodeCameraData'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.01
    nt.links.new(cd.outputs['View Z Depth'], mt.inputs[0]); nt.links.new(mt.outputs[0], cc.inputs[2])
    nt.links.new(cc.outputs[0], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
def mk_diff():
    m = bpy.data.materials.new('luz'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (1, 1, 1, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0]); return m
EM = {}; DF = mk_diff()
meshes = [o for o in sc.objects if o.type == 'MESH']
# passe do relevo: a normal de cada ponto, vista pela câmera (x direita, y cima, z para a tela), guardada como cor
NM = bpy.data.materials.new('nor'); NM.use_nodes = True; _nt = NM.node_tree
for _n in list(_nt.nodes): _nt.nodes.remove(_n)
_g = _nt.nodes.new('ShaderNodeNewGeometry'); _vt = _nt.nodes.new('ShaderNodeVectorTransform'); _vt.vector_type = 'NORMAL'; _vt.convert_from = 'WORLD'; _vt.convert_to = 'CAMERA'
_ma = _nt.nodes.new('ShaderNodeVectorMath'); _ma.operation = 'MULTIPLY_ADD'; _ma.inputs[1].default_value = (0.5, 0.5, 0.5); _ma.inputs[2].default_value = (0.5, 0.5, 0.5)
_e = _nt.nodes.new('ShaderNodeEmission'); _o = _nt.nodes.new('ShaderNodeOutputMaterial')
_nt.links.new(_g.outputs['Normal'], _vt.inputs[0]); _nt.links.new(_vt.outputs[0], _ma.inputs[0]); _nt.links.new(_ma.outputs[0], _e.inputs['Color']); _nt.links.new(_e.outputs[0], _o.inputs[0])
def set_pass(p):
    for o in meshes:
        o.data.materials.clear(); k = (o['mat'], o['grp'])
        if k not in EM: EM[k] = mk_emit(*k)
        o.data.materials.append(EM[k] if p == 'id' else NM if p == 'nor' else DF)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0 if p in ('id', 'nor') else 1
    sun.hide_render = p in ('id', 'nor')

# ----- câmera ortográfica, luz do alto à esquerda, mundo cinza (sombra não fica preta)
W, H = FRAME[0] + 10, FRAME[1] + 8  # folga para os quadros de ação (golpe e queda)
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
vc = H/2 - (2.2 if WHO == 'hero' else 3.6)  # pés a 1,6 px da borda de baixo
look = Vector((0, 0, vc/math.cos(ELEV)))
dirv = Vector((0, -math.cos(ELEV), math.sin(ELEV)))
cam.location = look + dirv*60
cam.rotation_euler = (math.pi/2 - ELEV, 0, 0)
sun_d = bpy.data.lights.new('sol', 'SUN'); sun_d.energy = 2.6; sun_d.angle = 0
sun = bpy.data.objects.new('sol', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(40), math.radians(-35), math.radians(-20)))
sc.world = bpy.data.worlds.new('mundo'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.32, 0.32, 0.34, 1)

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; sc.cycles.diffuse_bounces = 1
sc.cycles.filter_width = 0.01
sc.render.film_transparent = True
sc.render.resolution_x = W*UP; sc.render.resolution_y = H*UP; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
sc.view_settings.view_transform = 'Standard'

# a cauda atrasa (etapa 6): andando, meio quadro depois do corpo; nos golpes, fica para trás (deitada) ou vai para a frente
CAUDA_L = {'A1': 0.3, 'S': -0.6, 'A2': -0.42, 'H': 0.38}
def pose(f, ac=None):
    t = f/4*2*math.pi if f >= 0 else None
    for nm, (e, ax, amp, ph) in LIMBS.items():
        r = list(e.rotation_euler) if nm == 'cauda' else [0, 0, 0]
        if nm == 'cauda': r = [math.radians(-55) + (0 if t is None else 0.25*math.cos(t*2)) + CAUDA_L.get(ac, 0), 0, 0]
        elif t is not None: r[ax] = amp*math.sin(t + ph)
        r[1] += SPLAY.get(e.name, 0)
        e.rotation_euler = r
    body.location.z = 0 if t is None else BOB*abs(math.sin(t))

def render_arr(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path); a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
    bpy.data.images.remove(img); os.remove(path); return a

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']
res = {}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from acoes import ACOES, aplica  # o lobo não tem braços: o S dele é o corpo esticado, sem rastro
root['E'] = ELEV; root['MG'] = 2.2 if WHO == 'hero' else 3.6
for di, dn in enumerate(DIRS):
    for f in (-1, 0, 1, 2, 3) + tuple(range(4, 4 + len(ACOES))):
        ac = ACOES[f-4] if f >= 4 else None
        pose(-1 if ac else f, ac); aplica(root, math.radians(45*di), ac)
        set_pass('id'); a = render_arr('/tmp/_id_%s.exr' % WHO)
        set_pass('luz'); b = render_arr('/tmp/_luz_%s.exr' % WHO)
        set_pass('nor'); N = render_arr('/tmp/_nor_%s.exr' % WHO)
        idm = np.where(a[..., 3] > 0.5, np.rint(a[..., 0]*32 - 1), -1).astype(np.int16)
        gm = np.where(a[..., 3] > 0.5, np.rint(a[..., 1]*32 - 1), -1).astype(np.float32)
        res['%s_%d' % (dn, f+1)] = np.stack([idm.astype(np.float32), b[..., 0], a[..., 3], gm, a[..., 2]*100, N[..., 0], N[..., 1], N[..., 2]], -1)
np.savez_compressed(os.path.join(OUT, WHO + '.npz'), mats=np.array(MATS), **res)
print('OK', WHO, MATS)
