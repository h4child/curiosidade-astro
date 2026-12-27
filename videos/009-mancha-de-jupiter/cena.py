"""Júpiter e a Grande Mancha Vermelha girando, com a Terra ao lado na escala certa."""
import cv2
import numpy as np
from mundo import Corpo, direcao, girar, prumo, relevo_da_foto, suave, unitario

LON, LAT = -48.6, -19.8          # centro da mancha no mapa
A, B = 11.5, 7.6                 # tamanho da área que gira, em graus
SOL = unitario(direcao(-92, 14))
R_TERRA = 6371 / 71492


def perto(lon, lat, alt, r2=1.0, lon2=LON, lat2=LAT):
    return direcao(LON + lon, LAT + lat) * (1 + alt), direcao(lon2, lat2) * r2


VOO = [
    (0.0, *perto(6, 12, 2.9, 0.12)),
    (1.3, *perto(-16, 5, 1.05, 0.75)),
    (2.2, *perto(-12, -14, 0.55, 1.0, LON + 5.5, LAT + 1)),
    (2.9, *perto(5, -17, 0.48, 1.0, LON + 6.5, LAT + 1)),
    (3.6, *perto(12, -9, 0.29, 0.99, LON - 1, LAT + 0.5)),
    (4.3, *perto(-13, -9, 0.34, 0.99, LON, LAT)),
    (5.4, *perto(-6, 2, 1.0, 0.92, LON + 4, LAT)),
    (6.4, *perto(3, 9, 2.4, 0.3)),
]


class Cena:
    def __init__(self, m):
        cor = m.mapa("jupiter", 8192).astype(np.float32) / 255
        cinza = cor.mean(2, keepdims=True)
        cor = np.clip(np.maximum(cinza + (cor - cinza) * 1.45, 0) ** 1.45 * np.array([1.12, 1.05, 0.98], np.float32), 0, 1)
        cor = np.ascontiguousarray((cor * 255).astype(np.uint8))
        alt = relevo_da_foto(cor, 3.0, 60, 0.16)
        self.jup = Corpo(cor, alt=alt, relevo=0.0042, ambiente=0.006, macio=0.10, borda=0.35, granulado=0.03, achat=1.0)
        self.terra = Corpo(m.terra(), raio=R_TERRA, ambiente=0.004, macio=0.06, borda=0.2)
        # Recorte da mancha em cada nível do mapa; a cada quadro ele é girado e colado de volta.
        self.rec = []
        for cor_n, alt_n in zip(self.jup.cor[:4], self.jup.alt[:4]):
            h, w = cor_n.shape[:2]
            g = w / 360
            x0, x1 = int((LON - A * 1.25 + 180) * g), int((LON + A * 1.25 + 180) * g)
            y0, y1 = int((90 - LAT - B * 1.25) * g), int((90 - LAT + B * 1.25) * g)
            y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
            u, v = (x / g - 180 - LON) / A, (90 - y / g - LAT) / B
            self.rec.append((cor_n, alt_n, slice(y0, y1), slice(x0, x1), cor_n[y0:y1, x0:x1].copy(),
                             alt_n[y0:y1, x0:x1].copy(), u, v, g))

    def redemoinho(self, fase, voltas=5):
        """Gira a mancha no sentido anti-horário, mais rápido na borda. Duas cópias se revezam, para o ciclo fechar."""
        for cor_n, alt_n, sy, sx, c0, a0, u, v, g in self.rec:
            r = np.hypot(u, v)
            vel = suave(r, 0.0, 0.45) * (1 - suave(r, 0.62, 1.0)) * np.radians(150)
            soma_c, soma_a = 0, 0
            for c in range(2):
                p = (fase * voltas + 0.5 * c) % 1
                a = -vel * (p - 0.5)
                co, se = np.cos(a), np.sin(a)
                x = ((u * co - v * se) * A + LON + 180) * g - sx.start - 0.5
                y = (90 - LAT - (u * se + v * co) * B) * g - sy.start - 0.5
                w = 1 - abs(2 * p - 1)
                x, y = x.astype(np.float32), y.astype(np.float32)
                soma_c = soma_c + w * cv2.remap(c0, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
                soma_a = soma_a + w * cv2.remap(a0, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            # Realça o vermelho da mancha.
            m = ((1 - suave(np.hypot(u * 1.25, v * 1.25), 0.55, 1.0)) * 0.85)[..., None]
            verm = soma_c * np.array([1.06, 0.80, 0.62], np.float32)
            cor_n[sy, sx] = np.clip(soma_c * (1 - m) + verm * m, 0, 255).astype(np.uint8)
            alt_n[sy, sx] = soma_a

    def desenhar(self, m, voo, fase, k, n):
        self.redemoinho(fase)
        m.comecar(voo[:3], voo[3:], cima=prumo(voo[:3], 1.0, 0.32))
        # A Terra chega, para ao lado da mancha e vai embora.
        s = suave(k, 1.7, 2.35) - suave(k, 3.0, 3.6) + suave(k, 5.0, 5.5) * (1 - suave(k, 6.0, 6.8))
        lado = direcao(LON + 12.5, LAT + 1.0) * (1 + R_TERRA * 1.05)
        longe = direcao(LON + 75, LAT + 20) * 2.2
        self.terra.centro = longe + (lado - longe) * s
        # O Brasil fica virado para a câmera, com o norte para o alto da tela.
        z = unitario(voo[:3] - self.terra.centro)
        x = unitario(np.cross(m.q[9:12], z))
        self.terra.rot = girar([0, 1, 0], 52 - 40 * np.sin(2 * np.pi * (fase - 0.27))) @ np.stack([x, np.cross(z, x), z])
        m.corpo(self.jup, SOL)
        if s > 0.01:
            m.corpo(self.terra, SOL)
        m.suavizar_bordas()
        if s > 0.01:
            m.atmosfera(self.terra, SOL, [0.25, 0.55, 1.0], 0.015, 0.8, 0.5)
        m.atmosfera(self.jup, SOL, [0.85, 0.75, 0.62], 0.005, 0.22, 0.12)
        m.fundo()
        return m.terminar(n, 1.15)
