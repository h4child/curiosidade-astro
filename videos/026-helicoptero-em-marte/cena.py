"""O helicóptero Ingenuity em Marte: decolagem, voos e o último pouso.

O helicóptero, o chão e o céu são desenhados aqui (ilustrativos), nas medidas reais: rotores de 1,2 m, corpo de
cerca de 19 cm. O jipe ao longe é o modelo 3D do Perseverance, da NASA. 1 unidade = 1 metro.
"""
import importlib.util
from pathlib import Path

import numpy as np

import cinema
from cenas import Base, brilho_tela, mix, orbita, rampa, tranco
from malha import Malha, abrir, caixa, haste, manta
from midia import Midia, cena_real, volta
from mundo import girar, suave, unitario

PASTA = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("cena022", PASTA.parent / "022-sete-minutos-de-terror/cena.py")
c22 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c22)

SOL = unitario([-.55, .55, .62])
SOL_TARDE = unitario([.45, .16, -.88])
NEBLINA = np.array([.50, .31, .18])
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]
CARBONO = dict(cor=(.09, .09, .10), metal=.3, aspereza=.45)


def pa(raio=.6):
    """Uma pá do rotor, ao longo de +X, afinando na ponta, com um pouco de torção."""
    r = np.linspace(.05, 1, 14) * raio
    larg = .085 * raio / .6 * np.sin(np.linspace(.35, np.pi - .12, 14)) ** .6
    inc = np.linspace(.16, .05, 14)
    a = np.stack([r, inc * larg / 2, larg / 2], 1)
    b = np.stack([r, -inc * larg / 2, -larg / 2], 1)
    tri = []
    for i in range(13):
        tri += [[a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]]]
    return Malha(np.array(tri), **CARBONO)


def corpo_heli():
    """Caixa dourada, quatro pernas, mastro e painel solar. O pé das pernas fica em y=0."""
    m = manta((.19, .15, .17), 2, 5, .45, cor=(.92, .66, .24), metal=.75, aspereza=.38).mover((0, .24, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            m += haste((sx * .08, .2, sz * .07), (sx * .34, .012, sz * .30), .009, 6, **CARBONO)
            m += haste((sx * .34, .012, sz * .30), (sx * .37, .012, sz * .33), .016, 6, **CARBONO)
    m += haste((0, .3, 0), (0, .66, 0), .016, 10, cor=(.75, .76, .80), metal=.8, aspereza=.3)
    m += caixa((.42, .012, .16), cor=(.05, .08, .22), metal=.5, aspereza=.25).mover((0, .665, 0))
    for x in np.linspace(-.2, .2, 9):
        m += caixa((.004, .014, .16), cor=(.5, .55, .7), metal=.6).mover((x, .666, 0))
    m += haste((.07, .665, .05), (.07, .80, .05), .004, 5, cor=(.8, .8, .8))
    return m


class Cena(Base):
    def __init__(self, m):
        super().__init__(PASTA)
        f = lambda nome, corte=None: Midia(m.npm, nome, corte)
        self.reais = {
            0: [(f("ing_chao", (95, 0, 545, 968)), 0, 0, "FOTO REAL · EM MARTE · 2021", (1.0, 1.15), "cheia")],
            1: [(f("marte_jezero", (1650, 0, 1150, 640)), 0, 0, "FOTO REAL · MARTE · 2021", (1.0, 1.25))],
            2: [(f("ing_bancada"), 0, 0, "FOTO REAL · O HELICÓPTERO NA NASA", (1.0, 1.2))],
            3: [(f("ing_voo", (340, 295, 600, 420)), 6.5, 1.0, "VÍDEO REAL · 19/04/2021", (1.0, 1.08))],
            4: [(f("ing_3", (0, 230, 720, 420)), 4.0, 2.0, "VÍDEO REAL · 3º VOO · 25/04/2021", (1.0, 1.1)),
                (f("ing_recorde"), 4.0, 1.5, "CÂMERA DO HELICÓPTERO · 08/04/2022", (1.05, 1.15))],
            5: [(f("ing_quebrada", (1400, 900, 2500, 2000)), 0, 0, "FOTO REAL · HÉLICE QUEBRADA · 2024", (1.0, 1.2))],
        }
        self.chao = c22.Terreno(m)
        self.corpo = corpo_heli()
        um = pa()
        self.par = um + um.mover(rot=girar([0, 1, 0], 180).T)
        self.um = um
        jipe = abrir(m.npm / "nasa-3d-resources/3D Models/Mars 2020 Perseverance Rover/Mars 2020 Perseverance Rover.glb",
                     metal=.2, aspereza=.55).mover(escala=3.0)
        self.jipe = jipe.mover((0, -jipe.tri[..., 1].min(), 0))
        r = np.random.default_rng(5)
        n = 380
        self.pa_, self.pv, self.pf = r.uniform(0, 6.283, n), r.random(n), r.random(n)
        self.ar = r.random((5000, 3))
        self.GIRA = self.quando(3, "hélices")
        self.VOOU = self.quando(3, "voou")
        self.QUEBRA = self.quando(5, "quebrou")

    # ------------------------------------------------------------ voo do helicóptero
    def heli(self, i, t):
        """(posição dos pés, rotação do corpo, quanto os rotores giram de 0 a 1)."""
        u = self.u(i, t)
        x, y, z, inc, gira = 0.0, 1.5, 0.0, 0.0, 1.0
        if i in (0, 1, 6):
            y = 1.5 + .06 * np.sin(2.4 * t) - .06 * np.sin(2.4 * self.DUR) * (i == 6) * u
            inc = 4 * np.sin(1.7 * t) * (1 - rampa(t, self.DUR - 1, self.DUR))
        elif i == 2:
            y, gira = 0.0, 0.0
        elif i == 3:
            y = 3.0 * rampa(t, self.VOOU - .15, self.INI[4])
            gira = rampa(t, self.GIRA - .3, self.VOOU - .2)
        elif i == 4:
            x, z, y = -14 + 30 * u, -6 * np.sin(2.6 * u), 4.0 + .8 * np.sin(3 * u)
            inc = -12.0
        elif i == 5:
            y = float(np.interp(t, [self.INI[5], self.QUEBRA - .15, self.QUEBRA], [2.2, .35, 0.0]))
            bate = rampa(t, self.QUEBRA, self.QUEBRA + .35)
            inc = 9 * bate
            gira = 1 - rampa(t, self.QUEBRA, self.QUEBRA + .2)
        rot = girar([0, 0, 1], inc).T @ girar([0, 1, 0], 25).T
        return np.array([x, y, z], float), rot, float(gira)

    def camera(self, i, t):
        u = self.u(i, t)
        e = u * u * (3 - 2 * u)
        p = self.heli(i, t)[0]
        meio = p + [0, .42, 0]
        if i == 0:
            return orbita(meio, mix(-55, -15, e), float(mix(3.6, 2.9, e)), float(mix(-.55, -.2, e))), meio + [0, .48 * (1 - e * e), 0], 1600, float(mix(-9, 3, e))
        if i == 1:
            return orbita(meio, mix(20, 75, e), float(mix(2.3, 3.4, e)), float(mix(.5, .2, e))), meio, 1650, float(mix(6, -4, e))
        if i == 2:
            return orbita(meio, mix(-70, 10, e), float(mix(2.0, 1.55, e)), float(mix(.7, .25, e))), meio - [0, .08, 0], 1500, float(mix(-5, 2, e))
        if i == 3:
            v = rampa(t, self.VOOU - .2, self.INI[4])
            pos = mix([2.2, .28, 3.0], [2.7, .5, 3.8], v)
            return pos, mix([0, .45, 0], meio, v), float(mix(1750, 1500, e)), float(mix(4, -7, v))
        if i == 4:
            pos = p + mix([-3.5, 1.9, 4.5], [1.0, 2.6, 4.2], e)
            return pos, p + [.3, .25, 0], 1350, float(mix(-12, 8, e))
        if i == 5:
            v = rampa(t, self.QUEBRA, self.T[5]["fim"])
            return orbita([0, .45, 0], mix(-30, 24, e), float(mix(2.6, 4.4, v)), float(mix(.35, 1.0, v))), np.array([0, .42, 0]), 1650, float(mix(3, -2, e))
        v = rampa(t, self.INI[6], self.DUR)     # volta ao enquadramento do começo
        ini = self.camera(0, 0.0)
        fim = orbita(meio, mix(-100, -55, v), float(mix(5.0, 3.6, v)), float(mix(.9, -.55, v)))
        return fim, mix(meio, ini[1], v), 1600, float(mix(6, -9, v))

    def desenhar(self, m, voo, fase, k, n):
        q = self._cena(m, voo, fase, k, n)
        return volta(q, self, self.reais[0], n / 30) if int(k) >= 6 else q

    def _cena(self, m, voo, fase, k, n):
        i, t = min(int(k), 6), n / 30
        if i in self.reais:
            return cena_real(self, self.reais[i], i, t)
        treme = .004 + .05 * tranco(t, 0, .7) + .06 * tranco(t, self.VOOU, .9) + .25 * tranco(t, self.QUEBRA, .8)
        self.vista(m, i, t, treme)
        p, rot, gira = self.heli(i, t)
        tarde = 1.0 if i == 5 else 0.0
        sol = SOL_TARDE if tarde else SOL
        c22.cena018.ceu_de_marte(m, sol, tarde, t / self.DUR)
        if tarde:
            luz = dict(luz=(1.5, 1.15, 1.0), ceu=(.20, .17, .22), chao=(.14, .08, .06))
        else:
            luz = dict(luz=(2.15, 1.75, 1.40), ceu=(.34, .23, .16), chao=(.24, .12, .06))
        self.chao.base.desenhar(m, sol, ss=2, foco=((0, 0, 0), 40), **luz)
        self.chao.pedras.desenhar(m, sol, ss=2, foco=((0, 0, 0), 25), **luz)
        cinema.chao(m, sol, NEBLINA * (.45 if tarde else 1), 900.0, 2.0)
        self.jipe.mover((-22, 0, -34), girar([0, 1, 0], 120).T).desenhar(m, sol, **luz)
        heli = self.corpo.mover(p, rot)
        ang = [t * 900 % 360 if gira >= 1 else 700 * gira * gira * (t - self.GIRA + .3), ]
        a0 = ang[0]
        quebrado = i == 5 and t >= self.QUEBRA
        if quebrado:
            # Sobram uma pá em cada rotor, mais curtas; os pedaços voam e ficam na areia.
            for y, a in ((.47, 20), (.58, 110)):
                heli += self.um.mover((0, y, 0), girar([0, 1, 0], a).T, (.55, 1, 1)).mover(rot=rot).mover(p)
        else:
            for y, a, s in ((.47, a0, 1), (.58, -a0 + 70, -1)):
                heli += self.par.mover((0, y, 0), girar([0, 1, 0], a).T).mover(rot=rot).mover(p)
        cinema.sombra_no_chao(m, heli, sol, .65, 3.0)
        heli.desenhar(m, sol, **dict(luz, ceu=tuple(np.array(luz["ceu"]) * 1.5)))
        if quebrado:
            self.pedacos(m, t, sol, luz)
        if gira > .25 and not quebrado:          # borrão dos rotores girando
            r = np.random.default_rng(n)
            for y, a in ((.47, a0), (.58, -a0 + 70)):
                q = 900
                ang_ = np.radians(a + 180 * r.integers(0, 2, q)) - r.random(q) ** 1.5 * 1.6
                raio = .08 + .52 * r.random(q) ** .6
                pts = np.stack([np.cos(ang_) * raio, np.full(q, y), -np.sin(ang_) * raio], 1) @ rot.T + p
                m.particulas(pts, .008, .13 * gira, [.85, .80, .72], desfoque=0)
        self.poeira(m, i, t, p, gira)
        if i == 1:
            self.ar_fino(m, t, p)
        if i == 4:
            v = rampa(t, self.INI[4] + .2, self.INI[4] + .8)
            u = np.linspace(0, self.u(4, t), 160)
            tri = np.stack([-14 + 30 * u - .3, 4.0 + .8 * np.sin(3 * u) + .4, -6 * np.sin(2.6 * u)], 1)
            m.particulas(tri, .025, .9 * v, [1.0, .80, .30], desfoque=0)
        cinema.reflexo(m, m.q[:3] + sol * 5000, .7)
        q = self.ar[:260] * [8, 3, 8] + [1.5 * t, .05, .4 * t]
        q = q % [8, 3, 8] - [4, 0, 4]
        m.particulas(q, .003, .25, [1.0, .68, .42], foco=3, desfoque=.2)
        return self.acabar(m, i, t, n, (1, 2, 3, 4, 5, 6), (self.VOOU, self.QUEBRA), expo=1.05)

    def ar_fino(self, m, t, p):
        """Moléculas do ar: cheio como o da Terra (azul) e depois quase nada, como o de Marte."""
        fino = rampa(t, self.quando(1, "fino") - .2, self.quando(1, "fino") + .4)
        n = int(5000 * (1 - fino) + 50 * fino)
        q = self.ar[:n] * [3.2, 2.2, 3.2]
        q = (q + .06 * np.sin(t * 3 + q[:, ::-1] * 9)) - [1.6, .7, 1.6] + p
        liga = rampa(t, self.INI[1] + .1, self.INI[1] + .5)
        cor = mix([.10, .35, 1.0], [1.0, .55, .15], fino)
        m.particulas(q, .006 + .006 * fino, liga * (.28 + 1.1 * fino), cor, desfoque=0)

    def poeira(self, m, i, t, p, gira):
        forca = gira * float(np.clip((3.2 - p[1]) / 2.0, 0, 1))
        if i == 5:
            forca = max(forca, 1.6 * tranco(t, self.QUEBRA, 1.6))
        if forca <= .02 or i == 4:
            return
        v = (self.pv + t * (.7 + .5 * self.pf)) % 1
        raio = .25 + 2.4 * v ** .8
        alto = .03 + .55 * v * self.pf
        q = np.stack([p[0] + np.cos(self.pa_) * raio, alto, p[2] + np.sin(self.pa_) * raio], 1)
        cinema.fumaca(m, q, .07 + .3 * v, .30 * min(forca, 1.3) * np.sin(np.pi * v) ** .7, [.62, .36, .20])

    def pedacos(self, m, t, sol, luz):
        q = t - self.QUEBRA
        r = np.random.default_rng(12)
        for j in range(5):
            d = unitario([r.uniform(-1, 1), 0, r.uniform(-.4, 1)])
            v = min(q, .8)
            onde = d * (.2 + 1.6 * v * r.uniform(.5, 1.2)) + [0, max(.01, .45 + 2.0 * v - 3.6 * v * v), 0]
            giro = girar([r.random(), 1, r.random()], 500 * v + 60 * j).T
            self.um.mover((-.3, 0, 0)).mover(onde, giro, (.45, 1, 1)).desenhar(m, sol, **luz, foco=(onde, .5))
