"""Tema nuevo para los niveles (ADR-058, Docs/26): dibuja sus imagenes provisionales y crea DatosGame.Temas.<Nombre>.
Uso:  python3 nuevo_tema.py proyecto.json salida.json Nombre '{"Suelo":[r,g,b],"Muro":[r,g,b],"Zona1":[r,g,b],"Zona2":[r,g,b],"Papel":1}'
Imagenes (assets/mundo/): Nivel_<Nombre>_Tiles.png = 8 x 4 tiles de 32 px, el mismo orden en todos los temas (abajo), y las caras del muro 3D _Muro (norte y sur), _Lado (este y oeste), _Techo.
Para el arte definitivo se pinta encima de esas cuatro imagenes con el mismo tamano: no hay que tocar nada mas. No pisa imagenes que ya existan.
  0-3 suelo normal | 4-5 suelo de zona 1 | 6-7 suelo de zona 2
  8 muro | 9 muro bajo | 10 columna | 11 bloque | 12-15 libres (colision)
  16 lampara | 17 lampara vertical | 18 luz de emergencia | 19 luz de salida | 20-27 mancha, grieta, papel, cable, rejilla, flecha, charco, escombro | 28-31 libres (decoracion, sin colision)
Necesita Pillow."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw
T, COLS, FILAS, ALTO = 32, 8, 4, 48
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
def muro(c, papel, rnd, f=1.0):
    c = k(c, f); im = lisa(c, T, ALTO); d = ImageDraw.Draw(im)
    if papel:  # empapelado a rayas con espigas
        for x in range(0, T, 8):
            d.rectangle([x, 0, x + 3, ALTO], fill=(*k(c, .94), 255))
            for y in range(2, ALTO - 8, 8): d.line([x + 5, y + 3, x + 6, y, x + 7, y + 3], fill=(*k(c, .84), 255))
    else:      # hormigon: juntas y agujeros de encofrado
        d.line([0, 23, T, 23], fill=(*k(c, .78), 255)); d.line([0, 0, 0, ALTO], fill=(*k(c, .82), 255))
        for x, y in ((8, 8), (24, 8), (8, 32), (24, 32)): d.rectangle([x - 1, y - 1, x, y], fill=(*k(c, .66), 255))
    grano(im, rnd, 4)
    d.rectangle([0, ALTO - 6, T, ALTO], fill=(*k(c, .5), 255)); d.line([0, ALTO - 6, T, ALTO - 6], fill=(*k(c, .7), 255))
    return im
def solido(c, i):  # como se ve el tile de colision en el editor (en el juego lo sustituye el muro 3D)
    im = lisa(k(c, .55)); d = ImageDraw.Draw(im); q = (*c, 255)
    if i == 0: d.rectangle([2, 2, 29, 29], fill=q)
    elif i == 1: d.rectangle([2, 12, 29, 29], fill=q)
    elif i == 2: d.ellipse([4, 4, 27, 27], fill=q)
    elif i == 3: d.rectangle([4, 4, 27, 27], outline=q, width=3); d.line([5, 5, 26, 26], fill=q, width=2)
    else: d.rectangle([2, 2, 29, 29], outline=(*k(c, .8), 255)); d.text((11, 10), str(8 + i), fill=q)
    return im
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
    return im
def crear(carpeta, nombre, col):
    rnd = random.Random(nombre); at = Image.new("RGBA", (COLS * T, FILAS * T), (0, 0, 0, 0))
    for i in range(32):
        c = col["Suelo"] if i < 4 else col["Zona1"] if i < 6 else col["Zona2"]
        at.paste(suelo(c, i, rnd) if i < 8 else solido(col["Muro"], i - 8) if i < 16 else deco(i - 16, rnd), (i % COLS * T, i // COLS * T))
    techo = grano(lisa(k(col["Muro"], .34)), rnd, 3)
    r = {}
    for n, im in (("Tiles", at), ("Muro", muro(col["Muro"], col.get("Papel"), rnd)), ("Lado", muro(col["Muro"], col.get("Papel"), rnd, .78)), ("Techo", techo)):
        r[n] = "Nivel_%s_%s.png" % (nombre, n); f = os.path.join(carpeta, "assets", "mundo", r[n])
        if not os.path.exists(f): im.save(f)
    return r
def tema(p, nombre, col, img, cambios=None):
    """Da de alta los recursos y DatosGame.Temas.<nombre>."""
    rs = p["resources"]["resources"]
    for n in img.values():
        if not any(x["name"] == n for x in rs): rs.append({"file": "assets/mundo/" + n, "kind": "image", "metadata": "", "name": n, "smoothed": False, "userAdded": True})
    luz = [round(200 * v / max(col["Suelo"])) for v in col["Suelo"]]
    caras = {"Cara": img["Muro"], "Lado": img["Lado"], "Techo": img["Techo"], "Color": "255;255;255"}
    d = {"Tiles": img["Tiles"], "Ambiente": ";".join(str(v // 2) for v in luz), "LuzJugador": {"Radio": 120, "Color": "70;74;80"},
         "Muros": [{"Tile": 8, "Altura": 48, **caras}, {"Tile": 9, "Altura": 16, **caras, "Techo": img["Muro"]}, {"Tile": 10, "Altura": 48, **caras, "Color": "215;215;215"}, {"Tile": 11, "Altura": 28, **caras, "Techo": img["Lado"], "Color": "190;170;150"}],
         "Luces": [{"Tile": 16, "Radio": 190, "Color": ";".join(map(str, luz))}, {"Tile": 17, "Radio": 190, "Color": ";".join(map(str, luz))}, {"Tile": 18, "Radio": 110, "Color": "170;40;30"}, {"Tile": 19, "Radio": 110, "Color": "40;170;90"}]}
    dg = gvar(p, "DatosGame")
    if not child(dg, "Temas"): setchild(dg, "Temas", {})
    setchild(child(dg, "Temas"), nombre, mezclar(d, cambios or {}))
if __name__ == "__main__":
    src, dst, nombre, datos = sys.argv[1:5]; p = cargar(src); datos = json.loads(datos)
    if child(gvar(p, "DatosGame"), "Temas") and child(child(gvar(p, "DatosGame"), "Temas"), nombre): sys.exit("El tema %s ya existe" % nombre)
    tema(p, nombre, datos, crear(os.path.dirname(os.path.abspath(dst)), nombre, datos)); guardar_validado(p, dst); print("Tema", nombre, "creado")
