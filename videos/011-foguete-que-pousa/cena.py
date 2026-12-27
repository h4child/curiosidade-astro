"""Um foguete que desce do espaço, atravessa as nuvens, pousa numa balsa no mar e sobe de novo.

Unidade: 10 metros. São dois lugares, espaço e mar; a passagem de um para o outro fica escondida dentro das nuvens.
"""
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

from malha import Malha, abrir, caixa, haste, placa, tubo
from mar import mar
from mundo import Corpo, girar, suave, unitario

SOL_E = unitario([0.75, 0.45, 0.55])
SOL_M = unitario([-0.55, 0.075, -0.83])
DESCE, SOBE = 4.42, 5.62     # instantes, no relógio das cenas, em que a câmera está dentro da nuvem
ALT, R = 4.12, 0.183
VOO = [
    (0.0, (-1.2, -1.9, 7.6), (0.05, -0.75, 0.0)),
    (0.95, (2.6, 0.0, 7.4), (0.0, -0.5, 0.0)),
    (1.5, (7.5, 4.2, 9.5), (3.6, 1.2, -5.5)),
    (1.95, (4.0, 3.0, 11.5), (1.0, 0.8, -1.0)),
    (2.35, (-4.5, 2.4, 11.0), (0.2, 1.8, 0.0)),
    (2.95, (-3.2, -0.6, 8.8), (0.0, 0.3, 0.0)),
    (3.5, (3.2, -1.4, 9.8), (0.6, 0.0, 0.0)),
    (3.95, (2.4, 2.6, 8.0), (0.0, -0.6, 0.0)),
    (4.42, (0.6, 5.4, 5.2), (0.0, -1.5, 0.0)),
    (5.0, (0.0, 4.0, 8.0), (0.0, 0.0, 0.0)),
    (5.62, (-3.4, 1.6, 8.6), (0.0, -0.6, 0.0)),
    (6.4, (-2.8, -0.9, 8.2), (0.0, -0.6, 0.0)),
]
# No mar: posição e alvo da câmera.
VOO_M = [
    (4.42, (3.2, 15.0, 9.5), (0.0, 12.0, 0.0)),
    (4.60, (4.4, 3.0, 9.0), (0.0, 6.0, 0.0)),
    (4.80, (4.6, 2.1, 7.6), (0.0, 2.1, 0.0)),
    (5.02, (1.8, 2.5, 8.6), (0.0, 1.9, 0.0)),
    (5.20, (-1.8, 2.4, 8.8), (0.0, 2.3, 0.0)),
    (5.42, (-4.2, 2.8, 9.4), (0.0, 6.5, 0.0)),
    (5.62, (-3.4, 15.5, 9.8), (0.0, 14.0, 0.0)),
]


def foguete():
    """Primeiro estágio, com a base em y=0. Medidas parecidas com as do Falcon 9, sem marcas."""
    r = np.random.default_rng(3)
    corpo = tubo([(R, .18), (R, .9), (R, 1.5), (R, 2.1), (R, 2.7), (R, 3.2), (R, 3.55)], 64, cor=(.86, .86, .85), aspereza=.42)
    # Fuligem: mais escura perto dos motores, com faixas.
    y = corpo.tri[..., 1].mean(1)
    a = np.arctan2(corpo.tri[..., 0].mean(1), corpo.tri[..., 2].mean(1))
    f = np.clip(1.12 - 0.75 * np.exp(-y / 0.8) - 0.16 * (np.sin(a * 5 + 1) * np.sin(a * 11) > .1) * np.exp(-y / 2.5), .2, 1)
    corpo.cor *= f[:, None]
    m = corpo + tubo([(R, 3.55), (R * 1.01, 3.56), (R * 1.01, ALT - .02), (R * .9, ALT), (R * .86, ALT - .25), (0, ALT - .3)], 64,
                     cor=(.055, .055, .06), aspereza=.35)
    m += tubo([(R * 1.02, 0.02), (R * 1.03, .19), (R, .2)], 64, cor=(.10, .10, .11), aspereza=.6)
    m += tubo([(0, .03), (R * 1.0, .03)], 48, cor=(.08, .08, .08), aspereza=.7)
    bico = [(.035, -.10), (.030, -.07), (.020, -.02), (.014, .04)]
    for k in range(9):
        p = (0, 0, 0) if k == 8 else (np.cos(k * np.pi / 4) * .115, 0, np.sin(k * np.pi / 4) * .115)
        m += tubo(bico, 20, cor=(.42, .36, .32), metal=.8, aspereza=.4).mover(p)
    for x in (0.35, 1.05, 1.75, 2.45, 3.15):    # emendas dos tanques
        m += tubo([(R * 1.004, x), (R * 1.004, x + .012)], 64, cor=(.5, .5, .5), aspereza=.5)
    m += haste((R * 1.02, .3, 0), (R * 1.02, 3.6, 0), .012, 8, cor=(.75, .75, .75))
    # Grades de direção no topo.
    for k in range(4):
        g = caixa((.02, .20, .012), cor=(.3, .29, .28), metal=.7)
        for i in range(5):
            g += caixa((.012, .20, .03), cor=(.3, .29, .28), metal=.7).mover((-.08 + i * .04, 0, 0))
            g += caixa((.17, .010, .03), cor=(.3, .29, .28), metal=.7).mover((0, -.09 + i * .045, 0))
        g = g.mover(rot=girar([1, 0, 0], 90)).mover((0, 3.78, R + .10))
        m += g.mover(rot=girar([0, 1, 0], 45 + 90 * k))
    return m


def perna(abre):
    """Uma perna; abre vai de 0 (fechada, junto do corpo) a 1 (aberta, tocando o chão)."""
    a = np.radians(4 + 116 * abre)
    base = np.array([0, .30, R * 1.05])
    ponta = base + 1.02 * np.array([0, np.cos(a), np.sin(a)])
    p = haste(base, ponta, .035, 10, cor=(.09, .09, .1), aspereza=.4)
    meio = base + (ponta - base) * .82
    p += haste((0, .98, R), meio, .016, 8, cor=(.6, .6, .62), metal=.6)
    p += tubo([(0, 0), (.075, 0), (.06, .03), (0, .03)], 16, cor=(.12, .12, .13)).mover(ponta - np.array([0, .015, 0]))
    return p


def predio():
    """Prédio de 14 andares, com a mesma altura do foguete."""
    r = np.random.default_rng(8)
    m = caixa((1.25, ALT, 1.0), cor=(.10, .13, .20), aspereza=.3).mover((0, ALT / 2, 0))
    m += caixa((1.33, .06, 1.08), cor=(.3, .34, .42)).mover((0, ALT, 0))
    h = ALT / 14
    for a in range(14):
        m += caixa((1.30, .025, 1.05), cor=(.32, .36, .45)).mover((0, a * h, 0))
        for lado in range(4):
            larg, prof = (1.25, 1.0) if lado % 2 == 0 else (1.0, 1.25)
            for i in range(5):
                luz = r.random() < .72
                j = placa(larg / 7, h * .55, .012, .008, 2, cor=(1.0, .78, .42) if luz else (.07, .10, .16),
                          proprio=1.5 if luz else .1, aspereza=.2)
                m += j.mover(((i - 2) * larg / 5.4, h * (a + .52), prof / 2 + .004)).mover(rot=girar([0, 1, 0], 90 * lado))
    return m


def balsa():
    m = caixa((9.0, .5, 5.2), cor=(.15, .15, .16), aspereza=.7).mover((0, .1, 0))
    m += caixa((9.05, .05, 5.25), cor=(.5, .5, .5), aspereza=.6).mover((0, .30, 0))
    d = 1024
    x = np.full((d, d, 3), 52, np.uint8)
    n = np.random.default_rng(1).normal(0, 1, (64, 64)).astype(np.float32)
    x = np.clip(x + cv2.resize(n, (d, d), interpolation=cv2.INTER_CUBIC)[..., None] * 6, 0, 255).astype(np.uint8)
    for r, e, c in ((430, 22, (235, 235, 230)), (300, 10, (235, 190, 40)), (60, 14, (235, 190, 40))):
        cv2.circle(x, (d // 2, d // 2), r, c, e, cv2.LINE_AA)
    y = .338
    c = np.array([(-2.55, y, 2.55), (2.55, y, 2.55), (2.55, y, -2.55), (-2.55, y, -2.55)])
    u = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])
    m += Malha(c[[[0, 1, 2], [0, 2, 3]]], (1, 1, 1), aspereza=.75, uv=u[[[0, 1, 2], [0, 2, 3]]], tex=x)
    for sx in (-1, 1):
        m += caixa((.7, .55, 3.6), cor=(.30, .31, .33)).mover((sx * 4.0, .6, 0))
        for z in (-2.3, 2.3):
            m += haste((sx * 3.3, .3, z), (sx * 3.3, .62, z), .02, 8, cor=(.6, .6, .6))
            m += tubo([(0, 0), (.04, .03), (0, .07)], 10, cor=(1, .25, .1), proprio=7).mover((sx * 3.3, .62, z))
    return m


class Cena:
    def __init__(self, m):
        self.terra = Corpo(m.terra(4096), raio=60, centro=(0, -72, -26), ambiente=0.004, macio=0.06, borda=0.15, luz=(1.25, 1.22, 1.15))
        self.foguete, self.predio, self.balsa = foguete(), predio(), balsa()
        self.topo = (tubo([(R * .85, ALT - .1), (R, ALT), (R, ALT + 1.1), (.26, ALT + 1.25), (.26, ALT + 2.0), (.20, ALT + 2.35),
                           (.09, ALT + 2.56), (0, ALT + 2.6)], 64, cor=(.88, .88, .87), aspereza=.4)
                     + tubo([(.16, ALT - .38), (.11, ALT - .2), (.05, ALT - .02)], 32, cor=(.4, .35, .32), metal=.8, aspereza=.4))
        s = m.npm / "nasa-3d-resources/3D Models/Saturn V/Saturn V.glb"
        v = abrir(s)
        azul = (v.cor[:, 2] > v.cor[:, 0] + .3)
        v.cor[azul] = (.8, .8, .8)
        self.saturno5 = v.mover(escala=11.06)
        r = np.random.default_rng(4)
        n = 5200
        self.s, self.a, self.j = r.random(n), r.uniform(0, 6.283, n), np.sqrt(r.random(n))
        self.va = r.integers(9, 17, n)
        n = 3800
        self.fs, self.fa, self.fj, self.fv = r.random(n), r.uniform(0, 6.283, n), r.random(n), r.integers(5, 10, n)
        self.nuvem = m.fino

    def chama(self, m, base, forca, fase, comp=2.6, cor=(1.0, .52, .20)):
        """Fogo do motor, saindo de base para baixo."""
        if forca <= 0:
            return
        s = (self.s + fase * self.va * 8) % 1
        r = .03 + .10 * np.sqrt(s) * (1 + .3 * np.sin(s * 40)) + .16 * s ** 2
        p = np.stack([np.cos(self.a) * self.j * r, -.10 - s * comp * forca, np.sin(self.a) * self.j * r], 1) + base
        q = np.clip(1 - s, 0, 1) ** 1.4
        c = np.stack([np.full(len(s), cor[0]), cor[1] + .35 * q ** 3, cor[2] + .6 * q ** 5], 1)
        m.particulas(p, .05 + .06 * s, .16 * q * forca, c, desfoque=0)
        m.particulas(np.array([base + [0, -.12 - .22 * i, 0] for i in range(6)]), .11, .9 * forca * .75 ** np.arange(6), [1, .8, .55], desfoque=0)

    def fumaca(self, m, forca, fase, altura):
        """Vapor que se espalha pela balsa e pelo mar em volta do pouso."""
        if forca <= 0.01:
            return
        s = (self.fs + fase * self.fv * 2.0) % 1
        r = .3 + s * (3.2 + 2.2 * self.fj)
        p = np.stack([np.cos(self.fa) * r, .42 + .75 * s * self.fj + .12 * np.sin(self.fa * 7 + s * 9), np.sin(self.fa) * r], 1)
        luz = np.exp(-r * .8)[:, None] * np.array([1.0, .50, .18]) * 1.3 + np.array([.26, .20, .22])
        m.particulas(p, .13 + .42 * s, .10 * forca * np.sin(np.pi * s) ** .7, luz, desfoque=0)

    def desenhar(self, m, voo, fase, k, n):
        nuvem = max(np.exp(-((k - c) / .036) ** 2) for c in (DESCE, SOBE))
        if DESCE < k < SOBE:
            self.no_mar(m, fase, k)
        else:
            self.no_espaco(m, voo, fase, k)
        if nuvem > .003:
            # Dentro da nuvem: a tela fica branca, com manchas que correm.
            y = int(n * 47) % 1024
            t = np.roll(self.nuvem, y, 0)[:480, :270]
            t = cv2.resize(cv2.GaussianBlur(t, (0, 0), 9), (1080, 1920), interpolation=cv2.INTER_CUBIC)
            w = np.clip(nuvem * (1.25 + 1.6 * t * (1 - nuvem)), 0, 1)[..., None]
            m.img[:] = m.img * (1 - w) + w * np.array([.60, .56, .58], np.float32) * (1 + .5 * t[..., None])
        return m.terminar(n, 1.05, 1.1, .75)

    def no_espaco(self, m, voo, fase, k):
        m.comecar(voo[:3], voo[3:])
        self.terra.rot = girar([0.25, 1, 0.1], 8 * np.sin(2 * np.pi * fase) - 40) @ girar([1, 0, 0], 62)
        m.corpo(self.terra, SOL_E)
        m.suavizar_bordas()
        m.atmosfera(self.terra, SOL_E, [0.25, 0.55, 1.0], 0.012, 0.9, 0.5)
        m.fundo()
        amb = dict(luz=(1.75, 1.7, 1.6), ceu=(.03, .035, .05), chao=(.10, .17, .28))
        # O foguete balança de leve e fica de pé, com o motor para baixo.
        g = girar([0, 0, 1], 5 * np.sin(2 * np.pi * fase * 2) + 5)
        eixo = np.array([0, -ALT / 2, 0])
        if 0.9 < k < 2.05:
            # Saturno V, um foguete do tempo em que tudo era jogado fora: tomba e cai em direção à Terra.
            q = suave(k, 1.35, 2.05)
            pos = np.array([3.8, 1.8 - 26 * q ** 2, -5.5 - 8 * q])
            self.saturno5.mover(pos, girar([.3, .1, 1], 22 + 150 * q)).desenhar(m, SOL_E, **amb)
        perto = self.foguete + sum((perna(0).mover(rot=girar([0, 1, 0], 90 * i)) for i in range(1, 4)), perna(0))
        perto.mover(eixo).mover(rot=g).desenhar(m, SOL_E, **amb)
        if 1.9 < k < 3.0:
            # A parte de cima se solta e segue viagem.
            q = suave(k, 2.42, 3.0)
            self.topo.mover(eixo).mover(rot=g).mover((0.2 * q, 12 * q ** 1.6 + .06 * suave(k, 2.35, 2.45), -2 * q)).desenhar(m, SOL_E, **amb)
            self.chama(m, np.array([-.2 + .2 * q, ALT / 2 - .3 + 12 * q ** 1.6, -2 * q]), float(suave(k, 2.5, 2.6)), fase, 1.4, (.5, .6, 1.0))
        q = suave(k, 3.0, 3.3) * (1 - suave(k, 3.8, 3.95))
        if q > 0:
            self.predio.mover((1.75, -ALT / 2 - 9 * (1 - q) ** 2, -.2), girar([0, 1, 0], 24)).desenhar(m, SOL_E, **amb)
        # Na abertura e no fim, o motor freia a descida.
        freio = float(1 - suave(k, .75, 1.0) + suave(k, 5.95, 6.1) + suave(k, 4.20, 4.23) * (k < 5))
        self.chama(m, (np.array([0, -ALT / 2, 0]) @ g.T), min(1.0, freio), fase, 2.4)
        # Jatinhos de gás que viram o foguete.
        if 2.6 < k < 3.0:
            t = (self.s[:500] * 1.0 + fase * 40) % 1
            for lado in (-1, 1):
                p = np.stack([lado * (R + t * .9), ALT / 2 - .35 + (self.j[:500] - .5) * t * .5, np.cos(self.a[:500]) * t * .22], 1) @ g
                m.particulas(p, .02 + .05 * t, .05 * (1 - t) * (.5 + .5 * np.sin(fase * 2 * np.pi * 14 + lado)), [.8, .9, 1.0], desfoque=0)

    def no_mar(self, m, fase, k):
        t = [v[0] for v in VOO_M]
        c = PchipInterpolator(t, np.array([np.r_[v[1], v[2]] for v in VOO_M]))(k)
        # Altura do foguete: desce, pousa na palavra "chão" e sobe na palavra "voa".
        h = float(PchipInterpolator([4.40, 4.55, 4.70, 4.82, 4.92, 5.0, 5.13, 5.25, 5.40, 5.52, 5.64],
                                    [17.5, 9.5, 4.0, 1.25, .12, 0, 0, .8, 4.5, 9.5, 18.0])(k))
        tremor = .012 * np.exp(-abs(h) * .3)
        c[:3] += tremor * np.array([np.sin(fase * 2 * np.pi * 330), np.sin(fase * 2 * np.pi * 410), 0])
        m.comecar(c[:3], c[3:])
        mar(m.q, fase, SOL_M, m.fino, 420.0, m.img, m.prof)
        balanco = girar([0, 0, 1], .5 * np.sin(2 * np.pi * fase * 5))
        fogo = float(suave(k, 4.44, 4.52) * (1 - suave(k, 4.915, 4.935)) + suave(k, 5.08, 5.13))
        cima = dict(ceu=(.24, .23, .32), chao=(.14 + .5 * fogo * np.exp(-h), .06 + .22 * fogo * np.exp(-h), .05), luz=(2.3, 1.25, .62))
        self.balsa.mover(rot=balanco).desenhar(m, SOL_M, **cima)
        # As pernas abrem na palavra "pernas" e fecham depois da subida.
        ab = float(suave(k, 4.66, 4.80) * (1 - suave(k, 5.36, 5.55)))
        f = self.foguete + sum((perna(ab).mover(rot=girar([0, 1, 0], 45 + 90 * i)) for i in range(1, 4)), perna(ab).mover(rot=girar([0, 1, 0], 45)))
        base = np.array([0, .58 + h, 0])
        cima["chao"] = (.10 + 1.0 * fogo, .07 + .42 * fogo, .06 + .12 * fogo)
        f.mover(base).desenhar(m, SOL_M, **cima)
        comp = min(3.0, max(.25, h + .15) + .3)
        self.chama(m, base, fogo, fase, comp)
        self.fumaca(m, float(fogo * np.exp(-max(0, h - .5) * .45) + .45 * suave(k, 4.9, 4.94) * (1 - suave(k, 4.94, 5.12))), fase, h)
