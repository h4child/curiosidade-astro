"""Gera o Reel "O lado da Lua que você nunca vê" (1080x1920, 30 fps, loop perfeito).

Uso: python gerar.py MAPA_LUA.jpg ESTRELAS.json SAIDA.mp4 [--quadro N]
MAPA_LUA.jpg é assets/moon_texture.jpg do pacote npm @tracing-the-sky/engine.
ESTRELAS.json é data/stars.8.json do pacote npm d3-celestial.
Textos, botão e trilha vêm do gerador do vídeo 001.
"""
import argparse
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

spec = importlib.util.spec_from_file_location(
    "base", Path(__file__).resolve().parent.parent / "001-nunca-parado/gerar.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

W, H, FPS, SEGUNDOS, N = base.W, base.H, base.FPS, base.SEGUNDOS, base.N
RAIO, CX, CY = 515, base.CX, base.CY
T_VISIVEL = 2.0  # segundo em que o lado visível fica de frente; o oculto fica 6 s depois
# (valor, texto, centro em s, duração em s)
FATOS = [
    ("LADO VISÍVEL", "o único que vemos da Terra", 2.0, 6.0),
    ("LADO OCULTO", "a Lua gira no mesmo ritmo da sua órbita", 6.5, 3.0),
    ("1959", "primeira foto deste lado, pela sonda Luna 3", 9.5, 3.0),
]


def titulo(d):
    d.text((CX, 860), "O LADO DA LUA", font=base.fonte("Black", 126), fill="white", anchor="mm")
    d.text((CX, 996), "QUE VOCÊ NUNCA VÊ", font=base.fonte("Black", 90), fill="#FFD23F", anchor="mm")


def ceu(arquivo, ra0=84, dec0=0):
    """Estrelas reais do catálogo, numa janela de céu centrada em (ra0, dec0); o padrão é Órion."""
    q = np.zeros((H, W, 3), np.float32)
    escala = H / 75  # pixels por grau
    for s in json.loads(arquivo.read_text())["features"]:
        ra, dec = s["geometry"]["coordinates"]
        dra = (ra - ra0 + 180) % 360 - 180
        x, y = CX - dra * np.cos(np.radians(dec)) * escala, H / 2 - (dec - dec0) * escala
        if not (12 < x < W - 13 and 12 < y < H - 13):
            continue
        mag, bv = float(s["properties"]["mag"]), float(s["properties"]["bv"] or 0.5)
        brilho = min(1.0, 10 ** (-0.18 * (mag - 4)))
        raio = 0.75 + max(0, 4 - mag) * 0.35
        f = np.clip(bv / 1.5, 0, 1)
        cor = np.array([190 + 65 * f, 215, 255 - 90 * f]) * brilho
        x0, y0 = int(x), int(y)
        yy, xx = np.mgrid[y0 - 12:y0 + 13, x0 - 12:x0 + 13]
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * raio**2))
        area = q[y0 - 12:y0 + 13, x0 - 12:x0 + 13]
        area += g[..., None] * cor
    return np.clip(q, 0, 255).astype(np.uint8)


class Lua:
    def __init__(self, arquivo):
        mapa = cv2.imread(str(arquivo))[..., ::-1]
        mapa = cv2.resize(mapa, (4096, 2048), interpolation=cv2.INTER_AREA)
        # Curva de contraste: separa melhor os mares escuros das terras claras.
        v = np.arange(256) / 255
        mapa = cv2.LUT(mapa, np.clip(255 * 1.22 * v**1.45, 0, 255).astype(np.uint8))
        # Colunas repetidas na borda evitam a emenda em 180 graus.
        self.mapa = np.ascontiguousarray(np.concatenate([mapa, mapa[:, :2]], 1))
        self.tw, self.th = 4096, 2048
        m = self.m = RAIO + 2
        y, x = np.mgrid[-m:m, -m:m].astype(np.float32) + 0.5
        r = np.hypot(x, y)
        k = np.minimum(1, (RAIO - 0.5) / np.maximum(r, 1e-6))
        nx, ny = x * k / RAIO, -y * k / RAIO
        nz = np.sqrt(np.maximum(0, 1 - nx**2 - ny**2))
        self.lon = np.arctan2(nx, nz) / (2 * np.pi)
        self.v = ((0.5 - np.arcsin(np.clip(ny, -1, 1)) / np.pi) * self.th - 0.5).astype(np.float32)
        sol = np.array([-0.62, 0.32, 0.72])
        luz = np.clip(nx * sol[0] + ny * sol[1] + nz * sol[2], 0, 1) ** 0.7 * 1.2 + 0.03
        luz = luz * np.clip(RAIO - r, 0, 1)
        self.luz = np.repeat(luz[..., None], 3, 2).astype(np.float32)
        self.fora = np.repeat(1 - np.clip(RAIO - r, 0, 1)[..., None], 3, 2).astype(np.float32)

    def preparar(self, fundo):
        a = fundo[CY - self.m:CY + self.m, CX - self.m:CX + self.m]
        self.resto = cv2.multiply(a, self.fora, dtype=cv2.CV_8U)

    def desenhar(self, quadro, t):
        # Gira devagar quando um dos lados está de frente e mais rápido na passagem.
        f = (t - T_VISIVEL) / SEGUNDOS
        centro = 0.5 - f + 0.45 * np.sin(4 * np.pi * f) / (4 * np.pi)
        u = ((self.lon + centro) % 1 * self.tw).astype(np.float32)
        cor = cv2.remap(self.mapa, u, self.v, cv2.INTER_LINEAR)
        cor = cv2.multiply(cor, self.luz, dtype=cv2.CV_8U)
        quadro[CY - self.m:CY + self.m, CX - self.m:CX + self.m] = cv2.add(cor, self.resto)


def opacidade(t, centro, dur, fade=0.35):
    dist = abs((t - centro + SEGUNDOS / 2) % SEGUNDOS - SEGUNDOS / 2)
    return float(np.clip((dur / 2 - dist) / fade, 0, 1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mapa", type=Path)
    p.add_argument("estrelas", type=Path)
    p.add_argument("saida")
    p.add_argument("--quadro", type=int, help="salva só este quadro como imagem")
    a = p.parse_args()

    fundo = ceu(a.estrelas)
    lua = Lua(a.mapa)
    lua.preparar(fundo)
    c_titulo = base.camada(titulo, 30)
    c_fatos = [(base.camada(base.fato(v, s), 24), c, d) for v, s, c, d in FATOS]
    botoes = [base.seguir(1 + 0.06 * np.sin(np.pi * i / 15) ** 2) for i in range(16)]

    def quadro(n):
        q = fundo.copy()
        lua.desenhar(q, n / FPS)
        base.colar(q, c_titulo)
        for c, centro, dur in c_fatos:
            o = opacidade(n / FPS, centro, dur)
            if o:
                base.colar(q, c, o)
        k = n % (2 * FPS)
        base.colar(q, botoes[k if k < 16 else 0])
        return q

    if a.quadro is not None:
        Image.fromarray(quadro(a.quadro)).save(a.saida)
        return
    with tempfile.TemporaryDirectory() as tmp:
        som = Path(tmp) / "som.wav"
        base.trilha(som)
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
