"""A Apollo 13: a explosão, o módulo lunar como bote salva-vidas e a volta à Terra (abril de 1970).

Reais: os modelos 3D do Saturno V e do módulo lunar (NASA), os mapas da Terra e da Lua e o fundo da Via Láctea.
O resto é desenhado aqui. É uma reconstituição ilustrativa, com tamanhos e distâncias fora de escala.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np

import cinema
from malha import Malha, abrir, caixa, haste, manta, placa, tubo
from mar import mar
from mundo import Corpo, girar, relevo_da_foto, suave, unitario

_spec = importlib.util.spec_from_file_location("cena022", Path(__file__).resolve().parents[1] / "022-sete-minutos-de-terror/cena.py")
cena022 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cena022)

T = json.loads((Path(__file__).parent / "tempos.json").read_text())


def quando(cena, palavra):
    return next(w[1] for w in T[cena]["palavras"] if w[0].lower().startswith(palavra))


INI = [c["inicio"] for c in T]
DUR = T[-1]["fim"]
BUM0 = quando(0, "explode")
BUM = quando(3, "estrondo")
REDONDO = quando(12, "quadrados")
FITA = quando(13, "sacos")
FUNCIONA = quando(13, "funcionou")
LIGA = quando(14, "ligaram")
SOLTA = quando(15, "soltaram")
ADEUS = quando(16, "despediram")
PARAQUEDAS = quando(18, "três")
TAU = 2 * np.pi

SOL = unitario([.75, .40, .52])
SOL_M = unitario([-.55, .30, -.78])
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]   # a câmera é calculada em camera()


def mix(a, b, s):
    return np.asarray(a, float) * (1 - s) + np.asarray(b, float) * s


def rampa(t, a, b):
    return float(suave(t, a, b))


def tranco(t, t0, dura=.6):
    return float(np.exp(-(t - t0) / dura * 3)) if t >= t0 else 0.0


# Cada cena: (azimute, distância, altura da câmera, altura do alvo, focal, inclinação), no começo e no fim.
CAM = {
    0: ((25, 10.0, 2.2, -1.55, 1650, -8), (62, 8.5, .8, -1.25, 1650, 4)),
    1: ((-35, 46, 2.0, 9.0, 1500, -5), (15, 58, 12.0, 17.0, 1500, 5)),
    2: ((100, 8.5, -1.2, .1, 1600, 10), (55, 9.5, 1.6, .1, 1600, -3)),
    3: ((48, 8.0, .6, -.2, 1700, 3), (20, 10.5, 2.0, -.2, 1600, -12)),
    4: ((-25, 12, 3.0, 0, 1600, 6), (10, 9.5, 1.5, 0, 1700, -4)),
    5: ((65, 6.0, -.6, -.3, 1700, -10), (38, 8.0, .8, -.3, 1600, 6)),
    6: ((-45, 10.0, 1.0, -.2, 1600, 9), (15, 8.5, 2.2, -.1, 1700, -5)),
    7: ((-12, 9.0, .3, -.2, 1650, -4), (12, 8.0, .6, -.2, 1650, 4)),
    8: ((-58, 11.5, 8.0, 0, 1600, -3), (-34, 10.0, 9.5, 0, 1650, 3)),
    9: ((-20, 9.0, 1.0, -.3, 1600, 8), (25, 12.0, 2.4, -.3, 1600, -6)),
    10: ((130, 10.0, 1.8, -.4, 1700, -12), (175, 8.5, .4, -.3, 1750, 3)),
    11: ((-18, 7.0, .8, -.1, 1700, 5), (18, 6.0, .4, -.1, 1750, -5)),
    12: ((-22, 7.5, 1.0, -.1, 1700, -6), (15, 7.0, .6, -.1, 1700, 4)),
    13: ((28, 7.5, 1.6, -.1, 1700, 6), (-20, 6.0, .7, -.1, 1750, -4)),
    14: ((105, 10.0, -.5, .2, 1550, 12), (130, 12.0, 2.0, .2, 1550, -2)),
    15: ((35, 9.0, .8, -.3, 1650, -8), (5, 9.5, 1.6, -.4, 1600, 6)),
    16: ((-35, 8.0, -1.0, 0, 1600, 8), (20, 10.0, 2.0, 0, 1600, -6)),
    17: ((30, 9.0, 1.5, .8, 1600, -14), (55, 7.5, -2.5, .6, 1700, 10)),
    18: ((20, 44, 3.0, 14.0, 1500, -4), (-25, 34, 7.0, 9.5, 1550, 3)),
}


# ---------------------------------------------------------------- peças

PRATA = dict(cor=(.72, .73, .76), metal=.7, aspereza=.35)
ESCURO = dict(cor=(.10, .10, .11), metal=.5, aspereza=.5)


def cone_de_comando():
    """Cápsula de comando: cone com o escudo de calor para baixo, base em y=0."""
    m = tubo([(0, -.16), (.30, -.12), (.52, 0)], 48, cor=(.28, .18, .11), aspereza=.8)
    m += tubo([(.52, 0), (.50, .04), (.17, .50), (.11, .56), (0, .56)], 48, cor=(.80, .80, .83), metal=.75, aspereza=.28)
    for a in (-.5, .5):
        j = placa(.09, .09, .02, .03, 2, cor=(.03, .05, .09), aspereza=.15)
        m += j.mover((0, .25, .36), girar([1, 0, 0], 34)).mover(rot=girar([0, 1, 0], np.degrees(a)))
    return m


def modulo_de_servico(aberto):
    """Cilindro de raio .52, de y=-1.25 a 0. Com aberto=True, um painel inteiro sumiu."""
    lados = 48
    partes = []
    for i in range(lados):
        if aberto and i < 10:
            continue
        a, b = i / lados * TAU, (i + 1) / lados * TAU
        p = [(.52 * np.sin(x), y, .52 * np.cos(x)) for x, y in ((a, -1.25), (b, -1.25), (b, 0), (a, 0))]
        n = [(np.sin(x), 0, np.cos(x)) for x in (a, b, b, a)]
        cor = (.55, .56, .60) if (i // 8) % 2 else (.70, .71, .74)
        partes.append(Malha(np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]]), cor, metal=.7, aspereza=.36,
                            nor=np.array([[n[0], n[1], n[2]], [n[0], n[2], n[3]]])))
    m = partes[0]
    for x in partes[1:]:
        m = m + x
    m += tubo([(0, -1.25), (.52, -1.25)], 48, **ESCURO) + tubo([(.52, 0), (0, 0)], 48, **PRATA)
    for y in (-1.22, -.62, -.04):
        m += tubo([(.525, y), (.525, y + .03)], 48, cor=(.35, .35, .38), metal=.6)
    m += tubo([(.34, -1.75), (.27, -1.62), (.14, -1.38), (.12, -1.25)], 36, cor=(.32, .26, .22), metal=.8, aspereza=.35)
    for g in range(4):
        jato = caixa((.10, .14, .05), **ESCURO) + tubo([(0, 0), (.035, 0), (.06, .09)], 12, **PRATA).mover((0, .07, 0))
        m += jato.mover((0, -.45, .545)).mover(rot=girar([0, 1, 0], 45 + 90 * g))
    if aberto:
        meio = np.radians(37.5)
        for y, r in ((-.95, .17), (-.55, .17), (-.20, .12)):
            bola = tubo([(.001, -r)] + [(r * np.sin(x), -r * np.cos(x)) for x in np.linspace(.3, np.pi - .3, 7)] + [(.001, r)],
                        20, cor=(.55, .40, .16), metal=.8, aspereza=.4)
            m += bola.mover((.22 * np.sin(meio), y, .22 * np.cos(meio)))
        r = np.random.default_rng(8)
        for _ in range(26):
            a = r.uniform(0, 1.3)
            p = np.array([.45 * np.sin(a), r.uniform(-1.2, -.05), .45 * np.cos(a)])
            m += haste(p, p + r.normal(0, .14, 3), .008, 5, cor=(.45, .30, .16), metal=.6)
    return m


def capacete():
    r = .42
    bola = [(.001, -r)] + [(r * np.sin(x), -r * np.cos(x)) for x in np.linspace(.2, np.pi - .2, 16)] + [(.001, r)]
    m = tubo(bola, 40, cor=(.88, .88, .86), aspereza=.4)
    v = [(.001, -.30)] + [(.30 * np.sin(x), -.30 * np.cos(x)) for x in np.linspace(.3, np.pi - .3, 12)] + [(.001, .30)]
    m += tubo(v, 36, cor=(1.0, .68, .18), metal=.85, aspereza=.14).mover((0, .02, .17), escala=(1.0, .82, .95))
    m += tubo([(.26, -.44), (.33, -.40), (.33, -.30), (.27, -.27)], 36, cor=(.75, .10, .08), metal=.3)
    return m


def copo():
    m = tubo([(0, -.55), (.34, -.55), (.44, .55), (.41, .55), (.32, -.50), (0, -.50)], 48, cor=(.82, .84, .88), metal=.55, aspereza=.2)
    # Água só no fundo: menos de um copo.
    m += tubo([(0, -.50), (.325, -.50), (.366, -.08), (0, -.08)], 48, cor=(.10, .42, .95), metal=.3, aspereza=.08, proprio=.55)
    return m


def filtro_quadrado():
    m = caixa((.80, .80, .50), cor=(.62, .63, .60), metal=.4, aspereza=.45)
    for i in range(9):
        m += caixa((.66, .025, .02), **ESCURO).mover((0, -.28 + i * .07, .26))
    for x in (-.37, .37):
        for y in (-.37, .37):
            m += tubo([(0, 0), (.028, 0), (.02, .02), (0, .02)], 12, **PRATA).mover((x, y, .25), girar([1, 0, 0], 90).T)
    return m


def encaixe_redondo():
    """Painel com um furo redondo, de frente para +Z."""
    m = placa(1.15, 1.15, .06, .08, 3, cor=(.20, .22, .26), metal=.5, aspereza=.45)
    deita = girar([1, 0, 0], 90).T
    m += tubo([(.30, 0), (.40, 0), (.40, .18), (.30, .18), (.30, 0)], 48, cor=(.68, .70, .74), metal=.8, aspereza=.3).mover((0, 0, .03), deita)
    m += tubo([(0, 0), (.30, 0)], 48, cor=(.01, .01, .012), aspereza=1).mover((0, 0, .045), deita)
    return m


class Cena:
    def __init__(self, m):
        cor = m.mapa("lua", 4096)
        alt = relevo_da_foto(cor, 1.0, 16).astype(np.float32)
        self.lua = Corpo(cor, alt=alt, relevo=.006, ambiente=.01, macio=.04, luz=(1.3, 1.28, 1.22))
        self.terra = Corpo(m.terra(4096), ambiente=.004, macio=.07, borda=.15, luz=(1.3, 1.26, 1.18))
        base = m.npm / "nasa-3d-resources/3D Models"
        lm = abrir(base / "Apollo Lunar Module/Apollo Lunar Module.glb", metal=.35, aspereza=.45)
        self.lm = lm.mover((0, -lm.tri[..., 1].min(), 0), escala=1.0).mover(escala=1.35)   # pés em y=0
        self.alto_lm = float(self.lm.tri[..., 1].max())
        v = abrir(base / "Saturn V/Saturn V.glb")
        v.cor[v.cor[:, 2] > v.cor[:, 0] + .3] = (.8, .8, .8)
        self.saturno = v.mover((0, .5, 0)).mover(escala=30.0)
        self.comando = cone_de_comando()
        self.servico, self.aberto = modulo_de_servico(False), modulo_de_servico(True)
        self.capacete, self.copo, self.filtro, self.encaixe = capacete(), copo(), filtro_quadrado(), encaixe_redondo()
        velame = cena022.paraquedas(9.0)
        self.velame = velame
        r = np.random.default_rng(17)
        self.ar = r.random((2400, 3))
        d = r.normal(size=(1500, 3))
        self.dir = d / np.linalg.norm(d, axis=1, keepdims=True)
        self.vel = r.random(1500)
        self.lascas = [placa(.10 + .2 * r.random(), .08 + .2 * r.random(), .015, .02, 2, cor=(.7, .7, .73), metal=.7)
                       for _ in range(14)]
        self.pedacos = r.normal(size=(14, 3))

    # ------------------------------------------------------------ conjunto
    def nave(self, m, rot=None, pos=(0, 0, 0), aberto=False, lunar=True, servico=True, luz=None, escala=1.0):
        """Comando + serviço + módulo lunar acoplado no nariz. A origem é a base da cápsula."""
        peca = self.comando
        if servico:
            peca = peca + (self.aberto if aberto else self.servico).mover((0, -.17, 0))
        if lunar:
            # O módulo lunar fica de cabeça para baixo, preso pelo teto ao nariz da cápsula.
            peca = peca + self.lm.mover((0, -self.alto_lm, 0)).mover((0, .56, 0), girar([1, 0, 0], 180).T)
        rot = np.eye(3) if rot is None else rot
        peca = peca.mover(rot=rot, escala=escala).mover(pos)
        peca.desenhar(m, SOL, **(luz or dict(luz=(1.8, 1.72, 1.6), ceu=(.05, .06, .09), chao=(.07, .10, .17))))

    def deitada(self, t, graus=58):
        """Atitude da nave: inclinada, girando devagar em torno do próprio eixo."""
        return girar([0, 0, 1], graus + 3 * np.sin(TAU * 9 * t / DUR)).T @ girar([0, 1, 0], 25 * np.sin(TAU * 3 * t / DUR)).T

    def centrada(self, m, t, graus=58, **k):
        rot = self.deitada(t, graus)
        meio = -.0 if k.get("servico", True) else 1.0
        self.nave(m, rot=rot, pos=-rot @ np.array([0, meio, 0]), **k)
        return rot

    # ------------------------------------------------------------ fundos
    def astro(self, m, corpo, onde, raio, giro, atm=None):
        """Coloca um astro na direção `onde` (frente, direita, cima) da câmera da cena."""
        corpo.centro = np.asarray(onde, float)
        corpo.raio = raio
        corpo.rot = girar([0.15, 1, 0.05], giro)
        m.corpo(corpo, SOL)
        if atm:
            m.atmosfera(corpo, SOL, atm, .022, .8, .4)

    def ceu(self, m, t, terra=None, lua=None):
        if lua:
            self.astro(m, self.lua, lua[0], lua[1], 30 + 360 * t / DUR)
        if terra:
            self.astro(m, self.terra, terra[0], terra[1], 200 + 720 * t / DUR, [.25, .55, 1.0])
        m.suavizar_bordas()
        m.fundo()

    def poeira(self, m, t, forca=.35, lado=18.0):
        k = round(.5 * DUR / lado)     # voltas inteiras, para o loop fechar
        p = (self.ar[:200] * lado + np.array([k * lado / DUR, 0, 0]) * t) % lado - lado / 2
        p = p[np.linalg.norm(p, axis=1) > 2.5]
        m.particulas(p, .008, forca, [.8, .85, 1.0], foco=8, desfoque=.2)

    # ------------------------------------------------------------ efeitos
    def explosao(self, m, q, centro, forca=1.0):
        """q: segundos desde a explosão."""
        if q < 0 or q > 4:
            return
        centro = np.asarray(centro, float)
        v = .3 + self.vel
        alcance = (1 - np.exp(-q * 2.2)) * 3.6
        p = centro + self.dir * (v * alcance)[:, None]
        apaga = np.exp(-q * 1.5)
        cor = mix([1.0, .9, .65], [1.0, .30, .06], np.minimum(1, q * 1.3 + self.vel * .4)[:, None])
        m.particulas(p, .025 + .05 * self.vel, 1.1 * forca * apaga * (1 - self.vel * .5), cor, desfoque=0)
        m.particulas(centro[None], .5 + 2.5 * q, 2.2 * forca * np.exp(-q * 5), [1.0, .75, .45], desfoque=0)
        cinema.fumaca(m, centro + self.dir[:60] * (alcance * .55 * v[:60])[:, None], .15 + .5 * q ** .6,
                      .22 * forca * np.exp(-q * .9), [.55, .50, .48])
        for i, l in enumerate(self.lascas):
            d = unitario(self.pedacos[i])
            l.mover(centro + d * (.5 + 2.4 * q) * (.6 + .05 * i), girar(self.pedacos[i - 1], 250 * q + 30 * i)).desenhar(
                m, SOL, luz=(2.0, 1.6, 1.3), ceu=(.2, .15, .12), chao=(.4, .2, .1), ss=2)

    def vazamento(self, m, t, origem, direcao, forca=1.0):
        a = self.ar[200:1100]
        v = (a[:, 0] + t * 1.6) % 1
        d = unitario(direcao)
        p = origem + d * (v * 4.2)[:, None] + (a - .5) * (.08 + 1.5 * v)[:, None]
        m.particulas(p, .02 + .10 * v, .16 * forca * (1 - v) ** 1.4, [.80, .90, 1.0], desfoque=0)

    def chama(self, m, t, origem, direcao, forca, comp=3.0, raio=.16):
        if forca <= 0:
            return
        a = self.ar[1100:2300]
        v = (a[:, 0] + t * 7) % 1
        d = unitario(direcao)
        lado = unitario(np.cross(d, [0.3, 1, .2]))
        cima = np.cross(d, lado)
        r = np.sqrt(a[:, 1]) * raio * (1 + 2.2 * v)
        p = origem + d * (v * comp)[:, None] + (lado * np.cos(a[:, 2] * TAU)[:, None] + cima * np.sin(a[:, 2] * TAU)[:, None]) * r[:, None]
        cor = mix([1.0, .92, .72], [1.0, .38, .08], np.minimum(1, v * 1.8)[:, None])
        m.particulas(p, raio * .35 + raio * .7 * v, .20 * forca * (1 - v) ** 1.5, cor, desfoque=0)

    def ondas(self, m, t, origem, destino, forca, cor=(.45, .82, 1.0)):
        d = unitario(np.asarray(destino, float) - origem)
        a = unitario(np.cross(d, [0, 1, 0]))
        b = np.cross(a, d)
        x = np.linspace(0, TAU, 200)[:, None]
        for j in range(5):
            f = (t * .8 + j / 5) % 1
            anel = origem + d * (9 * f) + (a * np.cos(x) + b * np.sin(x)) * (.15 + 1.6 * f)
            m.particulas(anel, .022, 1.5 * forca * (1 - f), cor, desfoque=0)

    # ------------------------------------------------------------ câmera
    def camera(self, i, t):
        if i == 19:      # volta ao primeiro quadro
            v = rampa(t, INI[19], DUR)
            a, b = CAM[0][1], CAM[0][0]
        else:
            v = (t - INI[i]) / (T[i]["fim"] - INI[i])
            v = .5 * v + .5 * v * v * (3 - 2 * v)
            a, b = CAM[i]
        az, d, y, ay, focal, giro = mix(a, b, v)
        r = np.radians(az)
        return np.array([np.sin(r) * d, y, np.cos(r) * d]), np.array([0, ay, 0]), float(focal), float(giro)

    def vista(self, m, i, t):
        pos, alvo, focal, giro = self.camera(i, t)
        treme = .006
        if i == 0:
            treme += .25 * tranco(t, BUM0, .8)
        if i == 1:
            treme = .03
        if i == 3:
            treme += .30 * tranco(t, BUM, 1.0)
        if i == 14:
            treme += .03 * rampa(t, LIGA, LIGA + .5)
        if i == 17:
            treme = .05
        d = np.linalg.norm(alvo - pos)
        alvo = alvo + cinema.tremor(t, treme * d / 11)
        pos = pos + cinema.tremor(t, treme * d / 40, 4)
        giro += float(cinema.tremor(t, treme * 8, 9)[0])
        m.comecar(pos, alvo, focal, giro)
        return pos, alvo, focal

    def longe(self, i, frente, direita, cima):
        """Ponto distante na direção dada em relação à câmera no começo da cena i."""
        pos, alvo, _, _ = self.camera(i, INI[i] if i < 19 else DUR - 1e-3)
        f = unitario(alvo - pos)
        r = unitario(np.cross(f, [0, 1, 0]))
        u = np.cross(r, f)
        return pos + f * frente + r * direita + u * cima

    # ------------------------------------------------------------ quadro
    def desenhar(self, m, voo, fase, k, n):
        i, t = min(int(k), len(T) - 1), n / 30
        pos, alvo, focal = self.vista(m, i, t)
        u = (t - INI[i]) / (T[i]["fim"] - INI[i])
        if i == 1:
            self.lancamento(m, t, u)
        elif i == 18:
            self.pouso(m, t, u)
        else:
            getattr(self, f"cena{0 if i == 19 else i}")(m, t, u, i)
        if t - 1 / 30 >= INI[i] and i != 1:
            p0, a0, _, _ = self.camera(i, t - 1 / 30)
            p1, a1, _, _ = self.camera(i, t)
            v = unitario(a1 - p1) - unitario(a0 - p0)
            cinema.rastro(m.img, float(v @ m.q[6:9]) * focal * .6, -float(v @ m.q[9:12]) * focal * .6)
        cinema.aberracao(m.img, .014 * tranco(t, BUM0, .8) + .018 * tranco(t, BUM, 1.0))
        clarao = 0.0
        for j, c in enumerate(INI[1:19], 1):
            clarao = max(clarao, .85 * np.exp(-((t - c) / .09) ** 2))
        clarao = max(clarao, np.exp(-((t - INI[19]) / .25) ** 2))
        clarao = max(clarao, .9 * np.exp(-((t - BUM - .02) / .10) ** 2), .55 * np.exp(-((t - BUM0 - .02) / .08) ** 2))
        if clarao > .004:
            m.img[:] = m.img * (1 - clarao) + clarao * np.array([1.0, .82, .60], np.float32)
        return m.terminar(n, 1.05, .9, .76)

    # 0: a nave a caminho da Lua; explode na palavra (e o fim do vídeo volta para ela inteira).
    def cena0(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(0, 60, -13, -9), 7.0), lua=(self.longe(0, 90, 17, 24), 6.0))
        ferida = i == 0 and t >= BUM0
        rot = self.centrada(m, t, aberto=ferida)
        self.poeira(m, t)
        if i == 0:
            self.explosao(m, t - BUM0, rot @ np.array([.3, -.8, .4]), .8)

    def lancamento(self, m, t, u):
        mar(m.q, t / DUR, SOL_M, m.fino, 1400.0, m.img, m.prof)
        sobe = 17 * max(0.0, u - .12) ** 2 / .77
        base = np.array([0, 1.2 + sobe, 0])
        luz = dict(luz=(2.3, 1.7, 1.25), ceu=(.30, .30, .42), chao=(.55, .26, .10))
        (caixa((11, 1.0, 11), cor=(.16, .15, .15), aspereza=.9).mover((0, .2, 0))).desenhar(m, SOL_M, **luz, ss=2)
        torre = haste((-4.6, .5, -1), (-4.6, 33, -1), .22, 6, cor=(.55, .16, .10))
        torre += haste((-6.0, .5, -1), (-6.0, 33, -1), .22, 6, cor=(.55, .16, .10))
        for y in range(2, 33, 3):
            torre += haste((-6, y, -1), (-4.6, y + 3, -1), .09, 5, cor=(.55, .16, .10))
            torre += haste((-6, y, -1), (-4.6, y, -1), .09, 5, cor=(.55, .16, .10))
        torre.desenhar(m, SOL_M, **luz, ss=2)
        self.saturno.mover(base).desenhar(m, SOL_M, **luz)
        f = rampa(u, .03, .12)
        for x, z in ((0, 0), (1.3, 1.3), (-1.3, 1.3), (1.3, -1.3), (-1.3, -1.3)):
            self.chama(m, t + x + z, base + [x, .4, z], (0, -1, 0), f * 1.3, 7.0, .75)
        # Nuvens de vapor que se abrem pelo chão.
        a, b, c = self.ar[:260, 0] * TAU, self.ar[:260, 1], self.ar[:260, 2]
        v = (b + t * .35) % 1
        raio = 3 + 26 * v * rampa(u, 0, .45)
        p = np.stack([np.cos(a) * raio, 1 + 5 * v * c, np.sin(a) * raio], 1)
        cor = [.62, .46, .36]
        cinema.fumaca(m, p, 1.0 + 3.4 * v, .55 * f * np.sin(np.pi * v) ** .6, cor)

    def cena2(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(2, 34, 6, -7.5), 5.0), lua=(self.longe(2, 90, -16, 22), 3.5))
        self.centrada(m, t, 66)
        self.poeira(m, t)

    def cena3(self, m, t, u, i):
        self.ceu(m, t, lua=(self.longe(3, 80, 16, 20), 5.0), terra=(self.longe(3, 90, -22, -18), 4.0))
        ferida = t >= BUM
        rot = self.centrada(m, t, 58 + 14 * rampa(t, BUM, BUM + 2.5), aberto=ferida)
        onde = rot @ np.array([.3, -.8, .4])
        self.explosao(m, t - BUM, onde, 1.3)
        if ferida:
            self.vazamento(m, t, onde, rot @ np.array([1, -.3, .8]), rampa(t, BUM + .3, BUM + 1.0))

    def cena4(self, m, t, u, i):
        terra = self.longe(4, 45, -6.0, 11.0)
        self.ceu(m, t, terra=(terra, 4.2))
        rot = self.centrada(m, t, 50, aberto=True)
        self.ondas(m, t, rot @ np.array([0, .4, .6]), terra, rampa(u, .05, .2))
        self.vazamento(m, t, rot @ np.array([.3, -.8, .4]), rot @ np.array([1, -.3, .8]), .5)

    def cena5(self, m, t, u, i):
        self.ceu(m, t, lua=(self.longe(5, 70, -12, 17), 6.0))
        rot = self.deitada(t, 66)
        meio = -rot @ np.array([0, -.75, 0])
        self.nave(m, rot=rot, pos=meio, aberto=True)
        onde = meio + rot @ np.array([.35, -.8, .38])
        self.vazamento(m, t, onde, rot @ np.array([1, -.2, 1]), 1.5)
        m.particulas(onde[None], .16, .7 + .5 * np.sin(17 * t), [1.0, .35, .12], desfoque=0)

    def cena6(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(6, 60, -12, 16), 4.5))
        rot = self.deitada(t, 22)
        self.nave(m, rot=rot, pos=rot @ np.array([0, -.4, 0]), aberto=True)
        # Luz quente acende no módulo lunar: a tripulação se muda.
        liga = rampa(u, .35, .55)
        topo = rot @ np.array([0, .65, .0])
        passos = (self.ar[:40, 0] + t * .7) % 1
        p = topo + rot @ np.array([0, 1, 0]) * (passos * 1.2)[:, None] + (self.ar[:40] - .5) * .08 + m.q[3:6] * -.75
        m.particulas(p, .03, 1.6 * liga * np.sin(np.pi * passos), [1.0, .78, .35], desfoque=0)

    def cena7(self, m, t, u, i):
        self.ceu(m, t, lua=(self.longe(7, 70, 14, 20), 6.0), terra=(self.longe(7, 80, -17, -16), 4.0))
        rot = girar([0, 1, 0], 25 * u).T
        self.lm.mover((0, -self.alto_lm / 2, 0)).mover(rot=rot, escala=1.05).mover((0, 1.05, -1.2)).desenhar(
            m, SOL, luz=(1.8, 1.72, 1.6), ceu=(.07, .08, .12), chao=(.10, .13, .22))
        terceiro = quando(7, "três")
        for j, x in enumerate((-1.05, 0.0, 1.05)):
            aparece = rampa(t, INI[7] + .6 + .35 * j, INI[7] + 1.0 + .35 * j) if j < 2 else rampa(t, terceiro - .1, terceiro + .25)
            if aparece <= 0:
                continue
            boia = .06 * np.sin(1.7 * t + 2 * j)
            gira = girar([0, 1, 0], 14 * np.sin(t + j)).T
            self.capacete.mover((x, -.75 + boia, .9), gira, .2 + .8 * aparece + (.25 * np.sin(np.pi * aparece) if j == 2 else 0)).desenhar(
                m, SOL, luz=(1.7, 1.65, 1.55), ceu=(.22, .25, .32), chao=(.12, .15, .25))
        self.poeira(m, t)

    def cena8(self, m, t, u, i):
        """O caminho em forma de oito: sai da Terra, contorna a Lua e volta."""
        terra, lua = np.array([-2.4, 0, 2.2]), np.array([2.3, 0, -2.4])
        self.astro(m, self.terra, terra, 1.25, 200 + 720 * t / DUR, [.25, .55, 1.0])
        self.astro(m, self.lua, lua, .65, 30 + 90 * u)
        m.suavizar_bordas()
        m.fundo()
        eixo = unitario(lua - terra)
        lado = np.cross([0, 1, 0], eixo)
        dist = np.linalg.norm(lua - terra)

        def rota(s):
            a = np.asarray(s)[..., None] * TAU
            x = (1 - np.cos(a)) / 2            # 0 na Terra, 1 na Lua
            y = np.sin(a) * (.35 + .75 * x ** 4) * np.cos(a / 2) ** 0 * (1 - 0 * x)
            return terra + eixo * (-1.55 + x * (dist + 2.55)) + lado * y * 1.25

        s = np.linspace(0, 1, 420)
        feito = rampa(u, .02, .9)
        p = rota(s)
        m.particulas(p, .018, np.where(s <= feito, 1.5, .25), np.where((s <= feito)[:, None], [1.0, .78, .25], [.55, .65, .85]), desfoque=0)
        agora = rota(feito)
        d = unitario(rota(min(1, feito + .01)) - agora)
        rot = np.stack([unitario(np.cross(d, [0, 0, 1])), d, np.cross(unitario(np.cross(d, [0, 0, 1])), d)], 1)
        self.nave(m, rot=rot, pos=agora + [0, .12, 0], aberto=True, escala=.36)

    def cena9(self, m, t, u, i):
        terra = self.longe(9, 80, 10, 14)
        self.ceu(m, t, terra=(terra, 2.2), lua=(self.longe(9, 22, -7.0, -10.5), 8.5))
        rot = self.centrada(m, t, 72, aberto=True)
        # Fio pontilhado até a Terra, minúscula ao longe.
        a, b = np.array([.6, .5, 0]), np.asarray(terra)
        s = np.linspace(.03, .97, 60)
        anda = (s + t * .03) % 1
        m.particulas(a + (b - a) * anda[:, None], .02 + .14 * anda, .8 * rampa(u, .3, .5), [1.0, .78, .3], desfoque=0)

    def cena10(self, m, t, u, i):
        self.ceu(m, t, lua=(self.longe(10, 60, 13, -10), 7.0))
        frio = rampa(u, .15, .7)
        luz = dict(luz=tuple(mix((1.7, 1.6, 1.5), (.55, .75, 1.15), frio)), ceu=tuple(mix((.06, .07, .1), (.10, .20, .40), frio)),
                   chao=tuple(mix((.1, .1, .15), (.06, .14, .30), frio)))
        rot = self.deitada(t, 28)
        self.nave(m, rot=rot, pos=rot @ np.array([0, -.7, 0]), aberto=True, luz=luz)
        lado = 7.0
        p = (self.ar[:420] * lado + np.array([.10, -.28, .06]) * t) % lado - lado / 2
        m.particulas(p, .014, 1.1 * frio * (.6 + .4 * np.sin(5 * t + 40 * self.ar[:420, 0])), [.70, .88, 1.0], foco=6, desfoque=.3)

    def cena11(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(11, 60, -13, 15), 4.0))
        gira = girar([1, 0, .3], 9 * np.sin(1.1 * t) + 36).T @ girar([0, 1, 0], 20 * t).T
        self.copo.mover((0, .05 + .08 * np.sin(1.3 * t), 0), gira, 1.25).desenhar(
            m, SOL, luz=(1.6, 1.55, 1.5), ceu=(.20, .24, .34), chao=(.10, .14, .26))
        # Gotas soltas, sem gravidade.
        a = self.ar[:26]
        p = np.stack([(a[:, 0] - .5) * 3.0, .7 + a[:, 1] * 1.3 + .08 * np.sin(2 * t + 9 * a[:, 0]), (a[:, 2] - .5) * 2.0], 1)
        m.particulas(p, .025 + .035 * a[:, 2], .9, [.35, .68, 1.0], desfoque=0)
        m.particulas(p + [-.012, .014, .02], .008, 2.0, [1.0, 1.0, 1.0], desfoque=0)
        self.poeira(m, t, .2)

    def peca_solta(self, m, peca, pos, gira, escala=1.0):
        peca.mover(pos, gira, escala).desenhar(m, SOL, luz=(1.75, 1.65, 1.5), ceu=(.20, .22, .30), chao=(.14, .14, .22))

    def cena12(self, m, t, u, i):
        self.ceu(m, t)
        # O ar fica carregado: partículas avermelhadas se juntam.
        junta = rampa(u, .02, .5)
        p = (self.ar[:500] * [7, 7, 5] + np.array([.1, .25, 0]) * t) % [7, 7, 5] - [3.5, 3.5, 2.5]
        m.particulas(p, .016, .55 * junta, [1.0, .36, .14], foco=6, desfoque=.3)
        vem = rampa(t, REDONDO - .5, REDONDO + .6)
        bate = max(0.0, np.sin(9 * (t - REDONDO - .6))) * (t > REDONDO + .6) * np.exp(-max(0, t - REDONDO - .6))
        self.peca_solta(m, self.encaixe, (.72, -.15, 0), girar([0, 1, 0], -18).T, 1.0)
        x = float(mix(-1.35, -.45, vem)) - .18 * bate
        gira = girar([0, 1, 0], float(mix(35, 70, vem)) + 5 * np.sin(2 * t)).T @ girar([0, 0, 1], 6 * np.sin(1.4 * t)).T
        self.peca_solta(m, self.filtro, (x, -.15 + .25 * (1 - vem), .35), gira, .95)
        if t > REDONDO + .6:
            piscar = .5 + .5 * np.sin(14 * t)
            a = np.linspace(0, TAU, 160)
            anel = np.stack([.72 + .52 * np.cos(a), -.15 + .52 * np.sin(a), .25 + 0 * a], 1)
            m.particulas(anel, .014, 1.6 * piscar, [1.0, .16, .10], desfoque=0)

    def cena13(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(13, 60, 14, 16), 4.0))
        junta = rampa(t, INI[13] + .5, FITA + .6)
        gira = girar([0, 1, 0], 25 * np.sin(.8 * t)).T
        self.peca_solta(m, self.filtro, (-.15 - .7 * (1 - junta), -.3, 0), gira)
        # Papelão, saco plástico, mangueira e fita, cada um chegando de um lado.
        papelao = placa(.95, .34, .04, .03, 2, cor=(.55, .36, .17), aspereza=.9)
        self.peca_solta(m, papelao, gira @ np.array([0, .58 + 1.2 * (1 - junta), .0]) + [-.15, -.3, 0], gira @ girar([1, 0, 0], 60 * (1 - junta) + 8).T)
        saco = manta((.62, .30, .46), 4, 6, .9, cor=(.70, .80, .90), metal=.55, aspereza=.18)
        self.peca_solta(m, saco, gira @ np.array([0, .85 + 1.8 * (1 - junta), .0]) + [-.15, -.3, 0], gira)
        a = gira @ np.array([0, 1.0, 0]) + [-.15, -.3, 0]
        cano = None
        ponto = a
        for j in range(1, 9):
            s = j / 8
            prox = a + np.array([1.25 * s, .35 * np.sin(np.pi * s), 0]) * junta + [1.3 * (1 - junta), 0, 0]
            seg = haste(ponto if j > 1 else a + [1.3 * (1 - junta), 0, 0], prox, .085, 14, cor=(.45, .46, .50), metal=.5)
            cano = seg if cano is None else cano + seg
            ponto = prox
        self.peca_solta(m, cano, (0, 0, 0), np.eye(3))
        cola = rampa(t, quando(13, "fita") - .2, quando(13, "fita") + .7)
        for j, (y, ang) in enumerate(((.42, 4), (-.05, -7), (-.38, 3))):
            if cola > j / 3:
                larg = .98 * min(1.0, cola * 3 - j)
                fita = caixa((max(.02, larg), .10, .012), cor=(.62, .64, .68), metal=.7, aspereza=.3)
                self.peca_solta(m, fita, gira @ np.array([0, y, .268]) + [-.15, -.3, 0], gira @ girar([0, 0, 1], ang).T)
        ok = rampa(t, FUNCIONA, FUNCIONA + .4)
        if ok > 0:
            v = self.ar[:220]
            p = (v - .5) * [6, 6, 4]
            p[:, 1] = (p[:, 1] + 1.2 * t) % 6 - 3
            m.particulas(p, .016, 1.3 * ok, [.35, 1.0, .65], desfoque=0)

    def cena14(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(14, 45, 9, 13), 3.2), lua=(self.longe(14, 40, -11, -16), 8.0))
        rot = girar([0, 0, 1], 68).T
        meio = rot @ np.array([0, -.3, 0])
        self.nave(m, rot=rot, pos=meio, aberto=True)
        forca = rampa(t, LIGA, LIGA + .35)
        ponta = meio + rot @ np.array([0, .56 + self.alto_lm - .12, 0])
        self.chama(m, t, ponta, rot @ np.array([0, 1, 0]), 1.2 * forca, 3.2, .18)
        a = self.ar[:120]
        x = (a[:, 0] * 30 - t * (4 + 22 * forca)) % 30 - 15
        p = np.stack([x, (a[:, 1] - .5) * 12, (a[:, 2] - .5) * 8], 1)
        p = p[np.hypot(p[:, 1], p[:, 2]) > 2.2]
        for j in range(8):
            m.particulas(p + [j * .10 * forca, 0, 0], .010, .6 * (1 - j / 8), [.75, .85, 1.0], desfoque=0)

    def cena15(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(15, 26, -5.5, -8.0), 6.0))
        solta = max(0.0, t - SOLTA)
        rot = self.deitada(t, 62)
        vai = 1 - np.exp(-solta / 2.0)
        base = rot @ np.array([0, -.15 + .55 * vai, 0])
        self.nave(m, rot=rot, pos=base, servico=False)
        # O módulo de serviço se afasta girando e mostra o rombo.
        onde = base + rot @ np.array([0, -.17 - 1.15 * vai, 0])
        vira = girar([0, 1, 0], -35 + 12 * solta).T
        self.aberto.mover((0, .62, 0)).mover(rot=rot @ vira).mover(onde + rot @ np.array([0, -.62, 0])).desenhar(
            m, SOL, luz=(2.0, 1.9, 1.75), ceu=(.16, .18, .26), chao=(.14, .18, .30))
        self.poeira(m, t)

    def cena16(self, m, t, u, i):
        self.ceu(m, t, terra=(self.longe(16, 20, 2.5, -10.5), 8.0))
        solta = max(0.0, t - ADEUS)
        rot = girar([0, 0, 1], 25 + 6 * u).T
        luz = dict(luz=(1.9, 1.8, 1.65), ceu=(.07, .08, .12), chao=(.14, .20, .36))
        self.nave(m, rot=rot, pos=rot @ np.array([0, -.3 - .16 * solta, 0]), servico=False, lunar=False, luz=luz, escala=1.35)
        self.lm.mover((0, -self.alto_lm, 0)).mover((0, .56, 0), girar([1, 0, 0], 180).T).mover(escala=1.35).mover(
            rot=rot @ girar([1, 0, .4], 9 * solta).T).mover(rot @ np.array([.10 * solta, -.3 + .36 * solta, -.15 * solta])).desenhar(m, SOL, **luz)
        self.poeira(m, t)

    def cena17(self, m, t, u, i):
        """Reentrada: o escudo em brasa e o rastro de fogo."""
        self.astro(m, self.terra, (0, -66, -12), 60.0, 40 + 3 * t, [.35, .62, 1.0])
        m.suavizar_bordas()
        m.fundo()
        fogo = rampa(u, .02, .25)
        balanco = girar([0, 0, 1], 6 * np.sin(1.4 * t) - 8).T
        e = self.comando.mover()
        e.cor, e.mat = e.cor.copy(), e.mat.copy()
        baixo = e.tri[..., 1].mean(1) < .01
        e.cor[baixo] = mix(e.cor[baixo], (1.0, .50, .14), fogo)
        e.mat[baixo, 0] = .95 * fogo
        e.mover(rot=balanco, escala=2.2).desenhar(m, SOL, luz=(1.6, 1.4, 1.2), ceu=(.05, .06, .1), chao=(.2 + .9 * fogo, .12 + .3 * fogo, .1))
        r = np.random.default_rng(int(t * 30))
        nn = 3200
        v, a = r.random(nn), r.random(nn) * TAU
        raio = 1.2 * (1 - .45 * v) + r.normal(0, .05 + .22 * v, nn)
        p = np.stack([np.cos(a) * raio, v * 10 - .15, np.sin(a) * raio], 1)
        cor = mix([1.0, .68, .30], [.95, .20, .06], v[:, None])
        m.particulas(p @ balanco.T, .09 + .25 * v, .11 * fogo * (1 - v) ** 1.6, cor, desfoque=0)
        q = r.random(1400) ** .7
        a = r.random(1400) * TAU
        p = np.stack([np.cos(a) * q * 1.45, -.55 + .55 * q ** 2.2, np.sin(a) * q * 1.45], 1)
        m.particulas(p @ balanco.T, .12, .05 * fogo * (1.25 - q), [1.0, .55, .18], desfoque=0)
        for j in range(8):
            w = (self.vel[:80] + t * 1.6 + j * .006) % 1
            a = self.ar[:80, 0] * TAU
            raio = 1.2 + 2.6 * w * self.ar[:80, 1]
            p = np.stack([np.cos(a) * raio, w * 13 - .5, np.sin(a) * raio], 1)
            m.particulas(p @ balanco.T, .012, 1.3 * fogo * (1 - w) * (1 - j / 8), [1.0, .82, .5], desfoque=0)

    def pouso(self, m, t, u):
        mar(m.q, t / DUR, SOL_M, m.fino, 700.0, m.img, m.prof)
        h = float(mix(13.0, 1.6, u))
        abre = .15 + .85 * rampa(t, INI[18] + .1, PARAQUEDAS + .5)
        balanco = girar([0, 0, 1], 5 * np.sin(1.8 * t)).T
        base = np.array([0, h, 0])
        luz = dict(luz=(2.4, 1.6, 1.1), ceu=(.40, .36, .48), chao=(.20, .14, .12))
        self.comando.mover(rot=balanco, escala=3.0).mover(base).desenhar(m, SOL_M, **luz)
        topo = base + balanco @ np.array([0, 1.6, 0])
        for j in range(3):
            inclina = girar([0, 1, 0], 120 * j).T @ girar([0, 0, 1], 17 * abre).T
            v = self.velame.mover(escala=(.55 * abre, .5, .55 * abre))
            v.mover((0, -.8, 0)).mover(rot=balanco @ inclina).mover(topo).desenhar(
                m, SOL_M, luz=(2.2, 1.7, 1.4), ceu=(.6, .5, .5), chao=(.4, .26, .2), ss=2)
