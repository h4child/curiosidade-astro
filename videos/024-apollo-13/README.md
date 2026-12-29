# 024: Perdidos a caminho da Lua (Apollo 13)

Vídeo longo (2 min 18 s), pedido pelo Rodgger em 29/12/2026. No padrão de suspense e realismo (ver
[COMO-CRIAR.md](../COMO-CRIAR.md), seção 1.1).

## O que é real e o que é 3D

- **Reais:** os modelos 3D do Saturno V e do módulo lunar (NASA), os mapas da Terra e da Lua e o fundo da Via Láctea.
- **Desenhados:** módulos de comando e de serviço, explosão, vazamento, capacetes, copo, filtros, adaptador, fogo da
  reentrada, paraquedas e mar. É uma reconstituição, não são imagens da missão.
- **Simplificações:** tamanhos e distâncias fora de escala; o caminho em volta da Lua é um esquema; o módulo lunar
  aparece com as pernas abertas; os paraquedas, o copo e o adaptador não copiam os originais.

## Fatos (conferidos em 29/12/2026)

- Lançamento em 11/04/1970 num Saturno V; tanque de oxigênio 2 explode em 13/04, a cerca de 200 mil milhas
  (320 mil km); "Houston, we've had a problem"; módulo lunar feito para 2 pessoas por 2 dias usado por 3 por cerca de
  4; água a um quinto do normal (cerca de 180 ml por dia); 38 °F (3 °C) na cabine; adaptador de sacos plásticos,
  papelão e fita; queima depois de contornar a Lua; pouso no Pacífico em 17/04:
  [NASA](https://www.nasa.gov/history/apollo-13-mission-details/).
- 400.171 km da Terra em 15/04/1970: [History](https://www.history.com/articles/apollo-13).
- Recorde quebrado pela Artemis II em 06/04/2026:
  [Al Jazeera](https://www.aljazeera.com/news/2026/4/6/artemis-ii-breaks-record-for-the-furthest-human-travel-from-earth).
- Painel do módulo de serviço arrancado e silêncio de rádio cerca de 87 s maior que o previsto:
  [Universe Today](https://www.universetoday.com/articles/even-more-things-that-saved-apollo-13-the-nail-biting-re-entry-sequence).

## Créditos

- Saturno V e módulo lunar: [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Mapa da Terra: NASA (Blue Marble, pacote `three-globe`).
- Cor da Lua: pacote `@tracing-the-sky/engine`, que não informa origem nem licença.
- Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python motor3d/gerar.py 024-apollo-13 $B/npm 024-apollo-13/apollo-13-perdidos-a-caminho-da-lua.mp4
```
