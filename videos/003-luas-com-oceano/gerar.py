"""Gera o vídeo 003, "Luas com mais água que a Terra" (1080x1920, 30 fps).

Uso: python gerar.py PASTA_MAPAS ESTRELAS.json SAIDA.mp4 [--quadros T1 T2 ... --folha F.png]
PASTA_MAPAS é src/textures do pacote npm astraeus-data; ESTRELAS.json é data/stars.8.json do d3-celestial.
Antes, narrar.py cria narracao.flac e tempos.json. Textos e trilha vêm do vídeo 001; o céu, do 002.
"""
import argparse
import importlib.util
import json
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent


def modulo(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, AQUI.parent / caminho)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


base = modulo("base", "001-nunca-parado/gerar.py")
lua = modulo("lua", "002-lado-oculto/gerar.py")
W, H, FPS, CX = base.W, base.H, base.FPS, base.CX
AMARELO = "#FFD23F"
VOLTA = 10  # quadros finais que se dissolvem no começo, para o loop

# Câmera por cena: longitude e latitude no centro, raio e centro do globo na tela (início -> fim), luz.
CAMERAS = [
    dict(lon=(-128, -112), lat=(8, 8), raio=(560, 640), x=(540, 540), y=(900, 900), sol=(-.62, .35, .7)),
    dict(lon=(-105, -80), lat=(5, -5), raio=(500, 600), x=(540, 540), y=(820, 820), sol=(-.55, .3, .78)),
    dict(lon=(-75, -35), lat=(10, 10), raio=(480, 580), x=(540, 540), y=(820, 820), sol=(.55, .35, .76)),
    dict(lon=(-20, 25), lat=(-52, -62), raio=(480, 640), x=(540, 540), y=(820, 820), sol=(-.5, .4, .77)),
    dict(lon=(-75, -55), lat=(-6, 0), raio=(1050, 900), x=(760, 640), y=(1240, 1150), sol=(-.75, .6, .28)),
    dict(lon=(60, 85), lat=(5, 5), raio=(700, 760), x=(540, 540), y=(1900, 1880), sol=(-.3, .9, .3)),
]
# Ganho por canal: aquece o mapa em cinza de Europa e escurece o de Ganimedes, que é muito claro.
TOM = {"europa-2k.jpg": (1.06, 1.0, 0.9), "ganymede-2k.jpg": (0.8, 0.8, 0.8)}
CEUS = [(84, 0), (100, -10), (270, -20), (190, 10), (84, -5), (300, 20)]


@lru_cache(maxsize=None)
def mapa(caminho):
    m = cv2.cvtColor(cv2.imread(str(caminho)), cv2.COLOR_BGR2RGB)
    v = np.arange(256) / 255
    curva = np.clip(v**1.35 * 1.2, 0, 1) * 255
    tons = TOM.get(Path(caminho).name, (1, 1, 1))
    lut = np.stack([np.clip(curva * t, 0, 255) for t in tons], 1).astype(np.uint8)[None]
    m = cv2.LUT(m, lut)
    # Colunas repetidas na borda evitam a emenda em 180 graus.
    return np.ascontiguousarray(np.concatenate([m[:, -2:], m, m[:, :3]], 1))


def globo(quadro, tex, lon, lat, raio, cx, cy, sol):
    x0, x1 = max(0, int(cx - raio - 2)), min(W, int(cx + raio + 3))
    y0, y1 = max(0, int(cy - raio - 2)), min(H, int(cy + raio + 3))
    x = (np.arange(x0, x1, dtype=np.float32) - cx)[None] / raio
    y = -(np.arange(y0, y1, dtype=np.float32) - cy)[:, None] / raio
    r = np.sqrt(x * x + y * y)
    k = np.minimum(1, (1 - 0.5 / raio) / np.maximum(r, 1e-6))
    nx, ny = x * k, y * k
    nz = np.sqrt(np.maximum(0, 1 - nx * nx - ny * ny))
    a = np.float32(np.radians(lat))
    py, pz = ny * np.cos(a) + nz * np.sin(a), nz * np.cos(a) - ny * np.sin(a)
    tw, th = tex.shape[1] - 5, tex.shape[0]
    u = ((np.arctan2(nx, pz) / (2 * np.pi) + 0.5 + lon / 360) % 1 * tw + 1.5).astype(np.float32)
    v = ((0.5 - np.arcsin(np.clip(py, -1, 1)) / np.pi) * th - 0.5).astype(np.float32)
    cor = cv2.remap(tex, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    s = np.array(sol) / np.linalg.norm(sol)
    luz = np.clip(nx * s[0] + ny * s[1] + nz * s[2], 0, 1) ** 0.75 * 1.22 + 0.025
    alfa = np.clip((1 - r) * raio, 0, 1)
    luz, fora = ((np.repeat(c[..., None], 3, 2)).astype(np.float32) for c in (luz * alfa, 1 - alfa))
    area = quadro[y0:y1, x0:x1]
    area[:] = cv2.add(cv2.multiply(cor, luz, dtype=cv2.CV_8U), cv2.multiply(area, fora, dtype=cv2.CV_8U))


def linhas(itens, sombra=24):
    """itens: (texto, y, peso, tamanho, cor). O tamanho diminui se a linha não couber."""
    def f(d):
        for texto, y, peso, tam, cor in itens:
            while d.textlength(texto, font=base.fonte(peso, tam)) > W - 130:
                tam -= 2
            d.text((CX, y), texto, font=base.fonte(peso, tam), fill=cor, anchor="mm")
    return base.camada(f, sombra)


def legendas(palavras):
    """Agrupa as palavras em trechos curtos: (início, fim, texto)."""
    grupos, atual = [], []
    for i, (p, ini, fim) in enumerate(palavras):
        atual.append((p, ini, fim))
        texto = " ".join(a[0] for a in atual)
        prox = palavras[i + 1][0] if i + 1 < len(palavras) else ""
        cheio = len(texto) + len(prox) > 25
        if p[-1] in ".!?" or (p[-1] == "," and len(texto) > 11) or not prox or cheio:
            grupos.append([atual[0][1], fim, texto])
            atual = []
    for a, b in zip(grupos, grupos[1:]):
        a[1] = b[0]
    grupos[-1][1] += 0.3
    return grupos


class Cena:
    def __init__(self, i, mapas, estrelas):
        self.r = json.loads((AQUI / "roteiro.json").read_text())[i]
        self.t = json.loads((AQUI / "tempos.json").read_text())[i]
        self.dur = self.t["fim"] - self.t["inicio"]
        self.cam = CAMERAS[i]
        self.tex = mapa(mapas / self.r["mapa"])
        self.ceu = lua.ceu(estrelas, *CEUS[i])
        self.final = self.r.get("final", False)
        y = 560 if self.final else 235
        self.topo = linhas([(self.r["topo"], y, "ExtraBold", 100 if self.final else 62, "white")])
        self.titulo = self.destaque = None
        if "titulo" in self.r:
            a, b = self.r["titulo"]
            self.titulo = linhas([(a, 870, "Black", 128, "white"), (b, 1000, "Black", 128, AMARELO)], 30)
        if "destaque" in self.r:
            a, b = self.r["destaque"]
            self.destaque = linhas([(a, 1300, "ExtraBold", 58, "white"), (b, 1376, "ExtraBold", 58, AMARELO)])
        self.leg = [(a, b, linhas([(t.upper(), 1530, "Bold", 60, "white")], 18))
                    for a, b, t in legendas(self.t["palavras"])]
        self.botoes = [self.botao(1 + 0.06 * np.sin(np.pi * k / 15) ** 2) for k in range(16)] if self.final else []

    @staticmethod
    def botao(escala):
        rgb, a, y, x = base.seguir(escala)
        return rgb, a, y - 640, x

    def quadro(self, t, texto=True):
        """t em segundos desde o início da cena."""
        p = min(1, t / self.dur)
        c = {k: v if k == "sol" else v[0] + (v[1] - v[0]) * p for k, v in self.cam.items()}
        q = self.ceu.copy()
        globo(q, self.tex, c["lon"], c["lat"], c["raio"], c["x"], c["y"], c["sol"])
        if not texto:
            return q
        base.colar(q, self.topo)
        if self.titulo:
            base.colar(q, self.titulo)
        if self.destaque:
            o = float(np.clip((t - self.dur * 0.35) / 0.3, 0, 1))
            if o:
                base.colar(q, self.destaque, o)
        if self.final:
            k = int(t * FPS) % (2 * FPS)
            base.colar(q, self.botoes[k if k < 16 else 0])
        for a, b, camada in self.leg:
            if a <= t + self.t["inicio"] < b:
                base.colar(q, camada)
        return q


def codificar(i, mapas, estrelas, saida):
    cv2.setNumThreads(1)
    c = Cena(i, mapas, estrelas)
    q0, q1 = round(c.t["inicio"] * FPS), round(c.t["fim"] * FPS)
    n = q1 - q0
    volta = Cena(0, mapas, estrelas).quadro(0) if c.final else None
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264",
         "-preset", "medium", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709", str(saida)], stdin=subprocess.PIPE)
    for k in range(n):
        q = c.quadro(k / FPS)
        if volta is not None and k >= n - VOLTA:
            m = (k - n + VOLTA + 1) / (VOLTA + 1)
            q = cv2.addWeighted(volta, m, q, 1 - m, 0)
        ff.stdin.write(q.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg falhou")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mapas", type=Path)
    p.add_argument("estrelas", type=Path)
    p.add_argument("saida", nargs="?")
    p.add_argument("--quadros", type=float, nargs="+", help="só desenha estes segundos, lado a lado")
    p.add_argument("--folha", default="folha.png")
    a = p.parse_args()
    tempos = json.loads((AQUI / "tempos.json").read_text())

    if a.quadros:
        fotos = []
        for t in a.quadros:
            i = next(i for i, c in enumerate(tempos) if t < c["fim"])
            fotos.append(Cena(i, a.mapas, a.estrelas).quadro(t - tempos[i]["inicio"]))
        folha = np.concatenate(fotos, 1)
        Image.fromarray(folha).resize((folha.shape[1] // 3, H // 3), Image.LANCZOS).save(a.folha)
        return

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        n = len(tempos)
        partes = [tmp / f"{i}.mp4" for i in range(n)]
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(codificar, range(n), [a.mapas] * n, [a.estrelas] * n, partes))
        (tmp / "lista.txt").write_text("".join(f"file '{f}'\n" for f in partes))
        base.trilha(tmp / "som.wav")
        fim = tempos[-1]["fim"]
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"),
             "-i", str(AQUI / "narracao.flac"), "-stream_loop", "-1", "-i", str(tmp / "som.wav"),
             "-filter_complex",
             "[1]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[2]volume=0.16[m];"
             "[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{fim:.3f}",
             "-movflags", "+faststart", a.saida], check=True)


if __name__ == "__main__":
    main()
