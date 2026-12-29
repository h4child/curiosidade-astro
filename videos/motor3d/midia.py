"""Imagens e filmagens reais dentro das cenas.

Cada trecho aparece numa tela que flutua e gira de leve sobre uma cópia desfocada dele mesmo (profundidade), com uma
etiqueta que diz o que é: imagem real ou animação. Os arquivos vêm de ferramentas/reais.py.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from nucleo import H, W

FONTE = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


class Midia:
    """Um arquivo real (vídeo ou foto), recortado em `corte` = (x, y, largura, altura) no tamanho original."""

    def __init__(self, npm, nome, corte=None):
        pasta = Path(npm).parent / "reais"
        arq = next(iter(sorted(pasta.glob(nome + ".*"))), None)
        if arq is None:
            raise SystemExit(f"falta {nome} em {pasta}: rode ferramentas/reais.py")
        self.quadros = []
        if arq.suffix == ".mp4":
            v = cv2.VideoCapture(str(arq))
            while True:
                ok, q = v.read()
                if not ok:
                    break
                self.quadros.append(self._cortar(q, corte))
        else:
            self.quadros.append(self._cortar(cv2.imread(str(arq)), corte))

    @staticmethod
    def _cortar(q, corte):
        if corte:
            x, y, w, h = corte
            q = q[y:y + h, x:x + w]
        if q.shape[1] > 1400:
            q = cv2.resize(q, (1400, round(q.shape[0] * 1400 / q.shape[1])), interpolation=cv2.INTER_AREA)
        # guardado em JPEG para não encher a memória
        return cv2.imencode(".jpg", q, [cv2.IMWRITE_JPEG_QUALITY, 94])[1]

    def em(self, s):
        """Quadro RGB no segundo s do trecho; passa do fim, fica o último."""
        i = min(max(int(s * 30), 0), len(self.quadros) - 1)
        return cv2.cvtColor(cv2.imdecode(self.quadros[i], cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)


def _etiqueta(texto):
    f = ImageFont.truetype(FONTE, 34)
    larg = int(f.getlength(texto)) + 66
    im = Image.new("RGBA", (larg, 62), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, larg - 1, 61], 16, fill=(0, 0, 0, 175))
    cor = (255, 70, 60) if "REAL" in texto else (90, 190, 255)
    d.ellipse([18, 23, 34, 39], fill=cor)
    d.text((48, 31), texto, font=f, fill="white", anchor="lm")
    return np.asarray(im, np.float32)


_ETIQUETAS = {}


def tela(midia, s, u, t, rotulo, zoom=(1.0, 1.08), alto=800, centro=860):
    """Monta o quadro inteiro (H x W x 3, uint8). s: segundo do trecho; u: quanto da cena passou; t: relógio."""
    img = midia.em(s)
    h, w = img.shape[:2]
    # fundo: a própria imagem, grande, desfocada e escura
    k = max(W / w, H / h) * (1.12 + .08 * u)
    peq = cv2.resize(img, (max(1, round(w * k / 12)), max(1, round(h * k / 12))), interpolation=cv2.INTER_AREA)
    peq = cv2.GaussianBlur(peq, (0, 0), 3)
    fundo = cv2.resize(peq, (round(w * k), round(h * k)), interpolation=cv2.INTER_CUBIC)
    y0, x0 = (fundo.shape[0] - H) // 2, (fundo.shape[1] - W) // 2
    q = (fundo[y0:y0 + H, x0:x0 + W].astype(np.float32)) * .30 + np.array([3, 5, 12], np.float32)
    # poeira de estrelas em três distâncias
    r = np.random.default_rng(5)
    for camada in (1, 2, 3):
        p = r.random((60, 2))
        px = ((p[:, 0] * W + t * 14 * camada) % W).astype(int)
        py = ((p[:, 1] * H + t * 5 * camada) % H).astype(int)
        for x, y in zip(px, py):
            cv2.circle(q, (int(x), int(y)), camada, (70 * camada, 75 * camada, 85 * camada), -1, cv2.LINE_AA)
    # a tela da frente
    esc = min(1030 / w, alto / h)
    pw, ph = round(w * esc), round(h * esc)
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    M = np.float32([[esc * z, 0, pw / 2 - w * esc * z / 2], [0, esc * z, ph / 2 - h * esc * z / 2]])
    frente = cv2.warpAffine(img, M, (pw, ph), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    frente = cv2.copyMakeBorder(frente, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=(215, 225, 240))
    # a etiqueta vai colada na tela
    if rotulo not in _ETIQUETAS:
        _ETIQUETAS[rotulo] = _etiqueta(rotulo)
    e = _ETIQUETAS[rotulo]
    eh, ew = e.shape[:2]
    if ew > frente.shape[1] - 24:
        e = cv2.resize(e, (frente.shape[1] - 24, round(eh * (frente.shape[1] - 24) / ew)))
        eh, ew = e.shape[:2]
    a = e[..., 3:] / 255
    zona = frente[-eh - 14:-14, 12:12 + ew]
    zona[:] = zona * (1 - a) + e[..., :3] * a
    # giro em perspectiva
    fh, fw = frente.shape[:2]
    giro = np.radians(9 * (u - .5) + 2.0 * np.sin(1.7 * t))
    f = 2400.0
    cantos = []
    for x, y in ((-fw / 2, -fh / 2), (fw / 2, -fh / 2), (fw / 2, fh / 2), (-fw / 2, fh / 2)):
        prof = f + x * np.sin(giro)
        esc2 = f / prof * (.96 + .04 * u)
        cantos.append([W / 2 + x * np.cos(giro) * esc2, centro + 6 * np.sin(2.3 * t) + y * esc2])
    P = cv2.getPerspectiveTransform(np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]]), np.float32(cantos))
    plano = cv2.warpPerspective(frente, P, (W, H), flags=cv2.INTER_LINEAR)
    mascara = cv2.warpPerspective(np.full((fh, fw), 1.0, np.float32), P, (W, H), flags=cv2.INTER_LINEAR)
    sombra = cv2.resize(cv2.GaussianBlur(cv2.resize(mascara, (W // 8, H // 8)), (0, 0), 6), (W, H))
    q *= (1 - .65 * sombra)[..., None]
    q = q * (1 - mascara[..., None]) + plano.astype(np.float32) * mascara[..., None]
    return np.clip(q, 0, 255).astype(np.uint8)


def cheia(midia, s, u, t, rotulo, zoom=(1.0, 1.12)):
    """A imagem real ocupa o quadro inteiro (para aberturas e imagens em pé), com zoom lento."""
    img = midia.em(s)
    h, w = img.shape[:2]
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    k = max(W / w, H / h) * z
    M = np.float32([[k, 0, W / 2 - w * k / 2 + 9 * np.sin(1.3 * t)], [0, k, H / 2 - h * k / 2]])
    q = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    # escurece onde vão os textos
    y = np.arange(H, dtype=np.float32)
    sombra = 1 - .55 * np.exp(-((y - 380) / 230) ** 2) - .60 * np.exp(-((y - 1460) / 300) ** 2)
    q *= (sombra * .92)[:, None, None]
    if rotulo not in _ETIQUETAS:
        _ETIQUETAS[rotulo] = _etiqueta(rotulo)
    e = _ETIQUETAS[rotulo]
    eh, ew = e.shape[:2]
    a = e[..., 3:] / 255
    zona = q[455:455 + eh, (W - ew) // 2:(W - ew) // 2 + ew]
    zona[:] = zona * (1 - a) + e[..., :3] * a
    return np.clip(q, 0, 255).astype(np.uint8)


def volta(q, cena, planos, t, dura=.45):
    """No fim do vídeo, dissolve para o primeiro quadro (a abertura real), para o loop não ter corte."""
    a = 1 - (cena.DUR - t) / dura
    if a <= 0:
        return q
    midia, s0, _, rotulo, zoom, *resto = planos[0]
    inicio = (cheia if resto else tela)(midia, s0, 0, 0, rotulo, zoom)
    a = min(a, 1.0)
    return (q * (1 - a) + inicio * a).astype(np.uint8)


def clarao(q, cena, i, t, cor=(235, 220, 200)):
    """O mesmo clarão dos cortes da Base, para os quadros montados aqui."""
    # sem clarão no primeiro quadro, que é a capa do vídeo
    a = max(np.exp(-((t - cena.INI[i]) / .09) ** 2) if i else 0.0, np.exp(-((t - cena.T[i]["fim"]) / .09) ** 2))
    if a < .004:
        return q
    return (q * (1 - a) + a * np.array(cor, np.float32)).astype(np.uint8)


def cena_real(cena, planos, i, t):
    """Mostra os planos reais da cena i, em partes iguais, com o clarão nos cortes.

    Cada plano: (midia, segundo_inicial, velocidade, rótulo, (zoom inicial, zoom final)) e, para a tela cheia,
    um sexto item "cheia".
    """
    u = cena.u(i, t)
    j = min(int(u * len(planos)), len(planos) - 1)
    midia, s0, vel, rotulo, zoom, *resto = planos[j]
    parte = u * len(planos) - j
    d = parte * (cena.T[i]["fim"] - cena.INI[i]) / len(planos)
    q = (cheia if resto else tela)(midia, s0 + d * vel, parte, t, rotulo, zoom)
    if j and d < .2:
        q = (q * (d / .2) + (1 - d / .2) * np.array((235, 220, 200), np.float32)).astype(np.uint8)
    return clarao(q, cena, i, t)
