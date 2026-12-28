"""Arte provisional y datos del catalogo de estructuras (fase 290): las filas 8-11 del atlas (tiles 64-95) y los muebles nuevos que se registran.
Uso:  python3 Herramientas/arte_props.py proyecto.json      (necesita Pillow; cierra GDevelop antes). Repetirlo no cambia nada.
- Que es cada tile: PROPS en niveles/estructuras.py. Los usan los temas cuya PALETA lleva "Props": 1 (nuevo_tema.py).
- Dibujo definitivo: pinta encima del PNG del tema o de assets/mundo/cajas; si el atlas ya tiene 12 filas no se vuelve a pintar."""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arte_mundo import L, rgb, mueble, _hueco
from PIL import Image
# ---------- tiles (32 x 32, vistos desde arriba con un poco de cara) ----------
def estanteria(l):
    l.caja(1, 2, 30, 30, "#4a515c"); [l.caja(3, y, 28, y + 3, "#8a93a0") for y in (11, 20, 27)]
    for x, y, c in ((4, 5, "#a5763f"), (12, 4, "#4f7a96"), (22, 6, "#8a5a3a"), (5, 14, "#6d8a4a"), (19, 14, "#a5763f"), (10, 23, "#c9a227")): l.caja(x, y, x + 6, y + 5, c)
def palet(l):
    l.sombra(2, 24, 31, 31); [l.caja(1, y, 30, y + 3, "#7a5a36") for y in (25, 29)]
    for x, y in ((2, 13), (16, 13), (9, 2)): l.caja(x, y, x + 13, y + 11, "#b08a52"); l.d.line([x + 6, y + 1, x + 6, y + 10], fill=rgb("#d8c08a"), width=2)
def deposito(l):
    l.sombra(3, 24, 31, 31); l.d.ellipse([2, 2, 29, 29], fill=rgb("#8a6a3c"), outline=rgb("#14141a")); l.d.ellipse([5, 3, 26, 20], fill=rgb("#b08a4c"), outline=rgb("#4e3a20")); l.d.ellipse([12, 7, 19, 12], fill=rgb("#3a2c18")); l.d.arc([3, 6, 28, 27], 10, 170, fill=rgb("#d8b878"), width=2)
def maquina(l):
    l.caja(1, 3, 30, 30, "#4f6b5c"); l.caja(3, 5, 28, 14, "#6a8a76"); l.pantalla(5, 17, 17, 26, "#ffb648", 2); l.d.ellipse([20, 17, 27, 24], fill=rgb("#aab2bd"), outline=rgb("#14141a")); l.tubo((24, 4), (24, 1), (8, 1), (8, 5), c="#b56a2c", g=2)
def servidores(l):
    l.caja(2, 1, 29, 30, "#2a2e38")
    for i in range(7): y = 4 + i * 4; l.d.rectangle([5, y, 26, y + 2], fill=rgb("#14161c")); [l.d.point((7 + j * 3, y + 1), fill=rgb("#5affc0" if (i + j) % 3 else "#ffb648")) for j in range(4)]
def transformador(l):
    l.caja(3, 9, 28, 30, "#566070"); [l.d.line([x, 12, x, 27], fill=rgb("#2c323c"), width=2) for x in range(7, 27, 4)]
    for x in (8, 16, 24): l.caja(x - 2, 2, x + 2, 9, "#c8d2d8"); l.d.point((x, 1), fill=rgb("#8affff"))
    l.d.polygon([(16, 13), (12, 22), (16, 21), (14, 27), (21, 18), (17, 19), (19, 13)], fill=rgb("#ffd84a"), outline=rgb("#14141a"))
def armero(l):
    l.caja(1, 2, 30, 30, "#4a5240"); l.d.rectangle([4, 6, 27, 25], fill=rgb("#1c2018"))
    for x in (8, 14, 20, 24): l.d.line([x, 8, x, 23], fill=rgb("#8a93a0"), width=2); l.d.line([x - 1, 19, x + 2, 19], fill=rgb("#7a5a36"), width=3)
    l.caja(3, 14, 28, 16, "#6a7258")
def tuberias(l):
    for x, c in ((2, "#8a5a3a"), (12, "#6a7078"), (22, "#4f7a96")):
        l.d.rectangle([x, 0, x + 7, 31], fill=rgb(c), outline=rgb("#14141a")); l.d.line([x + 2, 0, x + 2, 31], fill=rgb(c, 1.45), width=2); [l.d.rectangle([x - 1, y, x + 8, y + 3], fill=rgb(c, .7), outline=rgb("#14141a")) for y in (4, 23)]
    l.d.ellipse([11, 11, 20, 20], outline=rgb("#d84848"), width=2); l.d.line([15, 12, 15, 19], fill=rgb("#d84848")); l.d.line([12, 15, 19, 15], fill=rgb("#d84848"))
def derruido(l):
    l.sombra(1, 22, 31, 31); l.d.polygon([(1, 29), (1, 8), (9, 3), (13, 11), (19, 7), (23, 16), (30, 14), (30, 29)], fill=rgb("#8a8272"), outline=rgb("#14141a"))
    for x, y, s in ((4, 14, 7), (14, 19, 8), (23, 22, 5), (7, 23, 5)): l.caja(x, y, x + s, y + s - 2, "#a49a86")
    l.d.line([9, 4, 11, 0], fill=rgb("#8a5a3a")); l.d.line([19, 8, 22, 2], fill=rgb("#8a5a3a"))
def tanque(l):
    l.caja(3, 24, 28, 31, "#3c424e"); l.d.rounded_rectangle([6, 2, 25, 26], 8, fill=rgb("#2f7a70"), outline=rgb("#14141a")); l.d.ellipse([11, 10, 20, 22], fill=rgb("#64c3a0", .8)); l.d.line([10, 6, 10, 21], fill=rgb("#c8fff0"), width=2); l.caja(5, 1, 26, 4, "#707684"); l.luz(16, 15, "#8affc8", 2)
def escritorio(l):
    l.caja(1, 9, 30, 27, "#7a5f3e"); l.pantalla(8, 3, 22, 15, "#5affc0", 3); l.d.rectangle([14, 15, 16, 18], fill=rgb("#14141a")); l.d.rectangle([8, 20, 22, 24], fill=rgb("#2a2c33")); l.d.rectangle([24, 17, 28, 23], fill=rgb("#e6e0cc"))
def camilla(l):
    l.sombra(3, 24, 30, 31); l.caja(5, 1, 26, 30, "#9fb0b8"); l.caja(7, 3, 24, 28, "#e4ecee"); l.caja(9, 5, 22, 10, "#ffffff"); l.d.rectangle([7, 16, 24, 28], fill=rgb("#5aa0a8"), outline=rgb("#14141a")); l.d.line([7, 21, 24, 21], fill=rgb("#2f6f78"))
def sacos(l):
    l.sombra(1, 22, 31, 31)
    for x, y in ((1, 19), (16, 19), (8, 11), (1, 3), (16, 3)): l.d.rounded_rectangle([x, y, x + 15, y + 10], 4, fill=rgb("#a89462"), outline=rgb("#14141a")); l.d.line([x + 3, y + 3, x + 11, y + 3], fill=rgb("#cdb988"))
def cama(l):
    l.caja(4, 1, 27, 30, "#5a4030"); l.caja(6, 3, 25, 28, "#c8c0a8"); l.caja(9, 4, 22, 10, "#eee8d8"); l.caja(6, 13, 25, 28, "#7a4a4a"); l.d.line([6, 16, 25, 16], fill=rgb("#c8c0a8"), width=2)
def sofa(l):
    l.sombra(1, 23, 31, 31); l.caja(1, 7, 30, 27, "#5a6a4a"); l.caja(1, 3, 30, 12, "#6d8058"); [l.caja(x, 12, x + 3, 28, "#4a583c") for x in (1, 27)]; l.d.line([16, 13, 16, 26], fill=rgb("#2e3826"))
def laboratorio(l):
    l.caja(1, 8, 30, 28, "#c8d2d8"); l.caja(1, 24, 30, 28, "#8a96a0")
    for x, c in ((5, "#7dffb0"), (12, "#ff7ab0"), (19, "#4fb4ff")): l.d.polygon([(x, 20), (x + 2, 14), (x + 2, 9), (x + 4, 9), (x + 4, 14), (x + 6, 20)], fill=rgb(c), outline=rgb("#14141a"))
    l.tubo((26, 20), (26, 6), (22, 4), c="#2a2e38", g=2)
def cinta(l):
    l.d.rectangle([0, 5, 31, 27], fill=rgb("#2a2c33")); [l.d.line([x, 8, x + 4, 16, x, 24], fill=rgb("#565c66"), width=2) for x in range(1, 32, 8)]; [l.d.rectangle([0, y, 31, y + 3], fill=rgb("#c9a227"), outline=rgb("#14141a")) for y in (3, 26)]
def banco(l):
    l.caja(1, 7, 30, 27, "#5b4f43"); l.caja(1, 4, 30, 9, "#75685a"); l.caja(4, 11, 11, 18, "#d84848"); l.d.line([15, 22, 25, 12], fill=rgb("#aab2bd"), width=3); l.d.ellipse([23, 9, 29, 15], outline=rgb("#aab2bd"), width=2); l.d.line([5, 23, 13, 23], fill=rgb("#8a93a0"), width=2)
def plataforma(l):
    l.d.rectangle([0, 0, 31, 31], fill=rgb("#6c727c")); l.d.rectangle([0, 0, 31, 31], outline=rgb("#3c424e"))
    for x in range(3, 31, 6):
        for y in range(3, 31, 6): l.d.line([x, y + 2, x + 2, y], fill=rgb("#9aa2ae"))
def papeles(l):
    for x, y, g in ((4, 6, 0), (15, 3, 1), (10, 17, 0), (20, 20, 1)): l.d.polygon([(x, y + g * 3), (x + 8, y), (x + 10, y + 9), (x + 2, y + 11)], fill=(222, 218, 200, 225)); l.d.line([x + 3, y + 4, x + 7, y + 3], fill=(110, 110, 110, 220))
def rastro(l):
    for x, y, r in ((6, 24, 5), (13, 19, 3), (19, 14, 4), (25, 8, 2), (28, 4, 1)): l.d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=(92, 22, 22, 170))
def cables(l):
    for pts, c in (([0, 9, 9, 13, 14, 24, 24, 21, 31, 26], (24, 24, 28)), ([4, 31, 10, 20, 20, 17, 22, 6, 31, 3], (150, 60, 50))): l.d.line(pts, fill=c + (230,), width=2, joint="curve")
    l.d.point([(23, 5), (25, 8), (27, 4)], fill=(150, 255, 255, 255))
def silla(l):
    l.sombra(6, 18, 27, 28); l.d.polygon([(8, 10), (20, 7), (24, 18), (12, 21)], fill=rgb("#46525e"), outline=rgb("#14141a")); l.d.line([22, 14, 29, 12], fill=rgb("#8a93a0"), width=2); l.d.line([23, 18, 29, 24], fill=rgb("#8a93a0"), width=2); l.d.line([8, 11, 3, 6], fill=rgb("#8a93a0"), width=2)
def hoguera(l):
    l.d.ellipse([5, 8, 27, 26], fill=(34, 28, 22, 190))
    for x, y in ((6, 13), (13, 7), (23, 9), (26, 18), (19, 24), (8, 22)): l.d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=rgb("#7c766a"), outline=rgb("#2a2620"))
    l.d.line([10, 12, 22, 21], fill=rgb("#4a3424"), width=3); l.d.line([22, 12, 10, 21], fill=rgb("#3a2a1c"), width=3); l.d.point([(15, 16), (18, 17)], fill=(255, 140, 50, 255))
def casquillos(l):
    for x, y, g in ((5, 8, 0), (9, 12, 1), (21, 6, 1), (17, 20, 0), (25, 17, 0), (12, 25, 1), (22, 26, 0), (7, 19, 1)): l.d.line([x, y, x + (3 if g else 1), y + (1 if g else 3)], fill=(216, 176, 74, 255), width=2)
def aceite(l):
    l.d.ellipse([4, 10, 26, 24], fill=(14, 14, 20, 175)); l.d.ellipse([18, 6, 29, 15], fill=(14, 14, 20, 150)); l.d.arc([8, 13, 18, 20], 180, 290, fill=(130, 150, 190, 170))
def franja(l):
    for x in range(-12, 32, 12): l.d.polygon([(x, 22), (x + 6, 22), (x + 16, 10), (x + 10, 10)], fill=(201, 162, 39, 190))
def borde(l):
    l.d.rectangle([0, 6, 31, 31], fill=rgb("#4e4538"))
    for x, y, w in ((0, 8, 11), (13, 10, 9), (23, 7, 8), (4, 19, 12), (19, 21, 11)): l.d.polygon([(x, y + 8), (x + 2, y), (x + w - 2, y + 1), (x + w, y + 8)], fill=rgb("#7a6c56"), outline=rgb("#2a251d"))
    l.d.rectangle([0, 0, 31, 6], fill=rgb("#8d8a5c")); l.d.line([0, 6, 31, 6], fill=rgb("#c2bc88"))
def rampa(l):
    for n in range(8): y = n * 4; l.d.rectangle([0, y, 31, y + 3], fill=rgb("#8a7656", 1.25 - n * .07)); l.d.line([0, y + 3, 31, y + 3], fill=rgb("#4e4230"))
def elevado(l):
    l.d.rectangle([0, 0, 31, 31], fill=rgb("#98925f"))
    for x, y in ((4, 6), (19, 3), (11, 17), (26, 20), (6, 27), (21, 29)): l.d.line([x, y, x + 1, y - 3], fill=rgb("#bcb67c")); l.d.line([x + 3, y, x + 3, y - 2], fill=rgb("#6e6a44"))
def cima(l):  # el segundo nivel: lo mismo, mas claro y seco
    l.d.rectangle([0, 0, 31, 31], fill=rgb("#bdb685"))
    for x, y in ((5, 9), (21, 6), (13, 20), (27, 26), (3, 29)): l.d.line([x, y, x + 1, y - 3], fill=rgb("#dcd6a6"))
    for x, y in ((9, 27), (24, 15), (15, 4)): l.d.rectangle([x, y, x + 2, y + 1], fill=rgb("#8f8960"))
TILES = {64: estanteria, 65: palet, 66: deposito, 67: maquina, 68: servidores, 69: transformador, 70: armero, 71: tuberias, 72: derruido, 73: escritorio, 74: camilla, 75: sacos, 76: cama, 77: sofa, 78: laboratorio, 79: cinta, 80: banco, 81: tanque, 82: borde, 83: rampa, 84: elevado, 85: cima,
         86: plataforma, 88: papeles, 89: rastro, 90: cables, 91: silla, 92: hoguera, 93: casquillos, 94: aceite, 95: franja}
def filas(semilla="props"):
    """Las filas 8-11 del atlas (8 x 4 tiles)."""
    im = Image.new("RGBA", (8 * 32, 4 * 32), (0, 0, 0, 0))
    for i, f in TILES.items():
        l = L(32, 32); f(l); im.paste(l.im, (i % 8 * 32, (i // 8 - 8) * 32))
    return im
# ---------- muebles que se registran (lienzo de 32 x 32; a = 1 abierto) ----------
def estante(cosas):
    def pinta(l, a):
        l.sombra(2, 26, 31, 31); l.caja(2, 1, 29, 29, "#4a515c"); [l.caja(4, y, 27, y + 2, "#8a93a0") for y in (11, 20, 26)]
        for x, y, c in cosas:
            if not a or x % 2: l.caja(x, y, x + 6, y + 5, c)
    return pinta
def c_vitrina(l, a):
    l.sombra(4, 26, 29, 31); l.caja(5, 3, 26, 29, "#c8d2d8"); l.d.rectangle([8, 7, 23, 24], fill=rgb("#2f6f78" if not a else "#173a40")); l.d.rectangle([14, 9, 17, 19], fill=rgb("#d84848")); l.d.rectangle([11, 12, 20, 16], fill=rgb("#d84848")); l.d.line([9, 8, 12, 22], fill=rgb("#c8fff0"))
    if a: _hueco(l, 9, 20, 22, 24, "#7dffb0", "#e6e0cc")
def c_armero(l, a):
    l.sombra(2, 26, 31, 31); armero(l)
    if a: l.d.rectangle([5, 7, 14, 24], fill=rgb("#0c0e0a")); l.caja(2, 5, 5, 26, "#6a7258")
    else: l.d.rectangle([14, 13, 17, 18], fill=rgb("#ffb648"), outline=rgb("#14141a"))
MUEBLES = {"EstanteMercancia": estante(((5, 5, "#c94a3a"), (12, 5, "#4f7a96"), (20, 4, "#c9a227"), (5, 14, "#6d8a4a"), (13, 14, "#c94a3a"), (21, 21, "#e6e0cc"))),
    "EstanteHerramientas": estante(((5, 4, "#d84848"), (15, 6, "#8a93a0"), (7, 15, "#c98a3c"), (20, 13, "#3c424e"), (13, 21, "#8a93a0"))),
    "EstanteSuministros": estante(((5, 5, "#a5763f"), (13, 5, "#a5763f"), (5, 14, "#c8b088"), (15, 14, "#a5763f"), (21, 21, "#6d8a4a"))),
    "EstanteSaqueado": estante(((19, 16, "#6a604c"),)), "VitrinaMedica": c_vitrina, "ArmeroMilitar": c_armero}
def _est(nombre, tabla, tiradas, en): return ({"Nombre": nombre, "Ancho": 4, "Alto": 4, "Busqueda": 0.6, "TablaLoot": tabla, "Tiradas": tiradas, "Sitio": "Muro"}, en)
CONTENEDORES = {"EstanteMercancia": _est("Estantería de mercancía", "Suelto_Comercio", 3, "Goods shelf"), "EstanteHerramientas": _est("Estantería de herramientas", "Suelto_Taller", 3, "Tool shelf"),
    "EstanteSuministros": _est("Estantería de suministros", "Suelto_Almacen", 3, "Supply shelf"), "EstanteSaqueado": _est("Estantería saqueada", "Suelto_Pasillos", 1, "Looted shelf"),
    "VitrinaMedica": ({"Nombre": "Vitrina médica", "Ancho": 3, "Alto": 4, "Busqueda": 0.6, "TablaLoot": "Suelto_Enfermeria", "Tiradas": 2, "Sitio": "Muro"}, "Medical cabinet"),
    "ArmeroMilitar": ({"Nombre": "Armero militar", "Ancho": 6, "Alto": 3, "Busqueda": 1, "TablaLoot": "Suelto_Armeria", "Tiradas": 3, "Sitio": "Muro"}, "Military gun locker")}
def poner(p, ruta):
    from gd import gvar, child, setchild
    dg = gvar(p, "DatosGame"); cont = child(dg, "Contenedores"); en = child(child(child(child(dg, "Idiomas"), "Traducciones"), "en"), "Contenedores")
    for k, (d, ingles) in CONTENEDORES.items():
        if not child(cont, k): setchild(cont, k, d)
        if not child(en, k): setchild(en, k, {"Nombre": ingles})
        mueble(p, ruta, k, MUEBLES[k], False)
if __name__ == "__main__":
    from gd import cargar, guardar_validado
    ruta = sys.argv[1]; p = cargar(ruta); poner(p, ruta); guardar_validado(p, ruta); print("catalogo puesto")
