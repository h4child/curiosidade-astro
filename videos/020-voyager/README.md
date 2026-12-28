# A nave mais longe da Terra

Vídeo narrado de 34 s, 1080x1920, 30 fps, sobre um assunto só: a distância da Voyager 1, a um dia-luz da Terra.
O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Voyager 1: modelo 3D da NASA, sem direitos autorais (github.com/nasa/NASA-3D-Resources, "Voyager Probe (B)").
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Lua: mapa de cor do pacote npm `@tracing-the-sky/engine`, que não informa a origem nem a licença da imagem.
- Disco dourado: desenhado em 3D para o vídeo, ampliado e fora da nave. O real tem 30 cm e viaja preso nela.
- Tamanhos e distâncias estão fora de escala, e a nave aparece bem mais iluminada do que é tão longe do Sol.
- O pulso de luz da Terra até a Lua dura 1,28 s no vídeo, o tempo real. Os pulsos até a Voyager são acelerados.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

Conferidos em 28 de dezembro de 2026.

- Um dia-luz da Terra em 18 de novembro de 2026, 25,9 bilhões de km; luz até a Lua em cerca de 1,3 s; disco de cobre
  banhado a ouro com sons e imagens da Terra:
  https://www.nasa.gov/news-release/nasas-voyager-1-makes-history-reaching-one-light-day-from-earth/
- Lançamento em 5 de setembro de 1977; objeto humano mais distante; conteúdo do disco:
  https://science.nasa.gov/mission/voyager/voyager-1/
- Em dezembro de 2026, um pouco além de um dia-luz; o comando leva um dia para ir e a resposta, um dia para voltar:
  https://science.nasa.gov/blogs/voyager/2026/12/22/nasas-voyager-1-returns-science-data-to-earth-again/

A distância muda um pouco ao longo do ano, porque a Terra gira em volta do Sol.

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-nave-mais-longe-da-terra.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
