"""O Sol e muitas Terras, na escala certa: o Sol tem 109 vezes a largura da Terra."""
import numpy as np
from mundo import Corpo, direcao, girar, suave, unitario

R_T = 1 / 109.2
VOO = [
    (0.0, (0.5, 0.35, 4.6), (0.0, 0.08, 0.0)),
    (1.25, (-1.5, 0.25, 3.0), (0.0, 0.0, 0.4)),
    (1.55, (-0.80, 0.045, 1.20), (0.0, 0.0, 1.02)),
    (1.9, (-0.10, 0.10, 1.34), (0.75, 0.0, 0.95)),
    (2.3, (0.6, 0.45, 2.6), (0.0, 0.05, 0.3)),
    (2.9, (1.7, 0.55, 2.2), (0.0, 0.1, 0.0)),
    (3.6, (0.75, 0.50, 1.25), (-0.35, 0.35, 0.55)),
    (4.4, (-0.55, 0.65, 2.4), (0.0, 0.15, 0.0)),
    (5.4, (-0.7, 0.2, 5.6), (0.0, 0.0, 0.0)),
    (6.4, (0.1, 0.3, 5.0), (0.0, 0.05, 0.0)),
]


class Cena:
    def __init__(self, m):
        c = m.mapa("sol", 8192).astype(np.float32) / 255
        c = np.clip(c ** 1.25 * np.array([1.25, 1.12, 0.95], np.float32), 0, 1)
        self.sol = Corpo((c * 255).astype(np.uint8), proprio=1.25, borda=0.50, granulado=0.17)
        self.terra = Corpo(m.terra(2048), raio=R_T, ambiente=0.10, macio=0.35)
        # Fila de 109 Terras na frente do Sol, de ponta a ponta.
        x = (np.arange(109) - 54) * 2 * R_T
        self.fila = np.stack([x, np.zeros(109), np.full(109, 1.0 + 1.6 * R_T)], 1)
        r = np.random.default_rng(5)
        n = 1500
        self.az, self.incl = r.uniform(0, 2 * np.pi, n), r.normal(0, 0.55, n)
        self.nasce, self.voltas = r.random(n), r.integers(3, 6, n)
        self.longe = r.uniform(2.0, 3.6, n)
        # Arcos de plasma presos no campo magnético: pontos ao longo de curvas que saem e voltam ao chão.
        p, t, f = [], [], []
        for lon, lat, larg, alto in [(-62, 24, .16, .13), (70, -20, .20, .17), (18, 34, .13, .10), (-20, -30, .15, .11),
                                     (38, 36, .10, .12), (150, 10, .2, .16), (-130, -15, .2, .15), (88, 26, .18, .15), (-88, 6, .16, .14)]:
            c0 = direcao(lon, lat)
            e = unitario(np.cross(c0, r.normal(size=3)))
            g = np.cross(c0, e)
            for _ in range(70):
                s = r.random(110)
                l1, a1 = larg * r.uniform(.8, 1.1), alto * r.uniform(.75, 1.1)
                w = r.normal(0, .010)
                arco = np.sin(np.pi * s)
                p.append(c0 + e * ((s - .5) * l1)[:, None] + g * (w + r.normal(0, .022) * arco)[:, None] + c0 * (a1 * arco - .01)[:, None])
                t.append(s)
                f.append(np.full(110, r.uniform(.4, 1)))
        self.arcos, self.s, self.forca = np.concatenate(p), np.concatenate(t), np.concatenate(f)

    def terras(self, m, pos, quais, giro):
        """Desenha das mais perto para as mais longe; cada uma recebe luz do Sol e um pouco da câmera."""
        d = np.linalg.norm(pos - m.q[:3], axis=1)
        for i in np.argsort(d):
            if d[i] < R_T * 1.5:
                continue
            self.terra.centro = pos[i]
            self.terra.rot = girar([0.3, 1, 0], giro + 57 * quais[i])
            sol = unitario(-pos[i])
            # Luz de apoio, para se ver o rosto da Terra contra o Sol.
            cam = unitario(m.q[:3] - pos[i])
            m.corpo(self.terra, unitario(sol * 0.55 + cam + np.array([-.25, .35, 0])))

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:])
        self.sol.rot = girar([0.1, 1, 0], 26 * np.sin(2 * np.pi * fase))
        m.corpo(self.sol, [0, 1, 0])
        fila = float(suave(k, 0.75, 1.75))
        some = float(suave(k, 1.95, 2.35))
        if 0 < fila and some < 1:
            q = np.arange(109)
            ok = q < 109 * fila * 1.001
            p = self.fila.copy()
            # Depois da contagem, elas caem no Sol.
            p[:, 2] -= some * 0.35
            self.terras(m, p[ok], q[ok], 360 * fase * 2)
        chuva = float(suave(k, 1.95, 2.4) * (1 - suave(k, 3.3, 3.9)))
        if chuva > 0:
            s = (self.nasce + fase * self.voltas) % 1
            r = self.longe * (1 - s) ** 0.8 + 0.9 * s
            a = self.az + 2.2 * s
            p = np.stack([np.cos(a) * r, np.sin(self.incl) * r * 0.8, np.sin(a) * r], 1)
            ok = (np.arange(len(p)) < len(p) * chuva) & (np.linalg.norm(p, axis=1) > 1 - R_T)
            self.terras(m, p[ok], np.arange(len(p))[ok], 360 * fase * 2)
        m.suavizar_bordas()
        # Coroa: brilho que cai com a distância; no plano do céu, sem lado escuro.
        lado = unitario(m.q[:3])
        m.atmosfera(self.sol, lado * 3, [1.0, 0.42, 0.10], 0.035, 0.85, 0.0)
        m.atmosfera(self.sol, lado * 3, [1.0, 0.36, 0.10], 0.16, 0.16, 0.0)
        m.fundo()
        R = self.sol.rot.T
        onda = 0.45 + 0.55 * np.sin(2 * np.pi * (self.s * 3 - fase * 12)) ** 2
        m.particulas(self.arcos @ R.T, 0.0055, 0.022 * self.forca * onda, [1.0, 0.45, 0.14], desfoque=0)
        return m.terminar(n, 1.0, 1.0, 0.8)
