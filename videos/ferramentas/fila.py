"""Fila de publicação no Instagram. Só usa a biblioteca padrão.

    python3 videos/ferramentas/fila.py                       mostra o próximo vídeo a publicar (JSON)
    python3 videos/ferramentas/fila.py --registrar 002 LINK  anota que o 002 foi publicado hoje
    python3 videos/ferramentas/fila.py --registrar 002 LINK --vaga 15:00  idem, pela tarefa das 15:00

"vaga" é o horário da tarefa que publicou (15:00 ou 17:30). Post feito a pedido, fora da rotina, não leva vaga.

A ordem é a do número da pasta. O registro fica em videos/publicados.json.
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

VIDEOS = Path(__file__).resolve().parents[1]
REGISTRO = VIDEOS / "publicados.json"
BASE = "https://raw.githubusercontent.com/h4child/curiosidade-astro/main/videos"


def hoje():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()


def pastas():
    return {p.name[:3]: p for p in sorted(VIDEOS.iterdir()) if p.is_dir() and re.match(r"\d{3}-", p.name)}


def dados(numero, pasta):
    """Link do vídeo e legenda; erro se a pasta não estiver completa."""
    videos = list(pasta.glob("*.mp4"))
    if len(videos) != 1:
        raise SystemExit(f"{pasta.name}: esperava um mp4, achei {len(videos)}")
    postar = pasta / "POSTAR.md"
    legenda = re.search(r"```text\n(.*?)\n```", postar.read_text(), re.S) if postar.exists() else None
    if not legenda:
        raise SystemExit(f"{pasta.name}: POSTAR.md sem legenda")
    if len(legenda[1]) > 2200:
        raise SystemExit(f"{pasta.name}: legenda com mais de 2200 caracteres")
    return {"video": numero, "video_url": f"{BASE}/{pasta.name}/{videos[0].name}", "legenda": legenda[1]}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--registrar", nargs=2, metavar=("NNN", "LINK"))
    p.add_argument("--vaga", choices=["15:00", "17:30"])
    a = p.parse_args()
    registro = json.loads(REGISTRO.read_text())
    feitos = {r["video"] for r in registro}
    todos = pastas()

    if a.registrar:
        numero, link = a.registrar
        if numero not in todos:
            raise SystemExit(f"não existe vídeo {numero}")
        if numero in feitos:
            raise SystemExit(f"o vídeo {numero} já está no registro")
        novo = {"video": numero, "data": hoje(), "link": link}
        if a.vaga:
            novo["vaga"] = a.vaga
        registro.append(novo)
        REGISTRO.write_text(json.dumps(registro, ensure_ascii=False, indent=2) + "\n")
        return

    fila = [n for n in todos if n not in feitos]
    print(json.dumps({
        "hoje": hoje(),
        "publicado_hoje": [r for r in registro if r["data"] == hoje()],
        "na_fila": len(fila),
        "proximo": dados(fila[0], todos[fila[0]]) if fila else None,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
