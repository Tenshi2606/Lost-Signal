"""Generador del mapa 'Mina' (plantilla para mapas nuevos: copia este archivo y cambia los datos; aplicalo con nuevo_mapa.py).
Mapa grande (64x44 tiles de 32 px, origen 0,0). Se entra por el Portal del patio de la Gasolinera.
Capas: Suelos (Tilemap.png), Colisiones (Tilemaps.png: roca = 17/42, escombro 43), Decoraciones (51).
Seis camaras (3 columnas x 2 filas) unidas por pasos de 3-4 tiles (el pathfinding no pasa por huecos de 1):
  ENTRADA (NO, portal)  | GALERIA (N, guardias)     | POZO (NE, extraccion Pozo)
  TUNELES (SO, zona 1)  | ALMACEN (S, jefe, rica)   | ASCENSOR (SE, zona 2, extraccion Ascensor)"""
import random
ID, ESCENA, NOMBRE = "Mina", "Mapa_Mina", "Mina"      # DatosGame.Mapas.<ID>, escena de GDevelop, nombre en pantalla
W, H, T = 64, 44, 32
def grid(): return [[-1] * W for _ in range(H)]
rnd = random.Random(24)
suelo, col, deco = grid(), grid(), grid()
def put(g, c, r, t):
    if 0 <= c < W and 0 <= r < H: g[r][c] = t
for r in range(H):
    for c in range(W): suelo[r][c] = rnd.choice([5] * 6 + [7, 8])
# roca exterior
for c in range(W): put(col, c, 0, 17); put(col, c, 1, 42); put(col, c, H - 1, 42)
for r in range(H): put(col, 0, r, 42); put(col, W - 1, r, 42)
# tabiques: columnas 21 y 42, fila 22, con pasos
for r in range(2, H - 1):
    if r not in range(9, 13) and r not in range(30, 34): put(col, 21, r, 42)
    if r not in range(14, 18) and r not in range(34, 38): put(col, 42, r, 42)
for c in range(1, W - 1):
    if c not in range(8, 12) and c not in range(30, 34) and c not in range(52, 56): put(col, c, 22, 42)
# pilares y repisas dentro de las camaras (cobertura)
for c, r, w, h in [(27, 6, 2, 2), (34, 13, 2, 2), (48, 8, 6, 1), (6, 28, 1, 6), (14, 34, 4, 1), (27, 28, 2, 2),
                   (35, 28, 2, 2), (27, 37, 2, 2), (35, 37, 2, 2), (50, 30, 1, 5), (57, 27, 3, 1)]:
    for dc in range(w):
        for dr in range(h): put(col, c + dc, r + dr, 42)
# escombros (solidos) y manchas (decoracion)
for c, r in [(5, 5), (6, 5), (16, 17), (25, 16), (38, 4), (45, 19), (60, 12), (3, 38), (18, 26), (24, 41), (40, 40), (46, 25), (61, 40)]: put(col, c, r, 43)
for c, r in [(4, 16), (15, 14), (26, 4), (31, 9), (49, 17), (10, 30), (31, 33), (55, 38), (44, 29)]: put(deco, c, r, 51)

TILE_HIT_COL = [17, 42, 43]
JUGADOR = (4, 10)
PORTALES = [("Mina_Entrada", "Gasolinera", "Gasolinera_Mina", "Gasolinera", 2, 10)]   # Id, Destino, Llegada, Nombre, tile
EXTRACCION = [("Pozo", 8, 58, 4), ("Ascensor", 12, 60, 39)]
CAJAS = [("Caja", 8, 4), ("Caja", 17, 18), ("Caja", 30, 4), ("CajaArmas", 38, 19), ("Caja", 46, 4), ("Caja", 60, 18),
         ("Caja", 3, 25), ("CajaArmas", 17, 40), ("CajaRica", 31, 39), ("Caja", 38, 25), ("Caja", 46, 40), ("CajaRica", 61, 31)]
GUARDIAS = [("Skorn", 26, 10, 180), ("RobotGuardia", 37, 6, 180), ("SkornAcechador", 32, 17, 270),
            ("Vastago", 50, 5, 180), ("RobotAsalto", 56, 15, 90), ("SkornBruto", 46, 13, 180),
            ("Skorn", 12, 27, 0), ("SkornAcechador", 18, 37, 270),
            ("SkornBruto", 31, 26, 90), ("Skorn", 25, 34, 0), ("RobotEscopeta", 39, 34, 180),
            ("Vastago", 47, 34, 180), ("SkornBruto", 56, 30, 180)]
ZONAS = [(1, 3, 2, 24, 19, 19), (2, 3, 43, 24, 20, 19)]                     # IDZona, Cantidad, tile x,y,ancho,alto
APARICIONES = [(3, 3, 90), (16, 4, 180), (3, 19, 0), (28, 41, 0)]  # (tile x, tile y, angulo hacia donde entra el jugador)
SPAWNERS = [("Tuneles_A", 1, "", 4, 41), ("Tuneles_B", 1, "Skorn", 19, 24), ("Tuneles_C", 1, "SkornAcechador", 10, 41),
            ("Ascensor_A", 2, "", 61, 24), ("Ascensor_B", 2, "RobotAsalto", 44, 41), ("Ascensor_C", 2, "Vastago", 61, 42)]
JEFES = [("VastagoAlfa", 0.5, 31, 32)]                                  # Jefe (DatosGame.Jefes), probabilidad, tile
ENLACES = []   # portales a crear en OTRAS escenas hacia aqui: (escena, Id, Llegada, tile x, tile y)


def libre(c, r): return 0 <= c < W and 0 <= r < H and col[r][c] == -1
def alcanzable():
    """Tiles libres alcanzables desde el jugador (4 vecinos)."""
    vis, pila = {JUGADOR}, [JUGADOR]
    while pila:
        c, r = pila.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c + d[0], r + d[1])
            if n not in vis and libre(*n): vis.add(n); pila.append(n)
    return vis
def comprobar():
    ok = alcanzable()
    pts = [("jugador", JUGADOR)] + [(j[0], (j[2], j[3])) for j in JEFES] + [(p[0], (p[4], p[5])) for p in PORTALES] + [(e[0], (e[2], e[3])) for e in EXTRACCION]
    pts += [("aparicion", (c, r)) for c, r, _ in APARICIONES] + [("caja", (c, r)) for _, c, r in CAJAS] + [(g[0], (g[1], g[2])) for g in GUARDIAS] + [(s[0], (s[3], s[4])) for s in SPAWNERS]
    malos = [(n, p) for n, p in pts if p not in ok]
    assert not malos, malos
    return len(ok)

def tilemap_json(g):
    import json
    return json.dumps({"tileWidth": T, "tileHeight": T, "dimX": W, "dimY": H, "layers": [{"id": 0, "alpha": 1, "tiles": g}]}, separators=(",", ":"))

if __name__ == "__main__":  # vista previa: python3 mina.py ../assets/mundo/Tilemap.png ../assets/mundo/Tilemaps.png salida.png
    import sys
    print("alcanzables:", comprobar())
    from PIL import Image, ImageDraw
    a1, a2 = Image.open(sys.argv[1]).convert("RGBA"), Image.open(sys.argv[2]).convert("RGBA")
    img = Image.new("RGBA", (W * T, H * T), (0, 0, 0, 255))
    def tile(atlas, cols, t): return atlas.crop(((t % cols) * T, (t // cols) * T, (t % cols) * T + T, (t // cols) * T + T))
    for g, at, cols in [(suelo, a1, 9), (deco, a2, 25), (col, a2, 25)]:
        for r in range(H):
            for c in range(W):
                if g[r][c] != -1: img.alpha_composite(tile(at, cols, g[r][c]), (c * T, r * T))
    d = ImageDraw.Draw(img)
    for z, _, c, r, w, h in ZONAS: d.rectangle([c * T, r * T, (c + w) * T, (r + h) * T], outline=(255, 0, 255, 255), width=3); d.text((c * T + 4, r * T + 4), "Zona %d" % z, fill=(255, 0, 255, 255))
    for i, _, _, n, c, r in PORTALES: d.rectangle([c * T, r * T, c * T + 32, r * T + 32], outline=(0, 200, 255, 255), width=4); d.text((c * T, r * T - 14), "Portal: " + n, fill=(0, 200, 255, 255))
    for n, t, c, r in EXTRACCION: d.ellipse([c * T - 10, r * T - 10, c * T + 42, r * T + 42], outline=(0, 255, 120, 255), width=4); d.text((c * T - 20, r * T + 44), "%s %ds" % (n, t), fill=(0, 255, 120, 255))
    for t, c, r in CAJAS: d.rectangle([c * T + 6, r * T + 6, c * T + 26, r * T + 26], fill={"Caja": (240, 200, 40, 255), "CajaArmas": (255, 120, 0, 255)}.get(t, (200, 80, 255, 255)))
    for n, c, r, _ in GUARDIAS: d.ellipse([c * T + 4, r * T + 4, c * T + 28, r * T + 28], fill=(220, 30, 30, 255)); d.text((c * T, r * T - 12), n, fill=(255, 255, 255, 255))
    for n, _, _, c, r in SPAWNERS: d.rectangle([c * T + 8, r * T + 8, c * T + 24, r * T + 24], outline=(255, 80, 80, 255), width=2)
    for _, _, c, r in JEFES: d.ellipse([c * T, r * T, c * T + 32, r * T + 32], outline=(255, 0, 0, 255), width=4); d.text((c * T, r * T - 12), "JEFE", fill=(255, 80, 80, 255))
    c, r = JUGADOR; d.ellipse([c * T + 4, r * T + 4, c * T + 28, r * T + 28], fill=(60, 160, 255, 255))
    img.save(sys.argv[3])
