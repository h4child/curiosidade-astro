"""Objetos feitos de triângulos (naves, foguetes, celulares) para o motor 3D: luz do Sol com sombra, reflexo e bordas lisas."""
import numpy as np
from numba import njit

from nucleo import H, LONGE, W

LADO = 1536  # mapa de sombra


@njit(fastmath=True, nogil=True)
def _sombra(tri, m, mapa):
    """Profundidade vista do Sol. m leva o mundo para o mapa: x, y em pixels e z crescendo para longe do Sol."""
    n = mapa.shape[0]
    p = np.empty((3, 3))
    for t in range(len(tri)):
        for k in range(3):
            for c in range(3):
                p[k, c] = m[c, 0] * tri[t, k, 0] + m[c, 1] * tri[t, k, 1] + m[c, 2] * tri[t, k, 2] + m[c, 3]
        ar = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(ar) < 1e-9:
            continue
        x0, x1 = max(0, int(min(p[0, 0], p[1, 0], p[2, 0]))), min(n - 1, int(max(p[0, 0], p[1, 0], p[2, 0])) + 1)
        y0, y1 = max(0, int(min(p[0, 1], p[1, 1], p[2, 1]))), min(n - 1, int(max(p[0, 1], p[1, 1], p[2, 1])) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                b = ((x - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (y - p[0, 1])) / ar
                c = ((p[1, 0] - p[0, 0]) * (y - p[0, 1]) - (x - p[0, 0]) * (p[1, 1] - p[0, 1])) / ar
                if b >= -0.02 and c >= -0.02 and b + c <= 1.02:
                    z = p[0, 2] + b * (p[1, 2] - p[0, 2]) + c * (p[2, 2] - p[0, 2])
                    if z < mapa[y, x]:
                        mapa[y, x] = z


@njit(fastmath=True, nogil=True)
def _desenhar(q, tri, nor, uv, cor, mat, tex, sol, luz, ceu, chao, cima, m, mapa, vies, ss, img, prof):
    """mat por triângulo: brilho próprio, metal, aspereza, 1 se usa a textura. ss: amostras por lado do pixel."""
    lw, lh = W * ss, H * ss
    f = q[12] * ss
    n = len(tri)
    # Projeta os vértices uma vez e acha o retângulo ocupado.
    p = np.empty((n, 3, 3), np.float64)
    vale = np.zeros(n, np.uint8)
    bx0, bx1, by0, by1 = lw, -1, lh, -1
    for t in range(n):
        ok = True
        for k in range(3):
            x, y, z = tri[t, k, 0] - q[0], tri[t, k, 1] - q[1], tri[t, k, 2] - q[2]
            d = x * q[3] + y * q[4] + z * q[5]
            if d < 1e-3:
                ok = False
                break
            p[t, k, 0] = lw / 2 + f * (x * q[6] + y * q[7] + z * q[8]) / d - 0.5
            p[t, k, 1] = lh / 2 - f * (x * q[9] + y * q[10] + z * q[11]) / d - 0.5
            p[t, k, 2] = 1 / d
        if not ok:
            continue
        x0, x1 = min(p[t, 0, 0], p[t, 1, 0], p[t, 2, 0]), max(p[t, 0, 0], p[t, 1, 0], p[t, 2, 0])
        y0, y1 = min(p[t, 0, 1], p[t, 1, 1], p[t, 2, 1]), max(p[t, 0, 1], p[t, 1, 1], p[t, 2, 1])
        if x1 < 0 or y1 < 0 or x0 > lw - 1 or y0 > lh - 1:
            continue
        vale[t] = 1
        bx0, bx1 = min(bx0, max(0, int(x0))), max(bx1, min(lw - 1, int(x1) + 1))
        by0, by1 = min(by0, max(0, int(y0))), max(by1, min(lh - 1, int(y1) + 1))
    if bx1 < bx0:
        return
    bx0, by0 = bx0 // ss * ss, by0 // ss * ss
    bx1, by1 = min(lw, (bx1 // ss + 1) * ss), min(lh, (by1 // ss + 1) * ss)
    zb = np.zeros((by1 - by0, bx1 - bx0), np.float32)
    qual = np.full((by1 - by0, bx1 - bx0), -1, np.int32)
    for t in range(n):
        if not vale[t]:
            continue
        ax, ay, cx, cy = p[t, 1, 0] - p[t, 0, 0], p[t, 1, 1] - p[t, 0, 1], p[t, 2, 0] - p[t, 0, 0], p[t, 2, 1] - p[t, 0, 1]
        ar = ax * cy - cx * ay
        if abs(ar) < 1e-9:
            continue
        x0, x1 = max(bx0, int(np.ceil(min(p[t, 0, 0], p[t, 1, 0], p[t, 2, 0])))), min(bx1 - 1, int(max(p[t, 0, 0], p[t, 1, 0], p[t, 2, 0])))
        y0, y1 = max(by0, int(np.ceil(min(p[t, 0, 1], p[t, 1, 1], p[t, 2, 1])))), min(by1 - 1, int(max(p[t, 0, 1], p[t, 1, 1], p[t, 2, 1])))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx, dy = x - p[t, 0, 0], y - p[t, 0, 1]
                b, c = (dx * cy - cx * dy) / ar, (ax * dy - dx * ay) / ar
                if b >= 0 and c >= 0 and b + c <= 1:
                    z = p[t, 0, 2] + b * (p[t, 1, 2] - p[t, 0, 2]) + c * (p[t, 2, 2] - p[t, 0, 2])
                    if z > zb[y - by0, x - bx0]:
                        zb[y - by0, x - bx0] = z
                        qual[y - by0, x - bx0] = t
    ns, th, tw = mapa.shape[0], tex.shape[0], tex.shape[1]
    for j in range(by0 // ss, by1 // ss):
        for i in range(bx0 // ss, bx1 // ss):
            r = g = bl = a = perto = 0.0
            for s in range(ss * ss):
                xx, yy = i * ss + s % ss, j * ss + s // ss
                t = qual[yy - by0, xx - bx0]
                if t < 0:
                    continue
                z = 1 / zb[yy - by0, xx - bx0]
                u, v = (xx + 0.5 - lw / 2) / f, -(yy + 0.5 - lh / 2) / f
                dx, dy, dz = q[3] + u * q[6] + v * q[9], q[4] + u * q[7] + v * q[10], q[5] + u * q[8] + v * q[11]
                k = np.sqrt(dx * dx + dy * dy + dz * dz)
                if z * k > prof[j, i]:
                    continue
                perto = max(perto, 1 / (z * k))
                px, py, pz = q[0] + dx * z, q[1] + dy * z, q[2] + dz * z
                dx, dy, dz = dx / k, dy / k, dz / k
                # Pesos com perspectiva certa.
                ex, ey = xx - p[t, 0, 0], yy - p[t, 0, 1]
                ax, ay, cx, cy = p[t, 1, 0] - p[t, 0, 0], p[t, 1, 1] - p[t, 0, 1], p[t, 2, 0] - p[t, 0, 0], p[t, 2, 1] - p[t, 0, 1]
                ar = ax * cy - cx * ay
                b, c = (ex * cy - cx * ey) / ar * p[t, 1, 2] * z, (ax * ey - ex * ay) / ar * p[t, 2, 2] * z
                e = 1 - b - c
                nx = nor[t, 0, 0] * e + nor[t, 1, 0] * b + nor[t, 2, 0] * c
                ny = nor[t, 0, 1] * e + nor[t, 1, 1] * b + nor[t, 2, 1] * c
                nz = nor[t, 0, 2] * e + nor[t, 1, 2] * b + nor[t, 2, 2] * c
                k = 1 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-12)
                if nx * dx + ny * dy + nz * dz > 0:   # as peças podem ser vistas dos dois lados
                    k = -k
                nx, ny, nz = nx * k, ny * k, nz * k
                c0, c1, c2 = cor[t, 0], cor[t, 1], cor[t, 2]
                if mat[t, 3] > 0:
                    tu = uv[t, 0, 0] * e + uv[t, 1, 0] * b + uv[t, 2, 0] * c
                    tv = 1 - (uv[t, 0, 1] * e + uv[t, 1, 1] * b + uv[t, 2, 1] * c)
                    fx, fy = (tu - np.floor(tu)) * tw - 0.5, (tv - np.floor(tv)) * th - 0.5
                    ix, iy = int(np.floor(fx)), int(np.floor(fy))
                    fx, fy = fx - ix, fy - iy
                    ix1, iy1, ix, iy = (ix + 1) % tw, (iy + 1) % th, ix % tw, iy % th
                    w0, w1, w2, w3 = (1 - fx) * (1 - fy) / 255, fx * (1 - fy) / 255, (1 - fx) * fy / 255, fx * fy / 255
                    c0 *= tex[iy, ix, 0] * w0 + tex[iy, ix1, 0] * w1 + tex[iy1, ix, 0] * w2 + tex[iy1, ix1, 0] * w3
                    c1 *= tex[iy, ix, 1] * w0 + tex[iy, ix1, 1] * w1 + tex[iy1, ix, 1] * w2 + tex[iy1, ix1, 1] * w3
                    c2 *= tex[iy, ix, 2] * w0 + tex[iy, ix1, 2] * w1 + tex[iy1, ix, 2] * w2 + tex[iy1, ix1, 2] * w3
                nl = nx * sol[0] + ny * sol[1] + nz * sol[2]
                lz = 0.0
                if nl > 0:
                    # Sombra: média de 9 leituras vizinhas.
                    gx, gy, gz = px + nx * vies, py + ny * vies, pz + nz * vies
                    mx = m[0, 0] * gx + m[0, 1] * gy + m[0, 2] * gz + m[0, 3]
                    my = m[1, 0] * gx + m[1, 1] * gy + m[1, 2] * gz + m[1, 3]
                    mz = m[2, 0] * gx + m[2, 1] * gy + m[2, 2] * gz + m[2, 3] - vies * 0.6
                    ix, iy = int(mx + .5), int(my + .5)
                    if 1 <= ix < ns - 1 and 1 <= iy < ns - 1:
                        for h in range(9):
                            lz += (mapa[iy + h // 3 - 1, ix + h % 3 - 1] > mz) / 9
                    else:
                        lz = 1.0
                metal, asp = mat[t, 1], mat[t, 2]
                mu = max(1e-3, -(nx * dx + ny * dy + nz * dz))
                # Ambiente: cor do céu por cima e do chão por baixo.
                w = 0.5 + 0.5 * (nx * cima[0] + ny * cima[1] + nz * cima[2])
                dn = 2 * mu
                rx, ry, rz = dx + nx * dn, dy + ny * dn, dz + nz * dn
                wr = 0.5 + 0.5 * (rx * cima[0] + ry * cima[1] + rz * cima[2])
                nit = 0.5 + (wr - 0.5) * (1 + 5 * (1 - asp))   # superfície lisa mostra o horizonte nítido
                wr = min(1.0, max(0.0, nit))
                fr = 0.04 + 0.96 * (1 - mu) ** 5 * (1 - asp)
                # Brilho do Sol (GGX simplificado).
                hx, hy, hz = sol[0] - dx, sol[1] - dy, sol[2] - dz
                k = 1 / np.sqrt(hx * hx + hy * hy + hz * hz + 1e-12)
                nh = max(0.0, (nx * hx + ny * hy + nz * hz) * k)
                a2 = max(asp, 0.06) ** 4
                dd = nh * nh * (a2 - 1) + 1
                es = min(5.0, a2 / (3.1416 * dd * dd) * 0.25 / max(0.15, mu)) * max(0.0, nl) * lz
                dif = max(0.0, nl) * lz * (1 - metal)
                k = 1.0 + mat[t, 0] * 0
                for h in range(3):
                    cc = c0 if h == 0 else (c1 if h == 1 else c2)
                    f0 = fr + (cc - fr) * metal
                    amb = chao[h] * (1 - w) + ceu[h] * w
                    ref = chao[h] * (1 - wr) + ceu[h] * wr
                    val = cc * (dif * luz[h] + amb * (1 - metal)) + f0 * (es * luz[h] * 3 + ref * 1.6) + cc * mat[t, 0]
                    if h == 0:
                        r += val
                    elif h == 1:
                        g += val
                    else:
                        bl += val
                a += 1
            if a > 0:
                k = a / (ss * ss)
                img[j, i, 0] = img[j, i, 0] * (1 - k) + r / (ss * ss)
                img[j, i, 1] = img[j, i, 1] * (1 - k) + g / (ss * ss)
                img[j, i, 2] = img[j, i, 2] * (1 - k) + bl / (ss * ss)
                if k >= 0.5:
                    prof[j, i] = 1 / perto


SEM_TEXTURA = np.full((1, 1, 3), 255, np.uint8)


class Malha:
    """Triângulos com cor, brilho próprio, metal e aspereza. As peças se juntam com +."""

    def __init__(self, tri, cor=(.8, .8, .8), proprio=0.0, metal=0.0, aspereza=.5, nor=None, uv=None, tex=None):
        self.tri = np.asarray(tri, float).reshape(-1, 3, 3)
        n = len(self.tri)
        if nor is None:
            v = np.cross(self.tri[:, 1] - self.tri[:, 0], self.tri[:, 2] - self.tri[:, 0])
            v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-12
            nor = np.repeat(v[:, None], 3, 1)
        self.nor = np.asarray(nor, float)
        self.uv = np.zeros((n, 3, 2)) if uv is None else np.asarray(uv, float)
        self.cor = np.broadcast_to(np.asarray(cor, float), (n, 3)).copy()
        self.mat = np.tile([proprio, metal, aspereza, 0.0 if tex is None else 1.0], (n, 1))
        self.tex = tex

    def __add__(self, o):
        r = object.__new__(Malha)
        for k in ("tri", "nor", "uv", "cor", "mat"):
            setattr(r, k, np.concatenate([getattr(self, k), getattr(o, k)]))
        assert self.tex is None or o.tex is None or self.tex is o.tex, "uma textura por malha"
        r.tex = self.tex if self.tex is not None else o.tex
        return r

    def mover(self, desloca=(0, 0, 0), rot=None, escala=1.0):
        r = object.__new__(Malha)
        r.__dict__.update(self.__dict__)
        R = np.eye(3) if rot is None else np.asarray(rot, float)
        e = np.broadcast_to(np.asarray(escala, float), 3)
        r.tri = (self.tri * e) @ R.T + np.asarray(desloca, float)
        r.nor = (self.nor / e) @ R.T
        return r

    def desenhar(self, m, sol, luz=(1.6, 1.55, 1.45), ceu=(.02, .025, .04), chao=(.02, .025, .04), cima=(0, 1, 0), ss=3, foco=None):
        """m: o Mundo, já com o fundo pintado. ceu e chao: cor da luz que vem de cima e de baixo.
        foco: (centro, raio) da parte que recebe sombra; sem ele, a malha toda."""
        sol = np.asarray(sol, float)
        sol = sol / np.linalg.norm(sol)
        v = self.tri.reshape(-1, 3)
        c, raio = (v.min(0) + v.max(0)) / 2, np.linalg.norm(v.max(0) - v.min(0)) / 2 + 1e-9
        if foco is not None:
            c, raio = np.asarray(foco[0], float), float(foco[1])
        a = np.cross(sol, [0.31, 0.89, 0.33])
        a /= np.linalg.norm(a)
        b = np.cross(sol, a)
        e = (LADO / 2 - 4) / raio
        M = np.zeros((3, 4))
        M[0, :3], M[1, :3], M[2, :3] = a * e, b * e, -sol
        M[:, 3] = [LADO / 2 - a @ c * e, LADO / 2 - b @ c * e, sol @ c]
        mapa = np.full((LADO, LADO), 1e9, np.float32)
        _sombra(self.tri, M, mapa)
        _desenhar(m.q, self.tri, self.nor, self.uv, self.cor, self.mat, SEM_TEXTURA if self.tex is None else self.tex,
                  sol, np.asarray(luz, float), np.asarray(ceu, float), np.asarray(chao, float), np.asarray(cima, float),
                  M, mapa, 2.2 / e, ss, m.img, m.prof)


# Peças prontas. O eixo dos tubos é +Y.
def tubo(perfil, lados=48, **mat):
    """Superfície de revolução: perfil é uma lista de (raio, altura), com quinas vivas entre os trechos."""
    a = np.linspace(0, 2 * np.pi, lados + 1)
    c, s = np.sin(a), np.cos(a)
    tri, nor, uv = [], [], []
    for (r0, y0), (r1, y1) in zip(perfil[:-1], perfil[1:]):
        k = np.hypot(r1 - r0, y1 - y0) + 1e-12
        nr, ny = (y1 - y0) / k, (r0 - r1) / k
        for i in range(lados):
            q = [(r0, y0, i), (r0, y0, i + 1), (r1, y1, i + 1), (r1, y1, i)]
            P = [np.array([r * c[j], y, r * s[j]]) for r, y, j in q]
            N = [np.array([nr * c[j], ny, nr * s[j]]) for _, _, j in q]
            U = [(j / lados, y) for _, y, j in q]
            for f in ((0, 1, 2), (0, 2, 3)):
                tri.append([P[g] for g in f])
                nor.append([N[g] for g in f])
                uv.append([U[g] for g in f])
    return Malha(np.array(tri), nor=np.array(nor), uv=np.array(uv), **mat)


def caixa(tam, **mat):
    x, y, z = np.asarray(tam, float) / 2
    v = np.array([[a, b, c] for a in (-x, x) for b in (-y, y) for c in (-z, z)])
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return Malha(np.array([v[[a, b, c]] for q in f for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]), **mat)


def manta(tam, semente=0, n=9, amassado=.55, **mat):
    """Caixa coberta com manta térmica amassada, que brilha em cada direção de um jeito."""
    r = np.random.default_rng(semente)
    x, y, z = np.asarray(tam, float) / 2
    partes = []
    for e, u, v in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        for lado in (-1, 1):
            t = (x, y, z)
            g = np.linspace(-1, 1, n + 1)
            gu, gv = np.meshgrid(g, g)
            ju, jv = r.uniform(-.7 / n, .7 / n, (2, n + 1, n + 1)) * (np.abs(gu) < 1) * (np.abs(gv) < 1)
            P = np.zeros((n + 1, n + 1, 3))
            P[..., e], P[..., u], P[..., v] = lado * t[e], (gu + ju) * t[u], (gv + jv) * t[v]
            q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[:-1, :-1], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 3, 3)
            N = np.zeros((len(q), 1, 3))
            N[..., e] = lado
            N = N + r.normal(0, amassado / 2, (len(q), 1, 3)) + r.normal(0, amassado / 4, (len(q), 3, 3))
            partes.append(Malha(q, nor=N / np.linalg.norm(N, axis=2, keepdims=True), **mat))
    m = partes[0]
    for p in partes[1:]:
        m = m + p
    return m


def haste(a, b, r, lados=10, **mat):
    """Tubo fino do ponto a ao ponto b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    k = np.linalg.norm(b - a)
    y = (b - a) / k
    x = np.cross(y, [0.23, 0.11, 0.97])
    x /= np.linalg.norm(x)
    return tubo([(0, 0), (r, 0), (r, k), (0, k)], lados, **mat).mover(a, np.stack([x, y, np.cross(x, y)], 1))


def placa(larg, alt, esp, raio, passos=8, chanfro=0.0, **mat):
    """Placa de cantos redondos no plano XY, com a frente em +Z. chanfro arredonda a quina da frente e de trás."""
    a = np.linspace(0, np.pi / 2, passos + 1)
    cantos = [(larg / 2 - raio, alt / 2 - raio, 0), (-larg / 2 + raio, alt / 2 - raio, 1),
              (-larg / 2 + raio, -alt / 2 + raio, 2), (larg / 2 - raio, -alt / 2 + raio, 3)]
    base = np.array([(cx + np.cos(t + k * np.pi / 2) * raio, cy + np.sin(t + k * np.pi / 2) * raio) for cx, cy, k in cantos for t in a])
    dirs = np.array([(np.cos(t + k * np.pi / 2), np.sin(t + k * np.pi / 2)) for _, _, k in cantos for t in a])
    n, ch = len(base), chanfro
    s = np.linspace(0, np.pi / 2, 5) if ch else np.array([np.pi / 2])
    aneis = [(base - dirs * ch * (1 - np.sin(t)), -esp / 2 + ch * (1 - np.cos(t)), np.sin(t), -np.cos(t)) for t in s]
    aneis += [(base - dirs * ch * (1 - np.sin(t)), esp / 2 - ch * (1 - np.cos(t)), np.sin(t), np.cos(t)) for t in s[::-1]]
    tri, nor = [], []
    for (p0, z0, r0, k0), (p1, z1, r1, k1) in zip(aneis[:-1], aneis[1:]):
        for i in range(n):
            j = (i + 1) % n
            P = [(*p0[i], z0), (*p0[j], z0), (*p1[j], z1), (*p1[i], z1)]
            N = [(*dirs[i] * r0, k0), (*dirs[j] * r0, k0), (*dirs[j] * r1, k1), (*dirs[i] * r1, k1)]
            for f in ((0, 1, 2), (0, 2, 3)):
                tri.append([P[g] for g in f])
                nor.append([N[g] for g in f])
    for (p, z, _, _), d in ((aneis[0], -1), (aneis[-1], 1)):
        for i in range(n):
            tri.append([(0, 0, z), (*p[i], z), (*p[(i + 1) % n], z)])
            nor.append([(0, 0, d)] * 3)
    return Malha(np.array(tri), nor=np.array(nor), **mat)


def abrir(arquivo, **mat):
    """Modelo .glb, .obj ou .stl com as cores dele, centrado e com a maior medida igual a 1. Requer trimesh."""
    import trimesh

    cena = trimesh.load(arquivo, force="scene")
    partes = []
    for g in cena.dump():
        t = g.triangles
        cor = np.full((len(t), 3), .7)
        metal, asp = 0.1, 0.5
        v = g.visual
        mt = getattr(v, "material", None)
        uv = getattr(v, "uv", None)
        im = getattr(mt, "baseColorTexture", None) or getattr(mt, "image", None)
        base = getattr(mt, "baseColorFactor", None)
        if im is not None and uv is not None:
            # Uma cor por triângulo, tirada do meio dele na imagem.
            x = np.asarray(im.convert("RGB"))
            w = uv[g.faces].mean(1) % 1
            cor = x[((1 - w[:, 1]) * (x.shape[0] - 1)).astype(int), (w[:, 0] * (x.shape[1] - 1)).astype(int)] / 255
        elif base is not None:
            cor = np.tile(np.asarray(base[:3], float) / 255, (len(t), 1))
        elif v.kind in ("face", "vertex"):
            cor = v.face_colors[:, :3] / 255
        elif mt is not None and getattr(mt, "diffuse", None) is not None:
            cor = np.tile(np.asarray(mt.diffuse[:3], float) / 255, (len(t), 1))
        metal = float(getattr(mt, "metallicFactor", None) or metal)
        asp = float(getattr(mt, "roughnessFactor", None) or asp)
        o = {"metal": min(metal, .85), "aspereza": np.clip(asp, .25, .9), **mat}
        partes.append(Malha(t, cor, nor=g.vertex_normals[g.faces], **o))
    r = partes[0]
    for x in partes[1:]:
        r = r + x
    v = r.tri.reshape(-1, 3)
    return r.mover(-(v.min(0) + v.max(0)) / 2).mover(escala=1 / (v.max(0) - v.min(0)).max())
