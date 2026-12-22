"""Niveles laberinticos por semilla (ADR-060, Docs/26). genera(datos) devuelve lo que nuevo_mapa.py espera de un generador.
Un nivel nuevo = copiar niveles/nivel0.py y cambiar sus datos; luego: python3 nuevo_mapa.py proyecto.json salida.json niveles/mi_nivel.py Mapa_Gasolinera
El plano son CELDAS de 6 x 6 tiles (1 de muro + 5 libres). Entre dos celdas hay muro, puerta de 3 tiles o nada; todo queda siempre unido.
Datos: ID, ESCENA, NOMBRE, TEMA (DatosGame.Temas), SEMILLA, CELDAS (columnas, filas), HUECOS 0-1 (pasos de mas: 0 = laberinto, 1 = casi diafano), LUZ 0-1 (celdas con lampara),
  BOTIN [(id de ZonasBotin, celda x, celda y, ancho, alto, suelo 4 o 6, [tipos de caja])], CAJAS [tipos repartidos por el resto],
  PORTALES [(Id, Destino, Llegada, Nombre, celda x, celda y)], EXTRACCION [(Nombre, segundos, celda x, celda y)], ENTRADAS (numero de puntos de aparicion),
  GUARDIAS [enemigos], EMBOSCADAS [(IDZona, cantidad, celda x, celda y, ancho, alto, [tipos, "" = al azar])], JEFES [(Jefe, probabilidad, celda x, celda y)].
Lo que no lleva celda se coloca al azar (misma semilla = mismo mapa); los guardias, lejos de las entradas."""
import random
P = 6
def genera(d):
    rnd = random.Random(d["SEMILLA"]); NX, NY = d["CELDAS"]; W, H = NX * P + 1, NY * P + 1
    grid = lambda v=-1: [[v] * W for _ in range(H)]
    suelo, col, deco = grid(), grid(), grid()
    celdas = [(x, y) for y in range(NY) for x in range(NX)]
    zona = {(x, y): i for i, (_, zx, zy, w, h, _, _) in enumerate(d["BOTIN"]) for x in range(zx, zx + w) for y in range(zy, zy + h)}
    centro = lambda c: (c[0] * P + 3, c[1] * P + 3)
    # pasos entre celdas vecinas: (celda, celda) -> "" muro | "puerta" | "nada"
    bordes = [((x, y), (x + a, y + b)) for x, y in celdas for a, b in ((1, 0), (0, 1)) if x + a < NX and y + b < NY]
    paso = {}
    region = {c: ("z", zona[c]) if c in zona else c for c in celdas}  # una zona de botin es una sola sala
    def raiz(r):
        while padre[r] != r: r = padre[r]
        return r
    padre = {r: r for r in region.values()}
    for a, b in rnd.sample(bordes, len(bordes)):
        ra, rb = raiz(region[a]), raiz(region[b]); borde_zona = a in zona or b in zona
        if region[a] == region[b]: paso[a, b] = "nada"
        elif ra != rb: padre[ra] = rb; paso[a, b] = "puerta" if borde_zona or rnd.random() < .6 else "nada"
        else: paso[a, b] = "" if rnd.random() > (.12 if borde_zona else d["HUECOS"]) else "puerta" if borde_zona or rnd.random() < .4 else "nada"
    abierto = lambda a, b: paso.get((a, b), paso.get((b, a), ""))
    for y in range(H):
        for x in range(W): suelo[y][x] = rnd.choice([0] * 9 + [1, 2, 3])
    for (x, y), i in zona.items():
        s = d["BOTIN"][i][5]
        for r in range(y * P + 1, y * P + P + (1 if (x, y + 1) in zona and zona[x, y + 1] == i else 0)):
            for c in range(x * P + 1, x * P + P + (1 if (x + 1, y) in zona and zona[x + 1, y] == i else 0)): suelo[r][c] = s + (rnd.random() < .2)
    for i in range(W): col[0][i] = col[H - 1][i] = 8
    for i in range(H): col[i][0] = col[i][W - 1] = 8
    for (a, b), t in paso.items():
        if t == "nada": continue
        vertical = b[0] > a[0]
        for i in range(0, P + 1):
            if t == "puerta" and 2 <= i <= 4: continue
            if vertical: col[a[1] * P + i][b[0] * P] = 8
            else: col[b[1] * P][a[0] * P + i] = 8
    for x in range(1, NX):       # esquinas sin muros alrededor: columna
        for y in range(1, NY):
            c, r = x * P, y * P
            if col[r][c] == -1 and len({region[x - 1, y - 1], region[x, y - 1], region[x - 1, y], region[x, y]}) > 1 and rnd.random() < .7: col[r][c] = 10
    # lo que pide una celda concreta y lo que se reparte al azar
    usadas = {(p[4], p[5]) for p in d["PORTALES"]} | {(e[2], e[3]) for e in d["EXTRACCION"]} | {(j[2], j[3]) for j in d["JEFES"]}
    fijas = set(usadas); libres = [c for c in celdas if c not in zona and c not in usadas]; rnd.shuffle(libres)
    lejos = lambda c, l, n: all(abs(c[0] - q[0]) + abs(c[1] - q[1]) >= n for q in l)
    entradas = []
    for c in sorted(libres, key=lambda c: min(c[0], c[1], NX - 1 - c[0], NY - 1 - c[1])):  # primero las del borde
        if len(entradas) < d["ENTRADAS"] and lejos(c, entradas, 5): entradas.append(c)
    assert len(entradas) == d["ENTRADAS"], "no caben %d entradas separadas" % d["ENTRADAS"]
    def hacia(c):  # angulo hacia un paso abierto
        return next(ang for (dx, dy), ang in (((1, 0), 0), ((0, 1), 90), ((-1, 0), 180), ((0, -1), 270)) if abierto(c, (c[0] + dx, c[1] + dy)))
    ap = [(*centro(c), hacia(c)) for c in entradas]
    vecinas = {(c[0] + dx, c[1] + dy) for c in entradas for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
    libres = [c for c in libres if c not in entradas]
    guardias = []
    for t, c in zip(d["GUARDIAS"], [c for c in libres if lejos(c, entradas, 3)]): x, y = centro(c); guardias.append((t, x, y, rnd.choice([0, 90, 180, 270]))); usadas.add(c)
    assert len(guardias) == len(d["GUARDIAS"]), "no caben todos los guardias"
    ESQ = [(1, 1), (5, 1), (1, 5), (5, 5)]; cajas = []
    for bid, x, y, w, h, _, tipos in d["BOTIN"]:
        sitios = [(cx * P + a, cy * P + b) for cx in range(x, x + w) for cy in range(y, y + h) for a, b in ESQ]; sitios = [s for s in sitios if col[s[1]][s[0]] == -1]
        for t, s in zip(tipos, rnd.sample(sitios, len(tipos))): cajas.append((t, *s))
    sitios = [c for c in libres if c not in vecinas]
    for t, c in zip(d["CAJAS"], rnd.sample(sitios, len(d["CAJAS"]))): a, b = rnd.choice(ESQ); cajas.append((t, c[0] * P + a, c[1] * P + b))
    # coberturas y detalles
    for c in libres:
        if c in usadas or c in vecinas or rnd.random() > .45: continue
        x, y = centro(c); t = rnd.choice([9, 9, 11]); a, b = rnd.choice([((0, 0), (1, 0)), ((0, 0), (0, 1)), ((-1, 0), (0, 0), (1, 0)), ((0, 0),)]) if t == 9 else ((0, 0), (1, 0)), 0
        for dx, dy in a: col[y + dy][x + dx] = t
    for c in celdas:
        x, y = centro(c)
        if col[y][x] == -1 and (c in zona or rnd.random() < d["LUZ"]): deco[y][x] = rnd.choice([16, 17])
        for _ in range(rnd.choice([0, 0, 1, 2])):
            a, b = c[0] * P + rnd.randint(1, 5), c[1] * P + rnd.randint(1, 5)
            if col[b][a] == -1 and deco[b][a] == -1: deco[b][a] = rnd.choice([20, 20, 21, 22, 23, 24, 26, 27])
    for p in d["PORTALES"]: x, y = centro((p[4], p[5])); deco[y][x] = 18
    for e in d["EXTRACCION"]: x, y = centro((e[2], e[3])); deco[y][x] = 19
    spawn = []; zonas = []
    for z, n, x, y, w, h, tipos in d["EMBOSCADAS"]:
        zonas.append((z, n, x * P, y * P, w * P + 1, h * P + 1)); cs = [(a, b) for a in range(x, x + w) for b in range(y, y + h)]; rnd.shuffle(cs)
        for i, t in enumerate(tipos):
            c = cs[i % len(cs)]; s = next(q for q in rnd.sample([(2, 2), (4, 2), (2, 4), (4, 4)], 4) if col[c[1] * P + q[1]][c[0] * P + q[0]] == -1 and (c[0] * P + q[0], c[1] * P + q[1]) not in {(k[1], k[2]) for k in cajas})
            spawn.append(("%s_Z%d_%d" % (d["ID"], z, i + 1), z, t, c[0] * P + s[0], c[1] * P + s[1]))
    m = {k: v for k, v in d.items() if k not in ("PORTALES", "EXTRACCION", "GUARDIAS", "CAJAS", "JEFES", "BOTIN")}
    m.update(W=W, H=H, T=32, suelo=suelo, col=col, deco=deco, TILE_HIT_COL=list(range(8, 16)), JUGADOR=ap[0][:2], APARICIONES=ap, GUARDIAS=guardias, CAJAS=cajas, ZONAS=zonas, SPAWNERS=spawn, ENLACES=d.get("ENLACES", []),
             PORTALES=[(*p[:4], *centro((p[4], p[5]))) for p in d["PORTALES"]], EXTRACCION=[(e[0], e[1], *centro((e[2], e[3]))) for e in d["EXTRACCION"]], JEFES=[(j[0], j[1], *centro((j[2], j[3]))) for j in d["JEFES"]],
             ZONAS_BOTIN=[(b[0], b[1] * P + 1, b[2] * P + 1, b[3] * P - 1, b[4] * P - 1) for b in d["BOTIN"]])
    def comprobar():
        vis, pila = {ap[0][:2]}, [ap[0][:2]]
        while pila:
            c, r = pila.pop()
            for q in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if q not in vis and col[q[1]][q[0]] == -1: vis.add(q); pila.append(q)
        pts = [a[:2] for a in ap] + [p[4:] for p in m["PORTALES"]] + [e[2:] for e in m["EXTRACCION"]] + [g[1:3] for g in guardias] + [c[1:] for c in cajas] + [s[3:] for s in spawn] + [j[2:] for j in m["JEFES"]]
        malos = [q for q in pts if q not in vis]; assert not malos, malos
    m["comprobar"] = comprobar
    return m
