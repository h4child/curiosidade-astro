#!/usr/bin/env bash
# Baixa os pacotes npm com as imagens, os sons e o catálogo de estrelas. Uso: bash baixar.sh PASTA_NPM
set -euo pipefail
mkdir -p "$1"
cd "$1"
for p in artastra@1.0.8 astraeus-data@0.15.2 satviz@0.5.1 three-globe@2.45.7 d3-celestial@0.7.35 spacekit.js@0.1.1 \
         @tracing-the-sky/engine@0.1.5 @johnmorrisdotca/wakusei-planets@1.5.2 \
         @fastmotion/sfx@0.7.0 game-sound-effects@0.2.6; do
  nome=${p%@*}
  [ -d "$nome/package" ] && continue
  arquivo=$(npm pack --silent "$p")
  mkdir -p "$nome"
  tar -xzf "$arquivo" -C "$nome"
  rm "$arquivo"
done
# Modelos 3D da NASA (sem direitos autorais); só as pastas usadas nos vídeos.
if [ ! -d nasa-3d-resources ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/nasa/NASA-3D-Resources nasa-3d-resources
fi
git -C nasa-3d-resources sparse-checkout set "3D Models/Saturn V" "3D Models/Cassini-Huygens (A)" "3D Models/Wide Field Planetary Camera" "3D Models/Mars 2020 Perseverance Rover" "3D Models/Voyager Probe (A)" "3D Models/Voyager Probe (B)" "3D Models/1999 RQ36 asteroid" "3D Printing/Asteroid 4179 Toutatis" "3D Models/Parker Solar Probe" "3D Printing/Double Asteroid Redirection Test (DART)"
