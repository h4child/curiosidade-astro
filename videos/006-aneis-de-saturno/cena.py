"""Saturno: um mergulho do planeta inteiro até os blocos de gelo dentro dos anéis.

Unidade: raio de Saturno. A câmera desce em escala logarítmica até um ponto do anel B. Os blocos de gelo são
simulados e estão muito maiores que na vida real, para caberem na mesma viagem.
"""
import numpy as np
from mundo import Corpo, direcao, girar, niveis, suave, unitario
from nucleo import aneis

P = np.array([0.0, 0.0, 1.78])     # ponto do anel B onde a câmera entra
U = 2.0e-4                          # escala dos blocos
SOL = unitario([-0.62, 0.36, 0.70])
EIXO = np.array([0.0, 1.0, 0.0])
# (cena.fração, (log10 da distância até P, volta e altura em graus, quanto olha para Saturno, desvio lateral))
VOO = [
    (0.0, (0.70, 24.0, 17.0, 1.0, 0.0)),
    (1.2, (0.62, 6.0, 24.0, 0.8, 0.0)),
    (1.9, (0.10, -22.0, 25.0, 0.35, 0.0)),
    (2.4, (-1.3, -30.0, 22.0, 0.10, 0.0)),
    (2.9, (-2.75, -20.0, 12.0, 0.0, 0.0)),
    (3.4, (-2.95, 5.0, 7.0, 0.0, 0.0)),
    (3.9, (-2.90, 30.0, 6.0, 0.0, 0.0)),
    (4.5, (-2.60, 48.0, 2.2, 0.0, 0.0)),
    (4.95, (-1.9, 52.0, 9.0, 0.05, 0.0)),
    (5.4, (0.05, 46.0, 14.0, 0.55, 0.0)),
    (5.9, (0.66, 38.0, 13.0, 1.0, 0.0)),
    (6.5, (0.71, 30.0, 15.0, 1.0, 0.0)),
]


def pedra(semente, lado=512):
    """Bloco de gelo irregular: soma de ondas em 3D, sem emenda no mapa."""
    r = np.random.default_rng(semente)
    lon = (np.arange(lado * 2) + .5) / (lado * 2) * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(lado) + .5) / lado * np.pi
    lon, lat = np.meshgrid(lon, lat)
    p = np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], -1)
    h = np.zeros(p.shape[:2])
    for f, a, n in ((1.6, 1.0, 5), (3.6, .55, 7), (8, .30, 9), (18, .15, 12), (40, .07, 14)):
        for _ in range(n):
            h += a / np.sqrt(n) * np.sin(p @ (unitario(r.normal(size=3)) * f) + r.uniform(0, 6.28) + 0.8 * np.sin(p @ r.normal(size=3) * f * .5))
    # Lascas: cortes retos dão faces de bloco quebrado.
    h = (h - h.min()) / (h.max() - h.min())
    for _ in range(11):
        c = unitario(r.normal(size=3))
        q = p @ c
        corte = np.where(q > 0.35, r.uniform(1.02, 1.30) / np.maximum(q, .35) - 1, 9) / 0.55
        h = np.minimum(h, corte + 0.05 * h)
    h = np.clip(h, 0, 1).astype(np.float32)
    t = 0.80 + 0.22 * (h - h.mean()) + r.normal(0, .02, h.shape)
    cor = np.clip(t[..., None] * np.array([.93, .96, 1.0]) * 255, 0, 255).astype(np.uint8)
    return cor, h


class Cena:
    def __init__(self, m):
        c = m.mapa("saturno", 4096).astype(np.float32) / 255
        c = np.clip(c.mean(2, keepdims=True) + (c - c.mean(2, keepdims=True)) * 1.5, 0, 1) ** 1.9 * np.array([1.08, 1.0, 0.9])
        self.sat = Corpo((np.clip(c, 0, 1) * 255).astype(np.uint8), achat=0.902, ambiente=0.006, macio=0.05, borda=0.30)
        self.sat.anel, self.sat.faixa = m.aneis_de_saturno()
        self.pedras = []
        for s in range(6):
            c, h = pedra(s)
            self.pedras.append(Corpo(niveis(c, 6), alt=niveis(h, 6), relevo=0.55, ambiente=0.055, granulado=0.10))
        r = np.random.default_rng(21)
        n = 30000
        lado = 110.0
        self.pos = np.stack([r.uniform(-lado, lado, n), r.normal(0, 0.95, n), r.uniform(-lado, lado, n)], 1)
        self.raio = np.clip(r.lognormal(-2.2, 0.75, n), 0.02, 1.0)
        self.tipo, self.eixo = r.integers(0, 6, n), np.array([unitario(v) for v in r.normal(size=(n, 3))])
        self.gira, self.fase = r.integers(-3, 4, n), r.uniform(0, 360, n)
        self.po = np.stack([r.uniform(-30, 30, 9000), r.normal(0, 1.5, 9000), r.uniform(-30, 30, 9000)], 1)

    def desenhar(self, m, voo, fase, k, n):
        lg, az, el, w, _ = voo
        d = 10.0 ** lg
        pos = P + d * direcao(az, el)
        # De longe olha para Saturno; de perto, um pouco além do ponto P, com o planeta no horizonte.
        alvo = P * (1 - w) + np.array([0, 0, 0.10]) * w
        perto = float(1 - suave(lg, -2.4, -1.0))
        olhar = unitario(alvo - pos) * (1 - 0.55 * perto) + unitario(-P + [0, 0.18, 0]) * 0.55 * perto
        m.comecar(pos, pos + unitario(olhar), 1700 - 350 * perto)
        self.sat.rot = girar(EIXO, 360 * fase * 2)
        m.corpo(self.sat, SOL)
        m.fundo()
        mostra = float(1 - suave(lg, -1.7, -0.9))
        aneis(m.q, self.sat.centro, 1.0, EIXO, self.sat.anel, self.sat.faixa, SOL, 0.902, m.fino, 60 * U * mostra, 1.0, m.img, m.prof)
        if mostra > 0:
            # Dentro do anel, tudo anda junto; os blocos só balançam e giram.
            c = P + U * (self.pos + 0.25 * np.sin(2 * np.pi * (fase * 2 + self.fase / 360))[:, None] * self.eixo)
            v = c - m.q[:3]
            z = v @ m.q[3:6]
            dist = np.linalg.norm(v, axis=1)
            px = m.q[12] * self.raio * U / np.maximum(z, 1e-9)
            # Tira os blocos que ficariam colados na lente.
            livre = dist > U * (self.raio * 1.6 + 0.9)
            grande = np.nonzero((z > 0) & (px > 2.2) & livre)[0]
            for i in grande[np.argsort(z[grande])]:
                p = self.pedras[self.tipo[i]]
                p.centro, p.raio = c[i], self.raio[i] * U * 0.8
                p.rot = girar(self.eixo[i], self.fase[i] + 360 * self.gira[i] * fase * 2)
                m.corpo(p, SOL)
            m.suavizar_bordas()
            some = np.clip((110 - np.max(np.abs(self.pos), 1)) / 25, 0, 1)
            q = (z > 0) & (px <= 2.2)
            m.particulas(c[q], self.raio[q] * U, 0.75 * mostra * some[q], [.93, .96, 1.0], foco=1, desfoque=0)
            m.particulas(P + U * self.po, 0.010 * U, 0.45 * mostra, [.95, .97, 1.0], foco=1.2 * U, desfoque=0.12)
        # Chuva de gelo: grãos que saem da borda de dentro do anel e caem em Saturno.
        cai = float(suave(k, 5.0, 5.4) * (1 - suave(k, 5.9, 6.2)))
        if cai > 0:
            r = np.random.default_rng(3)
            q = 9000
            s = (r.random(q) + fase * r.integers(5, 9, q)) % 1
            a = r.uniform(-np.pi, np.pi, q) + 0.5 * s
            lat = np.radians(38) * s ** 1.3 * np.where(r.random(q) < .5, -1, 1)
            ra = 1.50 - 0.52 * s ** 1.2
            p = np.stack([np.sin(a) * np.cos(lat), np.sin(lat), np.cos(a) * np.cos(lat)], 1) * ra[:, None]
            m.particulas(p, 0.0016, 0.5 * cai * np.sin(np.pi * s) ** .5, [.75, .88, 1.0], desfoque=0)
        return m.terminar(n, 1.08)
