"""Plutão e a geleira em forma de coração, com o relevo estimado pelo mapa da New Horizons."""
import cv2
import numpy as np
from mundo import Corpo, direcao, girar, prumo, relevo_da_foto, ruido, suave, unitario

SOL = unitario(direcao(-42, 44))
CARONTE = np.array([7.5, 5.2, -15.0])


def em(lon, lat, r):
    return direcao(lon, lat) * r


VOO = [
    (0.0, em(-4, 16, 4.1), em(0, 14, 0.12)),
    (1.3, em(-40, 26, 3.4), em(0, 10, 0.1)),
    (2.2, em(14, 30, 2.5), em(2, 16, 0.55)),
    (2.9, em(-2, -8, 1.72), em(-2, 20, 0.92)),
    (3.5, em(-14, -8, 1.42), em(-1, 24, 0.985)),
    (4.1, em(-21, 1, 1.27), em(-10, 27, 0.995)),
    (4.8, em(-6, 7, 1.30), em(-14, 38, 0.985)),
    (5.4, em(8, 10, 1.65), em(0, 28, 0.9)),
    (6.4, em(-1, 14, 3.5), em(0, 14, 0.18)),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("plutao", 8192)
        c = cor.astype(np.float32) / 255
        # O sul estava no escuro quando a sonda passou: a parte sem foto ganha a cor média, e fica na sombra.
        falta = (cv2.GaussianBlur(cor.max(2), (0, 0), 4) < 14).astype(np.float32)
        falta[:4096 // 2] = 0
        falta = cv2.GaussianBlur(cv2.dilate(falta, np.ones((41, 41))), (0, 0), 14)[..., None]
        c = c * (1 - falta) + np.array([.36, .27, .22], np.float32) * falta
        l = c.mean(2)
        liso = suave(cv2.GaussianBlur(l, (0, 0), 5), 0.60, 0.69)
        # A geleira só existe na metade esquerda do coração.
        lon = (np.arange(8192, dtype=np.float32) + .5) / 8192 * 360 - 180
        lat = 90 - (np.arange(4096, dtype=np.float32) + .5)[:, None] / 4096 * 180
        gel = np.exp(-(((lon + 1) / 17) ** 4 + ((lat - 22) / 27) ** 4))
        liso = cv2.GaussianBlur((liso * suave(gel, 0.25, 0.6)).astype(np.float32), (0, 0), 3)
        foto = relevo_da_foto((c * 255).astype(np.uint8), 2.6, 40, 0.24)
        alt = 0.42 + (foto - 0.5) * 0.75
        # Placas de gelo da geleira: células de uns 30 km que sobem no meio, com valas nas bordas.
        g = np.random.default_rng(3)
        x0, x1, y0, y1 = 3700, 4560, 900, 2250
        px = np.stack([g.uniform(x0, x1, 900), g.uniform(y0, y1, 900)], 1)
        sub = np.full((y1 - y0, x1 - x0), 255, np.uint8)
        sub[(px[:, 1] - y0).astype(int).clip(0, y1 - y0 - 1), (px[:, 0] - x0).astype(int).clip(0, x1 - x0 - 1)] = 0
        _, rot = cv2.distanceTransformWithLabels(sub, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        vala = (cv2.dilate(rot.astype(np.float32), np.ones((3, 3))) != cv2.erode(rot.astype(np.float32), np.ones((3, 3)))).astype(np.float32)
        vala = np.clip(cv2.GaussianBlur(vala, (0, 0), 1.6) * 1.6, 0, 1)
        placa = np.zeros_like(alt)
        placa[y0:y1, x0:x1] = vala
        alt = alt * (1 - liso) + (0.16 - 0.09 * placa) * liso
        # Montanhas de gelo de água na margem oeste da geleira.
        r = ruido(2048, ((3.5, 1.0), (8, .9), (22, .5)), 9)
        r = np.tile(r, (2, 4))
        margem = cv2.GaussianBlur(liso, (0, 0), 16) * (1 - liso)
        margem = np.clip(margem * 3.2, 0, 1) * (1 - suave(lon, -14, -6)) * suave(lat, -14, -6)
        alt = alt * (1 - margem * 0.5) + margem * np.clip(0.30 + 0.24 * r, 0, 0.95)
        cinza = l[..., None]
        c = np.clip(np.maximum(cinza + (c - cinza) * 0.95, 0) ** 1.25 * np.array([1.20, 1.13, 1.06], np.float32), 0, 1)
        c *= 1 - 0.20 * (placa * liso)[..., None]
        self.plutao = Corpo((c * 255).astype(np.uint8), alt=alt.astype(np.float32), relevo=0.0115, detalhe=0.010,
                            ambiente=0.020, macio=0.02, granulado=0.07)
        self.caronte = Corpo(m.mapa("caronte", 2048), raio=0.51, centro=CARONTE, ambiente=0.008, macio=0.02)
        g = np.random.default_rng(12)
        d = np.array([direcao(a, b) for a, b in zip(g.uniform(-70, 60, 3000), g.uniform(-45, 65, 3000))])
        self.neve = d * (1.02 + g.uniform(0, 1.5, (3000, 1)) ** 1.6)
        self.tam = g.lognormal(0, 0.5, 3000) * 0.0006

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:], cima=prumo(voo[:3], 0.9, 0.30))
        self.caronte.rot = girar([0, 1, 0], 20)
        m.corpo(self.plutao, SOL)
        m.corpo(self.caronte, SOL)
        m.suavizar_bordas()
        m.atmosfera(self.plutao, SOL, [0.42, 0.66, 1.0], 0.016, 0.42, 0.22)
        m.fundo()
        m.particulas(self.neve + 0.006 * np.sin(2 * np.pi * fase + np.arange(3000))[:, None], self.tam, 0.40,
                     [0.85, 0.93, 1.0], foco=0.14)
        return m.terminar(n, 1.22)
