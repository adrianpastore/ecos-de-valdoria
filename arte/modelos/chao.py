# Ecos de Valdoria - texturas do chão no Blender (visual novo, chão de verdade).
# Uso (a partir de arte/):  python3 modelos/chao.py            -> img/arte/chao.js
# Cada textura é um pedaço de 64×64 pixels do mundo (4×4 tiles) que se repete sem emenda, visto de cima, com o dobro de detalhe
# (128×128). Não guarda cores: cada pixel guarda um "tom" (0 a 5 = do mais escuro ao mais claro da paleta do tema; 6 em diante,
# enfeites com cor fixa). O jogo (39) pinta os tons com as cores do tema daquele tile (GP, PC, WC do 01), então a mesma textura
# serve para a floresta, o pântano, a serra... e o chão novo continua combinando com o minimapa e com o desenho antigo.
import bpy, bmesh, math, sys, os, random, json, base64, io, numpy as np
from mathutils import Vector, Euler, noise
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, UP, F = 64, 8, 2           # tamanho do pedaço (mundo), supersample, dobro de detalhe
N = S*F                        # pixels da textura
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MATS = []
def mid(n):
    if n not in MATS: MATS.append(n)
    return MATS.index(n)
def ob_bm(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob['mat'] = mid(mat); ob.location = loc; ob.rotation_euler = rot
    for p in me.polygons: p.use_smooth = smooth
    return ob
def sph(name, r, loc, mat, s=(1, 1, 1), rot=(0, 0, 0), sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    return ob_bm(name, bm, mat, loc, rot)
def chao(mat, amp, freq, seed):
    """plano do chão com relevo suave (manchas de luz e sombra), periódico em 64"""
    bm = bmesh.new(); n = 48
    vs = [[bm.verts.new((x*S/n - 0, y*S/n - 0, 0)) for x in range(n + 1)] for y in range(n + 1)]
    for y in range(n):
        for x in range(n): bm.faces.new((vs[y][x], vs[y][x + 1], vs[y + 1][x + 1], vs[y + 1][x]))
    r = random.Random(seed); ondas = [(r.randint(-freq - 1, freq + 1), r.randint(-freq - 1, freq + 1), r.random()*6.28, r.uniform(.4, 1)) for _ in range(9)]
    ondas = [o for o in ondas if o[0] or o[1]]
    for v in bm.verts:   # ruído periódico: soma de ondas com frequências inteiras (repete no tamanho do pedaço) em direções sorteadas
        a, b = 2*math.pi*v.co.x/S, 2*math.pi*v.co.y/S
        v.co.z = amp*sum(w*math.sin(fx*a + fy*b + ph) for fx, fy, ph, w in ondas)/2.2
    ob = ob_bm('chao', bm, mat); return ob
def wrap(fn, x, y, m=4):
    """chama fn em (x, y) e nas cópias do outro lado da borda (para a textura repetir sem emenda)"""
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            X, Y = x + dx, y + dy
            if -m <= X <= S + m and -m <= Y <= S + m: fn(X, Y)

def tufo(x, y, rng, mat='gC', ponta='gD', n=None, L=1.0):
    k = n or rng.randint(4, 7); a0 = rng.random()*6.28
    def f(X, Y):
        for j in range(k):
            a = a0 + j*6.28/k + rng.uniform(-.3, .3); l = rng.uniform(1.2, 2.2)*L
            sph('lam', 1, (X + math.cos(a)*l*0.8, Y + math.sin(a)*l*0.8, 0.5), mat if j % 3 else ponta, s=(0.35, l, 0.45), rot=(0.5, 0, a - math.pi/2), sub=1)
    wrap(f, x, y)

def grama(seed, flores=0.0):
    rng = random.Random(seed); chao('gB', 0.9, 1, seed)
    for _ in range(140): tufo(rng.uniform(0, S), rng.uniform(0, S), rng)
    for _ in range(40):   # manchas de trevo, mais escuras
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        wrap(lambda X, Y: [sph('trevo', 0.7, (X + rng.uniform(-1.5, 1.5), Y + rng.uniform(-1.5, 1.5), 0.2), 'gA', s=(1, 1, 0.4)) for _ in range(4)], x, y)
    for _ in range(int(14*flores)):
        x, y = rng.uniform(0, S), rng.uniform(0, S); c = rng.choice(('fy', 'fp', 'fw', 'fy'))
        def fl(X, Y, c=c):
            for k in range(5): a = k*1.256; sph('pet', 0.45, (X + math.cos(a)*0.55, Y + math.sin(a)*0.55, 0.9), c, s=(1, 1, 0.5), sub=1)
            sph('mio', 0.35, (X, Y, 1.1), 'fy' if c != 'fy' else 'fw', sub=1)
        wrap(fl, x, y)
    for _ in range(10):
        x, y = rng.uniform(0, S), rng.uniform(0, S); wrap(lambda X, Y: sph('seixo', rng.uniform(0.5, 0.9), (X, Y, 0.1), 'sx', s=(1.2, 1, 0.6)), x, y)

def terra(seed):
    rng = random.Random(seed); chao('dB', 0.7, 2, seed)
    for _ in range(90):
        x, y = rng.uniform(0, S), rng.uniform(0, S); r = rng.uniform(0.4, 1.1)
        wrap(lambda X, Y, r=r: sph('pedr', r, (X, Y, 0.0), 'dS', s=(1.2, 1, 0.7), rot=(0, 0, rng.random()*3)), x, y)
    for _ in range(40):
        x, y = rng.uniform(0, S), rng.uniform(0, S); wrap(lambda X, Y: sph('buraco', rng.uniform(0.8, 1.6), (X, Y, -0.5), 'dA', s=(1.4, 1, 0.6)), x, y)
    for _ in range(26): tufo(rng.uniform(0, S), rng.uniform(0, S), rng, 'dG', 'dG', n=3, L=0.7)

def agua(seed):
    rng = random.Random(seed); chao('wB', 0.5, 2, seed)
    for _ in range(70):
        x, y = rng.uniform(0, S), rng.uniform(0, S); l = rng.uniform(1.5, 3.5)
        wrap(lambda X, Y, l=l: sph('onda', 1, (X, Y, 0.6), 'wC', s=(l, 0.32, 0.25), rot=(0, 0, rng.uniform(-.15, .15))), x, y)

def areia(seed):
    """areia de duna: ondinhas de vento paralelas e tortas (o próprio chão ondulado), e umas pedrinhas"""
    rng = random.Random(seed); bm = bmesh.new(); n = 160
    vs = [[bm.verts.new((x*S/n, y*S/n, 0)) for x in range(n + 1)] for y in range(n + 1)]
    for y in range(n):
        for x in range(n): bm.faces.new((vs[y][x], vs[y][x + 1], vs[y + 1][x + 1], vs[y + 1][x]))
    ph = [rng.random()*6.28 for _ in range(4)]
    for v in bm.verts:
        a, b = 2*math.pi*v.co.x/S, 2*math.pi*v.co.y/S
        t = 9*b + 1.1*math.sin(a + ph[0]) + 0.6*math.sin(2*a + b + ph[1]) + 0.4*math.sin(3*a - b + ph[2])
        w = math.sin(t); v.co.z = 0.55*(w if w > 0 else w*0.4) + 0.8*math.sin(a + 2*b + ph[3])   # crista viva, vale manso
    ob_bm('chao', bm, 'aB')
    for _ in range(10):
        x, y = rng.uniform(0, S), rng.uniform(0, S); wrap(lambda X, Y: sph('seixo', rng.uniform(0.4, 0.8), (X, Y, 0.6), 'sx', s=(1.2, 1, 0.6)), x, y)

def neve(seed):
    """neve fofa: montinhos soprados, buraquinhos azulados e brilhos"""
    rng = random.Random(seed); chao('nB', 0.6, 1, seed)
    for _ in range(18):
        x, y = rng.uniform(0, S), rng.uniform(0, S); r = rng.uniform(1.5, 3)
        wrap(lambda X, Y, r=r: sph('monte', r, (X, Y, -r*0.55), 'nC', s=(1.5, 1, 0.5), rot=(0, 0, rng.uniform(-.3, .3))), x, y, m=8)
    for _ in range(26):
        x, y = rng.uniform(0, S), rng.uniform(0, S); wrap(lambda X, Y: sph('cova', rng.uniform(0.6, 1.2), (X, Y, -0.3), 'nA', s=(1.3, 1, 0.5)), x, y)
    for _ in range(50):
        x, y = rng.uniform(0, S), rng.uniform(0, S); wrap(lambda X, Y: sph('bri', 0.3, (X, Y, 0.7), 'nS', sub=1), x, y)
    for _ in range(6):
        x, y = rng.uniform(0, S), rng.uniform(0, S); wrap(lambda X, Y: sph('seixo', rng.uniform(0.5, 0.8), (X, Y, 0.1), 'sx', s=(1.2, 1, 0.6)), x, y)

# ----- render (material + luz), câmera de cima, sol do alto à esquerda
def render():
    meshes = [o for o in sc.objects if o.type == 'MESH']
    def mk_emit(i):
        m = bpy.data.materials.new('id%d' % i); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = ((i + 1)/32.0, 0, 0, 1)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
    DF = bpy.data.materials.new('luz'); DF.use_nodes = True; nt = DF.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
    EM = {}
    cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = S; cam_d.clip_end = 1000
    cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (S/2, S/2, 100)
    sun_d = bpy.data.lights.new('sol', 'SUN'); sun_d.energy = 3.0; sun_d.angle = 0
    sun = bpy.data.objects.new('sol', sun_d); sc.collection.objects.link(sun); sun.rotation_euler = Euler((math.radians(-45), math.radians(-40), 0))
    sc.world = bpy.data.worlds.new('mundo'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.3, 0.3, 0.3, 1)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1
    sc.cycles.filter_width = 0.01; sc.render.resolution_x = sc.render.resolution_y = N*UP // F * F
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.view_settings.view_transform = 'Standard'
    def setp(p):
        for o in meshes:
            k = o['mat']
            if k not in EM: EM[k] = mk_emit(k)
            m = EM[k] if p == 'id' else DF
            if len(o.data.materials): o.data.materials[0] = m
            else: o.data.materials.append(m)
        bg.inputs['Strength'].default_value = 0 if p == 'id' else 1; sun.hide_render = p == 'id'
    def rr(p):
        sc.render.filepath = p; bpy.ops.render.render(write_still=True); img = bpy.data.images.load(p)
        a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]; bpy.data.images.remove(img); os.remove(p); return a
    setp('id'); a = rr('/tmp/_chao_id.exr'); setp('luz'); b = rr('/tmp/_chao_luz.exr')
    return np.rint(a[..., 0]*32 - 1).astype(int), b[..., 0]

# tons de cada material: (tom mais escuro possível, ..., mais claro), escolhidos pela luz em quantis (a mancha clara fica clara)
TONS = {'gB': (1, 2, 3), 'gA': (0, 1, 1), 'gC': (2, 3, 4), 'gD': (3, 4, 5), 'fy': (6, 6, 6), 'fp': (7, 7, 7), 'fw': (8, 8, 8), 'sx': (9, 10, 11),
        'dB': (1, 2, 3), 'dA': (0, 0, 1), 'dS': (3, 4, 5), 'dG': (6, 7, 7),
        'wB': (1, 2, 2), 'wC': (3, 4, 5),
        'aB': (1, 3, 4), 'aC': (2, 4, 5), 'nB': (3, 3, 4), 'nC': (4, 4, 5), 'nA': (0, 1, 1), 'nS': (5, 5, 5)}
QUANT = {'aB': (0.22, 0.8), 'nB': (0.3, 0.8), 'gB': (0.3, 0.78), 'dB': (0.3, 0.8), 'wB': (0.45, 1.01)}
def quantiza(idm, lum):
    f = UP; h = w = N; out = np.zeros((h, w), np.uint8)
    blk_id = idm.reshape(h, f, w, f).transpose(0, 2, 1, 3).reshape(h, w, f*f); blk_l = lum.reshape(h, f, w, f).transpose(0, 2, 1, 3).reshape(h, w, f*f)
    M = np.zeros((h, w), int); L = np.zeros((h, w))
    for y in range(h):
        for x in range(w):
            ids, cnt = np.unique(blk_id[y, x], return_counts=True); m = ids[cnt.argmax()]; M[y, x] = m; L[y, x] = blk_l[y, x][blk_id[y, x] == m].mean()
    for i, nm in enumerate(MATS):
        sel = M == i
        if not sel.any(): continue
        t = TONS[nm]; q = QUANT.get(nm, (0.33, 0.7)); v = L[sel]; a, b = np.quantile(v, q[0]), np.quantile(v, min(q[1], 1.0))
        out[sel] = np.where(v < a, t[0], np.where(v < b, t[1], t[2]))
    return out

def textura(nome, fn, seed, **kw):
    for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
    MATS.clear(); fn(seed, **kw); idm, lum = render(); return nome, quantiza(idm, lum)

if __name__ == '__main__':
    texs = [textura('grama', grama, 3, flores=1.0), textura('grama2', grama, 11, flores=0.0), textura('terra', terra, 5), textura('agua', agua, 7), textura('areia', areia, 13), textura('neve', neve, 17)]
    defs = {}
    atlas = Image.new('L', (N, N*len(texs)))
    for k, (n, t) in enumerate(texs): atlas.paste(Image.fromarray(t*20), (0, k*N)); defs[n] = k*N   # tom × 20 (o jogo divide)
    buf = io.BytesIO(); atlas.save(buf, 'PNG', optimize=True); url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    with open(os.path.join(os.path.dirname(RAIZ), 'img', 'arte', 'chao.js'), 'w') as fh:
        fh.write('// Gerado por arte/modelos/chao.py. Não edite à mão. Cada pixel guarda um tom × 20 (veja o 39, arteTex).\n')
        fh.write("ARTE.texturas('%s',%d,%s);\n" % (url, N, json.dumps(defs)))
    # prévia colorida com as cores da floresta
    PV = {'g': ['#3a6a30', '#437f3a', '#4f9a45', '#57a34b', '#6cbd5a', '#86d470'], 'd': ['#8a7044', '#a88b55', '#b89a62', '#c9ad74', '#d8c08a', '#e6d0a0'],
          'a': ['#a8864e', '#c4a064', '#d8b878', '#e2c688', '#eed8a0', '#f8eac0'], 'n': ['#8a9ab8', '#a8b8d0', '#c8d4e4', '#dce4f0', '#eef2f8', '#ffffff'],
          'w': ['#24578c', '#2f6fb0', '#3b82c4', '#6aa8dc', '#9cd0f2', '#d8f0ff']}
    FX = ['#ffd84a', '#ff6b8a', '#ffffff', '#7a7a74', '#9a9a92', '#bcbcb4']
    hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    for n, t in texs:
        p = PV['d' if n == 'terra' else 'w' if n == 'agua' else 'a' if n == 'areia' else 'n' if n == 'neve' else 'g']; lut = [hx(c) for c in p] + [hx(c) for c in FX]
        if n == 'terra': lut[6] = hx('#4f9a45'); lut[7] = hx('#6cbd5a')
        im = Image.fromarray(np.array(lut, np.uint8)[t]); big = Image.new('RGB', (N*2, N*2))
        for i in range(2):
            for j in range(2): big.paste(im, (i*N, j*N))
        big.resize((N*4, N*4), Image.NEAREST).save('/tmp/chao_%s.png' % n)
    print('OK', [n for n, _ in texs])
