# O dia que dura mais que um ano

Vídeo narrado de 30 s, 1080x1920, 30 fps, sobre um assunto só: a rotação de Vênus.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Nuvens: mapa do Solar System Scope (pacote npm `artastra`), com o contraste aumentado. Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Chão: mapa de radar da sonda Magellan, com cor artificial (pacote npm `astraeus-data`). Crédito: NASA/JPL; USGS.
- Sol: mapa do Solar System Scope, com o mesmo crédito. Ele aparece bem maior do que se veria de lá.
- Relevo: estimado a partir do mapa e exagerado. O giro do planeta foi acelerado.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Dia de 243 dias, ano de 225, 467 °C e Sol que nasce no oeste:
  https://science.nasa.gov/venus/venus-facts/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-dia-que-dura-mais-que-um-ano.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
