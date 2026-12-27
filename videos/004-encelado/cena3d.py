"""Renderizador 3D de Encélado: relevo com sombras, jatos com volume, grãos de gelo, Saturno e estrelas.

Unidade: raio de Encélado (252 km). O polo sul fica em +Y, para os jatos subirem na tela.
"""
import json
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange

W, H, FOCAL = 1080, 1920, 1700.0
TAM = 3072                       # lado das texturas polares
ESC = (TAM / 2 - 4) / np.radians(94)   # pixels por radiano de colatitude
NIVEIS = 4
RELEVO = 0.0026                  # altura máxima, exagerada em relação à real
SOL = np.array([-0.88, 0.40, -0.04])
SOL /= np.linalg.norm(SOL)
SATURNO = np.array([190.0, 0.0, -925.0])
R_SAT = 239.0
# As quatro rachaduras, em pixels da vista polar sul de 900 px (35 graus de raio) do mapa da NASA.
RACHADURAS = [
    [(240, 360), (300, 440), (355, 520), (385, 640)],
    [(280, 270), (350, 360), (440, 450), (520, 570), (600, 630)],
    [(440, 290), (490, 360), (540, 430), (590, 500), (620, 600)],
    [(470, 215), (540, 290), (620, 360), (700, 430), (740, 490)],
]


def polar(mapa, sul):
    """Reprojeta o mapa retangular numa vista polar, sem emenda nem distorção no polo."""
    y, x = np.mgrid[0:TAM, 0:TAM].astype(np.float32) - TAM / 2 + 0.5
    colat = np.hypot(x, y) / ESC
    lon = np.arctan2(x, -y)
    th, tw = mapa.shape[:2]
    lat = colat / np.pi * th
    v = (th - lat if sul else lat) - 0.5
    larga = np.concatenate([mapa[:, -4:], mapa, mapa[:, :4]], 1)
    u = (lon / (2 * np.pi) + 0.5) * tw + 3.5
    return cv2.remap(larga, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC,
                     borderMode=cv2.BORDER_REPLICATE)


def ruido(semente):
    """Relevo fino, para o chão não ficar liso quando a câmera chega perto."""
    r = np.random.default_rng(semente)
    s = np.zeros((TAM, TAM), np.float32)
    for sigma, peso in ((0.8, 0.45), (2.2, 0.8), (6, 1.0)):
        g = cv2.GaussianBlur(r.standard_normal((TAM, TAM)).astype(np.float32), (0, 0), sigma)
        s += peso * (g / g.std())
    return s / s.std()


def texturas(arquivo):
    mapa = cv2.cvtColor(cv2.imread(str(arquivo)), cv2.COLOR_BGR2RGB)
    cor, alt = [], []
    for sul in (True, False):
        p = polar(mapa, sul).astype(np.float32) / 255
        lum = p.mean(2)
        h = cv2.GaussianBlur(lum, (0, 0), 2.0) - cv2.GaussianBlur(lum, (0, 0), 30)
        h = np.tanh(h / 0.2) * 0.8 + ruido(7 + sul) * 0.045
        # O mapa já traz sombras; parte delas sai da cor, porque o relevo cria as próprias.
        base = cv2.GaussianBlur(p, (0, 0), 14)
        c = base + (p - base) * 0.8
        cinza = c.mean(2, keepdims=True)
        c = cinza + (c - cinza) * 1.15
        c = np.clip((c * np.array([1.42, 1.52, 1.64]) + 0.08), 0.04, 1.1)
        cor.append(c.astype(np.float32))
        alt.append(h.astype(np.float32))
    # Níveis cada vez mais suaves, para o que está longe não cintilar.
    nc, na = list(cor), list(alt)
    for n in range(1, NIVEIS):
        for t in cor:
            nc.append(cv2.GaussianBlur(t, (0, 0), 0.62 * 2**n))
        for t in alt:
            na.append(cv2.GaussianBlur(t, (0, 0), 0.62 * 2**n))
    return (np.stack(nc) * 220).astype(np.uint8), np.stack(na)


def direcao(px, py):
    """Pixel da vista polar de 900 px -> ponto na esfera."""
    x, y = (px - 450) * 35 / 450, (py - 450) * 35 / 450
    c, a = np.radians(np.hypot(x, y)), np.arctan2(x, -y)
    return np.array([np.sin(c) * np.sin(a), np.cos(c), -np.sin(c) * np.cos(a)])


def jatos(semente=3):
    """Origem, eixo, força, largura e altura de cada jato, ao longo das rachaduras."""
    r = np.random.default_rng(semente)
    o, e, f = [], [], []
    for linha in RACHADURAS:
        linha = np.array(linha, float)
        comp = np.r_[0, np.cumsum(np.hypot(*np.diff(linha, axis=0).T))]
        n = 11
        for k in range(n):
            s = (k + 0.2 + 0.6 * r.random()) / n * comp[-1]
            p = direcao(np.interp(s, comp, linha[:, 0]), np.interp(s, comp, linha[:, 1]))
            d = p + r.normal(0, 0.16, 3)
            o.append(p)
            e.append(d / np.linalg.norm(d))
            f.append([r.uniform(0.35, 1.0) ** 1.3, r.uniform(0.045, 0.085), r.uniform(0.3, 0.65),
                      r.uniform(0, 2 * np.pi), r.integers(14, 22)])
    return np.array(o), np.array(e), np.array(f)


@njit(fastmath=True, inline="always")
def amostra(t, k, x, y, z, s, c):
    """Lê a altura t[k] na direção (x, y, z); s e c são seno e colatitude."""
    e = c * ESC / max(s, 1e-7)
    u, v = x * e + TAM / 2 - 0.5, z * e + TAM / 2 - 0.5
    i, j = int(u), int(v)
    a, b = u - i, v - j
    return (t[k, j, i] * (1 - a) + t[k, j, i + 1] * a) * (1 - b) + (t[k, j + 1, i] * (1 - a) + t[k, j + 1, i + 1] * a) * b


@njit(fastmath=True, inline="always")
def altura(alt, n, x, y, z):
    r = np.sqrt(x * x + y * y + z * z)
    x, y, z = x / r, y / r, z / r
    c = np.arccos(min(1.0, abs(y)))
    return r - 1 - RELEVO * amostra(alt, 2 * n + (0 if y >= 0 else 1), x, y, z, np.sqrt(x * x + z * z), c)


@njit(fastmath=True, inline="always")
def mista(alt, nivel, x, y, z):
    n = int(nivel)
    f = nivel - n
    return altura(alt, n, x, y, z) * (1 - f) + altura(alt, n + 1, x, y, z) * f


@njit(fastmath=True, nogil=True)
def linha_tracar(j, cam, fr, dr, up, cor, alt, sat, sol, img, prof):
    casca = 1 + RELEVO * 1.35
    for i in range(W):
        a, b = (i + 0.5 - W / 2) / FOCAL, -(j + 0.5 - H / 2) / FOCAL
        dx, dy, dz = fr[0] + a * dr[0] + b * up[0], fr[1] + a * dr[1] + b * up[1], fr[2] + a * dr[2] + b * up[2]
        n = 1 / np.sqrt(dx * dx + dy * dy + dz * dz)
        dx, dy, dz = dx * n, dy * n, dz * n
        prof[j, i] = 1e9
        img[j, i, 0] = img[j, i, 1] = img[j, i, 2] = 0
        B = cam[0] * dx + cam[1] * dy + cam[2] * dz
        C = cam[0] ** 2 + cam[1] ** 2 + cam[2] ** 2 - casca * casca
        D = B * B - C
        achou, nivel, nv = False, 0.0, 0
        if D > 0 and -B + np.sqrt(D) > 0:
            raiz = np.sqrt(D)
            t, fim = max(0.0, -B - raiz), -B + raiz
            nivel = min(NIVEIS - 1.001, max(0.0, np.log2(max(1e-6, t * ESC / FOCAL))))
            nv = int(nivel + 0.5)
            ant = t
            for _ in range(90):
                h = altura(alt, nv, cam[0] + t * dx, cam[1] + t * dy, cam[2] + t * dz)
                if h < 0:
                    achou = True
                    break
                ant = t
                t += max(h * 0.7, 0.0004 + 0.0003 * t)
                if t > fim:
                    break
            if achou:
                for _ in range(6):
                    m = (ant + t) / 2
                    if altura(alt, nv, cam[0] + m * dx, cam[1] + m * dy, cam[2] + m * dz) < 0:
                        t = m
                    else:
                        ant = m
        if achou:
            prof[j, i] = t
            x, y, z = cam[0] + t * dx, cam[1] + t * dy, cam[2] + t * dz
            e = max(0.0011, t / FOCAL * 1.2)
            h0 = mista(alt, nivel, x, y, z)
            gx = (mista(alt, nivel, x + e, y, z) - h0) / e
            gy = (mista(alt, nivel, x, y + e, z) - h0) / e
            gz = (mista(alt, nivel, x, y, z + e) - h0) / e
            g = 1 / np.sqrt(gx * gx + gy * gy + gz * gz)
            gx, gy, gz = gx * g, gy * g, gz * g
            luz = gx * sol[0] + gy * sol[1] + gz * sol[2]
            geo = x * sol[0] + y * sol[1] + z * sol[2]
            sombra = 1.0
            if luz > 0 and geo > -0.05:
                s = 0.0015
                for _ in range(22):
                    h = altura(alt, nv, x + s * sol[0], y + s * sol[1], z + s * sol[2]) + 0.0002
                    sombra = min(sombra, max(0.0, 0.5 + h / (0.05 * s + 1e-6)))
                    if sombra <= 0 or h > 2.4 * RELEVO:
                        break
                    s += max(0.0012, h * 0.8)
            r = np.sqrt(x * x + y * y + z * z)
            x, y, z = x / r, y / r, z / r
            k = 0 if y >= 0 else 1
            q = np.arccos(min(1.0, abs(y))) * ESC / max(np.sqrt(x * x + z * z), 1e-7)
            u, v = x * q + TAM / 2 - 0.5, z * q + TAM / 2 - 0.5
            iu, iv = int(u), int(v)
            fu, fv = u - iu, v - iv
            dif = max(0.0, luz) * min(1.0, sombra) * min(1.0, max(0.0, (geo + 0.05) / 0.12))
            # Luz refletida por Saturno, fraca e quente.
            dsx, dsy, dsz = sat[0] - x, sat[1] - y, sat[2] - z
            ds = 1 / np.sqrt(dsx * dsx + dsy * dsy + dsz * dsz)
            ref = max(0.0, (gx * dsx + gy * dsy + gz * dsz) * ds) * 0.13 + 0.035
            borda = (1 - max(0.0, -(gx * dx + gy * dy + gz * dz))) ** 3 * 0.05
            ni = int(nivel)
            for c in range(3):
                alb = 0.0
                for m in range(2):
                    kk = 2 * (ni + m) + k
                    v0 = cor[kk, iv, iu, c] * (1 - fu) + cor[kk, iv, iu + 1, c] * fu
                    v1 = cor[kk, iv + 1, iu, c] * (1 - fu) + cor[kk, iv + 1, iu + 1, c] * fu
                    alb += (v0 * (1 - fv) + v1 * fv) * (nivel - ni if m else 1 - nivel + ni) / 220
                tom = 1.0 if c == 0 else (0.86 if c == 1 else 0.66)
                img[j, i, c] = alb * (0.98 * dif + ref * tom + borda)


@njit(parallel=True)
def tracar(cam, fr, dr, up, cor, alt, sat, sol, img, prof):
    for j in prange(H):
        linha_tracar(j, cam, fr, dr, up, cor, alt, sat, sol, img, prof)


@njit(fastmath=True, nogil=True)
def linha_saturno(j, cam, fr, dr, up, tex, sat, sol, img, prof):
    th, tw = tex.shape[:2]
    ach = 1 / 0.902
    for i in range(W):
        if prof[j, i] < 1e8:
            continue
        a, b = (i + 0.5 - W / 2) / FOCAL, -(j + 0.5 - H / 2) / FOCAL
        dx, dy, dz = fr[0] + a * dr[0] + b * up[0], (fr[1] + a * dr[1] + b * up[1]) * ach, fr[2] + a * dr[2] + b * up[2]
        ox, oy, oz = cam[0] - sat[0], (cam[1] - sat[1]) * ach, cam[2] - sat[2]
        A = dx * dx + dy * dy + dz * dz
        B = ox * dx + oy * dy + oz * dz
        q2 = ox * ox + oy * oy + oz * oz - B * B / A
        dist = np.sqrt(max(q2, 0.0))
        cob = (R_SAT - dist) / (944 / FOCAL)
        if B > 0 or cob <= -0.5:
            continue
        cob = min(1.0, cob + 0.5)
        D = max(0.0, R_SAT * R_SAT - q2)
        t = -B / A - np.sqrt(D / A)
        x, y, z = (ox + t * dx) / R_SAT, (oy + t * dy) / R_SAT, (oz + t * dz) / R_SAT
        luz = max(0.0, x * sol[0] + y * sol[1] + z * sol[2] + 0.04)
        v = min(max((0.5 + np.arcsin(min(1.0, max(-1.0, y))) / np.pi) * th, 0), th - 1.001)
        u = (np.arctan2(x, -z) / (2 * np.pi) + 0.5) * (tw - 2)
        iv, iu = int(v), int(u)
        f = v - iv
        # Sombra dos anéis: faixa fina perto do equador.
        som = 1 - 0.55 * np.exp(-((y + 0.10) / 0.035) ** 2)
        for c in range(3):
            cc = tex[iv, iu, c] * (1 - f) + tex[iv + 1, iu, c] * f
            img[j, i, c] = cob * cc * (luz ** 0.8 * som * 0.95 + 0.012)
        prof[j, i] = 1e7


@njit(parallel=True)
def saturno(cam, fr, dr, up, tex, sat, sol, img, prof):
    for j in prange(H):
        linha_saturno(j, cam, fr, dr, up, tex, sat, sol, img, prof)


@njit(fastmath=True, nogil=True)
def linha_vapor(j, cam, fr, dr, up, o, e, f, fase, prof, out):
    """Brilho dos jatos: integral de cada cone gaussiano ao longo do raio, sem passos."""
    h2, w2 = out.shape
    q = W / w2
    for i in range(w2):
        a, b = ((i + 0.5) * q - W / 2) / FOCAL, -((j + 0.5) * q - H / 2) / FOCAL
        dx, dy, dz = fr[0] + a * dr[0] + b * up[0], fr[1] + a * dr[1] + b * up[1], fr[2] + a * dr[2] + b * up[2]
        n = 1 / np.sqrt(dx * dx + dy * dy + dz * dz)
        dx, dy, dz = dx * n, dy * n, dz * n
        lim = prof[min(H - 1, int((j + 0.5) * q)), min(W - 1, int((i + 0.5) * q))]
        soma = 0.0
        for k in range(o.shape[0]):
            wx, wy, wz = cam[0] - o[k, 0], cam[1] - o[k, 1], cam[2] - o[k, 2]
            bb = dx * e[k, 0] + dy * e[k, 1] + dz * e[k, 2]
            dd = wx * dx + wy * dy + wz * dz
            ee = wx * e[k, 0] + wy * e[k, 1] + wz * e[k, 2]
            den = max(1 - bb * bb, 0.02)
            s = (bb * ee - dd) / den
            s = max(s, 0.0)
            h = ee + s * bb
            if h < 0:
                h = 0.0
                s = max(0.0, -dd)
            px = wx + s * dx - h * e[k, 0]
            py = wy + s * dy - h * e[k, 1]
            pz = wz + s * dz - h * e[k, 2]
            larg = 0.006 + f[k, 1] * h ** 0.85
            d2 = (px * px + py * py + pz * pz) / (larg * larg)
            if d2 > 12:
                continue
            # Some atrás do chão e quando a câmera está dentro do jato.
            vis = min(1.0, max(0.0, (lim - s) / larg + 0.5)) * min(1.0, s / 0.25 + 0.15)
            onda = 0.78 + 0.22 * np.sin(f[k, 4] * h ** 0.7 * 2.2 - fase * (6 + k % 5) + f[k, 3])
            soma += f[k, 0] * np.exp(-d2) * np.exp(-h / f[k, 2]) * (0.012 / larg) ** 0.62 * vis * onda / np.sqrt(den)
        out[j, i] = soma


@njit(parallel=True)
def vapor(cam, fr, dr, up, o, e, f, fase, prof, out):
    for j in prange(out.shape[0]):
        linha_vapor(j, cam, fr, dr, up, o, e, f, fase, prof, out)


@njit(fastmath=True)
def pontos(xy, raio, brilho, z, prof, img, cr, cg, cb):
    """Soma discos macios; os muito próximos ficam grandes e translúcidos, como fora de foco."""
    for k in range(xy.shape[0]):
        x, y, r = xy[k, 0], xy[k, 1], raio[k]
        i0, i1, j0, j1 = int(x - 2 * r - 1), int(x + 2 * r + 2), int(y - 2 * r - 1), int(y + 2 * r + 2)
        if i1 < 0 or j1 < 0 or i0 >= W or j0 >= H:
            continue
        for j in range(max(0, j0), min(H, j1)):
            for i in range(max(0, i0), min(W, i1)):
                if prof[j, i] < z[k]:
                    continue
                d = ((i + 0.5 - x) ** 2 + (j + 0.5 - y) ** 2) / (r * r)
                g = brilho[k] * (np.exp(-d * 1.6) if r < 3 else 0.8 / (1 + np.exp((d - 0.8) * 4)))
                img[j, i, 0] += g * cr
                img[j, i, 1] += g * cg
                img[j, i, 2] += g * cb


class Mundo:
    def __init__(self, mapa_encelado, mapa_saturno, estrelas):
        self.cor, self.alt = texturas(mapa_encelado)
        s = cv2.cvtColor(cv2.imread(str(mapa_saturno)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        self.tex_sat = cv2.GaussianBlur(s, (0, 0), 1.5) ** 1.5 * 1.2
        self.o, self.e, self.f = jatos()
        r = np.random.default_rng(11)
        # Grãos de gelo dos jatos: cada um repete a viagem um número inteiro de vezes no vídeo.
        n = 4200
        self.dono = r.choice(len(self.o), n, p=self.f[:, 0] / self.f[:, 0].sum())
        self.fase = r.random(n)
        self.voltas = r.integers(3, 7, n)
        self.desvio = r.normal(0, 0.075, (n, 3))
        self.tam = r.lognormal(-0.25, 0.6, n)
        # Poeira do anel E, espalhada em volta: dá profundidade quando a câmera anda.
        self.poeira = r.uniform(-1, 1, (2600, 3)) * np.array([3.6, 2.2, 5.0]) + np.array([0, 1.4, 2.0])
        self.poeira = self.poeira[np.linalg.norm(self.poeira, axis=1) > 1.05]
        self.tam_p = r.lognormal(0, 0.5, len(self.poeira))
        d, b = [], []
        for e in json.loads(Path(estrelas).read_text())["features"]:
            ra, dec = np.radians(e["geometry"]["coordinates"])
            d.append([np.cos(dec) * np.sin(ra), -np.sin(dec), -np.cos(dec) * np.cos(ra)])
            b.append(float(e["properties"]["mag"]))
        self.est, self.mag = np.array(d), np.array(b)
        self.img = np.zeros((H, W, 3), np.float32)
        self.prof = np.zeros((H, W), np.float32)
        self.vap = np.zeros((H // 2, W // 2), np.float32)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((x / W - 0.5) * 1.1) ** 2 + ((y / H - 0.5) * 1.1) ** 2
        self.vinheta = (1 - 0.75 * r2)[..., None].astype(np.float32)
        self.grao = [np.random.default_rng(i).normal(0, 0.008, (H, W, 1)).astype(np.float32) for i in range(6)]

    def projetar(self, p, cam, fr, dr, up):
        v = p - cam
        z = v @ fr
        ok = z > 0.02
        v, z = v[ok], z[ok]
        return np.stack([W / 2 + FOCAL * (v @ dr) / z, H / 2 - FOCAL * (v @ up) / z], 1), z, ok

    def quadro(self, cam, alvo, fase, n=0, sol=SOL):
        """fase vai de 0 a 1 no vídeo inteiro; tudo que se move fecha o ciclo em 1."""
        cam, alvo = np.asarray(cam, float), np.asarray(alvo, float)
        fr = alvo - cam
        fr /= np.linalg.norm(fr)
        dr = np.cross(fr, [0, 1, 0])
        dr /= np.linalg.norm(dr)
        up = np.cross(dr, fr)
        img, prof = self.img, self.prof
        tracar(cam, fr, dr, up, self.cor, self.alt, SATURNO, sol, img, prof)
        saturno(cam, fr, dr, up, self.tex_sat, SATURNO, sol, img, prof)

        # Anéis: Encélado gira no plano deles, então aparecem de lado, como uma linha.
        lado = np.cross(SATURNO / np.linalg.norm(SATURNO), [0, 1, 0])
        for a, b, br in ((0, 296, .3), (296, 365, .4), (365, 467, 1.0), (484, 543, .75)):
            for s in (-1, 1):
                xy, z, ok = self.projetar(SATURNO + s * np.outer(np.linspace(a, b, 420), lado) + [0, 0, 0 if a else 300], cam, fr, dr, up)
                m = len(xy)
                pontos(xy, np.full(m, 2.0), np.full(m, 0.17 * br * (b - a) / 100), np.full(m, 9e6), prof, img, 1.0, .88, .7)
        xy, z, ok = self.projetar(self.est * 1e5 + cam, cam, fr, dr, up)
        g = np.clip(10 ** (-0.2 * (self.mag[ok] - 3.2)), 0.05, 1.6)
        pontos(xy, 0.95 + 0.35 * np.clip(g, 0, 1.5), g * 0.75, np.full(len(xy), 9e6), prof, img, .9, .95, 1.0)

        # Suaviza o serrilhado só nas bordas, onde a profundidade muda de repente.
        lim = np.minimum(prof, 50)
        borda = cv2.dilate(lim, None) - cv2.erode(lim, None) > 0.25
        img[borda] = cv2.GaussianBlur(img, (0, 0), 0.8)[borda]

        # Contraluz: o gelo brilha mais quando a câmera olha na direção do Sol.
        contra = 0.55 + 0.75 * max(0.0, float(fr @ sol)) ** 1.5
        vapor(cam, fr, dr, up, self.o, self.e, self.f, 2 * np.pi * fase, prof, self.vap)
        v = cv2.resize(cv2.GaussianBlur(self.vap, (0, 0), 0.8), (W, H), interpolation=cv2.INTER_LINEAR)
        v = (1 - np.exp(-v * 1.15 * contra))[..., None]
        img *= 1 - 0.45 * v
        img += v * np.array([.74, .88, 1.0], np.float32) * 0.92

        idade = (self.fase + fase * self.voltas) % 1
        h = (1.75 * idade)[:, None]
        p = self.o[self.dono] + self.e[self.dono] * h + self.desvio * h
        xy, z, ok = self.projetar(p, cam, fr, dr, up)
        self._graos(xy, z, self.tam[ok] * 0.0011, np.clip((1 - idade[ok]) * 1.5, 0, 1) * 1.1 * contra)
        p = self.poeira + 0.10 * np.sin(2 * np.pi * fase + np.arange(len(self.poeira)))[:, None]
        xy, z, ok = self.projetar(p, cam, fr, dr, up)
        self._graos(xy, z, self.tam_p[ok] * 0.0012, np.full(len(xy), 0.55))

        # Brilho difuso, vinheta, curva de filme e grão.
        q = cv2.resize(np.maximum(img - 0.62, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        q = cv2.GaussianBlur(q, (0, 0), 5) * 0.5 + cv2.GaussianBlur(q, (0, 0), 20) * 0.35
        c = (img + cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)) * self.vinheta
        c = np.clip(c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14), 0, 1)
        c = np.sqrt(c) * 0.55 + c * 0.45
        return np.clip((c + self.grao[n % 6]) * 255, 0, 255).astype(np.uint8)

    def _graos(self, xy, z, raio, brilho):
        r = FOCAL * raio / z
        foco = np.clip(0.35 / z - 0.6, 0, 30)          # desfoque dos grãos perto da lente
        g = np.sqrt(r * r + foco * foco)
        area = np.minimum(1.0, (r / np.maximum(g, 0.9)) ** 2)
        ok = g < 45
        pontos(xy[ok], np.maximum(g, 0.9)[ok], (brilho * np.maximum(area, 0.012) * np.minimum(1, r / 0.9))[ok],
               z[ok], self.prof, self.img, .86, .94, 1.0)
