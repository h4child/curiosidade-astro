"""Trilha de suspense feita por código (sem direitos de ninguém), montada em cima dos tempos da narração.

Camadas: ronco grave, batida de coração que acelera, cordas curtas em ré menor, "braam" nas viradas de cena,
subida antes do clímax, um instante de silêncio e um acorde maior de alívio.
Liga-se no roteiro, na primeira cena: "musica": {"climax": [CENA, PALAVRA]}.
"""
import wave

import numpy as np

SR = 48000


def nota(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def serra(f, t, harmonicos=12, brilho=1.0):
    """Onda dente de serra somada por harmônicos; brilho menor abafa os agudos."""
    s = np.zeros_like(t)
    for k in range(1, harmonicos + 1):
        if f * k > 9000:
            break
        s += np.sin(2 * np.pi * f * k * t) / k * brilho ** (k - 1)
    return s


def compor(tempos, plano, dur):
    """Devolve um vetor (amostras, 2) entre -1 e 1; o que passa do fim volta ao começo, para o loop."""
    n = round(dur * SR)
    faixa = np.zeros((n, 2))
    cena, palavra = plano["climax"]
    alvo = "".join(c for c in palavra.lower() if c.isalnum())
    clim = next(w[1] for w in tempos[cena]["palavras"] if w[0].lower().startswith(alvo))
    r = np.random.default_rng(3)

    def por(x, t0, vol=1.0, pan=0.0):
        i = (np.arange(len(x)) + round(t0 * SR)) % n
        x = x.reshape(len(x), -1) * np.ones((1, 2)) * vol * np.array([1 - max(0, pan), 1 + min(0, pan)])
        np.add.at(faixa, i, x)

    def tempo(d):
        return np.arange(int(d * SR)) / SR

    def env(t, ataque, solta):
        return np.clip(t / max(ataque, 1e-4), 0, 1) * np.clip((t[-1] - t) / max(solta, 1e-4), 0, 1)

    cala = clim - 0.55   # tudo some um pouco antes do clímax
    # Ronco grave, cada vez mais forte.
    t = tempo(cala)
    cresce = 0.45 + 0.55 * (t / cala) ** 1.5
    for lado, det in ((-.6, .997), (.6, 1.003)):
        x = serra(nota(26) * det, t, 10, .65) + .7 * np.sin(2 * np.pi * nota(38) * det * t)
        x *= cresce * env(t, .8, .08) * (.8 + .2 * np.sin(2 * np.pi * .23 * t + lado))
        por(x, 0, .16, lado)
    # Coração: duas batidas graves, do calmo ao disparado.
    q = 0.1
    while q < cala - .2:
        pontos = plano.get("coracao") or [[0, 1.05], [2, .82], [4, .60]]     # [cena, segundos entre batidas]
        passo = np.interp(q, [tempos[c]["inicio"] for c, _ in pontos] + [cala], [p for _, p in pontos] + [.42])
        for atraso, v in ((0, 1.0), (.17, .7)):
            t = tempo(.3)
            f = 46 + 50 * np.exp(-t / .03)
            por(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .085), q + atraso, .55 * v)
        q += passo
    # Cordas curtas (ostinato) da entrada até o clímax.
    padrao = [62, 62, 65, 62, 69, 62, 65, 64]
    q, k, ini = tempos[2]["inicio"], 0, tempos[2]["inicio"]
    while q < cala - .08:
        u = (q - ini) / (cala - ini)
        t = tempo(.13)
        sobe = 0 if u < .5 else (2 if u < .78 else 3)
        x = serra(nota(padrao[k % 8] + sobe), t, 14, .55 + .4 * u) * np.exp(-t / .05) * env(t, .004, .02)
        por(x, q, .10 + .16 * u, .45 if k % 2 else -.45)
        por(x, q + .19, .04 + .06 * u, -.6 if k % 2 else .6)
        q += .15
        k += 1
    # Metais graves ("braam") nas viradas.
    for i in plano.get("viradas", (2, 3, 4)):
        t = tempo(1.7)
        x = sum(serra(nota(m) * d, t, 18, .82) for m in (26, 38, 45) for d in (.994, 1.006))
        x = np.tanh(x * .9) * env(t, .06, .9) * np.exp(-t / 1.1)
        por(x, tempos[i]["inicio"], .26)
    # Subida: ruído e um tom que sobe nos 2,6 s antes do silêncio.
    t = tempo(2.6)
    u = t / t[-1]
    ru = np.convolve(r.standard_normal(len(t)), np.ones(6) / 6, "same")
    x = ru * u ** 3 * .5 + .35 * np.sin(2 * np.pi * np.cumsum(180 * 2 ** (2.6 * u)) / SR) * u ** 2
    por(x * env(t, .1, .02), cala - 2.6, .55)
    # Alívio: acorde de ré maior que abre no clímax e vai até o fim.
    d = dur - clim + .6
    t = tempo(d)
    for m, pan in ((50, 0), (57, -.5), (62, .5), (66, -.3), (69, .3), (74, 0)):
        x = sum(serra(nota(m) * det, t, 8, .5) for det in (.996, 1.0, 1.004))
        por(x * env(t, .5, 1.2), clim, .055, pan)
    t = tempo(2.4)
    f = 36 + 40 * np.exp(-t / .12)
    por(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .7), clim, .8)
    faixa = np.tanh(faixa * 1.1)
    return faixa / np.abs(faixa).max() * .9


def gravar(caminho, tempos, plano, dur):
    x = (compor(tempos, plano, dur) * 32767).astype("<i2")
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x.tobytes())
