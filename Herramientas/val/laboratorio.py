"""Salas del laboratorio de navegacion sin motor (las lee val/navegacion.js; no son una escena del juego). Sala nueva = una entrada en SALAS:
letra minuscula = salida de un enemigo, la misma en mayuscula = su destino, $ = caja, # = muro. Imprime {W, H, muros, Cajas, Laboratorio} en JSON."""
import json
T, H, W = 32, 40, 44  # 3 salas de 14 x 8 por fila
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
 ("Cinco por el mismo corredor", {"a": "Skorn", "b": "RobotGuardia", "c": "SkornAcechador", "d": "SkornBruto", "e": "Skorn"}, {}, """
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
 ("Muchos a la vez", {l: ("Skorn", "RobotGuardia", "SkornAcechador", "SkornBruto")[i % 4] for i, l in enumerate("abcdefghijklmnop")}, {}, """
##############
#abcd.##.ABCD#
#efgh....EFGH#
#ijkl.##.IJKL#
#mnop.##.MNOP#
#............#
#.....##.....#
##############"""),
]
col = [[1] * W for _ in range(H)]; CAJAS, LABORATORIO = [], []
for k, (nombre, tipos, op, dibujo) in enumerate(SALAS):
    c0, r0 = 1 + 14 * (k % 3), 8 * (k // 3); filas = dibujo.strip("\n").split("\n"); donde = {}
    assert len(filas) == 8 and all(len(f) == 14 for f in filas), nombre
    for r, f in enumerate(filas):
        for c, ch in enumerate(f):
            if ch != "#": col[r0 + r][c0 + c] = 0
            if ch == "$": CAJAS.append([(c0 + c) * T + T // 2, (r0 + r) * T + T // 2])
            elif ch.isalpha(): donde[ch] = [(c0 + c) * T + T // 2, (r0 + r) * T + T // 2]
    cambia, caja = op.get("Cambia"), op.get("Caja")
    LABORATORIO.append({"Nombre": "%d. %s" % (k + 1, nombre), "X": c0 * T + 6, "Y": r0 * T + 8, "Llega": op.get("Llega", 1),
        "Cambia": {"T": cambia[0], "X": donde[cambia[1].upper()][0], "Y": donde[cambia[1].upper()][1]} if cambia else {"T": 0, "X": 0, "Y": 0},
        "Caja": {"T": caja[0], "X": (c0 + caja[1]) * T + T // 2, "Y": (r0 + caja[2]) * T + T // 2} if caja else {"T": 0, "X": 0, "Y": 0},
        "Enemigos": [{"Tipo": t if isinstance(t, str) else t[0], "Escala": 0 if isinstance(t, str) else t[1], "X": donde[l][0], "Y": donde[l][1], "DX": donde[l.upper()][0], "DY": donde[l.upper()][1]} for l, t in tipos.items()]})
print(json.dumps({"W": W, "H": H, "Muros": col, "Cajas": CAJAS, "Laboratorio": LABORATORIO}, ensure_ascii=False))
