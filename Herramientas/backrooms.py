"""Niveles laberinticos sin fin, por semilla (ADR-060, 062 y 067, Docs/26 y 29). genera(datos) devuelve lo que nuevo_mapa.py espera de un generador.
Un nivel nuevo = copiar niveles/nivel0.py y cambiar sus datos; luego: python3 nuevo_mapa.py proyecto.json salida.json niveles/mi_nivel.py
El plano son CELDAS de 8 x 8 tiles (1 de muro + 7 libres). Entre dos celdas hay muro, un paso de 3 tiles, un hueco de 2 (con o sin puerta) o nada; todo queda siempre unido.
El plano se cierra sobre si mismo (BUCLE 1, lsBucle): la ultima columna es vecina de la primera y la ultima fila de la primera. Por eso no hay muro exterior y todo indice de tile o de celda va en modulo.
Datos: ID, ESCENA, NOMBRE, TEMA (DatosGame.Temas), SEMILLA, CELDAS (columnas, filas), HUECOS 0-1 (pasos de mas: 0 = laberinto, 1 = casi diafano), LUZ 0-1 (celdas con lampara), OSCURAS (cuantas zonas de 3 x 3 celdas se quedan sin ninguna),
  SALAS (cuantas salas grandes de 2 x 2 o 3 x 2 celdas, con columnas), PUERTAS {tipo de DatosGame.Puertas: peso, "": peso de dejar el hueco sin puerta}, PUERTA_BOTIN (tipo de las puertas de las zonas de botin),
  BOTIN [(id de ZonasBotin, celda x, celda y, ancho, alto, suelo 4 o 6, [tipos de caja])], CAJAS [tipos repartidos por el resto],
  LLAVES {id de zona de BOTIN: (tipo de puerta, ItemId)} (opcional): esa zona tiene una sola puerta, con llave, y nadie necesita cruzarla para llegar a otro sitio,
  AVENIDAS [fila] (opcional): esa fila de celdas y la de abajo son una sola calle, sin muros entre ellas, que da la vuelta al mapa (con Grosor 3, 13 tiles de ancho),
  PORTALES [(Id, Destino, Llegada, Nombre, celda x, celda y, forma)] (forma de DatosGame.Portales, opcional; todas menos EscaleraBaja van contra un muro al norte), EXTRACCION [(Nombre, segundos, celda x, celda y, tipo de DatosGame.Extracciones; sin el, Libre)], ENTRADAS (numero de puntos de aparicion),
  RUTAS {nombre: (puntos, celdas entre punto y punto, 1 = puede pasar por puertas / 0 = solo por pasos sin puerta)}: rondas de patrulla que vuelven a su principio,
  PATRULLAS (DatosGame.Mapas.<Id>.Patrullas: que grupos las recorren; Docs/28), INTERIOR (Id de DatosGame.Interiores para las zonas de botin; "" = no se tratan como interior),
  SALAS_CAMBIAN (cuantas celdas, grupo de DatosGame.VersionesSala): esas celdas eligen su version al empezar cada expedicion (Docs/29),
  GUARDIAS [enemigo, o (enemigo, ruta) para que haga esa ronda el solo], EMBOSCADAS [(IDZona, cantidad, celda x, celda y, ancho, alto, [tipos, "" = al azar])], JEFES [(Jefe, probabilidad, celda x, celda y)].
  ESTILO (opcional): como se pinta el mismo plano segun el entorno. {"Grosor": tiles de muro entre celdas (1 o 3), "Muro": [tiles de Colisiones], "Ruido": 0-1 (cuanto se come el borde, para que no salga recto), "Suelto": 0-1 (muros sueltos en los pasos abiertos), "Columna": tile de las esquinas}.
    Sin el: interior de paredes finas. Bosque = arboles en grosor 3 con ruido (niveles/bosque.py); ciudad = manzanas macizas de grosor 3 y calles de 5 (niveles/ciudad.py). Las zonas de botin son siempre edificios de pared fina, con su puerta.
    Ademas: "Abierto": 0-1 (bordes que se quedan sin muro ninguno: 0.9 = campo abierto), "Columnas": 0-1 (esquinas sueltas que llevan su tile), "Canal": tile de Suelos (2 de ancho, por el medio de los pasillos: agua de alcantarilla),
    "Cobertura": [tiles con los que se cubre uno; 13 y 12 van sueltos o en fila], "Detalle": [tiles de adorno del suelo],
    "Atraviesa": [tiles que se dibujan pero no chocan: 15, los arboles; jugador, enemigos y balas pasan]. Los que se quiera que cubran, fuera de esta lista (12, las rocas).
  CASAS (opcional) {"Separacion": celdas libres entre una y otra, "Cantidad": como mucho, "Tipos": [(id de ZonasBotin, ancho, alto, suelo, [tipos de caja])]}: edificios repartidos solos, ademas de los de BOTIN. Nunca encima de un portal, una salida, una emboscada ni una avenida.
    Un tipo puede llevar un sexto dato, PISOS: [(id de ZonasBotin, [tipos de caja], [enemigos que te esperan])], sus plantas altas de abajo arriba (ADR-150). Cada planta ocupa otro solar igual, cerrado y sin puerta a la calle, y se une con la de abajo por una escalera (lsInterior, pieza Pisos). Si no hay solar para todas, el edificio se queda con menos.
  TABIQUES 0-1 (opcional): lo que se parten por dentro los edificios de CASAS de mas de una celda: paredes con un hueco de 3 tiles entre celda y celda.
  Una celda None en PORTALES o EXTRACCION = que la busque el generador, separada de las demas.
  Espacios con forma propia (fase 210, ADR-113; todos opcionales):
  PASILLOS {"Filas": [y], "Columnas": [x]}: esas celdas son pasillos rectos que dan la vuelta al mapa; lo demas se abre a ellos (5 tiles de ancho con Grosor 3, 7 con Grosor 1),
  TARIMAS n: las primeras n SALAS estan en alto: pretil alrededor, el escalon al sur y siempre se entra por la escalera (tile 30),
  PISCINAS n: las n SALAS siguientes tienen agua en medio (6-7: el tema, con "Agua" 1) y un borde de baldosa,
  GONDOLAS 0-1: que parte de las celdas libres (y de cada sala entera) son tienda: estanterias en filas de este a oeste, con pasillo entre ellas. Ahi salen las cosas sueltas (Mapas.<Id>.Suelto),
  CALZADA tile de Suelos (31 = camino del tema): asfalto en las AVENIDAS, con flechas (25),
  SENDA {"Tile": 31, "Ancho": 2}: camino que une casas y salidas, sin arboles ni rocas encima.
  REPARTO (DatosGame.Mapas.<Id>.Reparto): reglas con las que lsReparto coloca salidas, puntos de interes, cajas y guardias en cada expedicion (Docs/37).
  SECTORES (opcional, ADR-167): el mapa se parte en regiones irregulares con papel y reglas propias. Que lleva cada una: sectores.py; las piezas dibujadas: niveles/estructuras.py.
Lo que no lleva celda se coloca al azar (misma semilla = mismo mapa); los guardias, lejos de las entradas."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "niveles"))
from sectores import ANCHO, INTENTOS, NoCabe, Sectores, celdas as celdas_de, corredor, estampa, gira, rellena
from estructuras import ESTRUCTURAS, LETRAS, PROPS, RELLENOS, SOLIDOS_PROPS, CHOCA
P = 8; M = P // 2  # M = tile central de una celda
def animar(suelo, deco, agua=0, exterior=0):
    """Pone los tiles animados del tema (nuevo_tema.py, 32-63) donde el plano ya tiene los quietos: el agua corre a lo largo de su canal y se queda quieta en estanques y cruces."""
    H, W = len(suelo), len(suelo[0]); es = [[bool(agua) and t in (6, 7, 32, 40, 48) for t in f] for f in suelo]
    def largo(x, y, dx, dy):
        n = 1
        for s in (1, -1):
            i = s
            while abs(i) < 9 and es[(y + dy * i) % H][(x + dx * i) % W]: n += 1; i += s
        return n
    for y in range(H):
        for x in range(W):
            if es[y][x]:
                h, v = largo(x, y, 1, 0), largo(x, y, 0, 1); suelo[y][x] = 40 if h > 2 * v else 48 if v > 2 * h else 32
                if 20 <= deco[y][x] <= 27 or deco[y][x] == 56: deco[y][x] = -1  # ni manchas ni charcos encima del agua
                if not es[y - 1][x] and deco[y][x] == -1: deco[y][x] = 28  # la sombra de la orilla de arriba: el agua queda hundida
            elif exterior and suelo[y][x] == 2 and (x * 7 + y * 13) % 3 == 0: suelo[y][x] = 56
            if deco[y][x] == 26 and not exterior and (x * 7 + y * 13) % 2: deco[y][x] = 56
INTERIOR = {"Grosor": 1, "Muro": [8], "Ruido": 0, "Suelto": 0, "Columna": 12, "Abierto": 0, "Columnas": .7, "Canal": -1, "Cobertura": [13, 13, 14], "Detalle": [20, 20, 21, 22, 23, 24, 26, 27], "Atraviesa": []}
PRETIL, ESCALERA, FLECHA = 29, 30, 25  # el pretil choca; los otros dos, no
def coloca(d, SE=None):
    """Pone celda a los PORTALES y a las EXTRACCION que no la traen: lo mas lejos posible de lo ya puesto."""
    NX, NY = d["CELDAS"]; rnd = random.Random(d["SEMILLA"] * 1000 + 17); lejos = lambda a, b: min(abs(a[0] - b[0]), NX - abs(a[0] - b[0])) + min(abs(a[1] - b[1]), NY - abs(a[1] - b[1]))
    no = {(x, y) for _, zx, zy, w, h, *_ in d["BOTIN"] for x in range(zx, zx + w) for y in range(zy, zy + h)}; libres = [(x, y) for x in range(NX) for y in range(NY) if (x, y) not in no and (not d.get("MASCARA") or d["MASCARA"][y][x] != ".")]; rnd.shuffle(libres)
    ya = [tuple(p[4:6]) for p in d["PORTALES"] if p[4] is not None] + [tuple(e[2:4]) for e in d["EXTRACCION"] if e[2] is not None] + [tuple(j[2:4]) for j in d["JEFES"]]
    def celda(papeles):  # con sectores, en los de esos papeles o, si no los hay, en uno tranquilo
        sitio = SE and ([c for c in libres if c not in ya and any(SE.es(SE.de[c], q) for q in papeles)] or [c for c in libres if c not in ya and SE.seguro(SE.de[c])])
        c = max((c for c in sitio or libres if c not in ya), key=lambda c: min((lejos(c, q) for q in ya), default=0)); ya.append(c); return c
    return {**d, "PORTALES": [(*p[:4], *celda(["Entrada", "Exploracion"]), *(p[6:] if SE else ())) if p[4] is None else p for p in d["PORTALES"]], "EXTRACCION": [(*e[:2], *celda(["Extraccion"]), *e[4:]) if e[2] is None else e for e in d["EXTRACCION"]]}
def casas(d, vale=lambda c: True, semilla=11, planos=None, papeles=()):
    """BOTIN con las casas de CASAS ya puestas: a cada una, el primer sitio al azar que deja su separacion (tambien al otro lado del borde, que da la vuelta)."""
    c = d["CASAS"]; NX, NY = d["CELDAS"]; rnd = random.Random(d["SEMILLA"] * 1000 + semilla if isinstance(semilla, int) else semilla); puestas = [b[1:5] for b in d["BOTIN"]]; botin = list(d["BOTIN"])
    ocupa = [(p[4], p[5], 1, 1) for p in d["PORTALES"]] + [(e[2], e[3], 1, 1) for e in d["EXTRACCION"]] + [(j[2], j[3], 1, 1) for j in d["JEFES"]] + [tuple(e[2:6]) for e in d["EMBOSCADAS"]] + [(0, f, NX, 2) for f in d.get("AVENIDAS", [])] + [(0, f, NX, 1) for f in d.get("PASILLOS", {}).get("Filas", [])] + [(k, 0, 1, NY) for k in d.get("PASILLOS", {}).get("Columnas", [])]
    hueco = lambda a, la, b, lb, n: max(0, min((b - a - la) % n, (a - b - lb) % n)) if (b - a) % n >= la and (a - b) % n >= lb else -1  # celdas libres entre dos tramos; -1 = se pisan
    aire = lambda p, q: max(hueco(p[0], p[2], q[0], q[2], NX), hueco(p[1], p[3], q[1], q[3], NY))
    def solar(w, h, aparte):
        sitios = [(x, y, w, h) for x in range(1, NX - w) for y in range(1, NY - h)]; rnd.shuffle(sitios)
        s = next((s for s in sitios if all(aire(s, q) >= aparte for q in puestas) and all(aire(s, q) >= 0 for q in ocupa) and all(vale((a, b)) for a in range(s[0], s[0] + w) for b in range(s[1], s[1] + h))), None)
        if s: puestas.append(s)
        return s
    alzan = []  # las plantas altas, cuando ya estan todos los edificios: lo que se quede sin solar es un piso, no una casa
    for k in range(c["Cantidad"]):
        tipo = c["Tipos"][k % len(c["Tipos"])]; plano = None; al_aire = False
        if isinstance(tipo, str):
            if tipo.startswith("@"):  # una al azar de esa familia que valga aqui
                puede = sorted(n for n, q in ESTRUCTURAS.items() if q["Categoria"] == tipo[1:] and set(q["Papeles"]) & set(papeles))
                assert puede, "no hay estructuras de %s para %s" % (tipo[1:], papeles)
                tipo = rnd.choice(puede)
            q = ESTRUCTURAS[tipo]; assert not papeles or set(q["Papeles"]) & set(papeles), "%s no es para un sector %s" % (tipo, papeles)
            al_aire = bool(q.get("Abierta")); plano = gira(q["Plano"], rnd.choice(q.get("Giros", range(8))))
            if q.get("Cambia"): plano = ["".join(rnd.choice(q["Cambia"][l]) if l in q["Cambia"] else l for l in f) for f in plano]
            cj = [rnd.choice(t) if isinstance(t, list) else t for t in q["Cajas"]]
            tropa = q.get("Tropa") if q.get("Tropa") and (q.get("Guardia", 1) >= 1 or rnd.random() < q["Guardia"]) else None
            tipo = (q["Zona"], (len(plano[0]) + 1) // P, (len(plano) + 1) // P, q["Suelo"], cj)
        z, w, h, suelo, cajas, *pisos = tipo; s = solar(w, h, c["Separacion"])
        if not s and k < c.get("Obligatorias", 0): raise NoCabe("no cabe %s" % c["Tipos"][k % len(c["Tipos"])])
        if s and plano and al_aire: d["ABIERTAS"].add(len(botin))
        if s and plano: planos[len(botin)] = plano; botin.append((z, *s, suelo, cajas, tropa) if tropa else (z, *s, suelo, cajas)); continue
        if s: botin.append((z, *s, suelo, cajas)); alzan.append((len(botin) - 1, suelo, pisos[0] if pisos else []))
    torres = []  # [indices en BOTIN de sus plantas, de abajo arriba]
    for i, suelo, pisos in alzan:
        t = [i]
        for z, cajas, tropa in pisos:
            s = solar(*botin[i][3:5], c["Separacion"]) or solar(*botin[i][3:5], 0)  # pared con pared: desde la calle, una manzana
            if not s: break
            botin.append((z, *s, suelo, cajas, tropa)); t.append(len(botin) - 1)
        if len(t) > 1: torres.append(t)
    return botin, torres
def prepara(d):
    """Con SECTORES: (sectores, ficha con sus celdas puestas, BOTIN con las casas de todos, torres, {indice en BOTIN: plano dibujado}). Prueba otro reparto del mapa mientras no quepa todo."""
    for intento in range(INTENTOS):
        try:
            SE = Sectores(d, intento); q = {**coloca(d, SE), "ABIERTAS": set()}; torres, planos = [], {}
            for k, s in enumerate(SE.lista):
                if not s["Reglas"]["CASAS"]: continue
                b, t = casas({**q, "CASAS": s["Reglas"]["CASAS"]}, lambda c: SE.de.get(c) == k, "%s|%s|casas%s" % (d["SEMILLA"], intento, s["Id"]), planos, s["Papeles"]); q = {**q, "BOTIN": b}; torres += t
            return SE, q, q["BOTIN"], torres, planos
        except NoCabe as e: porque = e
    raise SystemExit("%s: ningun reparto de sectores vale tras %d intentos: %s" % (d["ID"], INTENTOS, porque))
def genera(d):
    SE, planos, torres = None, {}, []
    if d.get("SECTORES"): SE, d, botin, torres, planos = prepara(d)
    else: d = {**coloca(d), "ABIERTAS": set()}
    if "CASAS" in d and not SE: botin, torres = casas(d, planos=planos)
    if "CASAS" in d or SE: d = {**d, "BOTIN": [b[:7] for b in botin], "EMBOSCADAS": d["EMBOSCADAS"] + [(11 + k, len(b[7]), *b[1:5], b[7]) for k, b in enumerate(b for b in botin if len(b) > 7 and b[7])]}
    altas = {i for t in torres for i in t[1:]}; planta = lambda c: c in zona and zona[c] in altas  # una planta alta no da a ningun sitio: solo a su escalera
    rnd = random.Random(d["SEMILLA"]); NX, NY = d["CELDAS"]; W, H = NX * P, NY * P
    if SE: assert W <= 150 and H <= 150, "mas de 150 tiles: sin medir en el motor (ADR-102)"; d = {**d, "SALAS": 0}
    regla = SE.regla if SE else lambda c, k: d.get(k)
    E = {**INTERIOR, **d.get("ESTILO", {})}; est = (lambda c: {**E, **(SE.lista[SE.de[c]]["Reglas"].get("ESTILO") or {})}) if SE else lambda c: E
    def linde(a, b):  # el estilo de la pared entre dos celdas
        if not SE or SE.de[a] == SE.de[b]: return est(a)
        l = SE.lista[SE.manda(a, b)]["Reglas"]["LINDE"]; return {**E, "Ruido": 0, **l} if l else est(a)
    G = E["Grosor"] // 2; pinta = random.Random(d["SEMILLA"] * 1000 + 3)  # con su propio azar: el estilo no cambia el plano
    grid = lambda v=-1: [[v] * W for _ in range(H)]
    suelo, col, deco = grid(), grid(), grid()
    celdas = celdas_de(d); hay = set(celdas)
    zona = {(x, y): i for i, (_, zx, zy, w, h, *_) in enumerate(d["BOTIN"]) for x in range(zx, zx + w) for y in range(zy, zy + h)}
    llaves = d.get("LLAVES", {}); cerrada = lambda c: c in zona and d["BOTIN"][zona[c]][0] in llaves
    avenida = {(x, (f + k) % NY): f for f in d.get("AVENIDAS", []) for k in (0, 1) for x in range(NX)}
    Q = d.get("PASILLOS", {}); avenida.update({(x, y): "p" if Q.get("Columnas") else ("p", y) for x, y in celdas if y in Q.get("Filas", []) or x in Q.get("Columnas", [])}); assert not set(avenida) & set(zona), "una zona de botin pisa la avenida o un pasillo"
    centro = lambda c: (c[0] * P + M, c[1] * P + M)
    usadas = {(p[4], p[5]) for p in d["PORTALES"]} | {(e[2], e[3]) for e in d["EXTRACCION"]} | {(j[2], j[3]) for j in d["JEFES"]}
    salas, sala = [], {}
    for x, y in rnd.sample(celdas, len(celdas)):
        w, h = rnd.choice([(2, 2), (3, 2), (2, 3)]); q = [(a, b) for a in range(x, x + w) for b in range(y, y + h)]
        if len(salas) < d["SALAS"] and all(a < NX and b < NY and (a, b) not in zona and (a, b) not in sala and (a, b) not in avenida for a, b in q): sala.update({k: len(salas) for k in q}); salas.append((x, y, w, h))
    alta = lambda c: c in sala and sala[c] < d.get("TARIMAS", 0); escalon = lambda a, b: (alta(a) or alta(b)) and sala.get(a) != sala.get(b)  # borde de una tarima
    # pasos entre celdas vecinas (b = la de la derecha o la de abajo de a): (celda, celda) -> "" muro | "puerta" (hueco de 2) | "paso" (de 3) | "nada"
    assert NX > 3 and NY > 3, "un nivel sin fin necesita al menos 4 x 4 celdas"
    junto = lambda c, dx, dy: ((c[0] + dx) % NX, (c[1] + dy) % NY)
    bordes = [(c, junto(c, *v)) for c in celdas for v in ((1, 0), (0, 1)) if junto(c, *v) in hay]
    hueco = lambda a, b: (b[0] * P, a[1] * P + desde.get((a, b), M - 1)) if a[1] == b[1] else (a[0] * P + desde.get((a, b), M - 1), b[1] * P)  # donde va la puerta de ese borde
    paso, desde = {}, {}  # desde = primer tile del hueco, si no es el del centro
    espacio = SE.espacios(set(zona) | usadas) if SE else {}
    region = {c: ("z", zona[c]) if c in zona else ("s", sala[c]) if c in sala else ("a", avenida[c]) if c in avenida else ("e", espacio[c]) if c in espacio else c for c in celdas}  # una zona de botin o una sala grande es un solo espacio
    def raiz(r):
        while padre[r] != r: r = padre[r]
        return r
    padre = {r: r for r in region.values()}
    for a, b in sorted(rnd.sample(bordes, len(bordes)), key=lambda q: (SE.clase(*q) if SE else 0, bool(SE) and SE.de[q[0]] != SE.de[q[1]] and (q[0] in zona or q[1] in zona), cerrada(q[0]) or cerrada(q[1]), escalon(*q) and not (alta(q[0]) and not alta(q[1]) and q[0][0] == q[1][0]))):  # lo que lleva llave, al final: una sola puerta y nada detras
        ra, rb = raiz(region[a]), raiz(region[b]); borde_zona = a in zona or b in zona
        if region[a] == region[b]: paso[a, b] = "nada"
        elif planta(a) or planta(b): paso[a, b] = ""
        elif escalon(a, b): paso[a, b] = "paso" if ra != rb and alta(a) and a[0] == b[0] else ""; padre[ra] = rb if paso[a, b] else padre[ra]  # solo se sube por el sur
        elif SE and ra != rb: padre[ra] = rb; paso[a, b] = "puerta" if borde_zona else SE.tipo(a, b, rnd)
        elif SE and (SE.de[a] != SE.de[b] or cerrada(a) or cerrada(b)): paso[a, b] = ""
        elif SE: paso[a, b] = "" if rnd.random() > (.12 if borde_zona else regla(a, "HUECOS")) else "puerta" if borde_zona else SE.tipo(a, b, rnd)
        elif ra != rb: padre[ra] = rb; paso[a, b] = "puerta" if borde_zona else rnd.choice(["puerta", "puerta", "puerta", "paso", "nada"])
        elif cerrada(a) or cerrada(b): paso[a, b] = ""
        else: paso[a, b] = "" if rnd.random() > (.12 if borde_zona else d["HUECOS"]) else "puerta" if borde_zona else rnd.choice(["puerta", "puerta", "paso", "nada"])
    if SE:
        SE.bocas(paso, lambda a, b: a not in zona and b not in zona, rnd)
        desde = {(a, b): rnd.randint(1, P - ANCHO[t]) for (a, b), t in paso.items() if t in ANCHO and a not in zona and b not in zona and rnd.random() < regla(a, "DESCENTRA")}
    al_aire = {c for c, i in zona.items() if i in d["ABIERTAS"]}  # una colina no es un edificio: sin paredes, techo, zona de botin ni lampara; sus cajas no se mueven
    paso.update({(a, b): "nada" for a, b in paso if (a in al_aire or b in al_aire) and all(c not in zona or c in al_aire for c in (a, b))})
    if d.get("TABIQUES") or SE:  # por dentro de un edificio: paredes con su hueco, sin dejar nada encerrado
        a_partir = lambda c: zona[c] not in planos  # una estructura ya trae sus paredes
        ta = random.Random(d["SEMILLA"] * 1000 + 19); casa_de = {c: c for c in zona}
        def cuarto(c):
            while casa_de[c] != c: c = casa_de[c]
            return c
        dentro = [q for q in bordes if q[0] in zona and zona.get(q[1]) == zona[q[0]] and paso[q] == "nada"]
        for a, b in ta.sample(dentro, len(dentro)):
            ra, rb = cuarto(a), cuarto(b); tabique = a_partir(a) and ta.random() < regla(a, "TABIQUES"); une = ra != rb; casa_de[ra] = rb
            if tabique: paso[a, b] = "paso" if une or ta.random() < .4 else ""
    if E["Abierto"] and not SE: paso = {(a, b): "nada" if t != "nada" and not escalon(a, b) and a not in zona and b not in zona and pinta.random() < E["Abierto"] else t for (a, b), t in paso.items()}
    abierto = lambda a, b: paso.get((a, b), paso.get((b, a), ""))
    for y in range(H):
        for x in range(W): suelo[y][x] = rnd.choice([0] * 9 + [1, 2, 3])
    if SE:
        for c in celdas:
            if regla(c, "SUELO"):
                for r in range(P):
                    for q in range(P): suelo[c[1] * P + r][c[0] * P + q] = pinta.choice(regla(c, "SUELO"))
    for (x, y), i in zona.items():
        if (x, y) in al_aire: continue
        s = d["BOTIN"][i][5]
        for r in range(y * P + 1, y * P + P + (1 if (x, y + 1) in zona and zona[x, y + 1] == i else 0)):
            for c in range(x * P + 1, x * P + P + (1 if (x + 1, y) in zona and zona[x + 1, y] == i else 0)): suelo[r][c] = s + (rnd.random() < .2)
    if E["Canal"] >= 0 or SE:
        for (a, b), t in paso.items():
            if est(a)["Canal"] < 0 or not t or a in zona or b in zona: continue
            for i in range(-1, P + 1):
                for j in (M - 1, M): x, y = ((a[0] * P + M + i) % W, a[1] * P + j) if a[1] == b[1] else (a[0] * P + j, (a[1] * P + M + i) % H); suelo[y][x] = est(a)["Canal"]
    if d.get("TARIMAS") or d.get("PISCINAS"):
        for i, (x, y, w, h) in enumerate(salas[:d.get("TARIMAS", 0) + d.get("PISCINAS", 0)]):
            for r in range(y * P + 1, (y + h) * P):
                for q in range(x * P + 1, (x + w) * P):
                    m = min(q - x * P, (x + w) * P - q, r - y * P, (y + h) * P - r)  # tiles hasta el borde de la sala
                    if i < d.get("TARIMAS", 0): suelo[r][q] = 4 + (pinta.random() < .2)
                    elif m > 2: suelo[r][q] = 6 + (pinta.random() < .4) if m > 3 else 4
    if d.get("CALZADA"):
        for f in d.get("AVENIDAS", []):
            for r in range(f * P + 1 + G, (f + 2) * P - G):
                for q in range(W): suelo[r % H][q] = d["CALZADA"]
    padre = {c: c for c in celdas}  # celdas que son la misma habitacion: una puerta entre dos de ellas no separa nada y se queda en hueco
    for (a, b), t in paso.items():
        if t == "nada": padre[raiz(a)] = raiz(b)
    puertas = []
    for (a, b), t in paso.items():
        if t == "nada": continue
        vertical = a[1] == b[1]
        if t == "puerta":
            q = d["PUERTA_BOTIN"] if a in zona or b in zona else rnd.choices(list(regla(a, "PUERTAS")), list(regla(a, "PUERTAS").values()))[0]
            k = next((llaves[d["BOTIN"][zona[c]][0]] for c in (a, b) if cerrada(c)), None); q = k[0] if k else q
            if q and raiz(a) != raiz(b): puertas.append((q + ("_V" if vertical else "_H"), *hueco(a, b), *((k[1],) if k else ())))
        fino = a in zona or b in zona; L = linde(a, b); G = L["Grosor"] // 2; i0 = desde.get((a, b), M - 1)  # fino = un edificio
        for i in range(0, P + 1):
            if t and i0 <= i < i0 + ANCHO[t]: continue
            if escalon(a, b):  # pretil a los lados y detras; delante, el escalon
                x, y = (b[0] * P % W, (a[1] * P + i) % H) if vertical else ((a[0] * P + i) % W, b[1] * P % H); col[y][x] = 8 if fino or (alta(a) and not vertical) else PRETIL if col[y][x] == -1 else col[y][x]; continue
            for g in ((0,) if fino else range(-G, G + 1)):
                if g and pinta.random() < L["Ruido"]: continue
                x, y = ((b[0] * P + g) % W, (a[1] * P + i) % H) if vertical else ((a[0] * P + i) % W, (b[1] * P + g) % H)
                if (x // P, y // P) in zona and not fino: continue
                if col[y][x] != 8: col[y][x] = 8 if fino else pinta.choice(L["Muro"])
    if len(hay) < NX * NY:  # fuera de la mascara, macizo; y la pared de las celdas que dan a ello por arriba o por la izquierda
        for x in range(NX):
            for y in range(NY):
                if (x, y) not in hay:
                    for r in range(P): col[y * P + r][x * P:x * P + P] = [8] * P
                    continue
                izq, arr = junto((x, y), -1, 0) not in hay, junto((x, y), 0, -1) not in hay
                for i in range(P):
                    if izq: col[y * P + i][x * P] = 8
                    if arr: col[y * P][x * P + i] = 8
                if junto((x, y), -1, -1) not in hay: col[y * P][x * P] = 8
    G = E["Grosor"] // 2; suyo = (lambda c: est(c)["Grosor"] // 2) if SE else lambda c: G
    for x in range(NX):          # esquinas sin muros alrededor: columna
        for y in range(NY):
            c, r = x * P, y * P
            if col[r][c] == -1 and not ((x, y) in avenida and (x, (y - 1) % NY) in avenida) and (rnd.random() < est((x, y))["Columnas"] or (x, y) in sala): col[r][c] = est((x, y))["Columna"]
    for x, y, w, h in salas:     # y en las salas grandes, columnas tambien entre celda y celda
        for a in range(x, x + w):
            for b in range(y + 1, y + h):
                if col[b * P][a * P + M] == -1: col[b * P][a * P + M] = E["Columna"]
    if E["Suelto"] or SE:        # bosque: algun arbol tambien en los claros grandes, lejos del centro de cada celda
        for x, y in celdas:
            a, b = pinta.choice([2, P - 2]), pinta.choice([2, P - 2])
            if (x, y) not in zona and pinta.random() < est((x, y))["Suelto"] and col[y * P + b][x * P + a] == -1: col[y * P + b][x * P + a] = pinta.choice(est((x, y))["Muro"])
    fijas_caja = {i: estampa(col, deco, d["BOTIN"][i][1] * P, d["BOTIN"][i][2] * P, q, CHOCA, suelo) for i, q in planos.items()}
    emboscada = {(a, b) for e in d["EMBOSCADAS"] for a in range(e[2], e[2] + e[4]) for b in range(e[3], e[3] + e[5])}
    tienda = set(); mojada = lambda c: d.get("TARIMAS", 0) <= sala.get(c, -1) < d.get("TARIMAS", 0) + d.get("PISCINAS", 0)
    if d.get("GONDOLAS"):
        g = random.Random(d["SEMILLA"] * 1000 + 13); suerte = {k: g.random() < d["GONDOLAS"] for k in range(len(salas))}
        tienda = {c for c in celdas if c not in zona and c not in avenida and c not in emboscada and not alta(c) and not mojada(c) and (suerte[sala[c]] if c in sala else g.random() < d["GONDOLAS"])}
        for x, y in tienda:  # dos filas por celda con el centro libre: cruzan el borde si al otro lado tambien hay tienda
            for b in (2, P - 2):
                for a in [1 + G, 2] + [P - 2, P - 1 - G]: col[y * P + b][x * P + a] = 14
                if junto((x, y), -1, 0) in tienda and abierto(junto((x, y), -1, 0), (x, y)) == "nada" and not G: col[y * P + b][x * P] = 14
    # lo que pide una celda concreta y lo que se reparte al azar
    fijas = set(usadas); libres = [c for c in celdas if c not in zona and c not in usadas]; rnd.shuffle(libres)
    corto = lambda d, n: min(abs(d), n - abs(d)); lejos = lambda c, l, n: all(corto(c[0] - q[0], NX) + corto(c[1] - q[1], NY) >= n for q in l)
    entradas = []
    if SE:  # en los sectores de entrada, lo mas separadas que quepan
        for n in (5, 4, 3, 2):
            for c in libres:
                if SE.es(SE.de[c], "Entrada") and len(entradas) < d["ENTRADAS"] and lejos(c, entradas, n): entradas.append(c)
    for c in libres if not SE else []:
        if len(entradas) < d["ENTRADAS"] and lejos(c, entradas, 5): entradas.append(c)
    assert len(entradas) == d["ENTRADAS"], "no caben %d entradas separadas" % d["ENTRADAS"]
    def hacia(c):  # angulo hacia un paso abierto
        return next(ang for (dx, dy), ang in (((1, 0), 0), ((0, 1), 90), ((-1, 0), 180), ((0, -1), 270)) if abierto(c, junto(c, dx, dy)))
    ap = [(*centro(c), hacia(c)) for c in entradas]
    vecinas = {junto(c, dx, dy) for c in entradas for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
    libres = [c for c in libres if c not in entradas]
    # rondas: de punto en punto por celdas unidas para quien la hace (los que no abren puertas, sin ellas), y vuelta al primero
    def red(abre):
        r = {c: [] for c in celdas if c not in zona and c not in entradas}; ph = {q[1:3] for q in puertas}
        for (a, b), t in paso.items():
            if t and a in r and b in r and (abre or hueco(a, b) not in ph): r[a].append(b); r[b].append(a)
        return r
    def distancias(r, c):
        v, cola = {c: 0}, [c]
        for x in cola:
            for y in r[x]:
                if y not in v: v[y] = v[x] + 1; cola.append(y)
        return v
    rutas, patrullas = {}, []
    for n, (puntos, salto, abre) in d["RUTAS"].items():
        r = red(abre); mejor = max((distancias(r, c) for c in r), key=len); ini = [c for c in mejor if not any(c in q for q in rutas.values())] or list(mejor); q = [rnd.choice(sorted(ini))]
        while len(q) < puntos:
            v = distancias(r, q[-1]); quedan = [c for c in v if c not in q and c not in usadas]; assert quedan, "la ruta %s no cabe: menos puntos o mas HUECOS" % n
            cerca = min(abs(v[c] - salto) for c in quedan); q.append(rnd.choice(sorted(c for c in quedan if abs(v[c] - salto) == cerca)))
        rutas[n] = q; patrullas += [(n, i, *centro(c)) for i, c in enumerate(q)]
    en_ruta = {c for q in rutas.values() for c in q}; usadas |= en_ruta
    guardias = []; sitios = iter([c for c in libres if lejos(c, entradas, 3) and c not in en_ruta])
    for t in d["GUARDIAS"]:
        t, ruta = t if isinstance(t, tuple) else (t, ""); c = rutas[ruta][0] if ruta else next(sitios, None); assert c, "no caben todos los guardias"
        guardias.append((t, *centro(c), rnd.choice([0, 90, 180, 270]), ruta)); usadas.add(c)
    escaleras, pisa = [], set()  # de planta en planta: la que sube y la que baja, en el mismo sitio de las dos (2 x 2 tiles contra una pared al norte y otros 2 delante)
    for n, t in enumerate(torres):
        puestas_e = []
        for k, (i, j) in enumerate(zip(t, t[1:])):
            (_, ax, ay, w, h, *_), (_, bx, by, *_) = d["BOTIN"][i], d["BOTIN"][j]
            vale = lambda zx, zy, x, y: all(col[zy * P + y - 1][zx * P + x + q] != -1 for q in (0, 1)) and all(col[zy * P + y + r][zx * P + x + q] == -1 for q in (-1, 0, 1, 2) for r in range(4) if not (q in (-1, 2) and r < 2))
            sitios = [(x, y) for y in [r * P + 1 for r in range(h)] for x in range(1, w * P - 2) if all(abs(x - q[0]) > 4 or abs(y - q[1]) > 4 for q in puestas_e) and vale(ax, ay, x, y) and vale(bx, by, x, y)]
            assert sitios, "no cabe la escalera del piso %d en el edificio %s" % (k + 1, d["BOTIN"][i][:5])
            x, y = random.Random(d["SEMILLA"] * 1000 + 23 + n * 10 + k).choice(sitios); puestas_e.append((x, y)); ids = ["%s_Esc%d_%d%s" % (d["ID"], n + 1, k + 1, s) for s in "ab"]
            escaleras += [(ids[0], "", ids[1], str(k + 1), ax * P + x, ay * P + y, "EscaleraSube", 32, 66), (ids[1], "", ids[0], str(k), bx * P + x, by * P + y, "EscaleraBaja", 32, 66)]
            pisa |= {(zx * P + x + q, zy * P + y + r) for zx, zy in ((ax, ay), (bx, by)) for q in range(-1, 3) for r in range(4)}
    pasillo = set()
    if SE:
        pas = random.Random(d["SEMILLA"] * 1000 + 29)
        for c in celdas:
            if c not in zona and c not in emboscada and regla(c, "CORREDOR") and pas.random() < regla(c, "CORREDOR"): corredor(col, c, pas); pasillo.add(c)
        con_centro = usadas | set(entradas)
        for c in celdas:
            if c in pasillo: continue
            w = regla(c, "RELLENO"); q = rnd.choices(list(w), list(w.values()))[0] if w and c not in zona and c not in emboscada else ""
            if q and rellena(col, c, RELLENOS[q], LETRAS, rnd, c in con_centro): usadas.add(c)
    F = P - 1; ESQ = [(1, 1), (F, 1), (1, F), (F, F)]; cajas = []
    for i, (bid, x, y, w, h, _, tipos) in enumerate(d["BOTIN"]):
        sitios = fijas_caja[i] if i in fijas_caja else [(cx * P + a, cy * P + b) for cx in range(x, x + w) for cy in range(y, y + h) for a, b in ESQ]; sitios = [s for s in sitios if col[s[1]][s[0]] == -1 and s not in pisa]
        for t, s in zip(tipos, rnd.sample(sitios, min(len(tipos), len(sitios)))): cajas.append((t, *s))  # una estructura estrecha puede quedarse con una menos
    sitios = [c for c in libres if c not in vecinas and c not in pasillo and not (SE and SE.es(SE.de[c], "Entrada"))]
    for t, c in zip(d["CAJAS"], rnd.sample(sitios, len(d["CAJAS"]))):
        G = suyo(c); LIB = [(1 + G, 1 + G), (F - G, 1 + G), (1 + G, F - G), (F - G, F - G)]  # rincones de una celda de fuera
        a, b = rnd.choice([q for q in LIB if not E["Suelto"] and not SE or col[c[1] * P + q[1]][c[0] * P + q[0]] == -1] or [(M, M - 1)]); cajas.append((t, c[0] * P + a, c[1] * P + b))
    # coberturas y detalles
    for c in libres:
        if c in usadas or c in vecinas or c in tienda or c in pasillo or SE and regla(c, "RELLENO") or rnd.random() > .45: continue
        x, y = centro(c); t = rnd.choice(est(c)["Cobertura"]); a, b = rnd.choice([((0, 0), (1, 0)), ((0, 0), (0, 1)), ((-1, 0), (0, 0), (1, 0)), ((0, 0),)]) if t in (12, 13) else ((0, 0), (1, 0)), 0
        for dx, dy in a:
            if col[y + dy][x + dx] == -1: col[y + dy][x + dx] = t
    for c in celdas:             # en el agua y en la calzada no hay muebles
        if mojada(c) or d.get("CALZADA") and c in avenida:
            for r in range(P):
                for q in range(P):
                    x, y = c[0] * P + q, c[1] * P + r
                    if col[y][x] in (13, 14, 15) or col[y][x] == 12 and suelo[y][x] == d.get("CALZADA"): col[y][x] = -1
    oscuras = {(x + a, y + b) for x, y in rnd.sample([(x, y) for x in range(0, NX - 2) for y in range(0, NY - 2)], d["OSCURAS"]) for a in range(3) for b in range(3)}
    for c in celdas:
        x, y = centro(c)
        if col[y][x] == -1 and (c in zona and c not in al_aire or c not in oscuras and rnd.random() < regla(c, "LUZ")): deco[y][x] = rnd.choice([16, 17])
        for _ in range(rnd.choice([0, 1, 2, 3])):
            a, b = c[0] * P + rnd.randint(1, F), c[1] * P + rnd.randint(1, F)
            if col[b][a] == -1 and deco[b][a] == -1 and not mojada(c): deco[b][a] = rnd.choice(est(c)["Detalle"])
    if d.get("SENDA"):           # de casa en casa y a las salidas, por celdas unidas; el portal de cada casa es la celda de fuera de su puerta
        puerta_de = {}; [puerta_de.setdefault(zona[z], f) for (a, b), t in paso.items() if t for z, f in ((a, b), (b, a)) if z in zona and f not in zona]
        red_s = {c: [q for v in ((1, 0), (0, 1), (-1, 0), (0, -1)) for q in [junto(c, *v)] if q not in zona and abierto(c, q)] for c in celdas if c not in zona}; metas = [puerta_de[k] for k in sorted(puerta_de)] + [(e[2], e[3]) for e in d["EXTRACCION"]]; hecho = {metas[0]}
        lados = [(z, f) for (a, b), t in paso.items() if t for z, f in ((a, b), (b, a)) if z in zona and puerta_de[zona[z]] == f]
        def tramo(a, b):         # dos tiles de ancho, de centro a centro
            v = 0 if a[1] == b[1] else 1; s = 1 if b == junto(a, *((1, 0) if v == 0 else (0, 1))) else -1
            for i in range(-1 if s > 0 else 0, P + 1):
                for j in range(-1, d["SENDA"].get("Ancho", 2) - 1):
                    x, y = ((a[0] * P + M + s * i) % W, a[1] * P + M + j) if v == 0 else (a[0] * P + M + j, (a[1] * P + M + s * i) % H)
                    if (x // P, y // P) in zona or col[y][x] in (8, 9, 10, 11): continue
                    suelo[y][x] = d["SENDA"]["Tile"]; col[y][x] = -1; deco[y][x] = -1 if deco[y][x] in range(20, 28) else deco[y][x]
        for m1 in metas[1:]:     # cada meta, al camino ya hecho mas cercano
            v, cola = {m1: None}, [m1]
            for c in cola:
                if c in hecho: break
                for q in red_s[c]:
                    if q not in v: v[q] = c; cola.append(q)
            if c not in hecho: continue
            while c is not None:
                hecho.add(c)
                if v[c] is not None: tramo(c, v[c])
                c = v[c]
        for z, f in lados: tramo(f, z)
    if d.get("CALZADA"):
        for f in d.get("AVENIDAS", []):
            for q in range(2, W, 6):
                y = ((f + 1) * P) % H
                if col[y][q] == -1 and deco[y][q] in (-1, *range(20, 28)): deco[y][q] = FLECHA
    for e in d["EXTRACCION"]: x, y = centro((e[2], e[3])); deco[y][x] = 19
    for x, y in pisa: deco[y][x] = -1
    for y in range(H):           # el muro con suelo debajo ensena su cara; al pie, una sombra suave
        for x in range(W):
            z = (y + 1) % H
            if col[y][x] != 8 or 8 <= col[z][x] <= 11: continue
            col[y][x] = rnd.choice([9] * 14 + [10, 11])
            if col[z][x] == -1 and deco[z][x] == -1: deco[z][x] = 28
    for (a, b), t in paso.items():
        if t == "paso" and escalon(a, b):
            for i in (-1, 0, 1): deco[b[1] * P][a[0] * P + M + i] = ESCALERA
    pasos = []  # un paso entre mapas parece lo que es: escalera, ventana o tunel contra un muro al norte; sin muro donde ponerlo, una escalera que baja en el suelo
    for p in d["PORTALES"]:
        x0, y0 = p[4] * P, p[5] * P; forma = p[6] if len(p) > 6 else "EscaleraSube"; vacio = lambda x, y: col[y % H][x % W] == -1
        sitios = [(x, y) for y in range(y0 + 1, y0 + P - 3) for x in range(x0 + 1, x0 + P - 2) if all(vacio(x + i, y + j) for i in (0, 1) for j in range(4)) and all(8 <= col[(y - 1) % H][(x + i) % W] <= 11 for i in (0, 1))]
        if forma == "EscaleraBaja" or not sitios: forma = "EscaleraBaja"; x, y = centro((p[4], p[5])); sal = (80, 32) if vacio(x + 2, y) and vacio(x + 3, y + 1) else (32, 66)
        else: (x, y), sal = min(sitios, key=lambda q: abs(q[0] - x0 - M)), (32, 66)
        pasos.append((*p[:4], x, y, forma, *sal))
    for y in range(H):
        for x in range(W):
            if col[y][x] in (E["Atraviesa"] if not SE else (15,)):
                if deco[y][x] not in (18, 19): deco[y][x] = col[y][x]
                col[y][x] = -1
    spawn = []; zonas = []
    for z, n, x, y, w, h, tipos in d["EMBOSCADAS"]:
        zonas.append((z, n, x * P, y * P, w * P + 1, h * P + 1)); cs = [(a, b) for a in range(x, x + w) for b in range(y, y + h)]; rnd.shuffle(cs)
        for i, t in enumerate(tipos):
            c = cs[i % len(cs)]; s = next(q for q in rnd.sample([(2, 2), (F - 1, 2), (2, F - 1), (F - 1, F - 1)], 4) if col[c[1] * P + q[1]][c[0] * P + q[0]] == -1 and (c[0] * P + q[0], c[1] * P + q[1]) not in {(k[1], k[2]) for k in cajas} | pisa)
            spawn.append(("%s_Z%d_%d" % (d["ID"], z, i + 1), z, t, c[0] * P + s[0], c[1] * P + s[1]))
    # celdas que cambian: sueltas, sin nada importante dentro. Con su propio azar, para no mover el resto del mapa
    cuantas, grupo = d.get("SALAS_CAMBIAN", (0, ""))
    aptas = [c for c in celdas if c not in zona and c not in sala and c not in usadas and c not in entradas and c not in emboscada and not any(c in q for q in desde)]; assert len(aptas) >= cuantas, "solo caben %d celdas que cambian" % len(aptas)
    cambian = sorted(random.Random(d["SEMILLA"] * 1000 + 7).sample(aptas, cuantas))
    paleta = d.get("PALETA") or {}; animar(suelo, deco, paleta.get("Agua"), paleta.get("Exterior"))
    m = {k: v for k, v in d.items() if k not in ("PORTALES", "EXTRACCION", "GUARDIAS", "CAJAS", "JEFES", "BOTIN", "PUERTAS", "RUTAS", "PATRULLAS", "SALAS_CAMBIAN", "CASAS", "PASILLOS", "TARIMAS", "PISCINAS", "GONDOLAS", "CALZADA", "SENDA", "TABIQUES", "SECTORES", "ABIERTAS")}
    m.update(BUCLE=1, W=W, H=H, T=32, suelo=suelo, col=col, deco=deco, TILE_HIT_COL=list(range(8, 16)) + [PRETIL] + (SOLIDOS_PROPS if d.get("PALETA", {}).get("Props") else []), JUGADOR=ap[0][:2], APARICIONES=ap, GUARDIAS=guardias, PATRULLAS=patrullas, GRUPOS=d["PATRULLAS"], CAJAS=cajas, PUERTAS=puertas, ZONAS=zonas, SPAWNERS=spawn, ENLACES=d.get("ENLACES", []),
             PORTALES=pasos + escaleras, PLANTAS=[i in altas for i in range(len(d["BOTIN"])) if i not in d["ABIERTAS"]], CAJAS_FIJAS={(x, y) for _, x, y in cajas if (x // P, y // P) in al_aire}, EXTRACCION=[(e[0], e[1], *centro((e[2], e[3]))) for e in d["EXTRACCION"]], TIPOS_SALIDA={e[0]: e[4] for e in d["EXTRACCION"] if len(e) > 4}, JEFES=[(j[0], j[1], *centro((j[2], j[3]))) for j in d["JEFES"]],
             SALAS_CAMBIAN=[(grupo, x * P + 1, y * P + 1, P - 1, P - 1) for x, y in cambian],
             ZONAS_BOTIN=[(b[0], b[1] * P + 1, b[2] * P + 1, b[3] * P - 1, b[4] * P - 1) for i, b in enumerate(d["BOTIN"]) if i not in d["ABIERTAS"]])
    if SE: m["SECTORES"] = {"Celdas": " ".join("".join(chr(65 + SE.de.get((x, y), 0)) for x in range(NX)) for y in range(NY)), "Lista": [{"Id": s["Id"], "Papeles": s["Papeles"], "Riesgo": s["Riesgo"]} for s in SE.lista]}
    def comprobar():
        pie = {e[0]: (e[4] + 1, e[5] + 2) for e in escaleras}; sube = {pie[e[0]]: [pie[e[2]]] for e in escaleras}; vis, pila = {ap[0][:2]}, [ap[0][:2]]
        while pila:
            c, r = pila.pop()
            for q in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1), *(sube.get((c, r)) or ())):
                q = (q[0] % W, q[1] % H)
                if q not in vis and col[q[1]][q[0]] == -1: vis.add(q); pila.append(q)
        pts = [a[:2] for a in ap] + [p[4:6] for p in m["PORTALES"]] + [e[2:] for e in m["EXTRACCION"]] + [q[2:] for q in patrullas] + [g[1:3] for g in guardias] + [c[1:] for c in cajas] + [s[3:] for s in spawn] + [j[2:] for j in m["JEFES"]]
        malos = [q for q in pts if q not in vis]; assert not malos, malos
        if SE:  # y ademas: el cuerpo mas grande llega a todas partes, y de cualquier entrada a cualquier salida se va sin pisar un sector de riesgo
            def anda(ini, vale):
                v, pila = {ini}, [ini]
                while pila:
                    c, r = pila.pop()
                    for q in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                        q = (q[0] % W, q[1] % H)
                        if q not in v and vale(*q): v.add(q); pila.append(q)
                return v
            v = anda(ap[0][:2], lambda x, y: all(col[(y + b) % H][(x + a) % W] == -1 for a in (0, 1) for b in (0, 1))); fuera = [a[:2] for a in ap] + [e[2:] for e in m["EXTRACCION"]] + [q[2:] for q in patrullas]
            malos = [q for q in fuera if not any(((q[0] - a) % W, (q[1] - b) % H) in v for a in (0, 1) for b in (0, 1))]; assert not malos, ("un enemigo grande no llega a", malos)
            v = anda(ap[0][:2], lambda x, y: col[y][x] == -1 and not SE.es(SE.de[x // P, y // P], "AltoRiesgo")); malos = [q for q in fuera[:len(ap) + len(d["EXTRACCION"])] if q not in v]; assert not malos, ("solo se llega cruzando alto riesgo a", malos)
    m["comprobar"] = comprobar
    return m
