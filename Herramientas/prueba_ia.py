"""Generador de la escena de prueba de la IA (Docs/12, Docs/20). No se llega a ella desde el juego: en GDevelop, abrir Prueba_IA y previsualizar.
Encender ConfigGame.Debug.IA (rutas y coste) y Debug.ConosEnemigos antes de probar. Rehacerla: nuevo_mapa.py ... --rehacer.
  ESQUINAS (O): Skorn tras pilares y paso de 1 tile        | RONDA (N): Skorn con Ruta R1 alrededor de un bloque; acechador con patrulla de radio
  CERRADO (NE): Skorn tras una caja: te ve y no puede salir | TORRETA (E): fija, cubre el pasillo
  TIRO (S): tirador y bruto con coberturas                  | GENTIO (SE): zona que saca 8 a la vez"""
ID, ESCENA, NOMBRE = "PruebaIA", "Prueba_IA", "Prueba de IA"
W, H, T = 44, 32, 32
def grid(v=-1): return [[v] * W for _ in range(H)]
suelo, col, deco = grid(5), grid(), grid()
def bloque(c, r, w=1, h=1, t=42):
    for y in range(r, r + h):
        for x in range(c, c + w): col[y][x] = t
bloque(0, 0, W, 1); bloque(0, H - 1, W, 1); bloque(0, 0, 1, H); bloque(W - 1, 0, 1, H)
# ESQUINAS: pilares de 1 tile y pared con un hueco de 1
for c, r in ((5, 5), (8, 7), (5, 9), (8, 11), (5, 13)): bloque(c, r)
bloque(12, 1, 1, 7); bloque(12, 9, 1, 9); bloque(1, 18, 9, 1); bloque(12, 18, 1, 5)   # hueco de 1 tile en (12, 8)
# RONDA: bloque central con pasillo alrededor
bloque(18, 5, 6, 4); bloque(28, 1, 1, 6); bloque(28, 9, 1, 9); bloque(13, 17, 12, 1)
# CERRADO: cuarto con la puerta de 1 tile tapada por una caja
bloque(33, 5, 10, 1); bloque(33, 1, 1, 1); bloque(33, 3, 1, 2)
# TIRO y GENTIO
for c, r, w, h in ((17, 22, 2, 1), (22, 25, 1, 2), (16, 27, 2, 1), (28, 20, 1, 8)): bloque(c, r, w, h)
TILE_HIT_COL = [42]
JUGADOR = (3, 3)
PORTALES, JEFES, ENLACES = [], [], []
EXTRACCION = [("Fin de la prueba", 3, 3, 28)]
CAJAS = [("Caja", 33, 2), ("Caja", 20, 20), ("CajaArmas", 3, 16)]
GUARDIAS = [("Skorn", 9, 9, 180), ("Skorn", 16, 3, 0, "R1"), ("SkornAcechador", 21, 14, 180), ("Skorn", 38, 2, 180),
            ("SkornTorreta", 40, 14, 180), ("SkornTirador", 24, 28, 180), ("SkornBruto", 16, 24, 180)]
PATRULLAS = [("R1", 1, 16, 3), ("R1", 2, 26, 3), ("R1", 3, 26, 11), ("R1", 4, 16, 11)]
ZONAS = [(1, 8, 31, 21, 11, 9)]
SPAWNERS = [("Gentio_%d" % i, 1, "Skorn", 33 + 3 * (i % 3), 23 + 5 * (i // 3)) for i in range(6)]


def comprobar():
    vis, pila = {JUGADOR}, [JUGADOR]
    while pila:
        c, r = pila.pop()
        for n in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
            if n not in vis and col[n[1]][n[0]] == -1: vis.add(n); pila.append(n)
    pts = [g[1:3] for g in GUARDIAS] + [q[2:4] for q in PATRULLAS] + [e[2:4] for e in EXTRACCION] + [c[1:3] for c in CAJAS] + [s[3:5] for s in SPAWNERS]
    malos = [q for q in pts if tuple(q) not in vis]
    assert not malos, malos


if __name__ == "__main__":  # vista previa en texto: python3 Herramientas/prueba_ia.py
    comprobar(); marca = {JUGADOR: "@"}
    for c in CAJAS: marca[c[1:3]] = "$"
    for q in PATRULLAS: marca[q[2:4]] = str(q[1])
    for s in SPAWNERS: marca[s[3:5]] = "+"
    for g in GUARDIAS: marca[g[1:3]] = "E"
    for r in range(H): print("".join(marca.get((c, r)) or ("#" if col[r][c] != -1 else ".") for c in range(W)))
