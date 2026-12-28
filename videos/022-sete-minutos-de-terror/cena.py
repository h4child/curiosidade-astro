"""Os "7 minutos de terror": a chegada do Perseverance a Marte, em 18/02/2021.

Tudo é desenhado aqui, menos o jipe (modelo 3D do Perseverance, da NASA) e os mapas do planeta.
São dois mundos: o espaço (Marte é uma esfera) e o ar e o chão de Marte, onde 1 unidade = 1 metro.
Os tempos comprimem os sete minutos, e as distâncias das cenas aéreas são menores que as reais.
"""
import importlib.util
import json
from pathlib import Path

import cv2
import numpy as np

import cinema
from malha import Malha, abrir, caixa, haste, manta, tubo
from mundo import Corpo, girar, orientar, relevo_da_foto, suave, unitario

_spec = importlib.util.spec_from_file_location("cena018", Path(__file__).resolve().parents[1] / "018-por-do-sol-azul/cena.py")
cena018 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cena018)

PASTA = Path(__file__).parent
T = json.loads((PASTA / "tempos.json").read_text())


def quando(cena, palavra):
    """Segundo em que a palavra é falada."""
    return next(w[1] for w in T[cena]["palavras"] if w[0].lower().startswith(palavra))


ABRE = quando(3, "abriu")           # o paraquedas estoura
TOCA = quando(5, "chão")            # as rodas encostam
ATMOSFERA = quando(2, "atmosfera")
FOGUETES = quando(4, "foguetes")
INI = [c["inicio"] for c in T]
DUR = T[-1]["fim"]

SOL_E = unitario([.80, .42, .40])
SOL_M = unitario([-.55, .52, .65])
NEBLINA = np.array([.50, .31, .18])
VOO = [(0.0, (0, 0, 5), (0, 0, 0)), (3.0, (0, 0, 5), (0, 0, 0))]   # a câmera é calculada em camera()


def mix(a, b, s):
    return np.asarray(a, float) * (1 - s) + np.asarray(b, float) * s


def rampa(t, a, b):
    return float(suave(t, a, b))


# ---------------------------------------------------------------- peças

PICA = dict(cor=(.20, .12, .075), aspereza=.85)
BRANCO = dict(cor=(.78, .76, .72), aspereza=.6, metal=.1)


def escudo():
    """Escudo de calor: cone rombudo de 4,5 m, com o nariz para baixo (-Y)."""
    return tubo([(0, -.78), (.35, -.73), (.62, -.62), (2.25, 0), (2.2, .07), (0, .07)], 64, **PICA)


def traseira():
    m = tubo([(0, .07), (2.2, .07), (1.05, 1.42), (.72, 1.52), (.72, 1.92), (0, 1.92)], 48, **BRANCO)
    for y in (.45, .9):
        r = 2.2 - (y - .07) * (2.2 - 1.05) / 1.35
        m += tubo([(r + .012, y), (r - .02, y + .045)], 48, cor=(.35, .33, .30), metal=.5)
    return m


def paraquedas(raio=10.75):
    """Velame em gomos laranja e brancos, com as cordas até a origem (o alto da cápsula)."""
    lados, aneis = 80, 9
    a = np.linspace(0, 2 * np.pi, lados + 1)
    t = np.linspace(.09, 1.0, aneis + 1) * np.radians(86)
    gomo = 1 + .045 * np.abs(np.sin(a * 20))
    altura = 26.0

    def p(i, j):
        r = raio * np.sin(t[i]) * (gomo[j] if i else 1)
        return (r * np.cos(a[j]), altura + raio * .62 * np.cos(t[i]) + .18 * np.sin(a[j] * 40) * (i == aneis), r * np.sin(a[j]))

    tri, cor = [], []
    r = np.random.default_rng(3)
    padrao = r.random((aneis, 20)) > .5
    for i in range(aneis):
        for j in range(lados):
            q = [p(i, j), p(i, j + 1), p(i + 1, j + 1), p(i + 1, j)]
            c = (.95, .30, .06) if padrao[i, j // 4] else (.92, .88, .80)
            tri += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            cor += [c, c]
    m = Malha(np.array(tri), np.array(cor), proprio=.30, aspereza=.85)
    for j in range(0, lados, 4):
        m += haste(p(aneis, j), (.6 * np.cos(a[j]), 1.9, .6 * np.sin(a[j])), .035, 5, cor=(.82, .80, .74), proprio=.25)
    return m


def descida():
    """Estágio de descida: armação com tanques, manta dourada e oito motores."""
    escuro = dict(cor=(.20, .20, .22), metal=.7, aspereza=.45)
    m = manta((1.7, .42, 1.7), 4, 7, .35, cor=(.90, .62, .22), metal=.75, aspereza=.4)
    m += caixa((2.0, .08, 2.0), cor=(.6, .6, .63), metal=.6).mover((0, .26, 0))
    bola = tubo([(.001, -.36)] + [(.36 * np.sin(x), -.36 * np.cos(x)) for x in np.linspace(.2, np.pi - .2, 9)] + [(.001, .36)],
                28, cor=(.82, .82, .84), metal=.6, aspereza=.35)
    for x in (-.55, .55):
        for z in (-.55, .55):
            m += bola.mover((x, .48, z))
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = np.array([sx * 1.25, .05, sz * 1.25])
            for k in (-1, 1):
                m += haste((sx * .75, .15 * k, sz * .75), c, .055, 8, **escuro)
            for d in (-.17, .17):
                o = c + np.array([d * sz, 0, -d * sx])
                m += tubo([(0, -.42), (.17, -.42), (.075, -.12), (.10, 0), (0, 0)], 20, **escuro).mover(o)
    return m


BOCAIS = [np.array([sx * 1.25 + d * sz, -.45, sz * 1.25 - d * sx]) for sx in (-1, 1) for sz in (-1, 1) for d in (-.17, .17)]


def rocha(r, pontos, tamanhos, alturas):
    """Pedras angulosas apoiadas no chão."""
    import trimesh

    bola = trimesh.creation.icosphere(2)
    tri, cor = [], []
    for (x, z), t, y in zip(pontos, tamanhos, alturas):
        v = bola.vertices * r.uniform(.72, 1.22, (len(bola.vertices), 1)) * r.uniform((.8, .45, .8), (1.4, .9, 1.4)) * t
        tri.append(v[bola.faces] + (x, y + t * .12, z))
        cor.append(np.tile(np.array([.27, .14, .085]) * r.uniform(.55, 1.25), (len(bola.faces), 1)))
    return Malha(np.concatenate(tri), np.concatenate(cor), aspereza=.95)


class Terreno:
    """Chão da cratera Jezero (ilustrativo): dunas, crateras, pedras e a borda da cratera ao longe."""

    def __init__(self, m, lado=420):
        r = np.random.default_rng(21)
        u = np.linspace(-1, 1, lado)
        g = 3200 * np.sign(u) * (.022 * np.abs(u) + .978 * np.abs(u) ** 3.6)
        x, z = np.meshgrid(g, g)
        d = np.hypot(x, z)

        def campo(e, a):
            return cv2.remap(m.fino, ((x * e + a) % 1020).astype(np.float32), ((z * e + a * 2) % 1020).astype(np.float32),
                             cv2.INTER_LINEAR)

        y = (.035 * campo(3.0, 40) + .09 * campo(.55, 300) * suave(d, 4, 25) + 2.2 * campo(.09, 500) * suave(d, 25, 150)
             + 30 * campo(.022, 90) * suave(d, 150, 500))
        y += suave(d, 700, 1300) * (1 - suave(d, 1900, 2800)) * (150 + 90 * campo(.035, 222) + 25 * campo(.16, 9))
        for _ in range(700):
            a, q = r.uniform(0, 6.283), 6 + 900 * r.random() ** 2.2
            raio = min(q * .25, .5 + r.pareto(1.3) * (.6 + q * .015))
            tt = np.hypot(x - np.cos(a) * q, z - np.sin(a) * q) / raio
            y += raio * .22 * np.where(tt < 1, tt ** 2 - 1, 0) + raio * .07 * np.exp(-((tt - 1) / .25) ** 2)
        y *= suave(d, 2.0, 7.0)
        self.g, self.y = g, y
        P = np.stack([x, y, z], -1)
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        N /= np.linalg.norm(N, axis=2, keepdims=True)

        def q(A):
            return np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[:-1, :-1], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 3, A.shape[2])

        # Cor: areia cor de ferrugem, com manchas escuras de rocha em várias escalas.
        mancha = .6 * campo(.035, 640) + .5 * campo(.23, 33) + .3 * campo(1.7, 800)
        s = suave(mancha, -.35, .7)[..., None]
        c = mix([.52, .25, .12], [.17, .10, .07], s) * (1 + .13 * campo(.9, 7) + .06 * campo(5.0, 77))[..., None]
        base = Malha(q(P), nor=q(N), aspereza=.97)
        base.cor[:] = q(c).mean(1)
        self.base = base
        # Pedras: muitas perto do pouso, menos ao longe.
        ang, dist = r.uniform(0, 6.283, 900), 2.6 + 75 * r.random(900) ** 1.8
        pts = np.stack([np.cos(ang) * dist, np.sin(ang) * dist], 1)
        tam = np.minimum(.8, .035 * (1 + r.pareto(1.5, 900))) * (1 + dist / 90)
        tam = np.where(dist < 16, np.minimum(tam, .17), tam)      # pedra grande perto da lente denuncia o 3D
        self.pedras = rocha(r, pts, tam, self.alto(pts[:, 0], pts[:, 1]))

    def alto(self, x, z):
        g = self.g
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        j = np.clip(np.searchsorted(g, z) - 1, 0, len(g) - 2)
        fx, fz = (x - g[i]) / (g[i + 1] - g[i]), (z - g[j]) / (g[j + 1] - g[j])
        y = self.y
        return (y[j, i] * (1 - fx) + y[j, i + 1] * fx) * (1 - fz) + (y[j + 1, i] * (1 - fx) + y[j + 1, i + 1] * fx) * fz


def tranco(t, t0, dura=.6):
    """1 no instante do impacto e some depois."""
    return float(np.exp(-(t - t0) / dura * 3)) if t >= t0 else 0.0


def altura_capsula(t):
    """Altura da cápsula (ou do estágio) no ar, em metros comprimidos."""
    return float(np.interp(t, [INI[3], ABRE, ABRE + .5, INI[4]], [900, 760, 735, 660]))


def altura_jipe(t):
    return float(np.interp(t, [INI[4], FOGUETES + 1.0, INI[5], TOCA - .9, TOCA, DUR], [46, 22, 7.5, 1.9, 0, 0]))


def cabo(t):
    """Quanto o jipe já desceu pelos cabos, em metros."""
    return .9 + 5.5 * rampa(t, FOGUETES + 1.2, INI[4] + 4.2)


class Cena:
    def __init__(self, m):
        cor = m.mapa("marte", 8192)
        alt = relevo_da_foto(cor, 1.2, 30).astype(np.float32)
        self.marte = Corpo(cor, raio=60.0, centro=(0, -66, -20), alt=alt, relevo=.004, ambiente=.004, macio=.04,
                           luz=(1.35, 1.25, 1.15))
        self.marte.rot = orientar(unitario([.1, .9, .42]), -70, 0)
        self.rot0 = self.marte.rot
        self.escudo, self.traseira = escudo(), traseira()
        self.capsula = self.escudo + self.traseira
        self.velame = paraquedas()
        self.estagio = descida()
        jipe = abrir(m.npm / "nasa-3d-resources/3D Models/Mars 2020 Perseverance Rover/Mars 2020 Perseverance Rover.glb",
                     metal=.2, aspereza=.55)
        jipe = jipe.mover(escala=3.0)
        self.jipe = jipe.mover((0, -jipe.tri[..., 1].min(), 0))
        self.chao = Terreno(m)
        r = np.random.default_rng(5)
        n = 420
        a = r.uniform(0, 6.283, n)
        self.pa, self.pv, self.pf = a, r.random(n), r.random(n)
        self.ar = r.random((900, 3))          # poeira no ar e riscos de velocidade

    # ------------------------------------------------------------ câmera
    def camera(self, i, t):
        """(posição, alvo, focal, giro) do instante t na cena i."""
        u = (t - INI[i]) / (T[i]["fim"] - INI[i])
        e = u * u * (3 - 2 * u)
        if i == 0:          # órbita rápida em volta da cápsula, chegando perto
            a = np.radians(mix(-62, 18, e ** .8))
            d = float(mix(19, 9.5, e))
            pos = np.array([np.sin(a) * d, float(mix(5.0, 2.2, e)), np.cos(a) * d])
            return pos, np.array([0, float(mix(3.3, 2.0, e)), 0]), 1750, float(mix(-10, 6, e))
        if i == 1:          # recua até a cápsula virar um ponto
            a = np.radians(mix(20, 48, e))
            d = float(mix(10, 34, e))
            return (np.array([np.sin(a) * d, float(mix(2.5, 9.0, e)), np.cos(a) * d]), np.array([0, float(mix(1.0, -.5, e)), 0]),
                    1700, float(mix(6, -5, e)))
        if i == 2:
            if u < .52:     # de lado, caindo junto
                a = np.radians(mix(68, 30, u / .52))
                d = float(mix(15, 10.5, u / .52))
                return np.array([np.sin(a) * d, float(mix(1.0, 2.4, u / .52)), np.cos(a) * d]), np.array([0, 1.0, 0]), 1650, float(mix(14, 6, u))
            v = (u - .52) / .48  # de baixo, encarando o escudo em brasa
            return (np.array([float(mix(3.8, 1.2, v)), float(mix(-9.5, -6.8, v)), float(mix(7.5, 5.2, v))]),
                    np.array([0, .6, 0]), float(mix(1500, 1900, v)), float(mix(-16, -4, v)))
        h = altura_capsula(t)
        if i == 3:
            if t < ABRE + .55:   # colada na cápsula quando o velame estoura
                v = rampa(t, ABRE - .1, ABRE + .5)
                pos = mix([9.5, h - 1.5, 8.5], [15.0, h - 9, 20.0], v)
                return pos, mix([0, h + 1.5, 0], [0, h + 17, 0], v), float(mix(1700, 1250, v)), float(mix(10, -8, v))
            v = rampa(t, ABRE + .55, INI[4])
            a = np.radians(mix(36, 100, v))
            d = float(mix(25, 46, v))
            return (np.array([np.sin(a) * d, h + float(mix(-10, 30, v)), np.cos(a) * d]), np.array([0, h + float(mix(16, 8, v)), 0]),
                    1250, float(mix(-8, 5, v)))
        hj = altura_jipe(t)
        if i == 4:          # gira em volta do guindaste enquanto ele desce
            a = np.radians(mix(-55, 40, e))
            d = float(mix(17, 14.5, e))
            meio = hj + 1.0 + cabo(t) * .32
            return (np.array([np.sin(a) * d, hj + float(mix(10, 2.2, e)), np.cos(a) * d]), np.array([0, meio, 0]),
                    1500, float(mix(9, -6, e)))
        if i == 5:
            if t < TOCA + .55:   # rente ao chão, vendo as rodas chegarem
                v = rampa(t, INI[5], TOCA + .55)
                return (np.array([float(mix(7.8, 6.2, v)), float(mix(1.1, .75, v)), float(mix(6.0, 4.6, v))]),
                        np.array([0, float(mix(3.4, .5, v)), 0]), 1500, float(mix(-5, 0, v)))
            v = rampa(t, TOCA + .55, INI[6])
            a = np.radians(mix(53, 8, v))
            d = float(mix(7.8, 7.0, v))
            return np.array([np.sin(a) * d, float(mix(1.0, 2.4, v)), np.cos(a) * d]), np.array([0, float(mix(.5, 1.25, v)), 0]), 1600, float(mix(2, -2, v))
        v = (t - INI[6]) / (DUR - INI[6])      # o robô em Marte, subindo devagar
        a = np.radians(mix(-28, -70, v))
        d = float(mix(8.0, 13.0, v))
        return (np.array([np.sin(a) * d, float(mix(1.6, 5.0, v * v)), np.cos(a) * d]), np.array([0, float(mix(2.2, 2.0, v)), 0]),
                1550, float(mix(-4, 4, v)))

    def vista(self, m, i, t):
        """Posiciona a câmera, com tremor nos momentos fortes."""
        pos, alvo, focal, giro = self.camera(i, t)
        treme = (.010 + .05 * tranco(t, 0, .7)) if i == 0 else .006
        if i == 2:
            treme = .012 + .075 * rampa(t, ATMOSFERA - .2, ATMOSFERA + 1.2)
        if i == 3:
            treme = .02 + .55 * tranco(t, ABRE, .8)
        if i == 4:
            treme = .02 + .12 * tranco(t, FOGUETES, 1.2)
        if i == 5:
            treme = .008 + .22 * tranco(t, TOCA, .7)
        d = np.linalg.norm(alvo - pos)
        alvo = alvo + cinema.tremor(t, treme * d / 11)
        pos = pos + cinema.tremor(t, treme * d / 40, 4)
        giro += float(cinema.tremor(t, treme * 8, 9)[0])
        m.comecar(pos, alvo, focal, giro)
        return pos, alvo, focal

    # ------------------------------------------------------------ cenas
    def desenhar(self, m, voo, fase, k, n):
        i, t = min(int(k), len(T) - 1), n / 30
        pos, alvo, focal = self.vista(m, i, t)
        brilho, limiar, expo = 1.0, .70, 1.05
        if i <= 2:
            brilho = self.espaco(m, i, t)
        else:
            self.em_marte(m, i, t)
        # Rastro de movimento da câmera: quanto o alvo andou na tela desde o quadro anterior.
        if i < len(T) and t - 1 / 30 >= INI[i] and not (i == 2 and abs((t - INI[2]) / (T[2]["fim"] - INI[2]) - .52) < .01):
            p0, a0, f0, _ = self.camera(i, t - 1 / 30)
            p1, a1, _, _ = self.camera(i, t)       # sem o tremor, que só borraria a imagem
            v = unitario(a1 - p1) - unitario(a0 - p0)
            dx, dy = float(v @ m.q[6:9]) * focal, -float(v @ m.q[9:12]) * focal
            cinema.rastro(m.img, dx * .7, dy * .7)
        cinema.aberracao(m.img, .012 * tranco(t, ABRE, .7) + .010 * tranco(t, TOCA, .6) + .007 * tranco(t, INI[2], .5)
                         + .004 * rampa(t, ATMOSFERA, ATMOSFERA + 1) * (i == 2))
        # Clarão nos cortes; no fim ele leva de volta ao começo, e o vídeo repete sem emenda.
        clarao = 0.0
        for j, c in enumerate(INI):
            if j in (2, 3, 4, 5):
                clarao = max(clarao, np.exp(-((t - c) / .09) ** 2))
        clarao = max(clarao, np.exp(-((DUR - t) / .14) ** 2) * .9)   # o quadro 0 fica limpo: é a capa
        clarao = max(clarao, .6 * np.exp(-((k - 2.52) / .012) ** 2))
        if clarao > .004:
            m.img[:] = m.img * (1 - clarao) + clarao * np.array([1.0, .78, .55], np.float32)
        quadro = m.terminar(n, expo, brilho, limiar)
        return quadro

    def espaco(self, m, i, t):
        giro = girar([0, 0, 1], -2.2 * t if i < 2 else -3.0 * t)
        self.marte.rot = self.rot0 @ giro
        m.corpo(self.marte, SOL_E)
        m.atmosfera(self.marte, SOL_E, [.95, .52, .32], .006, .65, .35)
        m.fundo()
        s = t
        balanco = girar([1, 0, 0], 6 * np.sin(.9 * s)).T @ girar([0, 0, 1], -14 + 4 * np.sin(1.3 * s)).T
        fogo = rampa(t, ATMOSFERA - .3, ATMOSFERA + 1.4) if i == 2 else 0.0
        luz = dict(luz=(1.35, 1.25, 1.15), ceu=(.035, .045, .07), chao=(.14, .07, .04))
        if fogo > 0:
            escudo_ = self.brasa(fogo, s)
            luz["chao"] = (.16 + .9 * fogo, .08 + .3 * fogo, .05 + .08 * fogo)
            (escudo_ + self.traseira).mover(rot=balanco).desenhar(m, SOL_E, **luz)
        else:
            self.capsula.mover(rot=balanco).desenhar(m, SOL_E, **luz)
        if i == 0:
            self.poeira(m, s, (0, 0, 0), 22, (.9, .6, .45), .25, .012, (-14, -6, -3))
        if i == 1:
            self.sinal(m, t, balanco)
        if fogo > 0:
            self.plasma(m, t, fogo, balanco)
        if i == 2:
            # riscos de ar passando para cima
            self.riscos(m, t, (0, 0, 0), 14, 70 * fogo, (1.0, .55, .25), .55 * fogo)
            cinema.reflexo(m, balanco @ np.array([0, -.8, 0]), .9 * fogo, (1.0, .55, .2))
        else:
            cinema.reflexo(m, m.q[:3] + SOL_E * 500, .8)
        return 1.0 + .6 * fogo

    def poeira(self, m, s, centro, lado, cor, forca, tam, vel):
        p = ((self.ar[:260] * lado + np.asarray(vel) * s) % lado) - lado / 2 + centro
        m.particulas(p, tam, forca, cor, foco=9, desfoque=.12)

    def riscos(self, m, t, centro, lado, vel, cor, forca):
        """Traços verticais: o ar passando depressa."""
        if forca <= 0:
            return
        b = self.ar[:170]
        p = b * [lado, lado * 2, lado]
        p[:, 1] = (p[:, 1] + vel * t) % (lado * 2)
        p += np.asarray(centro) - [lado / 2, lado, lado / 2]
        p = p[np.hypot(p[:, 0] - centro[0], p[:, 2] - centro[2]) > 2.8]
        for j in range(12):
            m.particulas(p + [0, j * lado * .012, 0], lado * .0009, forca * (1 - j / 12), cor, desfoque=0)

    def sinal(self, m, t, balanco):
        """Ondas de rádio saindo da antena, rumo à Terra, um pontinho azul."""
        pos = m.q[:3]
        terra = pos + 400 * unitario(m.q[3:6] + .20 * m.q[6:9] + .17 * m.q[9:12])
        ligado = rampa(t, INI[1] + .2, INI[1] + .9) * (1 - rampa(t, INI[2] - .5, INI[2] - .1))
        m.particulas(terra[None], .75, 2.6, [.35, .62, 1.0], desfoque=0)
        topo = balanco @ np.array([0, 1.9, 0])
        d = unitario(terra - topo)
        a = unitario(np.cross(d, [0, 1, 0]))
        b = np.cross(a, d)
        x = np.linspace(0, 2 * np.pi, 180)[:, None]
        for j in range(5):
            f = (t * .55 + j / 5) % 1
            raio = .25 + 2.6 * f
            anel = topo + d * (16 * f) + (a * np.cos(x) + b * np.sin(x)) * raio
            m.particulas(anel, .028, 1.3 * ligado * (1 - f), [.45, .8, 1.0], desfoque=0)

    def brasa(self, fogo, s):
        """Escudo em brasa: mais quente no nariz e na borda, com as placas visíveis."""
        e = self.escudo.mover()
        meio = self.escudo.tri.mean(1)
        raio = np.hypot(meio[:, 0], meio[:, 2])
        ang = np.arctan2(meio[:, 0], meio[:, 2])
        placas = np.random.default_rng(9).random((12, 40))
        i = np.clip((raio / 2.3 * 11).astype(int), 0, 11)
        j = ((ang / 6.2832 + .5) * 39.9).astype(int)
        calor = .50 * np.exp(-(raio / 1.1) ** 2) + .55 * np.exp(-((raio - 2.15) / .35) ** 2) + .18 + .30 * placas[i, j]
        calor *= 1 + .14 * np.sin(23 * s + 5 * ang + 9 * raio)
        quente = mix([.55, .07, .01], [1.0, .55, .14], np.clip(calor, 0, 1)[:, None])
        e.cor = mix(self.escudo.cor, quente, fogo)
        e.mat = self.escudo.mat.copy()
        e.mat[:, 0] = fogo * np.clip(calor, .15, 1.2) * 1.15
        return e

    def plasma(self, m, t, fogo, balanco):
        r = np.random.default_rng(int(t * 30))
        # Onda de choque: uma casca brilhante logo à frente do escudo.
        a = r.random(2600) * 6.283
        q = r.random(2600) ** .7
        p = np.stack([np.cos(a) * q * 2.7, -1.15 + 1.05 * q ** 2.2 + r.normal(0, .06, 2600), np.sin(a) * q * 2.7], 1)
        m.particulas(p @ balanco.T, .22, .030 * fogo * (1.25 - q), [1.0, .50, .16], desfoque=0)
        m.particulas((np.array([[0, -1.05, 0]])) @ balanco.T, 1.5, .55 * fogo, [1.0, .42, .12], desfoque=0)
        # Cauda de fogo, subindo atrás da cápsula: nuvens largas e fracas, que se fundem.
        n = 3400
        v = r.random(n)
        a = r.random(n) * 6.283
        raio = 2.25 * (1 - .5 * v) + r.normal(0, .08 + .35 * v, n)
        p = np.stack([np.cos(a) * raio, v * 17 - .1, np.sin(a) * raio], 1)
        cor = mix([1.0, .66, .28], [.90, .18, .06], v[:, None])
        m.particulas(p @ balanco.T, .18 + .45 * v, .085 * fogo * (1 - v) ** 1.6, cor, desfoque=0)
        # Fagulhas riscando o céu.
        n = 90
        v = (r.random(n) + t * 1.7) % 1
        a = np.random.default_rng(4).random(n) * 6.283
        raio = 2.2 + 3.2 * v * np.random.default_rng(6).random(n)
        for j in range(7):
            w = v + j * .006
            p = np.stack([np.cos(a) * raio, w * 22 - .5, np.sin(a) * raio], 1)
            m.particulas(p @ balanco.T, .016, 1.3 * fogo * (1 - v) * (1 - j / 7), [1.0, .82, .5], desfoque=0)

    def em_marte(self, m, i, t):
        cena018.ceu_de_marte(m, SOL_M, 0.0, t / DUR)
        h = altura_capsula(t)
        luz = dict(luz=(2.15, 1.75, 1.40), ceu=(.34, .23, .16), chao=(.22, .11, .06))
        alto = m.q[1] > 120
        self.chao.base.desenhar(m, SOL_M, ss=2, foco=((0, 0, 0), 300 if alto else 45), **luz)
        perto = i >= 4
        if perto:
            self.chao.pedras.desenhar(m, SOL_M, ss=2, foco=((0, 0, 0), 30), **luz)
        cinema.chao(m, SOL_M, NEBLINA, 1700.0, 2.0)
        if i == 3:
            self.no_paraquedas(m, t, h, luz)
        else:
            self.pouso(m, i, t, luz)
        cinema.reflexo(m, m.q[:3] + SOL_M * 5000, .65)

    def no_paraquedas(self, m, t, h, luz):
        balanco = girar([0, 0, 1], 5 * np.sin(2.1 * t)) .T @ girar([1, 0, 0], 4 * np.sin(1.6 * t)).T
        topo = np.array([0, h, 0])
        sem_escudo = ABRE + 1.6
        self.traseira.mover(topo, balanco).desenhar(m, SOL_M, **luz)
        # O escudo solta e despenca.
        q = max(0.0, t - sem_escudo)
        onde = topo + balanco @ np.array([q * 1.6, -14 * q * q, q * 2.2])
        self.escudo.mover(onde, balanco @ girar([1, 0, .3], 50 * q).T).desenhar(m, SOL_M, **luz)
        if t > sem_escudo:
            self.estagio.mover(topo + [0, .1, 0], balanco, .9).desenhar(m, SOL_M, **luz)
        # O paraquedas sai embolado e estoura aberto.
        v = (t - (ABRE - .35)) / .75
        if v > 0:
            v = min(v, 1.0)
            larg = .06 + .94 * suave(v, .45, 1.0) + .10 * np.sin(np.pi * min(1, max(0, (t - ABRE - .35) / .5))) * (t > ABRE + .35)
            comp = .15 + .85 * suave(v, 0, .55)
            pulsa = 1 + .025 * np.sin(17 * t) * np.exp(-max(0, t - ABRE) * .8)
            self.velame.mover(topo, balanco, (larg * pulsa, comp, larg * pulsa)).desenhar(
                m, SOL_M, luz=(2.0, 1.7, 1.45), ceu=(.55, .40, .30), chao=(.42, .26, .18))
        self.riscos(m, t, (0, h + 5, 0), 30, 90 if t < ABRE else 38, (1.0, .80, .62), .16 if t < ABRE else .08)

    def pouso(self, m, i, t, luz):
        hj = altura_jipe(t)
        solta = TOCA + .35
        inclina = girar([0, 0, 1], 2.0 * np.sin(2.3 * t) * (t < TOCA)).T
        frente = girar([0, 1, 0], 215)
        jipe = self.jipe.mover((0, hj, 0), inclina @ frente.T, 1.0)
        cinema.sombra_no_chao(m, jipe, SOL_M, .7)
        cinema.sombra_no_chao(m, jipe, (0, 1, 0), .5)          # escurece o chão sob a barriga
        jipe.desenhar(m, SOL_M, **luz, foco=((0, hj + 1, 0), 4.5))
        if i < 6:
            q = max(0.0, t - solta)
            if i == 4 or t < solta:
                he = hj + 1.9 + cabo(t)
                if i == 5:
                    he = 1.9 + 6.4 + max(0.0, hj)
            else:
                he = 1.9 + 6.4
            onde = np.array([-9 * q * q, he + 7 * q + 6 * q * q, -7 * q * q])
            tomba = girar([1, 0, .8], -38 * min(1, q * 1.6)).T @ inclina
            if q < 1.8:
                self.estagio.mover(onde, tomba).desenhar(m, SOL_M, **luz, foco=((0, he, 0), 5))
                if t < solta:
                    for x, z in ((-.7, -.5), (.7, -.5), (0, .75)):
                        a = onde + inclina @ np.array([x, -.2, z])
                        b = np.array([x * .8, hj + 1.45, z * .8])
                        haste(a, b, .022, 5, cor=(.85, .83, .78), proprio=.2).desenhar(m, SOL_M, **luz, foco=((0, he, 0), 5))
                self.jatos(m, t, onde, tomba, rampa(t, FOGUETES - .2, FOGUETES + .25))
        self.no_ar(m, i, t, hj)

    def jatos(self, m, t, onde, rot, forca):
        if forca <= 0:
            return
        r = np.random.default_rng(int(t * 30) + 7)
        for j, b in enumerate(BOCAIS):
            fora = unitario([b[0], -3.2, b[2]])
            v = r.random(420) ** 1.2
            p = b + fora * (v * 4.2)[:, None] + r.normal(0, 1, (420, 3)) * (.03 + .20 * v)[:, None]
            cor = mix([1.0, .92, .78], [.45, .62, 1.0], np.minimum(1, v * 2.2)[:, None])
            tremula = .85 + .15 * np.sin(47 * t + j)
            m.particulas(onde + p @ rot.T, .05 + .17 * v, .20 * forca * tremula * (1 - v) ** 1.7, cor, desfoque=0)

    def no_ar(self, m, i, t, hj):
        """Poeira levantada pelos motores e pelo toque, e a poeira fina do ar."""
        he = hj + 8
        forca = float(np.clip((30 - he) / 20, 0, 1)) * rampa(t, FOGUETES, FOGUETES + .5)
        depois = max(0.0, t - (TOCA + .9))
        forca *= float(np.exp(-depois / .6))
        if forca > .01:
            v = (self.pv + t * (.55 + .5 * self.pf)) % 1
            raio = 1.6 + 15 * v ** .8
            y = .25 + 2.6 * v * self.pf + .4 * v
            p = np.stack([np.cos(self.pa) * raio, y, np.sin(self.pa) * raio], 1)
            cinema.fumaca(m, p, .45 + 2.2 * v, .48 * forca * np.sin(np.pi * v) ** .7, [.56, .33, .19])
        q = t - TOCA
        if 0 <= q < 3.5:
            raio = 1.3 + 5.5 * (1 - np.exp(-q * 1.7)) * (.4 + .6 * self.pv)
            p = np.stack([np.cos(self.pa) * raio, .15 + 1.6 * self.pf * (1 - np.exp(-q * 2)), np.sin(self.pa) * raio], 1)
            cinema.fumaca(m, p, .3 + .45 * q ** .5, .30 * np.exp(-q / .55), [.60, .36, .21])
        p = ((self.ar * [24, 8, 24] + np.array([1.6, .1, .4]) * t) % [24, 8, 24]) - [12, 0, 12]
        m.particulas(p, .008, .35, [1.0, .65, .40], foco=7, desfoque=.25)
