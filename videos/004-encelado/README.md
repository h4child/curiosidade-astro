# A lua que joga água no espaço

Vídeo narrado de 34 s, 1080x1920, 30 fps, sobre um assunto só: Encélado, lua de Saturno.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Superfície de Encélado: mapa da sonda Cassini, com cores realçadas (pacote npm `astraeus-data`).
  Crédito obrigatório: NASA/JPL-Caltech/Space Science Institute/Lunar and Planetary Institute.
- Saturno: mapa do Solar System Scope, feito com imagens da NASA (pacote npm `satviz`). Crédito obrigatório,
  licença CC BY 4.0: Solar System Scope (INOVE).
- Estrelas: posições do catálogo do pacote npm `d3-celestial`.
- Jatos, grãos de gelo, luz e sombras: simulação. Os jatos saem das quatro rachaduras do mapa.
- Relevo: estimado a partir do mapa e exagerado; não é uma medida de altitude.

Os anéis aparecem de lado, como uma linha, porque Encélado gira no plano deles.
O polo sul está virado para cima.

## Fatos

- Jatos, quatro rachaduras de cerca de 135 km, oceano salgado e moléculas orgânicas:
  https://science.nasa.gov/mission/cassini/science/enceladus
- Sal e moléculas orgânicas nos jatos: https://science.nasa.gov/missions/cassini/enceladus-top-10-science-highlights
- Cerca de 500 km de diâmetro e lugar promissor para procurar vida:
  https://science.nasa.gov/missions/webb/webb-maps-surprisingly-large-plume-jetting-from-saturns-moon-enceladus

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `python gerar.py enceladus-4k.jpg 2k_saturn.jpg stars.6.json saida.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
