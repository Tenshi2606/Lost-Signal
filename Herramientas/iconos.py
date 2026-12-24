"""Dibujos provisionales de los objetos (fase 145, ADR-083). Le pone uno a cada objeto que no tenga Icono; los que ya tienen no se tocan.
Uso:  python3 Herramientas/iconos.py proyecto.json [--rehacer]      (necesita Pillow: pip install pillow; cierra GDevelop antes)
- Un plano (Tipo "plano") es una hoja azul con el dibujo de lo que enseña a fabricar.
- El dibujo sale de DIBUJO[<Id del objeto>] = (figura, color). Si no esta en la lista, de TIPO[<Tipo>].
- Crea assets/iconos/<Id>.png, su recurso, su animacion en UI_Inv_Icono (inventario) e ItemRecolectable (suelo) y escribe Items.<Id>.Icono.
- Dibujo definitivo: pinta encima del PNG con el mismo nombre (32 px por casilla) y no hace falta nada mas. No uses --rehacer despues: vuelve a pintar los de la lista.
Una figura es una lista de trazos en una cuadricula de 16x16: (forma, coordenadas, tono). Formas: r rectangulo, e elipse, p poligono, l linea. Tonos: a color, b oscuro, c claro, w blanco, k negro."""
import sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
from PIL import Image, ImageDraw, ImageFilter
F = {
 "libro": [("r", (3, 2, 13, 14), "a"), ("r", (3, 2, 5, 14), "b"), ("r", (7, 5, 11, 7), "c"), ("l", (6, 13, 13, 13), "w")],
 "papel": [("p", (4, 2, 10, 2, 13, 5, 13, 14, 4, 14), "w"), ("l", (6, 6, 11, 6), "a"), ("l", (6, 8, 11, 8), "a"), ("l", (6, 10, 9, 10), "a")],
 "plano": [("r", (2, 4, 14, 13), "a"), ("l", (4, 6, 12, 6), "w"), ("l", (4, 6, 4, 11), "w"), ("e", (7, 7, 11, 11), "a", "w")],
 "foto": [("r", (2, 3, 14, 13), "a"), ("r", (4, 5, 12, 11), "c"), ("p", (4, 11, 7, 7, 9, 9, 10, 8, 12, 11), "b")],
 "disco": [("r", (3, 3, 13, 13), "a"), ("r", (5, 3, 11, 7), "c"), ("r", (9, 4, 10, 6), "k"), ("r", (5, 9, 11, 13), "w")],
 "placa": [("r", (2, 4, 14, 12), "a"), ("r", (6, 6, 10, 10), "k"), ("l", (3, 6, 6, 6), "c"), ("l", (3, 10, 6, 10), "c"), ("l", (10, 8, 13, 8), "c")],
 "tornillo": [("p", (5, 2, 11, 2, 12, 5, 4, 5), "c"), ("r", (7, 5, 9, 14), "a"), ("l", (6, 7, 10, 8), "b"), ("l", (6, 10, 10, 11), "b")],
 "cable": [("e", (2, 3, 12, 13), "a", "a", 2), ("e", (5, 6, 9, 10), "b", "b", 1), ("l", (11, 9, 14, 14), "a", 2), ("r", (13, 13, 15, 15), "c")],
 "bote": [("r", (5, 4, 11, 14), "a"), ("r", (6, 2, 10, 4), "b"), ("r", (5, 7, 11, 10), "w")],
 "pila": [("r", (4, 4, 12, 15), "a"), ("r", (6, 2, 10, 4), "c"), ("p", (9, 5, 6, 10, 8, 10, 7, 14, 10, 9, 8, 9), "w")],
 "cruz": [("r", (2, 4, 14, 13), "a"), ("r", (6, 2, 10, 4), "b"), ("r", (7, 5, 9, 12), "w"), ("r", (4, 7, 12, 9), "w")],
 "rollo": [("e", (2, 2, 14, 14), "a"), ("e", (5, 5, 11, 11), "b"), ("e", (6, 6, 10, 10), "k")],
 "chaleco": [("p", (3, 2, 6, 2, 8, 5, 10, 2, 13, 2, 14, 7, 12, 8, 12, 14, 4, 14, 4, 8, 2, 7), "a"), ("r", (5, 8, 7, 11), "c"), ("r", (9, 8, 11, 11), "c")],
 "mochila": [("r", (3, 4, 13, 14), "a"), ("e", (6, 1, 10, 5), "b", "b", 1), ("r", (5, 9, 11, 13), "b"), ("l", (3, 7, 13, 7), "c")],
 "tele": [("r", (2, 4, 14, 13), "a"), ("r", (4, 6, 10, 11), "c"), ("r", (12, 6, 13, 7), "w"), ("l", (6, 4, 4, 1), "b"), ("l", (9, 4, 12, 1), "b")],
 "brazo": [("e", (2, 9, 7, 14), "b"), ("l", (4, 11, 10, 6), "a", 3), ("e", (8, 3, 13, 8), "c"), ("l", (11, 4, 14, 2), "a", 1), ("l", (12, 6, 15, 6), "a", 1)],
 "chapa": [("p", (3, 2, 13, 2, 14, 8, 8, 15, 2, 8), "a"), ("p", (8, 4, 12, 4, 12, 8, 8, 12), "c")],
 "pierna": [("l", (5, 2, 8, 8), "a", 3), ("l", (8, 8, 6, 13), "c", 2), ("r", (5, 13, 12, 15), "b"), ("e", (6, 6, 10, 10), "b")],
 "engranaje": [("e", (3, 3, 13, 13), "a"), ("r", (7, 1, 9, 15), "a"), ("r", (1, 7, 15, 9), "a"), ("e", (6, 6, 10, 10), "k")],
 "mira": [("r", (2, 6, 14, 11), "a"), ("r", (5, 11, 11, 13), "b"), ("e", (11, 5, 15, 12), "c"), ("r", (6, 4, 9, 6), "b")],
 "tubo": [("r", (2, 6, 14, 10), "a"), ("r", (12, 5, 14, 11), "b"), ("l", (4, 7, 11, 7), "c")],
 "freno": [("r", (3, 5, 13, 11), "a"), ("r", (5, 5, 6, 11), "k"), ("r", (8, 5, 9, 11), "k"), ("r", (11, 5, 12, 11), "k")],
 "cargador": [("p", (5, 2, 11, 2, 12, 14, 6, 14), "a"), ("l", (6, 5, 11, 5), "b"), ("l", (6, 8, 11, 8), "b"), ("l", (6, 11, 11, 11), "b"), ("r", (6, 1, 10, 2), "c")],
 "tambor": [("e", (2, 4, 14, 16), "a"), ("e", (5, 7, 11, 13), "b"), ("r", (6, 1, 10, 5), "c")],
 "culata": [("p", (2, 5, 13, 5, 14, 13, 10, 13, 8, 8, 2, 8), "a"), ("r", (13, 4, 15, 14), "b")],
 "nucleo": [("p", (8, 1, 14, 5, 14, 11, 8, 15, 2, 11, 2, 5), "b"), ("p", (8, 3, 12, 6, 12, 10, 8, 13, 4, 10, 4, 6), "a"), ("e", (6, 6, 10, 10), "w")],
 "granada": [("e", (3, 5, 13, 15), "a"), ("r", (6, 2, 10, 5), "b"), ("l", (10, 3, 13, 6), "c"), ("l", (4, 10, 12, 10), "b"), ("l", (8, 6, 8, 14), "b")],
 "balas": [("p", (3, 6, 4, 3, 5, 3, 6, 6, 6, 14, 3, 14), "a"), ("p", (7, 6, 8, 3, 9, 3, 10, 6, 10, 14, 7, 14), "a"), ("p", (11, 6, 12, 3, 13, 3, 14, 6, 14, 14, 11, 14), "a"), ("l", (3, 7, 13, 7), "b"), ("l", (3, 13, 13, 13), "c")],
 "cartucho": [("r", (3, 3, 7, 14), "a"), ("r", (9, 3, 13, 14), "a"), ("r", (3, 11, 7, 14), "c"), ("r", (9, 11, 13, 14), "c")],
 "cohete": [("p", (8, 1, 11, 5, 11, 12, 5, 12, 5, 5), "a"), ("p", (5, 9, 2, 14, 5, 13), "b"), ("p", (11, 9, 14, 14, 11, 13), "b"), ("p", (6, 12, 10, 12, 8, 15), "c")],
 "orbe": [("p", (8, 1, 12, 6, 10, 14, 5, 13, 3, 7), "a"), ("p", (8, 1, 8, 8, 3, 7), "c"), ("p", (8, 8, 12, 6, 10, 14), "b")],
 "chatarra": [("p", (2, 9, 6, 5, 10, 8, 8, 13, 3, 13), "a"), ("p", (8, 4, 13, 3, 14, 9, 10, 8), "b"), ("e", (9, 9, 14, 14), "c"), ("e", (11, 11, 12, 12), "k")],
 "reloj": [("e", (3, 4, 13, 14), "a"), ("e", (5, 6, 11, 12), "w"), ("r", (7, 1, 9, 4), "b"), ("l", (8, 9, 8, 7), "k"), ("l", (8, 9, 10, 9), "k")],
 "taza": [("r", (3, 5, 11, 14), "a"), ("e", (9, 6, 14, 12), "a", "a", 1), ("r", (4, 5, 10, 6), "k"), ("l", (6, 3, 6, 1), "w"), ("l", (9, 3, 9, 1), "w")],
 "llave": [("e", (2, 2, 9, 9), "a", "a", 2), ("l", (8, 8, 14, 14), "a", 2), ("l", (11, 13, 13, 11), "a", 1)],
 "destornillador": [("p", (2, 11, 5, 14, 9, 9, 7, 7), "a"), ("l", (8, 8, 14, 2), "c", 1)],
 "medalla": [("p", (4, 1, 7, 1, 9, 7, 7, 8), "b"), ("p", (12, 1, 9, 1, 7, 7, 9, 8), "c"), ("e", (4, 6, 12, 14), "a"), ("e", (6, 8, 10, 12), "w")],
 "casete": [("r", (1, 4, 15, 13), "a"), ("r", (3, 6, 13, 9), "w"), ("e", (4, 6, 7, 9), "k"), ("e", (9, 6, 12, 9), "k"), ("r", (4, 11, 12, 13), "b")],
 "radio": [("r", (3, 5, 13, 15), "a"), ("l", (11, 5, 13, 1), "b"), ("r", (5, 7, 11, 9), "c"), ("e", (5, 10, 9, 14), "k")],
 "termometro": [("r", (7, 2, 9, 11), "w"), ("e", (5, 10, 11, 15), "a"), ("r", (7, 6, 9, 11), "a")],
 "microscopio": [("r", (3, 13, 13, 15), "b"), ("l", (6, 3, 9, 9), "a", 3), ("e", (6, 6, 13, 13), "b", "b", 1), ("r", (4, 11, 9, 12), "c")],
 "tarjeta": [("r", (1, 4, 15, 12), "a"), ("r", (1, 6, 15, 7), "k"), ("r", (3, 9, 7, 10), "w")],
 "lata": [("r", (4, 3, 12, 14), "a"), ("e", (4, 1, 12, 5), "c"), ("r", (4, 7, 12, 11), "w")],
 "celda": [("r", (4, 2, 12, 14), "b"), ("r", (6, 4, 10, 12), "a"), ("r", (4, 1, 12, 3), "c"), ("r", (4, 13, 12, 15), "c")],
 "radar": [("e", (1, 1, 15, 15), "b"), ("e", (3, 3, 13, 13), "k", "a", 1), ("p", (8, 8, 12, 4, 13, 8), "a"), ("e", (5, 9, 7, 11), "w")],
 "flecha": [("r", (3, 2, 13, 14), "b"), ("p", (8, 3, 12, 9, 9, 9, 9, 13, 7, 13, 7, 9, 4, 9), "a")],
 "jeringa": [("r", (6, 4, 10, 12), "a"), ("r", (5, 2, 11, 4), "b"), ("l", (8, 12, 8, 15), "w"), ("r", (7, 5, 9, 8), "w")],
 "suela": [("p", (3, 3, 6, 1, 9, 3, 9, 7, 8, 10, 8, 14, 4, 14, 4, 9), "a"), ("l", (4, 5, 8, 5), "b"), ("l", (5, 12, 8, 12), "b"), ("p", (11, 4, 14, 3, 14, 13, 11, 13), "c")],
 "guante": [("r", (4, 7, 12, 14), "a"), ("r", (4, 2, 5, 8), "a"), ("r", (7, 1, 8, 8), "a"), ("r", (10, 2, 11, 8), "a"), ("l", (13, 7, 12, 10), "a", 2), ("r", (4, 13, 12, 15), "b")],
 "casco": [("e", (2, 2, 14, 14), "a"), ("r", (2, 9, 14, 14), "a"), ("r", (4, 6, 12, 10), "k"), ("r", (5, 7, 8, 8), "c")],
 "piernas": [("r", (4, 1, 7, 8), "a"), ("r", (4, 9, 7, 12), "a"), ("r", (2, 12, 7, 15), "a"), ("r", (9, 1, 12, 8), "a"), ("r", (9, 9, 12, 12), "a"), ("r", (9, 12, 14, 15), "a")],
 "fusil": [("r", (1, 6, 11, 9), "a"), ("r", (11, 6, 15, 7), "a"), ("p", (0, 6, 3, 6, 3, 10, 0, 12), "a"), ("p", (4, 9, 6, 9, 5, 13, 3, 13), "a"), ("p", (8, 9, 10, 9, 11, 13, 9, 13), "a"), ("r", (5, 4, 9, 6), "a")],
 "estrella": [("p", (8, 1, 10, 6, 15, 6, 11, 9, 13, 14, 8, 11, 3, 14, 5, 9, 1, 6, 6, 6), "a")],
}
TIPO = {"arma": ("tubo", "#8a9a80"), "municion": ("balas", "#d8b060"), "reparacion": ("cruz", "#4f9e62"), "arrojadizo": ("granada", "#8a7040"), "pieza": ("chapa", "#5f86ad"), "complemento": ("engranaje", "#b08a58"),
        "accesorio": ("tubo", "#96709e"), "mochila": ("mochila", "#8a7048"), "material": ("tornillo", "#8c8c94"), "valor": ("orbe", "#b06a9c"), "moneda": ("orbe", "#e0c050"), "llave": ("tarjeta", "#6a86c8"), "mejora": ("estrella", "#58b0c0")}
DIBUJO = {
 "LlaveArchivo": ("llave", "#d8b84a"), "LlaveDeposito": ("llave", "#7fb06a"), "TarjetaRoja": ("tarjeta", "#c84038"),
 "Municion_9mm": ("balas", "#d8b060"), "Municion_556": ("balas", "#7fae5c"), "Municion_762": ("balas", "#c0673f"), "Municion_12g": ("cartucho", "#c24a40"), "Municion_Cohete": ("cohete", "#7f8f5a"),
 "Cinta": ("rollo", "#c9c4b4"), "KitReparacion": ("cruz", "#4f9e62"), "PantallaRepuesto": ("cruz", "#4a86c0"), "PlacaBlindaje": ("chapa", "#8d9aa8"), "Bateria": ("pila", "#d08a30"), "SelladorIndustrial": ("rollo", "#e08a3c"), "CeldaRapida": ("pila", "#40b0c8"), "NanoPasta": ("bote", "#7a68c8"),
 "Municion_Energia": ("celda", "#3fd8ff"), "CristalEnergia": ("orbe", "#3fd8ff"), "FragmentoAnomalo": ("orbe", "#e02848"),
 "Chatarra": ("chatarra", "#8f7f6c"), "Componentes": ("engranaje", "#9aa0a8"), "Cables": ("cable", "#c8503c"), "Tornillos": ("tornillo", "#a8a8b0"), "PlacaCircuito": ("placa", "#3f8f56"), "LenteOptica": ("rollo", "#8cc8e0"), "Polvora": ("bote", "#5c5450"), "Refrigerante": ("bote", "#4a9ad0"), "Aceite": ("bote", "#c0a030"), "AleacionLigera": ("chapa", "#b8c4d0"),
 "DiscoDatos": ("disco", "#4f6fb0"), "DiscoMaestro": ("disco", "#d0a030"), "Diario": ("libro", "#a05a3a"), "LibroCuentas": ("libro", "#4f8a5a"), "LibroManual": ("libro", "#4a78b0"), "LibroNovela": ("libro", "#b04a5a"), "LibroAnatomia": ("libro", "#e0dcd0"), "Boligrafo": ("destornillador", "#3a62c0"), "TazaCafe": ("taza", "#c8b8a0"), "RelojBolsillo": ("reloj", "#d0a848"), "FotoEnmarcada": ("foto", "#8a6038"),
 "Termometro": ("termometro", "#c84038"), "Microscopio": ("microscopio", "#a8b0b8"), "MuestraSellada": ("bote", "#50c070"), "Destornillador": ("destornillador", "#d0803a"), "Multimetro": ("radio", "#d8b030"), "PlanoMotor": ("plano", "#3a64a8"), "CeldaReactor": ("celda", "#50e0c0"),
 "InsigniaGuardia": ("chapa", "#d0b050"), "MiraRota": ("mira", "#6a6a70"), "Medalla": ("medalla", "#d8b040"), "CodigosArmeria": ("papel", "#b04038"), "LataSellada": ("lata", "#b05038"), "RadioPortatil": ("radio", "#6c7f60"), "Casete": ("casete", "#c07838"), "Llavero": ("llave", "#c0a050"), "FiguraTele": ("tele", "#d0a040"),
 "BlindajePantalla": ("tele", "#5f86ad"), "BrazosReforzados": ("brazo", "#5f86ad"), "ActuadoresPrecision": ("brazo", "#60b0a0"), "ServosCarga": ("pierna", "#a08050"), "ChasisReforzado": ("chapa", "#5f86ad"), "PlacaTitanio": ("chapa", "#d0d8e0"), "ChalecoLigero": ("chaleco", "#7a9a6a"), "ChalecoEstandar": ("chaleco", "#5a7898"), "ChalecoPesado": ("chaleco", "#585c68"),
 "FiltroSellante": ("rollo", "#5fa890"), "DisipadorImpacto": ("celda", "#c07848"), "NucleoLigero": ("nucleo", "#60c8e8"), "BobinaRecarga": ("cable", "#d09a40"), "PlacaCeramica": ("chapa", "#e0d0b0"),
 "Compensador": ("freno", "#7a7f88"), "Silenciador": ("tubo", "#45484f"), "CanonLargo": ("tubo", "#8f949c"), "MiraHolo": ("mira", "#58788f"), "MiraLarga": ("mira", "#4a5a48"), "CargadorAmpliado": ("cargador", "#707680"), "CargadorRapido": ("cargador", "#c08a40"), "CargadorTambor": ("tambor", "#707680"), "CulataTactica": ("culata", "#5a5f58"), "CulataPesada": ("culata", "#7f5f40"),
 "NucleoPulso": ("nucleo", "#5a9cf0"), "NucleoExplosivo": ("nucleo", "#f07038"), "NucleoAutomatico": ("nucleo", "#e8c840"), "NucleoPerforante": ("nucleo", "#a868e0"), "NucleoCritico": ("nucleo", "#e84858"),
 "RadarPulso": ("radar", "#ff5a4a"), "LocalizadorSalidas": ("flecha", "#78ffa0"), "DetectorRecursos": ("radar", "#ffc850"), "InyectorEmergencia": ("jeringa", "#e05a50"), "SuelasGoma": ("suela", "#5a6470"), "Condensador": ("pila", "#8a70e0"),
 "GuanteSaqueo": ("guante", "#b08a50"), "Decodificador": ("radio", "#6070c8"), "VisorTactico": ("mira", "#4aa0b0"), "CascoSellado": ("casco", "#5f86ad"), "BrazosAsalto": ("brazo", "#c86a48"), "PiernasCarrera": ("pierna", "#50b0d8"), "PiernasBlindadas": ("pierna", "#7a8a9c"), "ChalecoCarga": ("chaleco", "#9a8050"),
 "Granada": ("granada", "#6f7f4a"), "GranadaPulso": ("granada", "#4a7fc8"), "MochilaPequena": ("mochila", "#9a8058"), "MochilaMediana": ("mochila", "#6f7f4a"), "MochilaGrande": ("mochila", "#54606c"),
}
# Silueta de cada hueco vacio del inventario (fase 203): Jugador.Equipo.<Hueco>.Icono = "Hueco_<figura>"; figura = (dibujo, ancho y alto en casillas)
HUECOS = {"Fusil": ("fusil", 4, 2), "Cabeza": ("tele", 2, 2), "Torso": ("chaleco", 2, 2), "Brazos": ("guante", 2, 2), "Piernas": ("piernas", 2, 2), "Mochila": ("mochila", 2, 2), "Complemento": ("engranaje", 2, 2)}
ROBOT = {"Cabeza": ("casco", 2, 2), "Torso": ("chapa", 2, 2), "Brazos": ("brazo", 2, 2), "Piernas": ("pierna", 2, 2)} # lo mismo en los restos de un enemigo (Jugador.Equipo.<Hueco>.Cuerpo): no llevan una tele
def rgb(h, k=1.0): return tuple(max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5)) + (255,)
def pinta(fig, color, w, h):
    im = Image.new("RGBA", (32 * w, 32 * h)); d = ImageDraw.Draw(im); lado = 30 * min(w, h); k = lado / 16; ox, oy = (32 * w - lado) / 2, (32 * h - lado) / 2
    tono = {"a": rgb(color), "b": rgb(color, 0.6), "c": rgb(color, 1.4), "w": (236, 232, 220, 255), "k": (28, 28, 34, 255)}
    for t in F[fig]:
        q = [(ox if i % 2 == 0 else oy) + v * k for i, v in enumerate(t[1])]; c = tono[t[2]]
        if t[0] == "r": d.rectangle(q, fill=c)
        elif t[0] == "p": d.polygon(q, fill=c)
        elif t[0] == "l": d.line(q, fill=c, width=max(1, round((t[3] if len(t) > 3 else 0.6) * k)))
        elif len(t) > 3: d.ellipse(q, outline=tono[t[3]], width=max(1, round((t[4] if len(t) > 4 else 0.6) * k)))
        else: d.ellipse(q, fill=c)
    borde = Image.new("RGBA", im.size, (12, 12, 16, 255)); borde.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    borde.alpha_composite(im); return borde
def silueta(fig, w, h):
    im = pinta(fig, "#8c92a2", w, h); im.putalpha(im.getchannel("A").point(lambda v: v // 2)); return im
def alta(p, f, n, objetos):
    """Recurso y animacion n con la imagen f en cada objeto."""
    rec = p["resources"]["resources"]
    if not any(r["name"] == f for r in rec): rec.append({"file": f, "kind": "image", "metadata": "", "name": f, "smoothed": False, "userAdded": False})
    for o in objetos:
        an = next(x for x in p["objects"] if x["name"] == o)["animations"]
        if not any(a["name"] == n for a in an): a = copy.deepcopy(an[0]); a["name"] = n; a["directions"][0]["sprites"][0]["image"] = f; an.append(a)
def plano(foto):
    """Hoja azul con cuadricula y la silueta en blanco de lo que se fabrica."""
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im); d.rectangle([2, 3, 29, 28], fill=(38, 78, 148, 255), outline=(150, 190, 240, 255)); [d.line([v, 4, v, 27], fill=(62, 104, 176, 255)) for v in range(7, 29, 5)]; [d.line([3, v, 28, v], fill=(62, 104, 176, 255)) for v in range(8, 28, 5)]
    foto = foto.crop(foto.getbbox()); k = min(20 / foto.width, 18 / foto.height); foto = foto.resize((max(1, round(foto.width * k)), max(1, round(foto.height * k)))); g = foto.convert("L").point(lambda v: 150 + v * 105 // 255)
    im.paste(Image.merge("RGB", (g, g, g)), (16 - foto.width // 2, 16 - foto.height // 2), foto.getchannel("A").point(lambda v: v * 9 // 10)); d.polygon([(23, 28), (29, 22), (29, 28)], fill=(200, 220, 245, 255)); return im
def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    ruta, raiz = sys.argv[1], os.path.dirname(os.path.abspath(sys.argv[1])); p = cargar(ruta); items = child(gvar(p, "DatosGame"), "Items"); rec = p["resources"]["resources"]; n = 0
    for it in items["children"]:
        d = to_py(it); k = it["name"]; f = "assets/iconos/%s.png" % k
        if d.get("Icono") and not ("--rehacer" in sys.argv and d["Icono"] == k and k in DIBUJO): continue
        if d["Tipo"] == "plano":
            res = next(to_py(q)["Resultado"] for q in child(gvar(p, "DatosGame"), "Recetas")["children"] if k in to_py(q).get("Requiere", [])); an = next(a for a in next(x for x in p["objects"] if x["name"] == "UI_Inv_Icono")["animations"] if a["name"] == to_py(child(items, res))["Icono"])
            im = plano(Image.open(os.path.join(raiz, next(r["file"] for r in rec if r["name"] == an["directions"][0]["sprites"][0]["image"]))).convert("RGBA"))
        else: im = pinta(*(DIBUJO.get(k) or TIPO[d["Tipo"]]), d["Ancho"], d["Alto"])
        im.save(os.path.join(raiz, f)); n += 1
        alta(p, f, k, ("UI_Inv_Icono", "ItemRecolectable"))
        setchild(it, "Icono", k)
    for k, q in [("Hueco_" + k, q) for k, q in HUECOS.items()] + [("Robot_" + k, q) for k, q in ROBOT.items()]:
        f = "assets/iconos/%s.png" % k
        if not os.path.exists(os.path.join(raiz, f)): silueta(*q).save(os.path.join(raiz, f)); n += 1
        alta(p, f, k, ("UI_Inv_Icono",))
    guardar(p, ruta); print("%d dibujos puestos" % n)
if __name__ == "__main__": main()
