"""Gera o vídeo 004, "A lua que joga água no espaço": um voo contínuo em 3D por Encélado.

Uso: python gerar.py ENCELADO.jpg SATURNO.jpg ESTRELAS.json SAIDA.mp4 [--quadros T1 T2 ... --folha F.png]
ENCELADO.jpg: src/textures/enceladus-4k.jpg do pacote npm astraeus-data.
SATURNO.jpg: public/textures/2k_saturn.jpg do pacote npm satviz.
ESTRELAS.json: data/stars.6.json do pacote npm d3-celestial.
Antes, 003-luas-com-oceano/narrar.py --pasta . cria narracao.flac e tempos.json.
Requer numba, scipy, opencv-python-headless, pillow e ffmpeg.
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import subprocess
import tempfile
from pathlib import Path

import numba
import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline

import cena3d

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("v3", AQUI.parent / "003-luas-com-oceano/gerar.py")
v3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v3)
base = v3.base
W, H, FPS = v3.W, v3.H, v3.FPS

# Voo da câmera: (segundo, posição, ponto observado). O fim volta ao começo, então o loop não tem corte.
VOO = [
    (0.0, (0.0, 1.15, 4.5), (0.0, 0.45, 0.0)),
    (5.6, (-2.5, 1.35, 3.0), (0.0, 0.60, 0.0)),
    (11.0, (-0.75, 2.70, 1.0), (-0.02, 0.95, -0.05)),
    (16.8, (0.0, 1.50, 1.25), (0.04, 1.14, -0.25)),
    (22.0, (0.05, 1.34, 0.50), (0.10, 1.27, -0.80)),
    (24.8, (0.08, 1.42, 0.35), (0.12, 1.30, -0.90)),
    (29.0, (0.05, 1.85, 2.30), (0.02, 0.95, -0.10)),
]


class Video:
    def __init__(self, encelado, saturno, estrelas):
        self.mundo = cena3d.Mundo(encelado, saturno, estrelas)
        self.tempos = json.loads((AQUI / "tempos.json").read_text())
        self.roteiro = json.loads((AQUI / "roteiro.json").read_text())
        self.dur = self.tempos[-1]["fim"]
        self.n = round(self.dur * FPS)
        t = [k[0] for k in VOO] + [self.dur]
        self.pos = CubicSpline(t, [k[1] for k in VOO] + [VOO[0][1]], bc_type="periodic")
        self.alvo = CubicSpline(t, [k[2] for k in VOO] + [VOO[0][2]], bc_type="periodic")
        perto = np.linalg.norm(self.pos(np.linspace(0, self.dur, 2000)), axis=1).min()
        assert perto > 1.1, f"a câmera bate no chão ({perto:.2f})"
        self.textos = [self._textos(r, c) for r, c in zip(self.roteiro, self.tempos)]
        self.botoes = [v3.Cena.botao(1 + 0.06 * np.sin(np.pi * k / 15) ** 2) for k in range(16)]

    @staticmethod
    def _textos(r, c):
        final = r.get("final")
        fixos = [v3.linhas([(r["topo"], 560 if final else 235, "ExtraBold", 100 if final else 62, "white")])]
        if "titulo" in r:
            a, b = r["titulo"]
            fixos.append(v3.linhas([(a, 870, "Black", 128, "white"), (b, 1000, "Black", 128, v3.AMARELO)], 30))
        destaque = None
        if "destaque" in r:
            a, b = r["destaque"]
            destaque = v3.linhas([(a, 1300, "ExtraBold", 58, "white"), (b, 1376, "ExtraBold", 58, v3.AMARELO)])
        leg = [(a, b, v3.linhas([(t.upper(), 1530, "Bold", 60, "white")], 18)) for a, b, t in v3.legendas(c["palavras"])]
        return fixos, destaque, leg

    def quadro(self, n):
        t = n / FPS
        q = self.mundo.quadro(self.pos(t), self.alvo(t), n / self.n, n)
        i = next((i for i, c in enumerate(self.tempos) if t < c["fim"]), len(self.tempos) - 1)
        c = self.tempos[i]
        fixos, destaque, leg = self.textos[i]
        # Na abertura o título já está na tela, para servir de capa; nas outras cenas o texto entra e sai suave.
        entra = 1.0 if i == 0 else min(1.0, (t - c["inicio"]) / 0.25)
        op = float(np.clip(min(entra, (c["fim"] - t) / 0.2), 0, 1))
        for camada in fixos:
            base.colar(q, camada, op)
        if destaque:
            base.colar(q, destaque, op * float(np.clip((t - c["inicio"] - 0.35 * (c["fim"] - c["inicio"])) / 0.3, 0, 1)))
        if self.roteiro[i].get("final"):
            k = int((t - c["inicio"]) * FPS) % (2 * FPS)
            base.colar(q, self.botoes[k if k < 16 else 0], op)
        for a, b, camada in leg:
            if a <= t < b:
                base.colar(q, camada)
        return q


VIDEO = None


def parte(args):
    """Desenha um trecho num processo próprio."""
    q0, q1, saida = args
    numba.set_num_threads(1)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264",
         "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-threads", "1",
         "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         str(saida)], stdin=subprocess.PIPE)
    for n in range(q0, q1):
        ff.stdin.write(VIDEO.quadro(n).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg falhou")


def main():
    global VIDEO
    p = argparse.ArgumentParser()
    p.add_argument("encelado", type=Path)
    p.add_argument("saturno", type=Path)
    p.add_argument("estrelas", type=Path)
    p.add_argument("saida", nargs="?")
    p.add_argument("--quadros", type=float, nargs="+", help="só desenha estes segundos, lado a lado")
    p.add_argument("--folha", default="folha.png")
    a = p.parse_args()
    v3.cv2.setNumThreads(1)  # antes do fork: threads do OpenCV travam os processos filhos
    VIDEO = Video(a.encelado, a.saturno, a.estrelas)
    if a.quadros:
        folha = np.concatenate([VIDEO.quadro(round(t * FPS)) for t in a.quadros], 1)
        Image.fromarray(folha).resize((folha.shape[1] // 3, H // 3), Image.LANCZOS).save(a.folha)
        return
    n, passo = VIDEO.n, 60
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        partes = [(i, min(n, i + passo), tmp / f"{i:05d}.mp4") for i in range(0, n, passo)]
        # fork: os processos dividem as texturas na memória.
        with mp.get_context("fork").Pool(4) as pool:
            for k, _ in enumerate(pool.imap_unordered(parte, partes), 1):
                print(f"{k}/{len(partes)}", flush=True)
        (tmp / "lista.txt").write_text("".join(f"file '{f}'\n" for *_, f in partes))
        base.trilha(tmp / "som.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"),
             "-i", str(AQUI / "narracao.flac"), "-stream_loop", "-1", "-i", str(tmp / "som.wav"),
             "-filter_complex",
             "[1]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[2]volume=0.16[m];"
             "[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{n / FPS:.3f}",
             "-movflags", "+faststart", a.saida], check=True)


if __name__ == "__main__":
    main()
