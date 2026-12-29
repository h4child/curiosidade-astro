"""O telescópio James Webb: o espelho dourado, a abertura no espaço e o olhar para galáxias antigas.

O telescópio, a coifa do foguete e as galáxias são desenhados aqui (ilustrativos). Espelho de 6,5 m com 18 peças e
escudo de cerca de 21 x 14 m, como os reais. 1 unidade = 1 metro; as distâncias até a Terra e as galáxias não estão
em escala.
"""
from pathlib import Path

import numpy as np

import cinema
from cenas import Base, brilho_tela, mix, orbita, rampa, tranco
from malha import Malha, caixa, haste, tubo
from midia import Midia, cena_real, volta
from mundo import Corpo, girar, orientar, suave, unitario

PASTA = Path(__file__).parent
SOL = unitario([.45, .50, .74])
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]
R = .762                                    # raio do hexágono (1,32 m entre lados)
ALVO = unitario([-.22, .14, .96])           # direção da galáxia distante
GAL = ALVO * 620
OURO = np.array([1.0, .70, .24])
PRATA = dict(metal=.7, aspereza=.32)


def hexagono(raio, esp=.09):
    a = np.radians(np.arange(6) * 60)
    f = np.stack([np.cos(a) * raio, np.sin(a) * raio, np.zeros(6)], 1)
    tri, nor = [], []
    for i in range(6):
        p, q = f[i], f[(i + 1) % 6]
        tri.append([(0, 0, .02), p, q])
        nor.append([(0, 0, 1), unitario(p * .09 + [0, 0, 1]), unitario(q * .09 + [0, 0, 1])])
    frente = Malha(np.array(tri), OURO, proprio=.07, metal=.85, aspereza=.26, nor=np.array(nor))
    lado = []
    atras = np.array([0, 0, esp])
    for i in range(6):
        p, q = f[i], f[(i + 1) % 6]
        lado += [[p, p - atras, q - atras], [p, q - atras, q], [-atras, q - atras, p - atras]]
    return frente + Malha(np.array(lado), (.07, .07, .08), metal=.5)


def pecas():
    """Centros das 18 peças: colunas -2 a 2; as das pontas são as asas que dobram."""
    r = []
    for q in range(-2, 3):
        for s in range(-2, 3):
            if abs(q + s) <= 2 and (q or s):
                r.append((q, np.array([1.5 * R * q, np.sqrt(3) * R * (s + q / 2), 0.0]) * 1.012))
    return r


def camada(larg, fundo, y, cor, proprio):
    p = [(-larg, 0, 0), (-larg * .55, 0, fundo * .72), (0, 0, fundo), (larg * .55, 0, fundo * .72), (larg, 0, 0),
         (larg * .55, 0, -fundo * .72), (0, 0, -fundo), (-larg * .55, 0, -fundo * .72)]
    p = np.array(p, float) + [0, y, 0]
    c = np.array([0, y - .06, 0.0])
    tri = [[c, p[i], p[(i + 1) % 8]] for i in range(8)]
    m = Malha(np.array(tri), cor, proprio=proprio, **PRATA)
    for i in range(8):
        m += haste(p[i], p[(i + 1) % 8], .045, 4, cor=(.45, .42, .55), proprio=.12)
    return m


def coifa(lado):
    """Metade da carenagem do foguete."""
    perfil = [(5.4, -8), (5.4, 4), (4.6, 7.5), (2.6, 10.2), (.1, 11.5)]
    m = tubo(perfil, 48, cor=(.30, .31, .34), aspereza=.5, metal=.3)
    meio = m.tri.mean(1)
    fica = meio[:, 0] * lado > 0
    for k in ("tri", "nor", "uv", "cor", "mat"):
        setattr(m, k, getattr(m, k)[fica])
    return m


def galaxia(n, raio, semente, normal, cores=((1.0, .86, .62), (.55, .70, 1.0))):
    r = np.random.default_rng(semente)
    d = r.random(n) ** 1.4
    a = r.integers(0, 2, n) * np.pi + d * 4.6 + r.normal(0, .28, n) * (1.1 - d)
    p = np.stack([np.cos(a) * d, r.normal(0, .035, n) * (1 - d * .6), np.sin(a) * d], 1) * raio
    y = unitario(normal)
    x = unitario(np.cross(y, [.3, .1, .9]))
    p = p @ np.stack([x, y, np.cross(x, y)], 1).T
    cor = mix(cores[0], cores[1], np.clip(d[:, None] * 1.3, 0, 1))
    return p, cor, r.lognormal(0, .5, n)


class Cena(Base):
    def __init__(self, m):
        super().__init__(PASTA)
        f = lambda nome, corte=None: Midia(m.npm, nome, corte)
        ouro = f("webb_ouro", (1750, 150, 1300, 1290))
        self.reais = {
            0: [(f("webb_pilares"), 0, 0, "IMAGEM REAL · TELESCÓPIO WEBB · 2022", (1.0, 1.15), "cheia")],
            1: [(f("webb_campo"), 0, 0, "IMAGEM REAL · TELESCÓPIO WEBB · 2022", (1.0, 1.6))],
            2: [(f("webb_lancamento"), 1.0, 1.6, "VÍDEO REAL · LANÇAMENTO · 25/12/2021", (1.0, 1.08)),
                (f("webb_espelho"), 14.0, 4.0, "ANIMAÇÃO DA NASA · COMO ELE SE ABRIU", (1.0, 1.05))],
            3: [(ouro, 0, 0, "FOTO REAL · O ESPELHO NA NASA · 2016", (1.0, 1.15)),
                (f("webb_peca"), 0, 0, "FOTO REAL · UMA DAS 18 PEÇAS", (1.0, 1.15))],
            4: [(f("webb_solto"), 0.0, 3.0, "VÍDEO REAL · ADEUS AO WEBB · 25/12/2021", (1.0, 1.15))],
            5: [(f("webb_momz14"), 0, 0, "IMAGEM REAL · CAMPO DA GALÁXIA MoM-z14", (1.0, 1.7))],
        }
        self.peca = hexagono(R * .975)
        self.lista = pecas()
        self.coifas = coifa(-1), coifa(1)
        self.gal = galaxia(2600, 55, 2, (.3, .8, .5))
        self.longe = [(unitario(v) * 900, galaxia(600, raio, k + 7, (np.sin(k), 1, np.cos(2 * k))))
                      for k, (v, raio) in enumerate([((-1, .5, -.6), 40), ((.9, -.35, -.5), 30), ((.7, .8, .6), 22),
                                                     ((-.8, -.6, .4), 26), ((.2, .3, -1), 34)])]
        r = np.random.default_rng(4)
        self.vermelha = galaxia(900, 7.0, 31, (.5, .5, -.7), ((1.0, .55, .30), (.95, .18, .10)))
        self.fase_f = r.random(260)
        self.esp = r.normal(0, 1, (260, 3))
        self.terra = Corpo(m.terra(2048), raio=42, ambiente=.008, macio=.07, borda=.25, luz=(1.3, 1.25, 1.2))
        self.terra.rot = orientar(unitario([.2, .1, 1]), -50, -10)
        self.ABRIR = self.quando(2, "abrir")
        self.PECAS = self.quando(3, "dezoito")
        self.GALAXIA = self.quando(5, "galáxia")

    # ------------------------------------------------------------ telescópio
    def dobra(self, i, t):
        """1 = guardado no foguete, 0 = aberto."""
        if i != 2:
            return 0.0
        return 1 - rampa(t, self.ABRIR - .4, self.T[2]["fim"] - .5)

    def telescopio(self, m, i, t, luz):
        f = self.dobra(i, t)
        fw = float(suave(1 - f, .45, 1.0))        # asas, por último
        fb = float(suave(1 - f, .25, .8))         # braços do espelho secundário
        fs = float(suave(1 - f, 0.0, .65))        # escudo
        tudo = None
        for j, (q, c) in enumerate(self.lista):
            peca = self.peca
            if i == 3:
                v = t - (self.PECAS - .5 + j * .09)
                if v > 0:
                    peca = self.peca.mover()
                    peca.mat = self.peca.mat.copy()
                    peca.mat[:6, 0] = .07 + .75 * np.exp(-v * 2.4)
            rot = np.eye(3)
            if abs(q) == 2 and fw < 1:
                g = np.sign(q) * (1 - fw) * 105
                rot = girar([0, 1, 0], g).T
                eixo = np.array([np.sign(q) * 2.25 * R, c[1], -.1])
                c = eixo + rot @ (c - eixo)
            p = peca.mover(c, rot)
            p.cor = peca.cor * (.80 + .26 * ((j * 7) % 18) / 17)
            tudo = p if tudo is None else tudo + p
        sec = np.array([0, 0, .6 + 6.6 * fb])
        for base in ((0, 3.4, -.05), (-2.6, -2.3, -.05), (2.6, -2.3, -.05)):
            tudo += haste(base, sec + unitario(base) * .35, .06, 8, cor=(.12, .12, .13), metal=.6)
        tudo += tubo([(0, 0), (.37, 0), (.37, .16), (0, .2)], 32, cor=OURO, metal=.85, aspereza=.3).mover(
            sec, girar([1, 0, 0], 90).T)
        tudo += tubo([(0, 0), (.42, 0), (.28, 1.0), (0, 1.0)], 24, cor=(.1, .1, .11), metal=.5).mover((0, 0, -.05), girar([1, 0, 0], -90).T)
        tudo += caixa((2.6, 3.2, .7), cor=(.10, .10, .12), metal=.5).mover((0, 0, -.6))
        base = haste((0, -2.6, -.9), (0, -5.4, -.6), .5, 14, cor=(.2, .2, .22), metal=.6)
        base += caixa((2.6, 1.3, 2.6), cor=(.80, .60, .26), metal=.75, aspereza=.4).mover((0, -6.6, 0))
        base += caixa((5.4, .06, 2.0), cor=(.05, .08, .25), metal=.4, aspereza=.3).mover((0, -7.4, -3.4))
        larg, fundo = mix(2.4, 10.6, fs), mix(2.8, 7.0, fs)
        for k in range(5):
            cor = mix([.16, .07, .28], [.30, .29, .38], k / 4)
            base += camada(float(larg) * (1 - .025 * k), float(fundo) * (1 - .025 * k), -5.6 + k * .36 * (.35 + .65 * fs), cor, .04)
        tudo.desenhar(m, SOL, **luz, foco=((0, 0, 0), 5.5))
        base.desenhar(m, SOL, **luz, foco=((0, -5, 0), 9))

    # ------------------------------------------------------------ câmera
    def camera(self, i, t):
        u = self.u(i, t)
        e = u * u * (3 - 2 * u)
        if i == 0:
            return orbita((0, 0, 0), mix(-38, 6, e), float(mix(29, 25, e)), float(mix(7, 3, e))), (0, float(mix(4.6, -1.2, rampa(t, self.T[0]['fim'] - 1.6, self.T[0]['fim']))), 0), 1500, float(mix(-7, 3, e))
        lado = unitario(np.cross(ALVO, [0, 1, 0]))
        alto = np.cross(lado, ALVO)
        if i == 1:
            v = e ** 1.6
            pos = -ALVO * mix(34, -360, v) + lado * mix(13, 45, v) + alto * mix(7, 30, v)
            return pos, GAL, 1500, float(mix(-4, 8, e))
        if i == 2:
            return orbita((0, 0, 0), mix(32, -16, e), float(mix(40, 36, e)), float(mix(13, 6, e))), (0, -1.5, 0), 1450, float(mix(6, -3, e))
        if i == 3:
            return orbita((0, 0, 0), mix(-20, 18, e), float(mix(15, 12.5, e)), float(mix(-1.5, 1.2, e))), (0, -.2, 0), 1550, float(mix(-4, 4, e))
        if i == 4:
            v = rampa(t, self.INI[4], self.INI[4] + 3.8)
            return orbita((0, 0, 0), mix(-25, -48, v), float(mix(30, 92, v)), float(mix(6, 20, v))), mix((0, -2, 0), (8, 0, -34), v), 1500, float(mix(0, -5, e))
        if i == 5:
            v = rampa(t, self.INI[5], self.GALAXIA + .5)
            pos = ALVO * mix(20, 520, v) + lado * mix(8, -6, v) + alto * mix(5, 9, v)
            return pos, GAL, float(mix(1500, 2400, rampa(t, self.GALAXIA, self.T[5]["fim"]))), float(mix(10, -6, e))
        v = rampa(t, self.INI[6], self.DUR)
        return orbita((0, 0, 0), mix(-75, -38, v), float(mix(36, 29, v)), float(mix(12, 7, v))), (0, float(mix(-1.5, 4.6, v)), 0), 1500, float(mix(5, -7, v))

    def estrelas_de(self, m, centro, g, brilho, esc=1.0, giro=0.0):
        p, cor, tam = g
        if giro:
            p = p @ girar([.3, .8, .5], giro).T
        d = np.linalg.norm(m.q[:3] - centro)
        m.particulas(centro + p * esc, d * .00095 * tam, brilho, cor, desfoque=0)

    def desenhar(self, m, voo, fase, k, n):
        q = self._cena(m, voo, fase, k, n)
        return volta(q, self, self.reais[0], n / 30) if int(k) >= 6 else q

    def _cena(self, m, voo, fase, k, n):
        i, t = min(int(k), 6), n / 30
        if i in self.reais:
            return cena_real(self, self.reais[i], i, t)
        self.vista(m, i, t, .003 + .03 * tranco(t, 0, .7) + .04 * tranco(t, self.ABRIR, 1.2) + .03 * tranco(t, self.GALAXIA, 1.0))
        if i == 4:
            onde = np.array([45.0, 4.0, -620.0])
            self.terra.centro = onde
            m.corpo(self.terra, SOL)
            m.atmosfera(self.terra, SOL, [.25, .55, 1.0], .025, .9, .5)
        m.fundo()
        for c, g in self.longe:
            self.estrelas_de(m, c, g, .55)
        if i in (1, 5):
            self.estrelas_de(m, GAL, self.gal, .75 if i == 1 else .75 * (1 - rampa(t, self.GALAXIA - .5, self.GALAXIA + .2)), giro=3 * t)
            if i == 1:
                brilho_tela(m, GAL, 110, (1.0, .8, .55), .55, tampa=False)
        if i == 5:
            v = rampa(t, self.GALAXIA - .5, self.GALAXIA + .2)
            self.estrelas_de(m, GAL, self.vermelha, 1.3 * v, giro=4 * t)
            brilho_tela(m, GAL, 130, (1.0, .25, .10), .7 * v, tampa=False)
            a = np.linspace(0, 2 * np.pi, 500)[:, None]
            raio = 11 + 14 * (1 - rampa(t, self.GALAXIA, self.GALAXIA + .6))
            anel = GAL + (m.q[6:9] * np.cos(a) + m.q[9:12] * np.sin(a)) * raio
            m.particulas(anel, np.linalg.norm(m.q[:3] - GAL) * .0011, 1.2 * v, [1.0, .82, .3], desfoque=0)
        luz = dict(luz=(1.9, 1.75, 1.55), ceu=(.10, .18, .45), chao=(.55, .30, .15))
        if not (i == 5 and t > self.INI[5] + 1.0):
            self.telescopio(m, i, t, luz)
        if i == 2:
            q = rampa(t, self.INI[2] + .1, self.ABRIR + .4)
            for c, s in zip(self.coifas, (-1, 1)):
                if q < .98:
                    c.mover((s * 34 * q * q, -3 * q, 6 * q), girar([0, 0, 1], -s * 55 * q).T).desenhar(m, SOL, **luz)
        if i == 1:
            self.luz_antiga(m, t)
        if i == 4:
            liga = rampa(t, self.INI[4] + .7, self.INI[4] + 1.6)
            a, b = np.array([6.0, -3, -12]), onde * .9
            u = np.linspace(0, 1, 150)[:, None]
            p = a + (b - a) * u
            d = np.linalg.norm(m.q[:3] - p, axis=1)
            m.particulas(p, d * .0016, liga * (.5 + .8 * np.exp(-((u[:, 0] - (t * .6) % 1) / .05) ** 2)), [1.0, .82, .35], desfoque=0)
        if i in (0, 3, 6):
            brilho_tela(m, (0, 0, .2), 330, (1.0, .66, .2), .10, tampa=False)
        cinema.reflexo(m, m.q[:3] + SOL * 5000, .55)
        return self.acabar(m, i, t, n, (1, 2, 3, 4, 5, 6), (self.ABRIR,), expo=1.05, limiar=.75, cor=(1.0, .85, .6))

    def luz_antiga(self, m, t):
        """Pacotes de luz saindo da galáxia até o espelho."""
        v = (self.fase_f + t * .22) % 1
        p = GAL * (1 - v)[:, None] + self.esp * (1 + 9 * (1 - v))[:, None]
        for j in range(9):
            w = np.clip(v - j * .0035, 0, 1)
            q = GAL * (1 - w)[:, None] + self.esp * (1 + 9 * (1 - w))[:, None]
            d = np.linalg.norm(m.q[:3] - q, axis=1)
            m.particulas(q, np.minimum(d * .0022, .5) * (1 - j / 11), 1.1 * (1 - j / 9) * np.clip((d - 4) / 20, 0, 1),
                         mix([1.0, .95, .8], [1.0, .6, .25], j / 8), desfoque=0)
