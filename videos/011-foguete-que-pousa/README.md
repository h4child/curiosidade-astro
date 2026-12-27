# O foguete que volta e pousa em pé

Vídeo narrado de 34 s, 1080x1920, 30 fps, sobre um assunto só: o primeiro estágio do Falcon 9, da SpaceX.
O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Foguete que pousa, balsa e prédio: desenhados em 3D para o vídeo, com medidas parecidas com as do Falcon 9, sem marca.
- Foguete antigo que cai: modelo 3D do Saturn V, da NASA, sem direitos autorais (github.com/nasa/NASA-3D-Resources).
- Mar, céu, nuvens, fogo e fumaça: simulação. O foguete não sobe de novo direto da balsa; ele volta para a base antes.
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`). Aparece menor do que é, perto do foguete.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Primeiro pouso, em 21 de dezembro de 2015:
  https://www.spacex.com/launches/orbcomm2
- Primeiro estágio de 41,2 m; recorde de 37 voos com o mesmo foguete, em dezembro de 2026:
  https://en.wikipedia.org/wiki/Falcon_9
- Lista dos foguetes e dos voos de cada um:
  https://nextlaunch.today/booster-reuse

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-foguete-que-pousa-em-pe.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
