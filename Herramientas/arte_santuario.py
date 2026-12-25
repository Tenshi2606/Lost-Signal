"""Dibujos provisionales del Santuario (fases 237-238, ADR-133): sus tiles, su decorado y los vendedores.
Uso:  python3 Herramientas/arte_santuario.py proyecto.json [--rehacer]      (necesita Pillow; cierra GDevelop antes)
- Pinta solo los PNG que faltan y pone sus animaciones. Con --rehacer los vuelve a pintar todos. Dibujo definitivo: pinta encima del PNG con el mismo nombre y no uses --rehacer despues.
- Tiles (Nivel_Santuario_Tiles.png, 8 x 8 de 32 px): 0-3 suelo del recibidor | 4-5 tarima del taller | 6-7 losas del mercado | 8 muro visto desde arriba | 9-11 cara del muro | 13 banco | 14 obstaculo invisible (va debajo de un Decorado)
  17 lampara | 18 cables | 19 rejilla
- Decorado nuevo: una funcion mas en DECORADO (nombre: funcion, ancho, alto; el origen es el centro de abajo) y colocarlo en la escena con el tile 14 debajo si tiene que chocar.
- Vendedor nuevo: una funcion mas en GENTE con el Id de DatosGame.Vendedores. Tres animaciones por persona: <Id>_Quieto, <Id>_Trabaja y <Id>_Saluda (las pone lsComercio). Sin dibujo propio sale el robot normal con el Color del vendedor."""
import sys, os, random, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
import nuevo_tema as nt
from nuevo_tema import grano, lisa, k
from arte_mundo import L, rgb
from PIL import Image, ImageDraw, ImageChops
T = 32; SUELO = (104, 106, 116); LOSA = (150, 148, 140); MADERA = (140, 98, 60); MURO = (112, 104, 116)
def vacio(w=T, h=T): return Image.new("RGBA", (w, h), (0, 0, 0, 0))
def granea(im, rnd, n): a = im.getchannel("A"); im = grano(im, rnd, n); im.putalpha(a); return im
# ---------- Tiles ----------
def suelo(rnd, i):  # plancha de hormigon del recibidor
    im = grano(lisa(SUELO), rnd, 4); d = ImageDraw.Draw(im)
    d.line([0, 0, 31, 0], fill=(*k(SUELO, 1.14), 255)); d.line([0, 0, 0, 31], fill=(*k(SUELO, 1.14), 255)); d.line([31, 0, 31, 31], fill=(*k(SUELO, .74), 255)); d.line([0, 31, 31, 31], fill=(*k(SUELO, .74), 255))
    if i == 1: [d.ellipse([x, y, x + 2, y + 2], fill=(*k(SUELO, .7), 255)) for x, y in ((3, 3), (26, 3), (3, 26), (26, 26))]
    if i == 2: d.line([5, 22, 12, 17, 15, 19], fill=(*k(SUELO, .78), 255))
    return grano(im, rnd, 3)
def tarima(rnd, i):
    im = grano(lisa(MADERA), rnd, 5); d = ImageDraw.Draw(im)
    for n, y in enumerate(range(0, 32, 8)):
        d.rectangle([0, y, 31, y + 6], fill=(*k(MADERA, (1, 1.07, .95, 1.03)[(n + i) % 4]), 255)); d.line([0, y, 31, y], fill=(*k(MADERA, 1.22), 255)); d.line([0, y + 7, 31, y + 7], fill=(*k(MADERA, .55), 255))
        x = (n * 13 + i * 9) % 32; d.line([x, y, x, y + 6], fill=(*k(MADERA, .62), 255)); d.point([((x + 3) % 32, y + 3), ((x - 3) % 32, y + 3)], fill=(*k(MADERA, .5), 255))
    return grano(im, rnd, 4)
def losas(rnd, i):
    im = grano(lisa(k(LOSA, .62)), rnd, 5); d = ImageDraw.Draw(im)
    for x, y, w, h in (((0, 0, 15, 11), (17, 0, 14, 15), (0, 13, 15, 18), (17, 17, 14, 14)), ((0, 0, 20, 14), (22, 0, 9, 14), (0, 16, 10, 15), (12, 16, 19, 15)))[i]:
        c = k(LOSA, rnd.uniform(.93, 1.08)); d.rounded_rectangle([x, y, x + w - 1, y + h - 1], 2, fill=(*c, 255)); d.line([x + 1, y, x + w - 2, y], fill=(*k(c, 1.16), 255)); d.line([x + 1, y + h - 1, x + w - 2, y + h - 1], fill=(*k(c, .8), 255))
    return grano(im, rnd, 4)
def muro(rnd, cara, adorno=0):  # visto desde arriba (8) y su cara (9-11: lisa, con tuberia, con rejilla)
    im = grano(lisa(MURO), rnd, 4); d = ImageDraw.Draw(im)
    if not cara:
        d.rectangle([0, 0, 31, 31], outline=(*k(MURO, .8), 255)); d.line([2, 2, 29, 2], fill=(*k(MURO, 1.2), 255)); return grano(im, rnd, 3)
    for y in range(T): d.line([0, y, 31, y], fill=(*k(MURO, .86 - y * .008), 255))
    d.line([0, 0, 31, 0], fill=(*k(MURO, 1.35), 255)); d.line([0, 1, 31, 1], fill=(*k(MURO, 1.1), 255)); d.line([15, 2, 15, 27], fill=(*k(MURO, .5), 255))
    d.rectangle([0, 28, 31, 31], fill=(*k(MURO, .34), 255))
    if adorno == 1: d.rectangle([0, 9, 31, 13], fill=(150, 98, 60, 255)); d.line([0, 9, 31, 9], fill=(202, 140, 88, 255)); d.rectangle([7, 8, 10, 14], fill=(96, 70, 52, 255))
    if adorno == 2: d.rectangle([7, 8, 24, 20], fill=(30, 32, 38, 255)); [d.line([9, y, 22, y], fill=(*k(MURO, .9), 255)) for y in (11, 14, 17)]
    return grano(im, rnd, 3)
def suelto(i, rnd):  # 17-19, transparentes
    im = vacio(); d = ImageDraw.Draw(im)
    if i == 17:  # lampara de pie
        d.ellipse([9, 26, 25, 31], fill=(0, 0, 0, 90)); d.rectangle([15, 9, 17, 29], fill=(70, 72, 80, 255)); d.line([15, 9, 15, 29], fill=(120, 122, 130, 255)); d.rectangle([10, 27, 22, 29], fill=(58, 60, 68, 255))
        d.polygon([(8, 11), (24, 11), (20, 3), (12, 3)], fill=(196, 132, 62, 255)); d.rectangle([11, 11, 21, 12], fill=(255, 240, 190, 255))
    elif i == 18:  # cables por el suelo
        for c, dy in (((40, 40, 46), 0), ((150, 70, 60), 5)): d.line([(0, 14 + dy), (9, 17 + dy), (19, 12 + dy), (31, 15 + dy)], fill=(*c, 255), width=2)
    else:  # 19: rejilla
        d.rectangle([5, 8, 26, 23], fill=(34, 36, 42, 255), outline=(130, 132, 140, 255)); [d.line([x, 10, x, 21], fill=(96, 98, 106, 255)) for x in range(9, 25, 4)]
    return granea(im, rnd, 3)
def atlas():
    rnd = random.Random("Santuario"); at = vacio(8 * T, 8 * T)
    t = [suelo(rnd, i) for i in (0, 0, 1, 2)] + [tarima(rnd, 0), tarima(rnd, 1), losas(rnd, 0), losas(rnd, 1), muro(rnd, 0), muro(rnd, 1), muro(rnd, 1, 1), muro(rnd, 1, 2), vacio(), nt.mueble(MADERA, 1, rnd), vacio(), vacio(), vacio()]
    t += [suelto(i, rnd) for i in (17, 18, 19)]
    for i, im in enumerate(t): at.paste(im, (i % 8 * T, i // 8 * T))
    return at
# ---------- Decorado: el origen es el centro de abajo ----------
def puesto(l, tela, cosas):  # toldo a rayas, mostrador y genero
    d = l.d; l.sombra(2, 70, 110, 83); [l.caja(x, 18, x + 4, 76, "#6b4a34") for x in (6, 102)]; d.rectangle([11, 30, 101, 60], fill=rgb("#3a2a22"))
    d.line([12, 44, 100, 44], fill=rgb("#8a6246"), width=2); cosas(l); d = l.d
    l.caja(4, 58, 108, 64, "#a5763f"); l.caja(6, 64, 106, 78, "#8a5e38"); [d.line([x, 66, x, 76], fill=rgb("#6b4a34")) for x in range(16, 104, 11)]
    for i in range(9): x = 2 + i * 12; c = tela if i % 2 == 0 else "#efe6d2"; d.polygon([(x + 3, 4), (x + 15 if i < 8 else x + 9, 4), (x + 12, 26), (x, 26)], fill=rgb(c)); d.pieslice([x, 20, x + 12, 33], 0, 180, fill=rgb(c, .86))
    d.line([5, 4, 107, 4], fill=rgb(tela, 1.4)); d.line([2, 26, 110, 26], fill=rgb("#14141a", 1.6))
def g_armas(l):
    for x in (18, 44, 70): l.d.line([x, 40, x + 18, 37], fill=rgb("#aab2bd"), width=2); l.d.rectangle([x, 39, x + 5, 42], fill=rgb("#8a5a3a"))
    for i in range(7): l.caja(16 + i * 12, 50, 21 + i * 12, 58, "#d8b04a")
def g_mecanico(l):
    for i, c in enumerate(("#4f9ad8", "#d5dde6", "#4f9ad8", "#c98a3c", "#d5dde6")): l.caja(15 + i * 17, 35, 27 + i * 17, 43, c)
    for x in (20, 56, 84): l.d.ellipse([x, 48, x + 10, 58], outline=rgb("#aab2bd"), width=3)
    l.caja(36, 48, 50, 58, "#e8eef2"); l.d.rectangle([42, 50, 44, 56], fill=rgb("#d84848")); l.d.rectangle([40, 52, 46, 54], fill=rgb("#d84848"))
def g_chatarra(l):
    rnd = random.Random(5)
    for i in range(16): x, y = rnd.randint(14, 90), rnd.choice((36, 49)); l.caja(x, y + rnd.randint(0, 3), x + rnd.randint(5, 9), y + 8, rnd.choice(("#8a8f96", "#a8623a", "#6d7a86", "#b08a4a", "#5a5f6b")))
def tablon(l):  # tablon de encargos
    d = l.d; l.sombra(6, 58, 58, 67); [l.caja(x, 8, x + 4, 63, "#6b4a34") for x in (8, 52)]; l.caja(4, 12, 60, 46, "#8a6246"); d.polygon([(0, 13), (32, 1), (64, 13), (60, 16), (32, 6), (4, 16)], fill=rgb("#a8503c"), outline=rgb("#14141a"))
    for x, y, w, h, c in ((9, 19, 12, 14, "#efe6cc"), (24, 17, 14, 11, "#f4eedc"), (42, 20, 13, 16, "#e8d8a8"), (12, 35, 16, 8, "#e6e0cc"), (31, 31, 9, 12, "#efe6cc")): d.rectangle([x, y, x + w, y + h], fill=rgb(c)); [d.line([x + 2, q, x + w - 2, q], fill=rgb("#8a8478")) for q in range(y + 4, y + h - 1, 3)]; d.point((x + w // 2, y + 1), fill=rgb("#d84848"))
DECORADO = {"Tablon": (tablon, 64, 68), "Puesto_Armas": (lambda l: puesto(l, "#b8483e", g_armas), 112, 84), "Puesto_Piezas": (lambda l: puesto(l, "#3f78a8", g_mecanico), 112, 84), "Puesto_Chatarra": (lambda l: puesto(l, "#b07a34", g_chatarra), 112, 84)}
# ---------- Vendedores: 32 x 32, miran a la derecha. a = "Quieto" | "Trabaja" | "Saluda"; f = cuadro; b = cuanto baja el cuerpo al respirar ----------
def mano(d, x0, y0, x1, y1, c): d.line([x0, y0, x1, y1], fill=rgb(c), width=3); d.rectangle([x1 - 1, y1 - 1, x1 + 1, y1 + 1], fill=rgb(c, 1.35))
def saluda(f): return ((26, 10), (28, 8), (28, 6), (28, 8))[f]
def ojos(d, x, y, c, a, f, sep=5):  # parpadea al final de Quieto y sonrie al saludar
    for q in (x, x + sep):
        if a == "Quieto" and f == 5: d.line([q, y + 2, q + 1, y + 2], fill=rgb(c))
        elif a == "Saluda": d.point([(q - 1, y + 2), (q, y + 1), (q + 1, y + 2)], fill=rgb(c))
        else: d.rectangle([q, y, q + 1, y + 3], fill=rgb(c))
def encargado(d, a, f, b):  # tele ambar, gorra, capa mostaza y tablilla
    d.rectangle([12, 27, 14, 30], fill=rgb("#4a4038")); d.rectangle([18, 27, 20, 30], fill=rgb("#4a4038")); d.polygon([(10, 15 + b), (22, 15 + b), (24, 27), (8, 27)], fill=rgb("#b98a2e")); d.polygon([(10, 15 + b), (14, 15 + b), (12, 27), (8, 27)], fill=rgb("#8f6a22")); d.line([17, 17 + b, 17, 26], fill=rgb("#e0b85a"))
    d.rectangle([9, 13 + b, 23, 16 + b], fill=rgb("#e8dcc0")); d.rounded_rectangle([8, 3 + b, 24, 13 + b], 2, fill=rgb("#4a4640")); d.rectangle([11, 5 + b, 22, 11 + b], fill=rgb("#5a3a10")); ojos(d, 14, 6 + b, "#ffc24a", a, f)
    d.rectangle([8, 1 + b, 24, 3 + b], fill=rgb("#7a2e2a")); d.line([22, 4 + b, 27, 4 + b], fill=rgb("#5c201e"))
    x, y = saluda(f) if a == "Saluda" else (24, 21 + (f % 2 if a == "Trabaja" else 0)); d.rectangle([14, 18 + b, 21, 26 + b], fill=rgb("#6b4a34")); d.rectangle([15, 19 + b, 20, 25 + b], fill=rgb("#f0ead8"))
    n = (f + 1) // 2 + 1 if a == "Trabaja" else 3; [d.line([16, 20 + b + i * 2, 19, 20 + b + i * 2], fill=rgb("#8a8478")) for i in range(min(3, n))]; mano(d, 22, 17 + b, x, y, "#b98a2e")
    if a == "Trabaja": d.line([x - 1, y, x - 4, y - 1 + f % 3], fill=rgb("#3a6ab8"))
def armero(d, a, f, b):  # careta de soldar, hombreras, mandil y canana
    d.rectangle([10, 27, 14, 30], fill=rgb("#33363e")); d.rectangle([18, 27, 22, 30], fill=rgb("#33363e")); d.rectangle([9, 15 + b, 23, 27], fill=rgb("#7a2f2c")); d.polygon([(12, 18 + b), (20, 18 + b), (22, 28), (10, 28)], fill=rgb("#5a4030"))
    d.ellipse([5, 13 + b, 12, 20 + b], fill=rgb("#8e959f")); d.ellipse([20, 13 + b, 27, 20 + b], fill=rgb("#8e959f")); [d.point([(9 + i * 2, 16 + b + i), (10 + i * 2, 16 + b + i)], fill=rgb("#f0c850")) for i in range(7)]
    d.rounded_rectangle([9, 2 + b, 23, 14 + b], 4, fill=rgb("#4d535e")); d.line([12, 3 + b, 20, 3 + b], fill=rgb("#8b94a2")); d.rectangle([12, 7 + b, 23, 10 + b], fill=rgb("#1a0c0c")); (d.line([14, 9 + b, 21, 9 + b], fill=rgb("#8a2a20")) if a == "Quieto" and f == 5 else d.rectangle([14, 8 + b, 21, 9 + b], fill=rgb("#ff5a3c")))
    if a == "Trabaja":  # martillea una pieza
        x, y = ((25, 9), (27, 13), (27, 19), (27, 19), (27, 14), (25, 10))[f]; d.rectangle([20, 23, 30, 25], fill=rgb("#aab2bd")); d.rectangle([23, 25, 27, 30], fill=rgb("#33363e")); mano(d, 22, 17 + b, x, y, "#7a2f2c"); d.rectangle([x - 1, y - 3, x + 4, y], fill=rgb("#c3cad4"))
        if f in (2, 3): d.point([(29, 18), (31, 20), (30, 16), (22, 20), (21, 17)][:5 if f == 2 else 3], fill=rgb("#ffe27a"))
    else: x, y = saluda(f) if a == "Saluda" else (25, 23 + b); mano(d, 23, 17 + b, x, y, "#7a2f2c")
def mecanico(d, a, f, b):  # cabeza redonda de una sola lente, mono azul con cruz y llave inglesa
    d.rectangle([12, 26, 14, 30], fill=rgb("#26384e")); d.rectangle([18, 26, 20, 30], fill=rgb("#26384e")); d.rounded_rectangle([9, 14 + b, 23, 27], 3, fill=rgb("#3a6fa6")); d.rectangle([12, 14 + b, 13, 19 + b], fill=rgb("#26507a")); d.rectangle([19, 14 + b, 20, 19 + b], fill=rgb("#26507a")); d.rectangle([13, 19 + b, 19, 25], fill=rgb("#e8eef2")); d.line([16, 20 + b, 16, 24], fill=rgb("#d84848")); d.line([14, 22, 18, 22], fill=rgb("#d84848"))
    d.ellipse([9, 1 + b, 24, 15 + b], fill=rgb("#c2ccd6")); d.arc([10, 2 + b, 23, 14 + b], 200, 300, fill=rgb("#f2f6fa")); d.ellipse([14, 4 + b, 24, 13 + b], fill=rgb("#2a3038"))
    d.line([16, 9 + b, 22, 9 + b], fill=rgb("#4fd0f0")) if a == "Quieto" and f == 5 else (d.ellipse([16, 5 + b, 22, 11 + b], fill=rgb("#4fd0f0")), d.rectangle([20, 6 + b, 21, 7 + b], fill=rgb("#ffffff"))); d.rectangle([15, 0 + b, 17, 1 + b], fill=rgb("#d84848"))
    if a == "Trabaja":  # gira la llave
        g = (-1.2, -.8, -.4, 0, -.4, -.8)[f]; x, y = 25, 20 + b; mano(d, 22, 17 + b, x, y, "#3a6fa6"); p, q = x + 6 * math.cos(g), y + 6 * math.sin(g); d.line([x, y, p, q], fill=rgb("#aab2bd"), width=2); d.ellipse([p - 2, q - 2, p + 2, q + 2], outline=rgb("#dfe5ec"))
        if f == 3: d.point([(30, 24), (28, 25), (31, 17)], fill=rgb("#ffe27a"))
    else: x, y = saluda(f) if a == "Saluda" else (24, 23 + b); mano(d, 22, 17 + b, x, y, "#3a6fa6")
def ingeniero(d, a, f, b):  # bata, gafas redondas, dos antenas y una tableta de luz
    d.rectangle([13, 27, 14, 30], fill=rgb("#3a4a40")); d.rectangle([18, 27, 19, 30], fill=rgb("#3a4a40")); d.polygon([(11, 14 + b), (21, 14 + b), (23, 28), (9, 28)], fill=rgb("#e4ebe6")); d.polygon([(11, 14 + b), (14, 14 + b), (13, 28), (9, 28)], fill=rgb("#b4c0b8")); d.line([16, 15 + b, 16, 22 + b], fill=rgb("#3f9a5c"), width=2); d.rectangle([19, 20 + b, 21, 22 + b], fill=rgb("#c2ccc6"))
    d.rounded_rectangle([9, 4 + b, 23, 14 + b], 3, fill=rgb("#eef4f0")); d.rectangle([11, 6 + b, 22, 12 + b], fill=rgb("#1c3a2a")); [d.line([x, 4 + b, x + s, 0 + b], fill=rgb("#8a968e")) for x, s in ((12, -2), (20, 2))]; d.point([(10, 0 + b), (22, 0 + b)], fill=rgb("#7dffb0"))
    for x in (12, 18): d.ellipse([x - 1, 6 + b, x + 4, 11 + b], outline=rgb("#dfe9e2")); (d.line([x + 1, 9 + b, x + 2, 9 + b], fill=rgb("#7dffb0")) if (a == "Quieto" and f == 5) or a == "Saluda" else d.rectangle([x + 1, 8 + b, x + 2, 9 + b], fill=rgb("#7dffb0")))
    if a == "Saluda": mano(d, 21, 16 + b, *saluda(f), "#e4ebe6")
    else:
        y = 18 + b; d.polygon([(22, y), (30, y - 2), (30, y + 6), (22, y + 7)], fill=rgb("#2a7a68"), outline=rgb("#7dffd8")); [d.line([24, y + 1 + i * 2, 25 + ((f * 3 + i * 2) % 4 if a == "Trabaja" else 3), y + 1 + i * 2], fill=rgb("#e8fff6")) for i in range(3)]; mano(d, 20, 18 + b, 23 + (f % 2 if a == "Trabaja" else 0), y + 5, "#e4ebe6")
def chatarrero(d, a, f, b):  # capucha, un ojo naranja y una mochila enorme de cachivaches
    b += 1; d.rounded_rectangle([1, 8 + b, 13, 25 + b], 3, fill=rgb("#6b4a34")); d.line([2, 15 + b, 12, 15 + b], fill=rgb("#4a3224")); d.rectangle([3, 4 + b, 6, 9 + b], fill=rgb("#8a8f96")); d.ellipse([7, 4 + b, 12, 9 + b], outline=rgb("#c98a3c"), width=2); d.line([2, 8 + b, 1, 2 + b], fill=rgb("#aab2bd"))
    d.rectangle([12, 27, 14, 30], fill=rgb("#3a302a")); d.rectangle([18, 27, 20, 30], fill=rgb("#3a302a")); d.polygon([(11, 15 + b), (21, 15 + b), (24, 28), (9, 28)], fill=rgb("#7d6238")); d.polygon([(11, 24), (16, 22), (15, 28), (9, 28)], fill=rgb("#5e4828")); d.rectangle([17, 21 + b, 20, 24 + b], fill=rgb("#a08048"))
    d.polygon([(10, 16 + b), (11, 6 + b), (16, 3 + b), (22, 5 + b), (24, 11 + b), (22, 16 + b)], fill=rgb("#8f7444")); d.rounded_rectangle([14, 7 + b, 24, 14 + b], 3, fill=rgb("#1e1812"))
    d.line([18, 11 + b, 21, 11 + b], fill=rgb("#ff9a3c")) if (a == "Quieto" and f == 5) else (d.ellipse([18, 8 + b, 22, 12 + b], fill=rgb("#ff9a3c")), d.point((21, 9 + b), fill=rgb("#fff0c8")))
    if a == "Trabaja":  # lanza una tuerca y la recoge
        h = (0, 5, 9, 10, 8, 4)[f]; mano(d, 21, 18 + b, 26, 20 + b - (f in (0, 1)), "#7d6238"); d.rectangle([25, 16 + b - h, 28, 19 + b - h], fill=rgb("#dfe5ec")); d.point([(26, 17 + b - h), (27, 18 + b - h)], fill=rgb("#4a505c"))
    else: x, y = saluda(f) if a == "Saluda" else (24, 24); mano(d, 21, 18 + b, x, y, "#7d6238")
def ambulante(d, a, f, b):  # sombrero ancho, poncho violeta, un ojo largo turquesa y un farol al cinto
    d.rounded_rectangle([3, 12 + b, 12, 26 + b], 2, fill=rgb("#5a4a6e")); d.line([4, 17 + b, 11, 17 + b], fill=rgb("#3c3050")); d.rectangle([4, 9 + b, 11, 12 + b], fill=rgb("#b08a4a"))
    d.rectangle([13, 27, 14, 30], fill=rgb("#33303a")); d.rectangle([18, 27, 19, 30], fill=rgb("#33303a")); d.polygon([(11, 15 + b), (21, 15 + b), (25, 28), (8, 28)], fill=rgb("#7a55a8")); d.polygon([(11, 15 + b), (14, 15 + b), (12, 28), (8, 28)], fill=rgb("#5a3d80")); d.line([10, 24, 24, 24], fill=rgb("#e0b85a"))
    d.rounded_rectangle([10, 5 + b, 23, 14 + b], 3, fill=rgb("#cfc7d8")); d.rectangle([13, 8 + b, 22, 11 + b], fill=rgb("#1c1826")); (d.line([15, 10 + b, 21, 10 + b], fill=rgb("#5ce0d0")) if a == "Quieto" and f == 5 else d.rectangle([15, 9 + b, 21, 10 + b], fill=rgb("#5ce0d0")))
    d.ellipse([5, 3 + b, 28, 7 + b], fill=rgb("#4a3a2c")); d.rectangle([11, 0 + b, 21, 4 + b], fill=rgb("#5e4a38")); d.line([11, 4 + b, 21, 4 + b], fill=rgb("#e0b85a"))
    if a == "Trabaja": x, y = 25, (21, 20, 19, 19, 20, 21)[f] + b; mano(d, 22, 18 + b, x, y, "#7a55a8"); d.rectangle([x + 1, y - 4, x + 4, y], fill=rgb("#ffe08a" if f % 2 else "#ffc860"), outline=rgb("#6b5030"))  # balancea el farol
    else: mano(d, 22, 18 + b, *(saluda(f) if a == "Saluda" else (24, 24)), "#7a55a8")
GENTE = {"Encargado": encargado, "Armero": armero, "Mecanico": mecanico, "Ingeniero": ingeniero, "Chatarrero": chatarrero, "Ambulante": ambulante}
ANIMACIONES = {"Quieto": (6, .28), "Trabaja": (6, .14), "Saluda": (4, .16)}  # cuadros, segundos por cuadro
def persona(pinta, a, f):
    im = vacio(); pinta(ImageDraw.Draw(im, "RGBA"), a, f, 1 if a == "Quieto" and f in (2, 3, 4) else 0); m = im.getchannel("A").point(lambda v: 255 if v > 200 else 0)
    borde = m
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)): borde = ImageChops.lighter(borde, ImageChops.offset(m, x, y))
    r = vacio(); ImageDraw.Draw(r).ellipse([7, 27, 25, 31], fill=(0, 0, 0, 70)); r.paste((20, 18, 26, 255), (0, 0), borde); r.alpha_composite(im); return r
# ---------- Alta ----------
def recurso(p, ruta, f, pinta, rehacer):
    real = os.path.join(os.path.dirname(os.path.abspath(ruta)), f); os.makedirs(os.path.dirname(real), exist_ok=True)
    if rehacer or not os.path.exists(real): pinta().save(real)
    return nt.recurso(p, f)
def sprite(rec, x, y, masc=None): return {"hasCustomCollisionMask": bool(masc), "image": rec, "points": [], "originPoint": {"name": "origine", "x": x, "y": y}, "centerPoint": {"automatic": False, "name": "centre", "x": x, "y": y}, "customCollisionMask": [[{"x": a, "y": b} for a, b in masc]] if masc else []}
def anima(o, nombre, sprites, seg=.1):
    o["animations"] = [a for a in o["animations"] if a["name"] != nombre] + [{"name": nombre, "useMultipleDirections": False, "directions": [{"looping": len(sprites) > 1, "timeBetweenFrames": seg, "sprites": sprites}]}]
def todo(p, ruta, rehacer=False):
    recurso(p, ruta, "assets/mundo/Nivel_Santuario_Tiles.png", atlas, rehacer)
    obj = lambda n: next((o for o in p["objects"] + escena(p, "Santuario")["objects"] if o["name"] == n), None)
    for n, (f, w, h) in DECORADO.items():
        def pinta(): l = L(w, h); f(l); return l.im
        anima(obj("Decorado"), n, [sprite(recurso(p, ruta, "assets/mundo/santuario/Decorado_%s.png" % n, pinta, rehacer), w / 2, h)])
    for n, f in GENTE.items():
        for a, (c, seg) in ANIMACIONES.items():
            anima(obj("Vendedor"), n + "_" + a, [sprite(recurso(p, ruta, "assets/vendedores/%s_%s%d.png" % (n, a, i), lambda: persona(f, a, i), rehacer), 16, 17.5, ((10, 6), (22, 6), (22, 32), (10, 32))) for i in range(c)], seg)
if __name__ == "__main__":
    ruta = sys.argv[1]; p = cargar(ruta); todo(p, ruta, "--rehacer" in sys.argv); guardar_validado(p, ruta); print("dibujos del Santuario puestos")
