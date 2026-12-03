# Ecos de Valdoria - heróis em camadas (etapa 1 do visual novo).
# Monta o corpo da classe e cada peça de equipamento; renderiza cada uma separada, em 8 direções x 5 quadros,
# com o corpo como "holdout" (invisível, mas escondendo o que fica atrás dele). No jogo, as camadas são
# empilhadas na hora (corpo, botas, peito, elmo, arma), então qualquer combinação funciona.
# Materiais R_a / R_g / R_o saem em cores-chave e o jogo pinta com a cor da raridade (MATS e RARC do 05).
# Uso (a partir de arte/):  python3 modelos/herois.py --cls guerreiro
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler, noise

args = sys.argv[sys.argv.index('--cls')+1:] if '--cls' in sys.argv else ['guerreiro']
CLS = args[0]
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
PECA = 'corpo'

def ob_bm(name, bm, mat, parent=None, loc=(0,0,0), rot=(0,0,0), smooth=True, grp=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(PECA+'.'+name, me); sc.collection.objects.link(ob)
    ob['mat'] = mid(mat); ob.location = loc; ob.rotation_euler = rot
    if parent: ob.parent = parent
    ob['grp'] = gid(PECA+'.'+(grp or (parent.name if parent else 'raiz')))
    ob['peca'] = PECA
    for p in me.polygons: p.use_smooth = smooth
    return ob

def sph(name, r, loc, mat, parent=None, s=(1,1,1), cut=None, lumpy=0, seed=0, grp=None, rot=(0,0,0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    if lumpy:
        bm.normal_update()
        for v in bm.verts: v.co += v.normal*lumpy*noise.noise(v.co*1.2 + Vector((seed, seed*2, 0)))
    if cut: bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context='VERTS')
    return ob_bm(name, bm, mat, parent, loc, rot, grp=grp)

def box(name, size, loc, mat, parent=None, bevel=0.0, rot=(0,0,0), grp=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel: bmesh.ops.bevel(bm, geom=bm.verts[:]+bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    return ob_bm(name, bm, mat, parent, loc, rot, smooth=bevel > 0, grp=grp)

def cone(name, r1, r2, h, loc, mat, parent=None, rot=(0,0,0), seg=16, caps=True, grp=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r1, radius2=r2, depth=h)
    return ob_bm(name, bm, mat, parent, loc, rot, grp=grp)

def seg(name, a, b, r1, r2, mat, parent=None, grp=None, sg=16):
    a, b = Vector(a), Vector(b); d = b - a
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return cone(name, r1, r2, d.length, (a+b)/2, mat, parent, rot, seg=sg, grp=grp)

def chain(name, pts, rs, mat, parent=None):
    for i in range(len(pts)-1): seg('%s%d' % (name, i), pts[i], pts[i+1], rs[i], rs[i+1], mat, parent, grp=name)

def flat(name, pts2d, th, mat, parent, loc=(0,0,0), rot=(0,0,0), plane='xz'):
    """placa com o contorno dado (pontos 2D), com espessura th"""
    bm = bmesh.new(); vs = []
    for (u, w) in pts2d: vs.append(bm.verts.new((u, 0, w) if plane == 'xz' else (0, u, w)))
    f = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]:
        if plane == 'xz': v.co.y += th
        else: v.co.x += th
    for v in bm.verts:
        if plane == 'xz': v.co.y -= th/2
        else: v.co.x -= th/2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return ob_bm(name, bm, mat, parent, loc, rot, smooth=False)

def emp(name, loc, parent=None, rot=(0,0,0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e

# ================= corpo
root = emp('raiz', (0,0,0))
hips = []
for s in (-1, 1):
    hip = emp('quadril%d' % s, (s*1.2, 0, 3.6), root)
    box('perna%d' % s, (1.7, 1.8, 2.4), (0, 0, -1.3), 'calca', hip)
    box('sapato%d' % s, (2.0, 2.5, 1.4), (0, -0.3, -2.85), 'couro_esc', hip, bevel=0.3)
    hips.append((hip, s))
body = emp('corpo', (0,0,0), root)
box('camisa', (5.0, 3.3, 3.6), (0, 0, 5.4), 'tunica', body, bevel=0.6)
box('cinto_base', (5.1, 3.4, 0.6), (0, 0, 4.0), 'couro_esc', body, bevel=0.15)
arms = {}
for s in (-1, 1):
    sh = emp('ombro%d' % s, (s*3.2, 0, 6.7), body)
    seg('braco%d' % s, (0, 0, 0), (0, 0, -3.0), 0.75, 0.7, 'pele', sh)
    sph('mao%d' % s, 0.85, (0, 0, -3.2), 'pele', sh)
    arms[s] = sh
head = emp('cabeca', (0, 0, 10.3), body)
sph('rosto', 2.9, (0, -0.35, -0.3), 'pele', head, s=(1, 1, 0.95))
for s in (-1, 1): box('olho%d' % s, (0.6, 0.4, 0.9), (s*1.1, -3.0, -0.6), 'olho', head)
HAIR = {'guerreiro': 'cabelo_g', 'mago': 'cabelo_m', 'arqueira': 'cabelo_a'}[CLS]
sph('cabelo', 3.15, (0, 0.25, 0.05), HAIR, head, s=(1.03, 1.03, 1.0), cut=lambda c: c.y < -0.8 and c.z < 1.5, lumpy=0.18, seed=3)
if CLS == 'arqueira':
    chain('rabo', [(0, 3.0, 0.4), (0, 3.9, -1.4), (0, 4.1, -3.4), (0, 3.7, -5.0)], [1.0, 0.9, 0.7, 0.3], HAIR, head)
if CLS == 'mago':
    sph('barba', 1.7, (0, -2.4, -2.2), HAIR, head, s=(1.1, 0.8, 1.2), lumpy=0.15)
hand = emp('mao_arma', (0.3, -0.9, -3.2), arms[1], rot=(math.radians(-20), math.radians(20), 0))
hand_b = emp('mao_arco', (-0.2, -0.9, -3.2), arms[-1], rot=(0, 0, 0))
cape_e = emp('capa_piv', (0, 1.7, 7.0), body)

def capa(name, mat, w=5.4, rows=6, ln=1.15):
    bmc = bmesh.new(); cols = 7
    V = [[bmc.verts.new(((c/(cols-1)-0.5)*(w + r*0.5), 0.25*r*r/rows + 0.3*math.cos((c/(cols-1)-0.5)*math.pi), -r*ln))
          for c in range(cols)] for r in range(rows)]
    for r in range(rows-1):
        for c in range(cols-1): bmc.faces.new((V[r][c], V[r][c+1], V[r+1][c+1], V[r+1][c]))
    ob_bm(name, bmc, mat, cape_e)

def asa(name, s, parent, loc, mat, size=1.0, up=0.6):
    """asinha de 3 penas, saindo para o lado s"""
    for i in range(3):
        a = math.radians(25 + i*22)
        L = (2.6 - i*0.5)*size
        sph('%s%d_%d' % (name, s, i), 1.0, (loc[0] + s*math.cos(a)*L*0.55, loc[1] + 0.3*i, loc[2] + math.sin(a)*L*0.55*up),
            mat, parent, s=(L*0.55, 0.22, 0.32*size), rot=(0, -s*a, 0))

# ================= elmos (estilo metal: Guerreiro)
PECA = 'elmo:metal:0'  # Elmo de Couro Fervido
sph('calota', 3.25, (0, 0.15, 0.35), 'R_a', head, s=(1.04, 1.04, 0.98), cut=lambda c: c.z < (-1.2 if c.y > 0.8 else 0.9))
cone('faixa', 3.32, 3.32, 0.6, (0, 0.15, 1.05), 'R_g', head, seg=24)
seg('costura', (0, -3.1, 1.3), (0, 0.4, 3.6), 0.25, 0.25, 'R_g', head)
PECA = 'elmo:metal:1'  # Elmo de Ferro
sph('elmo', 3.25, (0, 0.1, 0.35), 'R_a', head, s=(1.04, 1, 0.98), cut=lambda c: c.z < (-1.8 if c.y > 0.6 else 0.6))
cone('aba', 3.4, 3.4, 0.5, (0, 0.1, 0.85), 'R_a', head)
box('nasal', (0.55, 0.5, 1.6), (0, -3.3, 0.1), 'R_a', head)
sph('rebite', 0.35, (0, -3.1, 1.3), 'R_g', head)
PECA = 'elmo:metal:2'  # Elmo Alado
sph('elmo', 3.3, (0, 0.05, 0.3), 'R_a', head, s=(1.04, 1.02, 1.0), cut=lambda c: c.z < (-2.2 if c.y > 0.2 else 0.3))
for s in (-1, 1): box('bochecha%d' % s, (0.6, 1.4, 2.0), (s*2.9, -1.6, -0.9), 'R_a', head, bevel=0.2)
cone('aro', 3.45, 3.45, 0.55, (0, 0.05, 0.75), 'R_g', head, seg=24)
for s in (-1, 1): asa('asa', s, head, (s*2.8, 0.4, 1.4), 'asa_br', 1.3, up=1.1)
PECA = 'elmo:metal:3'  # Elmo do Campeão
sph('elmo', 3.4, (0, 0, 0.15), 'R_a', head, s=(1.03, 1.03, 1.08))
box('viseira', (3.9, 0.6, 0.55), (0, -3.4, -0.3), 'olho', head)
box('faixa', (0.75, 0.6, 3.9), (0, -3.25, 1.5), 'R_g', head, bevel=0.15)
cone('gola', 3.2, 3.7, 1.0, (0, 0.1, -3.1), 'aco_esc', head, seg=20)
sph('gema', 0.5, (0, -3.55, 2.3), 'R_o', head)
for i, (y, z) in enumerate(((-1.2, 3.9), (0.0, 4.4), (1.2, 4.4), (2.4, 4.0), (3.4, 3.0), (4.0, 1.7))):
    sph('pluma%d' % i, 1.15 - i*0.06, (0, y, z), 'pluma', head, s=(0.7, 1, 1), lumpy=0.22, seed=i)

# ================= peitos (estilo metal)
PECA = 'peito:metal:0'  # Gibão Acolchoado
box('gibao', (5.5, 3.7, 3.8), (0, 0, 5.4), 'tan', body, bevel=0.6)
for i, z in enumerate((4.6, 5.5, 6.4)): box('gomo%d' % i, (5.7, 3.85, 0.25), (0, 0, z), 'tan_esc', body)
box('cinto', (5.7, 3.9, 0.8), (0, 0, 4.1), 'couro_esc', body, bevel=0.2)
box('fivela', (0.9, 0.4, 0.8), (0, -1.95, 4.1), 'R_g', body)
for s in (-1, 1): seg('manga%d' % s, (0, 0, 0.3), (0, 0, -1.4), 0.98, 0.9, 'tan', arms[s])
PECA = 'peito:metal:1'  # Cota de Malha
box('tronco', (5.4, 3.6, 3.8), (0, 0, 5.4), 'malha', body, bevel=0.6)
box('saia', (5.0, 3.4, 1.4), (0, 0, 3.6), 'malha', body, bevel=0.4)
box('cinto', (5.6, 3.8, 0.8), (0, 0, 4.3), 'couro', body, bevel=0.2)
box('fivela', (1.0, 0.4, 0.9), (0, -1.95, 4.3), 'R_g', body)
for s in (-1, 1):
    sph('ombreira%d' % s, 1.2, (0, 0, 0.3), 'R_a', arms[s], s=(1.1, 1.1, 0.8))
    seg('manga%d' % s, (0, 0, 0.2), (0, 0, -2.4), 0.95, 0.85, 'malha', arms[s])
PECA = 'peito:metal:2'  # Armadura de Placas
box('peitoral', (5.8, 3.9, 4.0), (0, 0, 5.5), 'R_a', body, bevel=0.9)
box('borda', (6.0, 4.1, 0.5), (0, 0, 7.3), 'R_g', body, bevel=0.2)
box('cinto', (6.0, 4.1, 0.8), (0, 0, 4.2), 'couro_esc', body, bevel=0.2)
box('fivela', (1.2, 0.4, 1.0), (0, -2.1, 4.2), 'R_g', body)
for s in (-1, 1):
    for i, (r, z) in enumerate(((1.8, 0.6), (1.5, -0.3))):
        sph('placa%d%d' % (s, i), r, (s*0.3, 0, z), 'R_a' if i == 0 else 'aco', arms[s], s=(1.15, 1.15, 0.55))
    seg('manopla%d' % s, (0, 0, -1.6), (0, 0, -3.0), 0.95, 1.05, 'aco', arms[s])
PECA = 'peito:metal:3'  # Couraça Rúnica, com capa
box('peitoral', (5.9, 4.0, 4.1), (0, 0, 5.5), 'R_a', body, bevel=0.9)
box('runa_v', (0.5, 0.4, 2.6), (0, -2.05, 5.6), 'R_g', body)
box('runa_h', (2.2, 0.4, 0.45), (0, -2.05, 6.2), 'R_g', body)
box('cinto', (6.1, 4.2, 0.8), (0, 0, 4.2), 'aco_esc', body, bevel=0.2)
sph('gema', 0.55, (0, -2.2, 4.2), 'R_o', body)
for s in (-1, 1):
    for i, (r, z) in enumerate(((2.0, 0.7), (1.7, -0.2), (1.4, -1.0))):
        sph('placa%d%d' % (s, i), r, (s*0.35, 0, z), 'R_a', arms[s], s=(1.15, 1.15, 0.55))
    cone('aro%d' % s, 2.15, 2.15, 0.35, (s*0.35, 0, 1.05), 'R_g', arms[s], seg=20)
    seg('espinho%d' % s, (s*0.6, 0, 1.2), (s*1.4, 0.2, 2.9), 0.55, 0.05, 'R_a', arms[s])
    seg('manopla%d' % s, (0, 0, -1.6), (0, 0, -3.0), 1.0, 1.1, 'aco_esc', arms[s])
capa('capa', 'capa')

# ================= botas (iguais em toda classe)
for k, (m, alt) in enumerate((('R_a', 1.6), ('R_a', 2.3), ('R_a', 2.4), ('R_a', 2.4))):
    PECA = 'botas:any:%d' % k
    for hip, s in hips:
        box('cano%d' % s, (2.15, 2.35, alt), (0, -0.1, -3.55 + alt/2), m, hip, bevel=0.3)
        box('pe%d' % s, (2.25, 2.8, 1.2), (0, -0.45, -3.0), 'aco_esc' if k >= 2 else m, hip, bevel=0.35)
        if k == 1: box('tira%d' % s, (2.3, 2.5, 0.4), (0, -0.1, -2.0), 'R_g', hip)
        if k >= 2: sph('joelho%d' % s, 1.05, (0, -0.5, -1.0), 'R_a', hip, s=(1, 0.8, 1))
        if k == 3: asa('asa', s, hip, (s*1.0, 0.3, -2.0), 'asa_br', 0.7, up=1.0)

# ================= armas do Guerreiro (mão direita)
PECA = 'arma:guerreiro:0'  # Espada Curta
box('lamina', (1.2, 0.45, 5.0), (0, 0, 3.6), 'R_a', hand)
box('ponta', (0.6, 0.45, 0.7), (0, 0, 6.4), 'R_a', hand)
box('guarda', (2.8, 0.8, 0.55), (0, 0, 0.9), 'R_g', hand, bevel=0.15)
seg('cabo', (0, 0, 0.6), (0, 0, -0.8), 0.35, 0.35, 'couro', hand)
sph('pomo', 0.5, (0, 0, -0.9), 'R_g', hand)
PECA = 'arma:guerreiro:1'  # Espada Longa
box('lamina', (1.4, 0.5, 7.8), (0, 0, 5.0), 'R_a', hand, bevel=0.05)
box('fio', (0.35, 0.55, 7.0), (0, 0, 4.8), 'lamina', hand)
box('ponta', (0.8, 0.5, 0.9), (0, 0, 9.3), 'R_a', hand)
box('guarda', (3.6, 0.8, 0.6), (0, 0, 0.9), 'R_g', hand, bevel=0.15)
seg('cabo', (0, 0, 0.6), (0, 0, -1.4), 0.36, 0.36, 'madeira', hand)
sph('pomo', 0.6, (0, 0, -1.5), 'R_o', hand)
PECA = 'arma:guerreiro:2'  # Machado de Guerra
seg('cabo', (0, 0, -2.2), (0, 0, 8.6), 0.42, 0.38, 'madeira', hand)
for s in (-1, 1):
    pts = [(s*0.3, 6.8)] + [(s*(0.4 + 3.4*math.cos(math.radians(-70 + k*17.5))), 6.8 + 3.0*math.sin(math.radians(-70 + k*17.5))) for k in range(9)]
    flat('lamina%d' % s, pts if s > 0 else pts[::-1], 0.6, 'R_a', hand)
box('nucleo', (1.0, 0.9, 1.8), (0, 0, 6.8), 'R_g', hand, bevel=0.15)
sph('ponta', 0.5, (0, 0, 8.8), 'R_a', hand)
PECA = 'arma:guerreiro:3'  # Lâmina Rúnica
box('lamina', (2.0, 0.55, 9.5), (0, 0, 6.2), 'R_a', hand, bevel=0.1)
box('canal', (0.5, 0.6, 7.8), (0, 0, 5.8), 'R_g', hand)
box('ponta', (1.1, 0.55, 1.1), (0, 0, 11.3), 'R_a', hand)
for s in (-1, 1): seg('asa_guarda%d' % s, (0, 0, 1.2), (s*2.8, 0, 2.1), 0.65, 0.25, 'R_g', hand)
box('guarda', (2.2, 1.0, 0.8), (0, 0, 1.1), 'R_a', hand, bevel=0.2)
seg('cabo', (0, 0, 0.8), (0, 0, -1.4), 0.38, 0.38, 'couro_esc', hand)
sph('pomo', 0.75, (0, 0, -1.6), 'R_o', hand)
PECA = 'arma:guerreiro:4'  # Quebra-Reinos
seg('cabo', (0, 0, -2.0), (0, 0, 8.0), 0.45, 0.45, 'madeira', hand)
box('cabeca', (5.2, 2.6, 2.8), (0, 0, 8.6), 'ferro_esc', hand, bevel=0.4)
for s in (-1, 1): box('aro%d' % s, (0.5, 2.8, 3.0), (s*1.6, 0, 8.6), 'ouro', hand, bevel=0.1)
sph('gema', 0.8, (0, -1.35, 8.6), 'fogo', hand)
for z in (2.0, 4.5): seg('tira%d' % z, (0, 0, z), (0, 0, z+0.6), 0.55, 0.55, 'ouro', hand)
PECA = 'arma:guerreiro:5'  # Fúria de Valdor
box('lamina', (1.9, 0.5, 9.5), (0, 0, 6.2), 'lamina_br', hand, bevel=0.1)
for i in range(5):
    for s in (-1, 1): sph('chama%d%d' % (i, s), 0.55, (s*1.15, 0, 2.6 + i*1.9 + (0.5 if s > 0 else 0)), 'fogo', hand, s=(0.8, 0.6, 1.4))
box('ponta', (1.0, 0.5, 1.0), (0, 0, 11.3), 'lamina_br', hand)
box('guarda', (3.4, 1.0, 0.8), (0, 0, 1.1), 'ouro', hand, bevel=0.2)
seg('cabo', (0, 0, 0.8), (0, 0, -1.4), 0.38, 0.38, 'couro_esc', hand)
sph('pomo', 0.7, (0, 0, -1.6), 'fogo', hand)

# ================= peças lendárias (de qualquer classe)
PECA = 'elmo:L:0'  # Coroa do Rei Caído
cone('aro', 3.2, 3.35, 1.1, (0, 0.1, 1.9), 'ferro_esc', head, seg=24, caps=False)
for i in range(7):
    a = math.radians(-90 + (i-3)*30)
    seg('ponta%d' % i, (3.2*math.cos(a), 0.1 + 3.2*math.sin(a), 2.3), (3.3*math.cos(a), 0.1 + 3.3*math.sin(a), 3.8 + (0.6 if i == 3 else 0)), 0.45, 0.05, 'ferro_esc', head, sg=8)
for a in (-90, -150, -30): sph('rubi%d' % a, 0.42, (3.3*math.cos(math.radians(a)), 0.1 + 3.3*math.sin(math.radians(a)), 1.9), 'rubi', head)
PECA = 'elmo:L:1'  # Elmo do Guardião Solar
sph('elmo', 3.35, (0, 0.05, 0.3), 'ouro', head, s=(1.04, 1.02, 1.0), cut=lambda c: c.z < (-2.0 if c.y > 0.2 else 0.3))
box('faixa', (0.7, 0.6, 3.4), (0, -3.25, 1.6), 'sol', head, bevel=0.1)
for i in range(7):
    a = math.radians(-90 + (i-3)*24)
    seg('raio%d' % i, (2.6*math.cos(a), 1.5 + 2.6*math.sin(a)*0.3, 2.6), (4.6*math.cos(a), 2.4 + 3.0*math.sin(a)*0.3, 5.0 - abs(i-3)*0.5), 0.4, 0.05, 'sol', head, sg=8)
PECA = 'peito:L:0'  # Égide do Dragão
box('peitoral', (5.9, 4.0, 4.1), (0, 0, 5.5), 'escama', body, bevel=0.9)
for i in range(3):
    for j in range(3): sph('esc%d%d' % (i, j), 0.55, (-1.3 + j*1.3, -2.05, 4.7 + i*0.9), 'escama', body, s=(1, 0.4, 0.8))
box('cinto', (6.1, 4.2, 0.8), (0, 0, 4.2), 'ouro', body, bevel=0.2)
for s in (-1, 1):
    sph('ombro%d' % s, 1.9, (s*0.3, 0, 0.6), 'escama', arms[s], s=(1.15, 1.15, 0.6))
    seg('chifre%d' % s, (s*0.8, 0, 1.0), (s*2.0, 0.4, 2.6), 0.6, 0.05, 'chifre', arms[s])
    seg('manopla%d' % s, (0, 0, -1.6), (0, 0, -3.0), 1.0, 1.1, 'escama', arms[s])
sph('gema', 0.6, (0, -2.2, 6.6), 'fogo', body)
PECA = 'peito:L:1'  # Manto das Estrelas
box('veste', (5.6, 3.8, 3.9), (0, 0, 5.4), 'noite', body, bevel=0.7)
cone('saia', 2.8, 3.6, 3.0, (0, 0, 2.6), 'noite', body, seg=20)
box('gola', (5.0, 3.9, 0.6), (0, 0, 7.2), 'ouro', body, bevel=0.2)
for i, (x, z) in enumerate(((-1.6, 6.2), (1.2, 5.0), (-0.6, 3.6), (1.8, 2.2), (-1.9, 1.6), (0.4, 1.4))):
    sph('estrela%d' % i, 0.32, (x, -2.0 - (0.9 if z < 3.5 else 0), z), 'estrela', body)
for s in (-1, 1): seg('manga%d' % s, (0, 0, 0.3), (0, 0, -2.8), 0.95, 1.2, 'noite', arms[s])
capa('capa', 'noite')
PECA = 'botas:L:0'  # Passos do Andarilho Celeste
for hip, s in hips:
    box('cano%d' % s, (2.15, 2.35, 2.4), (0, -0.1, -2.35), 'celeste', hip, bevel=0.3)
    box('pe%d' % s, (2.25, 2.8, 1.2), (0, -0.45, -3.0), 'celeste', hip, bevel=0.35)
    asa('asa', s, hip, (s*1.0, 0.3, -2.0), 'asa_br', 0.8, up=1.0)
PECA = 'botas:L:1'  # Botas do Relâmpago
for hip, s in hips:
    box('cano%d' % s, (2.15, 2.35, 2.4), (0, -0.1, -2.35), 'tempest', hip, bevel=0.3)
    box('pe%d' % s, (2.25, 2.8, 1.2), (0, -0.45, -3.0), 'tempest', hip, bevel=0.35)
    flat('raio%d' % s, [(-0.5, 0.8), (0.3, 0.8), (0.0, 0.1), (0.6, 0.1), (-0.4, -1.2), (-0.1, -0.3), (-0.6, -0.3)], 0.3, 'raio', hip, loc=(0, -1.35, -2.3))
PECA = None

# ================= render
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

def camada(p):
    """liga a peça p; o corpo vira holdout (esconde o que fica atrás dele, sem aparecer)"""
    for o in meshes:
        mine = o['peca'] == p; corpo = o['peca'] == 'corpo'
        o.hide_render = not (mine or corpo); o.is_holdout = corpo and p != 'corpo'

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']; res = {}
so = sys.argv[sys.argv.index('--so')+1].split(',') if '--so' in sys.argv else None
PECAS = ['corpo'] + sorted({o['peca'] for o in meshes if o['peca'] != 'corpo' and (not o['peca'].startswith('arma:') or o['peca'].startswith('arma:'+CLS))})
if so: PECAS = [p for p in PECAS if any(p.startswith(x) for x in so)]
for p in PECAS:
    camada(p)
    for di, dn in enumerate(DIRS):
        root.rotation_euler = (0, 0, math.radians(45*di))
        for f in range(-1, 4):
            pose(None if f < 0 else f/4*2*math.pi)
            setp('id'); A = rr('/tmp/_id.exr'); setp('luz'); B = rr('/tmp/_luz.exr')
            idm = np.where(A[..., 3] > .5, np.rint(A[..., 0]*64-1), -1); gm = np.where(A[..., 3] > .5, np.rint(A[..., 1]*128-1), -1)
            res['%s|%s_%d' % (p, dn, f+1)] = np.stack([idm, B[..., 0], A[..., 3], gm, A[..., 2]*100], -1).astype(np.float16)
    print('camada', p, flush=True)
fn = os.path.join(OUT, 'herois_%s.npz' % CLS)
if so and os.path.exists(fn):  # só algumas peças: junta com o que já estava renderizado
    old = np.load(fn); assert list(old['mats']) == MATS, 'materiais mudaram: renderize tudo de novo'
    PECAS = list(old['pecas']) + [p for p in PECAS if p not in list(old['pecas'])]
    res = {**{k: old[k] for k in old.files if k not in ('mats', 'pecas')}, **res}
np.savez_compressed(fn, mats=np.array(MATS), pecas=np.array(PECAS), **res)
print('OK', CLS, len(PECAS), 'camadas', MATS)
