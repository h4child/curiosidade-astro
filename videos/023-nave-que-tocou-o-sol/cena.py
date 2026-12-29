"""A sonda Parker Solar Probe na coroa do Sol.

Reais: o modelo 3D da sonda (NASA), o mapa do Sol e o fundo da Via Láctea. O Sol aparece muito maior do que a
sonda o veria e o brilho do escudo é ilustrativo.
"""
import json
from pathlib import Path

import numpy as np

import cinema
from malha import abrir
from mundo import Corpo, direcao, girar, suave, unitario

T = json.loads((Path(__file__).parent / "tempos.json").read_text())


def quando(cena, palavra):
    return next(w[1] for w in T[cena]["palavras"] if w[0].lower().startswith(palavra))


INI = [c["inicio"] for c in T]
DUR = T[-1]["fim"]
QUEIMA = quando(0, "queimava")
PASSOU = quando(2, "passou")
AGUENTAR = quando(3, "aguentar")
TRINTA = quando(4, "trinta")
CORRIGE = quando(5, "corrige")
SINAL = quando(5, "sinal")
VIVE = quando(5, "sobreviveu")

R = 60.0
CENTRO = np.array([0.0, -66.0, 0.0])    # o Sol fica embaixo; o escudo aponta para ele
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]   # a câmera é calculada em camera()


def mix(a, b, s):
    return np.asarray(a, float) * (1 - s) + np.asarray(b, float) * s


def rampa(t, a, b):
    return float(suave(t, a, b))


def orbita(az, d, y):
    a = np.radians(az)
    return np.array([np.sin(a) * d, y, np.cos(a) * d])


def tranco(t, t0, dura=.6):
    return float(np.exp(-(t - t0) / dura * 3)) if t >= t0 else 0.0


def altura(t):
    """Distância extra da sonda ao Sol: só na segunda cena ela vem de longe."""
    if INI[1] <= t < INI[2]:
        u = (t - INI[1]) / (T[1]["fim"] - INI[1])
        return float(150 * (1 - u) ** 1.7 + 6)
    return 0.0


# Quanto a superfície do Sol já correu, em graus: dispara na cena da velocidade e fecha uma volta no vídeo.
_t = np.linspace(0, DUR, 2000)
_v = 1 + 5 * suave(_t, PASSOU - .3, PASSOU + .6) * (1 - suave(_t, INI[3] - .4, INI[3] + .2))
_g = np.concatenate([[0], np.cumsum((_v[1:] + _v[:-1]) / 2 * np.diff(_t))])
_g *= 360 / _g[-1]


class Cena:
    def __init__(self, m):
        c = m.mapa("sol", 8192).astype(np.float32) / 255
        c = np.clip(c ** 1.5 * np.array([1.12, .88, .66], np.float32), 0, 1)
        self.sol = Corpo((c * 255).astype(np.uint8), raio=R, centro=CENTRO, proprio=1.02, borda=.55, granulado=.28)
        n = abrir(m.npm / "nasa-3d-resources/3D Models/Parker Solar Probe/Parker Solar Probe.glb", metal=.25, aspereza=.5)
        for k in ("tri", "nor", "uv", "cor", "mat"):       # os 12 primeiros triângulos são um cubo de sobra do arquivo
            setattr(n, k, getattr(n, k)[12:])
        n = n.mover(escala=6.518).mover((0, 0, 1.87 - .2))  # volta à escala original; a origem fica no corpo
        meio = n.tri.mean(1)
        self.face = (meio[:, 2] < -1.45) & (np.hypot(meio[:, 0], meio[:, 1]) < 1.25)
        self.raio_face = np.hypot(meio[:, 0], meio[:, 1])
        self.corpo_nave = girar([1, 0, 0], -90).T           # escudo (-Z do modelo) para baixo (-Y)
        self.nave = n.mover(rot=self.corpo_nave)
        r = np.random.default_rng(11)
        self.ar = r.random((900, 3))
        # Arcos de plasma na parte do Sol que aparece no horizonte.
        p, s, f = [], [], []
        for k in range(16):
            az = k / 16 * 2 * np.pi + r.uniform(-.15, .15)
            incl = r.uniform(.30, .50)
            c0 = np.array([np.sin(incl) * np.sin(az), np.cos(incl), np.sin(incl) * np.cos(az)])
            e = unitario(np.cross(c0, r.normal(size=3)))
            g = np.cross(c0, e)
            larg, alto = r.uniform(.05, .13), r.uniform(.025, .075)
            for _ in range(34):
                u = r.random(130)
                arco = np.sin(np.pi * u)
                p.append(c0 + e * ((u - .5) * larg * r.uniform(.8, 1.1))[:, None]
                         + g * (r.normal(0, .002) + r.normal(0, .005) * arco)[:, None]
                         + c0 * (alto * r.uniform(.7, 1.1) * arco - .002)[:, None])
                s.append(u)
                f.append(np.full(130, r.uniform(.4, 1)))
        self.arcos, self.s, self.forca = np.concatenate(p), np.concatenate(s), np.concatenate(f)

    # ------------------------------------------------------------ câmera
    def camera(self, i, t):
        """(posição, alvo, focal, giro) do instante t na cena i."""
        u = (t - INI[i]) / (T[i]["fim"] - INI[i])
        e = u * u * (3 - 2 * u)
        if i == 0:          # órbita em volta da sonda, com o Sol no horizonte
            return orbita(float(mix(28, 72, e)), float(mix(20, 16, e)), float(mix(2.8, .6, e))), \
                np.array([0, float(mix(-2.9, -2.4, e)), 0]), 1650, float(mix(-7, 4, e))
        if i == 1:          # de cima: o Sol inteiro, crescendo enquanto a sonda chega
            h = np.array([0, altura(t), 0])
            return h + orbita(float(mix(10, 45, e)), float(mix(9, 13, e)), float(mix(20, 13, e))), \
                h + [0, float(mix(-2.5, -3.5, e)), 0], 1600, float(mix(-12, 6, e))
        if i == 2:          # perseguição de lado, o Sol correndo embaixo
            return orbita(float(mix(-8, 18, e)), float(mix(12, 16, e)), float(mix(-.6, 2.8, e))), \
                np.array([float(mix(1.2, -.6, e)), float(mix(-1.3, -1.9, e)), 0]), float(mix(1450, 1600, e)), float(mix(17, 9, e))
        if i == 3:          # por baixo, encarando o escudo
            return orbita(float(mix(30, 80, e)), float(mix(8.0, 6.6, e)), float(mix(-4.6, -3.6, e))), \
                np.array([0, float(mix(-.7, -1.2, e)), 0]), float(mix(1500, 1850, e)), float(mix(-16, -5, e))
        if i == 4:          # sobe para o lado da sombra
            return orbita(float(mix(105, 165, e)), float(mix(11.5, 9.5, e)), float(mix(.2, 6.5, e))), \
                np.array([0, float(mix(-.4, .2, e)), 0]), 1600, float(mix(8, -4, e))
        if i == 5:
            v = rampa(t, VIVE - .5, VIVE + 1.0)      # sozinha, depois a volta por cima
            a = float(mix(mix(185, 235, e), 300, v))
            d = float(mix(mix(13, 17, e), 24, v))
            y = float(mix(mix(1.5, -.8, e), 5.5, v))
            return orbita(a, d, y), np.array([0, float(mix(mix(.6, 1.6, e), -2.0, v)), 0]), 1600, float(mix(-6, 7, e))
        v = (t - INI[6]) / (DUR - INI[6])            # volta ao primeiro quadro
        e = v * v * (3 - 2 * v)
        return orbita(float(mix(-42, 28, e)), float(mix(26, 20, e)), float(mix(5.5, 2.8, e))), \
            np.array([0, float(mix(1.6, -2.9, e)), 0]), 1650, float(mix(6, -7, e))

    def vista(self, m, i, t):
        pos, alvo, focal, giro = self.camera(i, t)
        treme = .006
        if i == 0:
            treme = .006 + .09 * tranco(t, QUEIMA, .9)
        if i == 2:
            treme = .01 + .07 * rampa(t, PASSOU - .2, PASSOU + .7)
        if i == 3:
            treme = .012 + .035 * rampa(t, AGUENTAR, AGUENTAR + 1)
        if i == 5:
            treme = .014 + .12 * tranco(t, VIVE, .7)
        d = np.linalg.norm(alvo - pos)
        alvo = alvo + cinema.tremor(t, treme * d / 11)
        pos = pos + cinema.tremor(t, treme * d / 40, 4)
        giro += float(cinema.tremor(t, treme * 8, 9)[0])
        m.comecar(pos, alvo, focal, giro)
        return pos, alvo, focal

    # ------------------------------------------------------------ quadro
    def nave_no_instante(self, t, i):
        quente = rampa(t, QUEIMA - .4, QUEIMA + .3) * (1 - rampa(t, INI[1] - .6, INI[1])) * .5
        quente = max(quente, rampa(t, INI[3], AGUENTAR + .6) * (1 - rampa(t, INI[4], INI[4] + 1.2)))
        quente = .22 + .78 * quente
        n = self.nave.mover()
        n.cor, n.mat = self.nave.cor.copy(), self.nave.mat.copy()
        f = self.face
        calor = (.70 + .30 * np.exp(-((self.raio_face[f] - 1.1) / .3) ** 2)) * (1 + .08 * np.sin(9 * t + 7 * self.raio_face[f]))
        cor = mix([.95, .32, .06], [1.0, .72, .32], np.clip(quente * calor, 0, 1)[:, None])
        n.cor[f] = mix(self.nave.cor[f], cor, quente)
        n.mat[f, 0] = quente * calor * .95
        # Balanço leve; quando está sozinha, o Sol quase pega a borda e ela se endireita.
        ang = 2.5 * np.sin(2 * np.pi * 8 * t / DUR)
        if i == 5:
            q = t - (CORRIGE - 1.0)
            if 0 < q < 2.6:
                ang += 17 * np.sin(np.pi * min(1, q / 2.6)) ** 2 * np.cos(2.4 * q)
        rot = girar([0, 0, 1], ang).T @ girar([1, 0, 0], 1.8 * np.sin(2 * np.pi * 6 * t / DUR)).T
        return n, rot

    def desenhar(self, m, voo, fase, k, n):
        i, t = min(int(k), len(T) - 1), n / 30
        pos, alvo, focal = self.vista(m, i, t)
        h = np.array([0, altura(t), 0])
        giro = float(np.interp(t, _t, _g))
        self.sol.rot = girar([1, 0, 0], 90) @ girar([0, 0, 1], giro)
        m.corpo(self.sol, [0, 1, 0])
        lado = CENTRO + unitario(m.q[:3] - CENTRO) * R * 3     # a coroa brilha por todos os lados
        m.atmosfera(self.sol, lado - CENTRO, [1.0, .40, .09], .012, .80, .10)
        m.atmosfera(self.sol, lado - CENTRO, [1.0, .30, .07], .060, .17, 0.0)
        m.fundo()
        onda = .45 + .55 * np.sin(2 * np.pi * (self.s * 3 - fase * 14)) ** 2
        arcos = CENTRO + R * (self.arcos @ girar([0, 1, 0], 360 * fase))
        m.particulas(arcos, .11, .05 * self.forca * onda, [1.0, .46, .13], desfoque=0)

        nave, rot = self.nave_no_instante(t, i)
        nave = nave.mover(h, rot)
        nave.desenhar(m, (0, -1, 0), luz=(2.3, 1.45, .80), ceu=(.20, .25, .38), chao=(.55, .24, .07),
                      foco=(h + [0, .5, 0], 4.5))
        # Luz de apoio vinda de um lado, para a sombra não virar um buraco preto.
        self.vento(m, i, t, h)
        if i == 3:
            self.calor(m, t, h, rot)
        if i == 5:
            self.sozinha(m, t, rot)
        cinema.reflexo(m, m.q[:3] + unitario(CENTRO + [0, R * .99, -R * .42] - m.q[:3]) * 500, .35, (1.0, .55, .2))

        if t - 1 / 30 >= INI[i]:
            p0, a0, f0, _ = self.camera(i, t - 1 / 30)
            p1, a1, _, _ = self.camera(i, t)
            v = unitario(a1 - p1) - unitario(a0 - p0)
            if i != 1:
                cinema.rastro(m.img, float(v @ m.q[6:9]) * focal * .7, -float(v @ m.q[9:12]) * focal * .7)
        cinema.aberracao(m.img, .012 * tranco(t, QUEIMA, .7) + .010 * tranco(t, VIVE, .7) + .008 * tranco(t, PASSOU, .6))
        clarao = 0.0
        for c in INI[1:]:
            clarao = max(clarao, np.exp(-((t - c) / .09) ** 2))
        clarao = max(clarao, .55 * np.exp(-((t - VIVE) / .12) ** 2))
        if clarao > .004:
            m.img[:] = m.img * (1 - clarao) + clarao * np.array([1.0, .80, .52], np.float32)
        return m.terminar(n, 1.0, .9, .80)

    def vento(self, m, i, t, h):
        """Partículas do vento solar; na cena da velocidade viram riscos."""
        # Sobem a partir do Sol; o período cabe um número inteiro de vezes no vídeo.
        lado = np.array([26.0, 20.0, 26.0])
        vel = np.array([0.0, 20.0 * 40 / DUR, 0.0])
        p = (self.ar[:420] * lado + vel * t) % lado - lado / 2 + h
        longe = np.hypot(p[:, 0], p[:, 2] - h[2]) > 3.0
        m.particulas(p[longe], .018, .55, [1.0, .62, .25], foco=11, desfoque=.18)
        if i == 2:
            f = rampa(t, PASSOU - .2, PASSOU + .6)
            b = self.ar[420:640]
            q = b * [44, 16, 24]
            q[:, 0] = (q[:, 0] - 75 * t) % 44 - 22
            q -= [0, 8, 12]
            q = q[np.hypot(q[:, 1], q[:, 2]) > 3.2]
            for j in range(14):
                m.particulas(q + [j * .16, 0, 0], .016, .75 * f * (1 - j / 14), [1.0, .72, .40], desfoque=0)

    def calor(self, m, t, h, rot):
        """Labaredas de calor escorrendo pela borda do escudo."""
        f = rampa(t, AGUENTAR - .4, AGUENTAR + .8)
        r = np.random.default_rng(4)
        n = 900
        a, v = r.random(n) * 6.283, (r.random(n) + t * .9) % 1
        raio = 1.2 + 1.3 * v + r.normal(0, .05, n)
        p = np.stack([np.cos(a) * raio, -1.75 + 1.9 * v ** 1.6, np.sin(a) * raio], 1)
        m.particulas(p @ rot.T + h, .05 + .12 * v, .11 * (.25 + .75 * f) * (1 - v) ** 1.5,
                     mix([1.0, .75, .35], [.95, .25, .05], v[:, None]), desfoque=0)

    def sozinha(self, m, t, rot):
        # Sensores na borda da sombra piscam; jatos curtos endireitam a nave.
        pisca = rampa(t, CORRIGE - .9, CORRIGE - .6) * (1 - rampa(t, CORRIGE + .9, CORRIGE + 1.3))
        cantos = np.array([[x, -1.15, z] for x in (-1.05, 1.05) for z in (-.6, .6)]) @ rot.T
        m.particulas(cantos, .09, 2.4 * pisca * (np.sin(22 * t) > 0), [1.0, .12, .08], desfoque=0)
        jato = rampa(t, CORRIGE - .1, CORRIGE + .1) * (1 - rampa(t, CORRIGE + .7, CORRIGE + 1.0))
        if jato > 0:
            r = np.random.default_rng(int(t * 30))
            for x in (-.95, .95):
                v = r.random(300)
                p = np.array([x, -.6, 0]) + np.stack([np.sign(x) * v * 1.8, v * .2, 0 * v], 1) + r.normal(0, .12, (300, 3)) * v[:, None]
                m.particulas(p @ rot.T, .03 + .09 * v, .22 * jato * (1 - v), [.65, .80, 1.0], desfoque=0)
        # O sinal sobe até a Terra, um pontinho azul.
        liga = rampa(t, SINAL - .9, SINAL - .3)
        if liga <= 0:
            return
        terra = m.q[:3] + 400 * unitario(m.q[3:6] + .24 * m.q[6:9] + .24 * m.q[9:12])
        m.particulas(terra[None], 1.1, 2.8 * liga, [.30, .60, 1.0], desfoque=0)
        topo = rot @ np.array([0, 1.6, 0])
        d = unitario(terra - topo)
        a = unitario(np.cross(d, [0, 1, 0]))
        b = np.cross(a, d)
        x = np.linspace(0, 2 * np.pi, 200)[:, None]
        for j in range(5):
            f = (t * .8 + j / 5) % 1
            raio = .3 + 2.4 * f
            anel = topo + d * (14 * f) + (a * np.cos(x) + b * np.sin(x)) * raio
            m.particulas(anel, .03, 1.5 * liga * (1 - f), [.45, .82, 1.0], desfoque=0)
