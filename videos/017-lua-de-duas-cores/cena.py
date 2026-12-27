"""Jápeto: o lado escuro, o lado claro e a cordilheira do equador, com Saturno ao fundo."""
import cv2
import numpy as np
from mundo import Corpo, direcao, girar, prumo, relevo_da_foto, ruido, suave, unitario
from nucleo import aneis

ESCURO = 76                       # longitude do meio do lado escuro no mapa
SOL = unitario(direcao(24, 22))
SATURNO = np.array([-26.0, 5.0, -62.0])


def em(lon, lat, r):
    return direcao(lon, lat) * r


VOO = [
    (0.0, em(8, 10, 4.3), em(8, 0, 0.05)),
    (1.3, em(-28, 8, 3.0), em(10, 0, 0.15)),
    (2.2, em(-42, 12, 3.1), em(-10, 0, 0.1)),
    (2.8, em(20, 14, 2.7), em(30, 0, 0.2)),
    (3.5, em(58, 10, 2.1), em(56, 0, 0.45)),
    (4.1, em(36, -3.6, 1.22), em(52, 0.4, 1.0)),
    (4.8, em(62, -3.8, 1.13), em(76, 0.6, 1.0)),
    (5.5, em(50, 16, 2.0), em(48, 0, 0.5)),
    (6.4, em(18, 11, 3.8), em(12, 0, 0.05)),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("japeto", 8192)
        c = cor.astype(np.float32) / 255
        cinza = c.mean(2, keepdims=True)
        # No lado escuro a foto quase não tem contraste: o relevo usa a luz relativa à vizinhança.
        l = cinza[..., 0]
        p = cv2.resize(l, (1024, 512), interpolation=cv2.INTER_AREA)
        viz = cv2.resize(cv2.GaussianBlur(p, (0, 0), 5), (8192, 4096), interpolation=cv2.INTER_LINEAR)
        rel = cv2.GaussianBlur(l, (0, 0), 1.6) / (viz + 0.03) - 1
        # Divide pelo contraste local: as fotos que formam o mapa têm nitidez diferente.
        q = cv2.resize(rel * rel, (1024, 512), interpolation=cv2.INTER_AREA)
        q = cv2.resize(np.sqrt(cv2.GaussianBlur(q, (0, 0), 14)), (8192, 4096), interpolation=cv2.INTER_LINEAR)
        alt = np.tanh(rel / (q * 2.2 + 0.05)) * 0.15 + 0.30
        # O mapa tem cores realçadas e, nesse lado, um remendo mais nítido que o resto: aproximo os dois.
        esc = (1 - suave(viz, 0.10, 0.30))[..., None]
        alt = 0.30 + (alt - 0.30) * (1 - 0.6 * esc[..., 0])
        cinza = cinza + (viz[..., None] - cinza) * 0.6 * esc
        c = cinza * (1 + esc * np.array([0.10, 0.0, -0.12], np.float32)) + (c - c.mean(2, keepdims=True)) * 0.25
        # Cordilheira: 1.300 km sobre o equador do lado escuro, com picos irregulares.
        lon = (np.arange(8192, dtype=np.float32) + .5) / 8192 * 360 - 180
        y0, y1 = 2048 - 160, 2048 + 160
        lat = (2048 - np.arange(y0, y1, dtype=np.float32) - .5)[:, None] / 8192 * 360
        r = ruido(2048, ((5, .5), (14, .8), (45, 1.0)), 6)
        r = np.tile(r[:320], (1, 4))
        ao_longo = suave(lon, 12, 28) * (1 - suave(lon, 128, 146))
        crista = np.exp(-np.abs((lat + 0.25 * r) / 1.15) ** 1.5) * (0.50 + 0.13 * r).clip(0.2, 0.8) * ao_longo
        alt[y0:y1] += crista
        # A foto original é muito escura desse lado; clareio um pouco para dar para ver.
        c = np.clip(np.maximum(cinza + (c - cinza) * 1.1, 0) ** 1.2 * 1.45 * np.array([1.05, 1.0, 0.94], np.float32) + 0.022, 0, 1)
        c = np.clip(c * (1.22 - 0.72 * esc), 0, 1)
        self.lua = Corpo((c * 255).astype(np.uint8), alt=alt.astype(np.float32), relevo=0.030, detalhe=0.014,
                         ambiente=0.014, granulado=0.14)
        self.sat = Corpo(m.mapa("saturno", 4096), raio=8.0, centro=SATURNO, achat=0.902, ambiente=0.004, macio=0.06, borda=0.3)
        eixo = unitario([0.26, 1.0, 0.30])
        x = unitario(np.cross(eixo, [0, 0, 1]))
        self.sat.rot = np.stack([x, eixo, np.cross(x, eixo)])
        self.eixo = eixo
        self.sat.anel, self.sat.faixa = m.aneis_de_saturno()
        g = np.random.default_rng(9)
        self.po = g.uniform(-1, 1, (2600, 3)) * [3.4, 3.0, 4.2] + [0.6, 0, 1.4]
        self.po = self.po[np.linalg.norm(self.po, axis=1) > 1.06]
        self.tam = g.lognormal(0, 0.5, len(self.po)) * 0.0011

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:], cima=prumo(voo[:3], 1.0, 0.35))
        m.corpo(self.lua, SOL)
        m.corpo(self.sat, SOL)
        m.suavizar_bordas()
        m.fundo()
        a = self.sat
        aneis(m.q, a.centro, a.raio, self.eixo, a.anel, a.faixa, SOL, a.achat, m.fino, 0.0, 1.0, m.img, m.prof)
        # Poeira escura de Febe, que chega de frente no lado escuro.
        chega = float(suave(k, 2.9, 3.2) * (1 - suave(k, 3.85, 4.1)))
        p = self.po + 0.05 * np.sin(2 * np.pi * fase + np.arange(len(self.po)))[:, None]
        m.particulas(p, self.tam, 0.35 + 0.5 * chega, [1.0, 0.86 - 0.12 * chega, 0.74 - 0.25 * chega])
        return m.terminar(n, 1.15 + 1.2 * float(suave(k, 2.9, 4.0) * (1 - suave(k, 5.5, 6.2))))
