# O planeta anão com um coração

Vídeo narrado de 30 s, 1080x1920, 30 fps, sobre um assunto só: Plutão e a sua geleira em forma de coração.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Plutão: mapa da sonda New Horizons (pacote npm `astraeus-data`). Crédito obrigatório: NASA/JHUAPL/SwRI.
  O sul do planeta não foi fotografado e aparece preenchido com a cor média.
- Caronte: mesma sonda e mesmo pacote. Crédito: NASA, JHUAPL, SwRI, LPI; USGS.
- Montanhas de gelo e células da geleira: simulação. Relevo: estimado a partir do mapa e exagerado.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Menor que a Lua, -232 °C em média, geleira de 1.000 km e montanhas de gelo de água:
  https://science.nasa.gov/dwarf-planets/pluto/facts/
- Passagem da sonda em 2015:
  https://science.nasa.gov/mission/new-horizons/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-planeta-anao-com-um-coracao.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
