"""A Lua, com o relevo medido pela sonda LRO, e a Terra ao fundo."""
import cv2
import numpy as np
from mundo import Corpo, direcao, girar, relevo_da_foto, suave, unitario

SOL = unitario([-0.62, 0.34, 0.72])
APOLLO_11 = direcao(23.47, 0.67)
# (cena.fração, câmera, alvo). Unidade: raio da Lua. A Terra fica atrás da câmera ou ao fundo, conforme o voo.
TERRA = np.array([9.0, 3.4, -34.0])
VOO = [
    (0.0, (-0.6, 0.25, 4.9), (0.0, 0.05, 0.0)),
    (1.2, (-2.3, 0.50, 3.3), (0.1, 0.10, 0.0)),
    (2.3, (-1.75, 0.35, 1.05), (0.55, 0.25, -0.75)),
    (3.1, (-0.55, 0.55, 1.75), (0.36, 0.05, 0.75)),
    (3.75, (0.20, 0.42, 1.62), (0.42, 0.06, 0.90)),
    (4.3, (1.10, 0.75, 1.90), (0.30, 0.15, 0.0)),
    (5.2, (0.10, 0.90, 4.6), (0.25, 0.30, 0.0)),
    (6.2, (0.0, 0.40, 5.4), (0.0, 0.10, 0.0)),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("lua", 8192)
        alt = m.mapa("relevo_lua", 8192)[..., 0].astype(np.float32) / 161
        # O mapa de altitude tem 256 degraus; a foto completa as crateras pequenas.
        alt = cv2.GaussianBlur(alt, (0, 0), 1.6) + (relevo_da_foto(cor, 1.0, 16) - 0.5) * 0.035
        c = cor.astype(np.float32) / 255
        cor = np.clip(c ** 1.5 * 1.35 * np.array([1.03, 1.0, 0.95]), 0, 1) * 255
        self.lua = Corpo(cor.astype(np.uint8), alt=alt, relevo=0.022, detalhe=0.010, ambiente=0.010, granulado=0.10)
        self.terra = Corpo(m.terra(), raio=3.67, centro=TERRA, ambiente=0.004, macio=0.06, borda=0.25)
        r = np.random.default_rng(4)
        self.poeira = r.uniform(-1, 1, (1800, 3)) * [4, 3, 5] + [0, 0, 2.0]
        self.poeira = self.poeira[np.linalg.norm(self.poeira, axis=1) > 1.05]
        self.tam = r.lognormal(0, 0.5, len(self.poeira)) * 0.0011

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:])
        self.terra.rot = girar([0.2, 1, 0.1], 360 * fase + 40)
        m.corpo(self.lua, SOL)
        m.corpo(self.terra, SOL)
        m.suavizar_bordas()
        m.atmosfera(self.terra, SOL, [0.25, 0.55, 1.0], 0.012, 0.8, 0.5)
        m.fundo()
        m.particulas(self.poeira + 0.06 * np.sin(2 * np.pi * fase + np.arange(len(self.poeira)))[:, None],
                     self.tam, 0.35, [0.9, 0.95, 1.0])
        # Laser que sai da Terra e volta do espelho da Apollo 11.
        liga = float(suave(k, 3.35, 3.5) * (1 - suave(k, 3.9, 3.99)))
        if liga > 0:
            p = APOLLO_11 * 1.012
            fim = np.array([2.6, 3.2, 9.0])
            s = np.linspace(0, 1, 2600)[:, None] ** 1.6
            pulso = 0.35 + 0.65 * np.exp(-((((s[:, 0] ** 0.5) * 3 - 12 * (k - 3.35) * 2) % 1) - 0.5) ** 2 / 0.02)
            m.particulas(p + (fim - p) * s, 0.0016, 0.5 * liga * pulso, [0.25, 1.0, 0.45], desfoque=0)
            m.particulas(p[None], 0.012, 1.6 * liga, [0.5, 1.0, 0.6], desfoque=0)
        return m.terminar(n, 1.15)
