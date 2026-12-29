# Ecos de Valdoria — quadros de ação (ataque, golpe sofrido e morte), pedido do dono em 10/12/2026.
# Comuns a heróis, monstros e chefes: depois dos 5 quadros de sempre (parado + 4 andando), cada direção ganha mais 6:
#   6 = A1 preparando o golpe (inclina para trás, braços erguidos)   7 = A2 o golpe (avança e inclina para a frente)
#   8 = H  golpe sofrido (recua)                                      9 = D1 caindo        10 = D2 caído no chão
#   11 = S rastro do golpe (etapa 6, logo abaixo)
# A queda é de lado: quem fica em pé tomba atravessado na tela; bicho comprido rola em volta do próprio eixo e mostra a barriga. Caído, fica centrado no quadro. Os quadros têm uma folga em volta para caber tudo isso.
import math, bpy
import numpy as np
from mathutils import Matrix, Vector

# Exagero (29/12/2026, etapa 6 do guia "Deixar o visual mais atrativo"): o A1 recua uns 30% mais, o A2 passa do ponto
# (o golpe continua depois de acertar) e há um 11º quadro, S, no meio do golpe, com o rastro (smear) do que bate: a arma
# (ou a mão, para quem bate sem nada nela) para quem tem braços; bicho sem braços só estica o corpo para a frente.
# Capa, cabelo, rabo de cavalo e caudas atrasam meio quadro (caudas, atrasa; CAPA e CABELO no herois.py). O S fica no fim da lista para os quadros
# de antes não mudarem de lugar; folha sem ele (10 quadros) usa o A2 no lugar.
ACOES = ['A1', 'A2', 'H', 'D1', 'D2', 'S']
# p = inclinação para a frente (radianos, em volta dos pés), y = avanço para a frente (unidades), q = queda para trás
# st = esticar para a frente (só bicho comprido, no S), sq = achatar (golpe sofrido: 10% mais baixo e um pouco mais largo)
POSE = {'A1': dict(p=-0.26, y=0.78, sq=0.92), 'A2': dict(p=0.38, y=-0.85), 'H': dict(p=-0.36, y=0.9, sq=0.9),
        'D1': dict(p=-0.10, q=0.85), 'D2': dict(q=1.52), 'S': dict(p=0.2, y=-0.35, st=1.3)}
# ombros: quanto o braço gira para a frente (o braço pende em -Z; -3.0 = erguido acima da cabeça, -1.6 = esticado à frente)
BRACO = {'A1': -3.0, 'A2': -0.75, 'H': 0.5, 'D1': -0.6, 'D2': -2.9, 'S': -1.8}
UM = ('st', 'sq')  # valem 1 quando faltam
# rastro: pontos do caminho entre o A1 e o S que deixam marca no quadro S (do mais antigo ao mais novo)
SUBS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

def entre(u, extra=None):
    """cria a ação '~', no ponto u (0 = A1, 1 = S) do caminho do golpe; extra: outras tabelas {ação: valor} do roteiro"""
    a, b = POSE['A1'], POSE['S']
    POSE['~'] = {k: a.get(k, 1 if k in UM else 0)*(1-u) + b.get(k, 1 if k in UM else 0)*u for k in set(a) | set(b)}
    BRACO['~'] = BRACO['A1']*(1-u) + BRACO['S']*u
    for T in (extra or []):
        x, y = T['A1'], T['S']
        T['~'] = {k: x[k]*(1-u) + y[k]*u for k in x} if isinstance(x, dict) else tuple(p*(1-u) + q*u for p, q in zip(x, y)) if isinstance(x, tuple) else x*(1-u) + y*u

def _viz(m, n=1):
    for _ in range(n):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def rastro(q, subs, up=8, tom=0.97):
    """q: quadro S (canais id, luz, alfa, grupo, profundidade, normal); subs: [(id, alfa, grupo, prof)] do caminho, do mais
    antigo ao mais novo. Onde o S não tem nada e o caminho passou, entra o rastro: o material do ponto mais novo, num tom só,
    sem relevo, atrás do resto (o contorno separa o corpo do rastro). Os buracos entre um ponto e outro são fechados."""
    tid = np.full(q.shape[:2], -1.0); tg = np.zeros(q.shape[:2]); td = np.zeros(q.shape[:2])
    for idm, al, gm, dep in subs:
        m = (al > .5) & (idm >= 0); tid[m] = idm[m]; tg[m] = gm[m]; td[m] = dep[m]
    tem = tid >= 0
    if not tem.any(): return q
    r = up//2; fecha = ~_viz(~_viz(tem, r), r)  # fechamento: liga os pontos do caminho
    falta = fecha & ~tem
    for _ in range(r*3):  # o que foi fechado pega o material do vizinho
        if not falta.any(): break
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s = np.roll(np.roll(tid, dy, 0), dx, 1); ok = falta & (s >= 0)
            tid[ok] = s[ok]; td[ok] = np.roll(np.roll(td, dy, 0), dx, 1)[ok]; falta &= ~ok
    m = fecha & (tid >= 0) & (q[..., 2] <= .5)
    q = q.copy(); q[m, 0] = tid[m]; q[m, 1] = tom; q[m, 2] = 1; q[m, 3] = 99; q[m, 4] = td[m] + 40
    if q.shape[-1] >= 8: q[m, 5] = .5; q[m, 6] = .5; q[m, 7] = 0
    return q

def alto(root):
    """em pé (mais alto que comprido) ou comprido, olhando o modelo parado e de frente"""
    root.matrix_basis = Matrix.Identity(4); bpy.context.view_layer.update(); zs, ys = [], []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        for c in o.bound_box: w = o.matrix_world @ Vector(c); zs.append(w.z); ys.append(w.y)
    return (max(zs) - min(zs)) > 1.15*(max(ys) - min(ys))

def aplica(root, yaw, acao, scale=1.0):
    """coloca o modelo inteiro (root, sem pai) na pose da ação, olhando para yaw"""
    P = POSE.get(acao, {}) if acao else {}
    if 'alto' not in root: root['alto'] = int(alto(root))
    if root['alto']:  # gente e bicho em pé: tomba para o lado da tela (para trás de quem olha para a direita ou a esquerda)
        b = P.get('q', 0)*(-1 if math.sin(yaw) > .01 else 1); R0, R1 = Matrix.Rotation(b, 4, 'Y'), Matrix.Rotation(0, 4, 'Y')
    else:  # bicho comprido: rola de lado em volta do próprio eixo (mostra a barriga), para longe da câmera ou para o lado
        b = P.get('q', 0)*(-1 if math.sin(yaw) < -.01 else 1); R0, R1 = Matrix.Rotation(0, 4, 'Y'), Matrix.Rotation(b, 4, 'Y')
    st = 1 if root['alto'] else P.get('st', 1); sq = P.get('sq', 1)  # quem fica em pé não estica (o rastro é da arma)
    sx, sy, sz = scale/math.sqrt(st*sq), scale*st/math.sqrt(sq), scale*sq/math.sqrt(st)  # o volume não muda
    M = (R0 @ Matrix.Rotation(yaw, 4, 'Z') @ R1 @ Matrix.Translation((0, P.get('y', 0), 0))
         @ Matrix.Rotation(P.get('p', 0), 4, 'X') @ Matrix.Diagonal((sx, sy, sz, 1)))
    root.matrix_basis = M
    if acao:  # nada abaixo do chão (inclinar em volta dos pés afunda o focinho); caído, o corpo também fica centrado no quadro
        bpy.context.view_layer.update()
        zs, ys, xs = [], [], []
        for o in bpy.context.scene.objects:
            if o.type != 'MESH' or o.hide_render or o.get('peca', 'corpo') != 'corpo': continue  # herói: conta só o corpo (as camadas não se separam)
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); zs.append(w.z); ys.append(w.y); xs.append(w.x)
        if zs:
            k = 1 if acao == 'D2' else .5 if acao == 'D1' else 0
            dz = max(0.0, -min(zs)); dx = -(min(xs) + max(xs))/2*k; dy = -(min(ys) + max(ys))/2*k*.6
            # o que ficou abaixo da borda de baixo do quadro (pés a MG pixels dela, câmera a E radianos) vai um pouco para trás
            if 'E' in root:
                E, MG = root['E'], root['MG']
                v = min(z + dz + (y + dy)*math.tan(E) for z, y in zip(zs, ys))*math.cos(E)
                if v < -MG + .4: dy += (-MG + .4 - v)/math.sin(E)
            root.matrix_basis = Matrix.Translation((dx, dy, dz)) @ M

def ombros_de(scene):
    """os ombros do modelo (empties 'ombro…', com o braço pendendo em -Z) e a rotação de cada um parado"""
    return {o: tuple(o.rotation_euler) for o in scene.objects if o.type == 'EMPTY' and o.name.startswith('ombro')}

def bate(scene, ombros):
    """as partes que deixam rastro no golpe: a ponta do braço da arma (só o que fica na metade de fora do alcance: a lâmina,
    a mão ou a garra). Nos modelos, a arma fica no ombro1 e o escudo, o arco ou a lanterna no ombro-1; com as duas mãos
    iguais (sem nada nelas), os dois braços deixam rastro. Bicho sem braços não deixa rastro: o S dele é o corpo esticado."""
    ms = [o for o in scene.objects if o.type == 'MESH']
    if not ombros: return []
    bpy.context.view_layer.update(); sub = {}
    for sh in ombros:
        o0 = sh.matrix_world.translation
        sub[sh] = {o: max((o.matrix_world @ Vector(c) - o0).length for c in o.bound_box) for o in ms if _desce(o, sh)}
    nomes = {sh.name: sh for sh in ombros}; d, e = nomes.get('ombro1'), nomes.get('ombro-1')
    mat = lambda sh: {o.get('mat') for o in sub[sh]}
    usa = [d] if d and e and mat(d) != mat(e) else list(ombros)
    out = []
    for sh in usa:
        if sub.get(sh): r = max(sub[sh].values()); out += [o for o, x in sub[sh].items() if x > r*0.55]
    return out
def lados(ombros, bat):
    """os braços que não batem (o do escudo) se mexem menos no golpe, para não cobrirem o rosto"""
    return {sh.name: 0.35 for sh in ombros if bat and not any(_desce(o, sh) for o in bat)}

def _desce(o, sh):
    p = o.parent
    while p is not None:
        if p is sh: return True
        p = p.parent
    return False

def caudas(scene):
    """os pivôs das caudas (o último da cadeia de cada uma), para atrasarem nos golpes"""
    t = [o for o in scene.objects if o.type == 'EMPTY' and (o.name.startswith('rabo') or o.name.startswith('cauda'))]
    return [o for o in t if not any(c in t for c in o.children)]
# quanto a cauda atrasa em cada ação: + = para trás (o corpo foi para a frente e ela ficou), - = para a frente
CAUDA = {'A1': -0.4, 'S': 1.0, 'A2': 0.7, 'H': -0.5}
def repoe(tails):
    """antes das animações do quadro: a cauda volta ao lugar (as que nenhuma animação mexe não acumulam o atraso)"""
    for o in tails:
        if 'r0' not in o: o['r0'] = list(o.rotation_euler)
        o.rotation_euler = tuple(o['r0'])
def _ponta(o, root):
    ms = [c for c in o.children_recursive if c.type == 'MESH']
    if not ms: return Vector()
    s = Vector()
    for c in ms: s += sum((c.matrix_world @ Vector(b) for b in c.bound_box), Vector())/8
    return root.matrix_world.inverted() @ (s/len(ms))
def atrasa(tails, acao, root, k=0.5):
    """depois das animações do quadro: gira cada cauda em X para trás (a ponta vai para as costas) ou para a frente"""
    if not acao: return
    for o in tails:
        if 'sgn' not in o:  # para que lado do giro a ponta vai para trás, medido uma vez na pose de descanso
            r = tuple(o.rotation_euler); vl = bpy.context.view_layer; ys = []
            for d in (0.15, -0.15):
                o.rotation_euler = (r[0] + d, r[1], r[2]); vl.update(); ys.append(_ponta(o, root).y)
            o.rotation_euler = r; vl.update(); o['sgn'] = 1 if ys[0] >= ys[1] else -1
        o.rotation_euler = (o.rotation_euler[0] + CAUDA.get(acao, 0)*k*o['sgn'], o.rotation_euler[1], o.rotation_euler[2])

def bracos(ombros, acao, lado=None):
    """gira os ombros para a pose da ação (sem ação, volta ao parado); lado: {nome do ombro: fator} (1 = padrão), que só
    vale no golpe (A1, S, A2 e o caminho entre eles)"""
    for o, r in ombros.items():
        f = (lado or {}).get(o.name, 1.0) if acao in ('A1', 'S', 'A2', '~') else 1.0
        o.rotation_euler = (r[0] + (BRACO[acao]*f if acao else 0), r[1], r[2])
