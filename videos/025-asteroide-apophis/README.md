# 025: Ele vem em 2029: o asteroide Apófis

Feito em 29/12/2026, no padrão de suspense e realismo (ver [COMO-CRIAR.md](../COMO-CRIAR.md), seção 1.1).

## O que é real e o que é 3D

- **Reais:** o mapa da Terra (Blue Marble, NASA) e o fundo da Via Láctea. As distâncias (32 mil km e a altura dos
  satélites geoestacionários) estão na escala do raio da Terra.
- **Ilustrativos:** o asteroide (ainda não há imagem do Apófis; a forma parte do modelo do Bennu, da NASA, alongada),
  satélites, campos de futebol, trajetórias e a cena do céu. Asteroide e satélites muito ampliados. A rota vermelha
  mostra o risco que se temia em 2004, não um cálculo real.

## Fatos (conferidos em 29/12/2026)

- Cerca de 340 m, passagem em 13/04/2029 a cerca de 32.000 km da superfície, abaixo de muitos satélites
  geossíncronos, visível a olho nu no hemisfério oriental, sem risco por pelo menos 100 anos:
  [NASA](https://science.nasa.gov/solar-system/asteroids/apophis-facts).
- Descoberto em 2004, chegou a ter 2,7% de chance de impacto em 2029:
  [Planetary Society](https://www.planetary.org/articles/will-apophis-hit-earth).

## Créditos

- Forma base do asteroide: [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Terra: NASA (Blue Marble).
- Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python motor3d/gerar.py 025-asteroide-apophis $B/npm 025-asteroide-apophis/asteroide-apophis-2029.mp4
```
