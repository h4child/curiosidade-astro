# O lado da Lua que você nunca vê

Reel de 12 s, 1080x1920, 30 fps, em loop. A Lua dá uma volta completa e mostra o lado oculto.

Imagens: mapa fotográfico global da Lua, 8192x4096, projetado num globo. O arquivo é
`assets/moon_texture.jpg` do pacote npm `@tracing-the-sky/engine`, que não informa a origem nem a
licença da imagem. As estrelas são posições reais do catálogo do pacote npm `d3-celestial`.

A luz do Sol é simulada e fica fixa para mostrar o relevo dos dois lados.

Dados: rotação sincronizada com a órbita; primeira foto do lado oculto pela sonda soviética Luna 3, em 1959.
Referência para consulta: https://svs.gsfc.nasa.gov/4109/ (NASA, "Lunar Far Side: From Luna 3 to LRO").

Gerar de novo: `python gerar.py moon_texture.jpg stars.8.json saida.mp4`
