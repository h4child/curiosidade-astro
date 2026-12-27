# Imagem de perfil

Três opções para o @curiosidade.astro, em 1080x1080, com o nome do canal escrito. Tudo cabe no círculo do Instagram.

| Opção | Arquivo |
|---|---|
| Interrogação feita com os anéis de Saturno, com a Terra no ponto | [perfil-interrogacao.png](perfil-interrogacao.png) |
| Saturno | [perfil-saturno.png](perfil-saturno.png) |
| Buraco negro | [perfil-buraco-negro.png](perfil-buraco-negro.png) |

Os arquivos `-redonda.png` são as mesmas imagens recortadas em círculo, com os cantos transparentes.

## Créditos

São imagens em 3D feitas com o motor dos vídeos, não fotos.

- Fundo das três: panorama da Via Láctea do ESO. Crédito obrigatório: ESO/S. Brunier (CC BY 4.0).
- Saturno: mapa do Solar System Scope. Crédito obrigatório: Solar System Scope (INOVE) (CC BY 4.0).
- Anéis (interrogação e Saturno): sonda Cassini. Crédito: NASA/JPL/Space Science Institute.
- Terra: Blue Marble, da NASA, com nuvens (pacote npm `three-globe`).
- Buraco negro: simulação do vídeo 005.

## Gerar de novo

1. `bash ../videos/motor3d/baixar.sh PASTA_NPM`
2. `python gerar.py PASTA_NPM` (ou só uma: `python gerar.py PASTA_NPM saturno`)

O nome usa a fonte Inter Display Black (caminho em `FONTE`, no `gerar.py`).
