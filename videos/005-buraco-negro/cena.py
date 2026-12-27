"""Sagitário A*: o caminho da luz em volta de um buraco negro sem rotação, calculado pela relatividade geral.

Unidade: raio do horizonte. Como tudo é redondo, o caminho de cada raio de luz cabe num plano; uma tabela por
quadro guarda esses caminhos e cada pixel só consulta a dele. O disco de gás é simulado.
"""
import cv2
import numpy as np
from mundo import H, W, girar, unitario
from nucleo import ler, ler_cor, onde, raio_da_tela
from numba import njit

VOO = [  # distância, ângulo em volta, altura angular, alvo x e y em frações da distância
    (0.0, (19.0, 0.0, 9.0, 0.0, 0.00)),
    (1.3, (15.5, 35.0, 16.0, 0.03, 0.01)),
    (2.3, (11.5, 85.0, 26.0, 0.0, 0.02)),
    (3.2, (9.0, 135.0, 7.0, 0.02, 0.03)),
    (3.9, (10.0, 180.0, -5.0, -0.06, 0.02)),
    (4.5, (15.0, 235.0, -18.0, 0.0, 0.0)),
    (5.5, (27.0, 305.0, 14.0, 0.0, 0.0)),
    (6.4, (21.0, 345.0, 10.0, 0.0, 0.0)),
]
BC = 1.5 * np.sqrt(3)            # parâmetro de impacto crítico: abaixo dele a luz cai no buraco
NB, NF, FMAX = 1600, 900, 9.0
DENTRO, FORA = 2.7, 11.5         # bordas do disco de gás


@njit(fastmath=True)
def tabela(r0, bmax, tab, fim):
    """r(ângulo) para cada raio de luz. fim: ângulo em que escapa, ou -1 se cai."""
    df = FMAX / NF
    for k in range(NB):
        s = 2 * k / (NB - 1) - 1
        b = BC + BC * s**3 if s < 0 else BC + (bmax - BC) * s**3
        b = max(b, 1e-3)
        u, w = 1 / r0, np.sqrt(max(0.0, 1 / (b * b) - (1 - 1 / r0) / (r0 * r0)))
        fim[k] = -1.0
        tab[k, :] = 0.0
        for n in range(NF):
            tab[k, n] = u
            passos = 4
            h = df / passos
            for _ in range(passos):
                a1 = -u + 1.5 * u * u
                u2, w2 = u + h / 2 * w, w + h / 2 * a1
                a2 = -u2 + 1.5 * u2 * u2
                u3, w3 = u + h / 2 * w2, w + h / 2 * a2
                a3 = -u3 + 1.5 * u3 * u3
                u4, w4 = u + h * w3, w + h * a3
                a4 = -u4 + 1.5 * u4 * u4
                un = u + h / 6 * (w + 2 * w2 + 2 * w3 + w4)
                w += h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
                if un <= 0:
                    fim[k] = n * df + h * u / (u - un)
                    u = -1.0
                    break
                u = un
                if u > 1.0:
                    break
            if u < 0 or u > 1.0:
                for m in range(n + 1, NF):
                    tab[k, m] = u if u < 0 else 2.0
                break


@njit(fastmath=True, nogil=True)
def desenhar(q, tab, fim, bmax, ceu, rc, fino, fase, giros, img):
    r0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
    ax, ay, az = q[0] / r0, q[1] / r0, q[2] / r0
    red = np.sqrt(1 - 1 / r0)
    df = FMAX / NF
    for j in range(H):
        for i in range(W):
            dx, dy, dz = raio_da_tela(q, i, j)
            ca = dx * ax + dy * ay + dz * az
            ex, ey, ez = dx - ca * ax, dy - ca * ay, dz - ca * az
            sa = np.sqrt(ex * ex + ey * ey + ez * ez)
            ex, ey, ez = ex / sa, ey / sa, ez / sa
            r = g = b = 0.0
            passa = 1.0
            imp = r0 * sa / red
            if ca > 0:
                imp = bmax      # olhando para fora: desvio desprezível
            s = -(1 - imp / BC) ** (1 / 3) if imp < BC else ((imp - BC) / (bmax - BC)) ** (1 / 3)
            x = min(max((s + 1) / 2 * (NB - 1), 0.0), NB - 1.001)
            k = int(x)
            f = x - k
            # Cruzamentos com o plano do disco (y = 0).
            fd = np.arctan2(-ay, ey) % np.pi
            for volta in range(3):
                fi = fd + volta * np.pi
                y = fi / df
                n = int(y)
                if n >= NF - 1 or ca > 0:
                    break
                h = y - n
                u0 = tab[k, n] * (1 - h) + tab[k, n + 1] * h
                u1 = tab[k + 1, n] * (1 - h) + tab[k + 1, n + 1] * h
                if min(tab[k, n], tab[k + 1, n]) <= 0 or min(tab[k, n + 1], tab[k + 1, n + 1]) <= 0:
                    break
                uu = u0 * (1 - f) + u1 * f
                if uu >= 0.99:
                    break
                ra = 1 / uu
                if ra < DENTRO or ra > FORA:
                    continue
                px, pz = np.cos(fi) * ax + np.sin(fi) * ex, np.cos(fi) * az + np.sin(fi) * ez
                ang = np.arctan2(px, pz)
                # Gás em órbita: por dentro gira mais rápido. Duas camadas se revezam para o ciclo fechar.
                om = giros * 2.4 * (DENTRO / ra) ** 1.5
                soma = 0.0
                lr = np.log(ra / DENTRO) / np.log(FORA / DENTRO)
                for c in range(2):
                    p = (fase * giros + 0.5 * c) % 1
                    a2 = (ang - om / giros * 2 * np.pi * (p - 0.5)) / (2 * np.pi)
                    nz = (ler(fino, (a2 * 1.0) % 1, (lr * 0.9 + 0.31 * c) % 1) * 0.9
                          + ler(fino, (a2 * 2.0) % 1, (lr * 3.0 + 0.17) % 1) * 0.8
                          + ler(fino, (a2 * 3.0) % 1, (lr * 9.0 + 0.53) % 1) * 0.6)
                    soma += nz * (1 - abs(2 * p - 1))
                dens = min(1.0, max(0.0, 0.62 + 0.85 * soma))
                dens *= min(1.0, (ra - DENTRO) / 0.35) * min(1.0, max(0.0, (FORA - ra) / 4.5)) ** 1.4
                # Direção da luz no cruzamento, para o efeito Doppler.
                rn = 1 / max(1e-6, (tab[k, n + 1] * (1 - f) + tab[k + 1, n + 1] * f))
                rp = 1 / max(1e-6, (tab[k, n] * (1 - f) + tab[k + 1, n] * f))
                f0, f1 = n * df, (n + 1) * df
                vx = rn * (np.cos(f1) * ax + np.sin(f1) * ex) - rp * (np.cos(f0) * ax + np.sin(f0) * ex)
                vy = rn * (np.cos(f1) * ay + np.sin(f1) * ey) - rp * (np.cos(f0) * ay + np.sin(f0) * ey)
                vz = rn * (np.cos(f1) * az + np.sin(f1) * ez) - rp * (np.cos(f0) * az + np.sin(f0) * ez)
                vn = np.sqrt(vx * vx + vy * vy + vz * vz)
                vel = np.sqrt(0.5 / (ra - 1))
                cosv = -(np.cos(ang) * vx - np.sin(ang) * vz) / vn
                dop = np.sqrt(max(0.05, 1 - 1.5 / ra)) / (1 - vel * cosv)
                temp = (DENTRO / ra) ** 0.75 * dop
                br = 5.2 * (DENTRO / ra) ** 2.1 * dop**3 * dens
                al = min(0.96, dens * 1.5)
                r += passa * br * min(1.0, 0.55 + 0.6 * temp)
                g += passa * br * min(1.0, 0.13 + 0.55 * temp)
                b += passa * br * min(1.0, 0.02 + 0.42 * temp * temp)
                passa *= 1 - al
            if passa > 0.01:
                if ca > 0:
                    ok, ux, uy, uz = True, dx, dy, dz
                else:
                    ok = fim[k] > 0 and fim[k + 1] > 0
                    fe = fim[k] * (1 - f) + fim[k + 1] * f
                    cf, sf = np.cos(fe), np.sin(fe)
                    ux, uy, uz = cf * ax + sf * ex, cf * ay + sf * ey, cf * az + sf * ez
                if ok:
                    vx = rc[0, 0] * ux + rc[0, 1] * uy + rc[0, 2] * uz
                    vy = rc[1, 0] * ux + rc[1, 1] * uy + rc[1, 2] * uz
                    vz = rc[2, 0] * ux + rc[2, 1] * uy + rc[2, 2] * uz
                    uu, vv, _ = onde(vx, vy, vz)
                    c = ler_cor(ceu, uu, vv)
                    r += passa * (c[0] / 255) ** 1.5 * 1.7
                    g += passa * (c[1] / 255) ** 1.5 * 1.7
                    b += passa * (c[2] / 255) ** 1.5 * 1.7
            img[j, i, 0], img[j, i, 1], img[j, i, 2] = r, g, b


class Cena:
    def __init__(self, m):
        # Céu: a foto da Via Láctea com as estrelas do catálogo por cima, para a gravidade entortar as duas.
        c = cv2.resize(m.ceu, (8192, 4096), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 1.25
        pontos = np.zeros((4096, 8192), np.float32)
        r = np.random.default_rng(2)
        d = np.concatenate([m.estrelas, np.array([unitario(v) for v in r.normal(size=(9000, 3)) * [1, .35, 1]])])
        mag = np.concatenate([m.mag, r.uniform(5.5, 7.5, 9000)])
        u = ((np.arctan2(d[:, 0], d[:, 2]) / (2 * np.pi) + 0.5) * 8192).astype(int) % 8192
        v = ((0.5 - np.arcsin(d[:, 1]) / np.pi) * 4096).astype(int).clip(0, 4095)
        np.maximum.at(pontos, (v, u), np.clip(10 ** (-0.2 * (mag - 3.0)), 0.08, 1.5).astype(np.float32))
        pontos = cv2.GaussianBlur(pontos, (0, 0), 0.9) * 900
        self.ceu = np.clip(c + pontos[..., None] * np.array([.92, .96, 1.0], np.float32), 0, 255).astype(np.uint8)
        self.rc = girar([0.4, 0.1, 1], 38) @ girar([0, 1, 0], 200)
        self.tab, self.fim = np.zeros((NB, NF), np.float32), np.zeros(NB, np.float32)

    def desenhar(self, m, voo, fase, k, n):
        dist, az, el, ax, ay = voo
        a, e = np.radians(az), np.radians(el)
        pos = dist * np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)])
        fr = -pos / dist
        dr = unitario(np.cross(fr, [0, 1, 0]))
        m.comecar(pos, (dr * ax + np.cross(dr, fr) * ay) * dist, 1500, 14 * np.sin(2 * np.pi * fase) - 12)
        bmax = dist / np.sqrt(1 - 1 / dist)
        tabela(dist, bmax, self.tab, self.fim)
        desenhar(m.q, self.tab, self.fim, bmax, self.ceu, self.rc, m.fino, fase, 6.0, m.img)
        return m.terminar(n, 1.0, 1.1, 0.75)
