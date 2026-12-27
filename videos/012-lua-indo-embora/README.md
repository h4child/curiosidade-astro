# A Lua está indo embora

Vídeo narrado de 31 s, 1080x1920, 30 fps, sobre um assunto só: o afastamento da Lua.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Lua: mapa de cor de 8K do pacote npm `@tracing-the-sky/engine`, que não diz a origem; parece o mapa da NASA/LRO.
- Relevo grande da Lua: medido pela sonda LRO, da NASA (pacote npm `artastra`), e exagerado.
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Laser e espelho: simulação. A Terra e a Lua estão muito mais perto uma da outra do que na escala certa.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- 3,8 cm por ano, espelhos da Apollo e laser:
  https://www.jpl.nasa.gov/news/the-apollo-experiment-that-keeps-on-giving/
- Fim dos eclipses totais em uns 600 milhões de anos:
  https://science.nasa.gov/moon/eclipses/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-lua-esta-indo-embora.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
