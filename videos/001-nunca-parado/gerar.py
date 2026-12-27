"""Gera o Reel "Você nunca está parado" (1080x1920, 30 fps, loop perfeito).

Uso: python gerar.py PASTA_IMAGENS SAIDA.mp4 [--quadro N]
PASTA_IMAGENS é a pasta `example` do pacote npm three-globe.
Requer ffmpeg, numpy, pillow e opencv-python-headless.
"""
import argparse
import subprocess
import tempfile
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SEGUNDOS = 1080, 1920, 30, 12
N = FPS * SEGUNDOS
RAIO, CX, CY = 500, W // 2, 940
FONTES = Path("/usr/share/fonts/opentype/inter")
FATOS = [
    ("1.670 km/h", "girando com a Terra, no Equador"),
    ("107.000 km/h", "ao redor do Sol"),
    ("828.000 km/h", "ao redor do centro da galáxia"),
]


def fonte(peso, tamanho):
    return ImageFont.truetype(str(FONTES / f"InterDisplay-{peso}.otf"), tamanho)


def carregar(pasta):
    dia = cv2.imread(str(pasta / "img/earth-blue-marble.jpg"))[..., ::-1].astype(np.float32)
    noite = cv2.imread(str(pasta / "img/earth-night.jpg"))[..., ::-1].astype(np.float32)
    nuvem = cv2.imread(str(pasta / "clouds/clouds.png"), cv2.IMREAD_UNCHANGED)[..., 3:].astype(np.float32) / 255
    ceu = cv2.imread(str(pasta / "img/night-sky.png"))[..., ::-1]
    # Nas luzes das cidades o vermelho supera o azul; o resto da foto noturna é descartado.
    luz = np.clip((noite[..., :1] - noite[..., 2:] * 0.75) * 3.2, 0, 255)
    luzes = luz * np.array([1.0, 0.78, 0.48], np.float32) * (1 - 0.6 * nuvem)
    dia = np.clip(dia * 1.25 + 6, 0, 255) * (1 - nuvem * 0.9) + 250 * nuvem * 0.9
    return dia.astype(np.uint8), luzes.astype(np.uint8), ceu


class Globo:
    def __init__(self, dia, luzes):
        # Colunas repetidas na borda evitam a emenda em 180 graus.
        self.dia, self.luzes = (np.concatenate([t, t[:, :2]], 1) for t in (dia, luzes))
        self.tw, self.th = dia.shape[1], dia.shape[0]
        m = RAIO + 2
        y, x = np.mgrid[-m:m, -m:m].astype(np.float32) + 0.5
        r = np.hypot(x, y)
        k = np.minimum(1, (RAIO - 0.5) / np.maximum(r, 1e-6))
        nx, ny = x * k / RAIO, -y * k / RAIO
        nz = np.sqrt(np.maximum(0, 1 - nx**2 - ny**2))
        self.alfa = np.clip(RAIO - r, 0, 1)[..., None]
        t = np.radians(12)
        py, pz = ny * np.cos(t) + nz * np.sin(t), nz * np.cos(t) - ny * np.sin(t)
        self.lon = np.arctan2(nx, pz) / (2 * np.pi)
        self.v = ((0.5 - np.arcsin(np.clip(py, -1, 1)) / np.pi) * self.th - 0.5).astype(np.float32)
        sol = np.array([-0.66, 0.3, 0.69])
        luz = nx * sol[0] + ny * sol[1] + nz * sol[2]
        s = np.clip((luz + 0.12) / 0.3, 0, 1)
        self.noite = (1 - s * s * (3 - 2 * s))[..., None]
        self.claro = (np.clip(luz + 0.08, 0, 1) ** 0.75 * 1.12)[..., None]
        borda = (1 - nz) ** 3 * np.clip(luz + 0.35, 0, 1)
        self.ar = borda[..., None] * np.array([70, 140, 255], np.float32)
        self.m = m

    def desenhar(self, fundo, fase):
        # A Terra gira para leste: as longitudes no centro diminuem com o tempo.
        u = (((self.lon + 0.36 - fase) % 1) * self.tw).astype(np.float32)
        d = cv2.remap(self.dia, u, self.v, cv2.INTER_LINEAR).astype(np.float32)
        n = cv2.remap(self.luzes, u, self.v, cv2.INTER_LINEAR).astype(np.float32)
        cor = np.clip(d * self.claro + n * self.noite + self.ar, 0, 255)
        area = fundo[CY - self.m:CY + self.m, CX - self.m:CX + self.m]
        area[:] = (area * (1 - self.alfa) + cor * self.alfa).astype(np.uint8)


def halo():
    """Brilho azul da atmosfera, mais forte no lado do Sol."""
    q = 4
    y, x = np.mgrid[0:H // q, 0:W // q].astype(np.float32) * q
    dx, dy = x - CX, y - CY
    r = np.hypot(dx, dy)
    lado = np.clip(0.45 + 0.6 * (-dx * 0.9 - dy * 0.4) / np.maximum(r, 1), 0.05, 1)
    g = np.exp(-np.maximum(r - RAIO, 0) / 42) * lado * 0.65
    return cv2.resize((g[..., None] * [60, 130, 255]).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)


def camada(desenho, sombra=16):
    """Desenha numa camada RGBA e põe uma sombra escura por trás."""
    c = Image.new("RGBA", (W, H))
    desenho(ImageDraw.Draw(c))
    a = c.getchannel("A").resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(sombra / 4))
    a = a.resize((W, H)).point(lambda v: min(215, int(v * 1.9)))
    s = Image.new("RGBA", (W, H))
    s.putalpha(a)
    s.alpha_composite(c)
    return recortar(np.asarray(s))


def recortar(rgba):
    ys, xs = np.nonzero(rgba[..., 3])
    y, x = ys.min(), xs.min()
    p = rgba[y:ys.max() + 1, x:xs.max() + 1].astype(np.float32)
    return p[..., :3], p[..., 3:] / 255, y, x


def colar(quadro, c, opacidade=1.0):
    rgb, a, y, x = c
    area = quadro[y:y + rgb.shape[0], x:x + rgb.shape[1]]
    a = a * opacidade
    area[:] = (area * (1 - a) + rgb * a).astype(np.uint8)


def titulo(d):
    d.text((CX, 860), "VOCÊ NUNCA", font=fonte("Black", 136), fill="white", anchor="mm")
    d.text((CX, 1000), "ESTÁ PARADO", font=fonte("Black", 132), fill="#FFD23F", anchor="mm")


def fato(valor, texto):
    def f(d):
        d.text((CX, 1140), valor, font=fonte("ExtraBold", 84), fill="white", anchor="mm")
        d.text((CX, 1216), texto, font=fonte("SemiBold", 42), fill="#E6EEFF", anchor="mm")
    return f


def seguir(escala):
    """Chamada para seguir; a escala faz o botão pulsar."""
    c = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(c)
    y, lw, lh = 1515, 190 * escala, 50 * escala
    d.rounded_rectangle((CX - lw, y - lh, CX + lw, y + lh), radius=lh, fill="#FFD23F")
    d.text((CX, y), "+ SEGUIR", font=fonte("ExtraBold", round(50 * escala)), fill="#0A0F1E", anchor="mm")
    d.text((CX, 1604), "@curiosidade.astro", font=fonte("Bold", 44), fill="white", anchor="mm")
    return recortar(np.asarray(c))


def opacidade_fato(i, t):
    """Troca suave e circular: o último fato se dissolve no primeiro."""
    dur, fade = SEGUNDOS / len(FATOS), 0.35
    centro = (i + 0.5) * dur
    dist = abs((t - centro + SEGUNDOS / 2) % SEGUNDOS - SEGUNDOS / 2)
    return float(np.clip((dur / 2 - dist) / fade, 0, 1))


def trilha(caminho):
    """Ambiente grave com frequências que completam ciclos inteiros no loop."""
    sr = 48000
    t = np.arange(sr * SEGUNDOS) / sr
    canais = []
    for lado in (0.0, 1.7):
        s = np.zeros_like(t)
        for i, (f, g) in enumerate([(55, .5), (82.5, .34), (110, .3), (165, .16), (220, .12), (277.25, .06), (330, .07)]):
            f = round(f * SEGUNDOS) / SEGUNDOS
            lfo = 0.65 + 0.35 * np.sin(2 * np.pi * (1 + i % 3) * t / SEGUNDOS + i + lado)
            s += g * lfo * np.sin(2 * np.pi * f * t + i * lado)
        canais.append(s)
    x = np.stack(canais, 1)
    x = (x / np.abs(x).max() * 0.5 * 32767).astype("<i2")
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(x.tobytes())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("imagens", type=Path)
    p.add_argument("saida")
    p.add_argument("--quadro", type=int, help="salva só este quadro como imagem")
    a = p.parse_args()

    dia, luzes, ceu = carregar(a.imagens)
    globo = Globo(dia, luzes)
    fundo = cv2.convertScaleAbs(ceu[64:64 + H, 1500:1500 + W], alpha=1.6)
    fundo = cv2.add(fundo, halo())
    c_titulo = camada(titulo, 28)
    c_fatos = [camada(fato(*f), 22) for f in FATOS]
    botoes = [seguir(1 + 0.06 * np.sin(np.pi * i / 15) ** 2) for i in range(16)]

    def quadro(n):
        q = fundo.copy()
        globo.desenhar(q, n / N)
        colar(q, c_titulo)
        for i, c in enumerate(c_fatos):
            o = opacidade_fato(i, n / FPS)
            if o:
                colar(q, c, o)
        k = n % (2 * FPS)
        colar(q, botoes[k if k < 16 else 0])
        return q

    if a.quadro is not None:
        Image.fromarray(quadro(a.quadro)).save(a.saida)
        return
    with tempfile.TemporaryDirectory() as tmp:
        som = Path(tmp) / "som.wav"
        trilha(som)
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-i", str(som), "-vf", "scale=out_color_matrix=bt709:out_range=tv",
             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-c:a", "aac", "-b:a", "192k", "-t", str(SEGUNDOS), "-movflags", "+faststart", a.saida],
            stdin=subprocess.PIPE)
        for n in range(N):
            ff.stdin.write(quadro(n).tobytes())
        ff.stdin.close()
        if ff.wait():
            raise SystemExit("ffmpeg falhou")


if __name__ == "__main__":
    main()
