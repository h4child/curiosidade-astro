"""Peças do motor 3D: mapas, corpos, câmera e acabamento da imagem. As contas pesadas ficam em nucleo.py."""
import json
from pathlib import Path

import cv2
import numpy as np

import nucleo
from nucleo import H, LONGE, W

SEM_ANEL = np.zeros((1, 4), np.float32)
SEM_FAIXA = np.zeros(2)

# Onde cada imagem fica dentro da PASTA_NPM (cada pacote em PASTA_NPM/<nome>/package). Origem e licença no README.
_AST, _DAT, _SAT = "artastra/package/textures", "astraeus-data/package/src/textures", "satviz/package/public/textures"
MAPAS = {
    "marte": f"{_AST}/8k_mars.jpg", "saturno": f"{_AST}/8k_saturn.jpg", "jupiter": f"{_AST}/jupiter.jpg",
    "sol": f"{_AST}/sun.jpg", "venus": f"{_DAT}/venus-8k-balanced.jpg", "nuvens_venus": f"{_AST}/4k_venus_atmosphere.jpg",
    "lua": "@tracing-the-sky/engine/package/assets/moon_texture.jpg", "relevo_lua": f"{_AST}/ldem_16_uint.jpg",
    "io": f"{_DAT}/io-2k.jpg", "plutao": f"{_DAT}/pluto-4k.jpg", "caronte": f"{_DAT}/charon-2k.jpg",
    "japeto": f"{_DAT}/iapetus-4k.jpg", "terra": "three-globe/package/example/img/earth-blue-marble.jpg",
    "nuvens": "three-globe/package/example/clouds/clouds.png",
    "aneis": "@johnmorrisdotca/wakusei-planets/package/dist/textures/saturn-ring-2048.webp",
    "ceu": "spacekit.js/package/src/assets/skybox/eso_milkyway.jpg", "estrelas": "d3-celestial/package/data/stars.6.json",
}


def unitario(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def direcao(lon, lat):
    """Longitude e latitude, em graus, viram um ponto na esfera de raio 1."""
    a, b = np.radians(lon), np.radians(lat)
    return np.array([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)])


def girar(eixo, graus):
    """Matriz mundo -> corpo de um corpo que girou estes graus em torno do eixo."""
    x, y, z = unitario(eixo)
    a = -np.radians(graus)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def orientar(para, lon, lat):
    """Matriz mundo -> corpo que vira o ponto (lon, lat) do mapa para a direção `para`, com o norte para cima."""
    def base(z, cima):
        x = unitario(np.cross(cima, z))
        return np.stack([x, np.cross(z, x), z])
    z = direcao(lon, lat)
    para = unitario(para)
    a = (0, 1, 0) if abs(z[1]) < .98 else (0, 0, 1)
    b = (0, 1, 0) if abs(para[1]) < .98 else (0, 0, 1)
    return base(z, a).T @ base(para, b)


def niveis(t, n=7):
    """Cópias cada vez menores do mapa, para o que está longe não cintilar."""
    r = [np.ascontiguousarray(t)]
    while len(r) < n:
        t = r[-1]
        r.append(np.ascontiguousarray(cv2.resize(t, (t.shape[1] // 2, t.shape[0] // 2), interpolation=cv2.INTER_AREA)))
    return tuple(r)


def ruido(lado, escalas, semente=0):
    """Ruído suave que se repete sem emenda, com média 0 e desvio 1."""
    r = np.random.default_rng(semente)
    f = np.hypot(np.fft.fftfreq(lado)[:, None], np.fft.rfftfreq(lado)[None])
    s = np.zeros((lado, lado))
    for sigma, peso in escalas:
        g = np.fft.irfft2(np.fft.rfft2(r.standard_normal((lado, lado))) * np.exp(-2 * (np.pi * sigma * f) ** 2), (lado, lado))
        s += peso * g / g.std()
    return (s / s.std()).astype(np.float32)


def suave(x, a, b):
    """Passa de 0 a 1 entre a e b, sem tranco."""
    s = np.clip((x - a) / (b - a), 0, 1)
    return s * s * (3 - 2 * s)


def borrar(t, sigma):
    """Desfoque que dá a volta no mapa, para não marcar a emenda das bordas."""
    p = int(4 * sigma) + 2
    return cv2.GaussianBlur(cv2.copyMakeBorder(t, 0, 0, p, p, cv2.BORDER_WRAP), (0, 0), sigma)[:, p:-p]


def relevo_da_foto(m, fino=1.5, largo=40, forca=0.12):
    """Estima o relevo pela luz do mapa: o que é mais claro que a vizinhança sobe. Não é medida de altitude."""
    l = cv2.cvtColor(m, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    h = borrar(l, fino)
    p = cv2.resize(l, None, fx=1 / 8, fy=1 / 8, interpolation=cv2.INTER_AREA)
    h -= cv2.resize(borrar(p, largo / 8), (l.shape[1], l.shape[0]), interpolation=cv2.INTER_LINEAR)
    return np.tanh(h / forca) * 0.4 + 0.5


def prumo(pos, longe, perto, centro=(0, 0, 0)):
    """Lado de cima da câmera: o norte quando ela está longe do corpo de raio 1 e, perto do chão, o céu."""
    r = np.asarray(pos, float) - centro
    d = np.linalg.norm(r)
    w = 1 - suave(d - 1, perto, longe)
    return unitario(np.array([0, 1, 0]) * (1 - w) + r / d * w)


class Corpo:
    """Esfera com mapa de cor e, se houver, relevo de 0 a 1 multiplicado por `relevo` (em raios do corpo)."""

    def __init__(self, cor, raio=1.0, centro=(0, 0, 0), alt=None, relevo=0.0, detalhe=0.0, achat=1.0,
                 ambiente=0.012, macio=0.0, proprio=0.0, borda=0.0, granulado=0.0, luz=(1, 1, 1)):
        self.cor = cor if isinstance(cor, tuple) else niveis(cor)
        if alt is None:
            alt, relevo = np.zeros((2, 2), np.float32), 0.0
        self.alt = alt if isinstance(alt, tuple) else niveis(alt.astype(np.float32), 7 if relevo else 1)
        self.raio, self.centro, self.relevo, self.detalhe, self.achat = raio, np.array(centro, float), relevo, detalhe, achat
        self.par = [ambiente, macio, proprio, borda, granulado, 1.0]
        self.luz = np.array(luz, float)
        self.rot = np.eye(3)
        self.anel, self.faixa = SEM_ANEL, SEM_FAIXA


class Mundo:
    def __init__(self, npm, via_lactea=1.0):
        self.npm = Path(npm)
        self.fino = ruido(1024, ((1.2, .5), (3, .7), (9, 1.0), (28, .8)), 5) * 0.33
        self.via_lactea = via_lactea
        c = self.mapa("ceu", 4096).astype(np.float32)
        # Tira o fundo cinza e as estrelas da foto, que ficariam borradas; as do catálogo entram como pontos.
        c = cv2.GaussianBlur(cv2.medianBlur(c.astype(np.uint8), 7), (0, 0), 2.0)
        self.ceu = np.ascontiguousarray(c)
        d, b, cores = [], [], []
        for e in json.loads((self.npm / MAPAS["estrelas"]).read_text())["features"]:
            d.append(direcao(-e["geometry"]["coordinates"][0], e["geometry"]["coordinates"][1]))
            b.append(float(e["properties"]["mag"]))
            t = float(np.clip(float(e["properties"].get("bv") or 0.5), -0.3, 1.8))
            cores.append([0.80 + 0.2 * min(1, max(0, t + .3)), 0.92 - 0.12 * max(0, t - .4), 1.0 - 0.38 * max(0, t)])
        self.estrelas, self.mag, self.cor_est = np.array(d), np.array(b), np.array(cores)
        self.img = np.zeros((H, W, 3), np.float32)
        self.prof = np.zeros((H, W), np.float32)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((x / W - 0.5) * 1.1) ** 2 + ((y / H - 0.5) * 1.1) ** 2
        self.vinheta = (1 - 0.7 * r2)[..., None].astype(np.float32)
        self.grao = [np.random.default_rng(i).normal(0, 0.008, (H, W, 1)).astype(np.float32) for i in range(6)]

    def mapa(self, nome, largura=None, modo=cv2.IMREAD_COLOR):
        m = cv2.imread(str(self.npm / MAPAS[nome]), modo)
        if m is None:
            raise FileNotFoundError(self.npm / MAPAS[nome])
        if modo == cv2.IMREAD_COLOR:
            m = cv2.cvtColor(m, cv2.COLOR_BGR2RGB)
        if largura and m.shape[1] != largura:
            m = cv2.resize(m, (largura, largura // 2), interpolation=cv2.INTER_AREA if largura < m.shape[1] else cv2.INTER_LANCZOS4)
        return np.ascontiguousarray(m)

    def terra(self, largura=4096):
        """Terra com nuvens, só o lado do dia."""
        d = self.mapa("terra", largura).astype(np.float32) * 1.25 + 6
        n = self.mapa("nuvens", None, cv2.IMREAD_UNCHANGED)[..., 3]
        n = cv2.resize(n, (largura, largura // 2), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255 * 0.9
        return np.clip(d * (1 - n) + 250 * n, 0, 255).astype(np.uint8)

    def aneis_de_saturno(self):
        """Tabela acumulada de cor e opacidade, e a faixa em raios de Saturno (74.794 a 137.035 km)."""
        t = cv2.imread(str(self.npm / MAPAS["aneis"]), cv2.IMREAD_UNCHANGED)[0].astype(np.float64) / 255
        t[:, :3] = t[:, 2::-1] ** 1.5
        t[:, 3] = np.clip(t[:, 3] * 1.12, 0, 0.99)
        t[:, :3] *= (0.35 + 0.65 * t[:, 3:]) * np.array([1.0, 0.93, 0.80])
        return np.concatenate([np.zeros((1, 4)), np.cumsum(t, 0)]).astype(np.float32), np.array([74794, 137035]) / 60268

    # Cada quadro: comecar(), os objetos de qualquer ordem (os transparentes por último) e terminar().
    def comecar(self, pos, alvo, focal=1700.0, giro=0.0, cima=(0, 1, 0)):
        pos = np.asarray(pos, float)
        fr = unitario(np.asarray(alvo, float) - pos)
        dr = unitario(np.cross(fr, cima))
        up = np.cross(dr, fr)
        c, s = np.cos(np.radians(giro)), np.sin(np.radians(giro))
        dr, up = dr * c + up * s, up * c - dr * s
        self.q = np.concatenate([pos, fr, dr, up, [focal]])
        self.img[:] = 0
        self.prof[:] = LONGE

    def corpo(self, c, sol, opacidade=1.0):
        c.par[5] = opacidade
        nucleo.esfera(self.q, c.centro, float(c.raio), c.rot, c.cor, c.alt, self.fino, float(c.relevo), float(c.detalhe),
                      float(c.achat), np.asarray(sol, float), c.luz, tuple(float(v) for v in c.par), c.anel, c.faixa,
                      self.img, self.prof)

    def suavizar_bordas(self):
        """Tira o serrilhado onde a profundidade muda de repente."""
        lim = np.log(self.prof)
        borda = cv2.dilate(lim, None) - cv2.erode(lim, None) > 0.12
        self.img[borda] = cv2.GaussianBlur(self.img, (0, 0), 0.75)[borda]

    def atmosfera(self, c, sol, cor, altura=0.012, forca=0.5, veu=0.25):
        nucleo.atmosfera(self.q, c.centro, float(c.raio), altura, np.array(cor, float), forca, veu,
                         np.asarray(sol, float), self.img, self.prof)

    def fundo(self, girar_ceu=None, estrelas=1.0):
        q = self.q
        if girar_ceu is not None:
            q = q.copy()
            for k in (3, 6, 9):
                q[k:k + 3] = girar_ceu @ q[k:k + 3]
        nucleo.ceu(q, self.ceu, 0.8 * self.via_lactea, self.img, self.prof)
        z = self.estrelas @ q[3:6]
        ok = z > 0.3
        z = z[ok]
        d = self.estrelas[ok]
        xy = np.stack([W / 2 + q[12] * (d @ q[6:9]) / z, H / 2 - q[12] * (d @ q[9:12]) / z], 1)
        g = np.clip(10 ** (-0.2 * (self.mag[ok] - 3.2)), 0.05, 1.6)
        nucleo.pontos(xy, 0.95 + 0.4 * np.clip(g, 0, 1.5), g * 0.8 * estrelas, np.full(len(xy), LONGE * 0.9),
                      self.cor_est[ok], self.img, self.prof)

    def projetar(self, p):
        q = self.q
        v = p - q[:3]
        z = v @ q[3:6]
        ok = z > 0.004
        v, z = v[ok], z[ok]
        return np.stack([W / 2 + q[12] * (v @ q[6:9]) / z, H / 2 - q[12] * (v @ q[9:12]) / z], 1), z, ok

    def particulas(self, p, tam, brilho, cor, foco=1.0, desfoque=0.35):
        """Grãos em 3D. tam é o raio no mundo; os mais perto que o foco ficam borrados, como numa lente."""
        xy, z, ok = self.projetar(p)
        r = self.q[12] * np.broadcast_to(tam, len(p))[ok] / z
        b = np.clip(desfoque * 60 * (foco / z - 1), 0, 34) / 4
        g = np.sqrt(r * r + b * b)
        area = np.minimum(1.0, (r / np.maximum(g, 0.9)) ** 2)
        m = g < 45
        cores = np.broadcast_to(np.asarray(cor, float), (len(p), 3))[ok][m]
        brilho = np.broadcast_to(brilho, len(p))[ok]
        nucleo.pontos(xy[m], np.maximum(g, 0.9)[m], (brilho * np.maximum(area, 0.012) * np.minimum(1, r / 0.9))[m], z[m],
                      np.ascontiguousarray(cores), self.img, self.prof)

    def terminar(self, n, exposicao=1.0, brilho=1.0, limiar=0.62):
        """Brilho difuso, vinheta, curva de filme e grão."""
        img = self.img
        img *= exposicao
        q = cv2.resize(np.maximum(img - limiar, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        q = np.minimum(q, 4)
        q = cv2.GaussianBlur(q, (0, 0), 5) * 0.5 + cv2.GaussianBlur(q, (0, 0), 22) * 0.35
        c = (img + brilho * cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)) * self.vinheta
        c = np.clip(c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14), 0, 1)
        c = np.sqrt(c) * 0.55 + c * 0.45
        return np.clip((c + self.grao[n % 6]) * 255, 0, 255).astype(np.uint8)
