# 023: A nave que tocou o Sol

A sonda Parker Solar Probe e a passagem mais próxima do Sol, em 24/12/2024. No padrão de suspense e realismo (ver
[COMO-CRIAR.md](../COMO-CRIAR.md), seção 1.1).

## O que é real e o que é 3D

- **Reais:** o modelo 3D da sonda (NASA), o mapa do Sol e o fundo da Via Láctea.
- **Desenhados:** arcos de plasma, coroa, brilho do escudo, calor, vento solar, jatos de correção e ondas de rádio.
- **Simplificações:** o Sol aparece muito maior e mais perto do que a sonda o veria; o escudo não fica aceso desse
  jeito; os jatos foram clareados (a sonda se ajusta principalmente sozinha, com sensores na borda da sombra).

## Fatos (conferidos em 29/12/2026)

- 24/12/2024: a cerca de 6,1 milhões de km (3,8 milhões de milhas) da superfície, a cerca de 692 mil km/h
  (430.000 mph), recorde de objeto feito por humanos. O sinal de que sobreviveu chegou em 26/12/2024:
  [NASA](https://science.nasa.gov/science-research/heliophysics/nasas-parker-solar-probe-makes-history-with-closest-pass-to-sun/).
- Escudo de 11,4 cm (4,5 polegadas), lado do Sol projetado para cerca de 1.400 °C, instrumentos a cerca de 30 °C,
  correção de posição sem ajuda da Terra (a luz leva 8 minutos):
  [NASA](https://www.nasa.gov/science-research/heliophysics/traveling-to-the-sun-why-wont-parker-solar-probe-melt/).
- A temperatura do escudo na passagem é menor que o limite: a NASA esperava cerca de 980 °C (1.800 °F). Por isso o
  vídeo diz "feito para aguentar".

## Créditos

- Parker Solar Probe: [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Mapa do Sol: Solar System Scope / INOVE, CC BY 4.0.
- Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python motor3d/gerar.py 023-nave-que-tocou-o-sol $B/npm 023-nave-que-tocou-o-sol/a-nave-que-tocou-o-sol.mp4
```
