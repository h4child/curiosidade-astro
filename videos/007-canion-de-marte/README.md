# O cânion que corta um planeta

Vídeo narrado de 28 s, 1080x1920, 30 fps, sobre um assunto só: Valles Marineris, em Marte.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Marte: mapa do Solar System Scope, feito com imagens da NASA (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Relevo: o cânion foi traçado à mão sobre o mapa e está umas 8 vezes mais fundo que na escala certa; o resto foi
  estimado a partir da luz do mapa. Não é uma medida de altitude.
- Luz, sombras e poeira: simulação.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Tamanho, profundidade e comparação com o Grand Canyon:
  https://science.nasa.gov/resource/valles-marineris-the-grand-canyon-of-mars/
- Hipótese da rachadura:
  https://science.nasa.gov/earth/10-things-grand-canyons/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-canion-que-corta-um-planeta.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
