# Transforma o render do Blender em pixel art do jogo: 3 tons por material e contorno k.
import numpy as np, sys
from PIL import Image
K = (0x1b, 0x13, 0x20)
PAL = {
 'calca': ['#2e2638', '#4a3f58', '#63587a'], 'couro': ['#5a3a1a', '#8a6a42', '#b08a5a'],
 'malha': ['#4e566a', '#7d889c', '#a8b2c4'], 'ouro': ['#8a6a20', '#c8a040', '#ffe08a'],
 'aco': ['#5d6679', '#98a4b8', '#dfe6ef'], 'pele': ['#c8906c', '#f1c7a0', '#ffe2c4'],
 'lamina': ['#7a8498', '#c4cedc', '#f4f8ff'], 'aco_esc': ['#3e4558', '#5d6679', '#98a4b8'],
 'olho': ['#1b1320']*3, 'pelo': ['#555766', '#8d8f9c', '#b4b6c2'],
 'pelo_claro': ['#8d8f9c', '#c6c8d2', '#e8eaf0'], 'pelo_esc': ['#3e4050', '#555766', '#7a7c8a'],
 'olho_am': ['#ffdd33']*3,
 'escama': ['#6a1a22', '#b0303a', '#e0584a'], 'barriga': ['#b07a2a', '#e8b048', '#ffd880'],
 'asa': ['#4a1018', '#7a2430', '#a83c44'], 'chifre': ['#9a8a70', '#e0d4b8', '#fff8e8'],
 'manto': ['#1c1230', '#3a2860', '#5a4290'], 'osso': ['#a8a090', '#e0dccc', '#fffcf0'],
 'olho_roxo': ['#d0a0ff']*3, 'gema': ['#1e8a50', '#4ad884', '#c8ffe0'], 'madeira': ['#4a2c18', '#7a5230', '#a07444'],
 'creme': ['#d0a060', '#f4d4a0', '#fff2d8'], 'fogo': ['#b83410', '#f07420', '#ffc040'], 'olho_verm': ['#e02020']*3,
 'capa': ['#6a1420', '#a82030', '#d84a50'], 'couro_esc': ['#3a2410', '#5a3a1a', '#7a5432'],
 'lamina_ep': ['#6a7ea8', '#b8cce8', '#f0f8ff'], 'runa': ['#4ac8ff', '#8ae8ff', '#e0fbff'],
 'tunica': ['#8a7c62', '#b8a888', '#dccfb2'], 'cabelo_g': ['#4a2c18', '#6a4226', '#8e5e38'],
 'cabelo_m': ['#9a90b0', '#d8d0e8', '#f4f0ff'], 'cabelo_a': ['#8a4a1a', '#c9772e', '#e8a050'],
 'R_a': ['#ff000a', '#ff000b', '#ff000c'], 'R_g': ['#ff0014', '#ff0015', '#ff0016'], 'R_o': ['#ff001e', '#ff001f', '#ff0020'],
 'asa_br': ['#a8b0c8', '#e8ecf4', '#ffffff'], 'pluma': ['#7a1f18', '#c83a2a', '#ff6a4a'], 'tan': ['#8a7448', '#b8a070', '#d8c898'],
 'tan_esc': ['#6a5634', '#8a7448', '#a8925e'], 'ferro_esc': ['#24232c', '#3a3a48', '#6a6a78'], 'rubi': ['#7a0a14', '#e0303a', '#ff9a9a'],
 'sol': ['#d08a10', '#ffd24a', '#fff6c0'], 'noite': ['#141c40', '#2a3a7a', '#44589e'], 'estrela': ['#c8d4ec', '#ffffff', '#ffffff'],
 'celeste': ['#4a82c0', '#8ac8f0', '#d0f0ff'], 'tempest': ['#1c1c30', '#30304c', '#4a4a6a'], 'raio': ['#e0a010', '#ffe040', '#fffab0'],
 'corda': ['#6a4420', '#8a5a2c', '#b07a44'], 'madeira_cl': ['#a07a4a', '#c8a060', '#e8c890'], 'madeira_esc': ['#24160c', '#4a2c18', '#6a4224'],
 'jade': ['#2a8a5a', '#7adfa0', '#c8ffe0'], 'prata': ['#8a9ab8', '#d8e2f4', '#ffffff'], 'vazio': ['#2a1440', '#4a2a70', '#6a4a98'],
 'void': ['#000000', '#0a0612', '#2a1a40'], 'roxo': ['#7a2ab8', '#c070ff', '#e8c0ff'], 'cristal': ['#5ab0d8', '#a8f0ff', '#ffffff'],
 'rosa': ['#c85a98', '#ffb0e0', '#ffe8f6'], 'mascara': ['#141018', '#2a1e2a', '#40303e'],
 'lamina_br': ['#c8c0b0', '#f4ecdc', '#ffffff'],
 'tronco': ['#4a2c18', '#6a4224', '#8a5a32'], 'folha': ['#2a6430', '#4a9a42', '#7fd06a'],
 'pedra': ['#64605a', '#96918a', '#c8c4bc'], 'musgo': ['#3e7a32', '#5e9e44', '#8ac85a'],
 'geleia': ['#2f8a3a', '#5fcf5a', '#a8f0a0'], 'geleia_br': ['#c8ffc0', '#ffffff', '#ffffff'],
 'cogumelo': ['#9a4a1a', '#d8743a', '#ffb080'], 'caule': ['#c8b898', '#efe0c0', '#fff8ec'], 'branco': ['#d8d0c8', '#fff4e0', '#ffffff'],
 'esp_roxo': ['#4a1a5a', '#8a3aa0', '#c070d0'], 'esp_luz': ['#8ac030', '#c8ff60', '#f0ffc0'],
 'esquilo': ['#8a4a1a', '#c8642a', '#e88a4a'], 'esq_claro': ['#c8a070', '#f4d8b0', '#fff0dc'],
 'verme': ['#9a4a6a', '#d87a9a', '#f0a8c0'], 'verme_esc': ['#6a2a48', '#a85478', '#d07ca0'], 'aranha': ['#2a1238', '#3e2152', '#6a3a8a'],
 'orc': ['#3a5a1e', '#6b9a3e', '#9ac868'], 'dente': ['#c8c0a0', '#f5f0da', '#ffffff'],
 'runa_c': ['#2aa89e', '#54e3d6', '#bfffff'], 'lingua': ['#8a1a24', '#c0303a', '#ff6a6a'],
 'salg': ['#3f7a2a', '#7ab04a', '#b8e878'], 'salg_v': ['#2f4a22', '#5a7a3a', '#8aa060'], 'guax': ['#4a4a52', '#8a8a92', '#b8b8c0'],
 'guax_cl': ['#b8b4ac', '#e8e4dc', '#ffffff'], 'jiboia': ['#2f5a22', '#5a9a3a', '#8ad060'], 'amarelo': ['#a89020', '#d8c040', '#f8e880'],
 'pelo_pg': ['#4a3420', '#7a5a3a', '#a8845a'], 'pele_pg': ['#a07850', '#c8a078', '#e8c8a0'], 'papel': ['#9a2a1a', '#e8503a', '#ff8a6a'],
 'luz': ['#ffb040', '#ffd86a', '#fff0a0'], 'duende': ['#3a7a60', '#7ac0a0', '#b0e8c8'], 'gorro': ['#b03a2a', '#e85a4a', '#ff8a7a'],
 'totem_m': ['#5a4430', '#9a7a58', '#c8a87a'], 'teal': ['#1a5a5a', '#3a9a9a', '#7ad8d8'], 'vermelho': ['#8a1a20', '#c8323a', '#f06a6a'],
 'espirito': ['#c8c4b8', '#f4efe0', '#ffffff'], 'esp_azul': ['#4aa8e0', '#6ad8ff', '#d8f8ff'],
 'morcego': ['#3a2a4a', '#4a3a5a', '#7a6a8a'], 'asa_m': ['#2a1e38', '#4a3a5a', '#6a5a7a'], 'capuz': ['#2f4a32', '#4a6a4a', '#6a8a6a'],
 'zumbi': ['#4a6a3a', '#7a9a6a', '#a8c898'], 'roupa': ['#3a2a1a', '#5a4a3a', '#8a6a4a'], 'capacete': ['#a07a1a', '#c89a2a', '#f0c850'],
 'lagarto': ['#8a6a3a', '#c8a050', '#e0c078'], 'crista': ['#a8401a', '#e0602a', '#ff9a5a'], 'abutre': ['#2e241e', '#4a3a32', '#6a5a50'],
 'abutre_cl': ['#c8c0b0', '#f0ece0', '#ffffff'], 'pele_ab': ['#a85a4a', '#d88a7a', '#f0b0a0'], 'cacto': ['#2f5a2a', '#4a8a3a', '#7ab05a'],
 'flor': ['#b84a6a', '#e86a8a', '#ffa8c0'], 'chacal': ['#7a4a2a', '#c8904a', '#e8b878'], 'escorp': ['#7a2a1a', '#c8402a', '#e8704a'],
 'serp': ['#8a5a2a', '#d8b060', '#f0d890'], 'escar': ['#1e4a42', '#2f8a72', '#8ae0c8'], 'turbante': ['#b8ac90', '#e8dcc0', '#fff8e8'],
 'veu': ['#2a2a38', '#3a3a4a', '#5a5a6a'], 'besouro': ['#1a2a4a', '#2a4a7a', '#6a9ad8'], 'faixa': ['#a89a78', '#d8ccb0', '#f4ecd8'],
 'olho_verde': ['#5aff8a', '#5aff8a', '#5aff8a'], 'chacal_n': ['#1a1a26', '#2a2a3a', '#4a4a5a'], 'manto_k': ['#2a1636', '#4a2a5a', '#6a4a80'],
 'orbe': ['#9030e0', '#c060ff', '#f0c8ff'],
 'carang': ['#8a2a1a', '#e0603a', '#ff9a6a'], 'cinza': ['#5a6070', '#8a90a0', '#b8c0cc'], 'aguav': ['#b86aa0', '#f0a0d8', '#ffd8f4'],
 'pele_af': ['#4a6a5a', '#7a9a8a', '#a8c8b8'], 'polvo': ['#4a2a6a', '#8a4ab8', '#c080f0'], 'branco_n': ['#b8c0cc', '#eef2f8', '#ffffff'],
 'gelo': ['#5aa8d8', '#a8e0ff', '#e8f8ff'], 'pedra_az': ['#4a5068', '#7a8098', '#a8b0c8'], 'pagina': ['#c8bc98', '#f0e8d0', '#fffaf0'],
 'capa_l': ['#4a1a2a', '#7a2a3a', '#a84a5a'], 'robe_az': ['#2a3448', '#3a4a6a', '#5a6a8a'], 'eco': ['#1e1030', '#3a2460', '#5a3a8a'],
 'reboco': ['#c8b088', '#ecdcb4', '#fff4dc'], 'junta': ['#4a4640', '#5a5650', '#6a665e'],
    'pedA': ['#6e695d', '#9a9484', '#b4ae9e'], 'pedB': ['#68635a', '#918b7b', '#aca696'], 'pedC': ['#736e62', '#a39d8d', '#bdb7a7'],
    'pedD': ['#625d52', '#8a8475', '#a49e8e'], 'pedT': ['#8d8778', '#b2ac9c', '#ccc6b6'], 'pedL': ['#9a9484', '#c4beae', '#ddd8ca'], 'pedE': ['#4f4a40', '#6d685c', '#857f70'],
    'palha': ['#8a6a2a', '#b8944a', '#dcc078'], 'palha_e': ['#5a4218', '#7a5a24', '#9a7834'], 'colmo': ['#3e2a14', '#6a4a2a', '#8a6a44'], 'colmo_e': ['#2a1a0c', '#46301a', '#5e4428'],
    'telha_musgo': ['#2e4a1e', '#4a6e2a', '#6e9a3e'], 'telha_musgo_e': ['#1e3212', '#2e4a1e', '#46682a'], 'telha_pinho': ['#1e4a3a', '#2f6a52', '#4a8e6e'], 'telha_pinho_e': ['#123228', '#1e4a3a', '#2f6a52'],
    'tora1': ['#4a2c16', '#7a4e2c', '#a87444'], 'tora2': ['#422814', '#6e4527', '#98663c'], 'tora_c': ['#8a6438', '#c09060', '#e8c08a'],
    'arcA': ['#a8a294', '#d6d0c2', '#eeeadf'], 'arcB': ['#a09a8c', '#ccc6b8', '#e6e2d6'], 'arcC': ['#b0aa9c', '#dcd6c8', '#f4f0e6'], 'arcD': ['#8a8476', '#b0aa9c', '#c8c2b4'],
    'telha_noite': ['#1c2850', '#2a3a6a', '#4a5e98'], 'telha_noite_e': ['#121a38', '#1c2850', '#2a3a6a'],
    'arenA': ['#a8885a', '#d4b480', '#ecd4a4'], 'arenB': ['#9e7e52', '#c8a874', '#e2c898'], 'arenC': ['#b29266', '#dcbe8c', '#f2dcb0'], 'arenD': ['#8a6c44', '#b0905e', '#c8a874'],
    'arenT': ['#b8986a', '#e0c494', '#f6e2b8'], 'arenL': ['#c8aa7a', '#ecd6a8', '#fff0cc'], 'arenE': ['#6e5434', '#8e7048', '#a8885a'],
    'telha_mar': ['#1a5a5e', '#2a8486', '#56b4ae'], 'telha_mar_e': ['#103e42', '#1a5a5e', '#2a8486'],
    'caiado': ['#a8b2bc', '#e4eaee', '#ffffff'], 'vela': ['#bcb29c', '#ece4d0', '#fffcf0'], 'peixe': ['#4e6e8c', '#94b4cc', '#e0eef8'],
    'casco': ['#4a2a16', '#6e4224', '#8e5a34'], 'listra': ['#24407a', '#3a62a8', '#5a86c8'], 'rede': ['#6a5a3a', '#9a8a5a', '#c8b882'],
    'neve': ['#9cb0c4', '#dce8f2', '#ffffff'],
    'barro': ['#9a7046', '#c8986a', '#e2b88a'], 'cal': ['#b8ac94', '#e8e0cc', '#fffaee'], 'turq': ['#1e6a78', '#3aa0b0', '#7ad4dc'],
    'pedGA': ['#5e5e64', '#8c8c92', '#aaaab0'], 'pedGB': ['#56565c', '#828288', '#a0a0a6'], 'pedGC': ['#66666c', '#96969c', '#b4b4ba'], 'pedGD': ['#4e4e54', '#76767c', '#909096'], 'vidro': ['#2a4a7a', '#6aa0d8', '#c0e8ff'],
 'janela_luz': ['#c88a20', '#ffd060', '#fff4b0'], 'agua': ['#2a6aa8', '#5aa8e0', '#c0ecff'], 'roxo_g': ['#3a1e5a', '#5a3a8a', '#7a5aaa'],
 'telha_r': ['#8a2a24', '#b8423a', '#d86a5a'], 'telha_r_e': ['#6a1a16', '#8a2a24', '#a8423a'],
 'telha_az': ['#244a8a', '#3a6ab8', '#6a98e0'], 'telha_az_e': ['#163468', '#244a8a', '#3a6ab8'],
 'telha_v': ['#4a6a24', '#6a8a3a', '#90b058'], 'telha_v_e': ['#344e18', '#4a6a24', '#6a8a3a'],
 'telha_ard': ['#26303a', '#3a4a5a', '#5a6a7a'], 'telha_ard_e': ['#1a2028', '#26303a', '#3a4a5a'],
 'telha_m': ['#442420', '#6a3a34', '#8a5a50'], 'telha_m_e': ['#301614', '#442420', '#6a3a34'],
 'telha_c': ['#6a4226', '#8a5a3a', '#aa7a54'], 'telha_c_e': ['#4e2e18', '#6a4226', '#8a5a3a'],
 'telha_c2': ['#3e4a58', '#5a6a7a', '#7a8a9a'], 'telha_c2_e': ['#2a3440', '#3e4a58', '#5a6a7a'],
 'telha_roxo': ['#3a1e5a', '#5a3a8a', '#7a5aaa'], 'telha_roxo_e': ['#28123e', '#3a1e5a', '#5a3a8a'],
 'salge': ['#2e5e22', '#5a8e38', '#8cc05a'], 'salg_ve': ['#22361a', '#40582c', '#647a46'], 'manto_e': ['#1a0e24', '#2e1a3c', '#46285a'],
 'brasa': ['#7a1a0a', '#c83a10', '#ff7a20'], 'eco_br': ['#8a6aff', '#c8a0ff', '#f0e0ff'], 'gaviao': ['#4a3420', '#8a7458', '#b8a080'],
}
PRIO = {'junta': 1.6, 'janela_luz': 1.5, 'vidro': 1.4, 'R_o': 5, 'R_g': 1.6, 'rubi': 4, 'estrela': 4, 'raio': 2, 'runa': 1.5, 'olho_roxo': 5, 'olho_verm': 5, 'gema': 2, 'olho': 5, 'olho_am': 5, 'ouro': 1.6, 'nariz': 3, 'esp_luz': 2, 'runa_c': 3, 'lingua': 1.5, 'dente': 2, 'geleia_br': 3, 'branco': 2, 'luz': 2, 'esp_azul': 1.5, 'vermelho': 1.5, 'amarelo': 1.3, 'olho_verde': 5, 'orbe': 2, 'flor': 1.5, 'capacete': 1.3, 'eco_br': 4, 'carang': 1.2}
# cores livres (gente das cidades): material '#rrggbb' gera os 3 tons sozinho; '#rrggbb*' ganha prioridade (detalhes pequenos)
def _tons(h):
    r, g, b = (int(h[i:i+2], 16) for i in (1, 3, 5))
    esc = (r*.62 + 10, g*.58 + 6, b*.64 + 16); cl = (r + (255-r)*.38, g + (255-g)*.36, b + (255-b)*.30)
    f = lambda c: '#%02x%02x%02x' % tuple(int(max(0, min(255, v))) for v in c)
    return [f(esc), h[:7], f(cl)]
class _Pal(dict):
    def __missing__(self, k):
        if k.startswith('#'): v = self[k] = _tons(k); return v
        raise KeyError(k)
class _Prio(dict):
    def get(self, k, d=None):
        if k in self: return self[k]
        return 3 if k.startswith('#') and k.endswith('*') else d
PAL = _Pal(PAL); PRIO = _Prio(PRIO)
TH = (0.45, 0.95)
hx = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
# sombras frias e luzes quentes (etapa 6 do guia do visual, 29/12/2026): o tom escuro de cada material puxa para o azul
# e o claro para o amarelo, como nas pinturas; o do meio não muda. Fora disso ficam as cores-chave do herói (R_*, o jogo
# pinta) e o que brilha sozinho (olhos, gemas, runas, fogo), que deve continuar na cor certa.
import colorsys
SEM_HS = ('R_', 'olho', 'gema', 'runa', 'fogo', 'luz', 'brasa', 'estrela', 'raio', 'orbe', 'eco_br', 'cristal', 'janela', 'lingua', 'dente', 'vazio', 'void', 'chama', 'sol')
HS = {0: (235, 16, .05), 2: (52, 10, .03)}  # tom: (matiz para onde vai, quanto anda no máximo em graus, saturação a mais)
_COR = {}
def _gira(rgb, alvo, gr, ds):
    h, l, s = colorsys.rgb_to_hls(*(c/255 for c in rgb)); d = ((alvo/360 - h + .5) % 1) - .5
    g = max(-gr/360, min(gr/360, d))*min(1, s*3 + .35)  # cinza quase não gira, só ganha um pouco de cor
    s2 = min(1, s + ds*(1 - s)); return tuple(int(round(c*255)) for c in colorsys.hls_to_rgb((h + g) % 1, l, s2))
def cor(m, t):
    k = (m, t)
    if k not in _COR:
        c = hx(PAL[m][t]); p = PAL[m]
        if t in HS and not m.startswith(SEM_HS) and not p[0] == p[1] == p[2]: c = _gira(c, *HS[t])
        _COR[k] = c
    return _COR[k]

def sh(A, dy, dx, fill=0):
    B = np.full_like(A, fill); H, W = A.shape
    B[max(dy,0):H+min(dy,0), max(dx,0):W+min(dx,0)] = A[max(-dy,0):H+min(-dy,0), max(-dx,0):W+min(-dx,0)]
    return B

TH_M = {'folha': (0.36, 0.7), 'musgo': (0.36, 0.75)}
def tone(v, m=None):
    t = TH_M.get(m, TH)
    return 0 if v < t[0] else 1 if v < t[1] else 2

def pixelate(a, mats, f, outline=True, inner=True, rim=None, selout=None, nor=False):
    """render grande -> pixel art. Com o passe do relevo (canais 5 a 7, a normal vista pela câmera), liga também a luz de
    borda (rim) e o contorno colorido (selout); nor=True devolve junto a imagem do relevo (normal em RGB) para a luz da noite."""
    idm, lum, al = a[..., 0].astype(int), a[..., 1], a[..., 2]
    grp, dep = a[..., 3].astype(int), a[..., 4]; temN = a.shape[-1] >= 8
    if rim is None: rim = temN
    if selout is None: selout = temN
    H, W = idm.shape; h, w = H//f, W//f
    out = np.zeros((h, w, 4), np.uint8); G = np.full((h, w), -1); D = np.full((h, w), 1e9)
    M = np.full((h, w), -1); N = np.zeros((h, w, 3)); N[..., 2] = 1
    for y in range(h):
        for x in range(w):
            sl = (slice(y*f, (y+1)*f), slice(x*f, (x+1)*f))
            blk = idm[sl]; lb = lum[sl]
            n = blk.size; ids, cnt = np.unique(blk, return_counts=True)
            score = {i: c*(PRIO.get(mats[i], 1) if i >= 0 else 1) for i, c in zip(ids, cnt)}
            if score.get(-1, 0) > n*0.55:
                continue
            best = max((i for i in score if i >= 0), key=lambda i: score[i])
            sel = blk == best; M[y, x] = best
            v = float(lb[sel].mean())
            out[y, x, :3] = cor(mats[best], tone(v, mats[best])); out[y, x, 3] = 255
            gs, gc = np.unique(grp[sl][sel], return_counts=True); G[y, x] = gs[gc.argmax()]
            D[y, x] = float(np.median(dep[sl][sel]))
            if temN:  # Blender: z da câmera aponta para dentro da tela; aqui z > 0 = virado para quem olha
                q = a[..., 5:8][sl][sel].astype(np.float64).mean(0)*2 - 1; q[2] = -q[2]; N[y, x] = q/(np.linalg.norm(q) + 1e-6)
    op = out[..., 3] > 0
    nb = sum(sh(op, dy, dx).astype(int) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    lone = op & (nb == 0); out[lone] = 0; op &= ~lone
    kk = np.array(K, float)
    def escuro(i):  # tom mais escuro do material (as cores-chave do herói ficam num cinza neutro)
        m = mats[i]; return np.array(hx('#3a3f4a') if m.startswith('R_') else cor(m, 0), float)
    if rim and temN:
        # luz de borda: na beirada do desenho, a superfície virada para a direita e para trás (contra o sol) acende
        edge = np.zeros_like(op)
        for dy, dx in ((0, 1), (-1, 1), (-1, 0), (1, 1)): edge |= ~sh(op, dy, dx, False)
        r = op & edge & (N[..., 0] > .3) & (N[..., 2] < .85) & (N[..., 1] > -.25)
        for y, x in zip(*np.nonzero(r)):
            m = mats[M[y, x]]
            if m.startswith('R_'): out[y, x, :3] = hx(PAL[m][2]); continue  # cor-chave: só o tom claro, para o jogo pintar
            c = np.array(cor(m, 2), float); out[y, x, :3] = np.clip(c + (np.array([255, 240, 210]) - c)*.3, 0, 255)
    if inner:
        mark = np.zeros_like(op)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            Gq = sh(G, dy, dx, -1); Dq = sh(D, dy, dx, 1e9)
            mark |= op & (Gq >= 0) & (Gq != G) & (Dq < D - 0.9)
        if selout:  # linha interna na cor escura do próprio material, e não no preto
            for y, x in zip(*np.nonzero(mark)): out[y, x, :3] = escuro(M[y, x])*.55 + kk*.45
        else: out[mark, :3] = K
    if outline:
        ring = np.zeros_like(op)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ring |= sh(op, dy, dx)
        ring &= ~op; out[ring, :3] = K; out[ring, 3] = 255
        if selout:  # contorno colorido: puxa a cor do vizinho, mais claro do lado da luz (em cima e à esquerda)
            for y, x in zip(*np.nonzero(ring)):
                acc = []; lit = 0
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y+dy, x+dx
                    if 0 <= yy < h and 0 <= xx < w and op[yy, xx]: acc.append(escuro(M[yy, xx])); lit += (dy > 0 or dx > 0)
                k = .5 if lit*2 >= len(acc) else .8
                out[y, x, :3] = np.clip(np.mean(acc, 0)*(1-k) + kk*k, 0, 255)
        if temN:
            for y, x in zip(*np.nonzero(ring)):  # normal do contorno: para fora
                s = np.zeros(3)
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y+dy, x+dx
                    if 0 <= yy < h and 0 <= xx < w and op[yy, xx]: s += N[yy, xx]; s[0] -= dx*.6; s[1] += dy*.6
                s[2] = max(s[2], .3); N[y, x] = s/(np.linalg.norm(s) + 1e-6)
    if not nor: return out
    # relevo em RGB (0..255 = -1..1, em 16 níveis para a imagem ficar pequena); transparente onde o desenho é
    nm = np.zeros((h, w, 4), np.uint8); q = np.clip(np.rint((N*.5 + .5)*15), 0, 15)*17
    nm[..., :3] = q.astype(np.uint8); nm[..., 3] = out[..., 3]; nm[out[..., 3] == 0] = 0
    return out, nm

def smooth(a, mats):
    """Versão sem pixelar: o render grande com os mesmos tons (para ver o modelo)."""
    idm, lum, al = a[..., 0].astype(int), a[..., 1], a[..., 2]
    out = np.zeros(idm.shape + (4,), np.uint8)
    for i, m in enumerate(mats):
        sel = idm == i
        for t in range(3):
            s2 = sel & (np.vectorize(tone)(lum) == t) if False else sel & ((lum >= ([-9]+list(TH))[t]) & (lum < (list(TH)+[9])[t]))
            out[s2, :3] = hx(PAL[m][t]); out[s2, 3] = 255
    return out
