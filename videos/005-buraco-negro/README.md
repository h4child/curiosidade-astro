# O monstro no centro da galáxia

Vídeo narrado de 30 s, 1080x1920, 30 fps, sobre um assunto só: Sagitário A*, o buraco negro do centro da Via Láctea.
É um voo contínuo de câmera em 3D, sem cortes. O último quadro encontra o primeiro, então o loop não tem emenda.

## O que é foto e o que é 3D

- Buraco negro, disco de gás e luz entortada: simulação. O caminho da luz é calculado com a gravidade de um buraco negro
  que não gira. Não é a foto de 2022 do Event Horizon Telescope, que o vídeo só cita.
- Fundo: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Estrelas: catálogo do pacote npm `d3-celestial`. A Via Láctea aparece entortada pela gravidade.

## Fatos

- 4 milhões de sóis, 26 mil anos-luz e primeira foto, em 2022, com oito observatórios:
  https://www.eso.org/public/news/eso2208-eht-mw/

## Gerar de novo

1. `python ../003-luas-com-oceano/narrar.py PASTA_SUPERTONIC PASTA_WHISPER --pasta .`
2. `bash ../motor3d/baixar.sh PASTA_NPM`
3. `python ../motor3d/gerar.py . PASTA_NPM o-monstro-no-centro-da-galaxia.mp4`

Voz sintética: Supertonic 3 (licença OpenRAIL-M), número 5.
