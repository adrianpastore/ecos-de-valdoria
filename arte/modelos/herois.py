# Ecos de Valdoria - heróis em camadas (etapa 1 do visual novo).
# Monta o corpo da classe e cada peça de equipamento; renderiza cada uma separada, em 8 direções x 5 quadros,
# com o corpo como "holdout" (invisível, mas escondendo o que fica atrás dele). No jogo, as camadas são
# empilhadas na hora (corpo, botas, peito, elmo, arma), então qualquer combinação funciona.
# Materiais R_a / R_g / R_o saem em cores-chave e o jogo pinta com a cor da raridade (MATS e RARC do 05).
# Uso (a partir de arte/):  python3 modelos/herois.py --cls guerreiro
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Euler, Matrix, noise

args = sys.argv[sys.argv.index('--cls')+1:] if '--cls' in sys.argv else ['guerreiro']
CLS = args[0]
# --sexo f|m: a outra versão da classe (Guerreira, Maga, Arqueiro). Só o corpo muda (cabelo e rosto), do mesmo
# tamanho, para as peças de sempre servirem; sai em render/herois_<cls>_<sexo>.npz, só com a camada do corpo.
SEXO0 = 'f' if CLS == 'arqueira' else 'm'
SEXO = sys.argv[sys.argv.index('--sexo')+1] if '--sexo' in sys.argv else SEXO0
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
cab_e = emp('cabelo_piv', (0, 3.0, 0.3), head)  # o cabelo comprido pende daqui e atrasa nos golpes, como a capa (etapa 6)
if SEXO == 'f' and CLS == 'arqueira':
    chain('rabo', [(0, 0, 0.1), (0, 0.9, -1.7), (0, 1.1, -3.7), (0, 0.7, -5.3)], [1.0, 0.9, 0.7, 0.3], HAIR, cab_e)
# o cabelo comprido e a barba saem numa camada à parte ('cabelo'), que o jogo põe por cima do peitoral (senão a armadura cobre)
if SEXO != SEXO0: PECA = 'cabelo'
if SEXO == 'f' and CLS == 'guerreiro':  # Guerreira: trança grossa nas costas e mechas dos lados
    chain('tranca', [(0, 0, -0.1), (0, 0.6, -1.9), (0, 0.7, -3.9), (0, 0.4, -5.9)], [1.15, 1.0, 0.85, 0.45], HAIR, cab_e)
    for s in (-1, 1): box('mecha%d' % s, (0.9, 1.3, 3.0), (s*2.8, -0.9, -1.2), HAIR, head, bevel=0.35)
if SEXO == 'f' and CLS == 'mago':  # Maga: cabelo comprido e solto, caindo nas costas
    box('cabelo_atras', (5.6, 1.8, 6.0), (0, -1.1, -2.5), HAIR, cab_e, bevel=0.7)
    for s in (-1, 1): box('mecha%d' % s, (1.0, 1.4, 4.4), (s*2.75, -0.9, -1.8), HAIR, head, bevel=0.4)
if SEXO == 'm' and CLS == 'arqueira':  # Arqueiro: cabelo curto e queixo com barba rala
    sph('barba', 2.2, (0, -2.0, -1.9), HAIR, head, s=(1.1, 0.7, 0.8), cut=lambda c: c.z > 0.6)
PECA = 'corpo'
if SEXO == 'f':  # cílios e boca, para o rosto de perto
    for s in (-1, 1): box('cilio%d' % s, (0.9, 0.3, 0.25), (s*1.15, -3.05, -0.05), 'olho', head)
    box('boca', (0.9, 0.3, 0.3), (0, -2.95, -1.8), '#c0605a', head)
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


# ================= Mago: peças de tecido
def manto(nome, mat, larg=3.7, hem=None, alto=3.2):
    cone(nome, 2.75, larg, alto, (0, 0, 4.0 - alto/2 + 0.2), mat, body, seg=24)
    if hem: cone(nome+'_barra', larg + 0.05, larg + 0.12, 0.45, (0, 0, 4.2 - alto + 0.2), hem, body, seg=24, caps=False)
def mangas(nome, mat, r2=1.25, borda=None):
    for s in (-1, 1):
        seg('%s%d' % (nome, s), (0, 0, 0.3), (0, 0, -2.7), 0.95, r2, mat, arms[s])
        if borda: cone('%s_b%d' % (nome, s), r2 + 0.05, r2 + 0.05, 0.35, (0, 0, -2.6), borda, arms[s], seg=16, caps=False)
PECA = 'elmo:cloth:0'  # Faixa de Linho
cone('faixa', 3.05, 3.05, 0.7, (0, 0.1, 0.9), 'R_a', head, seg=24, caps=False)
sph('no', 0.55, (0, 3.1, 0.9), 'R_g', head)
for s in (-1, 1): seg('ponta%d' % s, (s*0.2, 3.2, 0.8), (s*0.8, 3.9, -0.8), 0.35, 0.15, 'R_a', head)
PECA = 'elmo:cloth:1'  # Chapéu Pontudo
cone('aba', 4.6, 4.4, 0.35, (0, 0.1, 1.2), 'R_a', head, seg=28)
chain('copa', [(0, 0.3, 1.3), (0, 0.6, 3.4), (0, 1.3, 5.2), (0, 2.6, 6.0)], [2.9, 1.9, 1.0, 0.25], 'R_a', head)
PECA = 'elmo:cloth:2'  # Chapéu Arcano
cone('aba', 4.8, 4.6, 0.35, (0, 0.1, 1.2), 'R_a', head, seg=28)
chain('copa', [(0, 0.3, 1.3), (0, 0.5, 3.8), (0, 1.2, 6.0), (0, 2.8, 7.2)], [3.0, 2.0, 1.0, 0.25], 'R_a', head)
cone('fita', 3.0, 2.8, 0.7, (0, 0.33, 1.8), 'R_g', head, seg=24, caps=False)
sph('gema', 0.6, (0, -2.65, 1.85), 'R_o', head)
PECA = 'elmo:cloth:3'  # Coroa Astral
cone('halo', 3.6, 3.6, 0.35, (0, 0.6, 3.4), 'R_g', head, seg=28, caps=False, rot=(math.radians(-15), 0, 0))
for i in range(5):
    a = math.radians(-90 + (i-2)*45); sph('gema%d' % i, 0.45, (3.6*math.cos(a), 0.6 + 3.6*math.sin(a)*0.97, 3.4 - 3.6*math.sin(a)*0.25), 'R_o', head)
for k, (dx, dz) in enumerate(((0, 1.2), (0, -1.2), (1.2, 0), (-1.2, 0))):
    seg('estrela%d' % k, (0, -0.6, 5.6), (dx, -0.6, 5.6 + dz), 0.45, 0.05, 'estrela', head, sg=6)
PECA = 'peito:cloth:0'  # Túnica de Linho
box('tunica', (5.4, 3.6, 3.8), (0, 0, 5.4), 'R_a', body, bevel=0.6)
cone('saia', 2.8, 3.1, 1.4, (0, 0, 3.5), 'R_a', body, seg=20)
box('corda', (5.6, 3.8, 0.5), (0, 0, 4.2), 'corda', body, bevel=0.15)
sph('no', 0.45, (1.2, -1.95, 4.1), 'corda', body)
for s in (-1, 1): seg('manga%d' % s, (0, 0, 0.3), (0, 0, -1.3), 0.98, 0.98, 'R_a', arms[s])
PECA = 'peito:cloth:1'  # Manto de Aprendiz
box('veste', (5.5, 3.7, 3.9), (0, 0, 5.4), 'R_a', body, bevel=0.7)
manto('saia', 'R_a')
box('cinto', (5.7, 3.9, 0.5), (0, 0, 4.3), 'corda', body, bevel=0.15)
mangas('manga', 'R_a')
PECA = 'peito:cloth:2'  # Veste Arcana
box('veste', (5.6, 3.8, 3.9), (0, 0, 5.4), 'R_a', body, bevel=0.7)
manto('saia', 'R_a', hem='R_g')
box('faixa', (0.8, 0.4, 5.2), (0, -1.95, 4.4), 'R_g', body)
box('cinto', (5.8, 4.0, 0.55), (0, 0, 4.3), 'R_a', body, bevel=0.15)
sph('gola', 3.2, (0, 0, 7.0), 'R_a', body, s=(1.0, 0.75, 0.35), cut=lambda c: c.z < -0.2)
mangas('manga', 'R_a', borda='R_g')
PECA = 'peito:cloth:3'  # Veste do Arquimago
box('veste', (5.7, 3.9, 4.0), (0, 0, 5.4), 'R_a', body, bevel=0.7)
manto('saia', 'R_a', larg=3.9, hem='R_g', alto=3.4)
box('faixa', (1.0, 0.4, 5.4), (0, -2.0, 4.4), 'R_g', body)
for z in (5.8, 4.3, 2.6): sph('gema%d' % z, 0.42, (0, -2.25 - (0.9 if z < 3 else 0), z), 'R_o', body)
cone('gola_alta', 3.0, 3.6, 1.6, (0, 0.5, 8.0), 'R_g', body, seg=24, caps=False)
sph('mantelete', 3.4, (0, 0, 7.0), 'R_a', body, s=(1.0, 0.78, 0.4), cut=lambda c: c.z < -0.3)
mangas('manga', 'R_a', r2=1.45, borda='R_g')

# ================= armas do Mago (cajado na mão direita)
PECA = 'arma:mago:0'  # Varinha de Aprendiz
seg('vara', (0, 0, -0.8), (0, 0, 4.2), 0.3, 0.22, 'madeira', hand)
cone('anel', 0.42, 0.42, 0.35, (0, 0, 3.6), 'R_g', hand, seg=12)
sph('orbe', 0.75, (0, 0, 4.7), 'R_o', hand)
PECA = 'arma:mago:1'  # Cajado de Carvalho
chain('vara', [(0, 0, -2.2), (0, 0, 3.0), (0.2, 0, 7.0), (-0.3, 0, 9.4)], [0.45, 0.42, 0.42, 0.5], 'madeira', hand)
for s in (-1, 1): chain('galho%d' % s, [(-0.3, 0, 9.2), (s*1.2, 0, 10.4), (s*0.6, 0, 11.4)], [0.35, 0.25, 0.1], 'madeira', hand)
sph('gema', 0.7, (-0.2, 0, 10.4), 'R_o', hand)
for i, (x, z) in enumerate(((1.4, 10.0), (-1.4, 10.6), (0.8, 11.3))): sph('folha%d' % i, 0.6, (x, 0, z), 'folha', hand, s=(1, 0.5, 0.6), lumpy=0.1, seed=i)
PECA = 'arma:mago:2'  # Cajado Arcano
seg('vara', (0, 0, -2.2), (0, 0, 8.8), 0.42, 0.4, 'madeira', hand)
cone('anel', 0.6, 0.6, 0.5, (0, 0, 2.6), 'R_g', hand, seg=12)
cone('base', 0.5, 1.0, 0.8, (0, 0, 9.0), 'R_a', hand, seg=12)
for k in range(4):
    a = math.radians(45 + 90*k); seg('garra%d' % k, (0.6*math.cos(a), 0.6*math.sin(a), 9.3), (1.3*math.cos(a), 1.3*math.sin(a), 11.4), 0.3, 0.1, 'R_a', hand, sg=8)
sph('orbe', 1.25, (0, 0, 10.6), 'R_o', hand)
PECA = 'arma:mago:3'  # Cetro Rúnico
seg('vara', (0, 0, -2.0), (0, 0, 8.6), 0.4, 0.4, 'R_a', hand)
for z in (1.5, 4.0, 6.5): cone('runa%d' % z, 0.55, 0.55, 0.5, (0, 0, z), 'R_g', hand, seg=12)
sph('pomo', 0.6, (0, 0, -2.1), 'R_g', hand)
for k in range(3):
    a = math.radians(90 + 120*k); seg('ponta%d' % k, (0, 0, 8.6), (1.3*math.cos(a), 1.3*math.sin(a)*0.6, 10.8), 0.35, 0.05, 'R_a', hand, sg=8)
sph('gema', 0.95, (0, 0, 9.9), 'R_o', hand, s=(1, 1, 1.3))
PECA = 'arma:mago:4'  # Cetro do Vazio Eterno
seg('vara', (0, 0, -2.0), (0, 0, 8.6), 0.42, 0.38, 'vazio', hand)
for s in (-1, 1): chain('chifre%d' % s, [(0, 0, 8.4), (s*1.6, 0, 9.4), (s*1.8, 0, 11.2), (s*0.8, 0, 12.4)], [0.45, 0.4, 0.3, 0.05], 'roxo', hand)
sph('orbe', 1.2, (0, 0, 10.4), 'void', hand)
sph('pomo', 0.6, (0, 0, -2.1), 'roxo', hand)
PECA = 'arma:mago:5'  # Lágrima da Aurora
seg('vara', (0, 0, -2.0), (0, 0, 8.4), 0.4, 0.4, 'ouro', hand)
cone('copa', 0.5, 1.2, 1.0, (0, 0, 8.7), 'ouro', hand, seg=12)
sph('cristal', 1.0, (0, 0, 10.6), 'cristal', hand, s=(0.9, 0.9, 1.7))
sph('gema', 0.55, (0, -0.8, 9.6), 'rosa', hand)
sph('pomo', 0.55, (0, 0, -2.1), 'rosa', hand)

# ================= Arqueira: peças de couro
def capuz(nome, mat, larg=1.05):
    sph(nome, 3.35, (0, 0.15, 0.2), mat, head, s=(larg, larg, 1.0), cut=lambda c: c.y < -0.3 and c.z < 1.9 and abs(c.x) < 2.75)
    cone(nome+'_gola', 3.0, 3.9, 1.4, (0, 0.6, -3.2), mat, head, seg=20)
    seg(nome+'_ponta', (0, 2.2, 2.0), (0, 4.2, 0.6), 1.3, 0.2, mat, head)
def aljava(nome):
    seg(nome, (1.2, 2.3, 4.0), (-1.4, 2.6, 8.4), 0.9, 1.0, 'couro_esc', body)
    for k in range(3): seg('%s_flecha%d' % (nome, k), (-1.2 + k*0.4, 2.6, 8.0), (-1.7 + k*0.4, 2.8, 9.6), 0.3, 0.3, 'asa_br', body, sg=6)
PECA = 'elmo:leather:0'  # Faixa de Couro
cone('faixa', 3.05, 3.05, 0.7, (0, 0.1, 0.9), 'R_a', head, seg=24, caps=False)
for s in (-1, 1): seg('ponta%d' % s, (s*0.3, 3.1, 0.8), (s*1.0, 4.2, -1.2), 0.35, 0.15, 'R_a', head)
PECA = 'elmo:leather:1'  # Capuz de Couro
capuz('capuz', 'R_a')
PECA = 'elmo:leather:2'  # Capuz do Batedor
capuz('capuz', 'R_a')
cone('aro', 2.9, 2.9, 0.4, (0, -1.0, 0.0), 'R_g', head, seg=24, caps=False, rot=(math.radians(90), 0, 0))
chain('pena', [(2.4, 1.0, 2.6), (3.4, 1.8, 4.4), (3.6, 2.6, 5.4)], [0.5, 0.4, 0.1], 'R_g', head)
PECA = 'elmo:leather:3'  # Capuz Sombrio
capuz('capuz', 'R_a', larg=1.1)
box('mascara', (4.2, 0.6, 1.6), (0, -2.85, -1.6), 'mascara', head, bevel=0.3)
sph('gema', 0.45, (0, -3.0, 2.2), 'R_o', head)
PECA = 'peito:leather:0'  # Colete de Couro
for s in (-1, 1): box('aba%d' % s, (2.0, 3.8, 3.8), (s*1.75, 0, 5.4), 'R_a', body, bevel=0.5)
box('costas', (5.4, 1.0, 3.8), (0, 1.45, 5.4), 'R_a', body, bevel=0.3)
box('fivela', (0.8, 0.4, 0.7), (0, -1.95, 5.6), 'R_g', body)
PECA = 'peito:leather:1'  # Couraça de Couro
box('couraca', (5.5, 3.7, 3.8), (0, 0, 5.4), 'R_a', body, bevel=0.6)
box('cinto', (5.7, 3.9, 0.7), (0, 0, 4.2), 'couro_esc', body, bevel=0.2)
box('fivela', (0.9, 0.4, 0.7), (0, -1.95, 4.2), 'R_g', body)
sph('ombreira', 1.3, (0, 0, 0.3), 'R_a', arms[-1], s=(1.15, 1.15, 0.8))
PECA = 'peito:leather:2'  # Jaqueta de Batedor
box('jaqueta', (5.6, 3.8, 3.9), (0, 0, 5.4), 'R_a', body, bevel=0.6)
box('barra', (5.8, 4.0, 0.45), (0, 0, 3.6), 'R_g', body, bevel=0.15)
box('ziper', (0.45, 0.4, 3.6), (0, -1.95, 5.4), 'R_g', body)
for s in (-1, 1): seg('manga%d' % s, (0, 0, 0.3), (0, 0, -2.4), 0.98, 0.9, 'R_a', arms[s])
aljava('aljava')
PECA = 'peito:leather:3'  # Manto do Caçador
box('jaqueta', (5.6, 3.8, 3.9), (0, 0, 5.4), 'R_a', body, bevel=0.6)
box('cinto', (5.8, 4.0, 0.7), (0, 0, 4.2), 'couro_esc', body, bevel=0.2)
sph('gema', 0.5, (0, -2.1, 4.2), 'R_o', body)
cone('pele', 3.0, 3.7, 1.3, (0, 0.2, 7.5), 'pelo_claro', body, seg=20)
for s in (-1, 1): seg('manga%d' % s, (0, 0, 0.3), (0, 0, -2.4), 0.98, 0.9, 'R_a', arms[s])
capa('capa', 'R_a')
aljava('aljava')

ARCOS = {}
# ================= arcos da Arqueira (mão esquerda; o arco fica de lado, curvo para fora)
def arco(nome, mat, R=4.0, ang=60, pontas=None, grip=None, corda='corda'):
    pts = []
    for k in range(9):
        a = math.radians(-ang + k*ang/4); pts.append((-R*(1 - math.cos(a)), 0, R*math.sin(a)))
    pts = [(x - 1.0, y - 0.3, z + 1.6) for (x, y, z) in pts]
    chain(nome, pts, [0.32, 0.36, 0.4, 0.45, 0.5, 0.45, 0.4, 0.36, 0.3], mat, hand_b)
    seg(nome+'_corda', pts[0], pts[-1], 0.1, 0.1, corda, hand_b, sg=6)['nao'] = 'A1'
    if grip: seg(nome+'_cabo', (pts[4][0], 0, -0.8), (pts[4][0], 0, 0.8), 0.6, 0.6, grip, hand_b)
    if pontas:
        for p in (pts[0], pts[-1]): sph(nome+'_ponta%d' % p[2], 0.5, p, pontas, hand_b)
    return pts
for k, (cfg) in enumerate([dict(mat='madeira', R=3.6, ang=55), dict(mat='madeira', R=5.0, ang=62, grip='R_g'),
                           dict(mat='madeira_cl', R=5.0, ang=62, grip='R_g'), dict(mat='madeira_esc', R=4.6, ang=66, pontas='R_a', grip='R_g'),
                           dict(mat='jade', R=5.0, ang=64, grip='asa_br', corda='asa_br'), dict(mat='prata', R=5.2, ang=72, grip='sol', corda='sol')]):
    PECA = 'arma:arqueira:%d' % k
    pts = arco('arco', **cfg)
    if k == 2:
        sph('gema', 0.55, (pts[4][0] - 0.5, 0, 0), 'R_o', hand_b)
        for i, z in enumerate((2.6, -2.6, 4.0)): sph('folha%d' % i, 0.55, (pts[4][0] - 0.3, 0, z), 'folha', hand_b, s=(1, 0.5, 0.6))
    if k == 4:
        for p in (pts[0], pts[-1]): chain('pena%d' % p[2], [p, (p[0] - 1.2, 0, p[2]*1.15)], [0.4, 0.1], 'asa_br', hand_b)
    if k == 5:
        for p in (pts[0], pts[-1]): sph('lua%d' % p[2], 0.55, p, 'estrela', hand_b)
    # corda puxada e flecha (só no quadro de preparar o tiro): peças de comprimento 1, postas no lugar a cada quadro (puxa)
    ARCOS[PECA] = (Vector(pts[0]), Vector(pts[-1]), Vector(pts[4]))
    for nm, mt, r in (('cordaA', cfg.get('corda', 'corda'), 0.1), ('cordaB', cfg.get('corda', 'corda'), 0.1),
                      ('haste', 'madeira_cl', 0.14), ('ponta', 'ferro_esc', 0.42), ('pena', 'asa_br', 0.38)):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=(0.02 if nm == 'ponta' else r), depth=1)
        for v in bm.verts: v.co.z += 0.5
        o = ob_bm(nm, bm, mt, hand_b, grp='arco'); o['so'] = 'A1'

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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from acoes import ACOES, aplica, entre, rastro, SUBS
CONJ_U = 0
root['E'] = ELEV; root['MG'] = 3.0  # câmera e pés a 3 px da borda de baixo (look, abaixo)
# braços em cada ação (giro do ombro para a frente; 1 = braço da arma, -1 = o outro / o do arco), por classe
# etapa 6 (29/12/2026): o A1 vai mais longe para trás, o A2 passa do ponto e o S (rastro) fica no meio do caminho
GOLPE = {'guerreiro': {'A1': {1: -3.05, -1: -0.75}, 'A2': {1: -0.55, -1: 0.65}, 'S': {1: -1.75, -1: 0.0}},  # arma erguida sobre o ombro e o golpe de cima para baixo
         'mago': {'A1': {1: -2.2, -1: -1.2}, 'A2': {1: -1.4, -1: -1.5}, 'S': {1: -1.8, -1: -1.35}},           # ergue o cajado e aponta para o alvo
         'arqueira': {'A1': {1: -1.3, -1: -1.45}, 'A2': {1: -0.9, -1: -1.6}, 'S': {1: -0.9, -1: -1.6}}}[CLS]  # arco à frente, a mão da corda puxa para trás
# mão (pulso) em cada ação: mantém a arma de pé quando o braço sobe (giro somado ao da mão parada)
PULSO = {'guerreiro': {'A1': (2.2, 0), 'A2': (-0.1, 0), 'S': (1.0, 0)}, 'mago': {'A1': (2.2, 0), 'A2': (0.6, 0), 'S': (1.4, 0)},
         'arqueira': {'A1': (0, 1.45), 'A2': (0, 1.6), 'S': (0, 1.6)}}[CLS]
# a capa e o cabelo comprido atrasam: o corpo recua e eles ficam para a frente; o golpe vai e eles ficam para trás
CAPA = {'A1': 0.0, 'S': 0.85, 'A2': 0.62, 'H': 0.02, 'D1': 0.35, 'D2': 0.08}
CABELO = {'A1': -0.12, 'S': 0.7, 'A2': 0.5, 'H': -0.15, 'D1': 0.3, 'D2': 0.0}
YAW = 0; HAND0 = tuple(hand.rotation_euler); HANDB0 = tuple(hand_b.rotation_euler); HANDBL = hand_b.location.copy()
BR = {'H': {1: 0.5, -1: 0.5}, 'D1': {1: -0.7, -1: -0.4}, 'D2': {1: -2.9, -1: -2.9}}
def pose(t, ac=None):
    for hip, s in hips: hip.rotation_euler = (0 if t is None else 0.55*math.sin(t + (0 if s < 0 else math.pi)), 0, 0)
    for s, sh in arms.items():
        a = (GOLPE.get(ac) or BR.get(ac) or {}).get(s)
        sh.rotation_euler = (a if a is not None else 0 if t is None else 0.45*math.sin(t + (math.pi if s < 0 else 0))*(0.5 if s > 0 else 1), s*0.18, 0)
    pa, pb = PULSO.get(ac, (0, 0))
    hand.rotation_euler = (HAND0[0] + pa, HAND0[1], HAND0[2]); hand_b.rotation_euler = (HANDB0[0] + pb, HANDB0[1], HANDB0[2]); hand_b.location = HANDBL
    if hand_b.parent != arms[-1]: hand_b.parent = arms[-1]
    body.rotation_euler = (0, 0, 0); head.rotation_euler = (0, 0, 0)
    if ac in ('A1', 'A2', 'S') and CLS == 'arqueira': mira('A1' if ac == 'A1' else 'A2')  # o S do arco é o próprio disparo
    if ac in ('A1', 'A2', 'S', '~') and CLS == 'mago': conjura(ac)
    # andando, a capa e o cabelo sobem quando o corpo desce e descem quando ele sobe (meio quadro de atraso)
    cape_e.rotation_euler = (CAPA[ac] if ac in CAPA else 0.08 + (0 if t is None else 0.18 + 0.08*math.cos(t*2)), 0, 0)
    cab_e.rotation_euler = (CABELO[ac] if ac in CABELO else 0 if t is None else 0.1 + 0.08*math.cos(t*2), 0, 0)
    body.location.z = 0 if t is None else 0.35*abs(math.sin(t))

def aponta(sh, d):
    """gira o ombro sh (no corpo) para o braço apontar na direção d (no referencial da raiz)"""
    db = Euler((0, 0, -body.rotation_euler[2])).to_matrix() @ Vector(d).normalized()
    sh.rotation_euler = Vector((0, 0, -1)).rotation_difference(db).to_euler()
def rel(o): return root.matrix_world.inverted() @ o.matrix_world
def mira(ac):
    """Arqueira de lado para o alvo: braço do arco esticado para a frente, a outra mão puxa a corda até o queixo (A1)
    e, ao soltar (A2), a mão vai um pouco para trás e a corda volta reta"""
    # virada para a direita da tela (sin do giro > 0), ela ficaria de costas: troca as mãos (o arco vai na outra)
    s = 1 if math.sin(YAW) > 0.01 else -1; ab, ap = arms[s], arms[-s]
    if hand_b.parent != ab: hand_b.parent = ab
    th = -0.8*s; body.rotation_euler = (0, 0, th); head.rotation_euler = (0, 0, 0.65*s)
    aponta(ab, (-0.42*s, -1, 0.06))
    vl = bpy.context.view_layer; vl.update()
    shR = rel(ap).translation; gr = rel(ab) @ Vector((0, 0, -3.2))
    alvo = Vector((gr.x - 1.8*s, shR.y - 1.4, gr.z + 1.6)) if ac == 'A2' else Vector((gr.x, shR.y - 3.0, gr.z + 0.9))
    aponta(ap, alvo - shR); vl.update()
    f = gr - rel(ap) @ Vector((0, 0, -3.2)); f.z = 0; f.normalize(); y = Vector((0, 0, 1)).cross(f)
    M = rel(ab).to_3x3().normalized(); T = Matrix((f, y, (0, 0, 1))).transposed()  # colunas: x para o alvo, z para cima
    R = M.inverted() @ T; hand_b.rotation_euler = R.to_euler()
    hand_b.location = Vector((0, 0, -3.2)) - R @ ARCOS['arma:arqueira:1'][2]; vl.update()  # o cabo do arco na mão
    if ac != 'A1': return
    inv = rel(hand_b).inverted(); mao = inv @ (rel(ap) @ Vector((0, 0, -3.2)))
    for o in meshes:
        if o.get('so') != 'A1': continue
        a, b, g = ARCOS[o['peca']]; nm = o.name.split('.')[-1]; d = g - mao
        seg_em = {'cordaA': (mao, a), 'cordaB': (mao, b), 'haste': (mao, mao + d*1.12), 'ponta': (mao + d*1.12, mao + d*1.12 + d.normalized()*1.1),
                  'pena': (mao + d.normalized()*0.2, mao + d.normalized()*1.4)}[nm]
        p0, p1 = seg_em; v = p1 - p0
        o.location = p0; o.rotation_euler = Vector((0, 0, 1)).rotation_difference(v.normalized()).to_euler(); o.scale = (1, 1, v.length)

CONJ = {'A1': 0.0, 'S': 0.55, 'A2': 1.0}  # onde cada quadro fica no caminho do feitiço (0 = cajado erguido, 1 = apontado)
def conjura(ac):
    """Mago: no A1 ergue o cajado bem alto, de pé, com a outra mão aberta para a frente (carregando a magia);
    no A2 estende o cajado com força para o alvo, a ponta à frente, e a outra mão vai para trás; S e '~' ficam no meio"""
    u = CONJ.get(ac, CONJ_U); L = lambda a, b: tuple(x*(1-u) + y*u for x, y in zip(a, b))
    th = 0.35*(1-u) - 0.25*u
    body.rotation_euler = (0.12*(1-u) - 0.1*u, 0, th); head.rotation_euler = (0, 0, -0.6*th)
    aponta(arms[1], L((0.25, -0.35, 1), (-0.1, -1, 0.55)))
    aponta(arms[-1], L((-0.2, -1, 0.35), (-0.5, 0.5, -0.8)))
    vl = bpy.context.view_layer; vl.update()
    d = Vector(L((0.05, -0.12, 1), (0, -0.75, 1))).normalized()
    M = rel(arms[1]).to_3x3().normalized(); hand.rotation_euler = (M.inverted() @ d.to_track_quat('Z', 'Y').to_matrix()).to_euler()

def camada(p):
    """liga a peça p; o corpo vira holdout (esconde o que fica atrás dele, sem aparecer)"""
    for o in meshes:
        mine = o['peca'] == p; corpo = o['peca'] == 'corpo'
        o.hide_render = not (mine or corpo); o.is_holdout = corpo and p != 'corpo'

DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']; res = {}
so = sys.argv[sys.argv.index('--so')+1].split(',') if '--so' in sys.argv else None
STY = {'guerreiro': 'metal', 'mago': 'cloth', 'arqueira': 'leather'}[CLS]
def minha(p):
    t = p.split(':')
    if len(t) < 2: return False
    if t[0] == 'arma': return t[1] == CLS
    return t[1] in ('L', 'any', STY)
PECAS = ['corpo'] + sorted({o['peca'] for o in meshes if o['peca'] != 'corpo' and minha(o['peca'])})
if so: PECAS = [p for p in PECAS if any(p.startswith(x) for x in so)]
if SEXO != SEXO0: PECAS = ['corpo', 'cabelo']
for p in PECAS:
    camada(p)
    for di, dn in enumerate(DIRS):
        for f in range(-1, 4 + len(ACOES)):
            ac = ACOES[f-4] if f >= 4 else None
            YAW = math.radians(45*di); pose(None if f < 0 or ac else f/4*2*math.pi, ac); aplica(root, math.radians(45*di), ac)
            for o in meshes:
                if o.get('so') or o.get('nao'): o.hide_render = o['peca'] != p or (o.get('so', ac) != ac) or (o.get('nao') == ac)
            setp('id'); A = rr('/tmp/_id_%s%s.exr' % (CLS, SEXO)); setp('luz'); B = rr('/tmp/_luz_%s%s.exr' % (CLS, SEXO)); setp('nor'); N = rr('/tmp/_nor_%s%s.exr' % (CLS, SEXO))
            idm = np.where(A[..., 3] > .5, np.rint(A[..., 0]*64-1), -1); gm = np.where(A[..., 3] > .5, np.rint(A[..., 1]*128-1), -1)
            q = np.stack([idm, B[..., 0], A[..., 3], gm, A[..., 2]*100, N[..., 0], N[..., 1], N[..., 2]], -1)
            if ac == 'S' and p.startswith('arma:') and CLS != 'arqueira':  # o rastro da arma: o caminho do A1 até aqui
                setp('id'); subs = []
                for u in SUBS:
                    entre(u, [GOLPE, PULSO]); CONJ_U = u*CONJ['S']; pose(None, '~'); aplica(root, YAW, '~')
                    C = rr('/tmp/_sub_%s%s.exr' % (CLS, SEXO))
                    subs.append((np.where(C[..., 3] > .5, np.rint(C[..., 0]*64-1), -1), C[..., 3], np.where(C[..., 3] > .5, np.rint(C[..., 1]*128-1), -1), C[..., 2]*100))
                pose(None, ac); aplica(root, YAW, ac); q = rastro(q, subs, UP)
            res['%s|%s_%d' % (p, dn, f+1)] = q.astype(np.float16)
    print('camada', p, flush=True)
fn = os.path.join(OUT, 'herois_%s.npz' % CLS if SEXO == SEXO0 else 'herois_%s_%s.npz' % (CLS, SEXO))
if so and os.path.exists(fn):  # só algumas peças: junta com o que já estava renderizado
    old = np.load(fn); assert list(old['mats']) == MATS, 'materiais mudaram: renderize tudo de novo'
    PECAS = list(old['pecas']) + [p for p in PECAS if p not in list(old['pecas'])]
    res = {**{k: old[k] for k in old.files if k not in ('mats', 'pecas')}, **res}
np.savez_compressed(fn, mats=np.array(MATS), pecas=np.array(PECAS), **res)
print('OK', CLS, len(PECAS), 'camadas', MATS)
