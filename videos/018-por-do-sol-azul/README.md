# Em Marte, o pôr do sol é azul

Vídeo narrado de 29 s, 1080x1920, 30 fps, sobre um assunto só: a cor do céu de Marte.
O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é real e o que é 3D

- Jipe: modelo 3D do Perseverance, da NASA, sem direitos autorais (github.com/nasa/NASA-3D-Resources).
- Chão, céu, Sol, poeira e mar: desenhados para o vídeo. Não são fotos de Marte; as cores seguem as imagens da NASA.
- Os grãos de poeira aparecem muito maiores que os de verdade.
- Estrelas: catálogo do pacote npm `d3-celestial`.

## Fatos

- Céu alaranjado de dia, azulado perto do Sol no fim da tarde, por causa da poeira fina, e Sol com cerca de dois
  terços do tamanho visto da Terra:
  https://science.nasa.gov/solar-system/planets/mars/what-does-a-sunrise-sunset-look-like-on-mars

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-por-do-sol-de-marte-e-azul.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
Efeitos sonoros: pacotes npm `@fastmotion/sfx` e `game-sound-effects` (CC0, sem crédito obrigatório).
