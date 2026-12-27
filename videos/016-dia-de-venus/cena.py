"""Vênus: por cima as nuvens, por baixo o chão visto pelo radar da sonda Magellan. O Sol aparece ao fundo."""
import cv2
import numpy as np
from mundo import Corpo, borrar, girar, prumo, relevo_da_foto, suave, unitario

SOL = unitario([-0.62, 0.16, -0.77])
VOO = [
    (0.0, (-3.4, 0.5, 2.9), (0.0, 0.05, 0.0)),
    (1.3, (-3.3, 0.7, 0.9), (0.0, 0.0, 0.0)),
    (2.2, (0.9, 0.55, 3.6), (-0.42, 0.10, 0.0)),
    (3.2, (-2.6, 0.9, 2.2), (0.0, 0.05, 0.0)),
    (3.95, (0.55, 0.60, 2.7), (-0.40, 0.22, 0.0)),
    (4.45, (0.15, 0.62, 1.95), (-0.62, 0.40, -0.1)),
    (5.05, (-1.55, 0.45, 1.05), (-0.55, 0.10, -0.1)),
    (5.65, (-1.32, 0.05, -0.25), (-0.55, 0.05, -0.95)),
    (6.4, (-2.9, 0.35, 1.6), (0.0, 0.05, 0.0)),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("venus", 8192)
        alt = relevo_da_foto(cor, 1.6, 40, 0.13)
        c = cor.astype(np.float32) / 255
        c = np.clip(c ** 1.35 * np.array([1.35, 1.12, 0.92], np.float32), 0, 1)
        self.chao = Corpo((c * 255).astype(np.uint8), alt=alt, relevo=0.0095, detalhe=0.012, ambiente=0.05, macio=0.05,
                          granulado=0.10, luz=(1.1, 1.0, 0.86))
        n = m.mapa("nuvens_venus", 4096).astype(np.float32) / 255
        l = n.mean(2)
        l = borrar(l, 1)
        # Aumenta o contraste das nuvens, que na foto quase não aparece.
        viz = cv2.resize(borrar(cv2.resize(l, (512, 256), interpolation=cv2.INTER_AREA), 12), (4096, 2048))
        g = np.clip(0.74 + (l - viz) * 2.6 + (viz - viz.mean()) * 0.8, 0.2, 1)
        g = g[..., None]
        n = np.clip(g * np.array([1.0, 0.86, 0.60], np.float32), 0, 1)
        self.nuvem = Corpo((n * 255).astype(np.uint8), raio=1.022, alt=borrar(g[..., 0], 4), relevo=0.0018,
                           ambiente=0.028, macio=0.34, borda=0.22, luz=(1.35, 1.24, 1.05))
        s = m.mapa("sol", 2048)
        self.sol = Corpo(s, raio=5.0, centro=SOL * 95, proprio=3.2, borda=0.3)

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:], cima=prumo(voo[:3], 1.2, 0.25))
        # Gira ao contrário: visto com o norte para cima, o chão anda para a esquerda.
        giro = -360 * fase
        self.chao.rot = girar([0, 1, 0], giro + 35)
        # As nuvens dão a volta muito mais rápido que o chão.
        self.nuvem.rot = girar([0, 1, 0], giro * 4)
        abre = float(suave(k, 5.0, 5.25) * (1 - suave(k, 5.9, 6.3)))
        m.corpo(self.sol, SOL)
        if abre > 0:
            m.corpo(self.chao, SOL)
        if abre < 1:
            if abre > 0:
                m.prof[m.prof < 90] = 90   # a nuvem semitransparente cobre o chão
            m.corpo(self.nuvem, SOL, 1 - abre)
        m.suavizar_bordas()
        base = self.nuvem if abre < 0.5 else self.chao
        m.atmosfera(base, SOL, [1.0, 0.80, 0.48], 0.018, 1.0, 0.35)
        m.fundo()
        # Brilho do Sol em volta dele, quando nada o cobre.
        xy, z, ok = m.projetar(self.sol.centro[None])
        if len(z):
            m.particulas(np.repeat(self.sol.centro[None], 3, 0), np.array([5.5, 4.0, 3.0]), 0.12, [1.0, 0.8, 0.5], desfoque=0)
        return m.terminar(n, 1.12, 1.4)
