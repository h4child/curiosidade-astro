"""Gera as opções de imagem de perfil (1080x1080) com o motor 3D dos vídeos.

Uso: python gerar.py PASTA_NPM [interrogacao saturno buraco-negro]
PASTA_NPM: ver videos/motor3d/baixar.sh. Desenha no dobro do tamanho e reduz, para as bordas ficarem lisas.
"""
import importlib.util
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "videos/motor3d"))
import nucleo  # noqa: E402

LADO = 2160
nucleo.W = nucleo.H = LADO  # antes de importar mundo e de o numba compilar
from mundo import Corpo, Mundo, direcao, girar, orientar, suave, unitario  # noqa: E402

FOCAL = 4000.0
CEU = girar((0, 1, 0), 75)  # tira do centro a emenda do mapa do céu


def saturno(m):
    c = m.mapa("saturno", 4096).astype(np.float32) / 255
    c = np.clip(c.mean(2, keepdims=True) + (c - c.mean(2, keepdims=True)) * 1.6, 0, 1) ** 1.8 * np.array([1.12, 1.0, 0.84])
    sat = Corpo((np.clip(c, 0, 1) * 255).astype(np.uint8), achat=0.902, ambiente=0.006, macio=0.05, borda=0.30)
    sat.anel, sat.faixa = m.aneis_de_saturno()
    sol, eixo = unitario([-0.62, 0.40, 0.75]), np.array([0.0, 1.0, 0.0])
    m.comecar(9.6 * direcao(0, 21), (0, 0, 0), FOCAL * 0.97, 20)
    m.corpo(sat, sol)
    m.via_lactea = 1.6
    m.fundo(CEU, 1.6)
    nucleo.aneis(m.q, sat.centro, 1.0, eixo, sat.anel, sat.faixa, sol, 0.902, m.fino, 0.0, 1.0, m.img, m.prof)
    return m.terminar(0, 1.1, 0.8)


def buraco_negro(m):
    spec = importlib.util.spec_from_file_location("cena", AQUI.parent / "videos/005-buraco-negro/cena.py")
    cena = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cena)
    c = cena.Cena(m)
    c.ceu = (c.ceu * 0.28).astype(np.uint8)  # céu mais escuro, para o disco se destacar em tamanho pequeno
    dist, pos = 27.0, 27.0 * direcao(20, 7)
    m.comecar(pos, (0, 0, 0), 3700, -16)
    bmax = dist / np.sqrt(1 - 1 / dist)
    cena.tabela(dist, bmax, c.tab, c.fim)
    cena.desenhar(m.q, c.tab, c.fim, bmax, c.ceu, c.rc, m.fino, 0.05, 6.0, m.img)
    return m.terminar(0, 1.0, 1.1, 0.75)


def interrogacao(m):
    """Uma interrogação feita com os anéis de Saturno; o ponto é a Terra."""
    r, meia, topo = 0.182 * LADO, 0.062 * LADO, 0.322 * LADO  # raio do gancho, meia largura e altura do centro dele
    m.comecar((0, 0, 10), (0, 0, 0), FOCAL)
    tr, ty = 0.096 * LADO, topo + 2.50 * r  # raio e altura da Terra na tela
    z = 10.0
    raio = tr * z / FOCAL
    terra = Corpo(m.terra(8192), raio=raio, centro=(0, (LADO / 2 - ty) * z / FOCAL, 0), ambiente=0.02, macio=0.06, borda=0.2)
    sol = unitario([-0.55, 0.45, 0.80])
    terra.rot = orientar((0, 0, 1), -52, -8)
    m.corpo(terra, sol)
    m.atmosfera(terra, sol, [0.25, 0.55, 1.0], 0.03, 1.0, 0.4)
    m.fundo(CEU, 1.4)

    # Dois arcos que se encostam sem quina: o gancho e a curva que desce até a vertical. y para cima.
    y, x = np.mgrid[0:LADO, 0:LADO].astype(np.float32)
    x, y = (x - LADO / 2) / r, (topo - y) / r
    a = np.degrees(np.arctan2(y, x))
    volta = (172 - a) % 360  # graus andados desde a ponta esquerda, pelo alto
    um = volta <= 232
    d1 = np.hypot(x, y) - 1
    x2, y2 = x - 1.0, y + np.sqrt(3)
    b = np.degrees(np.arctan2(y2, x2)) % 360
    dois = ~um & (b >= 120) & (b <= 183)
    s = np.where(um, d1, 1 - np.hypot(x2, y2)) / (meia / r)
    anda = np.where(um, volta, 232 + (b - 120))
    dentro = (um | dois) * np.clip((1 - np.abs(s)) * meia / 3, 0, 1)  # borda macia
    tabela, _ = m.aneis_de_saturno()
    faixa = np.diff(tabela, axis=0)
    # Do anel C até a borda do anel A, com a divisão de Cassini no meio.
    faixa = cv2.GaussianBlur(faixa.astype(np.float32).reshape(1, -1, 4), (9, 1), 0)[0]
    p = np.clip((0.14 + 0.86 * (s + 1) / 2) * (len(faixa) - 1), 0, len(faixa) - 1).astype(np.float32)
    amostra = cv2.remap(faixa.reshape(1, -1, 4), p, np.zeros_like(p), cv2.INTER_LINEAR)
    luz = 0.75 + 0.75 * np.clip(np.cos(np.radians(anda - 75)), 0, 1) + 0.25 * suave(anda, 200, 290)
    pontas = suave(anda, 0, 5) * (1 - suave(anda, 288, 293))
    alfa = (amostra[..., 3] * dentro * pontas)[..., None]
    cor = amostra[..., :3] ** 1.7 * np.array([1.30, 0.86, 0.36], np.float32) * luz[..., None]
    m.img[:] = m.img * (1 - alfa) + cor * dentro[..., None] * pontas[..., None]
    brilho = cv2.GaussianBlur(cv2.resize(alfa[..., 0], (LADO // 4, LADO // 4), interpolation=cv2.INTER_AREA), (0, 0), 22)
    brilho = cv2.resize(brilho, (LADO, LADO), interpolation=cv2.INTER_LINEAR)[..., None] * (1 - alfa)
    m.img += (brilho * np.array([0.20, 0.10, 0.02])).astype(np.float32)
    return m.terminar(0, 1.15, 0.15)


OPCOES = {"interrogacao": interrogacao, "saturno": saturno, "buraco-negro": buraco_negro}


def main():
    npm, nomes = sys.argv[1], sys.argv[2:] or list(OPCOES)
    m = Mundo(npm)
    for nome in nomes:
        q = OPCOES[nome](m)
        Image.fromarray(q).resize((1080, 1080), Image.LANCZOS).save(AQUI / f"perfil-{nome}.png")
        print(nome, flush=True)


if __name__ == "__main__":
    main()
