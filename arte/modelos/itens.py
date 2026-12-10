# Ecos de Valdoria - materiais dos monstros, itens de pedido e consumíveis no Blender (etapa 5 da troca da arte).
# Não roda sozinho: o construcoes.py executa este arquivo (usa as mesmas peças: box, sph, cone, seg, emp...).
# Uso (a partir de arte/):  python3 modelos/construcoes.py --who mat_slime   (ou con_slime)
# Tudo fica em pé, de frente para a câmera (plano X-Z, fino em Y), como um ícone caído no chão; até 14 de largura e 14 de altura.
import json
IC = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'itens_cores.json')))
def CM(k): return IC['m'][k][1]
def CK(k): return IC['c'][k][1]
def G(n, p): return emp(n, (0, 0, 0), p)

def chapa(nome, pts, esp, mat, par, off=(0, 0), ang=0, y=0, bev=0.3):
    """forma plana (pontos x,z) com espessura esp em Y, girada ang graus e posta em off"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    bm = bmesh.new()
    vs = [bm.verts.new((off[0] + x*ca - z*sa, y - esp/2, off[1] + x*sa + z*ca)) for x, z in pts]
    f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, esp, 0), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev:
        try: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=1, affect='EDGES', clamp_overlap=True)
        except Exception: pass
    return ob_bm(nome, bm, mat, par, smooth=False)

def perfil(L, w0, w1=0.08, curv=0.0, n=10, bul=0.0):
    """contorno de uma forma comprida (dente, chifre, pena, espinho): largura w0 na base, w1 na ponta, curvando curv"""
    E, D = [], []
    for i in range(n + 1):
        t = i/n; x = curv*L*t*t; z = L*t; dx = 2*curv*L*t; l = math.hypot(dx, L); nx, nz = L/l, -dx/l
        w = max(0.08, (w0 + (w1 - w0)*t)*(1 + bul*math.sin(math.pi*t)))/2
        E.append((x + nx*w, z + nz*w)); D.append((x - nx*w, z - nz*w))
    return E + D[::-1]

def oval(rx, rz, n=16, cx=0, cz=0, a0=0):
    return [(cx + rx*math.cos(a0 + 2*math.pi*i/n), cz + rz*math.sin(a0 + 2*math.pi*i/n)) for i in range(n)]

def tubo(nome, pts, r0, r1, mat, par, n=10):
    k = len(pts) - 1
    for i in range(k):
        ra = r0 + (r1 - r0)*i/k; rb = r0 + (r1 - r0)*(i + 1)/k
        seg('%s%d' % (nome, i), pts[i], pts[i + 1], ra, rb, mat, par, n=n)
        if i: sph('%sj%d' % (nome, i), ra, pts[i], mat, par)

def arco(cx, cz, R, a0, a1, n=8, y=0):
    return [(cx + R*math.cos(math.radians(a0 + (a1 - a0)*i/n)), y, cz + R*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]

def espiral(cx, cz, R0, R1, a0, a1, n=12, y=0):
    return [(cx + (R0 + (R1 - R0)*i/n)*math.cos(math.radians(a0 + (a1 - a0)*i/n)), y, cz + (R0 + (R1 - R0)*i/n)*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]

def brilho(par, x, z, r=0.6, y=-2.4):
    sph('brilho', r, (x, y, z), 'branco', par, s=(1, 0.5, 1.3))

def frasco(par, cor, alto=False, larg=1.0, vidro='#c8e0f0'):
    """frasco de vidro com o líquido, gargalo e rolha"""
    f = G('frasco', par)
    if alto: sph('liq', 1, (0, 0, 3.8), cor, f, s=(2.9*larg, 2.6, 3.8)); gz = 7.4
    else: sph('liq', 1, (0, 0, 3.7), cor, f, s=(3.8*larg, 3.2, 3.7)); gz = 7.3
    cone('garg', 1.3, 1.1, 2.4, (0, 0, gz + 0.9), vidro, par, seg=10); cone('aro', 1.6, 1.6, 0.6, (0, 0, gz + 2.0), vidro, par, seg=10)
    cone('rolha', 1.0, 1.25, 1.6, (0, 0, gz + 3.0), 'madeira', par, seg=8); brilho(par, -1.5, gz - 2.4)
    return f

def pena(par, cor, L=12, ang=-30, curv=0.12, w=4.6, ponta=None, raque='creme', off=(0, 0.6)):
    p = G('pena', par); chapa('vexilo', perfil(L, w*0.75, 0.3, curv, 12, bul=0.6), 0.9, cor, p, off=off, ang=ang)
    a = math.radians(ang); pts = [(off[0] + (curv*L*t*t)*math.cos(a) - (L*t)*math.sin(a), -0.6, off[1] + (curv*L*t*t)*math.sin(a) + (L*t)*math.cos(a)) for t in (0, 0.35, 0.7, 1.0)]
    tubo('raque', [(pts[0][0] + math.sin(a)*1.6, -0.6, pts[0][2] - math.cos(a)*1.6)] + pts, 0.35, 0.18, raque, p, n=6)
    if ponta:
        q = G('ponta', par); t0 = 0.72; P0 = [(curv*L*t*t, L*t) for t in (t0,)]
        chapa('ponta', perfil(L*(1 - t0), w*0.75*1.3, 0.3, curv*0.5, 5), 1.0, ponta, q,
              off=(off[0] + P0[0][0]*math.cos(a) - P0[0][1]*math.sin(a), off[1] + P0[0][0]*math.sin(a) + P0[0][1]*math.cos(a)), ang=ang, y=-0.1)
    return p

def dente(par, cor, L=11, w=4.4, curv=0.18, ang=-20, off=(0, 0.5), raiz=None, nome='dente'):
    d = G(nome, par); chapa(nome, perfil(L, w, 0.2, curv, 10), 3.0, cor, d, off=off, ang=ang, bev=0.6)
    if raiz: chapa(nome + 'r', perfil(L*0.22, w + 0.4, w*0.85, 0, 2), 3.3, raiz, d, off=off, ang=ang, bev=0.4)
    return d

def gema(nome, r, loc, mat, par, h=1.5, seg_=6, rot=(0, 0, 0)):
    g = G(nome, par)
    cone(nome + 'c', r, r*0.55, r*h*0.5, (loc[0], loc[1], loc[2] + r*h*0.25), mat, g, seg=seg_, rot=rot)
    cone(nome + 'b', 0.05, r, r*h, (loc[0], loc[1], loc[2] - r*h*0.5), mat, g, seg=seg_, rot=rot)
    return g

def cogumelo(par, chapeu, haste='creme', pintas='branco', R=5.2, H=4.2):
    c = G('cog', par); seg('haste', (0, 0, 0.2), (0, 0, H + 1), 1.6, 1.3, haste, c, n=10)
    h = G('chapeu', par); sph('chapeu', 1, (0, 0.4, H + 1.4), chapeu, h, s=(R, R*0.8, R*0.62), cut=lambda v: v.z < -0.25)
    if pintas:
        for i, (x, z) in enumerate(((-2.6, H + 2.4), (0.6, H + 3.6), (2.8, H + 2.0), (-0.6, H + 1.8))): sph('pinta%d' % i, 0.75, (x, -2.9 + abs(x)*0.25, z), pintas, h, s=(1, 0.5, 0.8))

def flor(par, petala, miolo='amarelo', caule='#4a8a3a', n=6, R=2.6, Z=8.5):
    c = G('caule', par); tubo('caule', [(0, 0, 0), (0.4, 0, 3), (-0.2, 0, 6), (0, 0, Z)], 0.45, 0.35, caule, c, n=6)
    chapa('folha', perfil(4.4, 0.4, 0.1, 0.25, 6, bul=3.5), 0.6, caule, c, off=(0.2, 2.0), ang=-55)
    chapa('folha2', perfil(3.6, 0.4, 0.1, -0.25, 6, bul=3.5), 0.6, caule, c, off=(-0.1, 3.6), ang=60)
    f = G('flor', par)
    for i in range(n):
        a = 2*math.pi*i/n; chapa('pet%d' % i, oval(R*0.55, R*0.32, 10, cx=R*0.6), 0.7, petala, f, off=(0, Z), ang=math.degrees(a), y=-0.4)
    sph('miolo', R*0.38, (0, -0.9, Z), miolo, f, s=(1, 0.6, 1))

def escamaF(par, cor, w=11, h=12, nome='escama'):
    """escama ou escudo: oval em cima, ponta embaixo, abaulado no meio"""
    e = G(nome, par)
    up = [(-math.cos(math.pi*i/10)*w/2, h*0.45 + math.sin(math.pi*i/10)*h*0.55) for i in range(11)]
    dn = [(math.cos(math.pi/2*i/6)*w/2, h*0.45*(1 - math.sin(math.pi/2*i/6))) for i in range(1, 7)]
    chapa(nome, up + dn + [(-x, z) for x, z in dn[::-1][1:]], 1.6, cor, e, bev=0.5)
    sph(nome + 'b', 1, (0, -0.6, h*0.5), cor, e, s=(w*0.36, 0.7, h*0.38))
    return e

def pano(par, cor, w=11, h=9, dobra=None, pts=None):
    p = G('pano', par); P = pts or [(-w/2, 0.6), (w/2, 0.6), (w/2 - 1.0, h*0.6), (w*0.2, h), (-w*0.25, h - 0.6), (-w/2 + 0.8, h*0.55)]
    chapa('pano', P, 0.9, cor, p, bev=0.3)
    if dobra: chapa('dobra', [(-w/2, 0.6), (w*0.1, 0.6), (-w/2 + 1.6, h*0.45)], 1.2, dobra, p, y=-0.3, bev=0.2)
    return p

def papel(par, cor='papel', linhas='#6a5a48', rasgo=False, w=10, h=12, runa=None):
    p = G('papel', par)
    P = [(-w/2, 0.5), (w/2, 0.5), (w/2, h - 1.5), (w/2 - 1.5, h), (-w/2, h)] if not rasgo else [(-w/2, 0.5), (w/2 - 1, 0.5), (w/2, 2.5), (w/2 - 0.8, 4.4), (w/2, 6.4), (w/2 - 0.6, h), (-w/2, h)]
    chapa('folha', P, 0.6, cor, p, ang=-6, bev=0.15)
    for i in range(4 if not runa else 2):
        box('linha%d' % i, (w*0.62 - (i % 2)*1.6, 0.3, 0.45), (-0.6 - (i % 2)*0.6 - i*0.15, -0.5, h - 2.6 - i*1.9 - (2.6 if runa else 0)), linhas, p, bevel=0, rot=(0, math.radians(6), 0))
    if runa: glifo('runa', 0.3, -0.6, h - 3.6, 2.6, 2, p, mat=runa)
    return p

def joia(par, cor, pedra, R=3.2, Z=5.0, corrente=True):
    j = G('joia', par)
    cone('aro', R, R, 0.9, (0, 0, Z), cor, j, rot=(math.pi/2, 0, 0), seg=16)
    if corrente: tubo('corr', arco(0, Z + R*0.9, R*0.9, 200, -20, 8), 0.3, 0.3, cor, j, n=6)
    gema('pedra', R*0.6, (0, -0.7, Z), pedra, G('pedraG', par), h=1.3, seg_=8, rot=(math.pi/2, 0, 0))

def cristais(par, cor, lista=((0, 0, 8, 2.0, 0), (-2.6, 0, 5.5, 1.5, 22), (2.6, 0.4, 6, 1.6, -20))):
    c = G('cristais', par)
    for i, (x, y, h, r, a) in enumerate(lista):
        g = G('c%d' % i, c); ar = math.radians(a)
        cone('corpo%d' % i, r, r, h*0.7, (x - math.sin(ar)*h*0.35, y, h*0.35*math.cos(ar)), cor, g, seg=6, rot=(0, -ar, 0))
        cone('ponta%d' % i, r, 0.05, h*0.3, (x - math.sin(ar)*h*0.85, y, h*0.85*math.cos(ar)), cor, g, seg=6, rot=(0, -ar, 0))

def chama(par, base='fogo', miolo='#ffe080', H=9, R=3.2):
    f = G('chama', par)
    sph('chama', 1, (0, 0, H*0.32), base, f, s=(R, R*0.8, H*0.34)); cone('lingua', R*0.8, 0.1, H*0.55, (0, 0, H*0.7), base, f, seg=10)
    sph('miolo', 1, (0, -1.2, H*0.3), miolo, G('miolo', par), s=(R*0.55, R*0.45, H*0.22))

def osso(par, cor, L=12, ang=35, r=1.1, nome='osso'):
    o = G(nome, par); a = math.radians(ang); dx, dz = math.cos(a)*L/2, math.sin(a)*L/2; cz = 5.5
    seg(nome, (-dx, 0, cz - dz), (dx, 0, cz + dz), r, r, cor, o, n=10)
    for s_ in (-1, 1):
        px, pz = s_*dx, cz + s_*dz; nx, nz = -math.sin(a)*1.1, math.cos(a)*1.1
        sph(nome + 'a%d' % s_, r*1.35, (px + nx, 0, pz + nz), cor, o); sph(nome + 'b%d' % s_, r*1.35, (px - nx, 0, pz - nz), cor, o)

def pote(par, cor, tampa='madeira', conteudo=None, R=4.2, H=7):
    p = G('pote', par); cone('pote', R*0.85, R, H*0.8, (0, 0, H*0.4), cor, p, seg=14); cone('borda', R*0.95, R*0.95, H*0.15, (0, 0, H*0.85), cor, p, seg=14)
    t = G('tampa', par); cone('tampa', R*0.9, R*0.7, 1.0, (0, 0, H + 0.4), tampa, t, seg=12); sph('pega', 0.8, (0, 0, H + 1.2), tampa, t)
    box('rotulo', (R*1.1, 0.4, H*0.35), (0, -R*0.88, H*0.42), 'papel', p, bevel=0.1)

# ------------------------------------------------------------- MATERIAIS -------------------------------------------------------------
def M_slime(b):
    g = G('gel', b); sph('gel', 1, (0, 0, 2.6), CM('slime'), g, s=(5.6, 4.0, 2.8), lumpy=0.5, seed=2, cut=lambda v: v.z < -0.6)
    for i, (x, z) in enumerate(((-2.4, 4.2), (1.6, 4.8), (3.4, 3.2))): sph('musgo%d' % i, 1.0, (x, -1.2, z), '#2e8a3a', g, lumpy=0.3, seed=i)
    brilho(b, -1.8, 3.6, 0.8, -3.2)
def M_esquilo(b):
    c = G('cauda', b); P = espiral(0.6, 6.2, 4.6, 1.2, -110, 250, 12)
    tubo('cauda', P, 2.3, 0.9, CM('esquilo'), c, n=10); sph('tufo', 1.3, P[-1], '#f0b070', G('tufo', b))
def M_lobo(b): dente(b, CM('lobo'), L=12, w=4.4, curv=0.2, ang=-22, off=(-1.2, 0.4), raiz='#b8a888')
def M_aranha(b):
    c = G('carretel', b); cone('fio', 3.0, 3.0, 8.0, (0, 0, 5.2), CM('aranha'), c, rot=(0, math.pi/2, 0), seg=14)
    for s_ in (-1, 1): cone('lado%d' % s_, 4.2, 4.2, 1.0, (s_*4.5, 0, 5.2), 'madeira', G('l%d' % s_, b), rot=(0, math.pi/2, 0), seg=14)
    tubo('solto', [(2.0, -2.8, 3.2), (3.4, -3.0, 1.6), (5.4, -2.6, 0.6)], 0.25, 0.25, CM('aranha'), c, n=5)
    for i in range(3): box('volta%d' % i, (0.3, 0.3, 5.8), (-2.4 + i*2.4, -2.95, 5.2), '#a8a0c0', c, bevel=0, rot=(0, 0.35, 0))
def M_esqueleto(b): osso(b, CM('esqueleto'), L=11, ang=35)
def M_orc(b): dente(b, CM('orc'), L=11, w=5.6, curv=0.1, ang=-35, off=(-2.4, 1.2), raiz='#c86a5a')
def M_golem(b):
    g = G('pedra', b); cone('disco', 5.4, 5.4, 3.0, (0, 0, 5.6), CM('golem'), g, rot=(math.pi/2, 0, 0), seg=9)
    for i in range(4): box('rach%d' % i, (0.4, 0.4, 2.0), (3.0*math.cos(i*1.7), -1.6, 5.6 + 3.0*math.sin(i*1.7)), '#5a554c', g, bevel=0, rot=(0, i*0.9, 0))
    gema('nucleo', 2.2, (0, -1.8, 5.6), '#5ad0ff', G('nucleoG', b), h=1.4, seg_=8, rot=(math.pi/2, 0, 0))
def M_mimico(b):
    d = G('dente', b); chapa('dente', [(-4.2, 11), (4.2, 11), (0.6, 1.0), (-0.6, 1.0)], 2.6, CM('mimico'), d, bev=0.5)
    chapa('gengiva', [(-4.8, 13), (4.8, 13), (4.4, 10.4), (-4.4, 10.4)], 3.0, '#c83a4a', G('geng', b), bev=0.5)
def M_esporinho(b): cogumelo(b, CM('esporinho'))
def M_esporov(b):
    s = G('saco', b); sph('saco', 1, (0, 0, 3.8), CM('esporov'), s, s=(4.4, 3.4, 3.8), lumpy=0.3, seed=4)
    cone('colo', 1.6, 1.0, 2.2, (0, 0, 8.0), CM('esporov'), s, seg=10); cone('cordao', 1.5, 1.5, 1.0, (0, 0, 7.6), 'corda', b, seg=10)
    for i, (x, z) in enumerate(((-1.8, 4.4), (1.6, 2.8), (0.6, 5.6), (-0.4, 2.2))): sph('po%d' % i, 0.55, (x, -3.3, z), '#9aff6a', s)
    for i, (x, z) in enumerate(((-3.6, 10.6), (2.8, 11.4), (0.2, 12.4))): sph('nuvem%d' % i, 0.7, (x, -1, z), '#b8ff8a', G('nuv', b))
def M_verme(b):
    v = G('casca', b)
    for i in range(6):
        x = -5 + i*2.0; r = 2.3 - abs(i - 2.2)*0.32; sph('anel%d' % i, 1, (x, 0, 3.0 + math.sin(i*0.9)*0.8), CM('verme') if i % 2 else '#b85a7a', v, s=(1.2, r, r))
def M_salgueiro(b):
    g = G('galho', b); tubo('galho', [(-5, 0, 1.2), (-1.5, 0, 4.4), (1.8, 0, 7.2), (4.6, 0, 11)], 1.0, 0.45, 'madeira', g, n=8)
    tubo('ramo', [(0.2, 0, 5.8), (2.8, 0, 6.2), (4.6, 0, 5.0)], 0.5, 0.3, 'madeira', g, n=6)
    f = G('folhas', b)
    for i, (x, z, a) in enumerate(((-2.4, 3.6, 70), (1.0, 6.6, 110), (4.4, 11.2, 30), (4.6, 5.0, -40), (-0.8, 5.2, 140))): chapa('folha%d' % i, perfil(3.6, 0.3, 0.1, 0.15, 6, bul=4.5), 0.6, CM('salgueiro'), f, off=(x, z), ang=a - 90, y=-0.5)
def M_salgueiroA(b):
    g = G('gota', b); sph('gota', 1, (0, 0, 4.0), CM('salgueiroA'), g, s=(3.8, 3.2, 3.8)); cone('ponta', 2.9, 0.1, 6.0, (0, 0, 8.8), CM('salgueiroA'), g, seg=14)
    sph('bolha', 0.6, (1.2, -3.0, 3.0), '#ffe8a0', g); brilho(b, -1.4, 5.6, 0.8, -3.0)
def M_guaxinim(b):
    P = espiral(1.0, 5.4, 4.4, 2.0, -130, 120, 10)
    for i in range(len(P) - 1):
        c = G('fx%d' % i, b); r = 2.1 - i*0.1; seg('f%d' % i, P[i], P[i + 1], r, r - 0.1, '#2e2e34' if i % 2 else '#a8a8b2', c, n=10); sph('j%d' % i, r, P[i + 1], '#2e2e34' if i % 2 else '#a8a8b2', c)
def M_jiboia(b):
    escamaF(b, CM('jiboia'), w=10, h=12)
    for i in range(3): chapa('padrao%d' % i, oval(1.0, 0.7, 8, cx=-1.8 + i*1.8, cz=6.4 - (i % 2)*1.6), 0.6, '#c8b048', G('pad', b), y=-1.3, bev=0.1)
def M_pegrande(b):
    t = G('tufo', b)
    for i, (x, z, r) in enumerate(((0, 3.4, 3.6), (-3.0, 2.6, 2.6), (3.0, 2.8, 2.6), (-1.4, 6.2, 2.4), (1.8, 6.0, 2.2), (0.2, 8.4, 1.6))): sph('pelo%d' % i, r, (x, 0, z), CM('pegrande') if i % 2 else '#9a7a52', t, lumpy=0.5, seed=i)
    for i in range(5): seg('fio%d' % i, (-2 + i, -0.5, 8 + (i % 2)), (-2.6 + i*1.3, -0.8, 10.4 + (i % 3)*0.6), 0.35, 0.1, '#5a3a20', t, n=5)
def M_lanterna(b):
    chama(b, '#ff8a20', '#fff0a0', H=10, R=3.6)
    for i, (x, z) in enumerate(((-4, 9), (3.6, 11), (4.4, 6))): sph('fag%d' % i, 0.5, (x, -1, z), '#ffe080', G('fag', b))
def M_duende(b):
    l = G('lasca', b); chapa('lasca', [(-4.8, 1), (-2, 0.4), (4.6, 2.4), (5.2, 4.2), (3.4, 8.4), (0.6, 9.6), (-3.2, 7.4), (-5.4, 4)], 3.2, CM('duende'), l, ang=-8, bev=0.6)
    for i in range(3): box('veio%d' % i, (6.0 - i, 0.3, 0.35), (0, -1.75, 3.2 + i*2.0), '#5a3a1c', l, bevel=0, rot=(0, -0.3, 0))
    cone('prego', 0.9, 0.05, 3.2, (3.8, -1, 8.6), 'ferro_esc', G('prego', b), rot=(0, -0.7, 0), seg=6)
def M_totem(b):
    pena(b, CM('totem'), L=12, ang=-28, ponta='#2a1a2a')
    c = G('conta', b); sph('conta', 1.1, (-0.2, -1.0, 2.0), 'turq', c); sph('conta2', 0.9, (0.6, -1.0, 0.5), 'ouro', c)
def M_raposa(b):
    c = G('cauda', b); P = [(-5.2, 0, 1.6), (-3.0, 0, 3.4), (-0.4, 0, 5.4), (2.4, 0, 7.6), (4.4, 0, 10.4)]
    for i in range(len(P) - 1): seg('c%d' % i, P[i], P[i + 1], 1.4 + i*0.55, 1.95 + i*0.55, '#e07030', c, n=10); sph('j%d' % i, 1.95 + i*0.55, P[i + 1], '#e07030', c)
    sph('ponta', 2.2, (5.0, 0, 11.6), CM('raposa'), G('ponta', b), s=(1, 1, 1.15))
def M_morcego(b):
    a = G('asa', b); P = [(-5.6, 2.4), (-3.2, 3.6), (-1.6, 2.2), (0.4, 3.6), (2.2, 2.0), (4.4, 3.8), (6.2, 2.6), (5.2, 9.0), (2.2, 11.2), (-1.6, 10.4), (-5.0, 7.0)]
    chapa('membrana', P, 0.8, CM('morcego'), a, bev=0.2)
    o = G('ossos', b)
    for i, (x, z) in enumerate(((-3.2, 3.6), (0.4, 3.6), (4.4, 3.8))): seg('dedo%d' % i, (2.2, -0.5, 11.0), (x, -0.5, z), 0.4, 0.25, '#2a1e34', o, n=5)
    cone('garra', 0.6, 0.05, 1.6, (2.2, -0.5, 12.0), 'osso', o, seg=6)
def M_esqArq(b):
    h = G('haste', b); seg('haste', (-4.6, 0, 1.0), (1.6, 0, 7.2), 0.5, 0.5, 'madeira', h, n=8)
    for s_ in (-1, 1): chapa('pluma%d' % s_, [(0, 0), (1.6*s_, -0.6), (2.2*s_, 2.4), (0, 3.2)], 0.4, '#c8323a', h, off=(-4.2, 1.2), ang=-45, bev=0.1)
    chapa('ponta', [(-2.4, 0), (2.4, 0), (0, 6.2)], 1.8, CM('esqArq'), G('ponta', b), off=(2.2, 7.6), ang=-45, bev=0.5)
def M_zumbi(b):
    r = G('rocha', b); sph('rocha', 1, (0, 0, 3.4), CM('zumbi'), r, s=(5.4, 3.4, 3.4), lumpy=0.7, seed=6)
    cristais(b, '#7ad8ff', ((0.6, -1.0, 9.6, 1.4, -6), (-2.6, -0.6, 7.2, 1.2, 24), (3.0, -0.4, 6.8, 1.1, -26)))
def M_wyrm(b):
    escamaF(b, CM('wyrm'), w=11, h=13)
    for i in range(3): box('estria%d' % i, (0.5, 0.4, 6.0 - i), (-2.6 + i*2.6, -1.4, 6.6), '#7a1a24', G('est', b), bevel=0)
    sph('brilhoE', 0.9, (-2.6, -1.4, 9.4), '#ff8a8a', G('bril', b), s=(1, 0.5, 1.4))
def M_mestreMasc(b):
    m = G('mascara', b); sph('rosto', 1, (0, 0, 6.6), CM('mestreMasc'), m, s=(5.0, 2.2, 6.2), cut=lambda v: v.y > 0.3)
    for s_ in (-1, 1): chapa('olho%d' % s_, oval(1.4, 0.8, 10), 0.6, 'vazio', G('olhos', b), off=(s_*2.0, 7.6), ang=s_*-15, y=-2.2)
    chapa('boca', oval(1.8, 0.5, 10), 0.6, 'vazio', G('boca', b), off=(0, 3.6), y=-2.0)
    tubo('racha', [(1.0, -2.3, 12.4), (0.2, -2.3, 10.2), (1.4, -2.3, 8.6), (0.6, -2.3, 6.0)], 0.3, 0.2, 'vazio', G('racha', b), n=4)
    for s_ in (-1, 1): seg('marca%d' % s_, (s_*1.6, -2.1, 6.4), (s_*2.4, -2.0, 4.6), 0.35, 0.2, '#a83030', G('marca', b), n=4)
def M_totemAnciao(b):
    t = G('madeira', b); chapa('tabua', [(-4.6, 0.6), (4.6, 0.6), (5.0, 9.6), (3.4, 12.4), (-3.4, 12.4), (-5.0, 9.6)], 2.6, CM('totemAnciao'), t, bev=0.5)
    for i in range(3): box('veio%d' % i, (0.3, 0.3, 9.6), (-3.2 + i*3.2, -1.4, 6.4), '#4a3c2c', t, bevel=0)
    glifo('runa', 0, -1.6, 6.6, 4.4, 3, G('runaG', b), mat='#6ae07a')
    chapa('musgo', oval(2.0, 0.9, 10), 0.8, '#4a8a3a', G('musgo', b), off=(-2.4, 11.6), y=-1.0)
def M_raposaAnc(b):
    p = G('perola', b); sph('perola', 4.0, (0, 0, 5.4), CM('raposaAnc'), p); brilho(b, -1.6, 7.0, 1.0, -3.6)
    a = G('aura', b)
    for i in range(8): ang = i*45; chapa('raio%d' % i, perfil(2.6, 0.9, 0.1, 0, 3), 0.4, '#ffd06a', a, off=(math.cos(math.radians(ang + 90))*4.8, 5.4 + math.sin(math.radians(ang + 90))*4.8), ang=ang, y=0.8, bev=0)
def M_senhorOssos(b):
    c = G('coroa', b); cone('aro', 5.4, 5.4, 3.0, (0, 0, 2.4), CM('senhorOssos'), c, seg=18)
    for i in range(5):
        a = math.radians(-60 + i*30); x = math.sin(a)*5.0; y = -math.cos(a)*5.0
        cone('ponta%d' % i, 1.1, 0.1, 4.2 if i % 2 == 0 else 3.0, (x, y, 5.6 if i % 2 == 0 else 5.0), 'osso', G('p%d' % i, b), seg=6)
    for i, x in enumerate((-3.0, 0, 3.0)): gema('g%d' % i, 0.9, (x, -5.0 + abs(x)*0.4, 2.4), 'rubi' if i != 1 else '#8a3ab8', G('gg', b), h=1.2, rot=(math.pi/2, 0, 0))
def M_lagarto(b):
    c = G('crista', b); P = [(-5.6, 1), (5.6, 1), (5.0, 3.2), (4.0, 7.0), (3.0, 4.0), (1.8, 9.4), (0.6, 4.4), (-0.8, 11), (-1.8, 4.6), (-3.2, 9.0), (-4.0, 4.0), (-5.4, 6.4)]
    chapa('crista', P, 1.0, CM('lagarto'), c, bev=0.25)
    for i, x in enumerate((-3.2, -0.8, 1.8, 4.0)): seg('vareta%d' % i, (x, -0.6, 1.2), (x, -0.6, (9.0, 11, 9.4, 7.0)[i] - 1.2), 0.25, 0.15, '#a83a1a', c, n=4)
    box('base', (11.4, 1.6, 1.6), (0, 0, 1.0), '#7ab040', G('base', b), bevel=0.4)
def M_abutre(b): pena(b, '#8a7050', L=12.5, ang=25, curv=-0.12, ponta='#e8dcc0', off=(-1.0, 0.6))
def M_cacto(b):
    e = G('espinho', b); chapa('espinho', perfil(13, 1.6, 0.1, 0.05, 8), 1.4, '#e8e0b0', e, off=(-4.0, 0.6), ang=-35, bev=0.3)
    chapa('base', perfil(3.0, 2.6, 1.6, 0, 2), 2.0, CM('cacto'), G('base', b), off=(-4.0, 0.6), ang=-35, bev=0.4)
def M_chacal(b):
    o = G('orelha', b); chapa('orelha', perfil(11, 7.0, 0.3, 0.1, 8, bul=0.25), 1.6, CM('chacal'), o, off=(0, 0.6), ang=-8, bev=0.5)
    chapa('dentro', perfil(8, 4.2, 0.2, 0.1, 6, bul=0.25), 0.8, '#e8a0a0', G('dentro', b), off=(0.2, 1.6), ang=-8, y=-0.7, bev=0.2)
def M_escorpiao(b):
    P = espiral(0.4, 6.0, 4.4, 2.4, -100, 140, 7)
    for i in range(len(P) - 1):
        r = 1.8 - i*0.1; sph('gom%d' % i, r, P[i], CM('escorpiao') if i % 2 else '#a02a1c', G('g%d' % i, b))
    f = G('ferrao', b); sph('bulbo', 1.7, P[-1], '#e8b040', f); x, y, z = P[-1]
    chapa('ferrao', perfil(4.0, 1.6, 0.1, 0.35, 6), 1.2, '#2a1a1a', f, off=(x - 0.6, z + 0.8), ang=60, y=-0.4)
def M_serpente(b):
    s = G('pele', b); P = espiral(0, 5.0, 4.6, 0.8, -90, 560, 22)
    tubo('pele', P, 1.4, 0.7, CM('serpente'), s, n=8)
    for i in range(0, 20, 3): sph('mancha%d' % i, 0.55, (P[i][0], -1.2, P[i][2]), '#8a5a2a', s, s=(1, 0.5, 1))
def M_escaravelho(b):
    e = G('elitro', b); sph('elitro', 1, (0, 0, 6.0), CM('escaravelho'), e, s=(4.4, 2.0, 6.0), cut=lambda v: v.y > 0.2)
    box('sutura', (0.5, 0.4, 10.0), (0, -1.95, 6.0), '#1a5a4a', e, bevel=0)
    brilho(b, -1.8, 8.6, 0.9, -1.9); sph('reflexo', 0.6, (1.6, -1.7, 4.2), '#a8ffe0', G('ref', b), s=(1, 0.5, 2.4))
def M_saqueador(b):
    pano(b, CM('saqueador'), w=12, h=10, dobra='#7a2424')
    for i, (x, z) in enumerate(((-2.4, 4.4), (1.0, 3.2), (2.8, 6.6), (-0.4, 7.4), (3.6, 2.2))): sph('bola%d' % i, 0.6, (x, -0.7, z), '#f0dca0', G('bolas', b), s=(1, 0.4, 1))
    tubo('no', [(-6, 0, 0.8), (-6.4, -0.4, 3.0), (-5.4, -0.6, 4.4)], 0.6, 0.4, CM('saqueador'), G('no', b), n=6)
def M_besouroT(b):
    a = G('asa', b); chapa('asa', perfil(12.5, 2.6, 0.6, 0.1, 10, bul=1.4), 0.5, CM('besouroT'), a, off=(-2.4, 0.6), ang=-18, bev=0.15)
    for i in range(4): seg('veia%d' % i, (-2.2 + i*0.2, -0.4, 1.0 + i*0.3), (-0.6 + i*1.3 + (i == 3)*0.2, -0.4, 4 + i*2.6), 0.18, 0.12, '#1a2a5a', a, n=4)
    brilho(b, -0.4, 7.0, 0.7, -0.6)
def M_mumia(b):
    r = G('rolo', b); cone('rolo', 3.6, 3.6, 5.4, (0, 0, 4.4), CM('mumia'), r, rot=(math.pi/2, 0, 0), seg=16)
    for i in range(3): cone('volta%d' % i, 2.6 - i*0.8, 2.6 - i*0.8, 5.6, (0, -0.1, 4.4), '#c8b898', G('v%d' % i, b), rot=(math.pi/2, 0, 0), seg=14) if i == 1 else None
    f = G('faixa', b); chapa('faixa', [(-0.6, 0), (2.4, 0), (6.4, 0.4), (6.4, 2.2), (2.4, 1.8)], 0.5, CM('mumia'), f, off=(0.6, 0.4), y=-1.0, bev=0.1)
    for i in range(3): box('mancha%d' % i, (0.8, 0.3, 0.5), (3.0 + i*1.1, -1.3, 1.4), '#a89070', f, bevel=0)
def M_sentinela(b):
    l = G('lamina', b); P = perfil(12, 3.2, 0.3, 0.32, 12, bul=0.35)
    chapa('lamina', P, 0.9, CM('sentinela'), l, off=(-3.2, 2.6), ang=-25, bev=0.3)
    c = G('cabo', b); seg('cabo', (-4.6, 0, 0.4), (-3.0, 0, 3.0), 0.75, 0.75, 'madeira_esc', c, n=8); box('guarda', (3.4, 1.2, 0.8), (-3.0, 0, 3.0), 'ouro', c, bevel=0.2, rot=(0, -0.45, 0))
def M_sacerdote(b): joia(b, 'ouro', CM('sacerdote'), R=3.4, Z=5.0)
def M_reiSethkar(b):
    e = G('escaravelho', b); sph('corpo', 1, (0, 0, 5.4), CM('reiSethkar'), e, s=(3.8, 2.0, 4.8), cut=lambda v: v.y > 0.2)
    sph('cabeca', 1, (0, 0, 10.6), CM('reiSethkar'), e, s=(2.2, 1.6, 1.6)); box('sutura', (0.4, 0.4, 8.6), (0, -1.95, 5.4), '#a07a20', e, bevel=0)
    for s_ in (-1, 1):
        chapa('asa%d' % s_, perfil(6.0, 2.6, 0.6, 0.2*s_, 6, bul=0.6), 0.6, '#5a3ab8', G('asas', b), off=(s_*2.6, 6.6), ang=s_*-75, y=0.6, bev=0.2)
        for k in range(3): seg('pata%d%d' % (s_, k), (s_*3.0, -0.6, 3.6 + k*2.2), (s_*5.2, -0.6, 2.6 + k*2.6), 0.35, 0.25, '#7a5a10', e, n=4)
    gema('olho', 1.2, (0, -2.0, 6.6), 'rubi', G('gemaG', b), h=1.2, rot=(math.pi/2, 0, 0))
def M_florD(b): flor(b, CM('florD'), miolo='amarelo', caule='#6a9a3a')
def M_pingente(b): joia(b, CM('pingente'), '#5ab0ff', R=3.0, Z=4.6)
def M_tabuleta(b):
    t = G('tabuleta', b); chapa('tabuleta', [(-4.6, 0.6), (4.6, 0.6), (4.8, 11.2), (3.2, 12.0), (-4.8, 11.4)], 2.4, CM('tabuleta'), t, ang=-5, bev=0.6)
    for i in range(4): box('linha%d' % i, (6.4 - (i % 2)*1.4, 0.4, 0.5), (-0.3, -1.25, 9.6 - i*2.3), '#6a4a2a', t, bevel=0, rot=(0, math.radians(5), 0))
    for i in range(3): box('glifo%d' % i, (0.8, 0.4, 1.0), (-2.6 + i*2.2, -1.25, 2.4), '#6a4a2a', t, bevel=0)
def M_cogD(b): cogumelo(b, CM('cogD'), pintas='#fff6c0')
def M_lirio(b): flor(b, CM('lirio'), miolo='#e8c040', caule='#3a7a4a', n=5, R=3.0, Z=8.4)
def M_insignia(b):
    escamaF(b, CM('insignia'), w=11.6, h=13, nome='aro')
    e = escamaF(b, '#a8303a', w=9.0, h=10.6); e.location = (0, -1.2, 1.1)
    estrela('estrela', (0, -3.3, 5.8), 2.6, G('est', b), mat=CM('insignia'))
def M_ervaLua(b):
    e = G('erva', b); seg('talo', (0, 0, 0), (0, 0, 4), 0.5, 0.4, '#5a8a6a', e, n=6)
    for i, a in enumerate((-60, -25, 15, 50, 85)): chapa('folha%d' % i, perfil(6.4 - abs(a)*0.025, 0.3, 0.1, 0.12, 6, bul=4.0), 0.6, CM('ervaLua'), e, off=(0, 3.0), ang=a, y=-0.3 + i*0.1)
    l = G('lua', b); chapa('lua', oval(2.2, 2.2, 14, cx=0, cz=0) , 0.6, '#f0f8ff', l, off=(3.2, 10.6), y=-0.6, bev=0.2)
def M_picareta(b):
    c = G('cabo', b); seg('cabo', (-4.4, 0, 0.6), (3.0, 0, 10.8), 0.7, 0.7, 'madeira', c, n=8)
    p = G('ponta', b); P = [(-6.4, -1.4), (-3.0, 0.4), (0, 1.0), (3.0, 0.4), (6.4, -1.4), (6.4, -0.6), (3.0, 1.8), (0, 2.4), (-3.0, 1.8), (-6.4, -0.6)]
    chapa('ponta', P, 1.6, CM('picareta'), p, off=(2.4, 9.4), ang=-35, bev=0.3)
    box('ferrugem', (1.2, 0.4, 0.6), (5.6, -0.9, 6.6), '#a0603a', p, bevel=0)
def M_fragRuna(b):
    f = G('frag', b); chapa('frag', [(-5.0, 0.8), (3.0, 0.4), (5.2, 3.6), (4.0, 8.8), (0.8, 11.4), (-3.6, 9.6), (-5.4, 5.0)], 3.0, CM('fragRuna'), f, ang=4, bev=0.6)
    glifo('runa', 0, -1.7, 5.8, 4.4, 4, G('runaG', b), mat='runa')
def M_estilhaco(b):
    e = G('estrela', b)
    for i in range(4): chapa('raio%d' % i, perfil(5.6 if i % 2 == 0 else 4.4, 2.2, 0.1, 0, 3), 1.6, CM('estilhaco'), e, off=(0, 6.0), ang=i*90, bev=0.4)
    sph('miolo', 1.8, (0, -0.4, 6.0), '#ffffff', e); brilho(b, -1.0, 7.4, 0.6, -1.4)
def M_caranguejo(b):
    p = G('pinca', b); sph('palma', 1, (0, 0, 4.0), CM('caranguejo'), p, s=(3.6, 2.4, 3.4))
    chapa('dedo1', perfil(6.4, 2.6, 0.2, -0.25, 6), 2.2, CM('caranguejo'), p, off=(-1.4, 6.2), ang=10, bev=0.5)
    chapa('dedo2', perfil(5.2, 2.2, 0.2, 0.3, 6), 2.0, '#b83a2a', G('dedo2', b), off=(1.8, 5.8), ang=-25, bev=0.5)
    for i, (x, z) in enumerate(((-1.4, 2.6), (1.0, 4.4), (-0.2, 5.4))): sph('pinta%d' % i, 0.45, (x, -2.3, z), '#f0a080', p)
def M_gaivota(b): pena(b, CM('gaivota'), L=12.5, ang=-30, curv=0.1, ponta='#4a4a52')
def M_aguaviva(b):
    g = G('gel', b); sph('gel', 1, (0, 0, 3.0), CM('aguaviva'), g, s=(5.0, 3.6, 3.2), lumpy=0.4, seed=8, cut=lambda v: v.z < -0.5)
    for i, (x, z) in enumerate(((-2, 4.2), (1.6, 3.4))): sph('bolha%d' % i, 0.8, (x, -2.8, z), '#ffd0f4', g)
    brilho(b, -2.2, 4.6, 0.8, -3.0)
def M_corsario(b):
    t = G('tapa', b); sph('tapa', 1, (0, 0, 5.0), CM('corsario'), t, s=(3.0, 1.0, 2.6))
    for s_ in (-1, 1): tubo('cord%d' % s_, [(s_*2.8, 0, 5.6), (s_*4.4, 0, 7.4), (s_*5.6, 0, 10.4)] if s_ < 0 else [(2.8, 0, 5.6), (4.6, 0, 4.4), (5.4, 0, 1.2)], 0.3, 0.3, 'couro', G('cord', b), n=5)
    box('rasgo', (1.6, 0.5, 0.5), (1.0, -1.0, 3.4), '#5a4a50', t, bevel=0, rot=(0, 0.6, 0))
def M_polvo(b):
    t = G('tent', b); P = espiral(1.0, 5.6, 4.6, 1.0, -120, 260, 14)
    tubo('tent', P, 2.0, 0.5, CM('polvo'), t, n=10)
    for i in range(1, 12, 2): sph('vent%d' % i, 0.55 - i*0.025, (P[i][0], -1.8 + i*0.08, P[i][2]), '#f0b0e0', t, s=(1, 0.5, 1))
def M_conchaP(b):
    c = G('concha', b); P = [(0, 1)] + [(math.cos(math.radians(a))*6.0, 5.4 + math.sin(math.radians(a))*5.4) for a in range(0, 181, 15)]
    chapa('concha', P, 2.0, CM('conchaP'), c, bev=0.5)
    for i in range(5): a = math.radians(30 + i*30); seg('costela%d' % i, (0, -1.1, 1.2), (math.cos(a)*5.4, -1.1, 5.4 + math.sin(a)*4.8), 0.3, 0.45, '#d8a090', c, n=4)
    sph('perola', 1.4, (0, -1.6, 2.8), '#ffffff', G('perola', b))
def M_lente(b):
    l = G('lente', b); cone('aro', 5.0, 5.0, 1.6, (0, 0, 5.6), 'ouro', l, rot=(math.pi/2, 0, 0), seg=18)
    sph('vidro', 1, (0, -0.4, 5.6), CM('lente'), G('vidro', b), s=(4.2, 1.2, 4.2)); brilho(b, -1.6, 7.2, 0.9, -1.6)
def M_cabra(b):
    c = G('chifre', b); P = espiral(0.6, 6.2, 4.6, 1.4, -110, 200, 12)
    tubo('chifre', P, 1.9, 0.3, CM('cabra'), c, n=10)
    for i in range(1, 10, 2): sph('anel%d' % i, 1.9 - i*0.15, P[i], '#8a7050', c, s=(1.05, 1.05, 0.5))
def M_loboN(b):
    p = G('pele', b); P = [(-5.6, 0.8), (-2.0, 1.6), (0, 0.4), (2.0, 1.6), (5.6, 0.8), (4.6, 4.4), (5.8, 8.4), (2.6, 9.4), (1.4, 12), (-1.4, 12), (-2.6, 9.4), (-5.8, 8.4), (-4.6, 4.4)]
    chapa('pele', P, 1.2, CM('loboN'), p, bev=0.4)
    for i, (x, z) in enumerate(((-2.4, 5.2), (1.8, 6.4), (0, 3.4), (-0.6, 8.4))): sph('tufo%d' % i, 1.1, (x, -0.8, z), '#c8d0dc', p, lumpy=0.2, s=(1, 0.5, 1))
def M_ursoB(b):
    p = G('pata', b); sph('pata', 1, (0, 0, 3.8), CM('ursoB'), p, s=(4.4, 2.6, 3.4), lumpy=0.4, seed=3)
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)): chapa('garra%d' % i, perfil(5.0, 1.6, 0.1, 0.2 if x > 0 else -0.2, 5), 1.4, '#3a3440', G('garras', b), off=(x, 6.0), ang=-x*4, bev=0.3)
def M_gaviao(b): pena(b, CM('gaviao'), L=12.5, ang=-26, curv=0.12, ponta='#8a9ab8')
def M_nevasca(b):
    gema('cristal', 3.6, (0, 0, 6.6), CM('nevasca'), G('cristal', b), h=2.6, seg_=6)
    for i, (x, z) in enumerate(((-4.6, 9.6), (4.2, 3.8), (3.8, 11.4))): sph('floco%d' % i, 0.6, (x, -1, z), '#ffffff', G('flocos', b))
def M_cristalG(b): cristais(b, CM('cristalG'), ((0, 0, 10.4, 2.0, 0), (-3.0, 0.4, 6.4, 1.6, 26), (3.0, 0.6, 7.2, 1.7, -22), (1.2, -1.2, 4.0, 1.1, -45)))
def M_brasaE(b):
    c = G('carvao', b); sph('carvao', 1, (0, 0, 1.8), '#3a2a2a', c, s=(4.4, 3.2, 2.0), lumpy=0.5, seed=1)
    for i, (x, z) in enumerate(((-1.8, 2.6), (1.6, 2.2))): sph('brasa%d' % i, 0.8, (x, -2.6, z), '#ffa040', c)
    f = G('chama', b); sph('ch', 1, (0, 0, 5.0), CM('brasaE'), f, s=(2.6, 2.0, 2.8)); cone('lg', 2.1, 0.1, 5.6, (0, 0, 9.0), CM('brasaE'), f, seg=10)
    sph('mio', 1, (0, -1.2, 4.6), '#ffd060', G('mio', b), s=(1.4, 1.0, 1.8))
def M_grimorio(b): papel(b, CM('grimorio'), rasgo=True)
def M_fagulha(b):
    e = G('faisca', b)
    for i in range(4): chapa('raio%d' % i, perfil(5.4 if i % 2 == 0 else 3.6, 1.6, 0.1, 0, 3), 1.2, CM('fagulha'), e, off=(0, 6.0), ang=i*90, bev=0.3)
    for i in range(4): chapa('raioB%d' % i, perfil(2.8, 1.0, 0.1, 0, 3), 1.0, '#d8f8ff', e, off=(0, 6.0), ang=45 + i*90, y=-0.4, bev=0.2)
    sph('miolo', 1.5, (0, -0.6, 6.0), '#ffffff', e)
def M_sentinelaR(b):
    n = G('nucleo', b); sph('nucleo', 1, (0, 0, 5.6), CM('sentinelaR'), n, s=(4.8, 3.0, 4.8), lumpy=0.3, seed=2)
    for i in range(3): box('junta%d' % i, (8.0, 0.4, 0.4), (0, -2.6, 3.4 + i*2.2), '#4a4e60', n, bevel=0) if i == 5 else None
    glifo('runa', 0, -2.9, 5.6, 4.0, 5, G('runaG', b), mat='runa')
def M_aprendiz(b):
    c = G('capuz', b); sph('capuz', 1, (0, 0, 5.6), CM('aprendiz'), c, s=(5.0, 2.6, 5.4), cut=lambda v: v.y > 0.4)
    cone('ponta', 2.6, 0.2, 5.0, (2.6, 0, 11.0), CM('aprendiz'), c, rot=(0, -0.6, 0), seg=10)
    sph('dentro', 1, (0, -1.0, 4.8), '#2a2a3e', G('dentro', b), s=(3.2, 1.6, 3.4), cut=lambda v: v.y > 0.2)
    box('remendo', (2.0, 0.4, 1.6), (-3.0, -2.3, 3.0), '#8a7a6a', G('rem', b), bevel=0.1)
def M_ecoF(b):
    e = G('fiapo', b); P = espiral(0, 6.0, 1.0, 4.6, 90, 520, 16)
    tubo('fiapo', P, 0.6, 1.4, CM('ecoF'), e, n=8)
    sph('olho', 0.7, (P[2][0], -1.2, P[2][2]), '#d8b8ff', G('olho', b))
def M_ozren(b):
    s = G('lasca', b); chapa('lasca', [(-1.0, 0.6), (3.2, 2.0), (5.0, 7.2), (2.2, 12.4), (-0.4, 9.6), (-4.4, 11.0), (-4.8, 5.0)], 2.6, CM('ozren'), s, bev=0.6)
    glifo('runa', -0.4, -1.5, 6.4, 3.8, 6, G('runaG', b), mat='#e8c8ff')
    tubo('racha', [(-1.0, -1.5, 0.8), (-0.4, -1.5, 3.4), (-1.4, -1.5, 5.0)], 0.3, 0.2, 'vazio', G('racha', b), n=4)

# ------------------------------------------------------------- CONSUMÍVEIS -------------------------------------------------------------
def K_slime(b):
    o = G('olho', b); sph('olho', 4.4, (0, 0, 5.0), '#f4f4f0', o)
    sph('iris', 1, (0, -3.6, 5.0), CM('slime'), G('iris', b), s=(2.4, 1.0, 2.4)); sph('pupila', 1, (0, -4.2, 5.0), '#1a1a1a', G('pup', b), s=(1.1, 0.6, 1.1))
    sph('gosma', 1, (0, 0, 1.0), CK('slime'), G('gosma', b), s=(5.0, 3.4, 1.4)); brilho(b, -1.4, 6.6, 0.6, -4.2)
def K_esquilo(b):
    n = G('noz', b); sph('noz', 1, (0, 0, 4.4), CK('esquilo'), n, s=(3.6, 3.2, 4.4)); cone('ponta', 1.4, 0.1, 1.8, (0, 0, 0.0), CK('esquilo'), n, rot=(math.pi, 0, 0), seg=10)
    c = G('chapeu', b); sph('chapeu', 1, (0, 0, 8.0), '#6a4a2a', c, s=(4.0, 3.6, 2.2), cut=lambda v: v.z < -0.2); seg('cabo', (0, 0, 9.4), (0.8, 0, 11.4), 0.5, 0.4, '#5a3a1a', c, n=5)
    for i in range(3): box('xadrez%d' % i, (7.0, 0.3, 0.3), (0, -2.4 - i*0.05, 8.4 + i*0.6), '#4a3018', c, bevel=0)
def K_esporinho(b):
    h = G('chapeu', b); sph('chapeu', 1, (0, 0, 2.0), CK('esporinho'), h, s=(6.2, 5.0, 4.6), cut=lambda v: v.z < 0)
    box('lamelas', (11.4, 6.0, 0.8), (0, 0, 2.0), '#f0d0a0', G('lam', b), bevel=0.3)
    for i, (x, z) in enumerate(((-3.0, 4.0), (0.4, 6.0), (3.2, 3.8))): sph('pinta%d' % i, 0.9, (x, -4.0, z), 'branco', h, s=(1, 0.5, 0.8))
def K_lobo(b):
    c = G('coracao', b)
    for s_ in (-1, 1): sph('lobo%d' % s_, 3.0, (s_*2.2, 0, 7.4), CK('lobo'), c)
    cone('ponta', 4.6, 0.3, 6.4, (0, 0, 3.6), CK('lobo'), c, rot=(math.pi, 0, 0), seg=16); brilho(b, -2.6, 8.4, 0.8, -2.8)
def K_verme(b):
    g = G('gosma', b); sph('gota', 1, (0, 0, 3.8), CK('verme'), g, s=(4.2, 3.4, 3.8)); cone('ponta', 3.0, 0.2, 5.0, (0, 0, 8.4), CK('verme'), g, seg=12)
    sph('poça', 1, (0, 0, 0.6), CK('verme'), g, s=(5.4, 3.8, 0.8)); brilho(b, -1.6, 5.4, 0.8, -3.2)
def K_esporov(b):
    g = G('glandula', b); sph('glandula', 1, (0, 0, 5.0), CK('esporov'), g, s=(4.4, 3.4, 4.6), lumpy=0.3)
    for i, a in enumerate((20, 110, 200)): tubo('veia%d' % i, arco(0, 5.0, 2.6, a, a + 70, 4, y=-3.6), 0.3, 0.2, '#5a2a8a', g, n=4)
    cone('bico', 1.2, 0.4, 2.0, (0, 0, 10.0), CK('esporov'), g, seg=8)
def K_aranha(b):
    o = G('olhos', b)
    for i, (x, z, r) in enumerate(((-2.2, 7.0, 2.2), (2.2, 7.0, 2.2), (-3.6, 3.2, 1.6), (0, 3.6, 1.8), (3.6, 3.2, 1.6))):
        sph('olho%d' % i, r, (x, 0, z), CK('aranha'), o); sph('brilho%d' % i, r*0.35, (x - r*0.3, -r*0.9, z + r*0.3), '#ff5050', G('br', b))
def K_esqueleto(b):
    c = G('cranio', b); sph('cranio', 1, (0, 0, 7.0), CK('esqueleto'), c, s=(4.6, 4.0, 4.4)); box('queixo', (5.2, 3.6, 3.2), (0, -0.4, 2.8), CK('esqueleto'), c, bevel=0.8)
    for s_ in (-1, 1): sph('olho%d' % s_, 1, (s_*1.8, -3.4, 6.4), '#1a1218', G('olhos', b), s=(1.3, 0.6, 1.4))
    box('nariz', (0.8, 0.5, 1.0), (0, -3.7, 4.6), '#1a1218', G('olhos', b), bevel=0)
    for i in range(4): box('dente%d' % i, (0.3, 0.4, 1.4), (-1.5 + i, -2.25, 2.6), '#7a7060', c, bevel=0)
    tubo('racha', [(1.2, -4.0, 11.0), (2.2, -3.8, 9.4), (1.6, -3.9, 8.2)], 0.3, 0.2, '#1a1218', G('racha', b), n=3)
def K_orc(b):
    c = G('caneca', b); cone('caneca', 3.6, 3.8, 8.0, (0, 0, 4.2), CK('orc'), c, seg=14)
    for i in range(2): cone('aro%d' % i, 3.9, 3.9, 0.8, (0, 0, 1.6 + i*5.4), 'ferro_esc', G('aros', b), seg=14)
    tubo('alca', arco(4.0, 4.6, 2.2, -80, 80, 6), 0.7, 0.7, CK('orc'), c, n=6)
    e = G('espuma', b)
    for i, (x, z) in enumerate(((-2.0, 8.6), (0.4, 9.2), (2.4, 8.6), (-0.8, 9.8), (3.0, 7.4))): sph('esp%d' % i, 1.5, (x, -0.6, z), '#f8f0d8', e)
def K_golem(b):
    p = G('pedra', b); sph('pedra', 1, (0, 0, 5.4), CK('golem'), p, s=(4.6, 3.4, 4.8), lumpy=0.5, seed=5)
    sph('nucleo', 1, (0, -2.8, 5.4), '#ff9a3a', G('nuc', b), s=(1.8, 0.8, 1.8)); sph('luz', 0.8, (0, -3.4, 5.6), '#fff0a0', G('luz', b))
    for i, (a) in enumerate((30, 150, 260)): tubo('veio%d' % i, [(math.cos(math.radians(a))*1.8, -3.0, 5.4 + math.sin(math.radians(a))*1.8), (math.cos(math.radians(a))*3.6, -2.4, 5.4 + math.sin(math.radians(a))*3.6)], 0.3, 0.2, '#ff7a20', G('veios', b), n=4)
def K_mimico(b):
    l = G('lingua', b); P = [(-1.6, 0, 1.2), (-0.4, 0, 4.4), (1.6, 0, 7.4), (1.0, 0, 10.4), (-1.0, 0, 11.6)]
    tubo('lingua', P, 2.6, 1.4, CK('mimico'), l, n=10); box('sulco', (0.4, 0.4, 7.0), (0.6, -2.4, 6.0), '#a83a5a', l, bevel=0, rot=(0, -0.3, 0))
def K_salgueiro(b):
    t = G('terra', b); sph('terra', 1, (0, 0, 1.6), '#6a4a2a', t, s=(5.0, 3.4, 2.0), cut=lambda v: v.z < -0.1, lumpy=0.3)
    s = G('broto', b); tubo('talo', [(0, 0, 2.6), (0.4, 0, 5.4), (0, 0, 7.4)], 0.6, 0.45, CK('salgueiro'), s, n=6)
    for s_ in (-1, 1): chapa('folha%d' % s_, perfil(5.0, 0.3, 0.1, 0.15*s_, 6, bul=4.8), 0.6, CK('salgueiro'), s, off=(0, 7.2), ang=-s_*60, y=-0.4)
def K_guaxinim(b):
    m = G('mascara', b); P = [(-6.2, 6.0), (-4.0, 8.4), (0, 7.6), (4.0, 8.4), (6.2, 6.0), (4.6, 3.4), (1.4, 3.6), (0, 4.6), (-1.4, 3.6), (-4.6, 3.4)]
    chapa('mascara', P, 1.6, CK('guaxinim'), m, bev=0.4)
    for s_ in (-1, 1): chapa('olho%d' % s_, oval(1.4, 1.0, 10), 0.6, 'vazio', G('olhos', b), off=(s_*3.0, 6.0), y=-1.0)
    for s_ in (-1, 1): tubo('fita%d' % s_, [(s_*6.0, 0, 6.0), (s_*6.8, 0, 4.0), (s_*6.2, 0, 1.6)], 0.35, 0.3, '#3a3a40', G('fita', b), n=4)
    chapa('faixa', [(-6.0, 5.6), (6.0, 5.6), (6.0, 6.4), (-6.0, 6.4)], 1.8, '#3a3a40', G('faixa', b), bev=0.2)
def K_jiboia(b):
    s = G('pele', b); tubo('pele', espiral(0, 5.4, 4.6, 1.2, -90, 450, 18), 1.6, 0.8, CK('jiboia'), s, n=8)
    for i, (x, z) in enumerate(((-3.4, 4.4), (2.8, 7.4), (1.0, 2.0))): sph('mancha%d' % i, 0.7, (x, -1.4, z), '#a8a050', s, s=(1, 0.5, 1))
def K_salgueiroA(b): frasco(b, CK('salgueiroA'))
def K_pegrande(b):
    t = G('pelo', b)
    for i, (x, z, r) in enumerate(((0, 3.6, 3.8), (-3.0, 3.0, 2.8), (3.0, 3.2, 2.8), (0, 6.6, 2.8))): sph('p%d' % i, r, (x, 0, z), CK('pegrande') if i % 2 == 0 else '#c89a6a', t, lumpy=0.45, seed=i + 2)
    cone('fita', 3.9, 3.9, 1.2, (0, 0, 4.6), 'vermelho', G('fita', b), seg=14); sph('laco', 1.0, (0, -3.8, 4.8), 'vermelho', G('laco', b), s=(1.6, 0.6, 1))
def K_lanterna(b):
    frasco(b, '#fff0c0', alto=True, larg=1.1, vidro='#d8f0ff')
    f = G('chama', b); sph('ch', 1, (0, -2.6, 3.4), CK('lanterna'), f, s=(1.6, 0.5, 1.8)); cone('lg', 1.2, 0.1, 2.6, (0, -2.6, 5.6), CK('lanterna'), f, seg=8)
def K_duende(b): cogumelo(b, CK('duende'), R=5.0, H=4.0)
def K_totem(b): pena(b, CK('totem'), L=12.5, ang=-24, ponta='#c8323a')
def K_raposa(b):
    o = G('orbe', b); sph('orbe', 3.6, (0, 0, 6.0), CK('raposa'), o); sph('miolo', 2.0, (0, -2.0, 6.0), '#ffffff', G('miolo', b))
    for i, (x, z) in enumerate(((-5.0, 9.6), (4.6, 10.6), (5.2, 3.4), (-4.4, 2.2))):
        s = G('fag%d' % i, b)
        for k in range(4): chapa('r%d' % k, perfil(1.4, 0.7, 0.1, 0, 2), 0.4, '#ffd06a', s, off=(x, z), ang=k*90, y=-1, bev=0)
def K_morcego(b):
    for s_ in (-1, 1): dente(b, CK('morcego'), L=6.4, w=2.6, curv=-0.15*s_, ang=180 + s_*6, off=(s_*2.0, 8.6), nome='presa%d' % (s_ + 1))
    box('gengiva', (8.0, 2.6, 2.4), (0, 0, 9.4), '#8a4a5a', G('geng', b), bevel=0.6)
    for i in range(3): box('dentinho%d' % i, (0.8, 0.6, 1.2), (-0.9 + i*0.9, -0.9, 7.8), CK('morcego'), G('dentes', b), bevel=0.1)
def K_esqArq(b):
    h = G('haste', b); seg('haste', (-5.0, 0, 0.8), (3.2, 0, 9.2), 0.45, 0.45, 'madeira', h, n=8)
    for s_ in (-1, 1): chapa('pluma%d' % s_, [(0, 0), (1.4*s_, -0.6), (2.0*s_, 2.4), (0, 3.0)], 0.4, 'branco', h, off=(-4.6, 1.0), ang=-45, bev=0.1)
    chapa('ponta', [(-1.8, 0), (1.8, 0), (0, 4.4)], 1.4, CK('esqArq'), G('ponta', b), off=(3.4, 9.4), ang=-45, bev=0.4)
def K_zumbi(b):
    m = G('marmita', b); box('marmita', (11.0, 6.0, 5.6), (0, 0, 2.9), CK('zumbi'), m, bevel=0.8)
    box('tampa', (11.4, 6.4, 1.4), (0, 0, 6.2), '#a8b8c8', G('tampa', b), bevel=0.5)
    tubo('alca', arco(0, 7.0, 3.0, 10, 170, 6), 0.45, 0.45, '#5a6a78', G('alca', b), n=6)
    box('amassado', (2.0, 0.4, 1.2), (2.6, -3.0, 3.2), '#6a7a88', m, bevel=0)
def K_lagarto(b):
    c = G('cauda', b); P = espiral(0.6, 5.6, 4.6, 1.2, -150, 160, 10)
    tubo('cauda', P, 2.0, 0.4, CK('lagarto'), c, n=10)
    for i in range(1, 9, 2): sph('lista%d' % i, 1.9 - i*0.17, P[i], '#4a7a20', c, s=(1.05, 1.05, 0.45))
def K_abutre(b):
    o = G('olho', b); sph('olho', 1, (0, 0, 5.6), CK('abutre'), o, s=(5.0, 2.6, 4.0))
    sph('pupila', 1, (0, -2.4, 5.6), '#1a1218', G('pup', b), s=(1.2, 0.6, 3.0)); chapa('palpebra', [(-5.4, 8.6), (5.4, 8.6), (5.0, 6.8), (0, 8.0), (-5.0, 6.8)], 1.6, '#6a4a2a', G('palp', b), y=-1.6, bev=0.3)
    brilho(b, -2.2, 6.4, 0.7, -2.6)
def K_cacto(b):
    c = G('raquete', b); sph('raquete', 1, (0, 0, 4.8), CK('cacto'), c, s=(4.2, 1.8, 4.8))
    for i, (x, z) in enumerate(((-2.4, 3.6), (2.0, 5.8), (-0.6, 6.8), (1.8, 2.6))): cone('esp%d' % i, 0.3, 0.05, 1.0, (x, -1.9, z), '#f0e8c0', c, rot=(math.pi/2, 0, 0), seg=4)
    f = G('flor', b)
    for i in range(6): chapa('pet%d' % i, oval(1.3, 0.75, 10, cx=1.4), 0.7, '#f06a9a', f, off=(0, 10.2), ang=i*60, y=-0.4)
    sph('miolo', 0.9, (0, -0.9, 10.2), 'amarelo', f, s=(1, 0.6, 1))
def K_chacal(b):
    p = G('pata', b); sph('pata', 1, (0, 0, 4.6), CK('chacal'), p, s=(4.2, 2.6, 4.4), lumpy=0.3)
    sph('almofada', 1, (0, -2.4, 3.8), '#4a3030', G('alm', b), s=(2.0, 0.6, 1.6))
    for i, (x, z) in enumerate(((-2.4, 7.0), (-0.8, 8.0), (0.8, 8.0), (2.4, 7.0))): sph('dedo%d' % i, 0.9, (x, -2.4, z), '#4a3030', G('alm', b), s=(1, 0.6, 1.1))
def K_escorpiao(b): frasco(b, CK('escorpiao'), alto=True)
def K_serpente(b):
    o = G('olho', b); sph('olho', 1, (0, 0, 5.6), CK('serpente'), o, s=(4.8, 2.6, 4.0))
    chapa('pupila', perfil(6.4, 1.2, 0.2, 0, 4, bul=0.5), 0.6, '#1a1218', G('pup', b), off=(0, 2.4), y=-2.6, bev=0.1); brilho(b, -2.0, 6.8, 0.7, -2.6)
def K_escaravelho(b):
    e = G('casca', b); sph('casca', 1, (0, 0, 5.4), CK('escaravelho'), e, s=(5.0, 2.6, 5.4), cut=lambda v: v.y > 0.3)
    box('sutura', (0.5, 0.4, 9.4), (0, -2.5, 5.4), '#1a5a3a', e, bevel=0); brilho(b, -2.2, 7.8, 0.9, -2.4)
def K_saqueador(b):
    s = G('bolsa', b); sph('bolsa', 1, (0, 0, 3.8), CK('saqueador'), s, s=(4.6, 3.4, 3.8), lumpy=0.3)
    cone('colo', 1.6, 1.2, 1.6, (0, 0, 7.6), CK('saqueador'), s, seg=10); cone('cordao', 1.7, 1.7, 1.0, (0, 0, 7.4), 'corda', G('cord', b), seg=10)
    m = G('moedas', b)
    for i, (x, z) in enumerate(((-1.0, 9.0), (1.0, 9.2), (0, 9.8))): cone('m%d' % i, 1.1, 1.1, 0.4, (x, -0.2, z), 'ouro', m, rot=(math.pi/2 - 0.3, 0, 0), seg=10)
    for i, (x) in enumerate((4.6, 5.8)): cone('caida%d' % i, 1.1, 1.1, 0.4, (x, -1.8, 0.4), 'ouro', m, seg=10)
def K_besouroT(b):
    p = G('po', b); sph('monte', 1, (0, 0, 1.6), CK('besouroT'), p, s=(5.0, 3.4, 2.4), cut=lambda v: v.z < -0.1, lumpy=0.3)
    for i, (x, z) in enumerate(((-3.4, 5.6), (2.6, 6.8), (0, 8.4), (-1.2, 4.4), (3.8, 4.0))):
        s = G('br%d' % i, b)
        for k in range(4): chapa('r%d' % k, perfil(1.2, 0.6, 0.1, 0, 2), 0.4, '#c8e0ff', s, off=(x, z), ang=k*90, y=-1.5, bev=0)
def K_mumia(b): pote(b, CK('mumia'), tampa='#8a6a3a')
def K_sentinela(b): frasco(b, CK('sentinela'), larg=1.1)
def K_sacerdote(b):
    q = G('queimador', b); cone('base', 2.6, 3.4, 1.2, (0, 0, 0.6), 'ouro', q, seg=12); seg('pe', (0, 0, 1.2), (0, 0, 3.0), 0.8, 0.8, 'ouro', q, n=8)
    sph('taça', 1, (0, 0, 4.4), 'ouro', q, s=(3.6, 3.0, 2.2), cut=lambda v: v.z > 0.3)
    f = G('fumaca', b); tubo('fumaca', espiral(0.4, 8.0, 0.6, 2.4, -90, 360, 10), 1.2, 0.6, CK('sacerdote'), f, n=8)
def K_retorno(b):
    r = G('rolo', b); cone('rolo', 2.4, 2.4, 11.0, (0, 0, 5.0), CK('retorno'), r, rot=(0, math.pi/2, 0.0), seg=14)
    for s_ in (-1, 1): cone('pega%d' % s_, 0.9, 0.9, 1.6, (s_*6.2, 0, 5.0), 'madeira', G('pegas', b), rot=(0, math.pi/2, 0), seg=8)
    f = G('fita', b); cone('fita', 2.55, 2.55, 1.6, (0, 0, 5.0), '#3a6ae0', f, rot=(0, math.pi/2, 0), seg=14)
    chapa('ponta', [(-0.8, 0), (0.8, 0), (1.2, -3.6), (0, -2.8), (-1.2, -3.6)], 0.5, '#3a6ae0', f, off=(0.2, 2.8), y=-2.5, bev=0.1)
    gema('selo', 1.1, (0, -2.7, 5.0), '#c8323a', G('selo', b), h=0.8, seg_=10, rot=(math.pi/2, 0, 0))
def K_caranguejo(b):
    c = G('carapaca', b); sph('carapaca', 1, (0, 0, 4.6), CK('caranguejo'), c, s=(5.6, 2.6, 4.2), cut=lambda v: v.y > 0.3)
    for s_ in (-1, 1):
        for k in range(3): cone('ponta%d%d' % (s_, k), 0.8, 0.05, 2.0, (s_*(4.8 + k*0.3), -0.6, 6.4 - k*1.8), CK('caranguejo'), c, rot=(0, s_*1.2, 0), seg=6)
    for i, (x, z) in enumerate(((-2.0, 5.6), (1.8, 6.2), (0, 3.4))): sph('pinta%d' % i, 0.6, (x, -2.5, z), '#f0a070', c, s=(1, 0.4, 1))
    brilho(b, -2.6, 6.6, 0.7, -2.3)
def K_gaivota(b):
    o = G('ovo', b); sph('ovo', 1, (0, 0, 5.2), CK('gaivota'), o, s=(3.6, 3.2, 4.8))
    for i, (x, z) in enumerate(((-1.6, 6.4), (1.2, 7.8), (1.8, 4.2), (-0.6, 3.4), (-2.2, 4.6), (0.4, 8.8))): sph('pinta%d' % i, 0.5, (x, -3.0, z), '#8a7a5a', o, s=(1, 0.4, 1))
    brilho(b, -1.6, 7.4, 0.6, -2.8)
def K_aguaviva(b): frasco(b, CK('aguaviva'), larg=1.0, vidro='#e0f8ff')
def K_corsario(b):
    m = papel(b, CK('corsario'), linhas='#a07a4a', rasgo=True, w=11, h=11)
    x = G('x', b)
    for s_ in (-1, 1): box('x%d' % s_, (3.0, 0.4, 0.7), (1.4, -0.9, 3.8), '#c8282a', x, bevel=0, rot=(0, s_*0.8, 0))
    tubo('trilha', [(-3.4, -0.8, 8.8), (-2.0, -0.8, 6.6), (-0.4, -0.8, 5.6), (0.8, -0.8, 4.4)], 0.2, 0.2, '#6a4a2a', x, n=3)
def K_polvo(b): frasco(b, CK('polvo'), alto=True, larg=1.1)
def K_cabra(b):
    g = G('garrafa', b); cone('garrafa', 3.2, 3.4, 7.0, (0, 0, 3.6), CK('cabra'), g, seg=14); sph('ombro', 1, (0, 0, 7.2), CK('cabra'), g, s=(3.2, 3.2, 1.6))
    cone('garg', 1.3, 1.2, 2.2, (0, 0, 9.4), CK('cabra'), g, seg=10); cone('rolha', 1.0, 1.25, 1.4, (0, 0, 11.0), 'madeira', G('rolha', b), seg=8)
    box('rotulo', (4.6, 0.4, 3.0), (0, -3.2, 3.8), '#5a8ad8', G('rot', b), bevel=0.2); brilho(b, -1.8, 6.6, 0.6, -3.2)
def K_loboN(b): dente(b, CK('loboN'), L=12, w=4.4, curv=0.2, ang=-22, off=(-1.2, 0.4), raiz='#7ac0e0')
def K_ursoB(b): pote(b, CK('ursoB'), tampa='#5a8ab8')
def K_gaviao(b): pena(b, CK('gaviao'), L=12.5, ang=-28, curv=0.14, ponta='#6a8ad8')
def K_nevasca(b):
    f = G('floco', b)
    for i in range(6):
        a = i*60; seg('braco%d' % i, (0, 0, 6.0), (math.cos(math.radians(a))*5.4, 0, 6.0 + math.sin(math.radians(a))*5.4), 0.55, 0.45, CK('nevasca'), f, n=6)
        for s_ in (-1, 1):
            px, pz = math.cos(math.radians(a))*3.4, 6.0 + math.sin(math.radians(a))*3.4; b2 = math.radians(a + s_*45)
            seg('ram%d%d' % (i, s_), (px, 0, pz), (px + math.cos(b2)*1.8, 0, pz + math.sin(b2)*1.8), 0.35, 0.3, CK('nevasca'), f, n=5)
    sph('miolo', 1.3, (0, -0.4, 6.0), '#ffffff', f)
def K_grimorio(b): papel(b, CK('grimorio'), runa='#8a3ad0')
def K_fagulha(b):
    frasco(b, '#d8f8ff', alto=True, larg=1.1, vidro='#d8f0ff'); e = G('faisca', b)
    for i in range(4): chapa('raio%d' % i, perfil(2.8, 1.2, 0.1, 0, 3), 0.6, '#2ab8ff', e, off=(0, 3.8), ang=i*90 + 45, y=-3.1, bev=0.15)
    sph('miolo', 1.0, (0, -3.3, 3.8), '#ffffff', e)
def K_sentinelaR(b):
    d = G('disco', b); cone('disco', 5.0, 5.0, 2.0, (0, 0, 5.6), CK('sentinelaR'), d, rot=(math.pi/2, 0, 0), seg=10)
    glifo('runa', 0, -1.2, 5.6, 4.6, 7, G('runaG', b), mat='runa')
def K_aprendiz(b):
    m = G('mao', b)
    for i in range(3): chapa('folha%d' % i, [(-4.6, 0.5), (4.6, 0.5), (4.6, 10.5), (-4.6, 10.5)], 0.5, CK('aprendiz') if i != 1 else '#e8e0c8', m, off=(i*0.6 - 0.6, i*0.3), ang=(-8, 3, 10)[i], y=i*0.6 - 0.6, bev=0.1)
    for i in range(4): box('linha%d' % i, (6.0 - (i % 2)*1.6, 0.3, 0.4), (-0.4 - (i % 2)*0.6, -1.3, 8.6 - i*1.9), '#4a4a6a', G('linhas', b), bevel=0, rot=(0, math.radians(-10), 0))
    seg('cordao', (-5.4, -1.4, 5.0), (5.6, -1.4, 6.6), 0.3, 0.3, 'corda', G('cord', b), n=4)
def K_ecoF(b):
    v = G('veu', b); P = [(-5.4, 0.6), (-3.0, 1.8), (-1.0, 0.4), (1.4, 1.8), (3.6, 0.4), (5.6, 1.6), (4.6, 7.0), (2.4, 11.4), (0, 12.4), (-2.6, 11.0), (-4.8, 6.6)]
    chapa('veu', P, 0.8, CK('ecoF'), v, bev=0.3)
    for s_ in (-1, 1): sph('olho%d' % s_, 0.7, (s_*1.6, -0.8, 8.4), '#d8b8ff', G('olhos', b))
    for i in range(3): box('dobra%d' % i, (0.4, 0.3, 6.0), (-2.6 + i*2.6, -0.5, 4.8), '#3a2060', v, bevel=0, rot=(0, (i - 1)*0.12, 0))

# pedidos de quem presta serviço em Valdor (js/40, 08/12/2026)
def M_favo(b):
    f = G('favo', b)
    for i, (x, z) in enumerate(((-2.6, 3.0), (0, 3.0), (2.6, 3.0), (-1.3, 5.3), (1.3, 5.3), (-2.6, 7.6), (0, 7.6), (2.6, 7.6), (1.3, 9.9), (-1.3, 9.9))):
        cone('cel%d' % i, 1.55, 1.55, 2.4, (x, 0, z), CM('favo'), f, rot=(math.pi/2, 0, math.pi/6), seg=6)
        cone('oco%d' % i, 0.9, 0.9, 0.6, (x, -1.2, z), '#b86a10', G('ocos', b), rot=(math.pi/2, 0, math.pi/6), seg=6)
    for i, (x, z) in enumerate(((-0.6, 1.2), (0.8, 0.6))): sph('pingo%d' % i, 0.7, (x, -1.0, z), '#ffd860', G('mel', b), s=(1, 1, 1.4))
def M_caixote(b):
    c = G('caixote', b); box('caixa', (10.0, 7.0, 7.4), (0, 0, 3.8), CM('caixote'), c, bevel=0.3)
    t = G('tabuas', b)
    for z in (0.9, 6.7): box('rip%d' % int(z), (10.4, 7.4, 0.9), (0, 0, z), '#6a4222', t, bevel=0.1)
    for x in (-4.6, 4.6): box('pe%d' % int(x), (0.9, 7.4, 7.4), (x, 0, 3.8), '#6a4222', t, bevel=0.1)
    box('diag', (0.8, 0.4, 8.6), (0, -3.7, 3.8), '#6a4222', t, bevel=0, rot=(0, math.radians(48), 0))
    box('marca', (2.6, 0.4, 2.0), (2.2, -3.75, 5.0), '#e8d090', G('marca', b), bevel=0)
def M_diarioH(b):
    l = G('livro', b); box('capa', (8.6, 2.6, 11.0), (0, 0, 5.8), CM('diarioH'), l, bevel=0.4, rot=(0, math.radians(-6), 0))
    box('folhas', (7.6, 2.0, 10.0), (0.7, 0.4, 5.8), '#f0e8d0', G('folhas', b), bevel=0.1, rot=(0, math.radians(-6), 0))
    box('lombada', (1.2, 2.8, 11.2), (-4.2, 0, 5.4), '#243a6a', G('lomb', b), bevel=0.3, rot=(0, math.radians(-6), 0))
    estrela('estrela', (0.5, -1.45, 6.4), 2.2, G('est', b), mat='#e8c048')
    seg('fita', (2.0, -1.0, 0.6), (2.6, -1.2, -1.6), 0.35, 0.3, '#c8323a', G('fita', b), n=4)
def K_hidromel(b):
    g = G('garrafa', b); cone('garrafa', 3.4, 3.6, 6.4, (0, 0, 3.4), CK('hidromel'), g, seg=14); sph('ombro', 1, (0, 0, 6.6), CK('hidromel'), g, s=(3.4, 3.4, 1.8))
    cone('garg', 1.3, 1.2, 2.2, (0, 0, 9.0), CK('hidromel'), g, seg=10); cone('rolha', 1.0, 1.25, 1.4, (0, 0, 10.6), 'madeira', G('rolha', b), seg=8)
    seg('cordao', (-1.4, -1.0, 9.0), (1.6, -1.4, 7.4), 0.3, 0.3, 'corda', G('cord', b), n=4)
    box('rotulo', (4.8, 0.4, 3.0), (0, -3.4, 3.6), '#f4ecd8', G('rot', b), bevel=0.2); box('abelha', (1.4, 0.4, 1.0), (0, -3.65, 3.7), '#3a2a1a', G('ab', b), bevel=0)
    brilho(b, -1.9, 6.2, 0.6, -3.3)

# a Mina Selada de Altaforja (js/41, 08/12/2026)
def M_ratazana(b):
    r = G('rabo', b); P = espiral(0.4, 5.6, 4.8, 1.0, -150, 200, 12)
    for i in range(len(P) - 1): rr = 1.3 - i*0.09; seg('r%d' % i, P[i], P[i + 1], rr, max(0.25, rr - 0.09), CM('ratazana'), r, n=8)
    sph('toco', 1.5, (P[0][0], 0, P[0][1]), '#6a5e58', G('pelo', b), lumpy=0.3, seed=1)
def M_mineiroA(b):
    l = G('lamp', b); box('base', (6.0, 4.4, 1.4), (0, 0, 1.2), '#3a3e48', l, bevel=0.3)
    cone('vidro', 2.6, 2.6, 6.0, (0, 0, 5.2), '#a8e8e0', l, seg=10); box('teto', (5.6, 4.2, 1.2), (0, 0, 8.8), '#3a3e48', l, bevel=0.3)
    for k in (-1, 1): seg('grade%d' % k, (k*2.6, -1.8, 2.0), (k*2.6, -1.8, 8.4), 0.3, 0.3, '#3a3e48', l, n=4)
    seg('alca', (-2.2, 0, 9.6), (2.2, 0, 9.6), 0.35, 0.35, '#5a5e6a', l, n=4); chama(G('fogo', b), base='#7ab0a8', miolo='#e8fff8', H=4.4, R=1.4)
def M_besouroP(b):
    m = G('mand', b)
    for k in (-1, 1): chapa('mand%d' % k, perfil(10, 3.2, 0.2, k*0.18, 8), 1.6, CM('besouroP'), m, off=(k*2.6, 1.0), ang=k*-14, bev=0.4)
    sph('ponta_l', 0.7, (-3.6, -0.8, 10.4), '#ff9a3a', G('lasca', b))
def M_escoria(b):
    e = G('escoria', b); sph('bloco', 1, (0, 0, 4.0), '#5a3a2a', e, s=(5.4, 3.6, 3.8), lumpy=0.8, seed=4)
    for i, (x, z) in enumerate(((-1.8, 5.4), (1.4, 3.0), (2.6, 5.8))): sph('veio%d' % i, 0.9, (x, -2.6, z), CM('escoria'), e, s=(1.6, 0.5, 0.6))
    brilho(b, -1.0, 6.8, 0.7, -3.2)
def M_sentinelaF(b):
    g = G('eng', b); cone('roda', 4.6, 4.6, 1.8, (0, 0, 5.6), CM('sentinelaF'), g, rot=(math.pi/2, 0, 0), seg=10)
    for i in range(8): a = i*math.pi/4; box('dente%d' % i, (1.6, 1.6, 1.6), (5.2*math.cos(a), 0, 5.6 + 5.2*math.sin(a)), CM('sentinelaF'), g, bevel=0.2, rot=(0, -a, 0))
    cone('eixo', 1.4, 1.4, 2.4, (0, 0, 5.6), '#2a2a30', G('eixoG', b), rot=(math.pi/2, 0, 0), seg=8)
def M_korvath(b):
    l = G('lingote', b); box('lingote', (10, 4.0, 5.4), (0, 0, 3.4), CM('korvath'), l, bevel=0.6)
    cone('circulo', 2.0, 2.0, 0.5, (0, -2.1, 3.6), '#8a4ad8', G('circ', b), rot=(math.pi/2, 0, 0), seg=16)
    cone('vazio', 1.3, 1.3, 0.6, (0, -2.25, 3.6), 'void', G('vaz', b), rot=(math.pi/2, 0, 0), seg=16)
def K_ratazana(b):
    q = G('queijo', b); chapa('queijo', [(-5.2, 0.5), (5.2, 0.5), (5.2, 5.6), (-5.2, 8.4)], 4.0, CK('ratazana'), q, bev=0.4)
    for i, (x, z) in enumerate(((-2.4, 3.0), (1.8, 4.2), (3.6, 2.0))): sph('furo%d' % i, 0.8, (x, -2.0, z), '#a8862a', G('furos', b), s=(1, 0.4, 1))
    sph('mordida', 1.8, (5.2, 0, 5.4), '#a8862a', G('mord', b), s=(1, 1.2, 1))
def K_mineiroA(b): frasco(b, CK('mineiroA'), larg=1.0, vidro='#d8e8c0')
def K_besouroP(b):
    e = G('casca', b); sph('casca', 1, (0, 0, 5.4), CK('besouroP'), e, s=(5.0, 2.6, 5.4), cut=lambda v: v.y > 0.3)
    cone('broca', 1.4, 0.1, 4.0, (0, -1.2, 11.6), '#c8d0dc', G('broca', b), seg=8); brilho(b, -2.2, 7.8, 0.9, -2.4)
def K_escoria(b): frasco(b, CK('escoria'), alto=True, larg=1.1)
def K_sentinelaF(b):
    m = G('mola', b); P = [(math.cos(t*0.9)*3.2, 1.6 + t*0.55) for t in range(18)]
    for i in range(len(P) - 1): seg('m%d' % i, (P[i][0], -math.sin(i*0.9)*1.2, P[i][1]), (P[i + 1][0], -math.sin((i + 1)*0.9)*1.2, P[i + 1][1]), 0.5, 0.5, CK('sentinelaF'), m, n=6)

# a Gruta do Silente, no Porto (js/42, 08/12/2026)
def M_enguia(b):
    e = G('pele', b); P = espiral(0, 5.6, 4.6, 1.4, -160, 160, 12)
    for i in range(len(P) - 1): seg('p%d' % i, P[i], P[i + 1], 1.4 - i*0.08, 1.3 - i*0.08, CM('enguia'), e, n=8)
    for i in range(3): sph('fa%d' % i, 0.5, (P[i*3 + 1][0], -1.4, P[i*3 + 1][1]), '#7ae8ff', G('faiscas', b))
def M_marujoF(b):
    a = G('brinco', b); cone('aro', 3.4, 3.4, 0.8, (0, 0, 6.0), CM('marujoF'), a, rot=(math.pi/2, 0, 0), seg=16)
    cone('furo', 2.4, 2.4, 1.0, (0, 0, 6.0), 'void', G('furo', b), rot=(math.pi/2, 0, 0), seg=16); brilho(b, -2.2, 8.0, 0.6, -1.0)
def M_coralV(b):
    g = G('coral', b)
    for i, (x, h, r) in enumerate(((-2.4, 9, -0.3), (0.4, 11, 0.1), (2.8, 8, 0.4))):
        seg('r%d' % i, (x*0.4, 0, 1.0), (x, 0, h), 0.9, 0.5, CM('coralV'), g, n=6); sph('pt%d' % i, 0.7, (x, 0, h), '#ffb0b0', g)
def M_eremita(b):
    c = G('concha', b)
    for i in range(6): a = i*1.1; r = 3.4 - i*0.45; sph('v%d' % i, r, (math.cos(a)*1.2, 0, 4.0 + i*1.1 + math.sin(a)*0.8), CM('eremita') if i % 2 else '#a8986a', c)
def M_morvane(b):
    l = G('lant', b); box('corpo', (5.2, 4.0, 6.4), (0, 0, 4.6), '#3a3e48', l, bevel=0.4)
    sph('luz', 1.6, (0, -1.8, 4.6), CM('morvane'), G('luzG', b), s=(1, 0.5, 1.3))
    cone('teto', 3.4, 0.6, 2.2, (0, 0, 8.8), '#3a3e48', l, seg=8); seg('alca', (-1.6, 0, 10), (1.6, 0, 10), 0.35, 0.35, '#8ab0b0', l, n=4)
def K_enguia(b): frasco(b, CK('enguia'), alto=True, larg=1.0)
def K_marujoF(b): frasco(b, CK('marujoF'), larg=1.2, vidro='#c89a5a')
def K_coralV(b):
    g = G('coral', b)
    for i, (x, h) in enumerate(((-2.2, 8), (0.6, 10), (2.6, 7))): seg('r%d' % i, (x*0.4, 0, 1.0), (x, 0, h), 0.9, 0.5, CK('coralV'), g, n=6); sph('pt%d' % i, 0.7, (x, 0, h), '#ffb0b0', g)
def K_eremita(b):
    c = G('concha', b); sph('c', 1, (0, 0, 5.0), CK('eremita'), c, s=(5.0, 2.4, 4.6), cut=lambda v: v.y > 0.3)
    for i in range(4): box('raia%d' % i, (0.4, 0.4, 7.0), (-2.4 + i*1.6, -2.3, 5.0), '#a8986a', G('raias', b), bevel=0, rot=(0, (i - 1.5)*0.2, 0))

# anéis (10/12/2026): o equipamento do slot anel, que não aparece no corpo. Um por anel-base (BASES.anel, pelo tierOf) e os 2 lendários (LEG.anel).
# A pedra é R_o: o jogo pinta com a cor da raridade (RARC), como a gema das armas e dos elmos.
def aro(par, cor, R=3.6, r=0.8, Z=4.6):
    a = G('aro', par); tubo('aro', arco(0, Z, R, 0, 360, 24), r, r, cor, a, n=8); a.rotation_euler = (0, 0, math.radians(38)); return a
def A_0(b): aro(b, '#c87a46', R=3.4, r=0.7); sph('pedra', 1.35, (0, -0.2, 8.5), 'R_o', G('pedraG', b))
def A_1(b):
    aro(b, 'prata', R=3.5, r=0.75); cone('engaste', 1.5, 1.1, 1.0, (0, 0, 8.3), 'prata', G('engaste', b), seg=12)
    gema('pedra', 1.6, (0, 0, 9.8), 'R_o', G('pedraG', b), seg_=8)
def A_2(b):
    aro(b, 'ouro', R=3.5, r=0.95); e = G('engaste', b); cone('base', 1.6, 1.2, 0.9, (0, 0, 8.4), 'ouro', e, seg=12)
    for i in range(4): a = math.radians(45 + i*90); seg('garra%d' % i, (math.cos(a)*1.3, math.sin(a)*1.3, 8.6), (math.cos(a)*1.5, math.sin(a)*1.5, 10.4), 0.3, 0.2, 'ouro', e, n=4)
    gema('pedra', 1.7, (0, 0, 10.0), 'R_o', G('pedraG', b), seg_=8)
    for s in (-1, 1): sph('bola%d' % s, 0.5, (s*2.3, -0.4, 7.6), 'ouro', e)
def A_3(b):
    aro(b, '#e8e4d8', R=3.6, r=0.85); e = G('engaste', b); cone('base', 1.9, 1.4, 1.0, (0, 0, 8.5), '#e8e4d8', e, seg=12)
    gema('pedra', 2.0, (0, 0, 10.4), 'R_o', G('pedraG', b), seg_=8)
    for s in (-1, 1): sph('safira%d' % s, 0.7, (s*2.5, -0.5, 7.9), '#3a6ad8', G('safiras', b))
def A_4(b):
    aro(b, 'ouro', R=3.1, r=0.9, Z=4.2); r = G('raios', b)
    for i in range(10): a = math.radians(i*36); seg('raio%d' % i, (math.cos(a)*1.6, -0.6, 8.9 + math.sin(a)*1.6), (math.cos(a)*3.0, -0.6, 8.9 + math.sin(a)*3.0), 0.65, 0.05, 'ouro', r, n=4)
    sph('pedra', 1.5, (0, -1.0, 8.9), 'R_o', G('pedraG', b))
def A_5(b):
    aro(b, '#3a3448', R=3.4, r=1.0); s = G('selo', b)
    cone('disco', 2.9, 2.9, 0.9, (0, -0.6, 9.6), '#18141e', s, rot=(math.pi/2, 0, 0), seg=20)
    tubo('halo', arco(0, 9.6, 2.9, 0, 360, 20, y=-1.2), 0.42, 0.42, 'R_o', G('haloG', b), n=6)
    tubo('lua', arco(0.9, 9.6, 1.5, 120, 240, 6, y=-1.3), 0.35, 0.35, 'prata', G('luaG', b), n=5)

ITENS = {}
for _k in list(globals()):
    if _k.startswith('M_'): ITENS['mat_' + _k[2:]] = globals()[_k]
    if _k.startswith('K_'): ITENS['con_' + _k[2:]] = globals()[_k]
    if _k.startswith('A_'): ITENS['anel_' + _k[2:]] = globals()[_k]
