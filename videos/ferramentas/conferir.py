"""Confere um vídeo pronto: formato, tamanho, volume, fala e uma folha com 12 quadros.

Uso: python conferir.py VIDEO.mp4 [--whisper PASTA_WHISPER] [--folha folha.jpg]
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("--whisper", type=Path, help="transcreve a fala, para achar palavra mal pronunciada")
    p.add_argument("--folha", default="folha.jpg")
    a = p.parse_args()
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-of", "json", "-show_entries", "stream=codec_name,width,height:format=duration,size",
         str(a.video)], check=True, capture_output=True, text=True).stdout)
    dur, mb = float(info["format"]["duration"]), int(info["format"]["size"]) / 1e6
    v = info["streams"][0]
    print(f"{v['codec_name']} {v['width']}x{v['height']}, {dur:.1f} s, {mb:.0f} MB")
    if (v["width"], v["height"]) != (1080, 1920) or mb >= 100:
        print("ATENÇÃO: deve ser 1080x1920 e ter menos de 100 MB (limite do GitHub)")
    log = subprocess.run(["ffmpeg", "-i", str(a.video), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print("volume:", ", ".join(re.findall(r"(?:mean|max)_volume: [-\d.]+ dB", log)) or "SEM ÁUDIO")
    folha = Image.new("RGB", (1620, 960))
    for i in range(12):
        bruto = subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", f"{min(dur * i / 11, dur - 0.05):.3f}", "-i", str(a.video), "-frames:v", "1",
             "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
        folha.paste(Image.frombytes("RGB", (270, 480), bruto), (i % 6 * 270, i // 6 * 480))
    folha.save(a.folha, quality=90)
    print("folha:", a.folha)
    if a.whisper:
        from faster_whisper import WhisperModel
        som = np.frombuffer(subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(a.video), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
            check=True, capture_output=True).stdout, np.float32)
        modelo = WhisperModel(str(a.whisper), device="cpu", compute_type="int8")
        print("fala:", " ".join(s.text.strip() for s in modelo.transcribe(som, language="pt")[0]))


if __name__ == "__main__":
    main()
