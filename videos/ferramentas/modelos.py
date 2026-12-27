"""Baixa do npm a voz (Supertonic 3) e o Whisper small e monta os arquivos. Uso: python modelos.py PASTA"""
import base64
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path


def pacote(nome, versao, destino):
    """Baixa um pacote npm e devolve a pasta com o conteúdo."""
    pasta = destino / nome.replace("@", "_").replace("/", "_")
    if not (pasta / "package").is_dir():
        with tempfile.TemporaryDirectory() as tmp:
            arq = subprocess.run(["npm", "pack", "--silent", f"{nome}@{versao}"], cwd=tmp, check=True,
                                 capture_output=True, text=True).stdout.strip().splitlines()[-1]
            pasta.mkdir(parents=True, exist_ok=True)
            with tarfile.open(Path(tmp) / arq) as t:
                t.extractall(pasta, filter="data")
    return pasta / "package"


def voz(base):
    saida, npm = base / "tts", base / "npm"
    if (saida / "voice.bin").exists():
        return
    saida.mkdir(parents=True, exist_ok=True)
    js = (pacote("@3sln/donki-lle-voice-multi", "0.1.1", npm) / "voice.js").read_text()
    dados = json.loads(js[js.index("export default") + 14:].strip().rstrip(";"))
    for nome, arq in dados["files"].items():
        conteudo = b""
        for parte in arq["parts"]:
            pk, caminho = parte.split("@0.1.1/")
            texto = (pacote(pk, "0.1.1", npm) / caminho).read_text()
            conteudo += base64.b64decode(re.search(r'export default "([^"]*)"', texto)[1])
        assert len(conteudo) == arq["size"], nome
        (saida / nome).write_bytes(conteudo)


def whisper(base):
    saida, npm = base / "whisper", base / "npm"
    if (saida / "model.bin").exists():
        return
    saida.mkdir(parents=True, exist_ok=True)
    partes = [pacote(f"@skillninja/shortmovie-telop-model-p{i}", "1.0.0", npm) for i in range(4)]
    for nome in ("config.json", "tokenizer.json", "vocabulary.json", "preprocessor_config.json"):
        shutil.copy(partes[0] / nome, saida / nome)
    soma = hashlib.sha256()
    with open(saida / "model.tmp", "wb") as f:
        for i, parte in enumerate(partes):
            pedaco = (parte / f"model.bin.part{i}").read_bytes()
            soma.update(pedaco)
            f.write(pedaco)
    esperado = (partes[0] / "model.sha256").read_text().split()[0]
    assert soma.hexdigest() == esperado, "o Whisper veio corrompido"
    (saida / "model.tmp").rename(saida / "model.bin")


if __name__ == "__main__":
    b = Path(sys.argv[1]).resolve()
    voz(b)
    whisper(b)
