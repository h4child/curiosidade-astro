"""Gera narracao.flac e tempos.json (início e fim de cada palavra) a partir de roteiro.json.

Uso: python narrar.py PASTA_SUPERTONIC PASTA_WHISPER [--voz N] [--pasta PASTA_DO_VIDEO]
PASTA_SUPERTONIC: modelo Supertonic 3 no formato do sherpa-onnx.
PASTA_WHISPER: Whisper small no formato do faster-whisper; mede o tempo das palavras.
Requer sherpa-onnx, faster-whisper, numpy e ffmpeg.
"""
import argparse
import json
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import sherpa_onnx
from faster_whisper import WhisperModel

AQUI = Path(__file__).resolve().parent
PAUSA_FRASE, PAUSA_CENA = 0.22, 0.5
# Grafias que fazem a voz falar certo; as legendas usam o texto do roteiro.
PRONUNCIA = {"Encélado": "Ensélado", "Valles Marineris": "Vales Marinéris", "é Io,": "é Ío,",
             "SpaceX": "Speice Écs", "Falcon": "Fálcon", "Chandrayaan": "Tchandraiã", "Eric Fossum": "Érik Fóssum",
             "Voyager": "Vóiager",
             "Dimorphos": "Dimórfos", "Hera": "Héra", "Apollo": "Apolo", "Houston": "Ríuston",
             "James Webb": "Djêimes Uéb", "Apófis": "Apófiss"}


def sintetizador(pasta):
    c = sherpa_onnx.OfflineTtsConfig()
    s = c.model.supertonic
    for campo in ("duration_predictor", "text_encoder", "vector_estimator", "vocoder"):
        setattr(s, campo, str(pasta / f"{campo}.onnx"))
    s.tts_json = str(pasta / "tts.json")
    s.unicode_indexer = str(pasta / "unicode_indexer.bin")
    s.voice_style = str(pasta / "voice.bin")
    c.model.num_threads = 4
    return sherpa_onnx.OfflineTts(c)


def aparar(x, sr):
    """Tira o silêncio das pontas, deixando uma folga curta."""
    ativo = np.nonzero(np.abs(x) > 0.012)[0]
    f = int(0.04 * sr)
    return x[max(0, ativo[0] - f):ativo[-1] + 2 * f]


def limpar(p):
    return "".join(c for c in p.lower() if c.isalnum())


def tempos_palavras(texto, x, sr, whisper):
    """Alinha as palavras do roteiro às reconhecidas; as que faltam são interpoladas."""
    y = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)
    ouvidas = [w for s in whisper.transcribe(y, language="pt", word_timestamps=True)[0] for w in s.words]
    palavras = texto.split()
    a, b = [limpar(p) for p in palavras], [limpar(w.word) for w in ouvidas]
    inicio = [None] * len(a)
    for i, j, n in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            inicio[i + k] = float(ouvidas[j + k].start)
    inicio[0] = 0.0
    pos = np.cumsum([0] + [len(p) + 1 for p in palavras])
    dur = len(x) / sr
    sabidos = [i for i, v in enumerate(inicio) if v is not None]
    t = np.interp(pos, [pos[i] for i in sabidos] + [pos[-1]], [inicio[i] for i in sabidos] + [dur])
    t = np.maximum.accumulate(t)
    return [[p, float(t[i]), float(t[i + 1])] for i, p in enumerate(palavras)], " ".join(w.word.strip() for w in ouvidas)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("supertonic", type=Path)
    p.add_argument("whisper", type=Path)
    p.add_argument("--voz", type=int, default=5)
    p.add_argument("--pasta", type=Path, default=AQUI, help="onde está o roteiro.json e onde sai o resultado")
    a = p.parse_args()
    roteiro = json.loads((a.pasta / "roteiro.json").read_text())
    tts, whisper = sintetizador(a.supertonic), WhisperModel(str(a.whisper), device="cpu", compute_type="int8")
    g = sherpa_onnx.GenerationConfig()
    g.sid, g.num_steps, g.speed, g.extra = a.voz, 12, 1.08, {"lang": "pt"}
    sr, partes, cenas, t = tts.sample_rate, [], [], 0.0

    def juntar(x):
        nonlocal t
        partes.append(x)
        t += len(x) / sr

    for cena in roteiro:
        ini, palavras = t, []
        juntar(np.zeros(int(0.15 * sr), np.float32))
        for frase in cena["fala"]:
            falada = frase
            for escrita, som in PRONUNCIA.items():
                falada = falada.replace(escrita, som)
            x = aparar(np.array(tts.generate(falada, g).samples, np.float32), sr)
            x *= 0.09 / np.sqrt((x**2).mean())
            pal, ouvido = tempos_palavras(frase, x, sr, whisper)
            print("ROTEIRO:", frase, "\nOUVIDO: ", ouvido)
            palavras += [[w, round(t + i, 3), round(t + f, 3)] for w, i, f in pal]
            juntar(x)
            juntar(np.zeros(int(PAUSA_FRASE * sr), np.float32))
        juntar(np.zeros(int((PAUSA_CENA - PAUSA_FRASE) * sr), np.float32))
        cenas.append({"inicio": round(ini, 3), "fim": round(t, 3), "palavras": palavras})
    som = np.clip(np.concatenate(partes), -1, 1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                    str(a.pasta / "narracao.flac")], input=som.astype("<f4").tobytes(), check=True)
    (a.pasta / "tempos.json").write_text(json.dumps(cenas, ensure_ascii=False, indent=1))
    print("duração", round(t, 2), [round(c["fim"] - c["inicio"], 1) for c in cenas])


if __name__ == "__main__":
    main()
