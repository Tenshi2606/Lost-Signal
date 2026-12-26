"""Dibujos provisionales de cosas del mundo (fases 151, 154 y 224): salidas, generadores, maquinas de los modulos y muebles que se registran.
Uso:  python3 Herramientas/arte_mundo.py proyecto.json [--rehacer]      (necesita Pillow; cierra GDevelop antes)
- Pinta solo los PNG que faltan (assets/mundo/salidas y assets/mundo/maquinas) y pone sus animaciones en PuntoExtraccion, Interruptor, Terminal e Instalacion. Con --rehacer los vuelve a pintar todos.
- Dibujo definitivo: pinta encima del PNG con el mismo nombre y no uses --rehacer despues.
- Maquinas: una animacion por dibujo, <Dibujo><nivel> (Reactor1, Reactor2...), con <Dibujo> = id del modulo (DatosGame.Modulos). Base = el hueco sin construir.
- Paso entre mapas nuevo (Portal): una funcion mas en PORTALES, y su DatosGame.Portales.<Forma>.
- Mueble nuevo: una funcion mas en MUEBLES (lienzo de 32 x 32; a = 1 abierto) con el Id de su DatosGame.Contenedores.
- Maquina nueva: una funcion mas en MAQUINAS que pinta sobre un lienzo de 64 x 64 segun su nivel."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw
T = (0, 0, 0, 0)
def rgb(h, k=1.0): return tuple(max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5)) + (255,)
class L:
    """Lienzo con volumen: cada bloque lleva luz arriba y a la izquierda, sombra abajo y a la derecha."""
    def __init__(s, w=64, h=64): s.im = Image.new("RGBA", (w, h), T); s.d = ImageDraw.Draw(s.im)
    def sombra(s, x0, y0, x1, y1): s.d.ellipse([x0, y0, x1, y1], fill=(0, 0, 0, 90))
    def caja(s, x0, y0, x1, y1, c, borde="#14141a"):
        s.d.rectangle([x0, y0, x1, y1], fill=rgb(c), outline=rgb(borde)); s.d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=rgb(c, 1.45)); s.d.line([x0 + 1, y0 + 1, x0 + 1, y1 - 1], fill=rgb(c, 1.2))
        s.d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=rgb(c, .6)); s.d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=rgb(c, .7))
    def tapa(s, x0, y0, x1, y1, c): s.d.rectangle([x0, y0, x1, y1], fill=rgb(c, 1.35), outline=rgb("#14141a"))
    def luz(s, x, y, c, r=1):
        g = Image.new("RGBA", s.im.size, T); gd = ImageDraw.Draw(g); a = rgb(c); gd.ellipse([x - r - 2, y - r - 2, x + r + 2, y + r + 2], fill=a[:3] + (70,)); s.im.alpha_composite(g); s.d = ImageDraw.Draw(s.im); s.d.ellipse([x - r, y - r, x + r, y + r], fill=rgb(c, 1.2))
    def tubo(s, *pts, c="#6a7078", g=3): s.d.line(pts, fill=rgb("#14141a"), width=g + 2, joint="curve"); s.d.line(pts, fill=rgb(c), width=g, joint="curve")
    def pantalla(s, x0, y0, x1, y1, c, n=2):
        s.d.rectangle([x0, y0, x1, y1], fill=rgb(c, .25), outline=rgb("#14141a"))
        for i in range(n): y = y0 + 2 + i * 3; s.d.line([x0 + 2, y, x0 + 2 + (x1 - x0 - 4) * (i * 37 % 60 + 40) // 100, y], fill=rgb(c))
def base(l, c="#3a3d46"): l.sombra(3, 50, 61, 63); l.caja(4, 48, 60, 60, c); [l.d.line([x, 58, x + 4, 50], fill=rgb("#c9a227")) for x in range(8, 57, 8)]
# ---------- Maquinas del Taller y almacen: n = nivel del modulo (1, 2, 3) ----------
def m_base(l, n):  # hueco preparado: plancha con marcas y cables sueltos
    l.d.rectangle([6, 22, 58, 58], fill=(30, 32, 38, 150), outline=(120, 124, 138, 170))
    for i in range(6, 58, 8): l.d.line([i, 22, i + 3, 22], fill=(201, 162, 39, 200)); l.d.line([i, 58, i + 3, 58], fill=(201, 162, 39, 200))
    for x, y in ((9, 25), (54, 25), (9, 54), (54, 54)): l.d.ellipse([x - 1, y - 1, x + 2, y + 2], fill=(150, 154, 168, 200))
    l.d.line([32, 33, 32, 47], fill=(150, 154, 168, 170), width=2); l.d.line([25, 40, 39, 40], fill=(150, 154, 168, 170), width=2)
def m_almacen(l, n):  # estanteria mecanica: mas pisos y cajas
    base(l); l.caja(6, 14 if n > 1 else 24, 58, 50, "#5a5f6b")
    for i, y in enumerate(range(17 if n > 1 else 27, 46, 11)):
        l.d.rectangle([9, y, 55, y + 8], fill=rgb("#22242b"))
        for j in range(4): l.caja(10 + j * 11, y + 1, 19 + j * 11, y + 8, ("#a5763f", "#6d8a4a", "#8a5a3a", "#4f7a96")[(i + j) % 4])
    l.luz(53, 11 if n > 1 else 21, "#7dff9a")
def m_armeria(l, n):  # banco de armas con brazo
    base(l); l.caja(6, 30, 58, 50, "#5b4f43"); l.tapa(6, 26, 58, 32, "#75685a"); l.d.rectangle([12, 27, 40, 29], fill=rgb("#20232a")); l.d.rectangle([22, 29, 26, 32], fill=rgb("#20232a"))
    l.tubo(50, 28, 50, 12, 38, 12, c="#b56a2c"); l.caja(34, 10, 40, 20, "#c98a3c")
    if n > 1: l.tubo(12, 28, 12, 14, 22, 14, c="#b56a2c"); l.caja(20, 12, 26, 20, "#c98a3c"); l.pantalla(28, 34, 44, 44, "#ff9a4a", 3); l.luz(37, 22, "#ffd27a", 2)
    l.luz(54, 36, "#ff8a3a")
def m_municion(l, n):  # prensa con tolva y cinta de balas
    base(l); l.caja(14, 20, 50, 50, "#6b6440"); l.d.polygon([(18, 20), (46, 20), (52, 8), (12, 8)], fill=rgb("#8d8552"), outline=rgb("#14141a"))
    for i in range(6 if n > 1 else 4): l.caja(12 + i * 7, 40, 16 + i * 7, 49, "#d8b04a"); l.d.point((14 + i * 7, 39), fill=rgb("#f3dc92"))
    l.d.ellipse([24, 24, 40, 38], fill=rgb("#2a2c33"), outline=rgb("#14141a")); l.d.line([32, 31, 38, 27], fill=rgb("#ff5a4a"))
    if n > 1: l.tubo(50, 26, 58, 26, 58, 48, c="#8d8552"); l.luz(46, 24, "#ffd84a", 2)
def m_medico(l, n):  # capsula medica
    base(l); l.d.rounded_rectangle([8, 18, 56, 50], 10, fill=rgb("#c8d2d8"), outline=rgb("#14141a")); l.d.rounded_rectangle([13, 23, 43, 45], 7, fill=rgb("#2f6f78"), outline=rgb("#14141a"))
    l.d.rounded_rectangle([15, 25, 41, 32], 4, fill=rgb("#64c3cc")); l.d.rectangle([47, 25, 53, 31], fill=rgb("#f4f6f8")); l.d.rectangle([49, 24, 51, 32], fill=rgb("#d84848")); l.d.rectangle([46, 27, 54, 29], fill=rgb("#d84848"))
    l.luz(50, 40, "#7dffb0", 1 if n < 2 else 2)
    if n > 1: l.tubo(16, 20, 16, 8, 30, 8, c="#9fb0b8"); l.caja(28, 4, 38, 14, "#9fb0b8"); l.luz(33, 9, "#8affff", 2)
def m_reactor(l, n):  # nucleo que crece y cambia de color
    base(l); col = ("#4fb4ff", "#6affc8", "#d48aff")[min(n, 3) - 1]; l.caja(12, 42, 52, 52, "#4b505c")
    for x in (14, 46): l.caja(x, 14, x + 5, 46, "#707684")
    r = 9 + n * 2; g = Image.new("RGBA", l.im.size, T); d = ImageDraw.Draw(g)
    for k in range(3, 0, -1): d.ellipse([32 - r - k * 3, 28 - r - k * 3, 32 + r + k * 3, 28 + r + k * 3], fill=rgb(col)[:3] + (34,))
    l.im.alpha_composite(g); l.d = ImageDraw.Draw(l.im); l.d.ellipse([32 - r, 28 - r, 32 + r, 28 + r], fill=rgb(col, .55), outline=rgb("#14141a")); l.d.ellipse([32 - r + 3, 28 - r + 3, 32 + r - 3, 28 + r - 3], fill=rgb(col)); l.d.ellipse([28, 22, 34, 28], fill=(255, 255, 255, 230))
    for i in range(n): l.d.arc([32 - r - 3 - i * 2, 24 - i * 3, 32 + r + 3 + i * 2, 34 + i * 3], 0, 360, fill=rgb("#c9cfdb"))
    l.tapa(12, 9, 52, 14, "#707684")
def m_comunica(l, n):  # antena y consola
    base(l); l.caja(8, 32, 56, 50, "#46525e"); l.pantalla(12, 35, 30, 46, "#5affc0", 3); [l.luz(36 + i * 6, 38, ("#ff6a5a", "#ffd84a", "#7dff9a")[i]) for i in range(min(n, 3))]
    l.tubo(42, 32, 42, 16, c="#8a93a0", g=2); l.d.pieslice([28, 2, 56, 26], 100, 280, fill=rgb("#9aa4b2"), outline=rgb("#14141a")); l.luz(40, 13, "#ff6a5a")
    if n > 1: l.tubo(16, 32, 16, 8, c="#8a93a0", g=2); [l.d.line([10, y, 22, y], fill=rgb("#9aa4b2")) for y in (10, 15, 20)]
    if n > 2: l.pantalla(34, 42, 52, 47, "#ffd84a", 1)
def m_taller(l, n):  # torno
    base(l); l.caja(6, 30, 58, 50, "#3f6b56"); l.caja(8, 20, 22, 34, "#4f856b"); l.d.ellipse([18, 21, 28, 33], fill=rgb("#aab2bd"), outline=rgb("#14141a")); l.d.rectangle([28, 26, 46, 28], fill=rgb("#d3dae3")); l.caja(44, 20, 54, 34, "#4f856b"); l.luz(12, 24, "#7dff9a"); l.pantalla(26, 38, 48, 46, "#7dffb0", 2)
def m_nucleo(l, n):  # soporte vital: columna con placas
    base(l); l.caja(18, 6, 46, 50, "#53415f"); l.d.rounded_rectangle([23, 11, 41, 41], 6, fill=rgb("#201826"), outline=rgb("#14141a"))
    for i in range(n): l.d.polygon([(32, 13 + i * 9), (38, 17 + i * 9), (32, 21 + i * 9), (26, 17 + i * 9)], fill=rgb("#ff7ab0"), outline=rgb("#ffd0e4"))
    l.tubo(18, 20, 10, 20, 10, 50, c="#8a6a9c"); l.tubo(46, 20, 54, 20, 54, 50, c="#8a6a9c"); l.luz(32, 45, "#ff7ab0", 2)
def m_servos(l, n):  # banco de pruebas de piernas: brazos hidraulicos
    base(l); l.caja(8, 34, 56, 50, "#5e4a33"); l.tubo(18, 34, 14, 20, 24, 8, c="#c7ccd4", g=4)
    if n > 1: l.tubo(46, 34, 50, 20, 40, 8, c="#c7ccd4", g=4)
    for x, y in ((14, 20), (24, 8)) + (((50, 20), (40, 8)) if n > 1 else ()): l.d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgb("#e0953a"), outline=rgb("#14141a"))
    l.pantalla(24, 38, 40, 46, "#ffb84a", 2); l.luz(50, 42, "#ffb84a")
def m_caja(l, n):  # caja fuerte
    base(l); w = 18 if n < 2 else 24; l.caja(32 - w, 14 if n > 1 else 22, 32 + w, 52, "#4d5866"); l.caja(36 - w, 18 if n > 1 else 26, 28 + w, 48, "#66768a")
    y = 33 if n > 1 else 37; l.d.ellipse([24, y - 8, 40, y + 8], fill=rgb("#b9c3cf"), outline=rgb("#14141a")); [l.d.line([32, y, 32 + 7 * math.cos(a), y + 7 * math.sin(a)], fill=rgb("#3a424d"), width=2) for a in (0.5, 2.6, 4.7)]; l.d.ellipse([30, y - 2, 34, y + 2], fill=rgb("#e6b84a")); l.luz(30 + w - 6, y - 10, "#7dff9a")
def m_desguace(l, n):  # trituradora: tolva con dientes y bandeja de piezas
    base(l); l.caja(10, 24, 54, 50, "#6b4a34"); l.d.polygon([(12, 24), (52, 24), (58, 8), (6, 8)], fill=rgb("#8a6246"), outline=rgb("#14141a")); l.d.polygon([(15, 21), (49, 21), (53, 11), (11, 11)], fill=rgb("#1c1a1e"))
    for x in range(14, 48, 7): l.d.polygon([(x, 21), (x + 3, 14), (x + 6, 21)], fill=rgb("#c3cad4"))
    l.d.rectangle([16, 38, 38, 48], fill=rgb("#22242b")); [l.d.ellipse([17 + i * 6, 41, 22 + i * 6, 46], fill=rgb(c)) for i, c in enumerate(("#a8b0ba", "#c98a3c", "#7f8f9f")[:n])]
    [l.luz(43 + i * 4, 32, ("#ff8a3a", "#ffd84a", "#7dff9a")[i]) for i in range(n)]
    if n > 1: l.tubo(54, 30, 60, 30, 60, 48, c="#8a93a0")
def m_llavero(l, n):  # tablero de ganchos con llaves de colores
    base(l); y0 = 20 if n < 2 else 8; l.caja(10, y0, 54, 50, "#4d5866"); l.caja(13, y0 + 3, 51, 47, "#2b3038")
    for j in range(n):
        for i, c in enumerate(("#ffd84a", "#5acde1", "#d84848", "#7dff9a")): x, y = 18 + i * 9, y0 + 8 + j * 17; l.d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=rgb(c)); l.d.line([x, y + 3, x, y + 11], fill=rgb(c), width=2); l.d.line([x, y + 9, x + 3, y + 9], fill=rgb(c))
MAQUINAS = {"Desguace": (m_desguace, 3), "Almacen": (m_almacen, 2), "Armeria": (m_armeria, 2), "DepMunicion": (m_municion, 2), "DepMedico": (m_medico, 2), "Reactor": (m_reactor, 3), "Comunicaciones": (m_comunica, 3), "Taller": (m_taller, 1), "SoporteVital": (m_nucleo, 3), "Servos": (m_servos, 2), "CajaFuerte": (m_caja, 2), "Llavero": (m_llavero, 2)}
# ---------- Salidas y generador ----------
def salida(l, abierta):  # plataforma con franjas y flechas: el color de cada tipo lo pone el tinte de la instancia
    l.d.rounded_rectangle([1, 1, 62, 62], 6, fill=rgb("#24272e"), outline=rgb("#101216")); l.d.rounded_rectangle([4, 4, 59, 59], 5, outline=rgb("#8d95a3"), width=2)
    for i in range(-8, 64, 12):
        for a in (((i, 9), (i + 5, 9), (i + 9, 5), (i + 4, 5)), ((i, 58), (i + 5, 58), (i + 9, 54), (i + 4, 54))): l.d.polygon([(max(6, min(57, x)), y) for x, y in a], fill=rgb("#e8edf5" if abierta else "#5b6069"))
    c = "#ffffff" if abierta else "#565b65"
    for y in (18, 28, 38): l.d.polygon([(32, y - 4), (44, y + 6), (44, y + 11), (32, y + 1), (20, y + 11), (20, y + 6)], fill=rgb(c, 1 if y == 18 or not abierta else .85))
    for x, y in ((8, 12), (55, 12), (8, 51), (55, 51)): l.luz(x, y, "#ffffff" if abierta else "#3a3d44")
def generador(l, on):
    l.sombra(6, 46, 58, 62); l.caja(8, 18, 56, 54, "#7a6a2c"); l.caja(12, 10, 30, 20, "#5a5f6b"); l.tubo(24, 10, 24, 3, 34, 3, c="#6a7078"); [l.d.line([14, y, 30, y], fill=rgb("#2a2c33"), width=2) for y in (28, 33, 38, 43)]
    l.caja(35, 24, 52, 48, "#3a3d46"); l.d.rectangle([42, 29, 45, 43], fill=rgb("#14141a")); y = 29 if on else 39; l.d.rectangle([39, y, 48, y + 4], fill=rgb("#d84848" if not on else "#5fd06a"), outline=rgb("#14141a")); l.luz(48, 14, "#7dff9a" if on else "#ff5a4a", 2)
def terminal(l):  # poste con pantalla inclinada y antena: se distingue del generador de lejos
    l.sombra(12, 48, 52, 62); l.caja(18, 44, 46, 56, "#33363f"); l.caja(26, 32, 38, 46, "#4a505c"); l.tubo(46, 14, 46, 3, c="#8a93a0"); l.luz(46, 3, "#5acde1", 2); l.caja(12, 12, 52, 36, "#4a5563"); l.pantalla(16, 16, 48, 32, "#5acde1", 4); l.d.rectangle([36, 20, 44, 28], outline=rgb("#5acde1"))
# ---------- Muebles que se registran (fase 224): 32 x 32, cerrado y abierto. <Tipo> de DatosGame.Contenedores ----------
def _tirador(l, x, y): l.d.rectangle([x, y, x + 2, y + 1], fill=rgb("#d8c27a"))
def _hueco(l, x0, y0, x1, y1, *cosas):  # interior a la vista
    l.d.rectangle([x0, y0, x1, y1], fill=rgb("#0d0d11"))
    for i, c in enumerate(cosas): l.d.rectangle([x0 + 1 + i * 4, y1 - 3, x0 + 3 + i * 4, y1], fill=rgb(c))
def c_herramientas(l, a):
    l.sombra(4, 24, 28, 31); l.caja(5, 15, 27, 27, "#a83a32"); l.tubo(12, 14, 12, 10, 20, 10, 20, 14, c="#8a93a0", g=1)
    if a: _hueco(l, 7, 13, 25, 19, "#c3cad4", "#c98a3c", "#7f8f9f")
    else: l.d.rectangle([14, 17, 17, 20], fill=rgb("#d8c27a"))
def c_cajonera(l, a):
    l.sombra(3, 25, 29, 31); l.caja(4, 6, 28, 28, "#7a5a3a")
    for i, y in enumerate((9, 15, 21)):
        l.caja(6, y, 26, y + 5, "#9a7448"); _tirador(l, 15, y + 2)
        if a and i == 1: _hueco(l, 7, y, 25, y + 4, "#e6e0cc", "#5a7a96"); l.caja(6, y + 4, 26, y + 8, "#b08655"); _tirador(l, 15, y + 6)
def c_taquilla(l, a):
    l.sombra(6, 25, 26, 31); l.caja(8, 1, 24, 29, "#5d7288")
    if a: _hueco(l, 10, 4, 20, 26, "#c98a3c", "#6d8a4a"); l.d.line([10, 13, 20, 13], fill=rgb("#5d7288", .8)); l.caja(20, 3, 25, 28, "#7f97ae")
    else: [l.d.line([12, y, 20, y], fill=rgb("#2c3844")) for y in (5, 7, 9)]; _tirador(l, 19, 16)
def c_armario(l, a):
    l.sombra(1, 25, 31, 31); l.caja(2, 1, 30, 29, "#6b4a34")
    if a: _hueco(l, 5, 4, 27, 26, "#7a8ea6", "#a5763f", "#8a5a3a", "#6d8a4a"); l.d.line([5, 14, 27, 14], fill=rgb("#8a6246")); l.caja(1, 2, 5, 28, "#8a6246"); l.caja(27, 2, 31, 28, "#8a6246")
    else: l.caja(4, 3, 15, 27, "#8a6246"); l.caja(17, 3, 28, 27, "#8a6246"); _tirador(l, 12, 15); _tirador(l, 18, 15)
def c_nevera(l, a):
    l.sombra(5, 25, 27, 31); l.caja(6, 1, 26, 29, "#b9c3cf")
    if a: _hueco(l, 8, 11, 21, 27, "#d84848", "#5fd06a", "#e6b84a"); l.d.line([8, 19, 21, 19], fill=rgb("#8a93a0")); l.caja(21, 10, 27, 28, "#d5dde6")
    else: l.d.line([7, 10, 25, 10], fill=rgb("#6a7078")); l.d.line([22, 4, 22, 7], fill=rgb("#4a505c")); l.d.line([22, 13, 22, 19], fill=rgb("#4a505c"))
def c_papelera(l, a):
    l.sombra(7, 24, 25, 31); l.d.polygon([(9, 12), (23, 12), (21, 28), (11, 28)], fill=rgb("#5a5f6b"), outline=rgb("#14141a")); [l.d.line([x, 15, x + (1 if x < 16 else -1), 26], fill=rgb("#3a3d46")) for x in (12, 16, 20)]
    if a: _hueco(l, 10, 10, 22, 14, "#e6e0cc", "#a5763f")
    else: l.d.ellipse([8, 8, 24, 14], fill=rgb("#727987"), outline=rgb("#14141a"))
def c_petate(l, a):
    l.sombra(2, 22, 30, 30); l.d.rounded_rectangle([3, 13, 29, 27], 5, fill=rgb("#5c6b3c"), outline=rgb("#14141a")); [l.d.line([x, 14, x, 26], fill=rgb("#3e4a28"), width=2) for x in (10, 22)]; l.tubo(11, 13, 16, 8, 21, 13, c="#3e4a28", g=1)
    if a: _hueco(l, 8, 14, 24, 19, "#c98a3c", "#c3cad4", "#d84848")
def c_botiquin(l, a):  # de pared: sin sombra en el suelo
    l.caja(8, 9, 24, 24, "#d5dde6")
    if a: _hueco(l, 10, 11, 22, 22, "#5fd06a", "#d84848", "#e6e0cc"); l.caja(4, 9, 9, 24, "#eef2f6")
    else: l.d.rectangle([15, 12, 17, 21], fill=rgb("#d84848")); l.d.rectangle([11, 15, 21, 17], fill=rgb("#d84848"))
def c_alacena(l, a):
    l.caja(3, 8, 29, 24, "#7a5a3a")
    if a: _hueco(l, 6, 10, 26, 22, "#8a5a3a", "#4f7a96", "#e6b84a", "#6d8a4a"); l.caja(1, 8, 6, 24, "#9a7448"); l.caja(26, 8, 31, 24, "#9a7448")
    else: l.caja(5, 10, 15, 22, "#9a7448"); l.caja(17, 10, 27, 22, "#9a7448"); _tirador(l, 12, 18); _tirador(l, 18, 18)
def c_cuadro(l, a):
    l.tubo(16, 8, 16, 1, c="#6a7078", g=1); l.caja(7, 7, 25, 26, "#6a7078")
    if a: _hueco(l, 9, 9, 23, 24); [l.d.line([11 + i * 3, 10, 11 + i * 3, 23], fill=rgb(c)) for i, c in enumerate(("#d84848", "#e6b84a", "#4f9ad8", "#5fd06a"))]; l.caja(3, 7, 8, 26, "#8a93a0")
    else: l.d.polygon([(17, 10), (12, 18), (15, 18), (14, 23), (20, 15), (17, 15)], fill=rgb("#ffd84a"), outline=rgb("#14141a"))
# Fase 233
def c_expendedora(l, a):
    l.sombra(3, 25, 29, 31); l.caja(4, 1, 28, 29, "#a83a4a"); l.d.rectangle([7, 4, 19, 20], fill=rgb("#1d2a38")); [l.d.rectangle([8 + i * 4, y, 10 + i * 4, y + 3], fill=rgb(c)) for y in (5, 10, 15) for i, c in enumerate(("#e6b84a", "#5fd06a", "#4f9ad8"))]
    l.d.rectangle([22, 6, 25, 10], fill=rgb("#8fe0ff")); l.d.rectangle([22, 13, 25, 14], fill=rgb("#14141a"))
    if a: _hueco(l, 7, 22, 20, 27, "#e6b84a", "#d84848")
    else: l.d.rectangle([7, 23, 20, 26], fill=rgb("#2c1a20"))
def c_archivador(l, a):
    l.sombra(6, 25, 27, 31); l.caja(8, 2, 25, 29, "#7d8894")
    for i, y in enumerate((4, 12, 20)):
        l.caja(10, y, 23, y + 7, "#97a3b0"); l.d.rectangle([14, y + 1, 19, y + 2], fill=rgb("#e6e0cc")); _tirador(l, 16, y + 4)
        if a and i == 1: _hueco(l, 10, y, 23, y + 6, "#e6e0cc", "#d8c27a", "#e6e0cc"); l.caja(9, y + 6, 24, y + 12, "#a9b5c2"); _tirador(l, 16, y + 9)
def c_congelador(l, a):
    l.sombra(1, 24, 31, 31); l.caja(1, 8, 31, 28, "#c9d3de"); l.d.line([4, 24, 28, 24], fill=rgb("#4f9ad8"), width=2)
    if a: _hueco(l, 3, 10, 29, 20, "#d84848", "#8fe0ff", "#e6b84a", "#e6e0cc"); l.caja(1, 3, 31, 9, "#e4ebf2")
    else: l.caja(1, 7, 31, 14, "#e4ebf2"); _tirador(l, 16, 17)
def c_escritorio(l, a):
    l.sombra(1, 24, 31, 31); l.caja(1, 9, 31, 18, "#8a6246"); l.caja(2, 18, 11, 28, "#6b4a34"); l.caja(21, 18, 30, 28, "#6b4a34"); l.d.rectangle([12, 18, 20, 25], fill=rgb("#1a1412"))
    l.caja(5, 3, 14, 11, "#3a3d46"); l.d.rectangle([6, 4, 12, 8], fill=rgb("#2f6a58")); l.d.rectangle([19, 11, 26, 15], fill=rgb("#e6e0cc")); _tirador(l, 6, 22)
    if a: _hueco(l, 22, 19, 29, 24, "#e6e0cc", "#d8c27a"); l.caja(20, 24, 31, 30, "#8a6246")
    else: _tirador(l, 25, 22)
def c_carrito(l, a):
    l.sombra(3, 24, 29, 31); l.tubo(26, 12, 30, 6, c="#d84848", g=1); l.d.polygon([(3, 9), (27, 9), (24, 22), (6, 22)], fill=rgb("#3c434c"), outline=rgb("#14141a"))
    if a: _hueco(l, 6, 10, 24, 15, "#e6b84a", "#5fd06a", "#d84848")
    [l.d.line([x, 10, x + (1 if x < 15 else -1), 21], fill=rgb("#b9c3cf")) for x in range(6, 26, 4)]; [l.d.line([4, y, 26, y], fill=rgb("#b9c3cf")) for y in (9, 15, 21)]; [l.d.ellipse([x, 25, x + 4, 29], fill=rgb("#14141a")) for x in (7, 20)]
def c_contenedorbasura(l, a):
    l.sombra(0, 24, 31, 31); l.caja(1, 9, 30, 27, "#3e6b4a"); [l.d.line([x, 13, x, 25], fill=rgb("#2c4e36"), width=2) for x in (8, 15, 22)]
    if a: _hueco(l, 3, 9, 28, 16, "#a5763f", "#8a93a0", "#e6e0cc"); l.caja(1, 2, 30, 8, "#4d8259")
    else: l.caja(0, 6, 31, 12, "#4d8259")
def c_registradora(l, a):
    l.sombra(3, 24, 29, 31); l.caja(4, 14, 28, 28, "#5a5f6b"); l.caja(7, 9, 25, 16, "#727987"); l.caja(12, 2, 24, 9, "#3a3d46"); l.d.rectangle([14, 4, 22, 6], fill=rgb("#5fd06a")); [l.d.rectangle([9 + i * 4, 11, 11 + i * 4, 13], fill=rgb("#e6e0cc")) for i in range(4)]
    if a: _hueco(l, 6, 18, 26, 23, "#d8c27a", "#c98a3c", "#6d8a4a"); l.caja(3, 23, 29, 29, "#727987")
    else: _tirador(l, 16, 22)
def c_barril(l, a):
    l.sombra(6, 24, 26, 31); l.caja(8, 6, 24, 28, "#b0682c"); [l.d.line([8, y, 24, y], fill=rgb("#6a3c18"), width=2) for y in (13, 21)]
    l.d.ellipse([8, 2, 24, 10], fill=rgb("#14141a" if a else "#cc7e3a"), outline=rgb("#14141a"))
    if a: _hueco(l, 11, 4, 21, 8, "#c3cad4", "#8a93a0"); l.d.ellipse([1, 20, 11, 30], fill=rgb("#cc7e3a"), outline=rgb("#14141a"))
    else: l.d.rectangle([12, 15, 20, 19], fill=rgb("#e6b84a"))
def c_tronco(l, a):
    l.sombra(1, 23, 31, 31); l.d.rounded_rectangle([1, 11, 28, 27], 4, fill=rgb("#6b4a34"), outline=rgb("#14141a")); [l.d.line([4, y, 18, y], fill=rgb("#4e3524")) for y in (15, 19, 23)]; l.d.rectangle([5, 10, 13, 12], fill=rgb("#5c7a3c"))
    l.d.ellipse([18, 11, 30, 27], fill=rgb("#a5763f"), outline=rgb("#14141a")); l.d.ellipse([21, 14, 28, 24], fill=rgb("#1a1412"))
    if a: _hueco(l, 21, 16, 28, 22, "#d84848", "#c3cad4")
def c_buzon(l, a):
    l.sombra(9, 25, 23, 31); l.caja(14, 18, 18, 29, "#5a4030"); l.d.rounded_rectangle([6, 6, 26, 19], 4, fill=rgb("#3f5f8f"), outline=rgb("#14141a")); l.d.line([24, 8, 24, 2], fill=rgb("#d84848"), width=2)
    if a: _hueco(l, 8, 9, 20, 16, "#e6e0cc", "#e6e0cc"); l.caja(6, 17, 21, 22, "#5a7fb8")
    else: l.d.rectangle([9, 11, 19, 12], fill=rgb("#14141a"))
# Pasos entre mapas (fase 231): el objeto Portal con forma. EscaleraBaja es un hueco en el suelo (64 x 64); las demas van contra un muro al norte y sus 32 px de arriba lo tapan (64 x 96).
def grad(l, x0, y0, x1, y1, c, k0, k1):
    for y in range(y0, y1 + 1): l.d.line([x0, y, x1, y], fill=rgb(c, k0 + (k1 - k0) * (y - y0) / max(1, y1 - y0)))
def p_baja(l):
    l.d.rectangle([4, 2, 59, 61], fill=rgb("#0b0b10")); l.caja(2, 0, 61, 5, "#8a8674"); l.caja(2, 0, 7, 61, "#8a8674"); l.caja(56, 0, 61, 61, "#8a8674")
    for i in range(7):  # peldanos: el de abajo es el primero; cada uno, mas hondo y oscuro
        y = 54 - i * 7; k = 1.1 - i * .15; l.d.rectangle([9 + i, y, 54 - i, y + 6], fill=rgb("#7d7a6c", k)); l.d.line([9 + i, y + 6, 54 - i, y + 6], fill=rgb("#0b0b10")); l.d.line([9 + i, y, 54 - i, y], fill=rgb("#c2bd9e", k))
    l.tubo((10, 60), (15, 10), c="#a8a28a", g=2); l.tubo((53, 60), (48, 10), c="#a8a28a", g=2); l.luz(32, 9, "#ffb648", 1)
def p_sube(l):
    l.caja(4, 2, 59, 40, "#6e6a5c"); grad(l, 9, 6, 54, 40, "#ffe9a8", .95, .35)  # hueco con luz arriba
    for i in range(9):
        y = 88 - i * 7; m = i * 1.6; k = .72 + i * .05; l.d.rectangle([5 + m, y, 58 - m, y + 7], fill=rgb("#8d8976", k), outline=rgb("#14141a")); l.d.line([6 + m, y + 1, 57 - m, y + 1], fill=rgb("#d8d2b2", k))
    l.tubo((4, 92), (18, 26), c="#5d6470", g=3); l.tubo((59, 92), (45, 26), c="#5d6470", g=3); l.luz(32, 5, "#fff2c0", 2)
def p_ventana(l):
    l.d.polygon([(10, 38), (53, 38), (62, 92), (1, 92)], fill=(170, 205, 235, 46)); l.d.polygon([(18, 38), (45, 38), (51, 80), (12, 80)], fill=(200, 225, 245, 50))  # la luz de fuera, en el suelo
    l.caja(6, 1, 57, 37, "#74695a"); grad(l, 10, 5, 53, 32, "#a9c8dc", .75, 1.1)
    for x, h in ((12, 16), (20, 9), (27, 19), (37, 12), (45, 21)): l.d.rectangle([x, 32 - h, x + 6, 32], fill=rgb("#4c5c6c"))  # tejados al otro lado
    l.d.line([32, 5, 32, 13], fill=rgb("#3c342a"), width=3); l.d.line([10, 18, 17, 18], fill=rgb("#3c342a"), width=3)
    l.d.polygon([(10, 5), (22, 5), (10, 15)], fill=(235, 245, 255, 120)); l.d.polygon([(53, 5), (53, 20), (43, 5)], fill=(235, 245, 255, 120))
    l.caja(4, 33, 59, 39, "#8d8069"); l.sombra(14, 56, 50, 66); l.caja(17, 44, 47, 62, "#7a5f3e"); l.tapa(17, 42, 47, 50, "#7a5f3e"); l.d.line([22, 51, 22, 61], fill=rgb("#4a3824")); l.d.line([42, 51, 42, 61], fill=rgb("#4a3824"))
    for x, y in ((9, 48), (53, 52), (50, 70), (13, 72), (30, 78)): l.d.polygon([(x, y), (x + 4, y + 1), (x + 1, y + 4)], fill=(225, 240, 250, 210))
def p_tunel(l):
    l.d.ellipse([2, 0, 61, 62], fill=rgb("#77746c"), outline=rgb("#14141a")); l.d.rectangle([2, 31, 61, 64], fill=rgb("#77746c")); l.d.line([2, 31, 2, 64], fill=rgb("#14141a")); l.d.line([61, 31, 61, 64], fill=rgb("#14141a"))
    for i in range(9):  # anillos hacia el fondo
        k = max(.05, .75 - i * .09); l.d.ellipse([8 + i * 2.4, 6 + i * 2.6, 55 - i * 2.4, 58 - i * .8], fill=rgb("#5b574e", k)); l.d.rectangle([8 + i * 2.4, 32 + i * .8, 55 - i * 2.4, 64 - i * 1.6], fill=rgb("#5b574e", k))
    for x in (14, 32, 49): l.d.line([x, 1 + abs(x - 32) // 3, x, 6 + abs(x - 32) // 3], fill=rgb("#4a473f"))
    l.d.line([26, 92, 30, 48], fill=rgb("#8a8f96"), width=2); l.d.line([38, 92, 34, 48], fill=rgb("#8a8f96"), width=2)
    for i in range(6): l.d.rectangle([22 + i * 1.3, 88 - i * 7, 42 - i * 1.3, 90 - i * 7], fill=rgb("#4d3c2a", 1.2 - i * .12))
    for x, y, r in ((6, 66, 5), (55, 67, 6), (12, 74, 3), (50, 78, 3), (58, 58, 4)): l.d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=rgb("#6a665c"), outline=rgb("#26241f"))
    l.luz(32, 9, "#ff5a48", 2)
PORTALES = {"EscaleraBaja": p_baja, "EscaleraSube": p_sube, "Ventana": p_ventana, "Tunel": p_tunel}
def portal(p, ruta, forma, pinta, rehacer):
    alto = 64 if forma == "EscaleraBaja" else 96; pon(p, ruta, "Portal", "Paso_" + forma, "pasos", pinta, rehacer, alto)
    a = next(a for a in next(x for x in p["objects"] if x["name"] == "Portal")["animations"] if a["name"] == forma)["directions"][0]["sprites"][0]; y = alto - 64
    a.update(hasCustomCollisionMask=True, originPoint={"name": "origine", "x": 0, "y": y}, centerPoint={"automatic": False, "name": "centre", "x": 32, "y": y + 32}, customCollisionMask=[[{"x": q[0], "y": q[1]} for q in ((0, y), (64, y), (64, alto), (0, alto))]])
MUEBLES = {"CajaHerramientas": c_herramientas, "Cajonera": c_cajonera, "Taquilla": c_taquilla, "Armario": c_armario, "Nevera": c_nevera, "Papelera": c_papelera, "Petate": c_petate, "BotiquinPared": c_botiquin, "ArmarioPared": c_alacena, "CuadroElectrico": c_cuadro,
    "Expendedora": c_expendedora, "Archivador": c_archivador, "Congelador": c_congelador, "Escritorio": c_escritorio, "Carrito": c_carrito, "ContenedorBasura": c_contenedorbasura, "CajaRegistradora": c_registradora, "Barril": c_barril, "TroncoHueco": c_tronco, "Buzon": c_buzon}
def mueble(p, ruta, tipo, pinta, rehacer):  # animacion con el nombre del tipo y dos fotogramas, copiada de Caja (origen y mascara)
    o = next(x for x in p["objects"] if x["name"] == "Contenedor"); fs = []
    for i in (0, 1):
        rec = "Caja_%s%d.png" % (tipo, i); f = "assets/mundo/cajas/" + rec; real = os.path.join(os.path.dirname(os.path.abspath(ruta)), f); fs.append(rec)
        if rehacer or not os.path.exists(real): l = L(32, 32); pinta(l, i); l.im.save(real)
        if not any(x["name"] == rec for x in p["resources"]["resources"]): p["resources"]["resources"].append({"file": f, "kind": "image", "metadata": "", "name": rec, "smoothed": False, "userAdded": True})
    if any(a["name"] == tipo for a in o["animations"]): return
    a = copy.deepcopy(next(a for a in o["animations"] if a["name"] == "Caja")); a["name"] = tipo
    for s, rec in zip(a["directions"][0]["sprites"], fs): s["image"] = rec
    o["animations"].append(a)
def pon(p, ruta, objeto, nombre, carpeta, pinta, rehacer, alto=64):
    f = "assets/mundo/%s/%s.png" % (carpeta, nombre); real = os.path.join(os.path.dirname(os.path.abspath(ruta)), f); rec = nombre + ".png"; o = next(x for x in p["objects"] if x["name"] == objeto); an = nombre.split("_", 1)[1]
    if rehacer or not os.path.exists(real): os.makedirs(os.path.dirname(real), exist_ok=True); l = L(64, alto); pinta(l); l.im.save(real)
    if not any(x["name"] == rec for x in p["resources"]["resources"]): p["resources"]["resources"].append({"file": f, "kind": "image", "metadata": "", "name": rec, "smoothed": False, "userAdded": True})
    if any(a["name"] == an for a in o["animations"]): return
    o["animations"].append({"name": an, "useMultipleDirections": False, "directions": [{"looping": False, "timeBetweenFrames": 0.08, "sprites": [{"hasCustomCollisionMask": False, "image": rec, "points": [], "originPoint": {"name": "origine", "x": 0, "y": 0}, "centerPoint": {"automatic": True, "name": "centre", "x": 0, "y": 0}, "customCollisionMask": []}]}]})
def niebla(real, n=512):  # nubes que se repiten sin costura: ruido hecho con ondas que caben enteras en el dibujo
    import numpy as np
    r = np.random.default_rng(7); f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); f[0, 0] = 1; e = f ** -1.7 * (f <= 40); e[0, 0] = 0
    x = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * e).real; x = np.clip((x - np.percentile(x, 15)) / (np.percentile(x, 98) - np.percentile(x, 15)), 0, 1)
    a = np.full((n, n, 4), 255, "u1"); a[..., 3] = (x * 63).astype("u1") * 4; os.makedirs(os.path.dirname(real), exist_ok=True); Image.fromarray(a).save(real, optimize=True)
def todo(p, ruta, rehacer=False):
    f = os.path.join(os.path.dirname(os.path.abspath(ruta)), "assets/efectos/Niebla.png")
    if rehacer or not os.path.exists(f): niebla(f)
    if not any(x["name"] == "Niebla.png" for x in p["resources"]["resources"]): p["resources"]["resources"].append({"file": "assets/efectos/Niebla.png", "kind": "image", "metadata": "", "name": "Niebla.png", "smoothed": True, "userAdded": True})
    for n, a in (("Cerrada", 0), ("Abierta", 1)): pon(p, ruta, "PuntoExtraccion", "Salida_" + n, "salidas", lambda l, a=a: salida(l, a), rehacer)
    for n, a in (("Apagado", 0), ("Encendido", 1)): pon(p, ruta, "Interruptor", "Generador_" + n, "salidas", lambda l, a=a: generador(l, a), rehacer)
    pon(p, ruta, "Terminal", "Sector_Terminal", "salidas", terminal, rehacer)
    for k, f in PORTALES.items(): portal(p, ruta, k, f, rehacer)
    for k, f in MUEBLES.items(): mueble(p, ruta, k, f, rehacer)
    if next(x for x in p["objects"] if x["name"] == "Instalacion"):
        pon(p, ruta, "Instalacion", "Maquina_Base", "maquinas", lambda l: m_base(l, 0), rehacer)
        for k, (f, n) in MAQUINAS.items():
            for i in range(1, n + 1): pon(p, ruta, "Instalacion", "Maquina_%s%d" % (k, i), "maquinas", lambda l, f=f, i=i: f(l, i), rehacer)
        ico = next(x for x in p["objects"] if x["name"] == "UI_Inv_Icono")["animations"]  # el mismo dibujo en la ficha del modulo
        for a in next(x for x in p["objects"] if x["name"] == "Instalacion")["animations"]:
            if a["name"] != "Base" and not any(q["name"] == "Maquina_" + a["name"] for q in ico): ico.append({**copy.deepcopy(a), "name": "Maquina_" + a["name"]})
if __name__ == "__main__":
    ruta = sys.argv[1]; p = cargar(ruta); todo(p, ruta, "--rehacer" in sys.argv); guardar_validado(p, ruta); print("dibujos puestos")
