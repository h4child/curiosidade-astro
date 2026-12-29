"""Apófis: a descoberta, o susto de 2004, o alívio de 2021 e a passagem a 32 mil km em 13/04/2029.

As distâncias estão na escala certa (1 unidade = raio da Terra, 6.371 km); o asteroide e os satélites estão muito
ampliados. A forma do asteroide é a do Toutatis (medida por radar, modelo da NASA): ainda não há imagem de perto do Apófis.
"""
from pathlib import Path

import cv2
import numpy as np

import cinema
from cenas import Base, brilho_tela, mix, rampa, tranco
from malha import Malha, abrir, caixa, haste
from mundo import Corpo, girar, orientar, suave, unitario
from nucleo import H, W

PASTA = Path(__file__).parent
SOL = unitario([.80, .28, .55])
ORDEM = [0, 1, 3, 4, 2, 5, 6]                         # enquadramento usado em cada cena do roteiro
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]
PERTO = unitario([.55, 0, .83])                      # direção do ponto de maior aproximação
ANDA = unitario(np.cross([0, 1, 0], PERTO) * .86 + np.array([0, .5, 0]))
GEO = 6.62                                           # órbita geoestacionária, em raios da Terra
MIN = 6.0                                            # 32 mil km acima do chão


def caminho(s):
    """Trajetória do Apófis; a gravidade da Terra curva o caminho."""
    s = np.asarray(s, float)[..., None]
    return PERTO * (MIN - .018 * s * s) + ANDA * s


def batida(s):
    """O caminho que se temeu em 2004: termina na Terra (s de 0 a 1)."""
    s = np.asarray(s, float)[..., None]
    a, b, c = caminho(-9.0), PERTO * 4.6 - ANDA * 1.5, unitario(PERTO + ANDA * .2)
    return (1 - s) ** 2 * a + 2 * s * (1 - s) * b + s * s * c


def campo(larg):
    """Campo de futebol de 105 x 68 m, deitado, com o comprimento em X."""
    a = larg / 105
    m = caixa((105 * a, .2 * a, 68 * a), cor=(.05, .30, .08), proprio=.45)
    linha = dict(cor=(.9, .95, .9), proprio=.8)
    for z in (-32, 32):
        m += caixa((100 * a, .6 * a, 1.1 * a), **linha).mover((0, 0, z * a))
    for x in (-50, 0, 50):
        m += caixa((1.1 * a, .6 * a, 65 * a), **linha).mover((x * a, 0, 0))
    g = np.linspace(0, 2 * np.pi, 33)
    for p, q in zip(g[:-1], g[1:]):
        m += haste((9 * a * np.cos(p), .3 * a, 9 * a * np.sin(p)), (9 * a * np.cos(q), .3 * a, 9 * a * np.sin(q)), .6 * a, 5, **linha)
    return m


def satelite(t):
    m = caixa((.4 * t, .4 * t, .5 * t), cor=(.85, .62, .24), metal=.7, aspereza=.35)
    for s in (-1, 1):
        m += haste((0, 0, 0), (s * .45 * t, 0, 0), .03 * t, cor=(.7, .7, .72), metal=.6)
        m += caixa((.9 * t, .42 * t, .03 * t), cor=(.05, .12, .40), metal=.4, aspereza=.3, proprio=.12).mover((s * .9 * t, 0, 0))
    return m


class Cena(Base):
    def __init__(self, m):
        super().__init__(PASTA)
        self.terra = Corpo(m.terra(4096), ambiente=.01, macio=.08, borda=.25, luz=(1.3, 1.25, 1.2))
        self.terra.rot = orientar(unitario(PERTO + [.1, .2, 0]), 18, 25)      # Europa e África de frente
        self.rot0 = self.terra.rot
        # Forma real do Toutatis, medida por radar: um asteroide rochoso e alongado, parecido com o Apófis.
        base = abrir(m.npm / "nasa-3d-resources/3D Printing/Asteroid 4179 Toutatis/Asteroid 4179 Toutatis.stl")
        r = np.random.default_rng(11)
        _, eixos = np.linalg.eigh(np.cov(base.tri.reshape(-1, 3).T))
        R = eixos[:, ::-1].T                     # o comprimento em X
        if np.linalg.det(R) < 0:
            R[2] *= -1
        base = base.mover(rot=R)
        v = base.tri.reshape(-1, 3)
        base = base.mover(escala=1.75 / (v[:, 0].max() - v[:, 0].min()))
        meio = base.tri.mean(1)
        mancha = np.sin(meio @ [9.0, 13.0, 7.0]) * np.sin(meio @ [-11.0, 6.0, 15.0])
        base.cor[:] = np.clip((.20 + .05 * mancha + r.normal(0, .012, len(meio)))[:, None] * np.array([1.0, .90, .77]), .05, .8)
        base.mat[:, 1:3] = (0, .9)
        import trimesh
        bola = trimesh.creation.icosphere(1)
        tri, cor = [], []
        for i in r.choice(len(base.tri), 900, replace=False):
            v = bola.vertices * r.uniform(.6, 1.25, (len(bola.vertices), 1)) * (.004 + .018 * r.random() ** 4)
            tri.append(v[bola.faces] + meio[i])
            cor.append(np.tile(np.array([1.0, .90, .77]) * r.uniform(.14, .30), (len(bola.faces), 1)))
        self.rocha = base + Malha(np.concatenate(tri), np.concatenate(cor), aspereza=.9)
        self.campo = campo(1.0)
        a = np.radians(np.arange(0, 360, 30))
        self.sats = [np.array([np.cos(x), 0, np.sin(x)]) * GEO for x in a]
        self.sat = satelite(.22)
        r = np.random.default_rng(3)
        d = r.normal(size=(700, 3))
        self.po = d / np.linalg.norm(d, axis=1, keepdims=True) * r.uniform(.8, 3.5, (700, 1))
        self.SUSTO = self.quando(2, "bater")
        self.NAO = self.quando(3, "risco")
        # A linha do horizonte e as colinas da cena do céu.
        x = np.linspace(0, 1, W)
        self.morro = (H * (.70 - .035 * np.sin(5.3 * x + 1) - .018 * np.sin(17 * x) - .007 * np.sin(61 * x + 2))).astype(int)

    # posição do asteroide ao longo do vídeo (parâmetro s do caminho)
    def s(self, t):
        I, D = self.INI, self.DUR
        return float(np.interp(t, [0, I[1], I[2], I[4], I[5], I[6], D], [-4.2, -3.2, -6.5, -2.8, 1.5, -5.2, -4.2]))

    def onde(self, t):
        return caminho(self.s(t))

    def camera(self, i, t):
        u = self.u(i, t)
        e = u * u * (3 - 2 * u)
        j = ORDEM[i]
        a = self.onde(t)
        fora = unitario(a)
        lado = unitario(np.cross([0, 1, 0], fora))
        alto = np.cross(fora, lado)
        if j == 0 or j == 6:          # junto da rocha, com a Terra atrás
            v = e if j == 0 else rampa(t, self.INI[6], self.DUR) - 1
            pos = a + fora * mix(2.6, 1.9, v) + lado * mix(-1.1, -.2, v) + alto * mix(.55, .25, v)
            return pos, a - fora * 1.0 + alto * .34, 1500, float(mix(-9, 4, v))
        if j == 1:                    # de frente, comparando com os campos
            pos = a + fora * mix(1.0, .6, e) + lado * mix(3.2, 2.7, e) + alto * mix(.9, .5, e)
            return pos, a - alto * .28, 1750, float(mix(5, -3, e))
        if j == 2:                    # de longe: Terra, anel dos satélites e o caminho
            pos = mix([4.0, 9.0, 24.0], [12.0, 6.5, 19.0], e)
            return pos, mix([1.0, 0, 2.0], a * .45, e), 1550, float(mix(-6, 6, e))
        if j == 3:                    # o susto: por trás da rocha, olhando a Terra
            z = rampa(t, self.SUSTO - .2, self.SUSTO + .8)
            pos = mix(caminho(-9.0) * 1.35 + [0, 2.5, 0], PERTO * 9 + [4.5, 2.0, 0], z)
            return pos, mix([0, 0, 0], PERTO * .8, z), float(mix(1700, 2300, e)), float(mix(12, -6, e))
        if j == 4:
            pos = mix(PERTO * 13 + np.array([6.0, 5.0, 0]), PERTO * 15 + np.array([-2.0, 8.0, 5.0]), e)
            return pos, PERTO * 2.5, 1500, float(mix(-4, 3, e))
        # céu visto do chão: a câmera quase parada, olhando para cima
        return np.array([0, 0, 0.0]), np.array([mix(-.10, .10, e), .42, 1.0]), 1500, float(mix(-2, 2, e))

    def linha(self, m, s0, s1, cor, forca, curva=caminho, andar=None):
        if forca <= 0 or s1 <= s0:
            return
        p = curva(np.linspace(s0, s1, int(900)))
        longe = np.linalg.norm(m.q[:3] - p, axis=1)
        m.particulas(p, longe * .0011, forca * .75 * np.clip((longe - 1.0) / 2, 0, 1), cor, desfoque=0)
        if andar is not None:
            q = curva(s0 + (s1 - s0) * ((np.arange(9) / 9 + andar * .25) % 1))
            m.particulas(q, np.linalg.norm(m.q[:3] - q, axis=1) * .004, forca * 1.4, cor, desfoque=0)

    def desenhar(self, m, voo, fase, k, n):
        i, t = min(int(k), 6), n / 30
        self.vista(m, i, t, .006 + .09 * tranco(t, 0, .7) + .10 * tranco(t, self.SUSTO, 1.0))
        if i == 5:
            self.ceu(m, t)
        else:
            self.espaco(m, i, t)
        return self.acabar(m, i, t, n, (1, 2, 3, 4, 5, 6), (self.SUSTO,), cor=(.9, .85, .75))

    def espaco(self, m, i, t):
        self.terra.rot = self.rot0 @ girar([0, 1, 0], 4 * np.sin(2 * np.pi * t / self.DUR))
        m.corpo(self.terra, SOL)
        m.atmosfera(self.terra, SOL, [.25, .55, 1.0], .022, .9, .45)
        m.fundo()
        luz = dict(luz=(1.9, 1.75, 1.55), ceu=(.07, .09, .15), chao=(.06, .09, .16))
        a = self.onde(t)
        rot = girar([.2, 1, .35], 28 * t * (1 - rampa(t, self.DUR - 1.5, self.DUR))).T
        if i in (0, 6):
            rot = girar([.2, 1, .35], 28 * (t if i == 0 else t - self.DUR)).T
        tam = .62 if i in (0, 1, 6) else .42
        self.rocha.mover(a, rot, tam).desenhar(m, SOL, **luz)
        if i in (0, 1, 6):
            fora = unitario(a)
            p = a + self.po * .9 + unitario(ANDA) * ((t * .5) % 1.0)
            m.particulas(p, .0035, .35, [.8, .75, .68], foco=2.0, desfoque=.12)
            brilho_tela(m, m.q[:3] + SOL * 100, 420, (1.0, .82, .6), .10)
        if i == 1:
            fora = unitario(a)
            lado = unitario(np.cross([0, 1, 0], fora))
            d = .62 * 1.75                    # comprimento da rocha na tela = 450 m
            c = d * 105 / 450
            R = np.stack([-fora, unitario(np.cross(lado, -fora)), lado], 1)
            for j in range(3):
                v = rampa(t, self.quando(1, "maior") + .25 * j - .1, self.quando(1, "maior") + .25 * j + .25)
                if v > 0:
                    onde = a - np.array([0, .52, 0]) - fora * (j - 1) * c * 1.06
                    self.campo.mover(onde, R, c * v).desenhar(m, SOL, **luz)
        if i >= 2 and i < 5:
            d = np.linalg.norm
            ang = np.linspace(0, 2 * np.pi, 1100)
            anel = np.stack([np.cos(ang), 0 * ang, np.sin(ang)], 1) * GEO
            v = rampa(t, self.quando(4, "satélites") - 1.2, self.quando(4, "satélites"))
            m.particulas(anel, d(m.q[:3] - anel, axis=1) * .0008, .25 + .55 * v, [.45, .75, 1.0], desfoque=0)
            for j, p in enumerate(self.sats):
                self.sat.mover(p, girar([0, 1, 0], -30 * j + 90).T, 1.6).desenhar(m, SOL, **dict(luz, ceu=(.3, .35, .5)))
                if int(t * 3 + j) % 3 == 0:
                    m.particulas(p[None], .06, 1.6 * (.4 + v), [.5, .85, 1.0], desfoque=0)
        if i == 4:
            self.linha(m, -9, 9, [1.0, .78, .35], rampa(t, self.INI[4], self.INI[4] + .8), andar=t)
            m.particulas((PERTO * np.linspace(1.02, MIN - .25, 120)[:, None]), .018,
                         .8 * rampa(t, self.quando(4, "trinta"), self.quando(4, "trinta") + .4), [1.0, 1.0, 1.0], desfoque=0)
        if i == 2:
            v = rampa(t, self.INI[2] + .3, self.SUSTO)
            self.linha(m, 0, v, [1.0, .16, .10], 1.3, curva=batida, andar=t * 1.5)
            q = tranco(t, self.SUSTO, 1.2)
            if t >= self.SUSTO:
                alvo = batida(1.0)
                e1 = unitario(np.cross(alvo, [0, 1, 0]))
                e2 = np.cross(alvo, e1)
                x = np.linspace(0, 2 * np.pi, 300)[:, None]
                for j in range(3):
                    f = ((t - self.SUSTO) * .9 + j / 3) % 1
                    m.particulas(alvo * 1.02 + (e1 * np.cos(x) + e2 * np.sin(x)) * (.08 + .55 * f), .018, 1.6 * (1 - f),
                                 [1.0, .2, .1], desfoque=0)
                brilho_tela(m, alvo * 1.02, 140, (1.0, .15, .05), .8 * q + .25, tampa=False)
        if i == 3:
            sai = 1 - rampa(t, self.NAO - .1, self.NAO + .5)
            self.linha(m, 0, 1, [1.0, .16, .10], sai, curva=batida)
            v = rampa(t, self.NAO - .2, self.NAO + .4)
            self.linha(m, -9, 9, [.25, 1.0, .55], v, andar=t)
            brilho_tela(m, a, 200, (.2, 1.0, .5), .5 * tranco(t, self.NAO, 1.5), tampa=False)
        if i in (0, 6):
            cinema.reflexo(m, m.q[:3] + SOL * 500, .5)

    def ceu(self, m, t):
        """Anoitecer visto do chão: o asteroide é um ponto de luz que cruza o céu."""
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        m.fundo(estrelas=1.5)
        hor = np.exp(-((y - .70) / .13) ** 2)
        m.img += hor * np.array([.30, .13, .09], np.float32) + (y * .09) * np.array([.3, .5, 1.0], np.float32)
        u = self.u(5, t)

        def ponto(v):
            x, z = 150 + 800 * v, 660 + 420 * (v - .55) ** 2 * 2
            d = m.q[3:6] + (x - W / 2) / m.q[12] * m.q[6:9] - (z - H / 2) / m.q[12] * m.q[9:12]
            return m.q[:3] + d * 100

        v = .08 + .84 * u
        rastro = np.array([ponto(v - .30 * j / 90) for j in range(90)])
        m.particulas(rastro, .10 * (1 - np.arange(90) / 110), .5 * (1 - np.arange(90) / 90) ** 2, [.8, .88, 1.0], desfoque=0)
        m.particulas(ponto(v)[None], .42, 4.0, [1.0, .97, .9], desfoque=0)
        brilho_tela(m, ponto(v), 90, (.7, .8, 1.0), .5 + .1 * np.sin(14 * t), tampa=False)
        chao = (np.arange(H)[:, None] >= self.morro[None, :])
        m.img[chao] = np.array([.010, .012, .020], np.float32)
        r = np.random.default_rng(8)
        for _ in range(70):                       # luzes de uma cidade ao longe
            x = int(r.integers(10, W - 10))
            yy = int(self.morro[x] + r.integers(14, 110))
            cv2.circle(m.img, (x, yy), int(r.integers(2, 4)), (1.2, .8, .35), -1, cv2.LINE_AA)
