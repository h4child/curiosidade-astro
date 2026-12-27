# Luas com mais água que a Terra

Vídeo narrado de 46 s, 1080x1920, 30 fps, com legendas e cartão final para seguir. O fim se dissolve no começo.

## Imagens

Mapas globais feitos com fotos de sondas, projetados em globos (pacote npm `astraeus-data`, pasta `src/textures`):

- Europa e Ganimedes: USGS Astrogeology Science Center; NASA/JPL, missões Galileo e Voyager (domínio público).
- Encélado: NASA/JPL-Caltech/Space Science Institute/Lunar and Planetary Institute (crédito obrigatório). Cores realçadas.

A luz do Sol é simulada. O mapa de Europa é em tons de cinza e recebeu um leve tom quente.
As estrelas são posições reais do catálogo do pacote npm `d3-celestial`.

## Fatos

- Europa, cerca de duas vezes a água dos mares da Terra: https://science.nasa.gov/jupiter/jupiter-moons/europa/europa-facts
- Ganimedes, maior lua, maior que Mercúrio, oceano estimado em 100 km, 10 vezes mais fundo que o da Terra:
  https://science.nasa.gov/jupiter/jupiter-moons/ganymede/facts
- Encélado, jatos que saem das rachaduras do polo sul: https://science.nasa.gov/solar-system/ocean-worlds
- Europa Clipper chega em 2030: https://science.nasa.gov/mission/europa-clipper/mission-timeline

## Voz

Voz sintética (Supertonic 3, licença OpenRAIL-M), número 5.

## Gerar de novo

1. `python narrar.py PASTA_SUPERTONIC PASTA_WHISPER` cria `narracao.flac` e `tempos.json` a partir de `roteiro.json`.
2. `python gerar.py PASTA_MAPAS stars.8.json saida.mp4`
