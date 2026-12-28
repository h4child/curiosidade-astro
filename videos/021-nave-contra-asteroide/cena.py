"""A missão DART: a nave chega, bate em Dimorphos, a órbita encurta e a sonda Hera encontra a cratera.

A nave DART e o formato de Didymos vêm de modelos da NASA; Dimorphos, as pedras, a cratera e a sonda Hera são
desenhados para o vídeo. 1 unidade = 75 m nos asteroides; as naves estão muito ampliadas.
"""
import json
from pathlib import Path

import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator

from malha import Malha, abrir, caixa, haste, tubo
from mundo import Corpo, girar, suave, unitario

SOL = unitario([.75, .45, .48])
DIDIMO = np.array([-6.6, -5.4, -12.8])          # a 1,2 km, como o real
BATIDA = unitario([.22, .10, 1.0])              # direção de onde a nave chega
LADO = unitario(np.cross([0, 1, 0], BATIDA))
ALTO = np.cross(BATIDA, LADO)
K_BATE = 3.11                                    # a palavra "bateu"
AZUL, OURO, BRANCO = [.4, .75, 1.0], [1.0, .74, .25], [.85, .88, .95]

# Distância da nave até o centro de Dimorphos ao longo do vídeo.
_NAVE = PchipInterpolator([0, 1, 2, 2.6, K_BATE], [7.6, 6.7, 5.9, 4.6, 1.05])


def na_nave(x, y, z):
    """Ponto ao lado da linha de voo da nave: lado, alto e distância do asteroide."""
    return LADO * x + ALTO * y + BATIDA * z


VOO = [
    (0.0, na_nave(.9, 1.0, 13.2), na_nave(0, .35, 4.0)),
    (0.8, na_nave(.4, .9, 11.8), na_nave(0, .25, 3.5)),
    (1.3, na_nave(3.0, .9, 8.4), na_nave(0, -.15, 6.4)),
    (1.9, na_nave(2.5, .5, 7.6), na_nave(0, -.1, 5.9)),
    (2.3, (14.0, 7.0, 22.0), (-2.3, -2.2, -7.0)),
    (2.62, (13.0, 6.0, 20.0), (-1.8, -1.8, -5.5)),
    (2.95, na_nave(5.6, 1.6, 5.4), na_nave(0, -.1, 2.0)),
    (3.5, na_nave(5.2, 1.2, 4.6), na_nave(0, -.2, 1.0)),
    (3.95, na_nave(5.6, 2.0, 5.6), na_nave(0, -.2, .6)),
    (4.3, (20.0, 36.0, 34.0), (-3.4, -4.0, -12.0)),
    (4.85, (8.0, 40.0, 34.0), (-3.6, -4.0, -12.0)),
    (5.25, na_nave(2.6, 1.0, 6.4), na_nave(0, -.15, .4)),
    (5.9, na_nave(-.6, .7, 5.8), na_nave(0, -.15, .4)),
    (6.4, na_nave(-1.4, 1.2, 10.5), na_nave(0, .3, 2.5)),
]
_K = np.array([v[0] for v in VOO])
_P = np.array([np.r_[v[1], v[2]] for v in VOO])
CAMERA = PchipInterpolator(np.r_[_K[-3:] - 7, _K, _K[:3] + 7], np.r_[_P[-3:], _P, _P[:3]])
TEMPOS = json.loads((Path(__file__).parent / "tempos.json").read_text())


def ondas(v, r, n, freq):
    """Ruído suave na esfera: soma de ondas em direções sorteadas."""
    d = r.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return sum(np.sin(v @ a * freq * r.uniform(.6, 1.4) + r.uniform(0, 6.3)) for a in d) / np.sqrt(n / 2)


def pedras(centros, tamanhos, r):
    """Uma pedra irregular em cada centro."""
    bola = trimesh.creation.icosphere(1)
    tri, cor = [], []
    for c, t in zip(centros, tamanhos):
        v = bola.vertices * r.uniform(.6, 1.25, (len(bola.vertices), 1)) * r.uniform(.65, 1.25, 3) * t
        tri.append(v[bola.faces] + c)
        cor.append(np.tile(np.array([1.0, .95, .88]) * r.uniform(.17, .31), (len(bola.faces), 1)))
    return Malha(np.concatenate(tri), np.concatenate(cor), aspereza=.9)


def dimorfo():
    """Dimorphos inteiro e com a cratera, com os mesmos triângulos para passar de um ao outro."""
    r = np.random.default_rng(7)
    bola = trimesh.creation.icosphere(6)
    v = bola.vertices
    f = bola.faces
    raio = 1 + .035 * ondas(v, r, 14, 3) + .016 * ondas(v, r, 30, 11) + .007 * ondas(v, r, 40, 34)
    forma = np.array([1.08, .95, 1.0])
    def com_cratera(p, raio):
        a = np.arccos(np.clip(p @ BATIDA, -1, 1)) / .80
        fundo = -.30 * np.clip(1 - a ** 2, 0, 1) + .065 * np.exp(-((a - 1) / .16) ** 2)
        return raio + fundo
    cor = (.235 + .045 * ondas(v, r, 20, 7) + .03 * ondas(v, r, 30, 23))[:, None] * np.array([1.0, .95, .87])
    antes = Malha((v * raio[:, None] * forma)[f], cor[f].mean(1), aspereza=.92)
    depois = Malha((v * com_cratera(v, raio)[:, None] * forma)[f], antes.cor, aspereza=.92)
    dentro = np.arccos(np.clip(v[f].mean(1) @ BATIDA, -1, 1)) < .72
    depois.cor[dentro] *= 1.22                 # material fresco, mais claro
    n = 900
    d = r.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    rd = 1 + .035 * ondas(d, np.random.default_rng(7), 14, 3)
    tam = .022 + .11 * r.random(n) ** 4
    ang = np.arccos(d @ BATIDA)
    fica = (ang > .80) | (r.random(n) < .12)
    semente = r.integers(1 << 30)
    a = pedras(d * rd[:, None] * forma, tam, np.random.default_rng(semente))
    b = pedras(d * com_cratera(d, rd)[:, None] * forma, np.where(fica, tam, .001), np.random.default_rng(semente))
    antes, depois = antes + a, depois + b
    for m in (antes, depois):                   # normais de cada face: aspecto de rocha
        x = np.cross(m.tri[:, 1] - m.tri[:, 0], m.tri[:, 2] - m.tri[:, 0])
        x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-12
        lisa = m.tri / (np.linalg.norm(m.tri, axis=2, keepdims=True) + 1e-9)
        mix = np.repeat(x[:, None], 3, 1) * .65 + lisa * .35
        m.nor = mix / np.linalg.norm(mix, axis=2, keepdims=True)
    return antes, depois


def nave_dart(npm):
    pasta = npm / "nasa-3d-resources/3D Printing/Double Asteroid Redirection Test (DART)"
    g = trimesh.load(pasta / "Double Asteroid Redirection Test (DART).stl")
    t = np.asarray(g.triangles, float)
    meio = t.mean(1)
    m = Malha(t, (.80, .58, .22), metal=.7, aspereza=.42)
    asa = np.abs(meio[:, 0]) > 2.6
    m.cor[asa] = (.05, .09, .24)
    m.mat[asa, 1:3] = (.35, .3)
    haste_ = asa & (np.abs(meio[:, 0]) > 18.8)
    m.cor[haste_] = (.55, .56, .6)
    topo = ~asa & (meio[:, 1] > 2.7)
    m.cor[topo] = (.55, .57, .62)
    v = t.reshape(-1, 3)
    m = m.mover(-(v.min(0) + v.max(0)) / 2).mover(escala=1.5 / (v[:, 0].max() - v[:, 0].min()))
    # +Y do modelo (a câmera da nave) aponta para o asteroide; os painéis ficam na horizontal.
    y = -BATIDA
    x = LADO
    return m.mover(rot=np.stack([x, y, np.cross(x, y)], 1))


def nave_hera():
    corpo = caixa((.30, .30, .30), cor=(.78, .60, .28), metal=.7, aspereza=.4)
    painel = dict(cor=(.05, .09, .26), metal=.35, aspereza=.3)
    m = corpo
    for s in (-1, 1):
        m = m + haste((0, 0, 0), (s * .22, 0, 0), .012, cor=(.6, .6, .65), metal=.6)
        for i in range(3):
            m = m + caixa((.17, .27, .012), **painel).mover((s * (.30 + .18 * i), 0, 0))
    prato = tubo([(0, 0), (.09, .012), (.14, .05), (.135, .056), (0, .02)], 40, cor=(.88, .88, .9), aspereza=.45)
    return m + prato.mover((0, .17, 0)) + haste((0, .15, 0), (0, .19, 0), .02, cor=(.6, .6, .6))


class Cena:
    def __init__(self, m):
        self.antes, self.depois = dimorfo()
        r = np.random.default_rng(11)
        pasta = m.npm / "nasa-3d-resources/3D Models/1999 RQ36 asteroid"
        base = abrir(pasta / "1999 RQ36 asteroid.glb").mover(escala=9.9)
        cinza = base.cor @ [.3, .55, .15]
        base.cor = np.clip((.185 + (cinza - cinza.mean()) * .9)[:, None] * np.array([1.0, .95, .88]), .05, .8)
        base.mat[:, 1:3] = (0, .92)
        i = r.choice(len(base.tri), 700, replace=False)
        self.didimo = base + pedras(base.tri[i].mean(1), .05 + .26 * r.random(700) ** 4, r)
        self.dart = nave_dart(m.npm)
        self.hera = nave_hera()
        self.terra = Corpo(m.terra(2048), raio=2.6, ambiente=.006, macio=.06, borda=.25, luz=(1.25, 1.2, 1.15))
        # A Terra fica atrás da nave, para a câmera da cena 1; a distância real é de 11 milhões de km.
        c = CAMERA(1.6)
        frente = unitario(c[3:] - c[:3])
        lado = unitario(np.cross(frente, [0, 1, 0]))
        self.terra.centro = c[:3] + 60 * unitario(frente + lado * -.13 + np.cross(lado, frente) * .19)
        # Destroços da batida: direção, velocidade e tamanho de cada grão.
        d = BATIDA + r.normal(0, .55, (3200, 3))
        self.destrocos = d / np.linalg.norm(d, axis=1, keepdims=True)
        self.vel = .08 + 1.9 * r.random(3200) ** 3
        self.grao = .006 + .022 * r.random(3200) ** 3

    def desenhar(self, m, voo, fase, k, n):
        voo, s = CAMERA(k), n / 30
        m.comecar(voo[:3], voo[3:])
        o = float(suave(k, .8, 1.1) * (1 - suave(k, 1.95, 2.15)))
        if o > 0:
            self.terra.rot = girar([0, 1, 0], 100 + 8 * k)
            m.corpo(self.terra, SOL, o)
            m.atmosfera(self.terra, SOL, [.25, .55, 1.0], .02, .9 * o, .5 * o)
        m.fundo()
        luz = dict(luz=(1.75, 1.66, 1.52), ceu=(.055, .065, .10), chao=(.035, .032, .040))
        self.didimo.mover(DIDIMO, girar([0, 1, 0], 360 * fase).T).desenhar(m, SOL, **luz)
        # A cratera aparece na batida e se desfaz, devagar, no fim, para o vídeo recomeçar.
        c = float(suave(k, K_BATE, K_BATE + .03) * (1 - suave(k, 6.05, 6.9)))
        rocha = self.antes if c == 0 else self.depois
        if 0 < c < 1:
            rocha = object.__new__(Malha)
            rocha.__dict__.update(self.antes.__dict__)
            for a in ("tri", "nor", "cor"):
                setattr(rocha, a, getattr(self.antes, a) * (1 - c) + getattr(self.depois, a) * c)
        rocha.desenhar(m, SOL, **luz)
        # A nave: chega até a batida e volta, de longe, no fim.
        if k < K_BATE:
            self.voar(m, float(_NAVE(k)), s, luz)
        elif k > 6.0:
            u = (k - 6.0)
            self.voar(m, 7.6 + 0.9 * (1 - u) + 9 * (1 - u) ** 3, s, luz)
        if K_BATE <= k < 6.0:
            self.batida(m, k, s)
        if 2.05 < k < 3.0:
            self.orbita(m, 1.0, BRANCO, float(suave(k, 2.05, 2.3) * (1 - suave(k, 2.7, 2.95))), s, True)
        if 4.02 < k < 5.1:
            v = float(suave(k, 4.05, 4.3) * (1 - suave(k, 4.85, 5.08)))
            self.orbita(m, 1.0, BRANCO, v * .75, s, False)
            t = float(suave(k, 4.35, 4.75))
            self.orbita(m, 1 - .12 * t, OURO, v * float(suave(k, 4.3, 4.4)), s, True)
        if 5.0 < k < 6.2:
            u = (k - 5.0) / 1.2
            p = na_nave(2.0 - 3.4 * u, 1.05 + .12 * np.sin(3 * u), 2.4)
            rot = girar([0, 1, 0], 25 * u - 20).T @ girar([1, 0, 0], 18).T
            self.hera.mover(p, rot, .68).desenhar(m, SOL, luz=(1.7, 1.62, 1.5), ceu=(.3, .33, .42), chao=(.1, .1, .15))
            v = float(suave(k, 5.5, 5.7) * (1 - suave(k, 5.95, 6.1)))
            if v > 0:
                self.marcar(m, v, s)
        return m.terminar(n, 1.08, 1.0, .72)

    def voar(self, m, dist, s, luz):
        p = BATIDA * dist + ALTO * .03 * np.sin(2.2 * s) * min(1, dist - 1)
        forte = dict(luz=(1.7, 1.62, 1.5), ceu=(.32, .35, .45), chao=(.11, .11, .16))
        self.dart.mover(p).desenhar(m, SOL, **forte)
        # Jato dos motores, atrás da nave.
        r = np.random.default_rng(int(s * 30))
        a = r.random(140)
        j = p + BATIDA * (.14 + .55 * a[:, None]) + r.normal(0, .016, (140, 3)) * (1 + 2 * a[:, None])
        m.particulas(j, .016, .55 * (1 - a) ** 1.5, AZUL, desfoque=0)

    def batida(self, m, k, s):
        t = s - (TEMPOS[3]["inicio"] + (K_BATE - 3) * (TEMPOS[3]["fim"] - TEMPOS[3]["inicio"]))
        p0 = BATIDA * .85
        if t < .7:
            q = max(0.0, 1 - t / .7)
            m.particulas(p0[None] + BATIDA * .2, .25 + .9 * t, 4 * q ** 2, [1.0, .85, .55], desfoque=0)
            x = np.linspace(0, 2 * np.pi, 320)[:, None]
            m.particulas(p0 + (LADO * np.cos(x) + ALTO * np.sin(x)) * (.4 + 2.6 * t), .016, q, [1.0, .9, .7], desfoque=0)
        # Os grãos saem depressa e vão perdendo força.
        anda = 1.5 * (1 - np.exp(-t / 1.1)) + .12 * t
        p = p0 + self.destrocos * (self.vel * anda)[:, None]
        apaga = float(1 - suave(k, 5.2, 5.95))
        cor = [1.0, .72, .45] if t < .5 else [.78, .70, .60]
        m.particulas(p, self.grao, (.25 + .75 * np.exp(-t / 1.6)) * apaga, cor, desfoque=0)

    @staticmethod
    def orbita(m, escala, cor, forca, s, andar):
        """A volta de Dimorphos em torno de Didymos."""
        if forca <= 0:
            return
        e1 = -DIDIMO
        e2 = unitario(np.cross(e1, [0, 1, 0])) * np.linalg.norm(e1)
        a = np.linspace(0, 2 * np.pi, 900)[:, None]
        longe = np.linalg.norm(m.q[:3] - DIDIMO)
        m.particulas(DIDIMO + (e1 * np.cos(a) + e2 * np.sin(a)) * escala, longe * .0013, .7 * forca, cor, desfoque=0)
        if andar:
            b = (s * 1.5 - np.linspace(0, .5, 70))[:, None]
            w = np.linspace(1, 0, 70)
            m.particulas(DIDIMO + (e1 * np.cos(b) + e2 * np.sin(b)) * escala, longe * .0045 * (.3 + .7 * w),
                         1.3 * forca * w, cor, desfoque=0)

    @staticmethod
    def marcar(m, v, s):
        """Círculo em volta da cratera."""
        x = np.linspace(0, 2 * np.pi, 360)[:, None]
        r = .74 + .02 * np.sin(6 * s)
        m.particulas(BATIDA * 1.03 + (LADO * np.cos(x) + ALTO * np.sin(x)) * r, .008, .9 * v, OURO, desfoque=0)
