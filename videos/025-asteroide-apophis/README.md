# 025: Ele vem em 2029: o asteroide Apófis

Feito em 29/12/2026 e refeito no mesmo dia com imagens reais da NASA e datas em dia/mês/ano.

## O que é real e o que é 3D

- **Reais:** as imagens de radar do próprio Apófis (08 a 10/03/2021); a sonda OSIRIS-REx tocando o Bennu (20/10/2020); a
  câmera da sonda DART antes de bater no Dimorphos (26/09/2022); a cápsula de amostras no deserto (24/09/2023); o mapa
  da Terra e a Via Láctea.
- **Simulação da NASA:** a passagem de 13/04/2029 (PIA23195).
- **3D ilustrativo:** o asteroide em 3D (tem a forma real do Toutatis, medida por radar; a cor e as pedras são
  inventadas), os satélites, os campos de futebol e as
  trajetórias. A rota vermelha mostra o risco que se temia em 2004, não um cálculo real.
- O Bennu e o Dimorphos são **outros** asteroides, mostrados como missões parecidas.

## Fatos (conferidos em 29/12/2026)

- Descoberto em 19/06/2004: [Astronomy](https://www.astronomy.com/today-in-the-history-of-astronomy/june-19-2004-astroid-apophis-is-discovered/).
- Em 27/12/2004 a chance de impacto em 2029 chegou a 2,7% e caiu no mesmo dia:
  [Wikipédia](https://en.wikipedia.org/wiki/99942_Apophis).
- Radar de 08 a 10/03/2021, sem risco por pelo menos 100 anos:
  [NASA, PIA24168](https://images.nasa.gov/details/PIA24168).
- 25/03/2021: a NASA anuncia que não há risco por 100 anos:
  [JPL](https://www.jpl.nasa.gov/news/nasa-analysis-earth-is-safe-from-asteroid-apophis-for-100-plus-years/).
- Cerca de 340 m, passagem em 13/04/2029 às 21:46 UTC (18h46 de Brasília) a cerca de 32.000 km:
  [NASA](https://science.nasa.gov/solar-system/asteroids/apophis-facts).
- A sonda, rebatizada OSIRIS-APEX, segue para o Apófis:
  [NASA](https://www.nasa.gov/missions/osiris-apex/nasa-asteroid-sampling-mission-renamed-osiris-apex-for-new-journey/).

## Créditos

- Imagens e vídeos: NASA/JPL-Caltech, NASA/Goddard/University of Arizona, NASA/Johns Hopkins APL, NASA/JSC.
  Identificadores em [`ferramentas/reais.py`](../ferramentas/reais.py).
- Forma do asteroide 3D (Toutatis): [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Terra: NASA (Blue Marble). Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python ferramentas/reais.py $B
python motor3d/gerar.py 025-asteroide-apophis $B/npm 025-asteroide-apophis/asteroide-apophis-2029.mp4
```
