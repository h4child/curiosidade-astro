"""Efeitos sonoros combinados com a narração.

Todo vídeo ganha batida no título, vento nas trocas de cena, toque no destaque e brilho no botão de seguir.
Os outros vêm do roteiro: cada cena pode ter "sons": [[PALAVRA, SOM, VOLUME, DURACAO]], e o som toca junto da palavra
falada. VOLUME (1) e DURACAO (a do arquivo) podem faltar; com DURACAO maior que o arquivo, o som se repete.

Uso: python sons.py PASTA_DO_VIDEO PASTA_NPM VIDEO.mp4 SAIDA.mp4   (troca só o som de um vídeo já desenhado)
"""
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

import musica

SR = 48000
_F, _G = "@fastmotion/sfx/package/sounds", "game-sound-effects/package/public/sounds"
# nome: arquivo, volume de base, corte de agudos em Hz (0 = sem corte). Todos são CC0.
SONS = {
    "titulo": ("cinematic-slam-massive", .75, 0), "batida": ("cinematic-drum-big", .6, 0),
    "impacto": ("impact-deep-firm", .7, 0), "estrondo": ("cinematic-thunder-massive", .7, 0),
    "metal": ("cinematic-metal-big", .5, 0), "destaque": ("boom-hit-soft", .55, 0),
    "queda": ("boom-drop-strong", .6, 0), "grave": ("bass-rumble-long", .7, 0), "subgrave": ("bass-sub-drop-long", .7, 0),
    "chega": ("reverse-whoosh-medium-soft", .5, 0), "passa": ("whoosh-slow-medium", .5, 0),
    "rasante": ("whoosh-slow-hard", .6, 0), "rapido": ("whoosh-fast-medium", .5, 0),
    "suspense": ("riser-2s-strong", .4, 0), "sobe": ("riser-1s-soft", .4, 0), "desce": ("faller-2s-strong", .45, 0),
    "brilho": ("shimmer-long-bright", .4, 0), "faisca": ("shimmer-short-sparkle", .4, 0),
    "seguir": ("notification-success-sparkle", .4, 0), "contagem": ("data-countup-medium", .35, 0),
    "numero": ("data-number-land", .5, 0), "bipe": ("digital-blip-clear", .35, 0), "scanner": ("digital-scan-clear", .4, 0),
    "radio": ("digital-radio", .4, 0), "ligar": ("digital-power-up", .4, 0), "falha": ("digital-signal-drop", .4, 0),
    "camera": ("mechanical-shutter-heavy", .7, 0), "clique": ("mechanical-shutter-light", .6, 0),
    "trava": ("mechanical-latch-heavy", .6, 0), "moedas": ("money-coins-pour", .45, 0), "cresce": ("transform-grow", .4, 0),
    "encolhe": ("transform-shrink", .4, 0), "estica": ("transform-stretch", .45, 0), "pop": ("pop-medium-in", .4, 0),
    "relogio": ("time-clock", .4, 0), "aplauso": ("celebration-applause-big", .35, 0),
    "explosao": ("lowFrequency_explosion_000", .8, 0), "motor": ("thrusterFire_000", .55, 1800),
    "zumbido": ("spaceEngineLow_000", .4, 900), "laser": ("laserLarge_000", .3, 0),
    "gelo": ("impactGlass_light_001", .4, 0), "gelo2": ("impactGlass_medium_002", .4, 0), "vento": ("wind-1", .45, 0),
    "fogo": ("campfire-1", .5, 0), "bolhas": ("bubbles-2", .5, 700),
}


@lru_cache(None)
def catalogo(npm):
    j = json.loads((npm / "@fastmotion/sfx/package/sounds.json").read_text())["sounds"]
    # sync.at: instante, dentro do arquivo, em que o som "acontece".
    r = {s["id"]: (npm / "@fastmotion/sfx/package" / s["file"], (s.get("sync") or {}).get("at", 0)) for s in j}
    for f in (npm / "game-sound-effects/package").rglob("*.mp3"):
        r.setdefault(f.stem, (f, 0))
    return r


@lru_cache(None)
def ler(npm, nome):
    arq, vol, corte = SONS[nome]
    f, marca = catalogo(npm)[arq]
    filtro = ["-af", f"lowpass=f={corte}"] if corte else []
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), *filtro, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       check=True, capture_output=True).stdout
    x = np.frombuffer(b, np.float32).reshape(-1, 2)
    return x / max(1e-6, np.abs(x).max()) * vol, marca


def esticar(x, dur):
    """Repete o som com passagem suave até a duração pedida, e some no fim."""
    n, m = int(dur * SR), min(len(x) // 4, SR // 4)
    if n > len(x):
        r = np.linspace(0, 1, m, dtype=np.float32)[:, None]
        y = x.copy()
        while len(y) < n:
            y = np.concatenate([y[:-m], y[-m:] * (1 - r) ** .5 + x[:m] * r ** .5, x[m:]])
        x = y
    x = x[:n].copy()
    f = min(len(x) // 3, SR // 2)
    x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None] ** 1.5
    x[:SR // 50] *= np.linspace(0, 1, SR // 50, dtype=np.float32)[:, None]
    return x


def limpar(p):
    return "".join(c for c in p.lower() if c.isalnum())


def efeitos(pasta, npm, dur):
    """Faixa estéreo só com os efeitos; o que passa do fim volta no começo, para o loop não ter corte."""
    roteiro, tempos = (json.loads((pasta / f).read_text()) for f in ("roteiro.json", "tempos.json"))
    n = round(dur * SR)
    faixa = np.zeros((n, 2), np.float32)

    def tocar(nome, t, vol=1.0, d=None):
        x, marca = ler(npm, nome)
        if d:
            x, marca = esticar(x, d), 0
        i = np.arange(len(x)) + round((t - marca) * SR)
        np.add.at(faixa, i % n, x * vol)

    for k, (r, c) in enumerate(zip(roteiro, tempos)):
        a, b = c["inicio"], c["fim"]
        if k == 0:
            tocar("titulo", 0.03)
        else:
            tocar("chega", a, .8)
            tocar("passa" if k % 2 else "rasante", a + .12, .8)
        if "destaque" in r:
            tocar("destaque", a + .35 * (b - a) + .1)
        if r.get("final"):
            tocar("seguir", a + .35)
        for som in r.get("sons", []):
            palavra, nome, vol, d = (som + [1.0, None])[:4] if len(som) < 4 else som
            t = next((w[1] for w in c["palavras"] if limpar(w[0]).startswith(limpar(palavra))), None)
            if t is None:
                raise ValueError(f"{pasta.name}: a cena {k} não fala {palavra!r}")
            tocar(nome, t, vol, d)
    return faixa


def fundo_musical(pasta, dur, trilha_padrao, saida):
    """Trilha de suspense se o roteiro pedir ("musica" na primeira cena); senão, o ambiente de sempre."""
    roteiro, tempos = (json.loads((pasta / f).read_text()) for f in ("roteiro.json", "tempos.json"))
    plano = roteiro[0].get("musica")
    if plano:
        musica.gravar(saida, tempos, plano, dur)
        return 0.42
    trilha_padrao(saida)
    return 0.16


def misturar(pasta, npm, trilha, dur, saida, volume=0.16):
    """Junta narração, efeitos e música de fundo; os efeitos baixam um pouco quando a voz fala."""
    fx = efeitos(pasta, npm, dur)
    fx = np.tanh(fx)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(pasta / "narracao.flac"), "-stream_loop", "-1", "-i", str(trilha),
         "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-filter_complex",
         f"[0]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,asplit=3[v][vc][vm];[1]volume={volume}[m0];[m0][vm]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=350[m];"
         "[2][vc]sidechaincompress=threshold=0.03:ratio=2.5:attack=15:release=220[e];"
         f"[v][m][e]amix=inputs=3:duration=first:normalize=0,atrim=0:{dur:.3f},"
         "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]",
         "-map", "[a]", "-t", f"{dur:.3f}", str(saida)], input=fx.astype("<f4").tobytes(), check=True)


def main():
    import tempfile

    pasta, npm, video, saida = map(Path, sys.argv[1:5])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from gerar import base

    dur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of",
                                "csv=p=0", str(video)], check=True, capture_output=True, text=True).stdout)
    with tempfile.TemporaryDirectory() as tmp:
        vol = fundo_musical(pasta.resolve(), dur, base.trilha, Path(tmp) / "som.wav")
        misturar(pasta.resolve(), npm, Path(tmp) / "som.wav", dur, Path(tmp) / "mix.wav", vol)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", f"{tmp}/mix.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)], check=True)


if __name__ == "__main__":
    main()
