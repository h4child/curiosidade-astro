# A câmera do seu celular nasceu na NASA

Vídeo narrado de 35 s, 1080x1920, 30 fps, sobre um assunto só: o sensor CMOS, inventado no JPL, da NASA.
O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Sonda Cassini e câmera antiga (Wide Field Planetary Camera, do Hubble): modelos 3D da NASA, sem direitos autorais
  (github.com/nasa/NASA-3D-Resources). A Cassini representa as naves da época.
- Celular, chip e cápsula: desenhados em 3D para o vídeo, sem marca. O painel de 100 luzes compara o gasto de energia.
- Saturno: mapa do Solar System Scope (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Anéis: faixa de cores da sonda Cassini (PIA07874). Crédito: NASA/JPL/Space Science Institute.
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Invenção no JPL, no começo dos anos 90, com 1% da energia da tecnologia anterior:
  https://www.jpl.nasa.gov/news/news.php?feature=6735
- Sete bilhões de sensores por ano, em celulares, carros e aparelhos médicos:
  https://science.nasa.gov/science-research/science-enabling-technology/technology-highlights/technology-originally-developed-for-space-missions-now-integral-to-everyday-life/
- A NASA conta a história no Spinoff:
  https://spinoff.nasa.gov/Spinoff2017/cg_1.html

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-camera-do-celular-nasceu-na-nasa.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
