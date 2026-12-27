"""Ver, medir y comparar planos de niveles (Docs/39 §6). Solo lee: ni toca el proyecto ni necesita GDevelop.
  python3 Herramientas/planos.py <que>... [--semillas=N | --semillas=3,7,9] [--fotos=carpeta] [--hoja]
<que> = un mapa del juego (Nivel0, Centro...), una ficha (Herramientas/niveles/bosque.py) o una plantilla (Bunker, Oficinas...). Sin nada: todos los mapas del juego.
--semillas: prueba esas semillas de la plantilla o la ficha (N = de la 1 a la N) y dice cuanto cambian entre si. --fotos: un PNG por plano; con --hoja, ademas, todos juntos.
Acaba con error si algun plano no sirve (ERROR). Los avisos no lo paran: son cosas que mirar. Medidas (la misma cuenta para todos):
  libre % de tiles por los que se anda · amplio % del suelo que cabe en un cuadrado despejado de 9 x 9 tiles · vista = a cuantos px esta la pared, mediana en todas direcciones
  cubierto % de tiroteos a 6-11 tiles en los que hay donde taparse a 8 tiles o menos · salas y conexiones (huecos entre salas) · obligados = conexiones por las que hay que pasar si o si · sin salida = salas con un solo hueco"""
import sys, os, json, math, random, time, importlib.util, statistics as st
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(A, "niveles")]
from gd import cargar, gvar, to_py, escena, planos_de
P = 8; BAJO = {12, 13, 14, 15, 29}  # lo que tapa pero no corta la vista de un mapa
LETRA = {"Contenedor": "cajas", "PuntoExtraccion": "salidas", "PuntoAparicion": "entradas", "Portal": "portales", "PuntoPatrulla": "rondas", "EnemySpawner": "emboscadas"}
# que se espera de cada perfil: (minimo, maximo). Al aire libre casi no hay huecos que contar, asi que sus obligados no dicen nada. Se lee de PERFIL en la plantilla; sin el, solo lo comun
PERFILES = {"Laberintico": {"amplio": (3, 20), "vista": (96, 260), "cubierto": (80, 100), "obligados": (5, 30)}, "Exterior": {"amplio": (45, 85), "vista": (480, 9999), "cubierto": (75, 100)}, "Hibrido": {"amplio": (20, 50), "vista": (200, 640), "cubierto": (80, 100), "obligados": (3, 25)}}

def de_ficha(m, nombre):
    pt = {"cajas": [c[1:3] for c in m["CAJAS"]], "salidas": [e[2:4] for e in m["EXTRACCION"]], "entradas": [a[:2] for a in m["APARICIONES"]], "portales": [q[4:6] for q in m["PORTALES"]], "rondas": [q[2:4] for q in m["PATRULLAS"]], "emboscadas": [s[3:5] for s in m["SPAWNERS"]], "guardias": [g[1:3] for g in m["GUARDIAS"]]}
    s = m.get("SECTORES"); return {"Nombre": nombre, "W": m["W"], "H": m["H"], "col": m["col"], "deco": m["deco"], "puntos": pt, "zonas": [z[1:5] for z in m["ZONAS_BOTIN"]], "puertas": [q[1:3] for q in m["PUERTAS"]], "sectores": s and {"Celdas": s["Celdas"].split(" "), "Lista": s["Lista"]}, "perfil": m.get("PERFIL", ""), "falla": m["comprobar"]}
def de_escena(p, D, mid, nombre=None):
    nombre = nombre or D["Mapas"][mid]["Escena"]; e = escena(p, nombre); capa = {}
    for i in e["instances"]:
        for q in i["stringProperties"]:
            if q["name"] == "tilemap": capa[i["name"]] = json.loads(q["value"])["layers"][0]["tiles"]
    limpia = lambda g: [[-1 if t == -1 else t & 0x1FFFFFFF for t in f] for f in g]; pt = {k: [] for k in [*LETRA.values(), "guardias"]}; zonas, puertas = [], []
    for i in e["instances"]:
        q = (int(i["x"] // 32), int(i["y"] // 32)); v = {a["name"]: a.get("value") for a in i.get("initialVariables", [])}
        if i["name"] in LETRA: pt[LETRA[i["name"]]].append(q)
        elif i["name"] in D["Enemigos"]: pt["guardias"].append(q)
        elif i["name"] == "Puerta": puertas.append(q)
        elif i["name"] == "ZonaTrigger" and v.get("Botin"): zonas.append((*q, int(i["width"] // 32), int(i["height"] // 32)))
    s = (D["Mapas"][mid].get("Planos") or {}).get(nombre); return {"Nombre": mid if nombre == D["Mapas"][mid]["Escena"] else nombre, "W": len(capa["Colisiones"][0]), "H": len(capa["Colisiones"]), "col": limpia(capa["Colisiones"]), "deco": limpia(capa["Decoraciones"]), "puntos": pt, "zonas": zonas, "puertas": puertas, "sectores": s and s.get("Celdas") and {"Celdas": s["Celdas"].split(" "), "Lista": [{**x, "Riesgo": max(D["Papeles"][q]["Riesgo"] for q in x["Papeles"])} for x in s["Sectores"]]}, "perfil": "", "falla": None}

def salas(q):
    """(sala de cada celda, [(celda a, celda b, tile del hueco)], {indice de las que son paso obligado}): las mismas habitaciones que cartografia.py"""
    W, H, col = q["W"], q["H"], q["col"]; NX, NY = W // P, H // P; padre = {(x, y): (x, y) for x in range(NX) for y in range(NY)}; con = []
    def raiz(c):
        while padre[c] != c: c = padre[c]
        return c
    for x, y in list(padre):
        for d, b in ((1, ((x + 1) % NX, y)), (0, (x, (y + 1) % NY))):
            t = [(b[0] * P, y * P + k) if d else (x * P + k, b[1] * P) for k in range(P)]; L = [col[v][u] == -1 for u, v in t] + [False]
            if sum(L[1:P]) >= 5: padre[raiz((x, y))] = raiz(b); continue
            k = 1
            while k < P:
                if not L[k]: k += 1; continue
                j = k
                while L[j + 1]: j += 1
                con.append(((x, y), b, t[(k + j) // 2])); k = j + 1
    de = {c: raiz(c) for c in padre}; ady = {}
    for i, (a, b, _) in enumerate(con):
        if de[a] != de[b]: ady.setdefault(de[a], []).append((de[b], i)); ady.setdefault(de[b], []).append((de[a], i))
    orden, bajo, solo = {}, {}, set()  # puentes (Tarjan), sin recursion
    for r in set(de.values()):
        if r in orden: continue
        orden[r] = bajo[r] = len(orden); pila = [(r, -1, iter(ady.get(r, ())))]
        while pila:
            c, por, it = pila[-1]; s = next(it, None)
            if s is None:
                pila.pop()
                if pila:
                    pa = pila[-1][0]; bajo[pa] = min(bajo[pa], bajo[c])
                    if bajo[c] > orden[pa]: solo.add(por)
            elif s[1] == por: continue
            elif s[0] in orden: bajo[c] = min(bajo[c], orden[s[0]])
            else: orden[s[0]] = bajo[s[0]] = len(orden); pila.append((s[0], s[1], iter(ady.get(s[0], ()))))
    return de, con, solo
def despejado(col, W, H, r):
    """Tiles que caben en un cuadrado libre de lado 2r + 1."""
    v = [[col[y][x] == -1 for x in range(W)] for y in range(H)]
    for _ in range(r):
        h = [[f[x - 1] and f[x] and f[(x + 1) % W] for x in range(W)] for f in v]; v = [[h[y - 1][x] and h[y][x] and h[(y + 1) % H][x] for x in range(W)] for y in range(H)]
    return {((x + a) % W, (y + b) % H) for y in range(H) for x in range(W) if v[y][x] for a in range(-r, r + 1) for b in range(-r, r + 1)}
def mide(q, donde=None, tiros=200):
    """Medidas del plano entero o, con donde = conjunto de tiles, de esa parte."""
    W, H, col = q["W"], q["H"], q["col"]; F = [(x, y) for y in range(H) for x in range(W) if col[y][x] == -1 and (donde is None or (x, y) in donde)]; rnd = random.Random(1)
    if "ancho9" not in q: q["ancho9"] = despejado(col, W, H, 4)
    t = lambda x, y: col[int(y // 1) % H][int(x // 1) % W]; vista = []
    for x, y in rnd.choices(F, k=150):
        for i in range(12):
            r, c, s = 0, math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)
            while r < 40 and (t(x + .5 + c * r, y + .5 + s * r) == -1 or t(x + .5 + c * r, y + .5 + s * r) in BAJO): r += .5
            vista.append(r * 32)
    def tiro(a, b, c, d):
        n = max(1, int(math.hypot(c - a, d - b) * 3)); return all(t(a + (c - a) * i / n, b + (d - b) * i / n) == -1 for i in range(n + 1))
    hay = bien = 0; giros = [(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(16)]
    for _ in range(tiros * 30):
        if hay >= tiros: break
        x, y = rnd.choice(F); a, r = rnd.random() * 6.283, rnd.uniform(6, 11); x, y = x + .5, y + .5; ex, ey = x + math.cos(a) * r, y + math.sin(a) * r
        if not tiro(x, y, ex, ey): continue
        hay += 1; bien += any(t(cx, cy) == -1 and math.hypot(cx - x, cy - y) >= 4 and not tiro(x, y, cx, cy) and tiro(ex, ey, cx, cy) for k in range(1, 9) for c, s in giros for cx, cy in [(math.floor(ex + c * k) + .5, math.floor(ey + s * k) + .5)])
    return {"libre": round(100 * len(F) / (len(donde) if donde else W * H)), "amplio": round(100 * sum(c in q["ancho9"] for c in F) / len(F)), "vista": round(st.median(vista)), "cubierto": round(100 * bien / max(1, hay))}
def anda(q, ini, vale):
    W, H = q["W"], q["H"]; v, pila = {ini}, [ini]
    while pila:
        x, y = pila.pop()
        for c in (((x + 1) % W, y), ((x - 1) % W, y), (x, (y + 1) % H), (x, (y - 1) % H)):
            if c not in v and vale(*c): v.add(c); pila.append(c)
    return v
def analiza(q):
    """Medidas, sectores, ERRORES (el plano no sirve) y avisos (hay que mirarlo)."""
    col, W, H = q["col"], q["W"], q["H"]; de, con, solo = salas(q); m = mide(q); er, av = [], []; grado = {}
    for a, b, _ in con:
        if de[a] != de[b]:
            for c in (a, b): grado[de[c]] = grado.get(de[c], 0) + 1
    entre = sum(de[a] != de[b] for a, b, _ in con); S = set(de.values())
    m.update({"salas": len(S), "conexiones": entre, "obligados": round(100 * len(solo) / max(1, entre)), "sin salida": round(100 * sum(grado.get(s, 0) <= 1 for s in S) / len(S))}); q["red"] = (de, con, solo)
    if q["falla"]:
        try: q["falla"]()
        except AssertionError as e: er.append(str(e))
    else:  # una escena: las plantas altas no se alcanzan andando, asi que solo se mira lo que no esta en una zona de botin
        v = anda(q, q["puntos"]["entradas"][0], lambda x, y: col[y][x] == -1); er += ["%s sin camino: %s" % (k, c) for k, l in q["puntos"].items() for c in l if c not in v and k != "portales" and not any(a <= c[0] < a + w and b <= c[1] < b + h for a, b, w, h in q["zonas"])]
    ss = {}
    if q["sectores"]:
        L, G = q["sectores"]["Lista"], q["sectores"]["Celdas"]; k = lambda c: ord(G[c[1]][c[0]]) - 65; toca = {i: {} for i in range(len(L))}
        for a, b, _ in con:
            if k(a) != k(b): toca[k(a)][k(b)] = toca[k(a)].get(k(b), 0) + 1; toca[k(b)][k(a)] = toca[k(b)].get(k(a), 0) + 1
        for (x, y) in de:  # y las fronteras abiertas del todo
            for b in (((x + 1) % (W // P), y), (x, (y + 1) % (H // P))):
                if de[x, y] == de[b] and k((x, y)) != k(b): toca[k((x, y))][k(b)] = toca[k((x, y))].get(k(b), 0) + 1; toca[k(b)][k((x, y))] = toca[k(b)].get(k((x, y)), 0) + 1
        for i, s in enumerate(L):
            t = {(c[0] * P + a, c[1] * P + b) for c in de if k(c) == i for a in range(P) for b in range(P)}
            ss[s["Id"]] = {"papel": "/".join(s["Papeles"]), "riesgo": s["Riesgo"], "celdas": len(t) // P // P, **mide(q, t, 80), "bocas": sum(toca[i].values()), "vecinos": [L[j]["Id"] for j in sorted(toca[i])], "cajas": sum(tuple(c) in t for c in q["puntos"]["cajas"]), "guardias": sum(tuple(c) in t for c in q["puntos"]["guardias"] + q["puntos"]["emboscadas"])}
            if ss[s["Id"]]["bocas"] < 2 and "Secreto" not in s["Papeles"]: av.append("a %s solo se entra por un sitio" % s["Id"])
    if m["cubierto"] < 60: av.append("poco donde cubrirse (%d %%)" % m["cubierto"])
    for k, (a, b) in PERFILES.get(q["perfil"], {}).items():
        if not a <= m[k] <= b: av.append("%s %s, fuera de lo que pide un %s (%s a %s)" % (k, m[k], q["perfil"].lower(), a, b))
    return m, ss, er, av

def foto(q, ruta, Z=8):
    from PIL import Image, ImageDraw
    W, H, col, deco = q["W"], q["H"], q["col"], q["deco"]; TINTE = {1: (205, 226, 205), 2: (238, 224, 184), 3: (238, 196, 188)}; im = Image.new("RGB", (W * Z, H * Z + 22), (228, 226, 218)); d = ImageDraw.Draw(im)
    if q["sectores"]:
        for y, f in enumerate(q["sectores"]["Celdas"]):
            for x, l in enumerate(f): d.rectangle((x * P * Z, y * P * Z, (x + 1) * P * Z, (y + 1) * P * Z), fill=TINTE[q["sectores"]["Lista"][ord(l) - 65]["Riesgo"]])
    for x, y, w, h in q["zonas"]: d.rectangle((x * Z, y * Z, (x + w) * Z, (y + h) * Z), outline=(200, 120, 20), width=2)
    for y in range(H):
        for x in range(W):
            t = col[y][x]; c = (42, 46, 56) if 8 <= t <= 11 else (110, 104, 98) if t == 12 else (140, 132, 150) if t != -1 else (86, 150, 92) if deco[y][x] == 15 else None
            if c: d.rectangle((x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1), fill=c)
    if q["sectores"]:  # fronteras y nombres
        G = q["sectores"]["Celdas"]; NX, NY = W // P, H // P
        for y in range(NY):
            for x in range(NX):
                if G[y][x] != G[y][(x + 1) % NX]: d.line(((x + 1) * P * Z, y * P * Z, (x + 1) * P * Z, (y + 1) * P * Z), fill=(70, 90, 190), width=2)
                if G[y][x] != G[(y + 1) % NY][x]: d.line((x * P * Z, (y + 1) * P * Z, (x + 1) * P * Z, (y + 1) * P * Z), fill=(70, 90, 190), width=2)
    de, con, solo = q.get("red") or salas(q)
    for i, (a, b, (x, y)) in enumerate(con):
        c, r = ((220, 30, 30), 5) if i in solo else ((60, 110, 220), 3); d.rectangle((x * Z + 4 - r, y * Z + 4 - r, x * Z + 4 + r, y * Z + 4 + r), fill=c)
    for x, y in q["puertas"]: d.rectangle((x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1), outline=(120, 70, 20), width=2)
    for k, c, r in (("rondas", (235, 90, 160), 3), ("guardias", (210, 40, 40), 5), ("emboscadas", (150, 20, 20), 4), ("cajas", (222, 150, 20), 5), ("portales", (150, 60, 200), 7), ("salidas", (20, 160, 90), 8), ("entradas", (30, 100, 235), 8)):
        for x, y in q["puntos"][k]: d.ellipse((x * Z + 4 - r, y * Z + 4 - r, x * Z + 4 + r, y * Z + 4 + r), fill=c, outline=(255, 255, 255))
    if q["sectores"]:
        for i, s in enumerate(q["sectores"]["Lista"]):
            cs = [(x, y) for y, f in enumerate(G) for x, l in enumerate(f) if ord(l) - 65 == i]; x, y = min(cs, key=lambda c: sum(math.hypot(c[0] - o[0], c[1] - o[1]) for o in cs)); t = "%s: %s" % (s["Id"], "/".join(s["Papeles"])); w = d.textlength(t); x, y = min(max(2, (x + .5) * P * Z - w / 2), W * Z - w - 4), (y + .5) * P * Z + 10; d.rectangle((x - 3, y - 1, x + w + 3, y + 12), fill=(255, 255, 255)); d.text((x, y), t, fill=(20, 20, 40))
    x = 6
    for t, c in ((q["Nombre"], (0, 0, 0)), ("entrada", (30, 100, 235)), ("salida", (20, 160, 90)), ("paso a otro mapa", (150, 60, 200)), ("caja", (222, 150, 20)), ("enemigo", (210, 40, 40)), ("ronda", (235, 90, 160)), ("conexion", (60, 110, 220)), ("paso obligado", (220, 30, 30)), ("sectores: verde tranquilo, ocre medio, rojo alto riesgo", (90, 90, 90))):
        d.text((x, H * Z + 5), t, fill=c); x += d.textlength(t) + 16
    im.save(ruta); return im
def uno(a):
    """Un trabajo (que, semilla): (datos, medidas) o el error."""
    que, s, fotos = a; t = time.time()
    try:
        if s is None and not que.endswith(".py"):
            p = cargar(os.path.join(A, "..", "Lost_Signal_Extraction.json")); q = de_escena(p, to_py(gvar(p, "DatosGame")), *que.split("@"))
        else:
            import plantillas
            if que.endswith(".py"):
                if s is not None: plantillas.SEMILLA = s
                e = importlib.util.spec_from_file_location("ficha", que); M = importlib.util.module_from_spec(e); e.loader.exec_module(M); m = {k: getattr(M, k) for k in dir(M) if k.isupper() or k in ("suelo", "col", "deco", "comprobar")}
            else: m = plantillas.nivel(que, ID="X", NOMBRE=que, SEMILLA=s)
            q = de_ficha(m, (os.path.basename(que)[:-3] if que.endswith(".py") else que) + ("" if s is None else " semilla %d" % s))
    except (AssertionError, SystemExit) as e: return "%s %s" % (que, s), str(e), None, None, 0, None
    t = time.time() - t; r = analiza(q); im = foto(q, os.path.join(fotos, q["Nombre"].replace(" ", "_") + ".png")) if fotos else None
    return q["Nombre"], "", r, frozenset((x, y) for y in range(q["H"]) for x in range(q["W"]) if q["col"][y][x] != -1), t, im and im.size
def main():
    op = dict(a[2:].split("=") if "=" in a else (a[2:], "") for a in sys.argv[1:] if a.startswith("--")); que = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not que: D = to_py(gvar(cargar(os.path.join(A, "..", "Lost_Signal_Extraction.json")), "DatosGame")); que = ["%s@%s" % (m, e) if k else m for m in D["Mapas"] for k, e in enumerate(planos_de(D, m))]
    s = op.get("semillas"); s = [None] if not s else [int(v) for v in s.split(",")] if "," in s else range(1, int(s) + 1); fotos = op.get("fotos"); fallos = 0
    import plantillas; from multiprocessing import Pool
    if fotos: os.makedirs(fotos, exist_ok=True)
    trabajos = [(q, 1 if v is None and q in plantillas.PLANTILLAS and s == [None] and not es_mapa(q) else v, fotos) for q in que for v in s]
    with Pool() as pool: r = pool.map(uno, trabajos, 1)
    for q in que:
        suyos = [x for x, t in zip(r, trabajos) if t[0] == q]; bien = [x for x in suyos if x[2]]
        for nombre, mal, d, _, t, _ in suyos:
            if mal: print("%s\n  ERROR %s" % (nombre, mal)); fallos += 1; continue
            m, ss, er, av = d; fallos += bool(er)
            if len(suyos) <= 3 or er or av: print(nombre, " ".join("%s %s" % k for k in m.items()))
            if len(suyos) <= 3: [print("  %-13s %-22s riesgo %d · %2d celdas · amplio %2d · vista %4d · cubierto %3d · %2d bocas a %s · %d cajas · %d enemigos" % (k, v["papel"], v["riesgo"], v["celdas"], v["amplio"], v["vista"], v["cubierto"], v["bocas"], ", ".join(v["vecinos"]), v["cajas"], v["guardias"])) for k, v in ss.items()]
            [print("  ERROR", e) for e in er]; [print("  aviso:", a) for a in av]
        if len(bien) > 1:
            print("%s, %d de %d semillas valen, %.2f s por plano:" % (q, sum(not x[2][2] for x in bien), len(suyos), st.mean(x[4] for x in bien)), " · ".join("%s %d (%d a %d)" % (k, st.median(v), min(v), max(v)) for k in bien[0][2][0] for v in [[x[2][0][k] for x in bien]]))
            print("  de una semilla a otra cambia el %d %% de los obstaculos" % (100 * st.mean(len(a[3] ^ b[3]) / len(a[3] | b[3]) for a, b in zip(bien, bien[1:]))))
    if fotos and "hoja" in op:
        from PIL import Image
        ims = [Image.open(os.path.join(fotos, x[0].replace(" ", "_") + ".png")) for x in r if x[2]]; w, h = max(i.width for i in ims) // 2, max(i.height for i in ims) // 2; n = min(4, math.ceil(math.sqrt(len(ims)))); hoja = Image.new("RGB", (n * (w + 8), math.ceil(len(ims) / n) * (h + 8)), "white")
        for k, i in enumerate(ims): hoja.paste(i.resize((i.width // 2, i.height // 2), Image.LANCZOS), (k % n * (w + 8), k // n * (h + 8)))
        hoja.save(os.path.join(fotos, "hoja.png"))
    print("PLANOS: %s" % ("%d NO VALEN" % fallos if fallos else "PASA")); sys.exit(1 if fallos else 0)
def es_mapa(q): return q in to_py(gvar(cargar(os.path.join(A, "..", "Lost_Signal_Extraction.json")), "DatosGame"))["Mapas"]
if __name__ == "__main__": main()
