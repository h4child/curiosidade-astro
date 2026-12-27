# A lua de duas cores

Vídeo narrado de 32 s, 1080x1920, 30 fps, sobre um assunto só: Jápeto, lua de Saturno.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Jápeto: mapa da sonda Cassini (pacote npm `astraeus-data`). Crédito obrigatório:
  NASA/JPL-Caltech/Space Science Institute/Lunar and Planetary Institute. O lado escuro foi clareado para se ver o chão.
- Saturno: mapa do Solar System Scope (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Anéis: faixa de cores da sonda Cassini (PIA07874). Crédito: NASA/JPL/Space Science Institute.
- Forma da cordilheira e poeira: simulação. O resto do relevo foi estimado a partir do mapa e exagerado.
- Saturno aparece maior do que se veria de lá.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Descoberta em 1671, dois lados e poeira de Febe:
  https://science.nasa.gov/saturn/moons/iapetus/
- Cordilheira de 1.300 km com até 20 km de altura:
  https://www.jpl.nasa.gov/news/saturns-moon-iapetus-shows-a-bulging-waistline/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-lua-de-duas-cores.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
