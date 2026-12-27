"""Io, com erupções em forma de guarda-chuva (partículas em queda livre) e Júpiter ao fundo."""
import cv2
import numpy as np
from mundo import Corpo, direcao, girar, prumo, relevo_da_foto, suave, unitario

SOL = unitario(direcao(20, 18))
JUPITER = np.array([-9.5, 1.2, -36.0])
# (longitude, latitude, altura em raios de Io, abertura, partículas). 400 km = 0,22 raio.
VULCOES = [(105.5, -18.5, 0.22, 0.95, 5200), (64, 24, 0.13, 0.9, 2200), (81, -40, 0.10, 0.8, 1500), (128, 8, 0.12, 0.85, 1700),
           (38, -4, 0.11, 0.9, 1600), (140, -28, 0.10, 0.9, 1300), (12, 16, 0.12, 0.8, 1500), (92, 42, 0.14, 0.9, 1700),
           (-20, -8, 0.10, 0.8, 1200), (-52, 12, 0.15, 0.9, 1500), (57, -30, 0.09, 0.8, 1000), (30, 38, 0.11, 0.8, 1100)]


def em(lon, lat, r):
    return direcao(lon, lat) * r


VOO = [
    (0.0, em(62, 8, 4.7), em(60, 0, 0.10)),
    (1.3, em(40, 12, 3.1), em(80, 0, 0.25)),
    (2.0, em(66, -24, 1.42), em(104, -16, 1.03)),
    (2.8, em(84, -30, 1.24), em(106, -17, 1.06)),
    (3.4, em(122, -10, 1.75), em(80, -8, 0.75)),
    (4.3, em(70, 2, 1.55), em(54, 13, 0.99)),
    (5.3, em(48, 2, 1.95), em(72, 4, 0.6)),
    (6.3, em(56, 9, 4.0), em(60, 0, 0.12)),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("io", 8192)
        alt = relevo_da_foto(cor, 3.0, 50, 0.14)
        # Os vulcões são as manchas quase pretas: viram crateras fundas.
        esc = cor.max(2).astype(np.float32) / 255
        boca = cv2.GaussianBlur((1 - suave(cv2.GaussianBlur(esc, (0, 0), 3), 0.14, 0.30)).astype(np.float32), (0, 0), 2)
        alt = alt * (1 - boca) * 0.9 + 0.05
        c = cor.astype(np.float32) / 255
        cinza = c.mean(2, keepdims=True)
        c = np.clip(np.maximum(cinza + (c - cinza) * 1.12, 0) ** 1.25 * np.array([1.28, 1.12, 0.92], np.float32), 0, 1)
        # Lava acesa no fundo das crateras.
        lava = cv2.GaussianBlur(np.clip(boca * 1.4 - 0.55, 0, 1), (0, 0), 2.5)[..., None]
        c = np.clip(c + lava * np.array([1.0, 0.30, 0.04], np.float32), 0, 1)
        self.io = Corpo((c * 255).astype(np.uint8), alt=alt, relevo=0.0085, detalhe=0.012, ambiente=0.022, granulado=0.08)
        self.jup = Corpo(m.mapa("jupiter", 4096), raio=11.5, centro=JUPITER, achat=0.94, ambiente=0.003, macio=0.08, borda=0.3)
        r = np.random.default_rng(1)
        o, v, alto, cores, tam, dur = [], [], [], [], [], []
        for lon, lat, h, ab, n in VULCOES:
            n *= 5
            p = em(lon, lat, 1.001)
            e = unitario(np.cross([0, 1, 0], p))
            nn = np.cross(p, e)
            az = r.uniform(0, 2 * np.pi, n)
            tr = ab * np.sqrt(r.uniform(0.02, 1, n))
            forca = r.normal(1, 0.045, n).clip(0.7, 1.12)
            o.append(np.repeat(p[None], n, 0))
            v.append(np.stack([np.cos(az) * tr, np.sin(az) * tr], 1) @ np.stack([e, nn]) * h * 1.55)
            alto.append(h * forca * (1 - 0.22 * tr**2))
            quente = r.random(n)[:, None] ** 3
            cores.append(np.array([0.72, 0.80, 1.0]) * (1 - quente) + np.array([1.0, 0.62, 0.35]) * quente)
            tam.append(r.lognormal(0, 0.45, n) * 0.0011)
        self.o, self.v, self.alto = np.concatenate(o), np.concatenate(v), np.concatenate(alto)
        self.cores, self.tam = np.concatenate(cores), np.concatenate(tam)
        n = len(self.o)
        self.nasce, self.voltas = r.random(n), r.integers(5, 8, n)
        self.bocas = np.array([em(lo, la, 1.002) for lo, la, *_ in VULCOES])

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:], cima=prumo(voo[:3], 1.3, 0.35))
        self.jup.rot = girar([0, 1, 0], 360 * fase)
        m.corpo(self.io, SOL)
        m.corpo(self.jup, SOL)
        m.suavizar_bordas()
        m.atmosfera(self.io, SOL, [0.55, 0.62, 0.75], 0.012, 0.10, 0.10)
        m.fundo()
        # Cada partícula sobe e cai como uma pedra jogada para o alto.
        s = (self.nasce + fase * self.voltas) % 1
        subida = (4 * s * (1 - s) * self.alto)[:, None]
        cima = self.o / np.linalg.norm(self.o, axis=1, keepdims=True)
        p = self.o + cima * subida + self.v * s[:, None]
        r = np.linalg.norm(p, axis=1)
        sol = 0.25 + 0.75 * suave(cima @ SOL, -0.35, 0.2)
        brilho = np.clip(s * 14, 0, 1) * np.clip((1 - s) * 5, 0, 1) * (0.55 + 0.8 * np.exp(-s * 9)) * sol * (r > 1.001)
        m.particulas(p, self.tam * (1 + 1.4 * s), 0.13 * brilho, self.cores, foco=0.05)
        pulso = 1 + 0.25 * np.sin(2 * np.pi * (fase * 24 + np.arange(len(self.bocas)) * 0.37))
        m.particulas(self.bocas, 0.011, 0.9 * pulso, [1.0, 0.38, 0.10], desfoque=0)
        return m.terminar(n, 1.12)
