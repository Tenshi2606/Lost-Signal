"""Tema nuevo para los niveles (ADR-062, Docs/26): dibuja su imagen provisional y crea DatosGame.Temas.<Nombre>.
Uso:  python3 nuevo_tema.py proyecto.json salida.json Nombre '{"Suelo":[r,g,b],"Muro":[r,g,b],"Zona1":[r,g,b],"Zona2":[r,g,b],"Papel":1}'
Imagen: assets/mundo/Nivel_<Nombre>_Tiles.png = 8 x 4 tiles de 32 px, el mismo orden en todos los temas. Para el arte definitivo se pinta encima con el mismo tamano. No pisa una imagen que ya exista.
  0-3 suelo normal | 4-5 suelo de zona 1 | 6-7 suelo de zona 2
  8 muro visto desde arriba | 9 cara del muro (el que tiene suelo debajo) | 10-11 cara con detalle | 12 columna | 13 murete | 14 bloque | 15 libre (colision)
  16 lampara | 17 lampara vertical | 18 luz de emergencia | 19 luz de salida | 20-27 mancha, grieta, papel, cable, rejilla, flecha, charco, escombro | 28 sombra al pie de un muro | 29-31 libres (decoracion, sin colision)
Necesita Pillow."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw
T, COLS, FILAS = 32, 8, 4
def k(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def grano(im, rnd, n):
    q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            d = rnd.randint(-n, n); q[x, y] = tuple(max(0, min(255, v + d)) for v in q[x, y][:3]) + q[x, y][3:]
    return im
def lisa(c, w=T, h=T): return Image.new("RGBA", (w, h), (*c, 255))
def suelo(c, i, rnd):
    im = grano(lisa(c), rnd, 7); d = ImageDraw.Draw(im)
    if i == 1: d.ellipse([6, 9, 23, 22], fill=(*k(c, .9), 255)); grano(im, rnd, 4)
    if i == 2: d.line([3, 28, 15, 20, 20, 21], fill=(*k(c, .82), 255))
    if i == 3: d.rectangle([20, 5, 25, 8], fill=(*k(c, 1.08), 255)); d.point([(7, 22), (9, 24)], fill=(*k(c, .7), 255))
    if i > 3:  # zonas: baldosa con junta, se distingue de lejos
        d.rectangle([0, 0, T - 1, T - 1], outline=(*k(c, .72), 255)); d.line([1, 1, T - 2, 1], fill=(*k(c, 1.14), 255))
        if i % 2: d.line([4, T - 6, T - 6, 4], fill=(*k(c, .84), 255), width=2)
    return im
def techo(c, rnd): return grano(lisa(k(c, .3)), rnd, 3)
def cara(c, papel, rnd, i=0):  # borde de arriba, pared y zocalo; i 1-2 = con detalle
    im = lisa(c); d = ImageDraw.Draw(im); a = lambda f: (*k(c, f), 255)
    if papel:  # empapelado a rayas con espigas
        for x in range(0, T, 8):
            d.rectangle([x, 0, x + 3, T], fill=a(.94))
            for y in range(9, T - 7, 7): d.line([x + 5, y + 3, x + 6, y, x + 7, y + 3], fill=a(.84))
    else:      # hormigon: juntas y agujeros de encofrado
        d.line([0, 7, 0, T], fill=a(.82))
        for x, y in ((8, 13), (24, 13), (8, 21), (24, 21)): d.rectangle([x - 1, y - 1, x, y], fill=a(.66))
    if i == 1: d.line([20, 8, 18, 14, 21, 19, 19, 25], fill=a(.55)); d.line([18, 14, 13, 17], fill=a(.65))
    if i == 2: d.rectangle([9, 11, 22, 20], fill=a(.42)); [d.line([11, y, 20, y], fill=a(.7)) for y in (13, 15, 17, 19)]
    grano(im, rnd, 4)
    d.rectangle([0, 0, T, 5], fill=a(.3)); d.line([0, 6, T, 6], fill=a(1.2)); d.line([0, 7, T, 7], fill=a(.75))
    d.rectangle([0, T - 5, T, T], fill=a(.45)); d.line([0, T - 6, T, T - 6], fill=a(.68))
    return im
def bulto(c, i, rnd):  # 12 columna, 13 murete, 14 bloque, 15 libre: el suelo se ve alrededor
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a = lambda f: (*k(c, f), 255)
    l, t, r, b, h = ((5, 1, 26, 30, 11), (0, 6, 31, 28, 9), (2, 3, 29, 30, 14), (1, 1, 30, 30, 15))[i]
    d.rectangle([l, t, r, b], fill=a((.9, .8, .62, .5)[i])); d.rectangle([l, t, r, t + h], fill=a((.36, .5, .8, .6)[i])); d.line([l, t + h + 1, r, t + h + 1], fill=a(1.1)); d.rectangle([l, b - 2, r, b], fill=a(.4))
    if i == 2: d.rectangle([l + 4, t + 3, r - 4, t + h - 3], outline=a(.6)); d.line([l, t + h + 7, r, t + h + 7], fill=a(.48))
    m = im.getchannel("A"); im = grano(im, rnd, 4); im.putalpha(m); return im
def deco(i, rnd):
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if i in (0, 1):  # el tubo reflejado en el suelo
        for m, a in ((9, 26), (11, 44), (13, 90)):
            r = [2 + m // 3, m, 29 - m // 3, 31 - m]; d.rectangle(r if i == 0 else [r[1], r[0], r[3], r[2]], fill=(255, 250, 215, a))
    elif i in (2, 3):
        c = (255, 60, 40) if i == 2 else (60, 255, 140)
        for r, a in ((13, 28), (9, 48), (4, 130)): d.ellipse([16 - r, 16 - r, 15 + r, 15 + r], fill=(*c, a))
    elif i == 4: d.ellipse([3, 7, 27, 25], fill=(40, 28, 12, 60)); d.ellipse([9, 11, 22, 22], fill=(40, 28, 12, 60))
    elif i == 5: d.line([2, 6, 11, 13, 14, 20, 24, 24, 29, 30], fill=(20, 18, 16, 150)); d.line([14, 20, 9, 28], fill=(20, 18, 16, 120))
    elif i == 6: d.polygon([(7, 9), (18, 6), (22, 20), (11, 23)], fill=(225, 222, 205, 235)); [d.line([10, y, 18, y - 2], fill=(120, 120, 120, 200)) for y in (12, 15, 18)]
    elif i == 7: d.line([0, 18, 8, 14, 16, 20, 24, 15, 32, 18], fill=(22, 22, 26, 230), width=2)
    elif i == 8: d.rectangle([4, 4, 27, 27], fill=(38, 40, 44, 255), outline=(90, 94, 100, 255)); [d.line([x, 6, x, 25], fill=(90, 94, 100, 255)) for x in range(8, 26, 4)]
    elif i == 9: d.polygon([(4, 13), (17, 13), (17, 7), (28, 16), (17, 25), (17, 19), (4, 19)], fill=(220, 190, 70, 150))
    elif i == 10: d.ellipse([2, 8, 29, 26], fill=(70, 90, 110, 110)); d.arc([7, 11, 20, 20], 180, 300, fill=(190, 210, 225, 160))
    elif i == 11: [d.rectangle([x, y, x + s, y + s], fill=(*k((120, 116, 108), rnd.uniform(.7, 1.1)), 255)) for x, y, s in ((5, 20, 5), (12, 12, 7), (20, 21, 4), (22, 9, 3), (9, 7, 3))]
    elif i == 12: [d.line([0, y, T, y], fill=(0, 0, 0, 92 - y * 8)) for y in range(11)]
    return im
def crear(carpeta, nombre, col):
    rnd = random.Random(nombre); at = Image.new("RGBA", (COLS * T, FILAS * T), (0, 0, 0, 0))
    for i in range(32):
        c = col["Suelo"] if i < 4 else col["Zona1"] if i < 6 else col["Zona2"]; m = col["Muro"]
        im = suelo(c, i, rnd) if i < 8 else techo(m, rnd) if i == 8 else cara(m, col.get("Papel"), rnd, i - 9) if i < 12 else bulto(m, i - 12, rnd) if i < 16 else deco(i - 16, rnd)
        at.paste(im, (i % COLS * T, i // COLS * T))
    n = "Nivel_%s_Tiles.png" % nombre; f = os.path.join(carpeta, "assets", "mundo", n)
    if not os.path.exists(f): at.save(f)
    return n
def tema(p, nombre, col, img, cambios=None):
    """Da de alta los recursos y DatosGame.Temas.<nombre>."""
    rs = p["resources"]["resources"]
    if not any(x["name"] == img for x in rs): rs.append({"file": "assets/mundo/" + img, "kind": "image", "metadata": "", "name": img, "smoothed": False, "userAdded": True})
    luz = [round(178 * v / max(col["Suelo"])) for v in col["Suelo"]]; tubo = ";".join(map(str, luz))
    # Ambiente + lampara no pasan de 255: si se pasan, el color se quema
    d = {"Tiles": img, "Ambiente": ";".join(str(v * 3 // 7) for v in luz), "LuzJugador": {"Radio": 150, "Color": "50;54;60"}, "Cono": {"Radio": 330, "Color": "124;122;112"}, "SinSombra": [13, 14],
         "Luces": [{"Tile": 16, "Radio": 240, "Color": tubo}, {"Tile": 17, "Radio": 240, "Color": tubo}, {"Tile": 18, "Radio": 130, "Color": "170;40;30"}, {"Tile": 19, "Radio": 130, "Color": "40;170;90"}]}
    dg = gvar(p, "DatosGame")
    if not child(dg, "Temas"): setchild(dg, "Temas", {})
    setchild(child(dg, "Temas"), nombre, mezclar(d, cambios or {}))
if __name__ == "__main__":
    src, dst, nombre, datos = sys.argv[1:5]; p = cargar(src); datos = json.loads(datos)
    if child(gvar(p, "DatosGame"), "Temas") and child(child(gvar(p, "DatosGame"), "Temas"), nombre): sys.exit("El tema %s ya existe" % nombre)
    tema(p, nombre, datos, crear(os.path.dirname(os.path.abspath(dst)), nombre, datos)); guardar_validado(p, dst); print("Tema", nombre, "creado")
