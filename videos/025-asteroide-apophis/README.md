# 025: Ele vem em 2029: o asteroide Apófis

Feito em 29/12/2026, no padrão de suspense e realismo (ver [COMO-CRIAR.md](../COMO-CRIAR.md), seção 1.1).

## O que é real e o que é 3D

- **Reais:** o mapa da Terra (Blue Marble, NASA), o fundo da Via Láctea e a **forma do asteroide**, que é a do
  Toutatis medida por radar (NASA 3D Resources). As distâncias estão na escala do raio da Terra.
- **Ilustrativos:** a cor e as pedras do asteroide (ainda não há imagem de perto do Apófis), satélites, campos de
  futebol, trajetórias e a cena do céu. Asteroide e satélites muito ampliados. A rota vermelha mostra o risco que se
  temia em 2004, não um cálculo real.

## Fatos (conferidos em 29/12/2026)

- 19/06/2004: descoberta. 27/12/2004: a chance de impacto em 2029 chegou a 2,7% (1 em 37):
  [Wikipedia](https://en.wikipedia.org/wiki/99942_Apophis) e
  [Planetary Society](https://www.planetary.org/articles/will-apophis-hit-earth).
- 25/03/2021: a NASA anuncia que não há risco por pelo menos 100 anos:
  [JPL](https://www.jpl.nasa.gov/news/nasa-analysis-earth-is-safe-from-asteroid-apophis-for-100-plus-years/).
- 13/04/2029, 21:46 UTC (18h46 de Brasília): passagem a cerca de 32.000 km, visível a olho nu no hemisfério
  oriental, cerca de 340 m (450 m no lado mais longo):
  [NASA](https://science.nasa.gov/solar-system/asteroids/apophis-facts) e
  [Wikipedia](https://en.wikipedia.org/wiki/99942_Apophis).

## Créditos

- Forma do asteroide (Toutatis): [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Terra: NASA (Blue Marble).
- Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python motor3d/gerar.py 025-asteroide-apophis $B/npm 025-asteroide-apophis/asteroide-apophis-2029.mp4
```
