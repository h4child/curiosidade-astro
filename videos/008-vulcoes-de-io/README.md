# A lua dos 400 vulcões

Vídeo narrado de 30 s, 1080x1920, 30 fps, sobre um assunto só: Io, lua de Júpiter.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Io: mapa das sondas Voyager e Galileo (pacote npm `astraeus-data`). Crédito: USGS; NASA/JPL.
- Júpiter: mapa do Solar System Scope, feito com imagens da NASA (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Erupções, lava e o estica e aperta da lua: simulação; a deformação está muito exagerada.
- Relevo: estimado a partir do mapa e exagerado. Júpiter aparece maior do que se veria dessa distância.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- 400 vulcões e o calor que vem da gravidade de Júpiter:
  https://www.jpl.nasa.gov/news/nasas-juno-mission-uncovers-heart-of-jovian-moons-volcanic-rage/
- Erupções de até 400 km:
  https://www.jpl.nasa.gov/news/scientists-to-io-volcanoes-are-in-the-wrong-spot/
- Chão que sobe e desce até 100 m:
  https://science.nasa.gov/jupiter/jupiter-moons/io/facts/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-lua-dos-400-vulcoes.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
