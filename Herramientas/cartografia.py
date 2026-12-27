"""Plano de cada nivel para el mapa (C1, ADR-104): escribe DatosGame.Cartografia.<Mapa> {Firma, Plano} (y Cartografia.<Escena> por cada plano de mas, ADR-169) desde la escena, no desde el generador (hay niveles retocados a mano).
Plano es un texto JSON: como variables de GDevelop ocuparia 25 veces mas, y nadie lo edita a mano. Dentro:
Se parte en celdas de 8 x 8 tiles (la columna y la fila 0 de cada una son su borde). Donde el borde entre dos celdas esta abierto (ABIERTO tiles o mas de los 7: puede haber una columna en medio), son la misma habitacion; cada hueco menor es una conexion.
  Columnas, Filas (celdas) · Sectores [{Id, X, Y, Ancho, Alto}] (los de Reparto.Sectores) o, si el nivel los trae (Mapas.<Id>.Planos), [{Id, Nombre, Celdas ["x,y"]}] · Siguiente {H, C}
  Habitaciones [{Id "H<n>", Tipo Interior | Abierta | Sala, Nombre (zona de botin o ""), Sector, Forma, Celdas ["x,y"], Portales [Id], Tabiques ["x,y,D|B,desde,hasta": hueco parcial dentro de la propia habitacion]}]
  Conexiones [{Id "C<n>", A, B (habitaciones), Celda "x,y", Lado D|B (borde derecho o de abajo), Desde, Hasta (tiles 1-7 del hueco), Tipo Paso | Puerta, Puerta (Id), Llave}]
Firma sale de los bordes de las celdas, tal como estan en el editor (sortear salas y los puntos de interes pueden tapar alguno): si los del juego no coinciden, el plano guardado no vale.
Los Ids no se reutilizan: una habitacion conserva el suyo mientras no cambien sus celdas ni sus muros de dentro; una conexion, mientras siga en su sitio y con su puerta.
Uso (con GDevelop cerrado): la llaman indice_mapas.py y nuevo_mapa.py; sola, python3 Herramientas/cartografia.py Lost_Signal_Extraction.json. Repetirla sin cambios deja el archivo igual; val/mapa.py avisa si esta vieja."""
import sys, os, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
P = 8; ABIERTO = 5
def vars_(i): return {v["name"]: to_py(v) for v in i.get("initialVariables", [])}
def fnv(s):  # la misma cuenta que puede hacer el juego (Math.imul)
    h = 2166136261
    for ch in s: h = (h ^ ord(ch)) * 16777619 & 0xFFFFFFFF
    return "%08x" % h
def plano(p, D, mid, nombre=None):
    """Lo que dice la escena, sin Ids: (columnas, filas, habitaciones {clave: datos}, conexiones {clave: datos}, firma, avisos)"""
    esc = escena(p, nombre or D["Mapas"][mid]["Escena"]); col = next(i for i in esc["instances"] if i["name"] == "Colisiones")
    t = json.loads(next(s for s in col["stringProperties"] if s["name"] == "tilemap")["value"]); G, T = t["layers"][0]["tiles"], t["tileWidth"]; H, W = len(G), len(G[0])
    if W % P or H % P: raise SystemExit("%s: el plano mide %d x %d tiles, no son celdas de %d" % (mid, W, H, P))
    NX, NY = W // P, H // P; libre = lambda x, y: G[y % H][x % W] == -1; bucle = D["Mapas"][mid].get("Bucle") == 1
    de = lambda i: (int((i["x"] - col["x"]) // T) % W, int((i["y"] - col["y"]) // T) % H); avisos = []
    celdas = [(x, y) for y in range(NY) for x in range(NX)]; padre = {c: c for c in celdas}
    def raiz(c):
        while padre[c] != c: c = padre[c]
        return c
    huecos = []  # (celda a, celda b, lado, desde, hasta)
    for x, y in celdas:
        for lado, b in (("D", (x + 1, y)), ("B", (x, y + 1))):
            if not bucle and (b[0] == NX or b[1] == NY): continue
            b = (b[0] % NX, b[1] % NY); linea = [libre(b[0] * P, y * P + k) if lado == "D" else libre(x * P + k, b[1] * P) for k in range(P)] + [False]
            if sum(linea[1:P]) >= ABIERTO: padre[raiz((x, y))] = raiz(b); continue
            k = 1
            while k < P:
                if not linea[k]: k += 1; continue
                j = k
                while linea[j + 1]: j += 1
                huecos.append(((x, y), b, lado, k, j)); k = j + 1
    grupos = {}
    for c in celdas: grupos.setdefault(raiz(c), []).append(c)
    dentro = lambda i: next((c for c in [tuple(v // P for v in de(i))]), None)
    zonas, portales, puertas = {}, {}, {}
    for i in esc["instances"]:
        v = vars_(i)
        if i["name"] == "ZonaTrigger" and v.get("Botin"):
            a, b = de(i); [zonas.__setitem__(((a // P + m) % NX, (b // P + n) % NY), v) for m in range(-(-int(i["width"] // T) // P)) for n in range(-(-int(i["height"] // T) // P))]
        elif i["name"] == "Portal": portales.setdefault(dentro(i), []).append(v.get("Id", ""))
        elif i["name"] == "Puerta": puertas[de(i)] = v
    hab = {}
    for cs in grupos.values():
        if not any(libre(x * P + a, y * P + b) for x, y in cs for a in range(1, P) for b in range(1, P)) and not any(c in zonas for c in cs): continue  # maciza: fuera de la MASCARA no es mapa
        cs.sort(key=lambda c: (c[1], c[0])); S = set(cs); z = [zonas[c] for c in cs if c in zonas]; nombres = sorted({v["Botin"] for v in z})
        if len(nombres) > 1 or (z and len(z) < len(cs)): avisos.append("la zona de botin %s comparte habitacion con otra cosa (celdas %s)" % (nombres, cs[:4]))
        muros = []  # muros de dentro: el interior de cada celda y los bordes entre celdas suyas
        for x, y in cs:
            suyos = [(x * P + a, y * P + b) for b in range(P) for a in range(P) if (a or ((x - 1) % NX, y) in S) and (b or (x, (y - 1) % NY) in S)]
            muros.append("".join(".#"[not libre(*q)] for q in suyos)); abiertos = {q for q in ((x * P + a, y * P + b) for b in range(1, P) for a in range(1, P)) if libre(*q)}
            if not abiertos:  # maciza: fuera de la MASCARA de la ficha no es mapa
                if z: avisos.append("celda %d,%d sin suelo" % (x, y))
                continue
            trozos = []  # un rincon suelto de P tiles o menos (arboles) no es otra sala
            while abiertos:
                pila = [abiertos.pop()]; n = 0
                while pila:
                    a, b = pila.pop(); n += 1
                    for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if q in abiertos: abiertos.remove(q); pila.append(q)
                trozos.append(n)
            if sorted(trozos)[-2:-1] > [P]: avisos.append("celda %d,%d partida por dentro: las celdas de %d x %d no encajan con ese dibujo" % (x, y, P, P))
        k = ";".join("%d,%d" % c for c in cs)
        hab[k] = {"Tipo": "Interior" if z and z[0].get("Interior") else "Abierta" if len(cs) > 1 else "Sala", "Nombre": nombres[0] if nombres else "", "celdas": cs, "Forma": hashlib.sha256("|".join(muros).encode()).hexdigest()[:10],
                  "Portales": sorted(q for c in cs for q in portales.get(c, [])), "Tabiques": []}
    donde = {c: k for k, h in hab.items() for c in h["celdas"]}; con, usadas = {}, set()
    for a, b, lado, i, j in huecos:
        tiles = [((b[0] * P) % W, a[1] * P + n) if lado == "D" else (a[0] * P + n, (b[1] * P) % H) for n in range(i, j + 1)]; q = [t for t in tiles if t in puertas]; usadas |= set(q); v = puertas[q[0]] if q else {}
        if len(q) > 1: avisos.append("dos puertas en el mismo hueco: %s" % [puertas[t].get("Id") for t in q])
        c = {"Celda": "%d,%d" % a, "Lado": lado, "Desde": i, "Hasta": j, "Tipo": "Puerta" if q else "Paso", "Puerta": v.get("Id", ""), "Llave": v.get("Llave", "")}
        if donde[a] == donde[b]:
            hab[donde[a]]["Tabiques"].append("%d,%d,%s,%d,%d" % (*a, lado, i, j))
            if q: avisos.append("la puerta %s no separa dos habitaciones" % v.get("Id"))
        else: con["%s%s%d-%d %s" % (c["Celda"], lado, i, j, c["Puerta"])] = {**c, "a": donde[a], "b": donde[b]}
    avisos += ["la puerta %s no esta en el borde de una celda" % puertas[t].get("Id") for t in puertas if t not in usadas]
    firma = fnv("".join(".#"[not libre(x, y)] for y in range(H) for x in range(W) if x % P == 0 or y % P == 0))
    return NX, NY, hab, con, firma, avisos
def clave(c): return "%s%s%d-%d %s" % (c["Celda"], c["Lado"], c["Desde"], c["Hasta"], c["Puerta"])
def definicion(p, D, mid, vieja=None, nombre=None):
    """(plano, firma, avisos). vieja = el plano ya escrito: de ahi salen los Ids que se conservan"""
    NX, NY, hab, con, firma, avisos = plano(p, D, mid, nombre); v = vieja or {}; sig = dict(v.get("Siguiente") or {"H": 1, "C": 1}); SX, SY = (D["Mapas"][mid].get("Reparto") or {}).get("Sectores") or [1, 1]
    idH = {(";".join(h["Celdas"]), h["Forma"]): h["Id"] for h in v.get("Habitaciones", [])}; idC = {clave(c): c["Id"] for c in v.get("Conexiones", [])}
    def nuevo(l): sig[l] += 1; return "%s%d" % (l, sig[l] - 1)
    suyos = ((D["Mapas"][mid].get("Planos") or {}).get(nombre or D["Mapas"][mid]["Escena"]) or {}); filas = suyos.get("Celdas", "").split(" ")  # los sectores del nivel, si los trae
    if filas != [""] and [len(f) for f in filas] != [NX] * NY: raise SystemExit("%s: Planos.Celdas no mide %d x %d celdas" % (mid, NX, NY))
    sector = lambda c: "S%d" % (ord(filas[c[1]][c[0]]) - 64) if filas != [""] else "S%d" % ((c[1] * SY // NY) * SX + c[0] * SX // NX + 1); ids = {}; hs = []
    for k, h in sorted(hab.items(), key=lambda q: (q[1]["celdas"][0][1], q[1]["celdas"][0][0])):
        ids[k] = idH.get((k, h["Forma"])) or nuevo("H"); s = [sector(c) for c in h["celdas"]]
        hs.append({"Id": ids[k], "Tipo": h["Tipo"], "Nombre": h["Nombre"], "Sector": max(sorted(set(s)), key=s.count), "Forma": h["Forma"], "Celdas": k.split(";"), "Portales": h["Portales"], "Tabiques": h["Tabiques"]})
    cs = [{"Id": idC.get(k) or nuevo("C"), "A": ids[c["a"]], "B": ids[c["b"]], **{q: c[q] for q in ("Celda", "Lado", "Desde", "Hasta", "Tipo", "Puerta", "Llave")}} for k, c in con.items()]
    corte = lambda n, S: [min(c for c in range(n) if c * S // n == s) for s in range(S)] + [n]; cx, cy = corte(NX, SX), corte(NY, SY)
    ss = [{"Id": "S%d" % (b * SX + a + 1), "X": cx[a], "Y": cy[b], "Ancho": cx[a + 1] - cx[a], "Alto": cy[b + 1] - cy[b]} for b in range(SY) for a in range(SX)]
    if filas != [""]: ss = [{"Id": "S%d" % (i + 1), "Nombre": s["Id"], "Celdas": ["%d,%d" % (x, y) for y in range(NY) for x in range(NX) if ord(filas[y][x]) - 65 == i]} for i, s in enumerate(suyos["Sectores"])]
    return {"Columnas": NX, "Filas": NY, "Sectores": ss, "Habitaciones": hs, "Conexiones": cs, "Siguiente": sig}, firma, avisos
def donde(D, mid, nombre): return mid if nombre in (None, D["Mapas"][mid]["Escena"]) else nombre  # su clave en DatosGame.Cartografia
def escrita(D, mid, nombre=None):
    v = (D.get("Cartografia") or {}).get(donde(D, mid, nombre)); return (json.loads(v["Plano"]), v["Firma"]) if v else None
def escribe(p, mid, nombre=None):
    """Pone la de un mapa al dia en el proyecto cargado. Devuelve (si ha cambiado, avisos)"""
    DG = gvar(p, "DatosGame"); D = to_py(DG); ya = escrita(D, mid, nombre); d, firma, avisos = definicion(p, D, mid, ya and ya[0], nombre)
    if child(DG, "Cartografia") is None: DG["children"].append(V("Cartografia", {}))
    if ya != (d, firma): setchild(child(DG, "Cartografia"), donde(D, mid, nombre), {"Firma": firma, "Plano": json.dumps(d, ensure_ascii=False, separators=(",", ":"))})
    print(donde(D, mid, nombre), len(d["Habitaciones"]), "habitaciones,", len(d["Conexiones"]), "conexiones,", len(d["Sectores"]), "sectores"); [print("  ERROR", a) for a in avisos]; return ya != (d, firma), avisos
if __name__ == "__main__":
    ruta = sys.argv[1]; p = cargar(ruta); D = to_py(gvar(p, "DatosGame")); r = [escribe(p, m, e) for m in D["Mapas"] for e in planos_de(D, m)]
    if any(a for _, a in r): sys.exit("No se guarda: corrige los errores de arriba.")
    if any(c for c, _ in r): guardar_validado(p, ruta)
    else: print("Ya estaba al dia")
