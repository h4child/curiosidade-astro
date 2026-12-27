"""Da câmera do celular às naves da NASA e de volta. Tudo flutua no espaço, e a câmera voa de um objeto para o outro.

As naves e a câmera antiga são modelos 3D da NASA; o celular, o chip e a cápsula foram desenhados aqui.
"""
import cv2
import numpy as np

from malha import Malha, abrir, caixa, haste, placa, tubo
from mundo import Corpo, girar, orientar, suave, unitario

SOL = unitario([0.62, 0.50, 0.60])
TERRA = np.array([-7.5, -3.0, -30.0])
SONDA = np.array([15.0, 1.5, -9.0])
SATURNO = np.array([21.0, 7.5, -48.0])
VELHA = np.array([30.0, 0.0, -2.0])
VOO = [
    (0.0, (-0.70, 0.35, 2.75), (-0.16, 0.12, 0.0)),
    (0.45, (-0.35, 0.62, 2.05), (-0.14, 0.30, 0.0)),
    (0.85, (0.30, 0.72, 1.55), (-0.14, 0.44, 0.0)),
    (1.02, (1.60, 1.00, 1.90), (1.60, 0.70, -1.5)),
    (1.2, (6.5, 2.0, 2.6), (10.0, 1.8, -8.0)),
    (1.5, (12.0, 1.6, -2.8), (15.2, 2.0, -9.8)),
    (1.85, (17.4, 1.9, -3.2), (16.0, 1.8, -9.8)),
    (2.12, (25.0, 1.5, 2.8), (27.6, 0.4, -4.0)),
    (2.35, (28.2, 1.2, 4.0), (29.9, 0.1, -2.0)),
    (2.7, (30.6, 0.9, 3.9), (30.0, 0.1, -2.0)),
    (3.1, (31.8, 0.7, 3.0), (30.0, 0.1, -2.0)),
    (3.5, (31.2, 0.5, 1.7), (30.0, 0.0, -2.0)),
    (3.9, (30.35, 0.42, -0.20), (30.0, 0.02, -2.0)),
    (4.2, (30.0, 0.60, 0.5), (30.0, 0.52, -2.0)),
    (4.75, (29.7, 0.70, 1.3), (30.0, 0.62, -2.0)),
    (5.15, (25.0, 2.2, 5.6), (24.0, 0.8, -3.0)),
    (5.45, (13.0, 2.0, 6.0), (9.0, 0.4, -4.0)),
    (5.72, (3.4, 0.9, 4.2), (1.0, 0.1, -1.0)),
    (6.3, (-0.9, 0.35, 3.2), (-0.05, 0.05, 0.0)),
]
FRENTE = girar([1, 0, 0], 90).T   # leva o eixo dos tubos (+Y) para +Z


def lente(r):
    m = tubo([(r, -.02), (r, .034), (r * .95, .040), (r * .84, .040), (r * .80, .020), (r * .80, .012)], 56, cor=(.62, .64, .70), metal=.9, aspereza=.25)
    m += tubo([(r * .80, .014), (r * .52, .008), (r * .50, .002)], 56, cor=(.03, .03, .035), metal=.2, aspereza=.35)
    # Vidro curvo, com o azul arroxeado das lentes de verdade.
    s = np.linspace(0, 1, 7)
    m += tubo([(r * .52 * np.cos(a), .004 + .016 * np.sin(a)) for a in s * np.pi / 2], 48, cor=(.05, .06, .20), metal=.75, aspereza=.10)
    return m.mover(rot=FRENTE)


def celular(tela):
    """Costas em +Z e tela em -Z. Sem marca."""
    m = placa(.78, 1.62, .085, .12, 10, .022, cor=(.10, .13, .20), metal=.35, aspereza=.32)
    m += placa(.385, .43, .035, .10, 8, .010, cor=(.13, .16, .24), metal=.4, aspereza=.28).mover((-.155, .55, .052))
    for x, y in ((-.245, .645), (-.245, .455), (-.065, .55)):
        m += lente(.080).mover((x, y, .070))
    m += tubo([(0, .004), (.022, .004), (.022, 0)], 24, cor=(1, .93, .75), proprio=.6).mover((-.060, .695, .070), FRENTE)
    m += tubo([(0, .004), (.013, .004), (.013, 0)], 20, cor=(.02, .02, .02)).mover((-.060, .420, .070), FRENTE)
    m += caixa((.012, .16, .030), cor=(.3, .33, .4), metal=.8).mover((.392, .28, 0))
    a, b, z = .355, .775, -.0435
    c = np.array([(a, -b, z), (-a, -b, z), (-a, b, z), (a, b, z)])
    u = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])
    m += Malha(c[[[0, 1, 2], [0, 2, 3]]], (1, 1, 1), proprio=.5, uv=u[[[0, 1, 2], [0, 2, 3]]], tex=tela)
    return m


def sensor_da_camera():
    """O chip: uma placa preta com contatos dourados e, no meio, a grade de pontos que enxergam a luz."""
    n = 26
    x = np.zeros((n * 16, n * 16, 3), np.uint8)
    for j in range(n):
        for i in range(n):
            c = (60, 200, 90) if (i + j) % 2 else ((225, 60, 60) if j % 2 else (60, 110, 240))
            x[j * 16 + 2:j * 16 + 14, i * 16 + 2:i * 16 + 14] = c
    m = placa(.80, .80, .07, .03, 3, .008, cor=(.025, .027, .032), aspereza=.35)
    m += placa(.60, .60, .02, .015, 3, cor=(.55, .45, .22), metal=.85, aspereza=.3).mover((0, 0, .036))
    c = np.array([(-.25, -.25, .0475), (.25, -.25, .0475), (.25, .25, .0475), (-.25, .25, .0475)])
    u = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])
    m += Malha(c[[[0, 1, 2], [0, 2, 3]]], (.55, .55, .55), proprio=.55, metal=.5, aspereza=.18, uv=u[[[0, 1, 2], [0, 2, 3]]], tex=x)
    for k in range(14):
        p = -.34 + k * .68 / 13
        for r in range(4):
            m += caixa((.028, .075, .02), cor=(1.0, .74, .28), metal=.9, aspereza=.25).mover((p, .425, -.012)).mover(rot=girar([0, 0, 1], 90 * r))
    for k in range(9):
        for r in range(4):
            m += haste((-.24 + k * .06, .275, .047), (-.27 + k * .0675, .36, .036), .004, 5, cor=(1, .8, .35), metal=.9).mover(rot=girar([0, 0, 1], 90 * r))
    return m


def chip_simples():
    m = placa(.8, .8, .07, .03, 1, cor=(.03, .032, .04), aspereza=.35)
    m += caixa((.60, .60, .02), cor=(.60, .48, .22), metal=.8, aspereza=.3).mover((0, 0, .036))
    m += caixa((.50, .50, .01), cor=(.18, .42, .95), proprio=.35, metal=.6, aspereza=.15).mover((0, 0, .046))
    return m


def capsula():
    """Cápsula com câmera, dessas que o paciente engole."""
    a = np.linspace(0, np.pi / 2, 9)
    m = tubo([(0, -.5)] + [(.2 * np.sin(t), -.3 - .2 * np.cos(t)) for t in a[1:]] + [(.2, .16)], 48, cor=(.92, .93, .95), aspereza=.22)
    m += tubo([(.204, .10), (.204, .17)], 48, cor=(.15, .55, .95), aspereza=.3)
    m += tubo([(.185, .16), (0, .16)], 48, cor=(.05, .05, .06), aspereza=.5)
    m += tubo([(.07, .16), (.07, .25), (.05, .25), (.045, .22), (0, .235)], 32, cor=(.12, .13, .22), metal=.7, aspereza=.15)
    for k in range(6):
        t = k * np.pi / 3
        m += tubo([(0, .035), (.022, .02), (.022, 0)], 12, cor=(1, .96, .85), proprio=6).mover((np.cos(t) * .125, .16, np.sin(t) * .125))
    return m


class Cena:
    def __init__(self, m):
        t = m.terra(4096)
        self.terra = Corpo(t, raio=9.0, centro=TERRA, ambiente=0.004, macio=0.06, borda=0.2, luz=(1.25, 1.2, 1.15))
        # A tela mostra o Brasil visto do espaço.
        y, x = int((90 + 12) / 180 * 2048), int((180 - 52) / 360 * 4096)
        tela = cv2.resize(t[y - 330:y + 330, x - 152:x + 152], (608, 1320), interpolation=cv2.INTER_CUBIC)
        self.celular, self.chip, self.simples, self.capsula = celular(np.ascontiguousarray(tela)), sensor_da_camera(), chip_simples(), capsula()
        d = m.npm / "nasa-3d-resources/3D Models"
        self.sonda = abrir(d / "Cassini-Huygens (A)/Cassini-Huygens (A).glb").mover(escala=5.2)
        velha = abrir(d / "Wide Field Planetary Camera/Wide Field Planetary Camera.glb", metal=.35, aspereza=.42).mover(escala=2.3)
        velha.cor *= [.92, .90, .84]
        self.velha = velha
        c = m.mapa("saturno", 4096).astype(np.float32) / 255
        c = np.clip(c.mean(2, keepdims=True) + (c - c.mean(2, keepdims=True)) * 1.5, 0, 1) ** 1.9 * np.array([1.08, 1.0, 0.9])
        self.sat = Corpo((np.clip(c, 0, 1) * 255).astype(np.uint8), raio=6.5, centro=SATURNO, achat=0.902, ambiente=0.006, macio=0.05, borda=0.30)
        self.sat.anel, self.sat.faixa = m.aneis_de_saturno()
        self.sat.rot = girar([1, 0, .4], 24)
        r = np.random.default_rng(6)
        n = 420
        s = np.sort(r.random(n))
        eixo = VELHA * (1 - s)[:, None] + np.array([-2.0, 0, -2.0]) * s[:, None]
        a, q = r.uniform(0, 6.283, n), 1.3 + 7 * r.random(n) ** 1.2
        self.nuvem = eixo + np.stack([np.zeros(n), np.sin(a) * q * .8, np.cos(a) * q], 1)
        self.quando, self.eixos, self.voltas = s, r.normal(size=(n, 3)), r.integers(2, 6, n)
        self.longe = r.normal(size=(6000, 3)) * [16, 7, 9] + [12, 0, -6]
        self.longe_t = r.random(6000)
        self.po = r.uniform(-1, 1, (3000, 3)) * [22, 6, 9] + [14, 0, 0]
        self.calor = r.random((900, 4))

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:])
        self.terra.rot = orientar(voo[:3] - TERRA, -40 + 50 * np.sin(2 * np.pi * (fase - .06)), 5)
        m.corpo(self.terra, SOL)
        m.corpo(self.sat, SOL)
        m.suavizar_bordas()
        m.atmosfera(self.terra, SOL, [0.25, 0.55, 1.0], 0.014, 0.9, 0.5)
        m.fundo()
        from nucleo import aneis
        aneis(m.q, SATURNO, 6.5, self.sat.rot[1], self.sat.anel, self.sat.faixa, SOL, .902, m.fino, 1e-3, 1.0, m.img, m.prof)
        luz = dict(luz=(1.9, 1.85, 1.75), ceu=(.10, .12, .18), chao=(.035, .04, .06))
        m.particulas(self.po + .05 * np.sin(2 * np.pi * fase * 2 + np.arange(3000))[:, None], .0035, .35, [.8, .9, 1.0], foco=2.5)
        if k < 1.7 or k > 5.2:
            g = girar([0, 1, 0], 10 * np.sin(2 * np.pi * fase * 2) + 14) @ girar([1, 0, 0], 5 * np.sin(2 * np.pi * fase * 3))
            # Mais no fim, o celular dá uma volta e mostra a tela.
            g = girar([0, 1, 0], 360 * float(suave(k, 5.55, 6.35))) @ g
            self.celular.mover((0, .03 * np.sin(2 * np.pi * fase * 4), 0), g).desenhar(m, SOL, **luz)
            for c, d in ((.09, .10), (.65, .10)):
                f = float(np.exp(-max(0, k - c) / .045) * (k >= c))
                if f > .02:
                    m.particulas((np.array([[-.060, .695, .10]]) @ g.T), .10, 7 * f, [1, .95, .85], desfoque=0)
                    m.particulas((np.array([[-.060, .695, .10]]) @ g.T), .9, 1.0 * f, [1, .95, .85], desfoque=0)
        if .85 < k < 2.4:
            self.sonda.mover(SONDA, girar([0, 1, 0], 200 + 50 * (k - 1)) @ girar([0, 0, 1], 18)).desenhar(m, SOL, **luz)
        if 1.7 < k < 5.3:
            self.ideia(m, k, fase, luz)
        if k > 5.02:
            self.multidao(m, k, fase, luz)
        return m.terminar(n, 1.08, 1.0, .72)

    def ideia(self, m, k, fase, luz):
        # A câmera antiga encolhe até caber num chip: da palavra "colocar" até a palavra "chip".
        q = float(suave(k, 3.50, 3.84))
        gira = girar([0, 1, 0], 40 * (k - 2) + 42 + 900 * q ** 2) @ girar([1, 0, 0], 14)
        if q < .995:
            self.velha.mover(VELHA, gira, (1 - q) + .06).desenhar(m, SOL, **luz)
            quente = float(suave(k, 2.45, 2.6) * (1 - suave(k, 3.4, 3.6)))
            if quente > 0:
                # Calor e energia escapando dela.
                s = (self.calor[:, 0] + fase * 14) % 1
                a = self.calor[:, 1] * 6.283
                r = .5 + 1.3 * s
                p = VELHA + np.stack([np.cos(a) * r, (self.calor[:, 2] - .5) * 1.3 + .8 * s, np.sin(a) * r], 1)
                m.particulas(p, .018 + .03 * s, .5 * quente * (1 - s), [1.0, .32, .08], desfoque=0)
        else:
            q = 1.0
        nasce = float(suave(k, 3.80, 3.88))
        if nasce > 0:
            self.chip.mover(VELHA, girar([1, 0, 0], -16).T @ girar([0, 1, 0], 10 * np.sin((k - 3.9) * 4)), nasce).desenhar(m, SOL, **luz)
            f = float(np.exp(-((k - 3.85) / .035) ** 2))
            m.particulas(VELHA[None] + [0, 0, .2], .5, 2.6 * f, [.6, .8, 1.0], desfoque=0)
        if 4.0 < k < 5.2:
            # Cem lâmpadas acesas; de "cem" até "menos" elas se apagam, e sobra uma.
            surge = suave(k, 4.06, 4.22) * (1 - suave(k, 5.0, 5.15))
            apaga = suave(k, 4.50, 4.72) * 99.5
            g = None
            for i in range(100):
                x, y = i % 10, i // 10
                acesa = (i * 37 % 100) >= apaga or (i * 37 % 100) == 99
                c = (1.0, .66, .18) if acesa else (.10, .11, .14)
                p = caixa((.085, .085, .05), cor=c, proprio=2.2 if acesa else .05, aspereza=.3).mover(
                    VELHA + [(x - 4.5) * .118, .70 + y * .118, -.35], None, max(.001, float(surge)))
                g = p if g is None else g + p
            g.desenhar(m, SOL, **luz)

    def multidao(self, m, k, fase, luz):
        """Um chip vira milhares, da palavra "sete" em diante."""
        q = suave(k, 5.08, 5.40) * 1.05
        some = 1 - float(suave(k, 6.45, 6.95))
        g = []
        d = np.linalg.norm(self.nuvem - m.q[:3], axis=1)
        frente = (self.nuvem - m.q[:3]) @ m.q[3:6] > 0
        for i in np.nonzero((self.quando < q) & (d > 1.3) & (d < 26) & frente)[0]:
            t = min(1.0, (q - self.quando[i]) * 9) * some
            if t > .02:
                g.append(self.simples.mover(self.nuvem[i], girar(self.eixos[i], 360 * fase * self.voltas[i] + 77 * i), .62 * t))
        if g:
            r = object.__new__(Malha)
            for c in ("tri", "nor", "uv", "cor", "mat"):
                setattr(r, c, np.concatenate([getattr(x, c) for x in g]))
            r.tex = None
            r.desenhar(m, SOL, **luz)
        b = .8 * np.clip((q - self.longe_t) * 8, 0, 1) * some
        m.particulas(self.longe, .016, b, [.35, .62, 1.0], desfoque=0)
        c = float(suave(k, 5.58, 5.66) * (1 - suave(k, 5.93, 6.02)))
        if c > 0:
            # A cápsula passa na frente da câmera.
            t = suave(k, 5.56, 6.02)
            e = m.q
            p = e[:3] + e[3:6] * 2.2 + e[6:9] * (.75 - 1.05 * t) + e[9:12] * (-.10 + .16 * t)
            b = np.stack([e[6:9], e[9:12], -e[3:6]], 1)
            self.capsula.mover(p, b @ girar([0, 0, 1], 50 - 70 * t) @ girar([1, 0, 0], 58).T @ girar([0, 1, 0], 90 * t), .62 * c).desenhar(m, SOL, **luz)
