# Ecos de Valdoria - teste com Blender: árvores e pedras da floresta com o dobro de detalhe.
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler, noise

OUT = 'render'; os.makedirs(OUT, exist_ok=True)
ELEV = math.radians(30); UP = 8
MATS = []
def mat_id(n):
    if n not in MATS: MATS.append(n)
    return MATS.index(n)

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def lump(bm, freq, amp, seed):
    off = Vector((seed*13.1, seed*7.7, seed*3.3))
    for v in bm.verts:
        n = noise.fractal(v.co*freq + off, 0.6, 2.0, 3)
        v.co += v.normal*amp*n

def mk(sc, name, bm, mat, mat2=None, split=None, loc=(0,0,0)):
    if mat2 is not None:
        for f in bm.faces: f.material_index = 1 if split(f) else 0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.location = loc
    ob['mats'] = [mat_id(mat)] + ([mat_id(mat2)] if mat2 else [])
    ob['grp'] = len([o for o in sc.objects if o.type == 'MESH'])
    for p in me.polygons: p.use_smooth = True
    return ob

def blob(sc, name, r, loc, mat, scale=(1,1,1), freq=0.5, amp=0.0, seed=0, sub=3, mat2=None, split=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*scale[0], v.co.y*scale[1], v.co.z*scale[2]))
    bm.normal_update()
    if amp: lump(bm, freq, amp, seed)
    bm.normal_update()
    return mk(sc, name, bm, mat, mat2, split, loc)

def cone(sc, name, r1, r2, h, loc, mat, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=r1, radius2=r2, depth=h)
    ob = mk(sc, name, bm, mat, loc=loc); ob.rotation_euler = rot; return ob

# copas: tufos [x, y, raio] do sprite de hoje (24x30), em 3D com profundidade
TUFOS = [[[12,7,6],[5.5,14,5.5],[18.5,14,5.5],[12,13.5,8]],
         [[12,5.5,6.5],[7,12,5],[17,12,5],[12,15.5,7.5]],
         [[12,8,6],[4.5,14,6],[19.5,14,6],[12,14,7.5]],
         [[12,10,5.5],[7,15,5],[17,15,5],[12,16,6.5]]]

def build(sc, kind):
    if kind.startswith('arvore'):
        k = int(kind[-1]); top = 18 if k == 3 else 17
        tr_h = 30 - top + 2
        cone(sc, 'tronco', 2.0, 1.4, tr_h, (0, 0, tr_h/2), 'tronco')
        for i, a in enumerate((20, 140, 260)):
            cone(sc, 'raiz%d' % i, 1.0, 0.2, 2.6, (math.cos(math.radians(a))*1.6, math.sin(math.radians(a))*1.6, 0.6),
                 'tronco', rot=(math.radians(70)*math.sin(math.radians(a)), -math.radians(70)*math.cos(math.radians(a)), 0))
        rnd = np.random.default_rng(k+3)
        for i, (x, y, r) in enumerate(TUFOS[k]):
            z = (30 - y) - 1.5
            d = 0.0 if i == len(TUFOS[k])-1 else rnd.uniform(-1.5, 1.5)
            blob(sc, 'copa%d' % i, r*1.05, (x-12, d, z), 'folha', scale=(1, 0.9, 0.92), freq=0.55, amp=0.9, seed=k*10+i, sub=4)
        return (32, 36), 2.6
    k = int(kind[-1])
    moss = lambda f: f.normal.z > 0.78
    if k == 0:
        blob(sc, 'p', 5.2, (0, 0, 2.6), 'pedra', scale=(1.25, 1.0, 0.85), freq=0.35, amp=0.7, seed=1, mat2='musgo', split=moss)
    elif k == 1:
        blob(sc, 'p1', 4.0, (-2.0, 0.5, 2.0), 'pedra', scale=(1.1, 1, 0.9), freq=0.4, amp=0.6, seed=2, mat2='musgo', split=moss)
        blob(sc, 'p2', 2.8, (3.4, -1.2, 1.4), 'pedra', scale=(1.1, 1, 0.8), freq=0.5, amp=0.5, seed=3, mat2='musgo', split=moss)
    elif k == 2:
        blob(sc, 'p', 3.6, (0, 0, 4.0), 'pedra', scale=(0.95, 0.9, 1.5), freq=0.4, amp=0.6, seed=4, mat2='musgo', split=moss)
    else:
        blob(sc, 'p', 5.6, (0, 0, 1.4), 'pedra', scale=(1.3, 1.0, 0.42), freq=0.35, amp=0.5, seed=5, mat2='musgo', split=moss)
    return (20, 16), 2.2

def mk_emit(i, g):
    m = bpy.data.materials.new('id%d_%d' % (i, g)); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    cc = nt.nodes.new('ShaderNodeCombineColor'); cc.inputs[0].default_value = (i+1)/32.0; cc.inputs[1].default_value = (g+1)/32.0
    cd = nt.nodes.new('ShaderNodeCameraData'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.01
    nt.links.new(cd.outputs['View Z Depth'], mt.inputs[0]); nt.links.new(mt.outputs[0], cc.inputs[2])
    nt.links.new(cc.outputs[0], e.inputs['Color'])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m

def render_kind(kind):
    global MATS
    MATS = []
    sc = setup()
    FRAME, margin = build(sc, kind)
    W, H = FRAME
    cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W
    cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    vc = H/2 - margin; look = Vector((0, 0, vc/math.cos(ELEV)))
    cam.location = look + Vector((0, -math.cos(ELEV), math.sin(ELEV)))*80; cam.rotation_euler = (math.pi/2-ELEV, 0, 0)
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
    DF = bpy.data.materials.new('luz'); DF.use_nodes = True
    nt = DF.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes)]
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
    meshes = [o for o in sc.objects if o.type == 'MESH']; EM = {}
    def setp(p):
        for o in meshes:
            for j, mi in enumerate(o['mats']):
                k = (mi, o['grp'])
                if k not in EM: EM[k] = mk_emit(*k)
                m = EM[k] if p == 'id' else DF
                if len(o.data.materials) <= j: o.data.materials.append(m)
                else: o.data.materials[j] = m
        bg.inputs['Strength'].default_value = 0 if p == 'id' else 1; sun.hide_render = p == 'id'
    def rr(path):
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path); a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
        bpy.data.images.remove(img); os.remove(path); return a
    setp('id'); a = rr('/tmp/_id.exr'); setp('luz'); b = rr('/tmp/_luz.exr')
    idm = np.where(a[..., 3] > .5, np.rint(a[..., 0]*32-1), -1); gm = np.where(a[..., 3] > .5, np.rint(a[..., 1]*32-1), -1)
    return list(MATS), np.stack([idm, b[..., 0], a[..., 3], gm, a[..., 2]*100], -1).astype(np.float32)

res = {}; mats_all = {}
for kind in ['arvore0', 'arvore1', 'arvore2', 'arvore3', 'pedra0', 'pedra1', 'pedra2', 'pedra3']:
    m, arr = render_kind(kind); res[kind] = arr; mats_all[kind] = m
np.savez_compressed(os.path.join(OUT, 'cenario.npz'), **res, **{'mats_'+k: np.array(v) for k, v in mats_all.items()})
print('OK', mats_all)
