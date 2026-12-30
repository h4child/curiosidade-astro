# Como criar os vídeos do @curiosidade.astro

Guia para uma pessoa ou outra sessão do Claude fazer um vídeo novo do começo ao fim. Os comandos partem da pasta
`videos/`. **Modelo atual: `022-sete-minutos-de-terror`** (padrão novo, seção 1.1). Outros para copiar: `004-encelado`, `011-foguete-que-pousa` (nave e mar) e
`014-india-na-lua` (nave na Lua).

## 1. Regras do canal

- Português do Brasil. Vertical, 1080x1920, 30 fps, de 25 a 40 s (mais longo só a pedido, como o 024; o motor baixa a
  taxa sozinho para o arquivo caber no GitHub).
- **Um assunto só por vídeo**, com **profundidade 3D** (câmera sempre voando).
- O último quadro encontra o primeiro (loop sem emenda).
- Narração, legenda da fala, título no meio da tela na abertura e chamada para seguir no fim.
- A frase de cima fica em y=360 (`TOPO` em `motor3d/gerar.py`). O vídeo 004 usa a altura antiga e **não é alterado**.
- **Sempre que existir imagem ou vídeo real, usar (seção 1.2).** Imagens públicas e em alta resolução. O que for desenho ou simulação é dito no README do vídeo.
- Efeitos sonoros de acordo com a narração e efeitos visuais de espaço.
- Temas variados e de impacto: NASA e sua tecnologia, empresas espaciais, naves, galáxias, planetas, satélites,
  tecnologias do dia a dia que vieram do espaço, países que exploram o espaço.
- Git: commit direto na `main`, sem pull request, com o usuário `h4child`.

### 1.1 Padrão de suspense e realismo (pedido do Rodgger, 28/12/2026)

Vale para todos os vídeos a partir do 022.

- **Suspense no roteiro:** o gancho põe algo em risco ("Ou pousava, ou virava destroços"), cada cena aumenta a tensão e
  a resposta só vem perto do fim.
- **Música:** `"musica": {"climax": [CENA, PALAVRA]}` na primeira cena do roteiro. `motor3d/musica.py` monta coração
  acelerando, cordas, metais graves, subida, um instante de silêncio e o acorde de alívio na palavra do clímax.
- **Sons:** pelo menos um por cena, e várias camadas nos momentos fortes (motor, fogo, vento, explosão, rádio).
- **Câmera dinâmica:** muda de ângulo, distância, lente e inclinação em toda cena; pode cortar entre ângulos, com o
  corte escondido num clarão. O último quadro continua emendando no primeiro. Use `motor3d/cinema.py`: tremor nos
  impactos (`tremor`), borrão de movimento (`rastro`), aberração de lente (`aberracao`) e reflexo do Sol (`reflexo`).
- **Realismo:** poeira e fumaça que tampam o fundo (`fumaca`), grão e neblina no chão (`chao`), fogo e brasa com
  textura, mapas reais na maior resolução. Objetos com o tamanho e as cores dos verdadeiros.

### 1.2 Imagens e filmagens reais (pedido do Rodgger, 29/12/2026)

- **Regra do canal: sempre que existir imagem ou vídeo real, ele entra no vídeo.** Coisa real é melhor. O 3D fica só
  para o que não tem registro. Vale para todos os vídeos novos, inclusive os da rotina diária.
- Para o loop, se a abertura for real, a última cena volta para ela (`volta`, em `midia.py`).
- Mostre as datas dos acontecimentos em dia/mês/ano.
- Procure em `https://images-api.nasa.gov/search?q=...` (NASA), `cdn.esawebb.org` e `cdn.esahubble.org`.
- Anote o arquivo e o trecho em `ferramentas/reais.py`. Os arquivos não vão para o repositório.
- Na cena, use `motor3d/midia.py` (`Midia`, `tela`, `cena_real`). Modelos: 025 e 026. Tela cheia (`"cheia"`) para aberturas e imagens em pé. A etiqueta diz se é imagem real,
  animação ou simulação.

## 2. Preparar o computador (uma vez)

Linux com Python 3.11 ou mais novo, ffmpeg, git, npm e a fonte Inter:

```bash
sudo apt install ffmpeg fonts-inter npm
bash ferramentas/preparar.sh ~/curiosidade-base
B=~/curiosidade-base
```

Isso instala as bibliotecas e baixa as imagens, os sons, a voz e o Whisper. Não usa placa de vídeo.

## 3. Escolher o tema e conferir os fatos

- O próximo número é o maior das pastas mais 1. Veja a lista no [README](../README.md) para não repetir assunto.
- Gancho na primeira frase: algo que surpreende ("Existe um cânion que corta um planeta").
- Cada número da narração precisa de uma fonte confiável (NASA, ESA, ESO, agências, grandes jornais), anotada no
  README do vídeo. Recordes e datas futuras mudam: pesquise de novo no dia e anote a data.

## 4. Roteiro (`NNN-nome/roteiro.json`)

Uma lista de cenas, em geral 7: abertura, cinco de conteúdo e o cartão de seguir. Na primeira, ligue a trilha com
`"musica"` (seção 1.1).

```json
[
  {"topo": "VOCÊ SABIA...?", "titulo": ["OS ANÉIS QUE NÃO", "SÃO UM DISCO"],
   "fala": ["Os anéis de Saturno não são um disco sólido."], "sons": [["sólido", "gelo2", 1.2]]},
  {"topo": "SATURNO", "destaque": ["282 MIL KM", "ANÉIS GIGANTESCOS"],
   "fala": ["De longe, eles parecem uma peça só."]},
  {"topo": "AGORA VOCÊ SABE!", "final": true, "fala": ["Siga o canal para mais curiosidades!"]}
]
```

- `topo`: frase curta de cima. `titulo`: duas linhas grandes (só na abertura). `destaque`: duas linhas com o dado.
- `fala`: frases curtas. Escreva os números por extenso, para a voz falar certo.
- `sons`: `[PALAVRA, SOM, VOLUME, DURAÇÃO]`; o som toca junto da palavra. Volume e duração são opcionais. Os nomes
  dos sons estão em `SONS`, em `motor3d/sons.py`. Batida no título, vento nas trocas de cena, toque no destaque e
  brilho no botão de seguir já entram sozinhos.

## 5. Narração

```bash
python 003-luas-com-oceano/narrar.py $B/tts $B/whisper --pasta NNN-nome
```

Cria `narracao.flac` e `tempos.json`. Compare as linhas `ROTEIRO` e `OUVIDO`. Se um nome sair errado, ponha a grafia
falada em `PRONUNCIA`, no `narrar.py` (a legenda continua com o texto certo), e rode de novo.

## 6. Cena 3D (`NNN-nome/cena.py`)

Copie a cena mais parecida. Ela define:

- `VOO`: lista de `(momento, posição da câmera, para onde olha)`. O momento `2.5` é a metade da cena 2 (a contagem
  começa em 0). O fim volta sozinho ao começo.
- `class Cena`: `__init__(self, mundo)` carrega mapas e objetos; `desenhar(self, mundo, voo, fase, t, n)` devolve o
  quadro. `voo` é a câmera naquele instante, `fase` vai de 0 a 1 no vídeo todo, `t` é o relógio das cenas e `n` o
  número do quadro.

Para o loop fechar, o que se mexe precisa terminar como começou (use `fase` com voltas inteiras).

O que o motor já faz: `nucleo.py` (planetas com relevo, sombra, atmosfera, anéis, céu), `mundo.py` (mapas e câmera),
`malha.py` (naves e objetos, e modelos `.glb` da NASA), `mar.py` (mar e céu).

Deixe o assunto principal livre dos textos: em cima até y≈430, o destaque em y≈1340 e a legenda em y≈1530.

## 7. Testar e gerar

Primeiro só alguns segundos, lado a lado. Ajuste até ficar bom:

```bash
python motor3d/gerar.py NNN-nome $B/npm --quadros 0 4 9 14 --folha /tmp/teste.png
```

Depois o vídeo inteiro (7 a 12 minutos em 4 núcleos):

```bash
python motor3d/gerar.py NNN-nome $B/npm NNN-nome/nome-do-video.mp4
python ferramentas/conferir.py NNN-nome/nome-do-video.mp4 --whisper $B/whisper --folha /tmp/folha.jpg
```

Olhe a folha, assista com som e confira a fala transcrita. Para mudar só os sons, sem desenhar de novo:

```bash
python motor3d/sons.py NNN-nome $B/npm NNN-nome/nome-do-video.mp4 /tmp/novo.mp4
```

## 8. Imagens, sons e créditos

| O que | De onde (pacote npm ou repositório) | Crédito |
|---|---|---|
| Planetas e Sol | `artastra`, `satviz` (mapas do Solar System Scope) | **Obrigatório:** Solar System Scope / INOVE (CC BY 4.0) |
| Luas | `astraeus-data` (USGS, NASA/JPL) | Ver o arquivo NOTICE do pacote; Encélado exige NASA/JPL-Caltech/Space Science Institute/Lunar and Planetary Institute |
| Fundo da Via Láctea | `spacekit.js` (panorama do ESO) | **Obrigatório:** ESO/S. Brunier (CC BY 4.0) |
| Terra | `three-globe` (Blue Marble) | NASA |
| Cor da Lua | `@tracing-the-sky/engine` | O pacote não informa origem nem licença: avisar |
| Anéis de Saturno | `@johnmorrisdotca/wakusei-planets` (Cassini, PIA07874) | NASA/JPL/Space Science Institute |
| Estrelas | `d3-celestial` | — |
| Naves reais | github.com/nasa/NASA-3D-Resources | NASA, sem direitos autorais |
| Sons | `@fastmotion/sfx`, `game-sound-effects` | CC0, sem crédito |
| Voz | Supertonic 3, número 5 (licença OpenRAIL-M) | Avisar que é voz sintética |

Não use logotipos nem marcas; desenhe objetos parecidos. Se precisar de outro modelo da NASA, acrescente a pasta
dele em `motor3d/baixar.sh`.

## 9. Textos da pasta e envio

Cada pasta de vídeo leva:

- `README.md`: assunto, o que é real e o que é 3D, créditos, fatos com links e como gerar de novo.
- `POSTAR.md`: título, legenda pronta com créditos, **até 5 hashtags** (limite do Instagram,
  [central de ajuda](https://help.instagram.com/351460621611097)) e o que conferir antes de postar.

Depois, acrescente o vídeo na tabela do [README](../README.md) e envie:

```bash
git add NNN-nome ../README.md
git -c user.name=h4child -c user.email=EMAIL_DO_H4CHILD commit -m "Adiciona vídeo NNN: Título"
git push origin main
```

O GitHub recusa arquivos de 100 MB ou mais; por isso o motor limita a taxa a 10 Mbit/s.

## 10. Rotina diária

Todos os dias, no horário de Brasília, tarefas agendadas do projeto cuidam do canal:

- **02:00:** cria um vídeo novo, confere e envia para a `main`.
- **15:00 e 17:30:** cada tarefa publica no Instagram o próximo da fila, na ordem dos números (dois por dia).

O que já saiu fica em `publicados.json`. Quem publicar por fora da rotina precisa anotar, para não repetir:

```bash
python3 ferramentas/fila.py                       # mostra o próximo da fila
python3 ferramentas/fila.py --registrar NNN LINK  # anota um vídeo publicado (a rotina acrescenta --vaga)
```

Todo vídeo numerado que está na `main` entra na fila. Só envie vídeo conferido.
