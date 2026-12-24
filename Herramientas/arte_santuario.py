"""Dibujos provisionales del Santuario (fase 237, ADR-133): sus tiles, su decorado y los vendedores.
Uso:  python3 Herramientas/arte_santuario.py proyecto.json [--rehacer]      (necesita Pillow; cierra GDevelop antes)
- Pinta solo los PNG que faltan y pone sus animaciones. Con --rehacer los vuelve a pintar todos. Dibujo definitivo: pinta encima del PNG con el mismo nombre y no uses --rehacer despues.
- Tiles (Nivel_Santuario_Tiles.png, 8 x 8 de 32 px, los mismos sitios que los demas temas): 0-3 hierba | 4-5 tarima | 6-7 losas | 8 seto visto desde arriba | 9-11 cara del seto | 12 tronco de arbol en flor | 13 banco | 14 obstaculo invisible (va debajo de un Decorado)
  15 tronco | 16 farol de piedra | 17 farol de poste | 18-19 petalos y hojas | 20-21 flores | 22 hierba alta | 23 helecho | 24 setas | 25 losa suelta | 26 nenufar | 27 piedras | 28 sombra | 29 murete (choca) | 30 escalera | 31 camino | 32 agua | 40-43 borde de hierba (arriba, derecha, abajo, izquierda) y 44-47 en esquina (NE, SE, SO, NO), en Decoraciones encima del camino, las losas o el agua | 56 flores que se mecen
- Decorado nuevo: una funcion mas en DECORADO (nombre: funcion, ancho, alto; el origen es el centro de abajo) y colocarlo en la escena con el tile 14 debajo si tiene que chocar.
- Vendedor nuevo: una funcion mas en GENTE con el Id de DatosGame.Vendedores. Tres animaciones por persona: <Id>_Quieto, <Id>_Trabaja y <Id>_Saluda (las pone lsComercio). Sin dibujo propio sale el robot normal con el Color del vendedor."""
import sys, os, random, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
import nuevo_tema as nt
from nuevo_tema import grano, lisa, k
from arte_mundo import L, rgb
from PIL import Image, ImageDraw, ImageChops
T = 32; HIERBA = (96, 142, 70); TIERRA = (150, 122, 84); LOSA = (150, 150, 146); MADERA = (140, 98, 60); AGUA = (62, 122, 140); SETO = (52, 92, 50)
def vacio(w=T, h=T): return Image.new("RGBA", (w, h), (0, 0, 0, 0))
def granea(im, rnd, n): a = im.getchannel("A"); im = grano(im, rnd, n); im.putalpha(a); return im
# ---------- Tiles ----------
def hierba(rnd, matas=0):
    im = grano(lisa(HIERBA), rnd, 5); d = ImageDraw.Draw(im)
    for _ in range(4 + matas):
        x, y, f = rnd.randint(2, 28), rnd.randint(5, 30), rnd.choice((.84, .9, 1.12, 1.2)); [d.line([x + i * 2, y, x + i * 2 + i - 1, y - 2 - (i == 1)], fill=(*k(HIERBA, f), 255)) for i in range(3)]
    return im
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
    for _ in range(3): x, y = rnd.choice(((16, rnd.randint(0, 31)), (rnd.randint(0, 31), 15))); d.ellipse([x - 1, y - 1, x + 2, y + 1], fill=(*k(HIERBA, .95), 255))
    return grano(im, rnd, 4)
def seto(rnd, cara, flor=0):
    im = lisa(k(SETO, .6)); d = ImageDraw.Draw(im)
    for f, n in ((.75, 34), (.95, 30), (1.2, 22), (1.5, 9)):
        for _ in range(n): x, y = rnd.randint(-1, 31), rnd.randint(-1, 31); r = rnd.randint(1, 3); [d.ellipse([x + a - r, y + b - r, x + a + r, y + b + r], fill=(*k(SETO, f), 255)) for a in (-32, 0, 32) for b in ((-32, 0, 32) if not cara else (0,))]
    if cara:
        q = im.load()
        for y in range(T):
            for x in range(T): q[x, y] = (*k(q[x, y][:3], 1.15 - y * .02), 255)
        d.line([0, 31, 31, 31], fill=(24, 34, 22, 255)); d.line([0, 30, 31, 30], fill=(34, 48, 30, 255))
        for _ in range(flor * 5): x, y = rnd.randint(2, 28), rnd.randint(4, 24); c = rnd.choice(((240, 170, 200), (250, 236, 240), (238, 196, 90))); d.ellipse([x, y, x + 2, y + 2], fill=(*c, 255)); d.point((x + 1, y + 1), fill=(250, 220, 120, 255))
    return grano(im, rnd, 4)
def flores(rnd, colores, n=6):
    im = vacio(); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, c = rnd.randint(4, 27), rnd.randint(6, 26), rnd.choice(colores); d.line([x, y, x, y + 3], fill=(*k(HIERBA, .7), 255))
        for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)): d.point((x + a, y + b), fill=(*c, 255))
        d.point((x, y), fill=(250, 214, 96, 255))
    return im
def bordes(rnd):  # la hierba entra por encima del camino, las losas o el agua: tapa el corte recto del tile. Arriba, derecha, abajo, izquierda y las esquinas NE, SE, SO, NO
    def lado(d):
        for t in range(T):
            h = 3 + round(1.6 * math.sin(t * 2 * math.pi / 32) + 1.2 * math.sin(t * 6 * math.pi / 32)) + (t * 7 % 3 == 0)
            for q in range(max(1, h)): d.point((t, q), fill=(*k(HIERBA, rnd.choice((.92, 1, 1.05)) if q < h - 1 else .74), 255))
    a = vacio(); lado(ImageDraw.Draw(a)); a = granea(a, rnd, 4); e = vacio(); d = ImageDraw.Draw(e); [d.ellipse([31 - r, -r, 31 + r, r], fill=(*k(HIERBA, f), 255)) for r, f in ((9, .74), (8, 1))]; e = granea(e, rnd, 4)
    e.alpha_composite(a); e.alpha_composite(a.rotate(-90)); im = vacio(8 * T)
    for i in range(4): im.paste(a.rotate(-90 * i), (i * T, 0)); im.paste(e.rotate(-90 * i), ((i + 4) * T, 0))
    return im
def suelto(i, rnd):  # 16-31, transparentes
    im = vacio(); d = ImageDraw.Draw(im); e = lambda *q, c, f=1: d.ellipse(q, fill=(*k(c, f), 255)); P = (152, 150, 142)
    if i == 16:  # farol de piedra
        d.ellipse([6, 24, 27, 31], fill=(10, 14, 8, 80)); d.rectangle([10, 25, 22, 29], fill=(*k(P, .7), 255)); d.rectangle([13, 17, 19, 25], fill=(*k(P, .9), 255)); d.rectangle([9, 9, 23, 17], fill=(*k(P, .8), 255)); d.rectangle([12, 10, 20, 16], fill=(255, 214, 120, 255)); d.rectangle([14, 11, 18, 15], fill=(255, 244, 200, 255))
        d.polygon([(5, 9), (27, 9), (20, 3), (12, 3)], fill=(*k(P, 1.05), 255)); d.line([6, 9, 26, 9], fill=(*k(P, .55), 255)); d.rectangle([14, 0, 18, 3], fill=(*k(P, .9), 255))
    elif i == 17:  # farol colgado de un poste
        d.ellipse([9, 26, 25, 31], fill=(10, 14, 8, 80)); d.rectangle([15, 4, 18, 29], fill=(92, 62, 38, 255)); d.line([15, 4, 15, 29], fill=(130, 90, 56, 255)); d.line([9, 5, 24, 5], fill=(92, 62, 38, 255), width=2); d.rectangle([6, 8, 13, 17], fill=(70, 50, 34, 255)); d.rectangle([7, 10, 12, 15], fill=(255, 208, 104, 255)); d.rectangle([9, 11, 10, 14], fill=(255, 246, 206, 255))
    elif i in (18, 19):
        for _ in range(9): x, y = rnd.randint(1, 29), rnd.randint(1, 29); c = rnd.choice(((244, 178, 204), (250, 214, 226)) if i == 18 else ((206, 164, 74), (150, 170, 80))); d.line([x, y, x + 1, y + rnd.randint(0, 1)], fill=(*c, 255))
    elif i == 20: im = flores(rnd, ((250, 248, 244), (244, 236, 250)))
    elif i == 21: im = flores(rnd, ((238, 106, 96), (246, 196, 82), (176, 130, 226)), 7)
    elif i in (22, 23):  # hierba alta y helecho
        for _ in range(16 if i == 22 else 0): x, h = rnd.randint(6, 25), rnd.randint(7, 15); d.line([x, 27, x + rnd.randint(-3, 3), 27 - h], fill=(*k(HIERBA, rnd.choice((.7, .9, 1.15, 1.3))), 255))
        for q in range(9 if i == 23 else 0): g = math.radians(195 + q * 19); [d.ellipse([16 + n * 2 * math.cos(g) - 1, 24 + n * 2 * math.sin(g) + n * n * .12 - 1, 16 + n * 2 * math.cos(g) + 1, 24 + n * 2 * math.sin(g) + n * n * .12 + 1], fill=(*k(SETO, 1 + n * .1), 255)) for n in range(1, 7)]
    elif i == 24:
        for x, y, r in ((10, 18, 4), (18, 22, 3), (15, 13, 2)): d.rectangle([x - 1, y, x + 1, y + r + 2], fill=(232, 222, 200, 255)); d.pieslice([x - r - 1, y - r, x + r + 1, y + r], 180, 360, fill=(190, 72, 60, 255)); d.point([(x - 1, y - 2), (x + 2, y - 1)], fill=(250, 240, 230, 255))
    elif i == 25: e(4, 7, 27, 26, c=LOSA, f=.6); e(4, 5, 27, 23, c=LOSA); d.arc([5, 6, 26, 22], 190, 300, fill=(*k(LOSA, 1.2), 255)); d.line([11, 12, 16, 15, 21, 14], fill=(*k(LOSA, .75), 255))
    elif i == 26:
        for x, y, r in ((9, 12, 7), (22, 21, 6)): d.pieslice([x - r, y - r * .7, x + r, y + r * .7], 30, 340, fill=(86, 150, 78, 255), outline=(50, 98, 54, 255))
        d.ellipse([8, 8, 13, 12], fill=(248, 196, 214, 255)); d.ellipse([9, 9, 11, 10], fill=(255, 240, 220, 255))
    elif i == 27:
        for x, y, r in ((10, 19, 6), (20, 22, 4), (18, 13, 3)): e(x - r, y - r * .6, x + r, y + r * .8, c=P, f=.6); e(x - r, y - r * .8, x + r, y + r * .5, c=P); d.arc([x - r + 1, y - r * .7, x + r - 1, y + r * .4], 190, 300, fill=(*k(P, 1.25), 255))
        d.line([6, 17, 9, 15], fill=(*k(HIERBA, .9), 255), width=2)
    elif i == 28: [d.line([0, y, T, y], fill=(0, 0, 0, 92 - y * 8)) for y in range(11)]
    elif i == 29:  # murete de piedra con musgo
        d.rectangle([0, 6, 31, 31], fill=(*k(P, .5), 255))
        for y, xs in ((14, (0, 11, 22)), (22, (-5, 6, 17, 28))): [d.rounded_rectangle([x, y, x + 9, y + 7], 2, fill=(*k(P, rnd.uniform(.74, .88)), 255)) for x in xs]
        [d.rounded_rectangle([x, 4, x + 14, 13], 3, fill=(*k(P, 1.05), 255), outline=(*k(P, .7), 255)) for x in (0, 16)]; d.line([3, 5, 9, 5, 12, 7], fill=(*k(HIERBA, 1), 255), width=2); d.line([22, 5, 27, 5], fill=(*k(HIERBA, .85), 255), width=2)
    elif i == 30: [(d.rectangle([0, 24 - n * 8, 31, 31 - n * 8], fill=(*k(LOSA, .8 + n * .1), 255)), d.line([0, 31 - n * 8, 31, 31 - n * 8], fill=(*k(LOSA, .45), 255)), d.line([0, 24 - n * 8, 31, 24 - n * 8], fill=(*k(LOSA, 1.15), 255))) for n in range(4)]
    return granea(im, rnd, 3)
def camino(rnd):
    im = grano(lisa(TIERRA), rnd, 6); d = ImageDraw.Draw(im)
    for _ in range(7): x, y = rnd.randint(1, 27), rnd.randint(1, 28); d.ellipse([x, y, x + 2, y + 1], fill=(*k(TIERRA, rnd.choice((.8, 1.18))), 255))
    return im
def mecen(rnd):  # 56: flores que se mecen, 8 cuadros
    im = vacio(8 * T); base = hierba(rnd, 5); m = [(rnd.randint(3, 28), rnd.randint(12, 30), rnd.choice(((250, 246, 240), (246, 196, 82), (244, 150, 180)))) for _ in range(8)]
    for f in range(8):
        q = base.copy(); d = ImageDraw.Draw(q)
        for x, y, c in m: z = round(1.5 * math.sin(2 * math.pi * f / 8 + x * .25)); d.line([x, y, x + z, y - 6], fill=(*k(HIERBA, .68), 255)); d.rectangle([x + z - 1, y - 8, x + z + 1, y - 7], fill=(*c, 255)); d.point((x + z, y - 8), fill=(240, 190, 80, 255))
        im.paste(q, (f * T, 0))
    return im
def atlas():
    rnd = random.Random("Santuario"); at = vacio(8 * T, 8 * T); arbol = nt.natural(15, rnd); flor = arbol.copy(); q = flor.load()
    for y in range(T):
        for x in range(T):
            if q[x, y][3] == 255: q[x, y] = (*k((104, 84, 78), sum(q[x, y][:3]) / 190), 255)  # corteza gris
    t = [hierba(rnd, i * 3) for i in range(4)] + [tarima(rnd, 0), tarima(rnd, 1), losas(rnd, 0), losas(rnd, 1), seto(rnd, 0), seto(rnd, 1), seto(rnd, 1, 1), seto(rnd, 1, 2), flor, nt.mueble(MADERA, 1, rnd), vacio(), arbol]
    t += [suelto(i, rnd) if i < 31 else camino(rnd) for i in range(16, 32)]
    for i, im in enumerate(t): at.paste(im, (i % 8 * T, i // 8 * T))
    at.paste(nt.animados({"Suelo": HIERBA, "Zona2": AGUA, "Agua": 1, "Exterior": 1}, random.Random("agua")).crop((0, 0, 8 * T, T)), (0, 4 * T)); at.paste(bordes(rnd), (0, 5 * T)); at.paste(mecen(rnd), (0, 7 * T)); return at
def copa_flor():
    im = nt.copa(random.Random(3)); q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if q[x, y][3]: v = q[x, y][1] / 130; q[x, y] = (*k((236, 160, 190), .45 + v * .55), q[x, y][3])
    return im
# ---------- Decorado: el origen es el centro de abajo ----------
PIEDRA = "#9a988e"
def arco(l):  # arco de piedra con musgo: al otro lado, los pasillos
    d = l.d; l.sombra(4, 100, 124, 112)
    for i in range(12):
        m = i * 2.7; d.rectangle([28 + m, 34 + m * 1.1, 100 - m, 106 - m * .6], fill=rgb("#d9b860", 1.02 - i * .075))
    for i in range(4): d.rectangle([52 + i, 44 + i * 6, 76 - i, 46 + i * 6], fill=rgb("#fff6cf"))
    d.polygon([(28, 107), (100, 107), (110, 111), (18, 111)], fill=(255, 224, 130, 110))
    for x in (8, 100):
        for n, y in enumerate(range(34, 104, 14)): l.caja(x + (n % 2), y, x + 20 - (n + 1) % 2, y + 13, PIEDRA)
        l.caja(x - 3, 100, x + 23, 110, "#86847a")
    l.caja(2, 20, 126, 34, "#a8a69a"); l.caja(12, 9, 116, 20, PIEDRA); l.caja(52, 3, 76, 24, "#b5b3a6"); d.rectangle([57, 8, 71, 18], fill=rgb("#20303a"), outline=rgb("#14141a")); d.line([60, 13, 63, 10, 66, 15, 69, 12], fill=rgb("#64e8e0"))
    for x, y, n in ((3, 21, 9), (20, 10, 7), (84, 9, 10), (110, 21, 8), (9, 46, 4), (101, 60, 4)):
        for j in range(n): d.ellipse([x + j * 2 - 1, y - 1 + (j % 2), x + j * 2 + 2, y + 2 + (j * 5 % 4)], fill=rgb("#6f9a4c", .8 + j % 3 * .18))
    for x, y0, y1 in ((16, 34, 52), (106, 34, 60), (112, 34, 45)): d.line([x, y0, x - 1, (y0 + y1) // 2, x + 1, y1], fill=rgb("#5c8a44")); [d.ellipse([x - 2, y, x, y + 2], fill=rgb("#7fae58")) for y in range(y0 + 4, y1, 5)]
def altar(l):  # la tele de piedra del Santuario, con velas
    d = l.d; l.sombra(4, 74, 92, 87); l.caja(8, 68, 88, 82, "#86847a"); l.caja(16, 58, 80, 70, PIEDRA); l.caja(28, 46, 68, 60, "#8f8d82")
    d.rounded_rectangle([20, 10, 76, 50], 6, fill=rgb(PIEDRA), outline=rgb("#14141a")); d.rounded_rectangle([26, 15, 70, 45], 4, fill=rgb("#243a40"), outline=rgb("#14141a")); d.rectangle([37, 22, 42, 34], fill=rgb("#7ff0e6")); d.rectangle([54, 22, 59, 34], fill=rgb("#7ff0e6")); [d.line([28, y, 68, y], fill=(20, 40, 46, 90)) for y in range(17, 45, 3)]
    d.line([38, 10, 28, 1], fill=rgb("#6e6c64"), width=2); d.line([58, 10, 68, 1], fill=rgb("#6e6c64"), width=2)
    for x, y, n in ((20, 11, 6), (62, 48, 6), (17, 58, 8), (70, 68, 8), (9, 68, 5)): [d.ellipse([x + j * 2 - 1, y - 1 + j % 2, x + j * 2 + 2, y + 2 + j * 5 % 4], fill=rgb("#6f9a4c", .8 + j % 3 * .18)) for j in range(n)]
    for x, y, h in ((12, 68, 7), (17, 68, 4), (80, 68, 8), (85, 68, 5), (24, 58, 5), (72, 58, 4)): d.rectangle([x - 1, y - h, x + 1, y], fill=rgb("#efe6cc")); l.luz(x, y - h - 2, "#ffc860"); d = l.d; d.line([x, y - h - 3, x, y - h - 1], fill=rgb("#fff4c8"))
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
DECORADO = {"Arco": (arco, 128, 112), "Altar": (altar, 96, 88), "Tablon": (tablon, 64, 68), "Puesto_Armas": (lambda l: puesto(l, "#b8483e", g_armas), 112, 84), "Puesto_Piezas": (lambda l: puesto(l, "#3f78a8", g_mecanico), 112, 84), "Puesto_Chatarra": (lambda l: puesto(l, "#b07a34", g_chatarra), 112, 84)}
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
GENTE = {"Encargado": encargado, "Armero": armero, "Mecanico": mecanico, "Ingeniero": ingeniero, "Chatarrero": chatarrero}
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
    alto = obj("Alto"); r = recurso(p, ruta, "assets/mundo/altos/Arbol_Flor.png", copa_flor, rehacer)
    if not any(a["name"] == "Arbol_Flor" for a in alto["animations"]): a = copy.deepcopy(alto["animations"][0]); a["name"] = "Arbol_Flor"; a["directions"][0]["sprites"][0]["image"] = r; alto["animations"].append(a)
    for n, (f, w, h) in DECORADO.items():
        def pinta(): l = L(w, h); f(l); return l.im
        anima(obj("Decorado"), n, [sprite(recurso(p, ruta, "assets/mundo/santuario/Decorado_%s.png" % n, pinta, rehacer), w / 2, h)])
    for n, f in GENTE.items():
        for a, (c, seg) in ANIMACIONES.items():
            anima(obj("Vendedor"), n + "_" + a, [sprite(recurso(p, ruta, "assets/vendedores/%s_%s%d.png" % (n, a, i), lambda: persona(f, a, i), rehacer), 16, 17.5, ((10, 6), (22, 6), (22, 32), (10, 32))) for i in range(c)], seg)
if __name__ == "__main__":
    ruta = sys.argv[1]; p = cargar(ruta); todo(p, ruta, "--rehacer" in sys.argv); guardar_validado(p, ruta); print("dibujos del Santuario puestos")
