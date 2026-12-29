# Motor 3D dos vídeos

Desenha os vídeos 005 em diante, sem GPU. Cada vídeo leva uns 7 a 12 minutos em 4 núcleos.

- `nucleo.py`: contas pesadas (numba): esferas com relevo e sombra, atmosfera, anéis, céu e pontos de luz.
- `mundo.py`: mapas, corpos, câmera e acabamento da imagem.
- `malha.py`: naves e objetos feitos de triângulos, com sombra e reflexo; abre modelos .glb da NASA.
- `mar.py`: mar e céu de fim de tarde.
- `gerar.py`: junta a cena, os textos e o som. A frase de cima fica em y=360 (`TOPO`).
- `sons.py`: efeitos sonoros no momento em que a palavra é falada (campo "sons" do roteiro). Também troca só o som de um
  vídeo pronto. Os efeitos vêm dos pacotes npm `@fastmotion/sfx` e `game-sound-effects`, todos CC0 (sem crédito).
- `musica.py`: trilha de suspense feita por código, ligada pelo campo "musica" do roteiro.
- `cinema.py`: tremor, borrão de movimento, aberração de lente, reflexo do Sol, fumaça e grão de chão.
- `cenas.py`: o que as cenas com cortes repetem (tempos da fala, câmera com tremor, clarões e halos de luz).
- `midia.py`: fotos e filmagens reais numa tela que flutua em 3D, com etiqueta (arquivos de `ferramentas/reais.py`).
- `baixar.sh`: baixa os pacotes npm com as imagens. A origem e o crédito de cada uma estão no README do vídeo.

Cada pasta de vídeo tem `roteiro.json` (textos e fala), `tempos.json` e `narracao.flac` (feitos por
`003-luas-com-oceano/narrar.py`) e `cena.py` (o que aparece e o voo da câmera).

Para ver alguns segundos antes de gerar tudo: `python gerar.py PASTA PASTA_NPM --quadros 0 5 12 --folha teste.png`.

Dependências: `pip install numpy scipy numba opencv-python-headless pillow trimesh DracoPy` e ffmpeg.
