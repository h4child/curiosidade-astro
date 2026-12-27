# Os anéis que não são um disco

Vídeo narrado de 32 s, 1080x1920, 30 fps, sobre um assunto só: os anéis de Saturno.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Saturno: mapa do Solar System Scope, feito com imagens da NASA (pacote npm `artastra`). Crédito obrigatório, licença CC BY 4.0: Solar System Scope (INOVE).
- Anéis: faixa de cores da sonda Cassini (PIA07874). Crédito: NASA/JPL/Space Science Institute.
- Pedaços de gelo e a chuva de gelo: simulação. Os pedaços estão muito maiores e mais separados que os de verdade.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- 282 mil km de extensão, cerca de 10 m de espessura e tamanho dos pedaços:
  https://science.nasa.gov/saturn/facts/
- Os anéis caem em Saturno e podem sumir em até 300 milhões de anos:
  https://science.nasa.gov/solar-system/planets/saturn/rings-of-saturn/nasa-research-reveals-saturn-is-losing-its-rings-at-worst-case-scenario-rate/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM os-aneis-que-nao-sao-um-disco.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
