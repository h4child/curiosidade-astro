"""Da Voyager 1 à Terra e de volta, seguindo a luz. A nave é o modelo da NASA; a Terra e a Lua são fotos.

A Terra e a Lua ficam no fundo (z negativo), para onde a antena da nave aponta. Distâncias fora de escala.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator

from malha import Malha, abrir, tubo
from mundo import Corpo, girar, niveis, orientar, suave, unitario

SOL = unitario([.70, .50, -.50])        # luz na nave
SOL_TERRA = unitario([1.0, .35, .15])
ESTRELA = np.array([34.0, 30.0, -110.0])  # o Sol, visto de longe
TERRA = np.array([0.0, -2.6, -60.0])
LUA = np.array([0.0, 4.9, -60.0])
DISCO = np.array([0.0, 14.0, 6.0])
VOO = [
    (0.0, (3.6, 2.2, -7.6), (-0.2, -0.9, 0.0)),
    (0.8, (4.6, 1.6, -6.7), (-0.2, -1.0, 0.0)),
    (1.3, (10.4, 0.9, -3.4), (-0.3, -0.55, 0.0)),
    (1.9, (9.7, 1.6, 4.1), (-0.4, -0.55, -0.2)),
    (2.25, (1.6, 0.2, -34.0), (0.0, -1.35, -60.0)),
    (2.9, (5.5, 0.3, -35.5), (0.0, -1.35, -60.0)),
    (3.15, (9.0, 1.2, -74.0), (0.0, -0.4, -50.0)),
    (3.62, (1.2, 0.7, -9.6), (0.0, 0.2, 0.0)),
    (3.95, (2.4, 0.9, -7.4), (0.0, -0.2, 0.0)),
    (4.12, (8.6, 1.2, 1.5), (0.0, -0.5, -0.5)),
    (4.3, (3.6, 1.6, 10.4), (-0.3, -1.4, -10.0)),
    (4.9, (2.9, 2.0, 10.8), (-0.4, -1.4, -10.0)),
    (5.2, (0.9, 14.2, 11.9), (0.0, 13.55, 6.0)),
    (5.95, (-1.0, 14.5, 11.5), (0.0, 13.55, 6.0)),
    (6.1, (8.5, 7.5, 3.5), (0.0, 1.6, 0.0)),
    (6.28, (4.4, 2.8, -8.6), (-0.2, 1.7, 0.0)),
    (6.6, (3.7, 2.7, -8.8), (-0.2, 1.5, 0.0)),
]
# A volta anterior e a seguinte entram na curva, para a câmera passar pela emenda do loop sem parar de repente.
_K = np.array([v[0] for v in VOO])
_P = np.array([np.r_[v[1], v[2]] for v in VOO])
CAMERA = PchipInterpolator(np.r_[_K[-3:] - 7, _K, _K[:3] + 7], np.r_[_P[-3:], _P, _P[:3]])
TEMPOS = json.loads((Path(__file__).parent / "tempos.json").read_text())
AZUL, OURO = [.35, .75, 1.0], [1.0, .74, .25]


def disco():
    """Disco dourado de raio 1, de frente para +Z, com sulcos de verdade para o brilho girar com a luz."""
    ouro = dict(cor=(1.0, .70, .22), metal=.85, aspereza=.34)
    r = np.linspace(.96, .36, 61)
    perfil = [(0, -.03), (.985, -.03), (1.0, -.01), (1.0, .012), (.985, .02), (.96, .02)]
    perfil += [(v, .02 - .0035 * (i % 2)) for i, v in enumerate(r)] + [(.345, .02)]
    m = tubo(perfil, 120, **ouro).mover(rot=girar([1, 0, 0], 90).T)
    lado = 768
    x = Image.new("RGB", (lado, lado), (236, 178, 74))
    d = ImageDraw.Draw(x)
    def fonte(t):
        return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", t)
    d.ellipse((14, 14, lado - 14, lado - 14), outline=(120, 76, 18), width=6)
    for texto, y, t in (("THE SOUNDS", 180, 74), ("OF EARTH", 262, 74), ("PLANET EARTH", 540, 52)):
        d.text((lado / 2, y), texto, font=fonte(t), fill=(84, 50, 10), anchor="mm")
    d.ellipse((lado / 2 - 34, lado / 2 - 34, lado / 2 + 34, lado / 2 + 34), fill=(6, 6, 10))
    a = np.linspace(0, 2 * np.pi, 73)
    p = np.stack([np.cos(a), np.sin(a)], 1)
    tri = np.array([[(0, 0, .022), (*p[i] * .35, .022), (*p[i + 1] * .35, .022)] for i in range(72)])
    uv = np.array([[(.5, .5), p[i] * .5 + .5, p[i + 1] * .5 + .5] for i in range(72)])
    rotulo = Malha(tri, (1, 1, 1), uv=uv, tex=np.ascontiguousarray(np.array(x)), metal=.25, aspereza=.45, proprio=.12)
    return m + rotulo


class Cena:
    def __init__(self, m):
        pasta = m.npm / "nasa-3d-resources/3D Models/Voyager Probe (B)"
        nave = abrir(pasta / "Voyager Probe (B).glb").mover((0, .19, .25), escala=1.0)
        nave.cor = np.clip(nave.cor * 1.15 + .02, 0, 1)
        # A antena (+Y do modelo) aponta para a Terra; a haste comprida desce para a esquerda.
        y = unitario([0, -.04, -1])
        z = np.array([-.62, -.78, 0])
        z = unitario(z - y * (z @ y))
        self.pose = np.stack([np.cross(y, z), y, z], 1)
        self.nave = nave
        self.terra = Corpo(m.terra(4096), raio=2.5, centro=TERRA, ambiente=.006, macio=.06, borda=.25, luz=(1.25, 1.2, 1.15))
        self.lua = Corpo(niveis(m.mapa("lua", 4096)), raio=.82, centro=LUA, ambiente=.01, macio=.01, luz=(1.5, 1.47, 1.4))
        self.disco = disco()
        r = np.random.default_rng(4)
        a, d = r.uniform(0, 2 * np.pi, 420), r.uniform(1.6, 9, 420)
        self.riscos = np.stack([np.cos(a) * d, np.sin(a) * d, r.uniform(-58, -4, 420)], 1)

    @staticmethod
    def quando(cena, palavra):
        """Momento, em segundos, em que a palavra é falada."""
        return next(i for w, i, _ in TEMPOS[cena]["palavras"] if w.lower().startswith(palavra))

    def desenhar(self, m, voo, fase, k, n):
        # Lugares distantes entre si: esta curva não passa do ponto, como a do motor passaria.
        voo, s = CAMERA(k), n / 30
        m.comecar(voo[:3], voo[3:])
        self.terra.rot = orientar([.35, .1, 1], -50 + 25 * np.sin(2 * np.pi * fase), -8)
        self.lua.rot = orientar([.1, 0, 1], 0, 0)
        m.corpo(self.terra, SOL_TERRA)
        m.corpo(self.lua, SOL_TERRA)
        m.suavizar_bordas()
        m.atmosfera(self.terra, SOL_TERRA, [.25, .55, 1.0], .016, .9, .5)
        m.fundo()
        m.particulas(ESTRELA[None], .55, 2.6, [1.0, .93, .78], desfoque=0)
        luz = dict(luz=(1.55, 1.5, 1.42), ceu=(.30, .33, .42), chao=(.09, .10, .15))
        if np.linalg.norm(m.q[:3]) < 45:
            g = girar([0, 0, 1], 5 * np.sin(2 * np.pi * fase)).T @ girar([1, 0, 0], 3 * np.sin(4 * np.pi * fase)).T
            self.nave.mover((0, .04 * np.sin(4 * np.pi * fase), 0), g @ self.pose, 10).desenhar(m, SOL, **luz)
        if 2 <= k < 3:
            self.ate_a_lua(m, s)
        if 3 <= k < 4.02:
            self.ate_a_nave(m, k)
        if 4 <= k < 5.05:
            self.ida_e_volta(m, k)
        if k > 4.95 and k < 6.5:
            self.gravacao(m, fase, s, k, luz)
        return m.terminar(n, 1.08, 1.0, .72)

    @staticmethod
    def raio(m, a, b, u, cauda, tam, cor, forca=1.0):
        """Pulso de luz que já andou a parte u do caminho de a até b, com uma cauda."""
        v = np.linspace(max(0, u - cauda), u, 140)
        w = ((v - (u - cauda)) / cauda) ** 2
        m.particulas(a + (b - a) * v[:, None], tam * (.35 + .65 * w), forca * w * .8, cor, desfoque=0)
        m.particulas((a + (b - a) * u)[None], tam * 2.2, forca * 2.0, [.9, .97, 1.0], desfoque=0)

    def ate_a_lua(self, m, s):
        # O pulso leva 1,28 s de verdade, no tempo do vídeo.
        a, b = TERRA + [0, 2.55, 0], LUA - [0, .84, 0]
        c = np.linspace(0, 1, 60)[:, None]
        m.particulas(a + (b - a) * c, .018, .35, AZUL, desfoque=0)
        t = s - self.quando(2, "luz")
        for ini in (0, 1.75):
            u = (t - ini) / 1.28
            if 0 < u < 1:
                self.raio(m, a, b, u, .35, .075, AZUL)
            elif 1 <= u < 1.35:
                q = (u - 1) / .35
                x = np.linspace(0, 2 * np.pi, 260)
                m.particulas(LUA + np.stack([np.cos(x), np.sin(x), 0 * x], 1) * (.9 + .6 * q), .022, 1 - q, AZUL, desfoque=0)

    def ate_a_nave(self, m, k):
        """A câmera corre atrás da luz, da Terra até a antena."""
        a, b = TERRA + [0, 2.0, 3.0], np.array([0, .1, -1.6])
        u = float(np.interp(k, [3.12, 3.3, 3.66], [0, .62, 1]))
        o = float(1 - suave(k, 3.66, 3.8))
        if u > 0 and o > 0:
            self.raio(m, a, b, u, .22, .06, AZUL, o)
        v = float(suave(k, 3.14, 3.24) * (1 - suave(k, 3.52, 3.64)))
        if v > 0:
            for j in range(40):
                m.particulas(self.riscos + [0, 0, j * .056], .012, .35 * v * (1 - j / 40), [.6, .8, 1.0], desfoque=0)
        q = float((k - 3.66) / .16)
        if 0 < q < 1:
            x = np.linspace(0, 2 * np.pi, 300)
            m.particulas(np.stack([np.cos(x) * 1.2 * (1 + q), np.sin(x) * 1.2 * (1 + q), 0 * x - 1.0], 1), .016, 1 - q, AZUL, desfoque=0)

    def ida_e_volta(self, m, k):
        a, b = TERRA + [0, 0, 2.6], np.array([0, .1, -1.6])
        c = np.linspace(0, 1, 90)[:, None]
        m.particulas(a + (b - a) * c, .012, .30, [.6, .75, 1.0], desfoque=0)
        ida, volta = (k - 4.22) / .30, (k - 4.55) / .38
        if 0 < ida < 1:
            self.raio(m, a, b, ida, .16, .07, AZUL)
        if 0 < volta < 1:
            self.raio(m, b, a, volta, .16, .07, OURO)

    def gravacao(self, m, fase, s, k, luz):
        """O disco dourado, ampliado e fora da nave, para dar para ver."""
        g = girar([1, 0, 0], -16).T @ girar([0, 1, 0], 24 * np.sin(s * .9)).T @ girar([0, 0, 1], 14 * (s - TEMPOS[5]["inicio"]) - 35).T
        l = dict(luz=(1.05, 1.0, .92), ceu=(.46, .43, .41), chao=(.07, .08, .13))
        self.disco.mover(DISCO, g, 1.18).desenhar(m, unitario([.35, .55, .85]), **l)
        x = np.linspace(0, 2 * np.pi, 420)
        t = s - self.quando(5, "sons")
        for j in range(4):
            q = t / 1.5 - j * .28
            if 0 < q < 1:
                r = 1.25 + 1.3 * q + .03 * np.sin(24 * x)
                m.particulas(DISCO + np.stack([np.cos(x) * r, np.sin(x) * r, 0 * x - .1], 1), .010, .9 * (1 - q), OURO, desfoque=0)
