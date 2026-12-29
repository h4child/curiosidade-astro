# 026: O helicóptero que voou em Marte

Feito em 29/12/2026, no padrão de suspense e realismo (ver [COMO-CRIAR.md](../COMO-CRIAR.md), seção 1.1).

## O que é real e o que é 3D

- **Reais:** o modelo do Perseverance (NASA), ao fundo. Medidas do helicóptero próximas
  das reais (rotores de 1,2 m).
- **Desenhados:** o helicóptero, o terreno, o céu, a poeira, as "moléculas de ar", o caminho do voo e o último pouso.
  Os voos reais foram mais baixos e mais curtos do que a cena sugere.

## Fatos (conferidos em 29/12/2026)

- 1,8 kg, ar com menos de 1% da densidade do da Terra, primeiro voo em 19/04/2021, plano de até 5 voos, 72 voos:
  [NASA](https://science.nasa.gov/mission/mars-2020-perseverance/ingenuity-mars-helicopter/).
- As quatro pás quebraram no pouso do voo 72, em 18/01/2024 (a missão foi encerrada em 25/01/2024):
  [JPL](https://www.jpl.nasa.gov/news/nasa-performs-first-aircraft-accident-investigation-on-another-world/).

## Créditos

- Perseverance: [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources).
- Via Láctea: ESO/S. Brunier, CC BY 4.0.
- Sons: `@fastmotion/sfx` e `game-sound-effects`, CC0. Música: feita por código (`motor3d/musica.py`).
- Voz sintética: Supertonic 3.

## Gerar de novo

```bash
python motor3d/gerar.py 026-helicoptero-em-marte $B/npm 026-helicoptero-em-marte/helicoptero-em-marte.mp4
```
