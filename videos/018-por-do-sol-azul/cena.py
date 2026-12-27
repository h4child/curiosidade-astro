"""Uma tarde em Marte: o céu de dia, o pôr do sol azul e, para comparar, o da Terra sobre o mar.

O chão, o céu e a poeira são desenhados aqui; o jipe é o modelo 3D do Perseverance, da NASA.
"""
import importlib.util
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

from malha import abrir
from mar import mar
from mundo import girar, suave, unitario
from nucleo import H, W

spec = importlib.util.spec_from_file_location("cena014", Path(__file__).resolve().parents[1] / "014-india-na-lua/cena.py")
cena014 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cena014)

# Posição da câmera e para onde olha. O começo mostra o pôr do sol, que é o gancho do vídeo.
VOO = [
    (0.0, (0.0, 0.95, 5.2), (0.0, 1.22, -3.0)),
    (0.95, (0.15, 0.90, 4.3), (0.0, 1.17, -3.0)),
    (1.5, (-1.2, 1.35, 5.4), (0.1, 1.75, -3.0)),
    (2.5, (-0.4, 0.95, 4.4), (0.1, 1.20, -3.0)),
    (3.0, (0.3, 0.80, 3.4), (0.0, 1.05, -3.0)),
    (3.6, (0.5, 1.15, 2.6), (0.0, 1.40, -3.0)),
    (4.2, (0.0, 1.00, 5.0), (0.0, 1.30, -3.0)),
    (4.9, (0.0, 1.00, 4.4), (0.0, 1.30, -3.0)),
    (5.4, (0.0, 2.20, 6.0), (0.0, 2.30, -3.0)),
    (6.2, (0.0, 1.30, 5.6), (0.0, 1.55, -3.0)),
]
# Altura do Sol em graus e quanto já é fim de tarde (0 = dia, 1 = pôr do sol).
SOL_ALT = PchipInterpolator([0, .95, 1.3, 1.9, 2.9, 3.6, 4.2, 4.9, 6.0, 7.0], [11, 10, 24, 22, 7, 6, 8, 7, 9, 11])
TARDE = PchipInterpolator([0, .9, 1.15, 2.0, 2.45, 2.9, 7.0], [1, 1, 0, 0, .45, 1, 1])
AZIMUTE = -4.0


def direcao_do_sol(alt):
    a, e = np.radians(AZIMUTE), np.radians(alt)
    return np.array([np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)])


def ceu_de_marte(m, sol, tarde, fase):
    """Céu calculado em um quarto do tamanho: só tem passagens suaves."""
    q = m.q
    x = (np.arange(W // 4, dtype=np.float32) * 4 + 2 - W / 2)[None, :, None]
    y = (np.arange(H // 4, dtype=np.float32) * 4 + 2 - H / 2)[:, None, None]
    d = q[12] * q[3:6].astype(np.float32) + x * q[6:9].astype(np.float32) - y * q[9:12].astype(np.float32)
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    h = np.clip(d[..., 1], 0, 1)[..., None]
    ang = np.arccos(np.clip(d @ sol.astype(np.float32), -1, 1))[..., None]

    def c(*v):
        return np.array(v, np.float32)

    alto, baixo = c(.20, .105, .055), c(.62, .38, .20)
    dia = alto + (baixo - alto) * np.exp(-h * 5.0) + c(.35, .27, .18) * np.exp(-ang / .30)
    alto, baixo = c(.030, .024, .030), c(.20, .125, .095)
    fim = alto + (baixo - alto) * np.exp(-h * 6.0)
    azul = np.exp(-(ang / .23) ** 1.3)
    fim = fim * (1 - .8 * azul) + c(.10, .30, .70) * azul + c(.55, .75, 1.0) * np.exp(-(ang / .055) ** 2) * .8
    r = dia * (1 - tarde) + fim * tarde
    # Faixas de poeira que passam devagar.
    u = (np.arctan2(d[..., 0], -d[..., 2]) * 420 + fase * 1024).astype(np.float32)
    v = (np.arcsin(np.clip(d[..., 1], -1, 1)) * 1900).astype(np.float32)
    faixa = cv2.remap(m.fino, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    r *= 1 + (.10 * faixa * np.exp(-np.abs(d[..., 1]) * 4))[..., None]
    m.img[:] = cv2.resize(r, (W, H), interpolation=cv2.INTER_LINEAR)


class Cena:
    def __init__(self, m):
        chao = cena014.terreno(m, 300)
        chao.cor *= np.array([1.25, .62, .34])
        self.chao = chao
        jipe = abrir(m.npm / "nasa-3d-resources/3D Models/Mars 2020 Perseverance Rover/Mars 2020 Perseverance Rover.glb",
                     metal=.2, aspereza=.6)
        baixo = jipe.tri[..., 1].min()
        self.jipe = jipe.mover((0, -baixo, 0))
        r = np.random.default_rng(4)
        n = 2600
        self.po = r.random((n, 3)) * [10, 3.2, 11] + [-5, .02, -5]
        self.tam = .0022 * r.lognormal(0, .7, n)
        self.f = r.integers(1, 4, n)

    def desenhar(self, m, voo, fase, k, n):
        m.comecar(voo[:3], voo[3:])
        if 5.0 <= k < 6.0:
            self.na_terra(m, fase, k)
        else:
            self.em_marte(m, fase, k)
        # Clarão de passagem entre Marte e a Terra.
        q = max(np.exp(-((k - c) / .05) ** 2) for c in (5.0, 6.0))
        if q > .003:
            m.img[:] = m.img * (1 - q) + q * np.array([.75, .50, .30], np.float32)
        return m.terminar(n, 1.05, 1.0, .72)

    def na_terra(self, m, fase, k):
        a = float(np.interp(k, [5, 6], [9, 2.5]))
        mar(m.q, fase, direcao_do_sol(a), m.fino, 60.0, m.img, m.prof)

    def em_marte(self, m, fase, k):
        sol, tarde = direcao_do_sol(float(SOL_ALT(k))), float(TARDE(k))
        ceu_de_marte(m, sol, tarde, fase)
        luz = np.array([1.9, 1.35, .95]) * (1 - tarde) + np.array([.55, .60, .80]) * tarde
        amb = np.array([.30, .18, .11]) * (1 - tarde) + np.array([.085, .065, .070]) * tarde
        jipe = self.jipe.mover((.64, -.02, .55), girar([0, 1, 0], 215), 1.35)
        (self.chao + jipe).desenhar(m, sol, luz=luz, ceu=amb, chao=amb * .7, foco=((.6, .3, .6), 5.0))
        # Sol: pequeno, como se vê de Marte.
        p = m.q[:3] + sol * 500
        cor = np.array([1.0, .93, .78]) * (1 - tarde) + np.array([.90, .96, 1.0]) * tarde
        m.particulas(p[None], 500 * .014, 5.0, cor, desfoque=0)
        anel = float(suave(k, 4.12, 4.3) * (1 - suave(k, 4.85, 4.98)))
        if anel > 0:
            # Tamanho do Sol visto da Terra, para comparar.
            a = np.linspace(0, 2 * np.pi, 420)
            d = sol + .027 * (np.cos(a)[:, None] * m.q[6:9] + np.sin(a)[:, None] * m.q[9:12])
            m.particulas(m.q[:3] + d * 500, 500 * .0013, 2.4 * anel, [1.0, .80, .20], desfoque=0)
        # Poeira no ar, mais forte na cena que explica a cor.
        forte = float(suave(k, 2.95, 3.2) * (1 - suave(k, 3.85, 4.05)))
        s = (self.po[:, 0] + 5 + fase * 10 * self.f) % 10 - 5
        p = np.stack([s, self.po[:, 1] + .03 * np.sin(2 * np.pi * fase * 6 + self.f * self.po[:, 2]), self.po[:, 2]], 1)
        tom = np.array([1.0, .62, .34]) * (1 - forte) + np.array([.40, .65, 1.0]) * forte
        m.particulas(p, self.tam * (1 + 1.2 * forte), .20 + .7 * forte, tom, foco=2.5)
