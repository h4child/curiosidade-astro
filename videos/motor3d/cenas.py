"""O que se repete nas cenas com cortes (025 em diante): tempos da fala, câmera com tremor, clarões e brilhos."""
import json
from pathlib import Path

import cv2
import numpy as np

import cinema
from mundo import suave
from nucleo import H, LONGE, W


def mix(a, b, s):
    return np.asarray(a, float) * (1 - s) + np.asarray(b, float) * s


def rampa(t, a, b):
    return float(suave(t, a, b))


def tranco(t, t0, dura=.6):
    """1 no instante do impacto e some depois."""
    return float(np.exp(-(t - t0) / dura * 3)) if t >= t0 else 0.0


def orbita(centro, graus, dist, alto):
    """Posição em volta de `centro`, com 0 grau na frente (+Z)."""
    a = np.radians(graus)
    return np.asarray(centro, float) + [np.sin(a) * dist, alto, np.cos(a) * dist]


def brilho_tela(m, ponto, raio, cor, forca, tampa=True):
    """Halo macio de `raio` pixels em volta de um ponto do mundo, sem o limite de tamanho das partículas."""
    xy, z, ok = m.projetar(np.asarray(ponto, float)[None])
    if not len(z) or forca <= 0:
        return
    x, y = xy[0]
    w, h = W // 4, H // 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) * 4
    g = forca * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / max(raio, 1) ** 2)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    if tampa:
        g = g * (m.prof > z[0] * .97)
    m.img += g[..., None] * np.asarray(cor, np.float32)


class Base:
    """A subclasse define camera(i, t) -> (posição, alvo, focal, giro). t é o segundo do vídeo."""

    def __init__(self, pasta):
        self.T = json.loads((Path(pasta) / "tempos.json").read_text())
        self.INI = [c["inicio"] for c in self.T]
        self.DUR = self.T[-1]["fim"]

    def quando(self, cena, palavra):
        """Segundo em que a palavra é falada."""
        return next(w[1] for w in self.T[cena]["palavras"] if w[0].lower().startswith(palavra.lower()))

    def u(self, i, t):
        """Quanto da cena i já passou, de 0 a 1."""
        return float(np.clip((t - self.INI[i]) / (self.T[i]["fim"] - self.INI[i]), 0, 1))

    def vista(self, m, i, t, treme=.006):
        pos, alvo, focal, giro = self.camera(i, t)
        pos, alvo = np.asarray(pos, float), np.asarray(alvo, float)
        d = np.linalg.norm(alvo - pos)
        alvo = alvo + cinema.tremor(t, treme * d / 11)
        pos = pos + cinema.tremor(t, treme * d / 40, 4)
        m.comecar(pos, alvo, focal, giro + float(cinema.tremor(t, treme * 8, 9)[0]))

    def acabar(self, m, i, t, n, cortes, trancos=(), expo=1.05, brilho=1.0, limiar=.72, cor=(1.0, .80, .58)):
        """Clarão escondendo os cortes (o fim leva de volta ao começo) e acabamento da imagem."""
        cinema.aberracao(m.img, sum(.010 * tranco(t, a, .6) for a in trancos))
        q = max([np.exp(-((t - self.INI[j]) / .09) ** 2) for j in cortes] + [.9 * np.exp(-((self.DUR - t) / .14) ** 2)])
        if q > .004:
            m.img[:] = m.img * (1 - q) + q * np.array(cor, np.float32)
        return m.terminar(n, expo, brilho, limiar)
