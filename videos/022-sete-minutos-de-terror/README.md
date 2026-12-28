# 022: 7 minutos de terror

O pouso do robô Perseverance em Marte. Primeiro vídeo no padrão de suspense e realismo (ver
[COMO-CRIAR.md](../COMO-CRIAR.md), seção 1.1).

## O que é real e o que é 3D

- **Reais:** o modelo 3D do Perseverance (NASA), o mapa de Marte e o fundo da Via Láctea.
- **Desenhados:** cápsula, escudo, paraquedas, guindaste, terreno, pedras, fogo, poeira e o desenho do velame. É uma
  reconstituição, não são imagens do pouso.
- **Simplificações:** os sete minutos viram cerca de 25 s; alturas e distâncias foram encurtadas; o jato dos
  foguetes de verdade é quase invisível e aqui foi clareado para aparecer.

## Fatos (conferidos em 28/12/2026)

- Entrada a cerca de 19.500 km/h, escudo a cerca de 1.300 °C, paraquedas de 21,5 m aberto a cerca de 1.500 km/h
  (mais rápido que o som), sinal com 11 min 22 s de atraso, pouso em 18/02/2021:
  [NASA](https://www.nasa.gov/solar-system/nasas-next-mars-rover-is-ready-for-the-most-precise-landing-yet) e
  [JPL, press kit](https://www.jpl.nasa.gov/news/press_kits/mars_2020/landing/mission).

## Créditos

- Perseverance: [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Mapa de Marte: Solar System Scope / INOVE, CC BY 4.0.
- Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python motor3d/gerar.py 022-sete-minutos-de-terror $B/npm 022-sete-minutos-de-terror/sete-minutos-de-terror.mp4
```
