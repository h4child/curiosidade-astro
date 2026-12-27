"""Núcleo numérico do motor 3D: esferas com relevo, atmosfera, anéis, céu e pontos de luz (numba, sem GPU).

Câmera: vetor de 13 números com posição, frente, direita, cima e distância focal em pixels.
Mapas: retangulares, com longitude 0 no centro. No corpo, +Y é o norte e +Z é a longitude 0.
"""
import numpy as np
from numba import njit

W, H = 1080, 1920
LONGE = 1e9


@njit(fastmath=True, inline="always")
def raio_da_tela(q, i, j):
    a, b = (i + 0.5 - W / 2) / q[12], -(j + 0.5 - H / 2) / q[12]
    x = q[3] + a * q[6] + b * q[9]
    y = q[4] + a * q[7] + b * q[10]
    z = q[5] + a * q[8] + b * q[11]
    n = 1 / np.sqrt(x * x + y * y + z * z)
    return x * n, y * n, z * n


@njit(fastmath=True, inline="always")
def ler(t, u, v):
    """Leitura bilinear; u dá a volta e v para na borda. u e v vão de 0 a 1."""
    th, tw = t.shape
    x, y = u * tw - 0.5, min(max(v * th - 0.5, 0.0), th - 1.001)
    i, j = int(np.floor(x)), int(y)
    a, b = x - i, y - j
    i0 = i if 0 <= i < tw else i % tw
    i1 = i0 + 1 if i0 + 1 < tw else 0
    return (t[j, i0] * (1 - a) + t[j, i1] * a) * (1 - b) + (t[j + 1, i0] * (1 - a) + t[j + 1, i1] * a) * b


@njit(fastmath=True, inline="always")
def ler_cor(t, u, v):
    th, tw = t.shape[:2]
    x, y = u * tw - 0.5, min(max(v * th - 0.5, 0.0), th - 1.001)
    i, j = int(np.floor(x)), int(y)
    a, b = x - i, y - j
    i0 = i if 0 <= i < tw else i % tw
    i1 = i0 + 1 if i0 + 1 < tw else 0
    p, q, r, s = (1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b
    return (t[j, i0, 0] * p + t[j, i1, 0] * q + t[j + 1, i0, 0] * r + t[j + 1, i1, 0] * s,
            t[j, i0, 1] * p + t[j, i1, 1] * q + t[j + 1, i0, 1] * r + t[j + 1, i1, 1] * s,
            t[j, i0, 2] * p + t[j, i1, 2] * q + t[j + 1, i0, 2] * r + t[j + 1, i1, 2] * s)


@njit(fastmath=True, inline="always")
def ler_cubica(t, u, v):
    """Leitura bicúbica, para o mapa não ficar quadriculado quando a câmera chega perto."""
    th, tw = t.shape[:2]
    x, y = u * tw - 0.5, v * th - 0.5
    i, j = int(np.floor(x)), int(np.floor(y))
    a, b = x - i, y - j
    r0 = r1 = r2 = 0.0
    for m in range(-1, 3):
        d = abs(m - b)
        wy = 1.5 * d**3 - 2.5 * d * d + 1 if d < 1 else -0.5 * d**3 + 2.5 * d * d - 4 * d + 2
        jj = min(max(j + m, 0), th - 1)
        for n in range(-1, 3):
            d = abs(n - a)
            w = wy * (1.5 * d**3 - 2.5 * d * d + 1 if d < 1 else -0.5 * d**3 + 2.5 * d * d - 4 * d + 2)
            ii = i + n
            if ii < 0 or ii >= tw:
                ii %= tw
            r0 += w * t[jj, ii, 0]
            r1 += w * t[jj, ii, 1]
            r2 += w * t[jj, ii, 2]
    return max(r0, 0.0), max(r1, 0.0), max(r2, 0.0)


@njit(fastmath=True, inline="always")
def altura(alt, fino, det, n, u, v):
    """Relevo de 0 a 1, mais grão fino que se repete, para o chão ter detalhe de perto."""
    h = ler(alt[n], u, v)
    if det > 0:
        h += det * (ler(fino, (u * 24) % 1, (v * 12) % 1) + 0.4 * ler(fino, (u * 110) % 1, (v * 55) % 1))
    return h


@njit(fastmath=True, inline="always")
def angulo(y, x):
    """arctan2 por polinômio (Abramowitz e Stegun 4.4.49, erro de 2e-8): bem mais rápido que a da biblioteca."""
    ax, ay = abs(x), abs(y)
    t = min(ax, ay) / max(ax, ay, 1e-30)
    q = t * t
    a = t * (1 + q * (-0.3333314528 + q * (0.1999355085 + q * (-0.1420889944 + q * (0.1065626393 + q * (
        -0.0752896400 + q * (0.0429096138 + q * (-0.0161657367 + q * 0.0028662257))))))))
    if ay > ax:
        a = np.pi / 2 - a
    if x < 0:
        a = np.pi - a
    return a if y >= 0 else -a


@njit(fastmath=True, inline="always")
def onde(x, y, z):
    """Ponto -> posição no mapa (u, v) e distância ao centro."""
    q = x * x + z * z
    return angulo(x, z) / (2 * np.pi) + 0.5, 0.5 - angulo(y, np.sqrt(q)) / np.pi, np.sqrt(q + y * y)


@njit(fastmath=True, inline="always")
def ler_anel(soma, raio, largura, r0, r1):
    """Média da tabela dos anéis na largura vista pelo pixel; soma é a tabela acumulada."""
    n = soma.shape[0] - 1
    a = (raio - largura / 2 - r0) / (r1 - r0) * n
    b = max(a + 1, (raio + largura / 2 - r0) / (r1 - r0) * n)
    a, b = min(max(a, 0.0), n - 1e-3), min(max(b, 0.0), n - 1e-3)
    if b - a < 1e-3:
        return 0.0, 0.0, 0.0, 0.0
    i, j = int(a), int(b)
    f, g = a - i, b - j
    s = np.zeros(4)
    for c in range(4):
        s[c] = ((soma[j, c] * (1 - g) + soma[j + 1, c] * g) - (soma[i, c] * (1 - f) + soma[i + 1, c] * f)) / (b - a)
    return s[0], s[1], s[2], s[3]


@njit(fastmath=True, nogil=True)
def esfera(q, centro, raio, rot, cor, alt, fino, relevo, det, achat, sol, lum, par, anel, faixa, img, prof):
    """Desenha um corpo. par: luz ambiente, maciez do dia/noite, brilho próprio, escurecimento da borda,
    grão na cor, opacidade. anel: tabela acumulada dos anéis que fazem sombra nele (vazia se não houver)."""
    amb, macio, proprio, borda, granulado, opac = par
    # Retângulo da tela onde o corpo pode aparecer.
    px, py, pz = centro[0] - q[0], centro[1] - q[1], centro[2] - q[2]
    zf = px * q[3] + py * q[4] + pz * q[5]
    rr = raio * (1 + relevo * 1.3)
    if zf < -rr:
        return
    d2 = px * px + py * py + pz * pz
    i0, i1, j0, j1 = 0, W, 0, H
    if zf > rr * 1.5:
        m = 1.12 * q[12] * rr / np.sqrt(zf * zf - rr * rr) * np.sqrt(d2) / zf + 2
        cx = W / 2 + q[12] * (px * q[6] + py * q[7] + pz * q[8]) / zf
        cy = H / 2 - q[12] * (px * q[9] + py * q[10] + pz * q[11]) / zf
        if cx + m < 0 or cy + m < 0 or cx - m > W or cy - m > H:
            return
        i0, i1, j0, j1 = max(0, int(cx - m)), min(W, int(cx + m) + 1), max(0, int(cy - m)), min(H, int(cy + m) + 1)
    ox = -(rot[0, 0] * px + rot[0, 1] * py + rot[0, 2] * pz) / raio
    oy = -(rot[1, 0] * px + rot[1, 1] * py + rot[1, 2] * pz) / raio / achat
    oz = -(rot[2, 0] * px + rot[2, 1] * py + rot[2, 2] * pz) / raio
    sx = rot[0, 0] * sol[0] + rot[0, 1] * sol[1] + rot[0, 2] * sol[2]
    sy = rot[1, 0] * sol[0] + rot[1, 1] * sol[1] + rot[1, 2] * sol[2]
    sz = rot[2, 0] * sol[0] + rot[2, 1] * sol[1] + rot[2, 2] * sol[2]
    casca = 1 + relevo
    C = ox * ox + oy * oy + oz * oz - casca * casca
    tw = cor[0].shape[1]
    nmax = len(cor) - 1
    passo = 0.7 if relevo < 0.05 else 0.4
    for j in range(j0, j1):
        for i in range(i0, i1):
            wx, wy, wz = raio_da_tela(q, i, j)
            dx = rot[0, 0] * wx + rot[0, 1] * wy + rot[0, 2] * wz
            dy = (rot[1, 0] * wx + rot[1, 1] * wy + rot[1, 2] * wz) / achat
            dz = rot[2, 0] * wx + rot[2, 1] * wy + rot[2, 2] * wz
            esc = np.sqrt(dx * dx + dy * dy + dz * dz)
            dx, dy, dz = dx / esc, dy / esc, dz / esc
            B = ox * dx + oy * dy + oz * dz
            D = B * B - C
            cob = opac
            if relevo == 0:
                # Borda suave: fração do pixel coberta pelo disco.
                if B > 0:
                    continue
                dist = np.sqrt(max(0.0, casca * casca - D))
                cob = (casca - dist) / max(1e-9, -B / q[12]) + 0.5
                if cob <= 0:
                    continue
                cob = min(1.0, cob) * opac
                D = max(D, 0.0)
            elif D <= 0:
                continue
            s = np.sqrt(D)
            t, fim = max(0.0, -B - s), -B + s
            if fim <= 0 or t * raio / esc > prof[j, i]:
                continue
            pe = max(1e-9, t / q[12])
            nivel = min(nmax * 1.0, max(0.0, np.log2(max(1e-9, pe * tw / (2 * np.pi)))))
            nv = int(nivel + 0.5)
            if relevo > 0:
                ant, hant, h, achou = t, relevo, relevo, False
                for _ in range(110):
                    u, v, r = onde(ox + t * dx, oy + t * dy, oz + t * dz)
                    h = r - 1 - relevo * ler(alt[nv], u, v)
                    if h < 0:
                        achou = True
                        break
                    ant, hant = t, h
                    t += max(h * passo, relevo * 0.02 + 0.25 * pe)
                    if t > fim:
                        break
                if not achou:
                    continue
                # Acha o ponto exato entre o último passo fora e o primeiro dentro do chão.
                ha, hb = hant, h
                for _ in range(2):
                    m = ant + (t - ant) * min(0.98, max(0.02, ha / (ha - hb)))
                    u, v, r = onde(ox + m * dx, oy + m * dy, oz + m * dz)
                    hm = r - 1 - relevo * ler(alt[nv], u, v)
                    if hm < 0:
                        t, hb = m, hm
                    else:
                        ant, ha = m, hm
                if t * raio / esc > prof[j, i]:
                    continue
            x, y, z = ox + t * dx, oy + t * dy, oz + t * dz
            u, v, r = onde(x, y, z)
            x, y, z = x / r, y / r, z / r
            cl = max(np.sqrt(x * x + z * z), 0.02)
            # Leste e norte no ponto.
            ex, ez = z / cl, -x / cl
            nx, ny, nz = -y * x / cl, cl, -y * z / cl
            gx, gy, gz = x, y / achat, z
            geo = x * sx + y * sy + z * sz
            sombra = 1.0
            if relevo > 0:
                e = max(2 * np.pi / tw * 0.75, pe * 1.1)
                if det > 0:
                    e = max(pe * 1.1, 2 * np.pi / tw * 0.2)
                eu, ev = e / (2 * np.pi * cl), e / np.pi
                h0 = ler(alt[nv], u, v)
                hl = (altura(alt, fino, det, nv, u + eu, v) - altura(alt, fino, det, nv, u - eu, v)) * relevo / (2 * e)
                hn = (altura(alt, fino, det, nv, u, v - ev) - altura(alt, fino, det, nv, u, v + ev)) * relevo / (2 * e)
                gx, gy, gz = x - hl * ex - hn * nx, y - hn * ny, z - hl * ez - hn * nz
                if proprio == 0 and geo > -0.06 and gx * sx + gy * sy + gz * sz > 0:
                    # Sombra do relevo: anda na direção do Sol, já contando a curvatura do chão.
                    se, sn = sx * ex + sz * ez, sx * nx + sy * ny + sz * nz
                    d = e * 1.5
                    for _ in range(18):
                        cima = h0 * relevo + d * geo + d * d * 0.5
                        if cima > casca - 1:
                            break
                        hh = ler(alt[nv], u + d * se / (2 * np.pi * cl), v - d * sn / np.pi) * relevo
                        sombra = min(sombra, max(0.0, 0.6 + (cima - hh) / (0.045 * d + 1e-7)))
                        if sombra <= 0:
                            break
                        d = d * 1.28 + e * 0.5
                    if macio > 0:   # nas nuvens a luz passa da linha do dia, então a sombra some antes dela
                        sombra = 1 - (1 - sombra) * min(1.0, max(0.0, geo / macio))
            g = 1 / np.sqrt(gx * gx + gy * gy + gz * gz)
            gx, gy, gz = gx * g, gy * g, gz * g
            mu = max(0.0, -(gx * dx + gy * dy + gz * dz))
            if nivel <= 0.01:
                c0, c1, c2 = ler_cubica(cor[0], u, v)
            else:
                n = min(int(nivel), nmax - 1)
                f = nivel - n
                a0, a1, a2 = ler_cor(cor[n], u, v)
                b0, b1, b2 = ler_cor(cor[n + 1], u, v)
                c0, c1, c2 = a0 * (1 - f) + b0 * f, a1 * (1 - f) + b1 * f, a2 * (1 - f) + b2 * f
            if granulado > 0:
                f = 1 + granulado * (ler(fino, (u * 24) % 1, (v * 12) % 1)
                                     + 0.8 * ler(fino, (u * 110) % 1, (v * 55) % 1))
                c0, c1, c2 = c0 * f, c1 * f, c2 * f
            if proprio > 0:
                l0 = proprio * (1 - borda + borda * mu)
                l1, l2 = l0 * (0.88 + 0.12 * mu), l0 * (0.7 + 0.3 * mu)
            else:
                luz = gx * sx + gy * sy + gz * sz
                dif = max(0.0, (luz + macio) / (1 + macio)) * min(1.0, max(0.0, (geo + macio + 0.03) / 0.1))
                dif *= min(1.0, sombra) * (1 - borda + borda * mu)
                if anel.shape[0] > 1 and y * sy < 0:
                    d = -y * achat / sy
                    ra = np.sqrt((x + d * sx) ** 2 + (z + d * sz) ** 2)
                    if faixa[0] < ra < faixa[1]:
                        dif *= 1 - 0.85 * ler_anel(anel, ra, 0.006, faixa[0], faixa[1])[3]
                l0, l1, l2 = dif * lum[0] + amb, dif * lum[1] + amb, dif * lum[2] + amb
            img[j, i, 0] = img[j, i, 0] * (1 - cob) + cob * c0 / 255 * l0
            img[j, i, 1] = img[j, i, 1] * (1 - cob) + cob * c1 / 255 * l1
            img[j, i, 2] = img[j, i, 2] * (1 - cob) + cob * c2 / 255 * l2
            if cob > 0.5:
                prof[j, i] = t * raio / esc


@njit(fastmath=True, nogil=True)
def atmosfera(q, centro, raio, alt, cor, forca, veu, sol, img, prof):
    """Halo fora do disco e véu na borda de dentro, só no lado iluminado."""
    px, py, pz = (centro[0] - q[0]) / raio, (centro[1] - q[1]) / raio, (centro[2] - q[2]) / raio
    d2 = px * px + py * py + pz * pz
    for j in range(H):
        for i in range(W):
            dx, dy, dz = raio_da_tela(q, i, j)
            B = px * dx + py * dy + pz * dz
            if B < 0 and d2 > 1:
                continue
            b2 = d2 - B * B
            if b2 > (1 + 9 * alt) ** 2:
                continue
            b = np.sqrt(max(b2, 0.0))
            if b >= 1:
                if prof[j, i] < B * raio * 0.97:
                    continue
                # Some de vez no limite do halo e nos raios quase paralelos ao chão.
                t, k = B, forca * np.exp(-(b - 1) / alt) * (1 - ((b - 1) / (9 * alt)) ** 2) * min(1.0, B / (0.25 + 4 * alt))
            else:
                t = B - np.sqrt(1 - b2)
                if prof[j, i] < t * raio * 0.97:
                    continue
                k = veu * b ** 14 + forca * np.exp((b - 1) / (alt * 0.5)) * 0.9
            x, y, z = dx * t - px, dy * t - py, dz * t - pz
            s = min(1.0, max(0.0, ((x * sol[0] + y * sol[1] + z * sol[2]) + 0.22) / 0.62))
            k *= s * s * (3 - 2 * s)
            for c in range(3):
                img[j, i, c] += k * cor[c] * max(0.0, 1 - 0.5 * img[j, i, c])


@njit(fastmath=True, nogil=True)
def aneis(q, centro, raio, eixo, soma, faixa, sol, achat, fino, perto, alfa, img, prof):
    """Anéis finos no plano de normal eixo, com a sombra do planeta. Somem a menos de `perto` da câmera."""
    px, py, pz = q[0] - centro[0], q[1] - centro[1], q[2] - centro[2]
    alto = (px * eixo[0] + py * eixo[1] + pz * eixo[2]) / raio
    sn = sol[0] * eixo[0] + sol[1] * eixo[1] + sol[2] * eixo[2]
    for j in range(H):
        for i in range(W):
            dx, dy, dz = raio_da_tela(q, i, j)
            dn = dx * eixo[0] + dy * eixo[1] + dz * eixo[2]
            if alto * dn >= 0:
                continue
            t = -alto * raio / dn
            if t > prof[j, i]:
                continue
            x, y, z = (px + t * dx) / raio, (py + t * dy) / raio, (pz + t * dz) / raio
            r = np.sqrt(x * x + y * y + z * z)
            if r < faixa[0] or r > faixa[1]:
                continue
            pe = t / raio / q[12]
            c0, c1, c2, a = ler_anel(soma, r, pe * max(1.0, 0.7 / abs(dn)), faixa[0], faixa[1])
            # Quanto menos se vê o anel de frente, mais opaco ele fica.
            a = 1 - (1 - min(a, 0.985)) ** min(4.0, 0.75 / max(abs(dn), 0.08))
            # Ranhuras finas, que só aparecem de perto.
            for f in (90.0, 700.0, 5200.0):
                k = min(1.0, max(0.0, 0.35 / (pe * f * 60)))
                if k > 0:
                    m = 1 + 0.16 * k * ler(fino, (r * f / 7) % 1, 0.37)
                    c0, c1, c2 = c0 * m, c1 * m, c2 * m
            # Sombra do planeta sobre os anéis.
            b = x * sol[0] + y * sol[1] + z * sol[2]
            if b < 0:
                h2 = r * r - b * b
                s = min(1.0, max(0.0, (np.sqrt(h2) - 0.97 * achat ** 0.3) / 0.035))
            else:
                s = 1.0
            l = (0.03 + 0.97 * s) * (1.0 if sn * alto > 0 else 0.45) * 1.05
            a *= alfa
            if perto > 0:
                a *= min(1.0, max(0.0, t / perto - 0.4))
            img[j, i, 0] = img[j, i, 0] * (1 - a) + a * c0 * l
            img[j, i, 1] = img[j, i, 1] * (1 - a) + a * c1 * l
            img[j, i, 2] = img[j, i, 2] * (1 - a) + a * c2 * l


@njit(fastmath=True, nogil=True)
def ceu(q, mapa, ganho, img, prof):
    """Fundo com a Via Láctea, onde nada foi desenhado."""
    for j in range(H):
        for i in range(W):
            if prof[j, i] < LONGE * 0.9:
                continue
            x, y, z = raio_da_tela(q, i, j)
            u, v, _ = onde(x, y, z)
            c = ler_cor(mapa, u, v)
            for k in range(3):
                img[j, i, k] += c[k] / 255 * ganho


@njit(fastmath=True, nogil=True)
def pontos(xy, raio, brilho, z, cor, img, prof):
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
                g = brilho[k] * (np.exp(-d * 1.6) if r < 4 else 0.8 / (1 + np.exp((d - 0.8) * 4)))
                for c in range(3):
                    img[j, i, c] += g * cor[k, c]
