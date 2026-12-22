"""Generador de la escena de prueba de los enemigos (Docs/12, Docs/20). No se llega a ella desde el juego: en GDevelop, abrir Prueba_IA y previsualizar.
Todo con tiles completos de 32 px. Rehacerla: python3 -I Herramientas/fases/fase104_prueba_ia.py Lost_Signal_Extraction.json (pierde los retoques a mano).
ARENAS (arriba): 4 filas de 4 cuartos de 13 x 9, cada uno con su puerta a un pasillo (la fila 1 y 2 al de arriba; la 3 y 4 al de abajo; el corredor de la derecha los une).
  Se empieza en INICIO con el equipo de KIT (solo si no llevas arma). El cartel de cada cuarto dice que se prueba en el.
  Cuarto nuevo = una entrada en ARENAS. Dibujo: # muro, $ Caja, % CajaArmas, @ jugador, E extraccion, + salida de la zona (la zona es todo el cuarto), minuscula = enemigo,
  digito = punto de patrulla (Ruta = R<numero de cuarto>). Enemigo: (Tipo, mirada en grados, {"Ruta": 1, "Arma": ItemId}).
LABORATORIO (debajo): 15 salas que se prueban solas al previsualizar (fase99_lab.js). Cada sala escribe su resultado encima y la tabla
completa sale en la consola del depurador. Sala nueva = una entrada en SALAS: letra minuscula = salida de un enemigo, la misma en mayuscula = su destino, $ = caja.
Encender ConfigGame.Debug.IA (rutas y coste) y Debug.ConosEnemigos (vista y oido) antes de probar."""
ID, ESCENA, NOMBRE = "PruebaIA", "Prueba_IA", "Prueba de IA"
MURO, SUELO, PASILLO = 42, 5, 54          # tiles completos: ladrillo, suelo y loseta clara (sin choque) para distinguir los pasillos
RW, RH, T = 13, 9, 32                     # interior de un cuarto
FILAS = (1, 15, 25, 39)                   # fila donde empieza cada banda de cuartos
W, H0 = 61, 49; H = H0 + 40
KIT = {"Equipo": {"Arma1": "Arma_Rifle", "Arma2": "Arma_Escopeta", "Torso": "ChalecoEstandar", "Mochila": "MochilaMediana"},
       "Mochila": [("Municion_556", 90), ("Municion_12g", 30), ("Granada", 3), ("KitReparacion", 3)]}
# (cartel, (columna de la puerta, ancho), enemigos, jefe {letra: Id} , cuantos saca la zona, dibujo)
ARENAS = [
 ("SKORN: esquinas y paso de 1 tile", (6, 1), {"a": ("Skorn", 0), "b": ("Skorn", 180)}, {}, 0, """
......#......
.a....#....b.
......#......
......#......
###.#####.###
.............
..#...#...#..
.............
..#.......#.."""),
 ("ACECHADOR: rapido, patrulla y avisa", (5, 2), {"a": ("SkornAcechador", 90), "b": ("SkornAcechador", 180)}, {}, 0, """
.............
.a....$....b.
.............
...##...##...
...#.....#...
.............
...$.....$...
.............
............."""),
 ("BRUTO: grande por puerta de 1 tile", (6, 1), {"a": ("SkornBruto", 90)}, {}, 0, """
.............
......a......
.............
.............
####.########
.............
...$.....$...
.............
............."""),
 ("VASTAGO: ronda por 4 puntos", (6, 1), {"a": ("Vastago", 0, {"Ruta": 1})}, {}, 0, """
.............
.1.........2.
...#######...
.a.#######...
...#######...
...#######...
.4.........3.
.............
............."""),
 ("INICIO: equipo y salida", (10, 2), {}, {}, 0, """
.............
.............
...%.....$...
.............
......@......
.............
.............
......E......
............."""),
 ("TIRADOR: guarda distancia, coberturas", (10, 2), {"a": ("SkornTirador", 270)}, {}, 0, """
.............
.............
..##..$..##..
.............
.............
....$...$....
.............
......a......
............."""),
 ("TORRETA: fija, muros como cobertura", (10, 2), {"a": ("SkornTorreta", 270)}, {}, 0, """
.............
.............
....#...#....
.............
..#...#...#..
.............
.............
......a......
............."""),
 ("ENCERRADO: te ve y no puede salir", (10, 2), {"a": ("Skorn", 270)}, {}, 0, """
.............
.............
.............
.............
######$######
.............
......a......
.............
............."""),
 ("ROBOT GUARDIA: pistola, ronda", (6, 1), {"a": ("RobotGuardia", 0, {"Ruta": 1})}, {}, 0, """
.............
.1a........2.
.............
....#####....
....#####....
.............
.4.........3.
.............
............."""),
 ("ROBOTS DE ASALTO: rifle, coberturas", (6, 2), {"a": ("RobotAsalto", 90), "b": ("RobotAsalto", 90)}, {}, 0, """
.............
..a.......b..
.............
.##..$.$..##.
.............
.............
...##...##...
.............
............."""),
 ("ROBOT DE CHOQUE: escopeta, de cerca", (6, 1), {"a": ("RobotEscopeta", 90)}, {}, 0, """
......a......
.............
.####...####.
.............
.............
...#.....#...
...#.....#...
.............
............."""),
 ("ARSENAL: SB24, SK9 y SKD9", (6, 2), {"a": ("RobotGuardia", 90, {"Arma": "Arma_SB24"}), "b": ("RobotAsalto", 90, {"Arma": "Arma_SK9"}), "c": ("RobotAsalto", 90, {"Arma": "Arma_SKD9"})}, {}, 0, """
.a....b....c.
.............
....#...#....
....#...#....
....#...#....
.............
..$...$...$..
.............
............."""),
 ("ESCUADRA: robots y Skorn juntos", (10, 2), {"a": ("RobotEscopeta", 0, {"Ruta": 1}), "b": ("RobotAsalto", 270), "c": ("Skorn", 270), "d": ("SkornTirador", 270)}, {}, 0, """
.............
.1.........2.
.............
...##...##...
.............
.4.........3.
.a...b.d...c.
.............
............."""),
 ("GENTIO: salen 8 al entrar", (10, 2), {"+": ("",)}, {}, 8, """
.............
.............
.............
.............
.............
..+...+...+..
.............
..+...+...+..
............."""),
 ("JEFE: Capataz Skorn", (10, 2), {}, {"j": "SkornCapataz"}, 0, """
.............
.............
..##.....##..
.............
.............
......j......
..##.....##..
.............
............."""),
 ("JEFE: Vastago Alfa, puerta de 2", (10, 2), {}, {"j": "VastagoAlfa"}, 0, """
.............
.............
.............
..#.......#..
.............
......j......
..#.......#..
.............
............."""),
]
def grid(v=-1): return [[v] * W for _ in range(H)]
suelo, col, deco = grid(SUELO), grid(), grid()
def bloque(c, r, w=1, h=1, t=MURO, g=col):
    for y in range(r, r + h):
        for x in range(c, c + w): g[y][x] = t
bloque(0, 0, W, H)
for r in (11, 35): bloque(1, r, W - 2, 3, -1); bloque(1, r, W - 2, 3, PASILLO, deco)
bloque(57, 11, 3, 27, -1); bloque(57, 11, 3, 27, PASILLO, deco)
TILE_HIT_COL = [MURO]
JUGADOR = None
PORTALES, ENLACES, JEFES, EXTRACCION, CAJAS, GUARDIAS, PATRULLAS, ZONAS, SPAWNERS, CARTELES = [], [], [], [], [], [], [], [], [], []
for k, (cartel, (pc, pw), quien, jefes, cuantos, dibujo) in enumerate(ARENAS):
    c0, r0 = 1 + (RW + 1) * (k % 4), FILAS[k // 4]; filas = dibujo.strip("\n").split("\n"); ruta = "R%d" % (k + 1)
    assert len(filas) == RH and all(len(f) == RW for f in filas), cartel
    puerta = r0 + RH if k // 4 in (0, 2) else r0 - 1
    bloque(c0 + pc, puerta, pw, 1, -1); CARTELES.append({"Texto": cartel, "X": c0 * T + 4, "Y": (r0 - 1) * T + 10})
    if cuantos: ZONAS.append((k + 1, cuantos, c0, r0, RW, RH))
    for r, f in enumerate(filas):
        for c, ch in enumerate(f):
            x, y = c0 + c, r0 + r
            if ch != "#": col[y][x] = -1
            if ch in "$%": CAJAS.append(("Caja" if ch == "$" else "CajaArmas", x, y))
            elif ch == "@": JUGADOR = (x, y)
            elif ch == "E": EXTRACCION.append(("Fin de la prueba", 3, x, y))
            elif ch == "+": SPAWNERS.append(("Gentio_%d" % len(SPAWNERS), k + 1, quien[ch][0], x, y))
            elif ch.isdigit(): PATRULLAS.append((ruta, int(ch), x, y))
            elif ch in jefes: JEFES.append((jefes[ch], 1, x, y))
            elif ch.isalpha(): t, m, *op = quien[ch]; op = op[0] if op else {}; GUARDIAS.append((t, x, y, m, ruta if op.get("Ruta") else "", op.get("Arma", "")))


# ---------- Laboratorio de navegacion ----------
# (Nombre, {letra: tipo o (tipo, escala)}, opciones, dibujo de 14 x 8). Opciones: Llega 0 = lo correcto es rendirse; Cambia (s, letra) = destino nuevo a los s segundos;
# Caja (s, col, fila) = aparece una caja en medio
SALAS = [
 ("Pasillo recto de un tile", {"a": "Skorn"}, {}, """
##############
#....####....#
#....####....#
#.a........A.#
#....####....#
#....####....#
#....####....#
##############"""),
 ("Un tile: pequeno", {"a": "SkornAcechador"}, {}, """
##############
#.a..........#
#............#
######.#######
######.#######
######.#######
#..........A.#
##############"""),
 ("Un tile: mediano, en horizontal y vertical", {"a": "Vastago"}, {}, """
##############
#...##########
#.a.......####
#...#####.####
#########.####
#########.####
#######....A.#
##############"""),
 ("Grandes: b cabe por la puerta de 1; a tiene que ir por la de 2", {"a": ("Vastago", 1.4), "b": "SkornBruto"}, {}, """
##############
#..b.......B.#
#.....#......#
#.....#......#
#.a...#....A.#
#............#
#............#
##############"""),
 ("Pasillo con una caja en medio: rodea", {"a": "Skorn"}, {}, """
##############
#....####....#
#.a....$...A.#
#....####....#
#....####....#
#....####....#
#............#
##############"""),
 ("Esquinas de 90 grados", {"a": "Skorn", "b": "Vastago"}, {}, """
##############
#ab.##########
###.##########
###.....######
#######.######
#######....###
##########.BA#
##############"""),
 ("Dos corredores y una abertura estrecha", {"a": "Skorn"}, {}, """
##############
##############
#a...........#
######.#######
######.#######
#...........A#
##############
##############"""),
 ("Obstaculos consecutivos", {"a": "Skorn", "b": "SkornBruto"}, {}, """
##############
#...#.....#..#
#.a.#..$..#.A#
#......#.....#
#...#..#..#..#
#.b.#..$..#.B#
#...#.....#..#
##############"""),
 ("Destino detras de una pared", {"a": "Skorn"}, {}, """
##############
#............#
#..#######...#
#........#...#
#......a.#.A.#
#........#...#
#..#######...#
##############"""),
 ("Destino inaccesible: se rinde", {"a": "Skorn"}, {"Llega": 0}, """
##############
#......#######
#......#.....#
#.a....#..A..#
#......#.....#
#......#######
#......#######
##############"""),
 ("Cinco por el mismo corredor", {"a": "Skorn", "b": "SkornTirador", "c": "SkornAcechador", "d": "SkornBruto", "e": "Skorn"}, {}, """
##############
#.a..####..A.#
#.b..####..B.#
#.c........C.#
#.d..####..D.#
#.e..####..E.#
#....####....#
##############"""),
 ("Se cruzan en un corredor de un tile", {"a": "Skorn", "b": "SkornBruto", "c": "Skorn", "d": "Vastago"}, {}, """
##############
#C...####...A#
#....####....#
#a..........c#
#b...####...d#
#....####....#
#D...####...B#
##############"""),
 ("Cambio de destino en marcha", {"a": "Skorn"}, {"Cambia": (1.5, "z")}, """
##############
#..........A.#
#............#
#.a....#.....#
#......#.....#
#......#.....#
#.........Z..#
##############"""),
 ("La ruta se corta en marcha: busca otra", {"a": "Skorn"}, {"Caja": (1.2, 7, 2)}, """
##############
#....####....#
#.a........A.#
#....####....#
#....####....#
#....####....#
#............#
##############"""),
 ("Muchos a la vez", {l: ("Skorn", "SkornTirador", "SkornAcechador", "SkornBruto")[i % 4] for i, l in enumerate("abcdefghijklmnop")}, {}, """
##############
#abcd.##.ABCD#
#efgh....EFGH#
#ijkl.##.IJKL#
#mnop.##.MNOP#
#............#
#.....##.....#
##############"""),
]
LABORATORIO = []
for k, (nombre, tipos, op, dibujo) in enumerate(SALAS):
    c0, r0 = 1 + 14 * (k % 3), H0 + 8 * (k // 3); filas = dibujo.strip("\n").split("\n"); donde = {}
    assert len(filas) == 8 and all(len(f) == 14 for f in filas), nombre
    for r, f in enumerate(filas):
        for c, ch in enumerate(f):
            if ch != "#": col[r0 + r][c0 + c] = -1
            if ch == "$": CAJAS.append(("Caja", c0 + c, r0 + r))
            elif ch.isalpha(): donde[ch] = [(c0 + c) * T + T // 2, (r0 + r) * T + T // 2]
    cambia, caja = op.get("Cambia"), op.get("Caja")
    LABORATORIO.append({"Nombre": "%d. %s" % (k + 1, nombre), "X": c0 * T + 6, "Y": r0 * T + 8, "Llega": op.get("Llega", 1),
        "Cambia": {"T": cambia[0], "X": donde[cambia[1].upper()][0], "Y": donde[cambia[1].upper()][1]} if cambia else {"T": 0, "X": 0, "Y": 0},
        "Caja": {"T": caja[0], "X": (c0 + caja[1]) * T + T // 2, "Y": (r0 + caja[2]) * T + T // 2} if caja else {"T": 0, "X": 0, "Y": 0},
        "Enemigos": [{"Tipo": t if isinstance(t, str) else t[0], "Escala": 0 if isinstance(t, str) else t[1], "X": donde[l][0], "Y": donde[l][1], "DX": donde[l.upper()][0], "DY": donde[l.upper()][1]} for l, t in tipos.items()]})


def comprobar():
    vis, pila = {JUGADOR}, [JUGADOR]
    while pila:
        c, r = pila.pop()
        for n in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
            if n not in vis and col[n[1]][n[0]] == -1: vis.add(n); pila.append(n)
    pts = [g[1:3] for g in GUARDIAS] + [q[2:4] for q in PATRULLAS] + [e[2:4] for e in EXTRACCION] + [c[1:3] for c in CAJAS if c[2] < H0] + [s[3:5] for s in SPAWNERS] + [j[2:4] for j in JEFES]
    malos = [q for q in pts if tuple(q) not in vis]
    assert not malos, malos


if __name__ == "__main__":  # vista previa en texto: python3 Herramientas/prueba_ia.py
    comprobar(); marca = {JUGADOR: "@"}
    for c in CAJAS: marca[c[1:3]] = "$"
    for q in PATRULLAS: marca[q[2:4]] = str(q[1])
    for s in SPAWNERS: marca[s[3:5]] = "+"
    for g in GUARDIAS: marca[g[1:3]] = "R" if g[0].startswith("Robot") else "E"
    for j in JEFES: marca[j[2:4]] = "J"
    for q in LABORATORIO:
        for g in q["Enemigos"]: marca[g["X"] // T, g["Y"] // T] = "e"; marca[g["DX"] // T, g["DY"] // T] = "x"
    for r in range(H): print("".join(marca.get((c, r)) or ("#" if col[r][c] != -1 else ".") for c in range(W)))
