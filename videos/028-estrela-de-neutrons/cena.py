"""Estrelas de nêutrons: a gigante que desaba, a supernova e o que sobra.

Tudo é desenhado aqui (ilustrativo). Na cena da cidade, 1 unidade = 1 km: a estrela tem 20 km, como as reais.
As linhas do campo magnético e os fachos de luz não seriam visíveis dessa forma.
"""
from pathlib import Path

import numpy as np

import cinema
from cenas import Base, brilho_tela, mix, orbita, rampa, tranco
from malha import Malha, caixa
from midia import Midia, cena_real, volta, clarao, tela
from mundo import Corpo, girar, ruido, suave, unitario

PASTA = Path(__file__).parent
SOL = unitario([.45, .50, .74])
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]
AZUL = np.array([.40, .68, 1.0])


class Cena(Base):
    def __init__(self, m):
        super().__init__(PASTA)
        f = lambda nome, corte=None: Midia(m.npm, nome, corte)
        self.reais = {
            0: [(f("caranguejo"), 0, 0, "IMAGEM REAL · NEBULOSA DO CARANGUEJO", (1.0, 1.15), "cheia")],
            1: [(f("wr124"), 0, 0, "IMAGEM REAL · ESTRELA GIGANTE WR 124", (1.0, 1.25), "cheia")],
            5: [(f("pulsar"), 4.0, 1.0, "ANIMAÇÃO DA NASA · PULSAR", (1.05, 1.2))],
        }
        self.caranguejo = f("caranguejo")
        n = ruido(1024, ((2, .5), (6, .8), (18, 1.0)), 9)[:512]
        cor = mix([60, 120, 235], [235, 248, 255], np.clip(.55 + .28 * n, 0, 1)[..., None]).astype(np.uint8)
        self.neutron = Corpo(np.ascontiguousarray(cor), proprio=1.0)
        sol = m.mapa("sol", 4096).astype(np.float32)
        lum = (sol @ [.3, .55, .15])[..., None]
        lum = (lum - lum.mean()) / lum.std()
        self.gigante = Corpo(np.ascontiguousarray(np.clip(mix([190, 52, 12], [255, 170, 70], np.clip(.45 + .3 * lum, 0, 1)), 0, 255)
                                                  .astype(np.uint8)), proprio=1.0)
        r = np.random.default_rng(2)
        d = r.normal(size=(7000, 3))
        self.dir = d / np.linalg.norm(d, axis=1, keepdims=True)
        self.vel = .25 + r.random(7000) ** .7
        self.tam = r.lognormal(0, .6, 7000)
        cores = np.array([[1.0, .55, .18], [1.0, .20, .12], [.35, .65, 1.0], [1.0, .85, .55]])
        k = np.clip(((self.dir @ unitario([1, .6, .2]) + 1) * 1.6 + r.normal(0, .5, 7000)).astype(int), 0, 3)
        self.cores = cores[k]
        self.cidade = self.predios(r)
        self.DESABA = self.quando(2, "desaba")
        self.EXPLODE = self.quando(2, "explode")
        self.PESA = self.quando(4, "pesaria")

    def predios(self, r):
        """Uma cidade à noite de uns 26 km, com prédios exagerados na altura."""
        tri, cor = [], []
        acesa, ca = [], []
        cubo = caixa((1, 1, 1))
        for x in np.arange(-13, 13.1, .9):
            for z in np.arange(-13, 13.1, .9):
                d = np.hypot(x, z)
                if d > 13.5 or r.random() < .12:
                    continue
                h = .2 + 2.6 * r.random() ** 3 * np.exp(-(d / 7) ** 2) + .25 * r.random()
                e = np.array([r.uniform(.35, .62), h, r.uniform(.35, .62)])
                tri.append(cubo.tri * e + [x, h / 2, z])
                cor.append(np.tile(np.array([.06, .08, .14]) * r.uniform(.6, 1.5), (12, 1)))
                for _ in range(int(2 + h * 5)):
                    acesa.append([x + r.choice((-.5, .5)) * e[0] * 1.02, r.uniform(.08, h), z + r.uniform(-.5, .5) * e[2]])
                    acesa.append([x + r.uniform(-.5, .5) * e[0], r.uniform(.08, h), z + r.choice((-.5, .5)) * e[2] * 1.02])
                    ca += [[1.0, .72, .32] if r.random() < .8 else [.6, .8, 1.0]] * 2
        chao = caixa((70, .1, 70), cor=(.006, .009, .018)).mover((0, -.06, 0))
        self.luzes, self.cor_luz = np.array(acesa), np.array(ca)
        return chao + Malha(np.concatenate(tri), np.concatenate(cor), aspereza=.6)

    # ------------------------------------------------------------ câmera
    def camera(self, i, t):
        u = self.u(i, t)
        e = u * u * (3 - 2 * u)
        if i == 0:
            return orbita((0, 0, 0), mix(-40, 15, e), float(mix(7.6, 6.2, e)), float(mix(2.4, 1.0, e))), (0, 0, 0), 1500, float(mix(-10, 4, e))
        if i == 1:
            return orbita((0, 0, 0), mix(-15, 20, e), float(mix(34, 24, e)), float(mix(-4, 2, e))), (0, -.3, 0), 1500, float(mix(4, -4, e))
        if i == 2:
            v = rampa(t, self.EXPLODE, self.T[2]["fim"])
            return orbita((0, 0, 0), mix(20, 45, e), float(mix(24, 19, e) + 14 * v), 2.0), (0, 0, 0), 1500, float(mix(-4, 9, e))
        if i == 3:
            return orbita((0, 0, 0), mix(-30, 14, e), float(mix(66, 56, e)), float(mix(15, 9, e))), (0, 11.0, 0), 1500, float(mix(-3, 3, e))
        if i == 4:
            return orbita((0, 0, 0), mix(28, -12, e), float(mix(12, 9.5, e)), float(mix(6.0, 4.0, e))), (0, -.4, 0), 1650, float(mix(5, -4, e))
        if i == 5:
            return orbita((0, 0, 0), mix(-20, 35, e), float(mix(12, 8.5, e)), float(mix(3.5, 1.5, e))), (0, 0, 0), 1500, float(mix(-14, 10, e))
        v = rampa(t, self.INI[6], self.DUR)
        return orbita((0, 0, 0), mix(-95, -40, v), float(mix(12, 7.6, v)), float(mix(4.5, 2.4, v))), (0, 0, 0), 1500, float(mix(6, -10, v))

    # ------------------------------------------------------------ peças
    def estrela(self, m, giro, raio=1.0, centro=(0, 0, 0), halo=1.0):
        self.neutron.raio, self.neutron.centro = raio, np.array(centro, float)
        self.neutron.rot = girar([.18, 1, .1], giro)
        m.corpo(self.neutron, SOL)

    def halo(self, m, raio=1.0, centro=(0, 0, 0), forca=1.0, cor=AZUL):
        d = np.linalg.norm(m.q[:3] - centro)
        px = m.q[12] * raio / d
        brilho_tela(m, centro, px * 1.25, cor, .30 * forca, tampa=False)
        brilho_tela(m, centro, px * 3.2, cor, .12 * forca, tampa=False)

    def campo(self, m, t, giro, forca, fachos=1.0):
        """Linhas do campo magnético (forma de dipolo) e os dois fachos, presos a um eixo inclinado."""
        R = girar([.18, 1, .1], giro).T @ girar([0, 0, 1], 32).T
        th = np.linspace(.03, np.pi - .03, 180)
        for L in (1.9, 3.1):
            for j in range(7):
                a = j * 2 * np.pi / 7 + L
                r = L * np.sin(th) ** 2
                fora = r > 1.02
                p = np.stack([r * np.sin(th) * np.cos(a), r * np.cos(th), r * np.sin(th) * np.sin(a)], 1)[fora]
                corre = .25 + .75 * np.exp(-(((th[fora] / np.pi - t * .7 + j * .13) % 1) - .5) ** 2 / .006)
                m.particulas(p @ R.T, .016, forca * corre * .8, [.45, .75, 1.0], desfoque=0)
        if fachos <= 0:
            return
        r_ = np.random.default_rng(1)
        v = r_.random(1500) ** 1.3
        a = r_.random(1500) * 6.283
        q = r_.random(1500) ** .5
        for s in (-1, 1):
            larg = .05 + .75 * v
            p = np.stack([np.cos(a) * q * larg, s * (1.05 + v * 9), np.sin(a) * q * larg], 1)
            m.particulas(p @ R.T, .06 + .12 * v, fachos * .17 * (1 - v) ** 1.2, mix([.9, .97, 1.0], [.25, .45, 1.0], v[:, None]),
                         desfoque=0)
        eixo = R @ np.array([0, 1.0, 0])
        ver = unitario(m.q[:3])
        flash = abs(float(eixo @ ver)) ** 14
        if flash > .02:
            brilho_tela(m, (0, 0, 0), 500, (.7, .85, 1.0), .5 * flash * fachos, tampa=False)

    def desenhar(self, m, voo, fase, k, n):
        q = self._cena(m, voo, fase, k, n)
        return volta(q, self, self.reais[0], n / 30) if int(k) >= 6 else q

    def _cena(self, m, voo, fase, k, n):
        i, t = min(int(k), 6), n / 30
        if i in self.reais:
            return cena_real(self, self.reais[i], i, t)
        # depois da explosão, o que sobrou de uma supernova de verdade
        if i == 3 and self.u(i, t) < .45:
            v = self.u(i, t) / .45
            q = tela(self.caranguejo, 0, v, t, "IMAGEM REAL · RESTO DA SUPERNOVA DE 1054", (1.3, 2.6))
            return clarao(q, self, i, t)
        treme = .004 + .05 * tranco(t, 0, .7) + .02 * (i == 2) + .5 * tranco(t, self.EXPLODE, 1.1) + .10 * tranco(t, self.PESA, .8)
        self.vista(m, i, t, treme)
        giro = 40 * t if i != 6 else 40 * (t - self.DUR)
        if i in (0, 6):
            self.estrela(m, giro)
            m.fundo()
            self.halo(m)
            self.campo(m, t, giro, 1.0, .8)
        elif i == 1:
            self.velha(m, t)
        elif i == 2:
            self.supernova(m, t)
        elif i == 3:
            self.sobre_a_cidade(m, t)
        elif i == 4:
            self.cubinho(m, t)
        else:
            u = t - self.INI[5]
            giro = 90 * u + 150 * u * u                # acelera
            self.estrela(m, giro)
            m.fundo()
            self.halo(m, forca=1.2)
            self.campo(m, t * 2, giro, .7, 1.2)
        return self.acabar(m, i, t, n, (1, 3, 4, 5, 6), (self.EXPLODE, self.PESA), expo=1.0, limiar=.78, cor=(.8, .88, 1.0))

    def velha(self, m, t):
        u = self.u(1, t)
        apaga = rampa(t, self.quando(1, "sem"), self.T[1]["fim"])
        pisca = 1 - apaga * (.25 + .2 * np.sin(19 * t) * np.sin(7.3 * t))
        self.gigante.raio = 6.0 * (1 + .025 * np.sin(3 * t) * (1 + 2 * apaga))
        self.gigante.centro = np.zeros(3)
        self.gigante.rot = girar([.1, 1, 0], 5 * t)
        m.corpo(self.gigante, SOL)
        m.img *= pisca
        m.fundo()
        self.halo(m, 6.0, forca=1.1 * pisca, cor=np.array([1.0, .36, .08]))
        v = (self.vel[:1600] + t * .10) % 1
        p = self.dir[:1600] * (6.05 + 3.2 * v ** 2)[:, None]
        m.particulas(p, .05 * self.tam[:1600], .5 * (1 - v) ** 2 * pisca, [1.0, .45, .12], desfoque=0)

    def supernova(self, m, t):
        ex = t - self.EXPLODE
        if ex < 0:
            v = rampa(t, self.DESABA - .2, self.EXPLODE)
            raio = 6.0 * (1 - .93 * v ** 1.5)
            self.gigante.raio, self.gigante.centro = float(raio), np.zeros(3)
            self.gigante.rot = girar([.1, 1, 0], 5 * t + 200 * v * v)
            m.corpo(self.gigante, SOL)
            m.fundo()
            cor = mix([1.0, .36, .08], [.7, .85, 1.0], v)
            self.halo(m, float(raio), forca=1.0 + 1.5 * v, cor=cor)
            f = (self.vel[:1400] - t * 1.6) % 1                 # o gás caindo para o centro
            p = self.dir[:1400] * (raio + 6 * f)[:, None]
            m.particulas(p, .04, v * .7 * (1 - f), cor, desfoque=0)
            return
        m.fundo()
        anda = 13 * (1 - np.exp(-ex / .8)) + 1.6 * ex
        p = self.dir * (self.vel * anda)[:, None]
        calor = float(np.exp(-ex / .7))
        cor = mix(self.cores, [1.0, .93, .8], calor)
        m.particulas(p, .11 * self.tam * (1 + .4 * ex), .55 + .8 * calor, cor, desfoque=0)
        cinema.fumaca(m, p[:220] * .8, 1.2 + .5 * ex, .10 * (1 - calor), [.42, .10, .20])
        cinema.fumaca(m, p[220:380] * .55, 1.0 + .4 * ex, .10 * (1 - calor), [.10, .22, .48])
        a = np.linspace(0, 2 * np.pi, 700)[:, None]
        anel = (m.q[6:9] * np.cos(a) + m.q[9:12] * np.sin(a) * .35) * (1 + 19 * ex)
        m.particulas(anel, .06, 1.8 * calor, [.75, .9, 1.0], desfoque=0)
        brilho_tela(m, (0, 0, 0), 900, (1.0, .9, .75), 2.2 * np.exp(-ex / .25), tampa=False)
        brilho_tela(m, (0, 0, 0), 70, (.6, .8, 1.0), 1.4, tampa=False)

    def sobre_a_cidade(self, m, t):
        centro = np.array([0, 17.0 + .5 * np.sin(1.3 * t), 0])
        self.estrela(m, 30 * t, 10.0, centro)
        m.fundo()
        luz = dict(luz=(.10, .12, .2), ceu=(.16, .28, .60), chao=(.01, .015, .03), foco=((0, 0, 0), 16))
        self.cidade.desenhar(m, unitario([.1, 1, .1]), **luz)
        m.particulas(self.luzes, .09, 1.6 + .25 * np.sin(5 * t + self.luzes[:, 0] * 7), self.cor_luz, desfoque=0)
        self.halo(m, 10.0, centro, .55)
        v = rampa(t, self.quando(3, "cidade") - .3, self.quando(3, "cidade") + .3)
        a = np.linspace(0, 2 * np.pi, 700)[:, None]
        anel = np.stack([np.cos(a[:, 0]) * 10, np.full(700, 2.9), np.sin(a[:, 0]) * 10], 1)
        m.particulas(anel, .10, 1.2 * v, [1.0, .82, .3], desfoque=0)
        for x in (-10, 10):
            lado = unitario([m.q[6], 0, m.q[8]]) * x
            u = np.linspace(2.9, centro[1], 60)[:, None]
            m.particulas(lado + u * np.array([0, 1.0, 0]), .07, .8 * v, [1.0, .82, .3], desfoque=0)

    def cubinho(self, m, t):
        """Um cubo minúsculo que afunda uma rede, como se ela fosse um lençol."""
        cai = float(np.interp(t, [self.INI[4], self.PESA - .25, self.PESA + .15], [3.6, 2.2, 0.0]))
        peso = rampa(t, self.PESA, self.PESA + .35)
        onda = np.exp(-max(0, t - self.PESA) * 2.0) * np.sin(max(0, t - self.PESA) * 14)
        fundo = (.25 + 2.4 * peso * (1 + .25 * onda))

        def y(x, z):
            return -fundo / (1 + (x * x + z * z) / 2.2)

        m.fundo()
        g = np.linspace(-8, 8, 400)
        for c in np.linspace(-8, 8, 25):
            for x, z in ((g, np.full(400, c)), (np.full(400, c), g)):
                d = np.hypot(x, z)
                p = np.stack([x, y(x, z), z], 1)
                m.particulas(p, .016, .75 * np.clip(1 - d / 9, 0, 1) * (.5 + .9 * np.exp(-d / 2.5) * peso), [.35, .65, 1.0],
                             desfoque=0)
        yc = y(0, 0) + .5 + cai
        rot = girar([0, 1, 0], 45 * t).T
        cubo = caixa((.9, .9, .9), cor=(.62, .80, 1.0), proprio=.35, aspereza=.4)
        r = np.random.default_rng(3)
        graos = r.uniform(-.46, .46, (900, 3))
        graos[np.arange(900), r.integers(0, 3, 900)] = r.choice((-.47, .47), 900)
        cubo.mover((0, yc, 0), rot).desenhar(m, SOL, luz=(1.0, 1.0, 1.1), ceu=(.3, .4, .7), chao=(.1, .1, .2))
        m.particulas(graos @ rot.T + [0, yc, 0], .018, .6 + .4 * np.sin(9 * t + graos[:, 0] * 30), [.95, .98, 1.0], desfoque=0)
        brilho_tela(m, (0, yc, 0), 150, (.5, .72, 1.0), .25 + .9 * tranco(t, self.PESA, 1.0), tampa=False)
        q = t - self.PESA
        if 0 <= q < 1.4:
            a = np.linspace(0, 2 * np.pi, 500)
            raio = .8 + 7 * q
            p = np.stack([np.cos(a) * raio, y(raio, 0) + 0 * a, np.sin(a) * raio], 1)
            m.particulas(p, .04, 1.6 * (1 - q / 1.4), [.85, .93, 1.0], desfoque=0)
