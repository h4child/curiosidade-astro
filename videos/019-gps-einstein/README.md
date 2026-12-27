# O GPS depende de Einstein

Vídeo narrado de 32 s, 1080x1920, 30 fps, sobre um assunto só: os relógios dos satélites do GPS e a relatividade.
O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Celular, satélites, relógios, mapa e sinais: desenhados em 3D para o vídeo, sem marca. O mapa é inventado.
- Os satélites estão mais perto e muito maiores que na escala certa; a diferença entre os relógios e o erro no mapa
  estão exagerados para dar para ver.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Relógios atômicos, 38 microssegundos a mais por dia e necessidade de correção:
  https://www.nist.gov/atomic-clocks/a-powerful-tool-for-science/putting-einstein-test
- Erro de uns 10 km por dia sem correção:
  https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps.html
- Altura de 20.200 km e posição com quatro ou mais satélites:
  https://www.sydney.edu.au/science/news-and-events/news/2023/08/11/dr-karl-super-accurate-clocks.html

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-gps-depende-de-einstein.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
