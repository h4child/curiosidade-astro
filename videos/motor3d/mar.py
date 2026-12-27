"""Mar com ondas e céu de fim de tarde, para cenas perto do chão. O mar é o plano y=0."""
import numpy as np
from numba import njit

from nucleo import H, W, raio_da_tela


@njit(fastmath=True, inline="always")
def _ceu(x, y, z, sol):
    a = max(0.0, x * sol[0] + y * sol[1] + z * sol[2])
    h = np.exp(-max(0.0, y) * 5.5)
    lado = 0.35 + 0.65 * (0.5 + 0.5 * (x * sol[0] + z * sol[2]))
    q = h * lado
    r = 0.012 + 0.62 * q * q + 0.10 * h
    g = 0.024 + 0.23 * q * q + 0.10 * h
    b = 0.070 + 0.05 * q + 0.15 * h
    k = 0.35 * a ** 24 + 1.5 * a ** 400
    d = 9.0 if a > 0.99985 else 0.0
    return r + k + d, g + k * .55 + d * .75, b + k * .22 + d * .45


@njit(fastmath=True, nogil=True)
def mar(q, fase, sol, ruido, nevoa, img, prof):
    """fase vai de 0 a 1 no vídeo; as ondas dão voltas inteiras, então o loop fecha."""
    n = ruido.shape[0]
    for j in range(H):
        for i in range(W):
            dx, dy, dz = raio_da_tela(q, i, j)
            if dy > -1e-4:
                img[j, i, 0], img[j, i, 1], img[j, i, 2] = _ceu(dx, dy, dz, sol)
                continue
            t = -q[1] / dy
            x, z = q[0] + dx * t, q[2] + dz * t
            nx = nz = 0.0
            pe = t / q[12] / max(0.02, -dy)
            for k in range(7):
                la = 9.0 / 1.75 ** k
                ang = 0.5 + k * 1.93
                c, s = np.cos(ang) * 6.283 / la, np.sin(ang) * 6.283 / la
                f = 0.055 * np.cos(x * c + z * s + 6.283 * fase * (4 + 3 * k)) / (1 + (pe / la * 3) ** 2)
                nx += f * np.cos(ang)
                nz += f * np.sin(ang)
            for k in range(3):
                e = (22.0, 90.0, 260.0)[k] / n * 8
                w = 0.05 / (1 + (pe * e * 0.7) ** 2)
                u, v = x * e + k * 31 + n * fase * (k + 1), z * e + k * 17
                a, b = int(np.floor(u)), int(np.floor(v))
                fu, fv = u - a, v - b
                r0 = ruido[b % n, a % n] * (1 - fu) + ruido[b % n, (a + 1) % n] * fu
                r1 = ruido[(b + 1) % n, a % n] * (1 - fu) + ruido[(b + 1) % n, (a + 1) % n] * fu
                nx += w * (r0 * (1 - fv) + r1 * fv)
                r0 = ruido[(b + 401) % n, (a + 97) % n] * (1 - fu) + ruido[(b + 401) % n, (a + 98) % n] * fu
                nz += w * r0
            m = 1 / np.sqrt(nx * nx + nz * nz + 1)
            nx, ny, nz = -nx * m, m, -nz * m
            c = max(0.02, -(nx * dx + ny * dy + nz * dz))
            rx, ry, rz = dx + 2 * c * nx, abs(dy + 2 * c * ny), dz + 2 * c * nz
            f = 0.02 + 0.98 * (1 - c) ** 5
            r, g, b = _ceu(rx, ry, rz, sol)
            r, g, b = min(r, 6.0) * f + 0.004, min(g, 5.0) * f + 0.020, min(b, 4.0) * f + 0.034
            k = 1 - np.exp(-t / nevoa)
            a0, a1, a2 = _ceu(dx, 0.0, dz, sol)
            img[j, i, 0], img[j, i, 1], img[j, i, 2] = r + (min(a0, 1.2) - r) * k, g + (min(a1, 1.0) - g) * k, b + (min(a2, .8) - b) * k
            prof[j, i] = t
