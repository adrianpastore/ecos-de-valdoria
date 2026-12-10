# Ecos de Valdoria — quadros de ação (ataque, golpe sofrido e morte), pedido do dono em 10/12/2026.
# Comuns a heróis, monstros e chefes: depois dos 5 quadros de sempre (parado + 4 andando), cada direção ganha mais 5:
#   6 = A1 preparando o golpe (inclina para trás, braços erguidos)   7 = A2 o golpe (avança e inclina para a frente)
#   8 = H  golpe sofrido (recua)                                      9 = D1 caindo        10 = D2 caído no chão
# A queda é de lado: quem fica em pé tomba atravessado na tela; bicho comprido rola em volta do próprio eixo e mostra a barriga. Caído, fica centrado no quadro. Os quadros têm uma folga em volta para caber tudo isso.
import math, bpy
from mathutils import Matrix, Vector

ACOES = ['A1', 'A2', 'H', 'D1', 'D2']
# p = inclinação para a frente (radianos, em volta dos pés), y = avanço para a frente (unidades), q = queda para trás
POSE = {'A1': dict(p=-0.20, y=0.6), 'A2': dict(p=0.30, y=-0.6), 'H': dict(p=-0.30, y=0.8),
        'D1': dict(p=-0.10, q=0.85), 'D2': dict(q=1.52)}
# ombros: quanto o braço gira para a frente (o braço pende em -Z; -2.7 = erguido acima da cabeça, -1.3 = esticado à frente)
BRACO = {'A1': -2.7, 'A2': -1.2, 'H': 0.5, 'D1': -0.6, 'D2': -2.9}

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
    M = (R0 @ Matrix.Rotation(yaw, 4, 'Z') @ R1 @ Matrix.Translation((0, P.get('y', 0), 0))
         @ Matrix.Rotation(P.get('p', 0), 4, 'X') @ Matrix.Diagonal((scale, scale, scale, 1)))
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

def bracos(ombros, acao, lado=None):
    """gira os ombros para a pose da ação (sem ação, volta ao parado); lado: {nome do ombro: fator} (1 = padrão)"""
    for o, r in ombros.items():
        f = (lado or {}).get(o.name, 1.0)
        o.rotation_euler = (r[0] + (BRACO[acao]*f if acao else 0), r[1], r[2])
