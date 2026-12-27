"""Uma nave que desce até o polo sul da Lua. São dois lugares: a órbita e o chão; a passagem fica escondida na poeira.

Unidade: 2 metros, o tamanho da nave. A Lua e a Terra estão muito mais perto e menores que na escala certa.
"""
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

from malha import Malha, caixa, haste, manta, placa, tubo
from mundo import Corpo, girar, orientar, relevo_da_foto, suave, unitario

SOL_E = unitario([0.70, 0.42, 0.62])
SOL_C = unitario([0.80, 0.24, 0.42])
DESCE, SOBE = 3.44, 5.78
TERRA = np.array([-5.5, 8.5, -34.0])
MOEDAS = np.array([8.0, -.6, -1.0])
VOO = [
    (0.0, (-1.5, 0.85, 4.6), (0.05, 0.1, 0.0)),
    (0.95, (1.4, 0.75, 4.1), (-0.05, 0.25, 0.0)),
    (1.5, (2.3, 0.3, 4.3), (-0.75, 1.1, -3.0)),
    (1.95, (4.6, 1.3, 5.2), (3.4, 0.4, -0.5)),
    (2.4, (6.8, 1.0, 4.6), (7.6, 0.45, -1.0)),
    (2.9, (9.6, 1.9, 5.2), (8.1, 0.75, -1.0)),
    (3.15, (4.6, 3.6, 4.4), (0.4, -1.0, -1.0)),
    (3.44, (1.0, 5.0, 2.6), (0.0, -2.5, -1.2)),
    (4.6, (0.0, 3.0, 5.0), (0.0, 0.0, 0.0)),
    (5.78, (-2.8, 1.8, 4.8), (0.0, 0.2, 0.0)),
    (6.4, (-2.4, 1.2, 4.9), (0.0, 0.15, 0.0)),
]
VOO_C = [
    (3.44, (2.8, 5.5, 5.8), (0.0, 4.0, 0.0)),
    (3.62, (2.9, 1.6, 4.9), (0.0, 1.5, 0.0)),
    (3.85, (2.2, 0.85, 4.4), (0.0, 0.55, 0.0)),
    (4.12, (0.4, 1.3, 4.6), (-3.5, 1.4, -8.0)),
    (4.45, (-0.6, 1.8, 3.6), (-7.0, 3.6, -20.0)),
    (4.85, (-0.7, 1.9, 3.7), (-6.6, 2.0, -20.0)),
    (5.15, (0.6, 1.5, 5.8), (0.0, 1.0, -0.2)),
    (5.55, (-0.5, 1.2, 6.2), (0.0, 1.05, -0.2)),
    (5.78, (-2.2, 3.8, 6.4), (0.0, 1.6, 0.0)),
]
OURO = dict(cor=(.98, .66, .20), metal=.85, aspereza=.36)


def nave():
    """Nave de pouso parecida com a Vikram, com o fundo dos pés em y=0."""
    m = manta((1.0, .52, 1.0), 2, **OURO).mover((0, .68, 0))
    m += manta((.80, .10, .80), 5, cor=(.75, .75, .78), metal=.8, aspereza=.4).mover((0, .38, 0))
    m += caixa((1.04, .03, 1.04), cor=(.75, .76, .78), metal=.5).mover((0, .95, 0))
    painel = placa(.92, .56, .02, .02, 3, cor=(.03, .06, .20), metal=.3, aspereza=.2)
    for i in range(9):
        painel += caixa((.006, .56, .024), cor=(.55, .6, .7), metal=.5).mover((-.40 + i * .1, 0, 0))
    for i in range(5):
        painel += caixa((.92, .006, .024), cor=(.55, .6, .7), metal=.5).mover((0, -.22 + i * .11, 0))
    for g in (0, 90, 270):
        m += painel.mover(rot=girar([1, 0, 0], 14)).mover((0, .72, .575)).mover(rot=girar([0, 1, 0], g))
    for sx in (-1, 1):
        for sz in (-1, 1):
            pe = np.array([sx * .86, .03, sz * .86])
            m += haste((sx * .44, .62, sz * .44), pe, .030, 12, cor=(.82, .82, .84), metal=.6)
            m += haste((sx * .16, .40, sz * .46), pe + [0, .16, 0], .015, 8, cor=(.7, .7, .7), metal=.6)
            m += haste((sx * .46, .40, sz * .16), pe + [0, .16, 0], .015, 8, cor=(.7, .7, .7), metal=.6)
            m += tubo([(0, -.03), (.10, -.03), (.13, .015), (.05, .035), (0, .035)], 24, **OURO).mover(pe)
            m += tubo([(.075, -.13), (.055, -.06), (.03, 0), (0, 0)], 20, cor=(.35, .32, .30), metal=.8, aspereza=.4).mover((sx * .22, .34, sz * .22))
    m += tubo([(0, 0), (.09, 0), (.09, .09), (0, .09)], 24, cor=(.9, .9, .9)).mover((.25, .96, .2))
    m += haste((-.3, .96, -.25), (-.3, 1.35, -.25), .012, 8, cor=(.85, .85, .85))
    m += tubo([(0, 0), (.05, .012), (.13, .07)], 28, cor=(.92, .92, .92)).mover((-.3, 1.33, -.25))
    m += caixa((.2, .13, .2), cor=(.85, .85, .86)).mover((-.12, 1.02, .25))
    m += tubo([(0, 0), (.035, 0), (.035, .08), (.028, .08), (0, .06)], 16, cor=(.1, .1, .12), aspereza=.2).mover((.1, .96, -.3))
    return m


def carrinho():
    m = manta((.40, .11, .30), 7, 5, **OURO).mover((0, .19, 0))
    m += placa(.40, .26, .012, .01, 2, cor=(.04, .07, .22), metal=.3, aspereza=.2).mover((0, .36, -.14), girar([1, 0, 0], 25))
    for x in (-.17, 0, .17):
        for z in (-1, 1):
            m += tubo([(0, -.03), (.065, -.03), (.065, .03), (0, .03)], 20, cor=(.6, .6, .62), metal=.6).mover((x, .065, z * .19), girar([1, 0, 0], 90))
    for z in (-.05, .05):
        m += haste((.17, .24, z), (.17, .33, z), .010, 6, cor=(.8, .8, .8))
    return m


def bandeiras():
    """URSS, Estados Unidos, China e Índia num mapa só."""
    h, w = 400, 600
    x = np.zeros((h * 4, w, 3), np.uint8)

    def estrela(q, c, r, cor, g=-90):
        a = np.radians(g + np.arange(10) * 36)
        s = np.where(np.arange(10) % 2, r * .382, r)
        cv2.fillPoly(q, [np.int32(np.stack([c[0] + np.cos(a) * s, c[1] + np.sin(a) * s], 1) * 16)], cor, cv2.LINE_AA, 4)

    u, e, c, i = (x[k * h:(k + 1) * h] for k in range(4))
    u[:] = (204, 0, 0)
    am = (255, 215, 0)
    cv2.ellipse(u, (118, 118), (44, 44), 0, -100, 130, am, 9, cv2.LINE_AA)
    cv2.line(u, (72, 160), (90, 144), am, 10, cv2.LINE_AA)
    cv2.line(u, (92, 96), (156, 162), am, 9, cv2.LINE_AA)
    cv2.line(u, (78, 108), (108, 80), am, 17, cv2.LINE_AA)
    estrela(u, (112, 48), 20, am)
    e[:] = 255
    for k in range(0, 13, 2):
        e[round(k * h / 13):round((k + 1) * h / 13)] = (178, 34, 52)
    e[:round(7 * h / 13), :240] = (60, 59, 110)
    for l in range(9):
        for k in range(6 - l % 2):
            estrela(e, (20 + k * 40 + 20 * (l % 2), 22 + l * 21.5), 9, (255, 255, 255))
    c[:] = (222, 41, 16)
    estrela(c, (100, 100), 60, (255, 222, 0))
    for px, py in ((200, 40), (240, 80), (240, 140), (200, 180)):
        estrela(c, (px, py), 20, (255, 222, 0), np.degrees(np.arctan2(100 - py, 100 - px)))
    i[:h // 3], i[h // 3:2 * h // 3], i[2 * h // 3:] = (255, 153, 51), (255, 255, 255), (19, 136, 8)
    cv2.circle(i, (w // 2, h // 2), 56, (0, 0, 128), 6, cv2.LINE_AA)
    for k in range(24):
        a = k * np.pi / 12
        cv2.line(i, (w // 2, h // 2), (int(w / 2 + 54 * np.cos(a)), int(h / 2 + 54 * np.sin(a))), (0, 0, 128), 2, cv2.LINE_AA)
    return x


def bandeira(k, tex, larg=.84):
    """Bandeira esticada por uma vareta, com dobras, como as da Apollo."""
    n = 14
    s = np.linspace(0, 1, n + 1)
    alt = larg * 2 / 3
    onda = .030 * np.sin(s * 11 + k) + .018 * np.sin(s * 23 + 2 * k)
    p = np.stack([np.stack([s * larg, np.full(n + 1, y), onda * (1.2 - .5 * q)], 1) for q, y in ((0, 0), (1, alt))])
    u = np.stack([np.stack([s * .995 + .002, np.full(n + 1, 1 - (k + 1 - q * .99 - .005) / 4)], 1) for q in (0, 1)])
    idx = [((0, i), (0, i + 1), (1, i + 1)) for i in range(n)] + [((0, i), (1, i + 1), (1, i)) for i in range(n)]
    f = Malha(np.array([[p[a] for a in t] for t in idx]), (1, 1, 1), aspereza=.8, uv=np.array([[u[a] for a in t] for t in idx]), tex=tex)
    m = f.mover((.02, 1.25, 0))
    m += haste((0, -.2, 0), (0, 1.25 + alt + .04, 0), .014, 10, cor=(.85, .85, .87), metal=.6)
    m += haste((0, 1.25 + alt, 0), (larg + .02, 1.25 + alt, 0), .009, 8, cor=(.85, .85, .87), metal=.6)
    return m


def moeda():
    m = tubo([(0, 0), (.44, 0), (.46, .012), (.46, .083), (.44, .095), (.38, .095), (.37, .085), (0, .085)], 40,
             cor=(1.0, .72, .22), metal=.85, aspereza=.30)
    return m


def claquete():
    m = placa(.80, .50, .04, .02, 2, cor=(.05, .06, .09), aspereza=.95)
    m += placa(.86, .56, .03, .03, 2, cor=(.9, .9, .9), aspereza=.8)
    for y in (.0, -.12):
        m += caixa((.70, .008, .044), cor=(.85, .85, .85)).mover((0, y, 0))
    b = caixa((.86, .10, .045), cor=(.05, .06, .09), aspereza=.95)
    for i in range(4):
        b += Malha(np.array([[(0, 0, 0), (.08, 0, 0), (.13, .09, 0)], [(0, 0, 0), (.13, .09, 0), (.05, .09, 0)]]), (.95, .95, .95)
                   ).mover((-.36 + i * .19, -.045, .0235))
    m += b.mover((0, .295, 0))
    m += b.mover((.40, 0, 0), None).mover(rot=girar([0, 0, 1], 22)).mover((-.40, .36, 0))
    return m


def terreno(m, lado=330):
    """Chão com crateras em volta da nave; as serras do horizonte são baixas, como no polo sul."""
    r = np.random.default_rng(12)
    u = np.linspace(-1, 1, lado)
    g = 62 * np.sign(u) * (.16 * np.abs(u) + .84 * np.abs(u) ** 3.2)
    x, z = np.meshgrid(g, g)
    d = np.hypot(x, z)
    f = m.fino

    def campo(e, a):
        return cv2.remap(f, ((x * e + a) % 1020).astype(np.float32), ((z * e + a * 2) % 1020).astype(np.float32), cv2.INTER_LINEAR)

    y = .10 * campo(9, 40) + .30 * campo(2.2, 300) * np.clip(d / 6, 0, 1) + 5.5 * suave(d, 14, 55) * (campo(.55, 700) + .22)
    y += .022 * campo(60, 10) * (d < 14)
    for _ in range(420):
        a, q = r.uniform(0, 6.283), 1.5 + 34 * r.random() ** 1.7
        raio = min(q * .22, .10 * r.pareto(1.5) + .10)
        t = np.hypot(x - np.cos(a) * q, z - np.sin(a) * q) / raio
        y += raio * .34 * np.where(t < 1, t ** 2 - 1, 0) + raio * .10 * np.exp(-((t - 1) / .22) ** 2)
    plano = suave(d, 1.0, 2.6)
    y = y * plano - d ** 2 / 900
    P = np.stack([x, y, z], -1)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[:-1, :-1], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 3, A.shape[2])
    c = .33 + .05 * campo(14, 5) + .03 * campo(80, 77)
    # Pedras espalhadas.
    t = Malha(q(P), nor=q(N), aspereza=.95)
    t.cor[:] = q(c[..., None]).mean(1) * np.array([1.0, .98, .94])
    for _ in range(150):
        a, k = r.uniform(0, 6.283), 1.7 + 12 * r.random() ** 1.5
        s = min(.35, .035 * (1 + r.pareto(1.8)))
        px, pz = np.cos(a) * k, np.sin(a) * k
        iy = y[np.abs(g - pz).argmin(), np.abs(g - px).argmin()]
        p = tubo([(0, -1), (.8, -.5), (1, .1), (.6, .7), (0, .9)], 7, cor=(.34, .33, .32), aspereza=.95)
        p.tri *= 1 + .25 * np.sin(p.tri[..., [1, 2, 0]] * 3 + a)
        t += p.mover((px, iy + s * .2, pz), girar(r.normal(size=3), 360 * r.random()), s * np.array([1, .7, .9]))
    return t


class Cena:
    def __init__(self, m):
        cor = m.mapa("lua", 8192)
        alt = m.mapa("relevo_lua", 8192)[..., 0].astype(np.float32) / 161
        alt = cv2.GaussianBlur(alt, (0, 0), 1.6) + (relevo_da_foto(cor, 1.0, 16) - 0.5) * 0.035
        c = np.repeat(cor.astype(np.float32).mean(2, keepdims=True), 3, 2) / 255
        cor = np.clip(c ** 1.5 * 1.35 * np.array([1.03, 1.0, 0.95]), 0, 1) * 255
        self.lua = Corpo(cor.astype(np.uint8), raio=26, centro=(0, -29.5, -9), alt=alt, relevo=0.022, detalhe=0.010, ambiente=0.010, granulado=0.10)
        self.lua.rot = orientar([0, 1, .28], 20, -84)
        self.terra = Corpo(m.terra(), raio=5.2, centro=TERRA, ambiente=0.004, macio=0.06, borda=0.25, luz=(1.25, 1.2, 1.15))
        self.nave, self.carrinho, self.moeda, self.claquete = nave(), carrinho(), moeda(), claquete()
        tex = bandeiras()
        self.bandeiras = [bandeira(k, tex) for k in range(4)]
        self.chao = terreno(m)
        r = np.random.default_rng(9)
        n = 5000
        self.s, self.a, self.j, self.v = r.random(n), r.uniform(0, 6.283, n), r.random(n), r.integers(5, 11, n)
        self.dir = r.normal(size=(n, 3)) * [1, .9, 1]
        self.dir[:, 1] = np.abs(self.dir[:, 1]) + .15
        self.mancha = m.fino
        self.giro = r.uniform(-9, 9, 60)

    def jato(self, m, pos, rot, forca, fase, comp=1.0):
        if forca <= .01:
            return
        s = (self.s + fase * self.v * 9) % 1
        for q, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
            k = slice(q, None, 4)
            r = (.02 + .13 * s[k]) * np.sqrt(self.j[k])
            p = np.stack([sx * .22 + np.cos(self.a[k]) * r, .22 - s[k] * comp, sz * .22 + np.sin(self.a[k]) * r], 1)
            b = (1 - s[k]) ** 1.5
            c = np.stack([np.ones(len(b)), .55 + .35 * b, .25 + .65 * b], 1)
            m.particulas(p @ rot.T + pos, .022 + .035 * s[k], .20 * b * forca, c, desfoque=0)

    def desenhar(self, m, voo, fase, k, n):
        if DESCE < k < SOBE:
            self.no_chao(m, fase, k)
        else:
            self.na_orbita(m, voo, fase, k)
        q = max(np.exp(-((k - c) / .045) ** 2) for c in (DESCE, SOBE))
        if q > .003:
            y = int(n * 41) % 1024
            t = np.roll(self.mancha, y, 0)[:480, :270]
            t = cv2.resize(cv2.GaussianBlur(t, (0, 0), 8), (1080, 1920), interpolation=cv2.INTER_CUBIC)
            w = np.clip(q * (1.25 + 1.6 * t * (1 - q)), 0, 1)[..., None]
            m.img[:] = m.img * (1 - w) + w * np.array([.40, .37, .33], np.float32) * (1 + .6 * t[..., None])
        return m.terminar(n, 1.1, 1.0, .75)

    def na_orbita(self, m, voo, fase, k):
        m.comecar(voo[:3], voo[3:])
        # A Índia fica virada para a câmera na cena em que é citada.
        self.terra.rot = orientar(voo[:3] - TERRA, 79 - 22 * np.sin(2 * np.pi * (fase - .2)), 18)
        m.corpo(self.lua, SOL_E)
        m.corpo(self.terra, SOL_E)
        m.suavizar_bordas()
        m.atmosfera(self.terra, SOL_E, [0.25, 0.55, 1.0], 0.014, 0.9, 0.5)
        m.fundo()
        luz = dict(luz=(2.0, 1.95, 1.85), ceu=(.03, .035, .05), chao=(.16, .155, .15))
        q = suave(k, 3.0, 3.44) * (k < 4)
        rot = girar([0, 1, 0], -25 + 360 * fase).T @ girar([0, 0, 1], 6 * np.sin(2 * np.pi * fase * 2))
        pos = np.array([0, -.6 + .06 * np.sin(2 * np.pi * fase * 3) - 2.6 * q ** 2, -.9 * q])
        self.nave.mover(pos, rot).desenhar(m, SOL_E, **luz)
        self.jato(m, pos, rot, float(suave(k, 3.02, 3.08) + (1 - suave(k, .5, .9)) + suave(k, 1.55, 1.65) * (1 - suave(k, 1.85, 1.95)) + suave(k, 6.3, 6.6)), fase, 1.3)
        if 1.7 < k < 3.3:
            self.dinheiro(m, k, luz)
        if 2.95 < k:
            # Alvo no polo sul.
            a = np.linspace(0, 2 * np.pi, 900)
            o = float(suave(k, 3.0, 3.1) * (1 - suave(k, 3.5, 3.6)))
            c = self.lua.centro + 26.12 * unitario([0, 1, .28])
            for r in (.7, 1.5 + .5 * np.sin(k * 60)):
                m.particulas(c + np.stack([np.cos(a) * r, -.28 * np.sin(a) * r, np.sin(a) * r], 1), .02, .8 * o, [1, .8, .2], desfoque=0)

    def dinheiro(self, m, k, luz):
        """Duas pilhas na mesma escala: cada moeda vale 5 milhões de dólares."""
        g = None
        for x, total, ini, fim in ((-.75, 15, 2.09, 2.40), (.75, 33, 2.55, 2.84)):
            for i in range(total):
                t = ini + (fim - ini) * i / total
                if k < t:
                    break
                cai = max(0.0, 1 - (k - t) / .045)
                p = self.moeda.mover((x + .02 * np.sin(i * 2.4 + x), i * .097 + 1.6 * cai ** 2, .02 * np.cos(i * 3.1)), girar([1, 0, .4], 60 * cai))
                g = p if g is None else g + p
            if k > fim:
                o = float(suave(k, fim, fim + .05))
                topo = total * .097
                if x < 0:
                    g = g + self.nave.mover((x, topo, 0), girar([0, 1, 0], 30), .52 * o + .01)
                else:
                    g = g + self.claquete.mover((x, topo + .27 * o, 0), girar([0, 1, 0], -14), 1.0 * o + .01)
        if g is not None:
            # Some para baixo quando a cena acaba.
            g.mover(MOEDAS - [0, .55 + 14 * suave(k, 2.99, 3.3) ** 2, 0]).desenhar(m, SOL_E, **luz)

    def no_chao(self, m, fase, k):
        c = PchipInterpolator([v[0] for v in VOO_C], np.array([np.r_[v[1], v[2]] for v in VOO_C]))(k)
        tremor = .03 * np.exp(-((k - 4.80) / .05) ** 2) * (k > 4.77)
        c[:3] += tremor * np.array([np.sin(n1 := fase * 2 * np.pi * 390), np.cos(n1 * 1.3), 0])
        m.comecar(c[:3], c[3:])
        self.terra.rot = orientar([.2, .1, 1], 79, 18)
        guarda = self.terra.centro, self.terra.raio
        self.terra.centro, self.terra.raio = np.array([15.0, 21.0, -85.0]), 4.6
        m.corpo(self.terra, SOL_C)
        m.atmosfera(self.terra, SOL_C, [0.25, 0.55, 1.0], 0.014, 0.8, 0.5)
        self.terra.centro, self.terra.raio = guarda
        m.fundo()
        h = float(PchipInterpolator([3.44, 3.60, 3.75, 3.86, 3.92, 6], [6.5, 2.6, .75, .10, 0, 0])(k))
        h += 9 * float(suave(k, 5.66, 5.85)) ** 2
        fogo = float(1 - suave(k, 3.91, 3.93) + suave(k, 5.62, 5.66))
        rot = girar([0, 1, 0], -28)
        cena = self.chao + self.nave.mover((0, h, 0), rot)
        for i, b in enumerate(self.bandeiras):
            # Cada bandeira brota do chão; a da Índia vem por último, na palavra "quarto".
            t = 5.10 + .055 * i
            q = float(suave(k, t, t + .05))
            if q > 0:
                x = (-1.95, -1.02, -.09, .86)[i]
                z = (-1.9, -1.9, -1.9, -1.0)[i]
                b = b.mover((x, -2.4 * (1 - q), z), girar([0, 1, 0], (8, 4, 0, -4)[i]).T)
                cena = cena + b
        if k > 4.95:
            cena = cena + self.carrinho.mover((-1.25 - .5 * suave(k, 5.0, 5.7), .02, 1.0), girar([0, 1, 0], 200))
        cena.desenhar(m, SOL_C, luz=(2.5, 2.4, 2.25), ceu=(.018, .02, .028), chao=(.07, .068, .064), foco=((0, .6, 0), 5.5))
        self.jato(m, np.array([0, h, 0]), rot, fogo, fase, min(1.3, h + .3))
        # Poeira que corre rente ao chão, sem ar para fazer nuvem.
        p = fogo * np.exp(-h * .9)
        if p > .01:
            s = (self.s + fase * self.v * 6) % 1
            r = .3 + 6 * s
            q = np.stack([np.cos(self.a) * r, .05 + .5 * s * self.j, np.sin(self.a) * r], 1)
            m.particulas(q, .05 + .16 * s, .16 * p * (1 - s), [.62, .59, .54], desfoque=0)
        self.queda(m, k)

    def queda(self, m, k):
        """A nave russa: cai na palavra "tentou" e bate na palavra "caiu". Longe dali, na vida real."""
        ini, bate = 4.30, 4.775
        a, b = np.array([-15.0, 17.0, -27.0]), np.array([-6.8, .3, -19.0])
        if ini < k < bate:
            t = (k - ini) / (bate - ini)
            p = a + (b - a) * (t * .75 + .25 * t * t)
            s = caixa((.8, .8, .8), cor=(.8, .8, .82), metal=.4) + manta((.95, .4, .95), 3, 5, **OURO).mover((0, -.45, 0))
            for x in (-1, 1):
                for z in (-1, 1):
                    s += haste((x * .4, -.4, z * .4), (x * .8, -1.1, z * .8), .04, 8, cor=(.8, .8, .8))
            s += caixa((2.4, .5, .04), cor=(.05, .08, .25), metal=.3, aspereza=.2)
            s.mover(p, girar([.4, .3, 1], 900 * t), 1.1).desenhar(m, SOL_C, luz=(2.5, 2.4, 2.25))
            v = unitario(a - b)
            u = self.s[:900]
            m.particulas(p + v * (u * 3.5)[:, None] + self.dir[:900] * .10 * u[:, None], .05 + .10 * u, .10 * (1 - u), [1, .6, .3], desfoque=0)
        elif bate <= k < 5.25:
            t = (k - bate) * 4.2   # segundos
            m.particulas(b[None], 1.2 + 2.5 * t, 5.0 * np.exp(-t * 6), [1, .8, .5], desfoque=0)
            d = self.dir * (1.2 + 5.5 * self.j[:, None] ** 2)
            p = b + d * t - np.array([0, .5 * 3.0 * t * t, 0])
            ok = p[:, 1] > -.3
            calor = np.exp(-t * 2.5)
            m.particulas(p[ok], .05 + .10 * self.s[ok], (.30 * np.exp(-t * .9)), np.array([.6, .56, .5]) * (1 - calor) + np.array([1.6, .8, .3]) * calor, desfoque=0)
