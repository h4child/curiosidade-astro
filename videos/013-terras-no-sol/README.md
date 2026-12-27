# Quantas Terras cabem no Sol?

Vídeo narrado de 31 s, 1080x1920, 30 fps, sobre um assunto só: o tamanho do Sol.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Sol: mapa do Solar System Scope (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- As Terras estão na escala certa ao lado do Sol. Os arcos de plasma, o brilho e a chuva de Terras são simulação.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- 1,3 milhão de Terras, 109 de largura e 99,8% da massa:
  https://solarsystem.nasa.gov/solar-system/sun/in-depth/
- Medidas do Sol:
  https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM quantas-terras-cabem-no-sol.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
