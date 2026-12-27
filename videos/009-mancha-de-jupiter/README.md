# Uma tempestade maior que a Terra

Vídeo narrado de 27 s, 1080x1920, 30 fps, sobre um assunto só: a Grande Mancha Vermelha, de Júpiter.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Júpiter: mapa do Solar System Scope, feito com imagens da sonda Cassini (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
  Ele é de anos atrás, então a mancha está mais larga que hoje.
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Giro da tempestade e altura das nuvens: simulação sobre o mapa.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- 16 mil km de largura, 1,3 vez a Terra, observada desde 1830:
  https://www.jpl.nasa.gov/news/nasas-juno-spacecraft-spots-jupiters-great-red-spot/
- Ventos acima de 640 km/h:
  https://science.nasa.gov/missions/hubble/hubble-shows-winds-in-jupiters-great-red-spot-are-speeding-up/
- Já couberam três Terras; hoje, só uma:
  https://esahubble.org/news/heic1410/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM uma-tempestade-maior-que-a-terra.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
