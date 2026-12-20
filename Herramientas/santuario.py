"""Santuario (Santuario) segun el boceto del usuario (19-dic-2026): 48x48 tiles de 32 px, origen 0,0. Capas: Suelos (TX Tileset Grass.png),
Decoraciones y Colisiones (Tilemaps.png), Traspasables vacio. El boceto (1544 px, ~1 tile = 32 px) se leyo asi:
  - recinto ovalado (muro de 2 tiles); arriba, CINCO SALAS REDONDAS en arco alrededor de un vestibulo abierto:
      centro-arriba = EXPEDICIONES (tele de mapas + Encargado) | arriba-izq = ALMACEN (cajas del alijo) | arriba-der = COMERCIO (Chatarrero, Armero)
      medio-izq = TALLER (Mecanico); la mesa de trabajo esta en el ALMACEN (fase 58) | medio-der = INGENIERIA (Ingeniero, modulos)
  - un pasillo central baja del vestibulo a la PLAZA grande y abierta (aparicion del jugador); dos muros (izq/der) separan vestibulo y plaza
  - entrada oeste con escalera (adorno, sin destino todavia) y vegetacion/rocas en la esquina inferior derecha.
Todo es un generador: cambia los datos de abajo y vuelve a aplicar con fases/fase55_santuario.py (ADR-021: pierde retoques a mano del Hub)."""
import math, random
W, H, T = 48, 48, 32
FH, FV = 0x80000000, 0x40000000
def s32(v): return v - 2**32 if v >= 2**31 else v
def grid(v=-1): return [[v] * W for _ in range(H)]
rnd = random.Random(55)
suelo, col, deco = grid(), grid(), grid()
def put(g, c, r, t):
    if 0 <= c < W and 0 <= r < H: g[r][c] = s32(t)
# ---- suelo: hierba + empedrado (vestibulo, pasillo y plaza)
for r in range(H):
    for c in range(W): put(suelo, c, r, rnd.choice([9, 10, 17, 18, 1, 2, 25, 26] * 4 + [4, 5, 12, 13, 20, 22, 30]))
def empedrar(c, r): put(suelo, c, r, rnd.choice([32] * 6 + [33, 40, 41]))
EC, ER, RX, RY = 24.0, 26.0, 17.5, 21.0        # recinto ovalado: centro y radios (tiles)
def valor(c, r): return ((c + .5 - EC) / RX) ** 2 + ((r + .5 - ER) / RY) ** 2
DENTRO = lambda c, r: valor(c, r) < 1
GROSOR = 2 * 1.0 / RX                              # ~2 tiles de muro
for r in range(H):
    for c in range(W):
        v = valor(c, r)
        if 1 - 0.0 <= v < (1 + 2.2 / RX) ** 2 and v >= 1: put(col, c, r, 42)
        if v < 1: empedrar(c, r)
# ---- salas redondas: (nombre, centro c, r, radio, direccion de la puerta en grados, 0 = este, 90 = sur)
SALAS = [("Expediciones", 26.5, 10.5, 4.3, 90), ("Almacen", 17.0, 13.5, 3.4, 40), ("Comercio", 35.5, 14.5, 3.4, 140),
         ("Taller", 16.4, 22.6, 4.3, 0), ("Ingenieria", 35.6, 23.0, 3.9, 180)]
for n, cx, cy, rad, puerta in SALAS:
    for r in range(H):
        for c in range(W):
            d = math.hypot(c + .5 - cx, r + .5 - cy)
            if d < rad: put(suelo, c, r, rnd.choice([32] * 5 + [33])); put(deco, c, r, rnd.choice([6] * 6 + [54]))
            if rad <= d < rad + 1.7:
                ang = math.degrees(math.atan2(r + .5 - cy, c + .5 - cx)) % 360
                if min((ang - puerta) % 360, (puerta - ang) % 360) > 24: put(col, c, r, 42)   # hueco de ~4 tiles
# ---- pasillo central y muros que separan el vestibulo de la plaza (y = 28-29), hueco c 24-29
for r in (28, 29):
    for c in range(W):
        if DENTRO(c, r) and not 24 <= c <= 29: put(col, c, r, 42)
# ---- vegetacion y rocas abajo a la derecha; entrada oeste con escalera (adorno)
for c in range(33, 41):
    for r in range(31, 45):
        if DENTRO(c, r) and rnd.random() < 0.42 and col[r][c] == -1: put(col, c, r, rnd.choice([58, 59, 59, 43]))
for c in range(9, 12): put(deco, c, 32, 56 | FV)
for r in (30, 31, 33, 34): put(col, 8, r, 42)
# ---- plaza y vestibulo: detalles
for c, r in [(13, 31), (35, 38), (22, 41), (27, 41), (14, 18), (24, 16), (29, 20), (22, 20)]: put(deco, c, r, rnd.choice([0, 1, 51]))
# ---- instancias (tiles; px = tile*32; los vendedores y las mesas se centran en su tile)
TILE_HIT_COL = sorted({8, 17, 21, 42, 43, 46, 58, 59, 62, 71, 87})
JUGADOR = (26, 36)
TV = (25, 7)                                          # 96x96 (3x3 tiles)
CAJAS = [("Prueba_1", 15, 11)]   # terminal del almacen (Contenedor Tipo Almacen = el alijo de Tab); fase 57: una sola
VENDEDORES = [("Encargado", 28, 12), ("Chatarrero", 34, 13), ("Armero", 37, 13), ("Mecanico", 15, 25), ("Ingeniero", 35, 22)]
MESAS = [("Taller", 17, 13)]    # 48x48; fase 58: una sola estacion (fabricar + reparar), en la sala del almacen
def libre(c, r): return 0 <= c < W and 0 <= r < H and col[r][c] == -1
def alcanzable():
    vis, pila = {JUGADOR}, [JUGADOR]
    while pila:
        c, r = pila.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c + d[0], r + d[1])
            if n not in vis and libre(*n): vis.add(n); pila.append(n)
    return vis
def comprobar():
    ok = alcanzable()
    pts = [("jugador", JUGADOR)] + [(i, (c, r)) for i, c, r in CAJAS] + [(i, (c, r)) for i, c, r in VENDEDORES] + [(i, (c, r)) for i, c, r in MESAS] + [("TV", (TV[0] + 1, TV[1] + 3))]
    huellas = [("TV", [(TV[0] + a, TV[1] + b) for a in range(3) for b in range(3)])] + [(i, [(c + a, r + b) for a in range(2) for b in range(2)]) for i, c, r in MESAS]  # lo que ocupa mas de un tile
    malos = [(n, p) for n, p in pts if p not in ok] + [(n, q) for n, t in huellas for q in t if not libre(*q)]
    assert not malos, malos
    return len(ok)
def tilemap_json(g):
    import json
    return json.dumps({"tileWidth": T, "tileHeight": T, "dimX": W, "dimY": H, "layers": [{"id": 0, "alpha": 1, "tiles": g}]}, separators=(",", ":"))
if __name__ == "__main__":  # vista previa: python3 Herramientas/santuario.py "TX Tileset Grass.png" Tilemaps.png salida.png
    import sys
    print("alcanzables:", comprobar())
    from PIL import Image, ImageDraw
    a1, a2 = Image.open(sys.argv[1]).convert("RGBA"), Image.open(sys.argv[2]).convert("RGBA")
    img = Image.new("RGBA", (W * T, H * T), (0, 0, 0, 255))
    def tile(atlas, cols, v):
        u = v + 2**32 if v < 0 else v
        t = u & 0x1FFFFFFF; im = atlas.crop(((t % cols) * T, (t // cols) * T, (t % cols) * T + T, (t // cols) * T + T))
        if u & FH: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if u & FV: im = im.transpose(Image.FLIP_TOP_BOTTOM)
        return im
    for g, at, cols in [(suelo, a1, 8), (deco, a2, 25), (col, a2, 25)]:
        for r in range(H):
            for c in range(W):
                if g[r][c] != -1: img.alpha_composite(tile(at, cols, g[r][c]), (c * T, r * T))
    d = ImageDraw.Draw(img)
    for i, c, r in CAJAS: d.rectangle([c * T + 4, r * T + 4, c * T + 28, r * T + 28], fill=(240, 200, 40, 255)); d.text((c * T + 30, r * T + 8), i, fill=(255, 255, 255, 255))
    for i, c, r in VENDEDORES: d.ellipse([c * T + 4, r * T + 4, c * T + 28, r * T + 28], fill=(80, 220, 255, 255)); d.text((c * T - 10, r * T - 14), i, fill=(255, 255, 255, 255))
    for i, c, r in MESAS: d.rectangle([c * T, r * T, c * T + 48, r * T + 48], outline=(255, 160, 0, 255), width=3); d.text((c * T, r * T - 14), i, fill=(255, 200, 100, 255))
    c, r = TV; d.rectangle([c * T, r * T, c * T + 96, r * T + 96], outline=(255, 0, 255, 255), width=3); d.text((c * T + 4, r * T + 98), "TV mapas", fill=(255, 120, 255, 255))
    c, r = JUGADOR; d.ellipse([c * T + 4, r * T + 4, c * T + 28, r * T + 28], fill=(60, 160, 255, 255)); d.text((c * T - 6, r * T - 12), "Jugador", fill=(120, 200, 255, 255))
    for n, cx, cy, rad, _ in SALAS: d.text((int(cx * T) - 30, int(cy * T) - 60), n, fill=(255, 255, 255, 255))
    img.save(sys.argv[3])
