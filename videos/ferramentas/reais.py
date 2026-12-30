"""Baixa e recorta as imagens e filmagens reais da NASA usadas nos vídeos (ficam em PASTA_DE_TRABALHO/reais).

Uso: python reais.py PASTA_DE_TRABALHO [PASTA_COM_ORIGINAIS]
Os trechos são cortados direto do endereço (images-assets.nasa.gov), sem baixar o arquivo inteiro. Precisa de acesso
a images-api.nasa.gov e images-assets.nasa.gov. Os recortes não vão para o repositório.
"""
import json
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

# nome: (identificador na NASA, sufixo do arquivo, início em s, duração em s)
TRECHOS = {
    "ap_radar": ("PIA24168", "~orig.jpg"),
    "ap_distancia": ("PIA23195", "~orig.jpg"),
    "bennu_tag": ("GSFC_20201021_M13745_TAG", "~large.mp4", 21.0, 14.0),
    "dart_impacto": ("20220926-GSFC-DARTs_Impact_with_Asteroid_Dimorphos_REV1a", "~large.mp4", 4486.0, 16.0),
    "amostra": ("jsc2023m000188_OSIRIS-REx_Sample_Return_and_Reveal_B-roll", "~large.mp4", 190.0, 36.0),
    "ing_voo": ("JPL-20210419-TECHf-0001-First Video of NASA’s Ingenuity Mars Helicopter in Flight", "~orig.mp4", 8.0, 32.0),
    "ing_3": ("JPL-20210425-TECHf-0001-Ingenuity Third Flight MastcamZ Video", "~orig.mp4", 6.0, 16.0),
    "ing_recorde": ("JPL-20220527-M2020f-0001-NASAs_Ingenuity_Mars_Helicopter_Captures_Video_of_Record_Flight2",
                    "~orig.mp4", 3.0, 24.0),
    "webb_lancamento": ("Coverage of the launch of the James Webb Space Telescope on an Ariane 5 rocket from the Guiana "
                        "Space Center in Kourou, French Guiana", "~orig.mp4", 4806.0, 14.0),
    "webb_ouro": ("GSFC_20161102_2016-21507_091", "~orig.jpg"),
    "webb_peca": ("GSFC_20171208_Archive_e001917", "~orig.jpg"),
    "ing_chao": ("PIA24541", "~orig.jpg"),
    "ing_bancada": ("PIA23882", "~orig.jpg"),
    "marte_jezero": ("PIA24921", "~orig.jpg"),
    "webb_solto": ("Coverage of the launch of the James Webb Space Telescope on an Ariane 5 rocket from the Guiana "
                   "Space Center in Kourou, French Guiana", "~orig.mp4", 6506.0, 30.0),
    "ing_quebrada": ("PIA26243", "~orig.jpg"),
    "webb_espelho": ("1511201_JWST_L-D_Apvd_Final", "~large.mp4", 492.0, 30.0),
    "m31_uv": ("PIA04921", "~orig.jpg"),
    "pulsar": ("GSFC_20181010_FERMI_m13058_Pulsar4K", "~large.mp4", 2.0, 16.0),
}

# fora do acervo images.nasa.gov: nome: endereço
DIRETOS = {
    "webb_campo": "https://cdn.esawebb.org/archives/images/large/weic2209a.jpg",
    "webb_momz14": "https://assets.science.nasa.gov/content/dam/science/missions/webb/science/2026/01/"
                   "STScI-01K3HEQQQ86HVER8ZEE8QQMCGX.jpg/jcr:content/renditions/Unannotated.jpg",
    "webb_pilares": "https://cdn.esawebb.org/archives/images/large/weic2216b.jpg",
    "m31_hubble": "https://cdn.esahubble.org/archives/images/publicationjpg/heic2501a.jpg",
    "wr124": "https://cdn.esawebb.org/archives/images/large/weic2307a.jpg",
    "caranguejo": "https://cdn.esahubble.org/archives/images/large/heic0515a.jpg",
}

# vídeos fora do acervo images.nasa.gov: nome: (endereço, início em s, duração em s)
VIDEOS = {
    "m31_ceu": ("https://science.nasa.gov/wp-content/uploads/2023/11/"
                "hubble-milkyway-andromeda-merger-stsci-01evskpbrd1h7et775n3z9jx5b-23mb.mp4", 0.0, 13.0),
    "m31_choque": ("https://assets.science.nasa.gov/content/dam/science/cds/svs/a030000/a030900/a030955/"
                   "mw_m31_m33_a-b-1920x1080.webm", 34.0, 22.0),
}


def recortar(url, inicio, dura, destino):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(inicio), "-t", str(dura), "-i", url, "-an",
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", str(destino)], check=True)


def endereco(ident, sufixo):
    u = "https://images-api.nasa.gov/asset/" + urllib.parse.quote(ident)
    itens = json.load(urllib.request.urlopen(u, timeout=60))["collection"]["items"]
    h = next(i["href"] for i in itens if i["href"].endswith(sufixo))
    return urllib.parse.quote(h.replace("http://", "https://"), safe=":/~")


def main():
    pasta = Path(sys.argv[1]) / "reais"
    pasta.mkdir(parents=True, exist_ok=True)
    for nome, (ident, sufixo, *trecho) in TRECHOS.items():
        destino = pasta / f"{nome}.{sufixo.rsplit('.', 1)[1]}"
        if destino.exists():
            continue
        url = endereco(ident, sufixo)
        if trecho:
            recortar(url, *trecho, destino)
        else:
            urllib.request.urlretrieve(url, destino)
        print(nome, destino.stat().st_size)
    for nome, trecho in VIDEOS.items():
        destino = pasta / f"{nome}.mp4"
        if not destino.exists():
            recortar(*trecho, destino)
            print(nome, destino.stat().st_size)
    for nome, url in DIRETOS.items():
        destino = pasta / f"{nome}.jpg"
        if not destino.exists():
            pedido = urllib.request.Request(url, headers={"User-Agent": "video-maker"})
            destino.write_bytes(urllib.request.urlopen(pedido, timeout=300).read())
            print(nome, destino.stat().st_size)


if __name__ == "__main__":
    main()
