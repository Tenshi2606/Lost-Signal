"""Dibujos provisionales del robot elite (EST-80): los del jugador con otra paleta (capa gris oscuro, bufanda roja, pantalla ambar).
Uso (desde la raiz):  python3 Herramientas/arte_elite.py      escribe assets/enemigos/elite/<mismo nombre>.png
Para el dibujo definitivo, pinta encima de esos PNG."""
import colorsys, os
from PIL import Image
FOTOS = [str(n) for n in range(33, 53)] + [a + str(n) for a in ("roll", "sigilo", "sigilo_quieto") for n in range(1, 5)]
def tinta(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); h *= 360
    if s < 0.12: return r, g, b                                   # carcasa y negros: igual
    if 215 < h < 300: h, s, l = 220, 0.12, l * 0.62               # capa
    elif 150 < h <= 215: h, s, l = (38, 1, l) if l > 0.42 and s > 0.35 else (355, 0.62, l * 0.95)  # pantalla / bufanda
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h / 360, l, s))
if __name__ == "__main__":
    os.makedirs("assets/enemigos/elite", exist_ok=True)
    for f in FOTOS:
        im = Image.open("assets/jugador/%s.png" % f).convert("RGBA"); px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a: px[x, y] = tinta(r, g, b) + (a,)
        im.save("assets/enemigos/elite/%s.png" % f)
