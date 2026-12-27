"""Comprobador de mapas: cada cosa colocada esta sobre suelo libre (no pared, dentro del tilemap Colisiones/Suelos),
escaleras entre pisos (Portal con Destino "", fase 265): Llegada = otra igual del mismo mapa que vuelve a ella, las dos con Fija = 1, en plantas distintas. Cuentan como camino.
portales (Id unico, Destino en DatosGame.Mapas, Llegada existe en la otra escena, punto de llegada libre),
Ids de enemigos/cajas unicos, cada DatosGame.Mapas.<Id>.Escena existe,
vendedores con Id en DatosGame.Vendedores (Santuario: python3 -I val/mapa.py proyecto.json Santuario),
IDs de spawner unicos, cada spawner tiene su zona, cajas con Tipo valido, puntos de extraccion con Tiempo >= 0.
patrullas: cada Ruta de un enemigo tiene PuntoPatrulla y al reves, con Orden sin repetir.
mapas sin fin (Mapas.<Id>.Bucle = 1, Docs/29): los tres tilemaps en (0, 0) y del mismo tamano; todo se mira dando la vuelta por los bordes.
puertas (Docs/27): su animacion existe y su tipo esta en DatosGame.Puertas, Id unico, sobre suelo libre y con muro a los dos lados. Para el resto de comprobaciones cuentan como abiertas.
puntos de aparicion: libres, con sitio para entrar andando (3 tiles hacia su flecha), unidos por suelo al resto; AVISO si hay enemigos cerca o el mapa tiene menos de 2.
AVISO (no error) si un enemigo no puede llegar al jugador: misma rejilla y huella que usa el Pathfinding (lsNav), con muros y cajas como obstaculos.
Uso: python3 -I val/mapa.py proyecto.json [Escena]"""
import json, math, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gd
from gd import huella
p = json.load(open(sys.argv[1], encoding="utf-8"))
escenas = [l for l in p["layouts"] if any(i["name"] == "PuntoExtraccion" for i in l["instances"])] if len(sys.argv) < 3 else [l for l in p["layouts"] if l["name"] == sys.argv[2]]
def to_py(v):
    t = v.get("type")
    if t == "structure": return {c["name"]: to_py(c) for c in v.get("children", [])}
    if t == "array": return [to_py(c) for c in v.get("children", [])]
    return v.get("value")
D = to_py(next(v for v in p["variables"] if v["name"] == "DatosGame"))
errores = 0
def mal(*a):
    global errores; errores += 1; print("  ERROR", *a)
def tm(m, n):
    i = next(i for i in m["instances"] if i["name"] == n)
    t = json.loads(next(s for s in i["stringProperties"] if s["name"] == "tilemap")["value"])
    return i["x"], i["y"], t
COSAS = ("PuntoAparicion", "Portal", "Vendedor", "MesaTrabajo", "TV_MapaSelector", "Contenedor", "PuntoExtraccion", "Interruptor", "EnemySpawner", "PuntoPatrulla", "ItemRecolectable") + tuple(D["Enemigos"])
OBJ = {o["name"]: o for o in p["objects"]}; REC = {x["name"]: x["file"] for x in p["resources"]["resources"]}
def caja(n):  # (izquierda, arriba, derecha, abajo) desde el origen: fotograma entero
    s = OBJ[n]["animations"][0]["directions"][0]["sprites"][0]; o = s["originPoint"]
    with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), REC[s["image"]]), "rb") as f: w, h = struct.unpack(">II", f.read(24)[16:])
    return o["x"], o["y"], w - o["x"], h - o["y"]
def centro(i):  # centro real de una instancia: su punto de origen no siempre es la esquina
    n = i["name"]
    if n not in OBJ or not OBJ[n].get("animations"): return i["x"] + 16, i["y"] + 16
    a, b, c, d = caja(n); kx = i["width"] / (a + c) if i.get("customSize") else 1; ky = i["height"] / (b + d) if i.get("customSize") else 1
    return i["x"] + (c - a) / 2 * kx, i["y"] + (d - b) / 2 * ky
def aislados(m, cx, cy, rows, ts, con_hit, inicios, bucle, sube):
    """Enemigos [(nombre, x, y, escala)] sin camino hasta el jugador, por la rejilla del Pathfinding ajustada como en lsNav.huella."""
    pl = next(i for i in m["instances"] if i["name"] == "PuntoAparicion"); H, W = len(rows), len(rows[0]); regiones, fuera = {}, []
    muro = {(c, r) for r in range(H) for c in range(W) if rows[r][c] != -1 and rows[r][c] & 0x1FFFFFFF in con_hit}
    cajas = []
    for i in m["instances"]:
        if i["name"] == "Contenedor": a, b, c, d = caja("Contenedor"); k = i["width"] / (a + c) if i.get("customSize") else 1; cajas.append((i["x"] - a * k, i["y"] - b * k, i["x"] + c * k, i["y"] + d * k))
    for n, x, y, esc in inicios:
        if (n, esc) not in regiones:
            C = 16; iz, ar, de, ab, ox, oy = huella(p, sys.argv[1], n, esc)[:6]
            def cabe(i, j):
                l, t = i * C + ox - iz, j * C + oy - ar; q, b = l + iz + de, t + ar + ab
                if not bucle and (l < cx or t < cy or q > cx + W * ts or b > cy + H * ts): return False
                if any((c % W, r % H) in muro for r in range(int((t - cy) // ts), int((b - 1 - cy) // ts) + 1) for c in range(int((l - cx) // ts), int((q - 1 - cx) // ts) + 1)): return False
                return not any(l < d and q > a and t < e and b > f for a, f, d, e in cajas)
            def cerca(x, y): a, b = round((x - ox) / C), round((y - oy) / C); return [(a + i, b + j) for i in (0, -1, 1) for j in (0, -1, 1)]
            pila = [k for k in cerca(pl["x"], pl["y"]) if cabe(*k)][:1]; vis = set(pila)
            while pila:
                i, j = pila.pop(); s = sube.get((int((i * C + ox) // ts), int((j * C + oy) // ts)))
                for k in [k for k in cerca(s[0] * ts + ts / 2, s[1] * ts + ts / 2) if cabe(*k)] if s else []:
                    if k not in vis: vis.add(k); pila.append(k)
                for k in (((i + a) % (W * ts // C), (j + b) % (H * ts // C)) if bucle else (i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    if k not in vis and cabe(*k): vis.add(k); pila.append(k)
            regiones[n, esc] = (vis, cerca)
        vis, cerca = regiones[n, esc]
        if not any(k in vis for k in cerca(x, y)): fuera.append((n, round(x), round(y)))
    return fuera
for m in p["layouts"]:  # el jugador y su arma se crean por codigo en un PuntoAparicion (ADR-051)
    if m["name"].startswith("Menu_"): continue
    hay = {i["name"] for i in m["instances"]}
    for n in ("Player", "Arma"):
        if n in hay: mal(m["name"], "lleva una instancia de", n + ": borrala, se crea por codigo")
    if "PuntoAparicion" not in hay: mal(m["name"], "sin PuntoAparicion: el jugador no tiene donde aparecer")
if errores: sys.exit("%d ERRORES" % errores)
for m in escenas:
    print("Mapa", m["name"])
    cx, cy, col = tm(m, "Colisiones"); sx, sy, su = tm(m, "Suelos"); ts = col["tileWidth"]
    rows = col["layers"][0]["tiles"]; bucle = (D["Mapas"].get(gd.mapa_de(D, m["name"])) or {}).get("Bucle") == 1
    if bucle:
        de, d2 = tm(m, "Decoraciones"), (col["dimX"], col["dimY"])
        if (cx, cy, sx, sy, de[0], de[1]) != (0,) * 6 or (su["dimX"], su["dimY"]) != d2 or (de[2]["dimX"], de[2]["dimY"]) != d2: mal("Bucle: los tres tilemaps tienen que estar en (0, 0) y medir lo mismo")
    def libre(x, y):
        if bucle: x %= col["dimX"] * ts; y %= col["dimY"] * ts
        c, r = int((x - cx) // ts), int((y - cy) // ts)
        if not (sx <= x < sx + su["dimX"] * ts and sy <= y < sy + su["dimY"] * ts): return "fuera del suelo"
        if 0 <= r < len(rows) and 0 <= c < len(rows[r]) and rows[r][c] != -1: return "encima de una pared (tile %d,%d)" % (c, r)
        return ""
    var = lambda i, n, d=None: next((to_py(v) for v in i["initialVariables"] if v["name"] == n), d)
    COL = {v["name"]: v["type"] for v in next(v for v in OBJ["Skorn"]["variables"] if v["name"] == "Colocacion")["children"]}
    def puesto(i, n): return (var(i, "Colocacion") or {}).get(n, "")
    for i in m["instances"]:  # GDevelop cambia la estructura entera por la de la instancia: si le falta un campo, el juego lee 0
        if i["name"] in D["Enemigos"]:
            for v in i["initialVariables"]:
                if v["name"] != "Colocacion" or {c["name"]: c["type"] for c in v["children"]} != COL: mal(i["name"], (round(i["x"]), round(i["y"])), "variable de instancia", v["name"], ": solo se edita Colocacion, con sus", len(COL), "campos")
    sube = {}  # escaleras entre pisos: tile donde se queda quien la usa -> el del otro extremo
    pie = lambda i: (int((i["x"] + var(i, "SalidaX", 40)) // ts), int((i["y"] + var(i, "SalidaY", 0)) // ts)); pisos = [z for z in m["instances"] if z["name"] == "ZonaTrigger" and D["Interiores"].get(var(z, "Interior", ""), {}).get("Piso")]
    planta = lambda i: next((var(z, "IDZona") for z in pisos if z["x"] <= pie(i)[0] * ts < z["x"] + z["width"] and z["y"] <= pie(i)[1] * ts < z["y"] + z["height"]), 0)
    for i in m["instances"]:
        if i["name"] != "Portal" or var(i, "Destino", ""): continue
        j = next((j for j in m["instances"] if j["name"] == "Portal" and var(j, "Id", "") == var(i, "Llegada", "") and not var(j, "Destino", "")), None)
        if not j or var(j, "Llegada", "") != var(i, "Id", ""): mal("escalera", var(i, "Id"), "sin otro extremo que vuelva a ella"); continue
        sube[pie(i)] = pie(j)
        if var(i, "Fija", 0) != 1: mal("escalera", var(i, "Id"), "sin Fija = 1: el reparto la moveria")
        if planta(i) == planta(j): mal("escalera", var(i, "Id"), "une dos sitios de la misma planta: a uno le falta su ZonaTrigger con un Interior de Piso = 1")
    for z in pisos:
        if var(z, "IDZona") not in {planta(i) for i in m["instances"] if i["name"] == "Portal" and not var(i, "Destino", "")}: mal("planta alta sin escalera: zona", var(z, "IDZona"))
    cuenta = {}
    for i in m["instances"]:
        if i["name"] not in COSAS: continue
        cuenta[i["name"]] = cuenta.get(i["name"], 0) + 1
        r = libre(*centro(i))
        if r: mal(i["name"], (round(i["x"]), round(i["y"])), r)
    aps = [i for i in m["instances"] if i["name"] == "PuntoAparicion"]; pj = aps[0] if aps else None
    cajas = [(x - 20, y - 20, x + 20, y + 20) for x, y in (centro(i) for i in m["instances"] if i["name"] == "Contenedor")]
    ocupado = lambda x, y: libre(x, y) or next(("encima de una caja" for a, b, c, d in cajas if a <= x <= c and b <= y <= d), "")
    if pj:
        t0 = (int(pj["x"] // ts), int(pj["y"] // ts)); vis, pila = {t0}, [t0]
        while pila:
            c, r = pila.pop()
            for k in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1), *([sube[c, r]] if (c, r) in sube else [])):
                if bucle: k = (k[0] % col["dimX"], k[1] % col["dimY"])
                if k not in vis and not libre(k[0] * ts + ts / 2, k[1] * ts + ts / 2): vis.add(k); pila.append(k)
        peligro = [(i["x"], i["y"]) for i in m["instances"] if i["name"] in D["Enemigos"]]
        for i in aps:
            q = (round(i["x"]), round(i["y"])); a = math.radians(i["angle"])
            if (int(i["x"] // ts), int(i["y"] // ts)) not in vis: mal("PuntoAparicion", q, "aislado del resto del mapa")
            r = next((r for d in range(0, 97, 16) for s in (-10, 10) for r in [ocupado(i["x"] + math.cos(a) * d - math.sin(a) * s, i["y"] + math.sin(a) * d + math.cos(a) * s)] if r), "")
            if r: mal("PuntoAparicion", q, "sin sitio para entrar hacia su flecha:", r)
            if peligro and min(math.hypot(x - i["x"], y - i["y"]) for x, y in peligro) < 200: print("  AVISO PuntoAparicion", q, "con un enemigo a menos de 200 px")
        cuenta["PuntoAparicion"] = len(aps)
    if len(aps) < 2 and m["name"] != "Santuario": print("  AVISO", m["name"], "con", len(aps), "PuntoAparicion: siempre se entra por el mismo sitio")
    zonas = {var(i, "IDZona") for i in m["instances"] if i["name"] == "ZonaTrigger"}
    ids = [var(i, "IDSpawner") for i in m["instances"] if i["name"] == "EnemySpawner"]
    for x in {x for x in ids if ids.count(x) > 1}: mal("IDSpawner repetido:", x)
    for i in m["instances"]:
        if i["name"] == "EnemySpawner" and var(i, "ZonaPertenece", 0) not in zonas: mal("spawner", var(i, "IDSpawner"), "sin zona", var(i, "ZonaPertenece"))
        if i["name"] == "Contenedor" and var(i, "Tipo", "Caja") not in D["Contenedores"]: mal("caja con Tipo desconocido", var(i, "Tipo"))
        if i["name"] == "Vendedor" and var(i, "Id", "") not in D.get("Vendedores", {}): mal("vendedor con Id desconocido", var(i, "Id"))
        if i["name"] == "PuntoExtraccion" and (var(i, "Tiempo", 0) or 0) < 0: mal("extraccion con Tiempo negativo")
    pts = [(var(i, "Ruta", ""), var(i, "Orden", 0)) for i in m["instances"] if i["name"] == "PuntoPatrulla"]; usan = {puesto(i, "Ruta") for i in m["instances"] if i["name"] in D["Enemigos"]} - {""}
    pat = ((D["Mapas"].get(gd.mapa_de(D, m["name"])) or {}).get("Patrullas") or {}).get("Grupos") or []; usan |= {r for g in pat for r in g["Rutas"] or [q[0] for q in pts]}
    for x in sorted({x for x in pts if pts.count(x) > 1}): mal("PuntoPatrulla repetido (Ruta, Orden):", x)
    for x in sorted(usan - {q[0] for q in pts}): mal("Ruta sin PuntoPatrulla (de un enemigo o de Mapas.<Id>.Patrullas):", x)
    for x in sorted({q[0] for q in pts} - usan): mal("PuntoPatrulla con una Ruta que no usa ningun enemigo ni patrulla:", repr(x))
    # Salas que cambian (lsNivel, Docs/29): cualquier version cabe en su sitio, no tapa a nadie, no se parte en dos y deja libres sus pasos
    LEY = D["Config"]["Salas"]["Leyenda"]
    def gira(pl, k):  # la misma cuenta que lsReparto.gira
        l = [list(f) for f in pl]
        if k & 4: l = [list(f) for f in zip(*l)]
        if k & 1: l.reverse()
        return ["".join(reversed(f) if k & 2 else f) for f in l]
    for z in m["instances"]:
        g = var(z, "Sala", "") if z["name"] == "ZonaTrigger" else ""
        if not g: continue
        w, h, c0, r0 = z["width"] / ts, z["height"] / ts, (z["x"] - cx) / ts, (z["y"] - cy) / ts; q = (g, round(z["x"]), round(z["y"]))
        if any(v != int(v) for v in (w, h, c0, r0)): mal("Sala", q, "no encaja en los tiles"); continue
        w, h, c0, r0 = int(w), int(h), int(c0), int(r0); fuera = lambda c, r: not libre(cx + (c0 + c + .5) * ts, cy + (r0 + r + .5) * ts)
        bordes = [[((c, r), fuera(c + dx, r + dy)) for c, r in l] for l, dx, dy in (([(c, 0) for c in range(w)], 0, -1), ([(c, h - 1) for c in range(w)], 0, 1), ([(0, r) for r in range(h)], -1, 0), ([(w - 1, r) for r in range(h)], 1, 0))]
        dentro = {(int((x - z["x"]) // ts), int((y - z["y"]) // ts)): i["name"] for i in m["instances"] if i["name"] in COSAS + ("PuntoPatrulla",) for x, y in [centro(i)] if z["x"] <= x < z["x"] + w * ts and z["y"] <= y < z["y"] + h * ts}
        for k, pl in ((f"{k} giro {i}", gira(v["Plano"], i)) for k, v in D["VersionesSala"].get(g, {}).items() for i in range(8 if v.get("Gira") else 1)):  # como lsNivel.plano
            if (len(pl), len(pl[0])) != (h, w): mal("Sala", q, k, "no mide", w, "x", h); continue
            ok = {(c, r) for r in range(h) for c in range(w) if "Colisiones" not in LEY.get(pl[r][c], {})}; vis, pila = set(), [next(iter(ok))]
            while pila:
                c, r = pila.pop()
                if (c, r) in ok and (c, r) not in vis: vis.add((c, r)); pila += [(c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)]
            if vis != ok: mal("Sala", q, k, "deja suelo encerrado")
            for s, n in dentro.items():
                if s not in ok: mal("Sala", q, k, "tapa un", n, "en", s)
            for b in bordes:
                paso = [s for s, a in b if a]
                if any(s not in ok for s in paso) and (len(paso) <= 3 or not any(s in ok for s in paso)): mal("Sala", q, k, "tapa un paso")
    LAY = {l["name"]: l for l in p["layouts"]}
    pids = [var(i, "Id", "") for i in m["instances"] if i["name"] == "Portal"]
    for x in {x for x in pids if pids.count(x) > 1 or not x}: mal("Portal sin Id o repetido:", repr(x))
    for i in m["instances"]:
        if i["name"] != "Portal": continue
        dest = var(i, "Destino", ""); md = D["Mapas"].get(dest) if dest else {"Escena": m["name"]}  # sin destino: escalera entre pisos
        if not md: mal("Portal", var(i, "Id"), "Destino desconocido", dest); continue
        otra = LAY.get(md.get("Escena", ""))
        if not otra: mal("Portal", var(i, "Id"), "escena destino inexistente", md.get("Escena")); continue
        llega = [j for j in otra["instances"] if j["name"] == "Portal" and var(j, "Id", "") == var(i, "Llegada", "")]
        if not llega: mal("Portal", var(i, "Id"), "Llegada", var(i, "Llegada"), "no existe en", otra["name"]); continue
        an = OBJ["Portal"]["animations"]; k = next((int(v["value"]) for v in i["numberProperties"] if v["name"] == "animation"), 0); forma = an[k]["name"] if k < len(an) else ""  # fase 231
        if forma not in D["Portales"]: mal("Portal", var(i, "Id"), "sin forma: elige su animacion entre", ", ".join(D["Portales"]))
        elif forma != "EscaleraBaja" and not all(libre(i["x"] + x, i["y"] - 16) for x in (16, 48)): mal("Portal", var(i, "Id"), forma, "va pegado a un muro al norte")
        r = libre(i["x"] + var(i, "SalidaX", 40) + 16, i["y"] + var(i, "SalidaY", 0) + 16)  # al llegar por este portal
        if r: mal("llegada junto al portal", var(i, "Id"), r)
    for i in m["instances"]:
        if i["name"] != "Puerta": continue
        k = next((int(v["value"]) for v in i["numberProperties"] if v["name"] == "animation"), 0); a = OBJ["Puerta"]["animations"][k]["name"] if k < len(OBJ["Puerta"]["animations"]) else ""; q = (a, round(i["x"]), round(i["y"])); H = a.endswith("_H")
        if a[:-2] not in D.get("Puertas", {}) or a[-2:] not in ("_H", "_V"): mal("Puerta con animacion sin datos", q); continue
        dentro = [(16, 16), (48, 16)] if H else [(16, 16), (16, 48)]; lados = [(-16, 16), (80, 16)] if H else [(16, -16), (16, 80)]
        for x, y in dentro:
            if libre(i["x"] + x, i["y"] + y): mal("Puerta", q, libre(i["x"] + x, i["y"] + y))
        if not all(libre(i["x"] + x, i["y"] + y) for x, y in lados): mal("Puerta", q, "sin muro a los dos lados: se pasa por el borde")
        cuenta["Puerta"] = cuenta.get("Puerta", 0) + 1
    eids = [puesto(i, "Id") or "%s_%d_%d" % (i["name"], round(i["x"]), round(i["y"])) for i in m["instances"] if i["name"] in D["Enemigos"]]
    eids += [var(i, "Id", "") or "%s_%d_%d" % (var(i, "Tipo", "Caja"), round(i["x"]), round(i["y"])) for i in m["instances"] if i["name"] == "Contenedor"]
    eids += [var(i, "Id", "") or "Puerta_%d_%d" % (round(i["x"]), round(i["y"])) for i in m["instances"] if i["name"] == "Puerta"]
    # puertas con llave (fase 152): la llave existe y se puede encontrar, y sin ninguna llave se llega a todas las salidas, portales y entradas
    cer = set()
    for i in m["instances"]:
        k = var(i, "Llave", "") if i["name"] == "Puerta" else ""
        if not k: continue
        if k not in D["Items"]: mal("Puerta", var(i, "Id"), "pide una llave que no esta en DatosGame.Items:", k)
        elif not any(e["ItemId"] == k and e["Peso"] > 0 for t, d in D["TablasLoot"].items() if t != "Prueba" for e in d["Entradas"]): mal("Puerta", var(i, "Id"), ": la llave", k, "no sale en ninguna tabla de botin")
        H = OBJ["Puerta"]["animations"][next((int(v["value"]) for v in i["numberProperties"] if v["name"] == "animation"), 0)]["name"].endswith("_H"); cer |= {(int(i["x"] // ts) + (a if H else 0), int(i["y"] // ts) + (0 if H else a)) for a in (0, 1)}
    if cer and pj:
        v2, pila = {t0}, [t0]
        while pila:
            c, r = pila.pop()
            for k in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1), *([sube[c, r]] if (c, r) in sube else [])):
                if bucle: k = (k[0] % col["dimX"], k[1] % col["dimY"])
                if k not in v2 and k not in cer and not libre(k[0] * ts + ts / 2, k[1] * ts + ts / 2): v2.add(k); pila.append(k)
        for i in m["instances"]:
            if i["name"] in ("PuntoExtraccion", "Portal", "PuntoAparicion", "Interruptor", "PuntoPatrulla") and tuple(int(q // ts) for q in centro(i)) not in v2: mal(i["name"], (round(i["x"]), round(i["y"])), "detras de una puerta con llave (o aislado)")
    for x in {x for x in eids if eids.count(x) > 1}: mal("Id repetido (enemigo, caja o puerta):", x)
    mid = gd.mapa_de(D, m["name"]); suya = not mid or D["Mapas"][mid]["Escena"] == m["name"]  # no = otro plano del mismo mapa
    for j in (D["Mapas"].get(mid, {}).get("Jefes") or []):  # jefes: Id valido, objeto enemigo, punto libre, 0 <= Chance <= 1
        J = D.get("Jefes", {}).get(j.get("Jefe"))
        if not J: mal("Jefe desconocido", j.get("Jefe")); continue
        if J.get("Objeto") not in D["Enemigos"]: mal("Jefe", j["Jefe"], "Objeto no es un enemigo", J.get("Objeto"))
        if not 0 <= j.get("Chance", -1) <= 1: mal("Jefe", j["Jefe"], "Chance fuera de 0-1")
        r = libre(j["X"] + 16, j["Y"] + 16)
        if r: mal("Jefe", j["Jefe"], "punto", r)
        cuenta["Jefe"] = cuenta.get("Jefe", 0) + 1
    B = {n: {**d["Config"], "Movimiento": d["IA"]["Movimiento"]} for n, d in D["Enemigos"].items()}; con_hit = {int(x) for x in next(o for o in m["objects"] if o["name"] == "Colisiones")["content"]["tilesWithHitBox"].split(",") if x}
    ini = [(i["name"], i["x"], i["y"], B[i["name"]].get("Escala", 1)) for i in m["instances"] if i["name"] in B]
    ini += [(t, i["x"], i["y"], B[t].get("Escala", 1)) for i in m["instances"] if i["name"] == "EnemySpawner" for t in ([var(i, "Tipo", "")] if var(i, "Tipo", "") else [n for n in B if B[n]["Movimiento"] != "fijo"])]
    ini += [(D["Jefes"][j["Jefe"]]["Objeto"], j["X"], j["Y"], D["Jefes"][j["Jefe"]].get("Escala", 1)) for j in (D["Mapas"].get(mid, {}).get("Jefes") or []) if j.get("Jefe") in D.get("Jefes", {})]
    for x in aislados(m, cx, cy, rows, ts, con_hit, [q for q in ini if B[q[0]]["Movimiento"] != "fijo"], bucle, sube): print("  AVISO sin camino hasta el jugador:", x)
    # salidas (fase 151): Nombre unico, tipo en DatosGame.Extracciones, un Interruptor por salida con corriente y siempre una sin condiciones: nunca te quedas encerrado
    sal = [i for i in m["instances"] if i["name"] == "PuntoExtraccion"]; nom = [var(i, "Nombre", "") for i in sal]; tip = {var(i, "Nombre", ""): D["Extracciones"].get(var(i, "Tipo", "") or "Libre") for i in sal}; inte = [var(i, "Salida", "") for i in m["instances"] if i["name"] == "Interruptor"]
    for n in {n for n in nom if nom.count(n) > 1 or not n}: mal("salidas con el mismo Nombre (o sin el):", repr(n))
    for n, d in tip.items():
        if d is None: mal("salida", n, "con un Tipo que no esta en DatosGame.Extracciones")
        elif d.get("Interruptor") and n not in inte: mal("salida", n, "necesita corriente y no hay ningun Interruptor con Salida =", n)
    for n in inte:
        if n not in tip: mal("Interruptor de una salida que no existe:", repr(n))
    if sal and not any(d is not None and not (d.get("Activar") or d.get("Interruptor") or d.get("Desde")) for d in tip.values()): mal("sin ninguna salida libre: el jugador podria quedarse sin forma de salir")
    if not cuenta.get("PuntoExtraccion") and m["name"] != "Santuario": mal("sin PuntoExtraccion")
    if mid and "Ficha" in D["Mapas"][mid]:  # ADR-034: la ficha (y su firma) sale de las instancias; si se edito el mapa hay que regenerarla
        import importlib.util, os
        sp = importlib.util.spec_from_file_location("indice_mapas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "indice_mapas.py")); im = importlib.util.module_from_spec(sp); sp.loader.exec_module(im)
        fi = im.ficha(p, D, mid, m["name"])
        if not suya:  # los mismos pasos, salidas y emboscadas que el plano principal: misiones, portales y guardado valen en cualquiera
            igual = lambda f: {k: sorted(json.dumps(x, sort_keys=True) for x in f[k]) for k in ("Extracciones", "Portales")}
            if igual(fi) != igual(D["Mapas"][mid]["Ficha"]): mal(m["name"], "no tiene las mismas salidas y portales que", D["Mapas"][mid]["Escena"])
        elif fi != D["Mapas"][mid]["Ficha"]: mal("la ficha de", mid, "esta desactualizada: python3 Herramientas/indice_mapas.py proyecto.json (con GDevelop cerrado)")
    elif mid: mal("Mapas." + mid, "sin Ficha: python3 Herramientas/indice_mapas.py proyecto.json")
    if mid:  # C1 (ADR-104): el plano del mapa sale de la escena
        import cartografia as ca, copy
        d, firma, avisos = ca.definicion(p, D, mid, (ca.escrita(D, mid, m["name"]) or [None])[0], m["name"]); hs = {h["Id"]: h for h in d["Habitaciones"]}; cs = d["Conexiones"]
        for a in avisos: mal("cartografia:", a)
        if ca.escrita(D, mid, m["name"]) != (d, firma): mal("la cartografia de", mid, "esta desactualizada: python3 Herramientas/indice_mapas.py proyecto.json (con GDevelop cerrado)")
        if len(hs) != len(d["Habitaciones"]) or len({c["Id"] for c in cs}) != len(cs) or len({c for h in hs.values() for c in h["Celdas"]}) != sum(len(h["Celdas"]) for h in hs.values()): mal("cartografia: Ids repetidos o celdas sin habitacion")
        if any(c["A"] == c["B"] or c["A"] not in hs or c["B"] not in hs for c in cs): mal("cartografia: una conexion no une dos habitaciones")
        if sorted(c["Puerta"] for c in cs if c["Puerta"]) != sorted(var(i, "Id", "") for i in m["instances"] if i["name"] == "Puerta"): mal("cartografia: puertas sin su conexion")
        if sorted(q for h in hs.values() for q in h["Portales"]) != sorted(var(i, "Id", "") for i in m["instances"] if i["name"] == "Portal"): mal("cartografia: portales sin su habitacion")
        ESC = {var(i, "Id", ""): var(i, "Llegada", "") for i in m["instances"] if i["name"] == "Portal" and not var(i, "Destino", "")}; vis, pila = set(), [next(iter(hs))]
        while pila:
            k = pila.pop()
            if k not in vis: vis.add(k); pila += [n for q in hs[k]["Portales"] if q in ESC for n in hs if ESC[q] in hs[n]["Portales"]] + [c["B"] if c["A"] == k else c["A"] for c in cs if k in (c["A"], c["B"])]
        if vis != set(hs): mal("cartografia: habitaciones sin conexion con el resto:", sorted(set(hs) - vis))
        p2 = {"layouts": [copy.deepcopy(m)]}; t2 = next(s for i in p2["layouts"][0]["instances"] if i["name"] == "Colisiones" for s in i["stringProperties"] if s["name"] == "tilemap"); g = json.loads(t2["value"]); x, y = map(int, d["Habitaciones"][-1]["Celdas"][0].split(","))
        fila = g["layers"][0]["tiles"][y * ca.P + 1]; fila[x * ca.P + 1] = 8 if fila[x * ca.P + 1] == -1 else -1; t2["value"] = json.dumps(g)  # retocar una sala solo cambia el Id de esa sala
        d2, firma2, _ = ca.definicion(p2, D, mid, d, m["name"]); cambian = [a["Id"] for a, b in zip(d["Habitaciones"], d2["Habitaciones"]) if a["Id"] != b["Id"]]
        if cambian != [d["Habitaciones"][-1]["Id"]] or firma2 != firma or [c["Id"] for c in d2["Conexiones"]] != [c["Id"] for c in cs]: mal("cartografia: retocar una sala cambia mas que su Id:", cambian)
    print("  ", cuenta, "zonas", sorted(zonas))
for k, md in D["Mapas"].items():
    if md.get("Escena") not in {l["name"] for l in p["layouts"]}: mal("DatosGame.Mapas.%s.Escena no es una escena: %s" % (k, md.get("Escena")))
print("SIN ERRORES" if not errores else "%d errores" % errores)
sys.exit(1 if errores else 0)
