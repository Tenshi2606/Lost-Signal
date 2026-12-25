"""Dibujos provisionales del jugador (EST-83 y 84), hechos con los que ya hay: sigilo (encogido, antenas bajas, pantalla tenue) y tratarse (pantalla verde con una cruz = reparar; ambar con chispas = sellar).
Uso (desde la raiz):  python3 Herramientas/arte_jugador.py      escribe assets/jugador/<nombre><n>.png
Para el dibujo definitivo, pinta encima de esos PNG."""
from PIL import Image
QUIETO, ANDA = range(33, 37), range(37, 41)
COPIA = {"sigilo": ANDA, "sigilo_quieto": QUIETO, "curar": QUIETO, "curar_anda": ANDA, "sellar": QUIETO, "sellar_anda": ANDA}
VERDE, AMBAR = ((24, 92, 58), (150, 255, 170)), ((104, 60, 12), (255, 214, 110))
def pantalla(im):  # caja de lo encendido (cian claro)
    l = [(x, y) for y in range(im.height) for x in range(im.width) if (lambda p: p[3] and p[1] > 200 and p[2] > 200 and p[0] < 200)(im.getpixel((x, y)))]
    return min(x for x, _ in l), min(y for _, y in l), max(x for x, _ in l), max(y for _, y in l)
def sigilo(im, n):
    x0, y0, x1, y1 = pantalla(im); im = im.copy()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            r, g, b, a = im.getpixel((x, y)); im.putpixel((x, y), (r // 2, g // 2, b // 2, a) if g > 120 else (r, g, b, a))
    q = Image.new("RGBA", im.size); corte, baja = y1 + 9, 5                     # quita 5 filas de la capa: la cabeza baja y se adelanta un pixel
    q.paste(im.crop((0, corte + baja, 32, 32)), (0, corte + baja)); arriba = im.crop((0, 3, 31, corte)); q.alpha_composite(arriba, (1, 3 + baja)); return q
def tratar(im, n, color, sella):
    x0, y0, x1, y1 = pantalla(im); im = im.copy(); fondo, luz = color; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cruz = (abs(x - cx) <= 1 and y in (cy, cy + 1)) or x == cx if not sella else (x + y + n) % 4 == 0
            im.putpixel((x, y), (luz if cruz and (sella or n != 3) else fondo) + (255,))
    sale = [(9, 20), (27, 15), (11, 12), (28, 22)] if not sella else [(27, 21), (29, 19), (28, 24), (26, 18)]
    for k in range(3 if sella else 2):                                          # cruces que suben, o chispas junto a la capa
        x, y = sale[(n + k) % 4]; y -= 0 if sella else 2 * n
        for a, b in ([(0, 0)] if sella else [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]):
            if 0 <= x + a < 32 and 0 <= y + b < 32: im.putpixel((x + a, y + b), luz + (255,))
    return im
if __name__ == "__main__":
    for nombre, fotos in COPIA.items():
        for n, f in enumerate(fotos):
            im = Image.open("assets/jugador/%d.png" % f).convert("RGBA")
            (sigilo(im, n) if nombre.startswith("sigilo") else tratar(im, n, AMBAR if nombre.startswith("sellar") else VERDE, nombre.startswith("sellar"))).save("assets/jugador/%s%d.png" % (nombre, n + 1))
