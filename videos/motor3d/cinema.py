"""Efeitos de câmera e de ar: tremor, rastro de movimento, aberração de lente, reflexo do Sol, fumaça e poeira,
neblina e grão de chão por pixel. Tudo opcional: a cena chama o que quiser antes de m.terminar()."""
import cv2
import numpy as np
from numba import njit

from nucleo import H, LONGE, W, raio_da_tela


def tremor(t, forca, semente=0):
    """Deslocamento de câmera na mão: soma de senos rápidos. Devolve um vetor de 3 posições."""
    f = np.array([[17.3, 29.1, 7.7], [23.9, 13.1, 31.7], [19.7, 27.3, 11.3]])
    p = np.arange(9).reshape(3, 3) * 1.7 + semente
    return forca * np.sin(f * t + p).sum(1) / 1.8


def rastro(img, dx, dy, passos=6):
    """Borrão de movimento de (dx, dy) pixels."""
    n = np.hypot(dx, dy)
    if n < 3:
        return
    k = min(1.0, 70 / n)
    dx, dy = dx * k, dy * k
    soma = img.copy()
    for i in range(1, passos):
        s = i / (passos - 1) - .5
        soma += cv2.warpAffine(img, np.float32([[1, 0, dx * s], [0, 1, dy * s]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        if i == passos - 1:
            break
    img[:] = soma / passos


def aberracao(img, forca):
    """Separa o vermelho e o azul nas bordas, como uma lente levando um tranco."""
    if forca < .0005:
        return
    for c, e in ((0, 1 + forca), (2, 1 - forca)):
        M = np.float32([[e, 0, W / 2 * (1 - e)], [0, e, H / 2 * (1 - e)]])
        img[..., c] = cv2.warpAffine(img[..., c], M, (W, H), borderMode=cv2.BORDER_REFLECT)


def reflexo(m, ponto, forca=1.0, cor=(1.0, .85, .65)):
    """Reflexo de lente de uma luz forte que está na tela e não está tampada."""
    xy, z, ok = m.projetar(np.asarray(ponto, float)[None])
    if not len(xy):
        return
    x, y = xy[0]
    if not (0 <= x < W and 0 <= y < H) or m.prof[int(y), int(x)] < z[0] * .9:
        return
    w, h = W // 4, H // 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) * 4
    r = np.zeros((h, w), np.float32)
    r += .30 * np.exp(-np.abs(yy - y) / 5) * np.exp(-np.abs(xx - x) / 420)      # risco horizontal
    r += .16 * np.exp(-np.hypot(xx - x, yy - y) / 150)
    camada = r[..., None] * np.array(cor, np.float32)
    for s, raio, f in ((.55, 60, .05), (1.25, 34, .07), (1.7, 110, .035), (2.1, 22, .08)):
        cx, cy = x + (W / 2 - x) * s, y + (H / 2 - y) * s
        d = np.hypot(xx - cx, yy - cy)
        camada += (f * np.clip((raio - d) / 8, 0, 1))[..., None] * np.array((.45, .75, 1.0), np.float32)
    m.img += forca * cv2.resize(camada, (W, H), interpolation=cv2.INTER_LINEAR)


@njit(fastmath=True, nogil=True)
def _fumaca(xy, raio, alfa, z, cor, gira, ruido, img, prof):
    n = ruido.shape[0]
    for k in range(xy.shape[0]):
        x, y, r = xy[k, 0], xy[k, 1], raio[k]
        i0, i1, j0, j1 = max(0, int(x - r)), min(W, int(x + r) + 1), max(0, int(y - r)), min(H, int(y + r) + 1)
        e = 110.0 / max(r, 1.0)
        for j in range(j0, j1):
            for i in range(i0, i1):
                if prof[j, i] < z[k]:
                    continue
                u, v = (i - x) / r, (j - y) / r
                d = u * u + v * v
                if d >= 1:
                    continue
                t = ruido[int((v * r * e + gira[k] * 7) % n), int((u * r * e + gira[k]) % n)]
                a = alfa[k] * (1 - d) ** 1.6 * max(0.0, min(1.6, 1 + 1.6 * t))
                a = min(a, .95)
                luz = 1 - .28 * v + .10 * t      # mais claro em cima
                for c in range(3):
                    img[j, i, c] = img[j, i, c] * (1 - a) + a * cor[c] * luz


def fumaca(m, p, tam, alfa, cor):
    """Nuvens de poeira ou fumaça que tampam o que está atrás. p: centros no mundo; tam: raio no mundo."""
    xy, z, ok = m.projetar(p)
    if not len(z):
        return
    r = np.minimum(m.q[12] * np.broadcast_to(tam, len(p))[ok] / z, 420)
    a = np.broadcast_to(alfa, len(p))[ok] * np.clip((z - .6) / 2.0, 0, 1)   # some perto da lente
    o = np.argsort(-z)
    o = o[a[o] > .004]
    gira = np.arange(len(p))[ok] * 97.0
    _fumaca(np.ascontiguousarray(xy[o]), r[o], a[o], z[o], np.asarray(cor, float), gira[o], m.fino, m.img, m.prof)


@njit(fastmath=True, nogil=True)
def _chao(q, sol, ruido, cor_neblina, dist, grao, img, prof):
    n = ruido.shape[0]
    for j in range(H):
        for i in range(W):
            t = prof[j, i]
            if t >= LONGE * .9:
                continue
            dx, dy, dz = raio_da_tela(q, i, j)
            x, z = q[0] + dx * t, q[2] + dz * t
            pe = t / q[12] / max(.08, abs(dy))
            f = 1.0
            relevo = 0.0
            for k in range(5):
                e = (3.1, .83, .21, .047, .011)[k]     # metros por célula do ruído: 1/e
                esc = (.35, 1.7, 7.0, 31.0, 130.0)[k]
                w = max(0.0, 1.0 - pe * esc * 1.2)
                if w <= 0:
                    continue
                a, b = int((x * esc + 137 * k) % n), int((z * esc + 71 * k) % n)
                v = ruido[b, a]
                d = ruido[int((z * esc + 71 * k - .9 * sol[2] * 2) % n), int((x * esc + 137 * k - .9 * sol[0] * 2) % n)]
                f += w * .11 * v
                relevo += w * (v - d) * .16
            f = max(.35, f + relevo * grao)
            a = 1 - np.exp(-t / dist)
            for c in range(3):
                img[j, i, c] = img[j, i, c] * f * (1 - a) + cor_neblina[c] * a


def chao(m, sol, cor_neblina, dist, grao=1.0):
    """Chame logo depois de desenhar o terreno: põe grão fino por pixel e a neblina da distância."""
    _chao(m.q, np.asarray(sol, float), m.fino, np.asarray(cor_neblina, float), float(dist), float(grao), m.img, m.prof)


@njit(fastmath=True, nogil=True)
def _escurecer(q, mapa, cx, cz, meio, forca, img, prof):
    n = mapa.shape[0]
    e = n / (2 * meio)
    for j in range(H):
        for i in range(W):
            t = prof[j, i]
            if t >= LONGE * .9:
                continue
            dx, dy, dz = raio_da_tela(q, i, j)
            u, v = (q[0] + dx * t - cx + meio) * e - .5, (q[2] + dz * t - cz + meio) * e - .5
            if not (0 <= u < n - 1 and 0 <= v < n - 1):
                continue
            a, b = int(u), int(v)
            fu, fv = u - a, v - b
            s = ((mapa[b, a] * (1 - fu) + mapa[b, a + 1] * fu) * (1 - fv) +
                 (mapa[b + 1, a] * (1 - fu) + mapa[b + 1, a + 1] * fu) * fv)
            for c in range(3):
                img[j, i, c] *= 1 - forca * s


def sombra_no_chao(m, malha, sol, forca=.6, meio=9.0, lado=640):
    """Sombra de um objeto num chão plano (y=0). Chame depois de chao() e antes de desenhar o objeto."""
    p = malha.tri - np.asarray(sol, float) * (malha.tri[..., 1:2] / sol[1])
    alto = max(0.0, float(malha.tri[..., 1].min()))
    centro = p.reshape(-1, 3).mean(0)
    cx, cz = centro[0], centro[2]
    xz = (np.stack([p[..., 0] - cx + meio, p[..., 2] - cz + meio], -1) * (lado / (2 * meio)) * 8).astype(np.int32)
    mapa = np.zeros((lado, lado), np.uint8)
    for t in xz:
        cv2.fillConvexPoly(mapa, t, 255, cv2.LINE_8, 3)
    mapa = cv2.GaussianBlur(mapa, (0, 0), 2.0 + alto * 1.6).astype(np.float32) / 255     # mais alto, mais difusa
    _escurecer(m.q, mapa, cx, cz, meio, forca * float(np.exp(-alto / 18)), m.img, m.prof)
