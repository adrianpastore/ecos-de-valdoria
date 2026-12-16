# Ecos de Valdoria - efeitos das habilidades no Blender (passo 2 do plano de 10/12/2026: melhorar a arte).
# Magias brilham: o orbe de magia, a explosão e o corte são formas que emitem luz (a força da luz de cada parte vira o tom);
# o resultado sai em tons de cinza com transparência e o jogo pinta com a cor de cada habilidade (efeitos.js, js/46).
# A flecha é um objeto de verdade (madeira, ponta de ferro, penas), em pixel art com contorno, em 16 ângulos.
# Uso (a partir de arte/):  python3 modelos/efeitos.py   ->  render/efeitos.npz
# 1 unidade = 1 pixel do mundo; o render tem 8 px por unidade e cai para 2 (o dobro de detalhe do jogo).
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = 'render'; os.makedirs(OUT, exist_ok=True)
UP = 8
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 1; sc.cycles.transparent_max_bounces = 32; sc.cycles.filter_width = 0.01; sc.render.film_transparent = True
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new('mundo'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']; bg.inputs['Strength'].default_value = 0
cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.sensor_fit = 'HORIZONTAL'; cam_d.clip_end = 1000
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam

def camera(w, h, elev, alvo=(0, 0, 0)):
    cam_d.ortho_scale = w; sc.render.resolution_x = w*UP; sc.render.resolution_y = h*UP
    e = math.radians(elev); cam.rotation_euler = (math.pi/2 - e, 0, 0)
    cam.location = Vector(alvo) + Vector((0, -math.cos(e), math.sin(e)))*80
EMS = {}
def luz(s):
    """material que só emite luz branca com a força s (0 a 1)"""
    k = round(s, 3)
    if k in EMS: return EMS[k]
    m = bpy.data.materials.new('e%.3f' % k); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    # luz que soma: emissão sobre superfície transparente, então as partes se somam como brilho (e não se tapam)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = k; e.inputs['Color'].default_value = (1, 1, 1, 1)
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(t.outputs[0], ad.inputs[1])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ad.outputs[0], o.inputs[0]); EMS[k] = m; return m
def obj(nome, bm, s, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    me.materials.append(luz(s)); return o
def bola(nome, r, s, loc, lumpy=0, seed=0, esc=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    if lumpy:
        bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*r*noise.noise(v.co*(1.4/r) + Vector((seed, seed*1.7, seed*.3)))
    for v in bm.verts: v.co = Vector((v.co.x*esc[0], v.co.y*esc[1], v.co.z*esc[2]))
    return obj(nome, bm, s, loc)
def arco(nome, R, a0, a1, w0, w1, s, plano='xz', n=24, esp=0.6):
    """faixa curva (crescente): raio R, do ângulo a0 ao a1, largura de w0 a w1"""
    bm = bmesh.new(); V = []
    for i in range(n + 1):
        t = i/n; a = a0 + (a1 - a0)*t; w = w0 + (w1 - w0)*t
        for rr in (R - w/2, R + w/2):
            c, d = rr*math.cos(a), rr*math.sin(a)
            for e in (-esp/2, esp/2):
                V.append(bm.verts.new((c, e, d) if plano == 'xz' else (c, d, e)))
    for i in range(n):
        q = [V[(i + j)*4 + k] for j in (0, 1) for k in range(4)]
        for f in ((0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4), (2, 6, 7, 3)): bm.faces.new([q[x] for x in f])
    return obj(nome, bm, s)
def limpa():
    for o in [o for o in sc.objects if o.type == 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
def rr():
    sc.render.filepath = '/tmp/_ef.exr'; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load('/tmp/_ef.exr'); a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
    bpy.data.images.remove(img); os.remove('/tmp/_ef.exr'); return a
def borra(v, r):
    for _ in range(2):
        for ax in (0, 1):
            p = np.pad(v, [(r, r) if i == ax else (0, 0) for i in (0, 1)], mode='constant'); c = np.cumsum(p, axis=ax)
            c = np.insert(c, 0, 0, axis=ax); v = (np.take(c, range(2*r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2*r - 1), axis=ax))/(2*r + 1)
    return v
def brilho(a, halo=0.55):
    """render de luz -> tons do efeito (2 px por unidade): canal 0 = claridade (0 a 1), canal 1 = opacidade"""
    h, w = a.shape[0]//4, a.shape[1]//4
    v = np.clip(a[..., 0], 0, 1.5).reshape(h, 4, w, 4).mean((1, 3))
    g = np.maximum(v, borra(v, 2)*halo*1.6)
    nv = np.digitize(g, [0.07, 0.22, 0.5, 0.8])  # 0 nada, 1 aura, 2 cor, 3 claro, 4 branco
    L = np.array([0, 0, 0, .45, 1.0])[nv]; A = np.array([0, .42, .9, 1, 1])[nv]
    return np.stack([L, A], -1).astype(np.float16)
res = {}

# ----- orbe de magia (o disparo do Mago e das habilidades): núcleo, 3 fitas girando e faíscas; 4 quadros
camera(16, 16, 10)
for f in range(4):
    limpa(); bola('nucleo', 2.0, 1.0, (0, 0, 0), lumpy=0.12, seed=f)
    bola('casca', 3.0, 0.16, (0, 0.6, 0), lumpy=0.2, seed=f + 5)
    for k in range(3):
        a0 = math.radians(f*30 + k*120)
        o = arco('fita%d' % k, 4.2, a0, a0 + math.radians(110), 0.2, 1.3, 0.6, plano='xy', n=16, esp=0.5)
        o.rotation_euler = Euler((math.radians(60 + 25*k), math.radians(20*k), 0))
    for k in range(5):
        a = math.radians(f*25 + k*72); bola('fagulha%d' % k, 0.45, 0.9, (5.6*math.cos(a), 0, 5.6*math.sin(a)*0.8))
    res['orbe_%d' % f] = brilho(rr())

# ----- explosão (círculo de dano, golpe de chefe): bola de fogo que cresce e se desfaz, com pedaços voando; 7 quadros
camera(64, 44, 50, (0, 0, 4))
for f in range(7):
    limpa(); t = f/6.0; R = 5 + 15*t**0.6
    forca = (1 - t)**1.3
    for k in range(7):  # bolos de fogo em volta do centro, mais fracos com o tempo; somados, o miolo brilha mais
        a = math.radians(k*51 + 20*f); dd = 0 if k == 0 else R*0.45
        r = R*(0.62 if k == 0 else 0.42)*(0.9 + 0.2*noise.noise(Vector((k, f, 0.3))))
        if forca > 0.04: bola('fogo%d' % k, r, 0.22*forca + 0.03, (dd*math.cos(a), dd*math.sin(a), R*0.4 + (k % 3)*0.8), lumpy=0.35, seed=f + k*3, esc=(1, 1, 0.75))
    if t < 0.5: bola('miolo', R*0.4, 0.9*(1 - 2*t), (0, 0, R*0.4), lumpy=0.25, seed=f + 9, esc=(1, 1, 0.75))
    if t > 0.5: arco('anel', R*1.1, 0, 2*math.pi, 1.2, 1.2, 0.18*(1.2 - t), plano='xy', n=40, esp=0.4)
    for k in range(10):
        a = math.radians(k*36 + 11*(k % 3)); d = 6 + 24*t*(0.8 + 0.4*(k % 2)); z = 1 + 9*t - 10*t*t
        if t > 0: bola('pedaco%d' % k, 0.9 - 0.4*t, 0.9*(1 - t) + 0.15, (d*math.cos(a), d*math.sin(a), max(0.5, z)))
    res['boom_%d' % f] = brilho(rr(), 0.7)

# ----- corte (golpe básico e golpes únicos): lua crescente que varre de cima para baixo, virada para a direita; 5 quadros
camera(36, 36, 0)
for f in range(5):
    limpa()
    s = [1.0, 1.0, 0.95, 0.75, 0.45][f]; larg = [2.2, 3.2, 3.6, 2.6, 1.4][f]
    a1 = 1.4; a0 = a1 - [0.6, 1.5, 2.4, 2.8, 2.9][f]  # do alto (a1) para baixo, a ponta vai na frente
    arco('rastro', 12, a1, a0, 0.3, larg, s*0.5, n=28, esp=0.4)
    arco('fio', 12.6, a1 - 0.2*(a1 - a0), a0, 0.2, larg*0.45, s, n=24, esp=0.5)
    res['corte_%d' % f] = brilho(rr(), 0.5)
print('brilho ok', flush=True)

# ----- flecha: objeto de verdade, passes de ID e de luz como os outros desenhos (pixelar.py), 16 ângulos
MATS = []
def mid(n):
    if n not in MATS: MATS.append(n)
    return MATS.index(n)
limpa()
def peca(nome, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = obj(nome, bm, 1); o['mat'] = mid(mat); o.location = loc; o.rotation_euler = rot; return o
def cone_bm(r1, r2, h, seg=10):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h); return bm
piv = bpy.data.objects.new('flecha', None); sc.collection.objects.link(piv)
for o in (peca('haste', cone_bm(0.5, 0.5, 10), 'madeira_cl', (0, 0, 0), (0, math.pi/2, 0)),
          peca('ponta', cone_bm(1.1, 0.02, 2.6, 4), 'aco', (6.2, 0, 0), (0, math.pi/2, 0)),
          peca('pena1', cone_bm(0.05, 1.0, 2.6, 3), 'pluma', (-4.0, 0, 0.45), (0, math.pi/2, 0)),
          peca('pena2', cone_bm(0.05, 1.0, 2.6, 3), 'asa_br', (-4.0, 0, -0.45), (0, math.pi/2, 0))):
    o.parent = piv
meshes = [o for o in sc.objects if o.type == 'MESH']
def mk_id(i):
    m = bpy.data.materials.new('id%d' % i); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = ((i + 1)/32.0, 1/64.0, 0.5, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
DF = bpy.data.materials.new('luz'); DF.use_nodes = True; nt = DF.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
sun_d = bpy.data.lights.new('sol', 'SUN'); sun_d.energy = 2.6; sun = bpy.data.objects.new('sol', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(40), math.radians(-35), math.radians(-20)))
IDM = {o.name: mk_id(o['mat']) for o in meshes}
def setp(p):
    for o in meshes: o.data.materials[0] = IDM[o.name] if p == 'id' else DF
    bg.inputs['Strength'].default_value = 0 if p == 'id' else 1; bg.inputs['Color'].default_value = (0.32, 0.32, 0.34, 1); sun.hide_render = p == 'id'
camera(16, 16, 0)
for k in range(16):
    piv.rotation_euler = (0, -math.radians(22.5*k), 0)  # ângulo na tela, de 0 (para a direita) girando no sentido do relógio... para cima
    setp('id'); a = rr(); setp('luz'); b = rr()
    idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*32 - 1), -1); gm = np.where(a[..., 3] > .5, 0, -1)
    res['flecha_%d' % k] = np.stack([idm, b[..., 0], a[..., 3], gm, np.zeros_like(idm)], -1).astype(np.float16)
np.savez_compressed(os.path.join(OUT, 'efeitos.npz'), mats=np.array(MATS), **res)
print('OK efeitos', len(res), MATS)
