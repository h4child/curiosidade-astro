# A viagem à Lua mais barata que um filme

Vídeo narrado de 31 s, 1080x1920, 30 fps, sobre um assunto só: a missão Chandrayaan-3, da Índia.
O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Lua vista de longe: relevo medido pela sonda LRO, da NASA (pacote npm `artastra`), exagerado, com a cor do pacote npm
  `@tracing-the-sky/engine`, que não diz a origem.
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Nave, carrinho, moedas e bandeiras: desenhados em 3D para o vídeo; a nave é parecida com a Vikram.
- Chão perto da nave: inventado, não é o lugar real do pouso. Cada moeda vale 5 milhões de dólares.
- A nave russa Luna-25 caiu longe dali, e a Vikram ficou na Lua: a subida no fim serve só para fechar o loop.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Pouso em 23 de agosto de 2023, custo, quarto país e queda da nave russa dias antes:
  https://www.reuters.com/world/india/india-counts-down-crucial-moon-landing-2023-08-23/
- 75 milhões de dólares, contra 165 milhões do filme Interestelar:
  https://www.fortuneindia.com/macro/chandrayaan-3-lands-on-the-moon-at-budget-half-of-hollywoods-interstellar-movie/113835
- Primeiro pouso na região do polo sul da Lua:
  https://www.bbc.com/news/world-asia-india-66594520

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-viagem-a-lua-mais-barata-que-um-filme.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
