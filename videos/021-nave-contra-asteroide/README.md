# A NASA bateu num asteroide

Vídeo narrado de 35 s, 1080x1920, 30 fps, sobre um assunto só: a missão DART, que mudou a órbita de Dimorphos, e a
cratera vista pela sonda Hera. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Nave DART: modelo 3D da NASA, sem direitos autorais (github.com/nasa/NASA-3D-Resources, "Double Asteroid
  Redirection Test (DART)"). O modelo vem sem cores; elas foram escolhidas para o vídeo.
- Didymos: usa o formato do asteroide Bennu (1999 RQ36), do mesmo repositório da NASA, que tem um perfil parecido,
  de pião. Não é o formato medido de Didymos.
- Dimorphos, as pedras, a cratera e os destroços: desenhados em 3D. Não são as imagens da Hera.
- Sonda Hera: desenho simplificado, não é o modelo oficial da ESA.
- Os tamanhos e a distância entre os dois asteroides estão em escala. As naves estão muito ampliadas, a Terra aparece
  muito maior do que seria vista de lá (11 milhões de km) e o encurtamento da órbita está exagerado.
- No fim a cratera se desfaz aos poucos, para o vídeo recomeçar.
- Terra: Blue Marble, da NASA (pacote npm `three-globe`).
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

Conferidos em 28 de dezembro de 2026.

- Batida em 26 de setembro de 2022; Dimorphos gira em volta de Didymos:
  https://science.nasa.gov/mission/dart/
- Velocidade de cerca de 22.500 km/h, volta de 11 h 55 min para 11 h 23 min, nenhum risco para a Terra:
  https://www.nasa.gov/news-release/nasa-confirms-dart-mission-impact-changed-asteroids-motion-in-space
- Mudança final de cerca de 33 minutos; velocidade de 6,1 km/s; chegada da Hera em novembro de 2026:
  https://en.wikipedia.org/wiki/Dimorphos
- Cratera do tamanho de um estádio, anunciada pela ESA: https://neo.ssa.esa.int/documents/d/guest/newsletter-december-2026
- Dimorphos com 151 m, Didymos com 730 m, cerca de 1 km entre eles:
  https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/hera-closes-in-on-worldlet-in-motion

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM a-nave-que-bateu-num-asteroide.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
