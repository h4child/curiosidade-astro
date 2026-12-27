"""Do celular aos satélites do GPS, aos relógios e ao mapa. A câmera voa de um lugar para o outro, no espaço.

Celular (o mesmo desenho do vídeo 010), satélites, relógios, mapa e sinais são desenhados em 3D; a Terra é foto.
"""
import importlib.util
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

from malha import Malha, caixa, haste, placa, tubo
from mundo import Corpo, girar, orientar, suave, unitario

spec = importlib.util.spec_from_file_location("cena010", Path(__file__).resolve().parents[1] / "010-camera-do-celular/cena.py")
cena010 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cena010)
FRENTE = cena010.FRENTE

SOL = unitario([0.55, 0.45, 0.70])
TERRA = np.array([0.0, -0.6, -20.0])
SAT = np.array([14.0, 2.0, -6.0])       # satélite visto de perto
RELOGIOS = np.array([-16.0, 1.0, -6.0])
MAPA = np.array([-2.0, -16.0, 0.0])
VOO = [
    (0.0, (0.0, 0.10, 3.5), (0.0, 0.05, 0.0)),
    (0.8, (0.7, 0.30, 3.2), (0.0, 0.05, 0.0)),
    (1.3, (14.9, 2.5, -1.6), (14.0, 2.2, -6.0)),
    (1.9, (13.1, 2.3, -1.8), (14.0, 2.2, -6.0)),
    (2.3, (1.5, 3.0, 9.0), (0.0, -0.4, -20.0)),
    (2.9, (-2.0, 2.0, 7.0), (0.0, -0.4, -20.0)),
    (3.25, (-16.0, 1.1, 1.6), (-16.0, 0.9, -6.0)),
    (3.9, (-15.2, 1.3, 0.9), (-16.0, 0.9, -6.0)),
    (4.25, (-2.0, -16.3, 6.4), (-2.0, -16.0, 0.0)),
    (4.9, (-1.3, -16.9, 5.8), (-2.0, -15.9, 0.0)),
    (5.3, (13.0, 2.6, -1.2), (14.0, 2.2, -6.0)),
    (5.9, (15.0, 2.4, -1.4), (14.0, 2.2, -6.0)),
    (6.4, (-0.6, 0.20, 3.6), (0.0, 0.05, 0.0)),
]

CAMERA = PchipInterpolator([v[0] for v in VOO] + [7.0], np.array([np.r_[v[1], v[2]] for v in VOO + VOO[:1]]))


def satelite():
    m = caixa((.55, .62, .55), cor=(.95, .70, .24), metal=.8, aspereza=.35)
    for s in (-1, 1):
        m += haste((s * .28, 0, 0), (s * .55, 0, 0), .025, 8, cor=(.8, .8, .82), metal=.7)
        painel = caixa((1.25, .56, .025), cor=(.04, .09, .30), metal=.4, aspereza=.22)
        for i in range(7):
            painel += caixa((.008, .56, .032), cor=(.6, .65, .75), metal=.6).mover((-.54 + i * .18, 0, 0))
        painel += caixa((1.25, .008, .032), cor=(.6, .65, .75), metal=.6)
        m += painel.mover((s * 1.18, 0, 0), girar([1, 0, 0], 12))
    for x in (-.15, .15):
        for z in (-.15, .15):
            m += tubo([(.055, -.52), (.04, -.31), (0, -.31)], 16, cor=(.85, .85, .88), metal=.6).mover((x, 0, z))
    m += tubo([(0, .31), (.06, .33), (.20, .42)], 32, cor=(.92, .92, .94), aspereza=.3)
    return m


def mostrador():
    """Relógio de frente para +Z, sem os ponteiros."""
    m = tubo([(0, -.09), (1.0, -.09), (1.06, -.04), (1.06, .05), (1.0, .09), (.93, .07)], 72, cor=(.95, .68, .22), metal=.85, aspereza=.3)
    m += tubo([(.94, .05), (0, .05)], 72, cor=(.90, .92, .96), aspereza=.55)
    m = m.mover(rot=FRENTE)
    for i in range(60):
        t = .16 if i % 5 == 0 else .06
        m += caixa((.030 if i % 5 == 0 else .014, t, .02), cor=(.05, .06, .10)).mover((0, .86 - t / 2, .062)).mover(rot=girar([0, 0, 1], -6 * i).T)
    return m


def ponteiro(graus, comp, larg, cor, z):
    p = caixa((larg, comp + .12, .025), cor=cor, proprio=.15).mover((0, comp / 2 - .06, z))
    return p.mover(rot=girar([0, 0, 1], graus))


def alfinete(cor):
    """Marcador de mapa, com a ponta em y=0 e de pé no eixo Y."""
    a = np.linspace(-.6, np.pi / 2, 10)
    m = tubo([(0, 0)] + [(.20 * np.cos(t), .48 + .20 * np.sin(t)) for t in a], 40, cor=cor, proprio=.45, aspereza=.3)
    m += tubo([(0, .675), (.075, .675), (.075, .69), (0, .69)], 24, cor=(1, 1, 1), proprio=.6)
    return m


def ruas(largura=1024, altura=1024, semente=3):
    """Mapa de ruas inventado."""
    r = np.random.default_rng(semente)
    x = np.zeros((altura, largura, 3), np.uint8)
    x[:] = (20, 34, 58)
    for _ in range(26):
        p = r.integers(0, largura - 120), r.integers(0, altura - 100)
        cv2.rectangle(x, p, (p[0] + int(r.integers(50, 130)), p[1] + int(r.integers(40, 100))),
                      (28, 84, 66) if r.random() < .35 else (33, 50, 82), -1)
    rio = np.array([(int(largura * t), int(altura * (.72 - .35 * t + .06 * np.sin(9 * t)))) for t in np.linspace(0, 1, 60)])
    cv2.polylines(x, [rio], False, (36, 112, 180), 34, cv2.LINE_AA)
    for v in range(40, max(largura, altura), 92):
        cv2.line(x, (v + int(r.integers(-20, 20)), 0), (v + int(r.integers(-20, 20)), altura), (108, 128, 162), 6, cv2.LINE_AA)
        cv2.line(x, (0, v + int(r.integers(-20, 20))), (largura, v + int(r.integers(-20, 20))), (108, 128, 162), 6, cv2.LINE_AA)
    cv2.line(x, (0, int(altura * .9)), (largura, int(altura * .12)), (232, 188, 76), 13, cv2.LINE_AA)
    return x


def quadro_com_foto(a, b, foto, z=0.0, **mat):
    c = np.array([(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)])
    u = np.array([(0, 0), (1, 0), (1, 1), (0, 1)])
    return Malha(c[[[0, 1, 2], [0, 2, 3]]], (1, 1, 1), uv=u[[[0, 1, 2], [0, 2, 3]]], tex=foto, **mat)


class Cena:
    def __init__(self, m):
        self.terra = Corpo(m.terra(4096), raio=4.2, centro=TERRA, ambiente=0.004, macio=0.06, borda=0.25, luz=(1.25, 1.2, 1.15))
        tela = ruas(608, 1320, 5)
        cv2.circle(tela, (304, 700), 62, (80, 150, 255), 6, cv2.LINE_AA)
        cv2.circle(tela, (304, 700), 30, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(tela, (304, 700), 22, (40, 120, 255), -1, cv2.LINE_AA)
        self.celular = cena010.celular(np.ascontiguousarray(tela))
        self.sat, self.mostrador = satelite(), mostrador()
        self.mapa = placa(4.9, 4.9, .10, .12, 6, cor=(.45, .50, .60), metal=.5).mover((0, 0, -.06))
        self.folha = quadro_com_foto(2.35, 2.35, ruas(), proprio=.42)
        self.certo, self.errado = alfinete((.10, .85, .35)), alfinete((.98, .16, .12))
        # Constelação: 6 órbitas com 4 satélites cada.
        r = np.random.default_rng(2)
        self.orbitas = [(girar([0, 1, 0], 60 * i).T @ girar([1, 0, 0], 55).T, r.uniform(0, 90)) for i in range(6)]

    def posicoes(self, fase):
        p = []
        for rot, a0 in self.orbitas:
            for j in range(4):
                a = np.radians(a0 + 90 * j + 90 * fase)       # um quarto de volta: a órbita se repete no loop
                p.append(TERRA + rot @ (np.array([np.cos(a), 0, np.sin(a)]) * 7.6))
        return np.array(p)

    def desenhar(self, m, voo, fase, k, n):
        # Os lugares são distantes entre si: esta curva não passa do ponto, como a do motor passaria.
        voo = CAMERA(k)
        m.comecar(voo[:3], voo[3:])
        self.terra.rot = orientar([.05, .12, 1], -52 + 20 * np.sin(2 * np.pi * fase), -12)
        m.corpo(self.terra, SOL)
        m.suavizar_bordas()
        m.atmosfera(self.terra, SOL, [0.25, 0.55, 1.0], 0.016, 0.9, 0.5)
        m.fundo()
        luz = dict(luz=(1.9, 1.85, 1.75), ceu=(.12, .14, .20), chao=(.05, .06, .09))
        sats = self.posicoes(fase)
        no_mapa = 3.95 < k < 5.05
        if not no_mapa:
            for i, p in enumerate(sats):
                if np.linalg.norm(p - m.q[:3]) > 3.5:
                    self.sat.mover(p, girar([0, 1, 0], 25 * i) @ girar([1, 0, 0], 20), .42).desenhar(m, SOL, **luz)
            for rot, _ in self.orbitas:
                a = np.linspace(0, 2 * np.pi, 500)
                c = TERRA + np.stack([np.cos(a), 0 * a, np.sin(a)], 1) @ rot.T * 7.6
                m.particulas(c, .012, .16, [.4, .65, 1.0], desfoque=0)
        if k < 1.1 or k > 5.8:
            self.no_celular(m, fase, k, luz)
        if .8 < k < 2.25 or 4.95 < k < 6.3:
            self.de_perto(m, fase, k, luz)
        if 1.9 < k < 3.1:
            self.sinais(m, fase, k, sats, luz)
        if 2.95 < k < 4.15:
            self.relogios(m, fase, k, luz)
        if no_mapa:
            self.no_chao(m, fase, k, luz)
        return m.terminar(n, 1.08, 1.0, .72)

    def no_celular(self, m, fase, k, luz):
        g = girar([0, 1, 0], 180 + 14 * np.sin(2 * np.pi * fase * 2)) @ girar([1, 0, 0], 6 * np.sin(2 * np.pi * fase * 3))
        y = .03 * np.sin(2 * np.pi * fase * 4)
        self.celular.mover((0, y, 0), g, .92).desenhar(m, SOL, **luz)
        # Ondas de sinal chegando no aparelho.
        a = np.linspace(0, 2 * np.pi, 260)
        for j in range(3):
            s = (fase * 22 + j / 3) % 1
            r = 1.25 * (1 - s) + .25
            p = np.stack([np.cos(a) * r, y - .04 + np.sin(a) * r, np.full(len(a), .2)], 1)
            m.particulas(p, .006, .9 * s * (1 - s) * 4 * .5, [.35, .75, 1.0], desfoque=0)

    def de_perto(self, m, fase, k, luz):
        g = girar([0, 1, 0], -20 + 16 * np.sin(2 * np.pi * fase * 2)) @ girar([1, 0, 0], 8)
        p = SAT + [0, 1.05 + .05 * np.sin(2 * np.pi * fase * 4), 0]
        self.sat.mover(p, g, .85).desenhar(m, SOL, **luz)
        # O relógio atômico que viaja com ele.
        self.relogio(SAT + [0, .0, .2], .48, fase * 360 * 14, m, luz)
        ok = float(suave(k, 5.35, 5.55) * (1 - suave(k, 6.0, 6.2)))
        if ok > 0:
            a = np.linspace(0, 2 * np.pi, 320)
            m.particulas(SAT + [0, .0, .2] + np.stack([np.cos(a), np.sin(a), 0 * a], 1) * (.62 + .25 * ((k * 5) % 1)), .010,
                         ok * (1 - (k * 5) % 1), [.3, 1.0, .45], desfoque=0)

    def relogio(self, centro, esc, seg, m, luz):
        r = self.mostrador + ponteiro(seg / 60 + 40, .46, .065, (.05, .06, .10), .08) + ponteiro(seg / 8 - 70, .68, .045, (.05, .06, .10), .10)
        r += ponteiro(seg, .80, .022, (.95, .15, .10), .12) + tubo([(0, .15), (.07, .15), (.07, .05)], 24, cor=(.95, .68, .22), metal=.8).mover(rot=FRENTE)
        r.mover(centro, girar([0, 1, 0], -8), esc).desenhar(m, SOL, **luz)

    def sinais(self, m, fase, k, sats, luz):
        """Quatro satélites mandam o sinal para o mesmo ponto."""
        alvo = TERRA + 4.22 * unitario([.05, .12, 1])
        perto = np.argsort(-((sats - TERRA) @ unitario([.05, .2, 1])))[:4]
        for j, i in enumerate(perto):
            o = float(suave(k, 2.10 + .12 * j, 2.22 + .12 * j) * (1 - suave(k, 2.95, 3.1)))
            if o <= 0:
                continue
            s = (np.linspace(0, 1, 46, endpoint=False) + fase * 26) % 1
            m.particulas(sats[i] + (alvo - sats[i]) * s[:, None], .035, o * .9, [.3, .85, 1.0], desfoque=0)
            m.particulas(sats[i][None], .5, o * .7, [.4, .8, 1.0], desfoque=0)
        q = float(suave(k, 2.62, 2.75) * (1 - suave(k, 2.98, 3.12)))
        if q > 0:
            cima = unitario([.05, .12, 1])
            lado = unitario(np.cross([0, 1, 0], cima))
            frente = np.cross(cima, lado)
            b = girar([1, 0, 0], 0)
            tombo = girar([1, 0, 0], 30).T      # inclina o marcador para aparecer de frente
            self.certo.mover(alvo, b, 1.5 * q).desenhar(m, SOL, **luz)

    def relogios(self, m, fase, k, luz):
        # O de cima anda no espaço e adianta; o de baixo fica no chão. A diferença aparece exagerada.
        t = max(0.0, k - 3.0)
        self.relogio(RELOGIOS + [0, 1.34, 0], .74, fase * 360 * 14 + 200 * t * t, m, luz)
        self.relogio(RELOGIOS + [0, -.48, 0], .74, fase * 360 * 14, m, luz)
        self.sat.mover(RELOGIOS + [1.25, 2.35, -.3], girar([0, 0, 1], 18), .36).desenhar(m, SOL, **luz)
        a = np.linspace(0, 2 * np.pi, 300)
        m.particulas(RELOGIOS + [0, 1.34, 0] + np.stack([np.cos(a), np.sin(a), 0 * a], 1) * .88, .010,
                     .7 * float(suave(k, 3.4, 3.6)), [1.0, .80, .2], desfoque=0)

    def no_chao(self, m, fase, k, luz):
        incl = girar([1, 0, 0], -34).T          # o mapa deita um pouco, para dar profundidade
        giro = girar([0, 0, 1], 4 * np.sin(2 * np.pi * fase * 3))
        rot = incl @ giro
        base = self.mapa + self.folha
        base.mover(MAPA, rot).desenhar(m, SOL, **luz)
        def lugar(x, y):
            return MAPA + rot @ np.array([x, y, .04]) if False else MAPA + np.array([x, y, .04]) @ rot.T
        de_pe = incl @ girar([1, 0, 0], 62).T
        u = float(suave(k, 4.15, 4.85))
        erro = np.array([1.55, 1.05]) * u
        ini = np.array([-.75, -.55])
        self.certo.mover(lugar(*ini), de_pe, 1.05).desenhar(m, SOL, **luz)
        if u > .02:
            self.errado.mover(lugar(*(ini + erro)), de_pe, 1.05).desenhar(m, SOL, **luz)
            s = np.linspace(0, 1, 26)[:, None]
            m.particulas(np.array([lugar(*(ini + erro * v)) for v in s[:, 0]]), .030, 1.1, [1.0, .3, .2], desfoque=0)
