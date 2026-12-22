"""Tipo de puerta nuevo (ADR-063, Docs/27): dibuja sus imagenes provisionales, anade las animaciones <Tipo>_H y <Tipo>_V al objeto Puerta y crea DatosGame.Puertas.<Tipo>.
Uso:  python3 nueva_puerta.py proyecto.json salida.json Tipo '{"Nombre":"Puerta de cristal","Vida":20}' '[r,g,b]'
Los datos que no pongas salen de BASE (abajo). Vida 0 = irrompible; Robots 0 = los enemigos no saben abrirla; Cierra s = se cierra sola (0 = no); Gasta 1 = la llave (variable Llave de la puerta) se gasta al abrir.
Imagenes: assets/mundo/puertas/Puerta_<Tipo>_<H o V><n>.png, H de 64 x 32 px y V de 32 x 64. Para el arte definitivo se pinta encima, o en GDevelop se cambian los fotogramas: el primero es cerrada, el penultimo abierta y el ultimo rota (los de en medio, los que quieras).
Necesita Pillow."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw
BASE = {"Nombre": "Puerta", "Vida": 60, "Robots": 1, "Duracion": 0.3, "Cierra": 0, "Gasta": 0, "Sonidos": {"Abrir": "PuertaAbrir", "Cerrar": "PuertaCerrar", "Golpe": "PuertaGolpe", "Romper": "PuertaRota"}}
PASOS = 4  # cerrada, dos en medio y abierta; el siguiente fotograma es la rota
def dibuja(c, vertical, i):
    a = lambda f: tuple(max(0, min(255, int(v * f))) for v in c) + (255,)
    w, h = (32, 64) if vertical else (64, 32); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rnd = random.Random(str(c)); rota = i == PASOS
    hueco = 4 if rota else round(28 * i / (PASOS - 1))  # lo que se mete cada hoja en su muro
    if vertical:  # vista desde arriba: carril y canto de las hojas
        d.rectangle([14, 0, 17, 63], fill=(20, 20, 24, 150))
        for y0, y1 in ((0, 31 - hueco), (32 + hueco, 63)):
            if rota: y0, y1 = (0, 9) if y0 == 0 else (53, 63)
            d.rectangle([9, y0, 22, y1], fill=a(.55), outline=a(.3)); d.rectangle([12, y0 + 1, 15, y1 - 1], fill=a(.95))
    else:         # de frente: hojas, junta y tirador
        d.rectangle([0, 28, 63, 31], fill=(20, 20, 24, 150))
        for x0, x1, s in ((0, 31 - hueco, 1), (32 + hueco, 63, -1)):
            if rota: x0, x1 = (0, 7) if x0 == 0 else (56, 63)
            d.rectangle([x0, 4, x1, 30], fill=a(.8), outline=a(.4))
            if x1 - x0 > 12: d.rectangle([x0 + 4, 9, x1 - 4, 25], outline=a(.6)); q = x1 - 3 if s > 0 else x0 + 2; d.rectangle([q, 16, q + 1, 20], fill=(235, 220, 160, 255))
            d.line([x0, 5, x1, 5], fill=a(1.15))
        d.rectangle([0, 0, 63, 3], fill=a(.35))
    if rota:
        for _ in range(9):
            x, y, s = (rnd.randint(6, 24), rnd.randint(12, 50), rnd.randint(2, 5)) if vertical else (rnd.randint(10, 52), rnd.randint(14, 27), rnd.randint(2, 5))
            d.rectangle([x, y, x + s + 2, y + s], fill=a(rnd.uniform(.5, .95)))
    return im
def tipo(p, carpeta, nombre, datos, color):
    os.makedirs(os.path.join(carpeta, "assets", "mundo", "puertas"), exist_ok=True); rs = p["resources"]["resources"]; o = next(o for o in p["objects"] if o["name"] == "Puerta")
    for v in (False, True):
        m = [(8, 0), (24, 0), (24, 64), (8, 64)] if v else [(0, 0), (64, 0), (64, 32), (0, 32)]; fs = []
        for i in range(PASOS + 1):
            n = "Puerta_%s_%s%d.png" % (nombre, "HV"[v], i); f = os.path.join(carpeta, "assets", "mundo", "puertas", n)
            if not os.path.exists(f): dibuja(color, v, i).save(f)
            if not any(x["name"] == n for x in rs): rs.append({"file": "assets/mundo/puertas/" + n, "kind": "image", "metadata": "", "name": n, "smoothed": False, "userAdded": True})
            fs.append({"hasCustomCollisionMask": True, "image": n, "points": [], "originPoint": {"name": "origine", "x": 0, "y": 0}, "centerPoint": {"automatic": True, "name": "centre", "x": 0, "y": 0}, "customCollisionMask": [[{"x": x, "y": y} for x, y in m]]})
        o["animations"].append({"name": "%s_%s" % (nombre, "HV"[v]), "useMultipleDirections": False, "directions": [{"looping": False, "timeBetweenFrames": 1, "sprites": fs}]})
    dg = gvar(p, "DatosGame")
    if not child(dg, "Puertas"): setchild(dg, "Puertas", {})
    setchild(child(dg, "Puertas"), nombre, sobrescribe(BASE, datos, "Puerta " + nombre))
if __name__ == "__main__":
    src, dst, nombre, datos, color = sys.argv[1:6]; p = cargar(src)
    if child(child(gvar(p, "DatosGame"), "Puertas"), nombre): sys.exit("La puerta %s ya existe" % nombre)
    tipo(p, os.path.dirname(os.path.abspath(dst)), nombre, json.loads(datos), json.loads(color)); guardar_validado(p, dst); print("Puerta", nombre, "creada")
