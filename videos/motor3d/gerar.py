"""Gera um vídeo narrado em 3D (1080x1920, 30 fps, em loop) a partir da pasta dele.

Uso: python gerar.py PASTA_DO_VIDEO PASTA_NPM SAIDA.mp4
     python gerar.py PASTA_DO_VIDEO PASTA_NPM --quadros T1 T2 ... [--folha F.png]
A pasta do vídeo tem roteiro.json, tempos.json, narracao.flac (feitos por 003-luas-com-oceano/narrar.py) e cena.py,
com uma classe Cena(mundo) que define voo(t) e desenhar(mundo, fase, t, n). PASTA_NPM: ver baixar.sh.
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import subprocess
import sys
import tempfile
from pathlib import Path

import numba
import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import sons  # noqa: E402
from mundo import Mundo  # noqa: E402


def modulo(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


v3 = modulo("v3", AQUI.parent / "003-luas-com-oceano/gerar.py")
base = v3.base
W, H, FPS = v3.W, v3.H, v3.FPS
TOPO = 360  # altura da frase de cima; pedido do Rodgger depois do vídeo 004


class Video:
    def __init__(self, pasta, npm):
        self.pasta = pasta
        self.tempos = json.loads((pasta / "tempos.json").read_text())
        self.roteiro = json.loads((pasta / "roteiro.json").read_text())
        self.dur = self.tempos[-1]["fim"]
        self.n = round(self.dur * FPS)
        cena = modulo("cena", pasta / "cena.py")
        self.mundo = Mundo(npm)
        self.cena = cena.Cena(self.mundo)
        # Voo da câmera: a chave 2.5 é a metade da cena 2. O fim volta ao começo, então o loop não tem corte.
        t = [self.segundo(k[0]) for k in cena.VOO] + [self.dur]
        voo = [np.concatenate([np.ravel(v).astype(float) for v in k[1:]]) for k in cena.VOO]
        self.voo = CubicSpline(t, voo + [voo[0]], bc_type="periodic")
        self.textos = [self._textos(r, c) for r, c in zip(self.roteiro, self.tempos)]
        self.botoes = [v3.Cena.botao(1 + 0.06 * np.sin(np.pi * k / 15) ** 2) for k in range(16)]

    def segundo(self, k):
        c = self.tempos[int(k)]
        return c["inicio"] + (k - int(k)) * (c["fim"] - c["inicio"])

    @staticmethod
    def _textos(r, c):
        final = r.get("final")
        fixos = [v3.linhas([(r["topo"], 560 if final else TOPO, "ExtraBold", 100 if final else 62, "white")])]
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
        i = next((i for i, c in enumerate(self.tempos) if t < c["fim"]), len(self.tempos) - 1)
        c = self.tempos[i]
        # k é o relógio das cenas: 2.5 é a metade da cena 2.
        k = i + min(0.999, (t - c["inicio"]) / (c["fim"] - c["inicio"]))
        q = self.cena.desenhar(self.mundo, self.voo(t), n / self.n, k, n)
        fixos, destaque, leg = self.textos[i]
        # Na abertura o título já está na tela, para servir de capa; nas outras cenas o texto entra e sai suave.
        entra = 1.0 if i == 0 else min(1.0, (t - c["inicio"]) / 0.25)
        op = float(np.clip(min(entra, (c["fim"] - t) / 0.2), 0, 1))
        for camada in fixos:
            base.colar(q, camada, op)
        if destaque:
            base.colar(q, destaque, op * float(np.clip((t - c["inicio"] - 0.35 * (c["fim"] - c["inicio"])) / 0.3, 0, 1)))
        if self.roteiro[i].get("final"):
            b = int((t - c["inicio"]) * FPS) % (2 * FPS)
            base.colar(q, self.botoes[b if b < 16 else 0], op)
        for a, b, camada in leg:
            if a <= t < b:
                base.colar(q, camada)
        return q


VIDEO = None


def taxa(dur):
    """Teto da taxa de vídeo, em bit/s: 10 Mbit/s, ou menos para vídeos longos ficarem abaixo de 100 MB no GitHub."""
    return min(10_000_000, int(85e6 * 8 / dur))


def parte(args):
    """Desenha um trecho num processo próprio."""
    q0, q1, saida = args
    numba.set_num_threads(1)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264",
         "-preset", "medium", "-crf", "20", "-maxrate", str(taxa(VIDEO.n / FPS)), "-bufsize", "6M", "-threads", "1",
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
    p.add_argument("pasta", type=Path)
    p.add_argument("npm", type=Path)
    p.add_argument("saida", nargs="?")
    p.add_argument("--quadros", type=float, nargs="+", help="só desenha estes segundos, lado a lado")
    p.add_argument("--folha", default="folha.png")
    a = p.parse_args()
    if not a.saida and not a.quadros:
        p.error("diga o arquivo de saída ou use --quadros")
    v3.cv2.setNumThreads(1)  # antes do fork: threads do OpenCV travam os processos filhos
    VIDEO = Video(a.pasta.resolve(), a.npm)
    if a.quadros:
        folha = np.concatenate([VIDEO.quadro(round(t * FPS) % VIDEO.n) for t in a.quadros], 1)
        Image.fromarray(folha).resize((folha.shape[1] // 3, H // 3), Image.LANCZOS).save(a.folha)
        return
    VIDEO.quadro(0)  # compila o numba uma vez, antes de dividir o trabalho
    n, passo = VIDEO.n, 40
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        partes = [(i, min(n, i + passo), tmp / f"{i:05d}.mp4") for i in range(0, n, passo)]
        # fork: os processos dividem as texturas na memória.
        with mp.get_context("fork").Pool(4) as pool:
            for k, _ in enumerate(pool.imap_unordered(parte, partes, chunksize=1), 1):
                print(f"{k}/{len(partes)}", flush=True)
        (tmp / "lista.txt").write_text("".join(f"file '{f}'\n" for *_, f in partes))
        vol = sons.fundo_musical(a.pasta.resolve(), n / FPS, base.trilha, tmp / "som.wav")
        sons.misturar(a.pasta.resolve(), a.npm, tmp / "som.wav", n / FPS, tmp / "mix.wav", vol)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"),
             "-i", str(tmp / "mix.wav"),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{n / FPS:.3f}",
             "-movflags", "+faststart", a.saida], check=True)


if __name__ == "__main__":
    main()
