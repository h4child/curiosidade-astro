"""Andrômeda vindo na nossa direção: a galáxia real, o céu do futuro, o choque e a chance de ele não acontecer.

As galáxias em 3D são desenhadas aqui (ilustrativas), com distâncias e tempos fora de escala.
"""
from pathlib import Path

import numpy as np

import cinema
from cenas import Base, brilho_tela, mix, orbita, rampa, tranco
from midia import Midia, cena_real, volta
from mundo import girar, unitario

PASTA = Path(__file__).parent
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]
DOURADO = (1.0, .80, .52)


def galaxia(n, raio, semente, normal, cores):
    r = np.random.default_rng(semente)
    d = r.random(n) ** 1.25
    a = r.integers(0, 2, n) * np.pi + d * 5.2 + r.normal(0, .55, n) * (1.15 - d)
    p = np.stack([np.cos(a) * d, r.normal(0, .03, n) * (1 - d * .6), np.sin(a) * d], 1) * raio
    disco = r.random(n) < .45                          # estrelas soltas entre os braços
    a = np.where(disco, r.random(n) * 2 * np.pi, a)
    p = np.stack([np.cos(a) * d, p[:, 1] / raio, np.sin(a) * d], 1) * raio
    y = unitario(normal)
    x = unitario(np.cross(y, [.3, .1, .9]))
    p = p @ np.stack([x, y, np.cross(x, y)], 1).T
    cor = mix(cores[0], cores[1], np.clip(d[:, None] * 1.35, 0, 1))
    cor[r.random(n) < .03] = (1.0, .35, .45)          # berçários de estrelas
    return p, cor, r.lognormal(0, .55, n) * np.where(disco, .7, 1.0)


class Cena(Base):
    def __init__(self, m):
        super().__init__(PASTA)
        f = lambda nome, corte=None: Midia(m.npm, nome, corte)
        uv = f("m31_uv", (1490, 620, 2700, 4800))
        abertura = (uv, 0, 0, "IMAGEM REAL · ANDRÔMEDA · ULTRAVIOLETA", (1.0, 1.18), "cheia")
        self.reais = {
            0: [abertura],
            1: [(f("m31_hubble", (1050, 175, 1150, 500)), 0, 0, "IMAGEM REAL · TELESCÓPIO HUBBLE", (1.0, 1.45))],
            3: [(f("m31_ceu"), .8, 2.4, "ILUSTRAÇÃO DA NASA · O CÉU DO FUTURO", (1.0, 1.12))],
            4: [(f("m31_choque", (240, 60, 1440, 880)), 3.0, 4.6, "SIMULAÇÃO DA NASA", (1.0, 1.35))],
        }
        self.final = abertura
        self.nossa = galaxia(9000, 20, 3, (.15, 1, .25), ((1.0, .88, .66), (.50, .68, 1.0)))
        self.andro = galaxia(12000, 26, 8, (-.55, .75, .35), ((1.0, .82, .56), (.62, .74, 1.0)))
        r = np.random.default_rng(6)
        self.campo = r.uniform(-1, 1, (2600, 3)) * (34, 12, 34)
        self.campo_cor = np.where(r.random((2600, 1)) < .5, (1.0, .82, .55), (.60, .76, 1.0))
        self.campo_tam = r.lognormal(0, .5, 2600)
        self.METADE = self.quando(6, "metade")

    # ------------------------------------------------------------ posições
    def centros(self, i, t):
        u = self.u(i, t)
        if i == 2:
            v = u ** 1.4
            return np.array([-24.0, -7, 8]), mix((60, 26, -190), (9, 3, -30), v)
        # cena 6: as duas vêm uma na direção da outra e passam de lado
        v = rampa(t, self.INI[6] - .6, self.T[6]["fim"])
        desvio = 22 * rampa(t, self.METADE - 1.6, self.METADE + .6)
        a = np.array([mix(-62, 34, v), -desvio * .55, desvio * .6])
        return a, -a

    def camera(self, i, t):
        u = self.u(i, t)
        e = u * u * (3 - 2 * u)
        if i == 2:
            return orbita((-12, 0, 0), mix(-26, 6, e), float(mix(86, 62, e)), float(mix(16, 9, e))), (0, -11, -30), 1500, float(mix(-6, 4, e))
        if i == 5:
            pos = mix((6, 6.5, 36), (-5, 1.2, -16), e)
            return pos, pos + [float(mix(-.25, .3, e)), float(mix(-.28, .02, e)), -1], 1150, float(mix(-9, 8, e))
        return orbita((0, 0, 0), mix(-30, 22, e), float(mix(150, 108, e)), float(mix(78, 40, e))), (0, -2, 0), 1500, float(mix(7, -5, e))

    def estrelas(self, m, centro, g, brilho, giro, esc=1.0, px=.00105):
        p, cor, tam = g
        p = p @ girar([.15, 1, .25], giro).T
        p = centro + p * esc
        d = np.linalg.norm(m.q[:3] - p, axis=1)
        m.particulas(p, d * px * tam, brilho * np.clip((d - 1.0) / 4, 0, 1), cor, desfoque=0)

    def par(self, m, a, b, t):
        for c, g, s, raio in ((a, self.nossa, 1, 95), (b, self.andro, -1, 125)):
            self.estrelas(m, c, g, .60, s * 7 * t, px=.00095)
            d = np.linalg.norm(m.q[:3] - c)
            brilho_tela(m, c, raio * 80 / max(d, 30), DOURADO, .55, tampa=False)

    def desenhar(self, m, voo, fase, k, n):
        i, t = min(int(k), 7), n / 30
        if i == 7:
            return volta(cena_real(self, [self.final], 7, t), self, self.reais[0], t)
        if i in self.reais:
            return cena_real(self, self.reais[i], i, t)
        self.vista(m, i, t, .004 + .03 * tranco(t, self.INI[i], .7) + .06 * tranco(t, self.METADE, 1.0))
        m.fundo()
        if i == 2:
            a, b = self.centros(i, t)
            self.par(m, a, b, t)
            for j in range(1, 7):                                  # rastro de Andrômeda chegando
                self.estrelas(m, b + unitario((51, 23, -160)) * j * 2.6, self.andro, .10 * (1 - j / 7), -7 * t)
        elif i == 5:
            d = np.linalg.norm(m.q[:3] - self.campo, axis=1)
            m.particulas(self.campo, np.minimum(d * .0016, .16) * self.campo_tam, 1.15 * np.clip((d - .5) / 2, 0, 1),
                         self.campo_cor, desfoque=0)
            for x, cor, tam in (((2.6, .2, -20), (1.0, .66, .3), .42), ((-4.5, -1.5, -30), (.45, .66, 1.0), .6)):
                c = np.array(x, float) + [(t - self.INI[5] - 2.5) * (.35 if x[0] < 0 else -.35), 0, 0]
                dist = np.linalg.norm(m.q[:3] - c)
                m.particulas(c[None], tam * .5, 1.6, cor, desfoque=0)
                brilho_tela(m, c, 330 / max(dist, 3), cor, .8, tampa=False)
        else:
            a, b = self.centros(i, t)
            self.par(m, a, b, t)
            for s, cor in ((0, (1.0, .80, .45)), (1, (.50, .72, 1.0))):   # caminho que cada uma já fez
                t0 = max(self.INI[6], t - 2.6)
                p = np.array([self.centros(6, x)[s] for x in np.linspace(t0, t, 220)])
                d = np.linalg.norm(m.q[:3] - p, axis=1)
                m.particulas(p, d * .0012, np.linspace(0, 1.0, len(p)), cor, desfoque=0)
        return self.acabar(m, i, t, n, (2, 3, 5, 6, 7), (self.METADE,), expo=1.05, limiar=.72)
