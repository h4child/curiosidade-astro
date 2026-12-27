"""Marte e o Valles Marineris. O fundo do cânion segue o traçado visto no mapa; a profundidade está exagerada."""
import cv2
import numpy as np
from mundo import Corpo, direcao, prumo, relevo_da_foto, ruido, suave, unitario

SOL = unitario(direcao(-104, 16))
# Eixos dos vales: (longitude, latitude, meia largura, profundidade), em graus, lidos no mapa.
VALES = [
    [(-93, -5.0, .5, .5), (-88, -5.0, .7, .8), (-82, -4.8, .6, .8), (-77, -5.0, .8, .8)],
    [(-92, -7.0, .7, .7), (-86, -7.0, 1.0, 1.0), (-80, -7.8, 1.2, 1.0), (-75, -8.3, 1.8, 1.0), (-72, -9.5, 2.4, 1.0)],
    [(-79, -0.2, .9, .7), (-76.5, -1.0, 1.1, .8), (-75, -1.2, .8, .7)],
    [(-76, -4.9, 1.0, .9), (-73, -4.5, 1.6, .95), (-70, -5.8, 1.4, .95), (-66, -7.4, .9, .8)],
    [(-73, -5.0, 1.3, .9), (-72, -8.0, 1.6, 1.0)],
    [(-73, -10.5, 2.3, 1.0), (-68, -11.5, 1.6, 1.0), (-63, -12.6, 1.4, 1.0), (-58, -13.6, 1.4, 1.0), (-52, -14.3, 1.5, .9)],
    [(-52, -14.0, 2.0, .8), (-47, -13.0, 2.8, .6), (-41, -12.0, 2.2, .4)],
]


def olhar(lon, lat, alt, lon2, lat2, r2=1.0):
    return direcao(lon, lat) * (1 + alt), direcao(lon2, lat2) * r2


VOO = [
    (0.0, direcao(-66, 6) * 4.4, direcao(-66, 5) * 0.05),
    (1.3, direcao(-84, 2) * 2.9, direcao(-70, 0) * 0.25),
    (2.1, *olhar(-99, -9.5, 0.42, -83, -7)),
    (2.9, *olhar(-90, -9.0, 0.17, -79.5, -8.2, 0.985)),
    (3.5, *olhar(-79, -9.3, 0.085, -67, -10.6, 0.985)),
    (4.0, *olhar(-70, -11.9, 0.075, -58, -13.3, 0.985)),
    (4.8, *olhar(-61, -15.5, 0.16, -48, -12.5, 0.99)),
    (5.5, *olhar(-48, -19, 0.75, -58, -10)),
    (6.4, direcao(-56, 0) * 3.7, direcao(-64, 0) * 0.15),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("marte", 8192)
        h, w = cor.shape[:2]
        # Fundo dos vales em um quarto do tamanho, só na região do cânion.
        g = 8192 / 360
        x0, x1, y0, y1 = (int(v) for v in ((-108 + 180) * g, (-30 + 180) * g, (90 - 10) * g, (90 + 26) * g))
        lon = (np.arange(x0, x1) + 0.5) / g - 180
        lat = 90 - (np.arange(y0, y1) + 0.5) / g
        lon, lat = np.meshgrid(lon.astype(np.float32), lat.astype(np.float32))
        tr = ruido(2048, ((6, .5), (18, .8), (50, 1.0)), 3)[:lon.shape[0], :lon.shape[1]]
        fundo = np.zeros_like(lon)
        for linha in VALES:
            for a, b in zip(linha, linha[1:]):
                a, b = np.array(a), np.array(b)
                d = b[:2] - a[:2]
                s = np.clip(((lon - a[0]) * d[0] + (lat - a[1]) * d[1]) / (d @ d), 0, 1)
                dist = np.hypot(lon - a[0] - s * d[0], lat - a[1] - s * d[1])
                larg = a[2] + (b[2] - a[2]) * s
                p = a[3] + (b[3] - a[3]) * s
                # Paredes íngremes e recortadas, fundo quase plano.
                f = p * (1 - suave(dist / larg + tr * 0.10, 0.62, 1.22))
                fundo = np.maximum(fundo, f)
        # A foto ajuda a achar a parede: dentro do cânion, o que é mais escuro é mais fundo.
        rec = cor[y0:y1, x0:x1]
        foto = relevo_da_foto(rec, 1.2, 60, 0.10)
        alt = relevo_da_foto(cor, 1.2, 24, 0.12) * 0.10
        alt[y0:y1, x0:x1] += (foto - 0.5) * 0.10
        base = np.full((h, w), 0.80, np.float32)
        base[y0:y1, x0:x1] -= 0.72 * cv2.GaussianBlur(fundo, (0, 0), 1.0) * (1 - 0.18 * (foto - 0.5))
        alt = base + alt
        c = cor.astype(np.float32) / 255
        cinza = c.mean(2, keepdims=True)
        c = np.clip(np.maximum(cinza + (c - cinza) * 0.80, 0) ** 1.35 * np.array([1.22, 1.16, 1.12], np.float32), 0, 1)
        # Névoa clara no fundo do cânion.
        n = cv2.GaussianBlur(fundo, (0, 0), 6)[..., None] * 0.10
        c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - n) + np.array([.80, .56, .40], np.float32) * n
        self.marte = Corpo((c * 255).astype(np.uint8), alt=alt.astype(np.float32), relevo=0.0115, detalhe=0.016,
                           ambiente=0.030, macio=0.02, granulado=0.10, luz=(1.18, 1.10, 1.0))
        r = np.random.default_rng(8)
        d = np.array([direcao(a, b) for a, b in zip(r.uniform(-115, -35, 2600), r.uniform(-28, 14, 2600))])
        self.poeira = d * (1 + r.uniform(0.03, 1.6, (2600, 1)) ** 1.5)
        self.tam = r.lognormal(0, 0.5, 2600) * 0.00055

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:], cima=prumo(voo[:3], 1.5, 0.30))
        m.corpo(self.marte, SOL)
        m.suavizar_bordas()
        m.atmosfera(self.marte, SOL, [1.0, 0.62, 0.40], 0.010, 0.30, 0.30)
        m.fundo()
        m.particulas(self.poeira + 0.004 * np.sin(2 * np.pi * fase + np.arange(2600))[:, None], self.tam, 0.35,
                     [1.0, 0.82, 0.62], foco=0.12)
        return m.terminar(n, 1.12)
