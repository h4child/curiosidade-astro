#!/usr/bin/env bash
# Instala as dependências e baixa imagens, sons, voz e Whisper. Uso: bash preparar.sh [PASTA_DE_TRABALHO]
# Deixa tudo em PASTA/npm, PASTA/tts e PASTA/whisper (padrão: ~/curiosidade-base). Pode rodar de novo sem refazer.
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
base=$(mkdir -p "${1:-$HOME/curiosidade-base}" && cd "${1:-$HOME/curiosidade-base}" && pwd)
pip install -q -r "$aqui/requisitos.txt"
command -v ffmpeg >/dev/null || { echo "falta o ffmpeg (apt install ffmpeg)"; exit 1; }
[ -d /usr/share/fonts/opentype/inter ] || { echo "falta a fonte Inter (apt install fonts-inter)"; exit 1; }
bash "$aqui/../motor3d/baixar.sh" "$base/npm"
python3 "$aqui/modelos.py" "$base"
python3 "$aqui/reais.py" "$base" || echo "aviso: imagens reais não baixadas (rede); só os vídeos que as usam precisam delas"
echo "pronto: $base"
