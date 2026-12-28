"""Crea o rehace un mapa desde un generador (niveles/nivel0.py como plantilla).
Uso:  python nuevo_mapa.py proyecto.json salida.json generador.py [EscenaBase]
- Si la escena del generador (ESCENA) no existe, la crea copiando EscenaBase (por defecto Mapa_Nivel0): capas, luz,
  objetos de escena y eventos (solo 'Enlace a Escena_Mapa'). Si ya existe, SE NIEGA (ADR-021: un mapa existente se edita
  en GDevelop). Solo con --rehacer (ultimo argumento) reemplaza todas sus instancias: perderias los retoques hechos a mano.
- DatosGame.Mapas.<ID>: lo crea (copia del de la base) si falta; pone Config.Nombre, Escena y Jefes.
- ENLACES: crea Portales en otras escenas hacia este mapa.
El generador define: ID, ESCENA, NOMBRE, W, H, T, suelo, col, deco (listas de filas de tiles), TILE_HIT_COL, JUGADOR,
PORTALES, EXTRACCION, CAJAS, GUARDIAS, ZONAS, SPAWNERS, JEFES, ENLACES y comprobar() (todo alcanzable).
Opcional: APARICIONES [(tile x, tile y, angulo)] = entradas al azar desde el selector (PuntoAparicion; el angulo es hacia donde entra). Sin ella, un solo punto en JUGADOR. El Player no se coloca: se crea por codigo (ADR-051).
Opcional: PATRULLAS [(Ruta, Orden, tile x, tile y)]; un guardia la sigue si su tupla (Tipo, x, y, mirada, Ruta, Arma) trae esa Ruta; Arma = ItemId de otra arma para un enemigo equipado ("" = la suya).
Opcional: GRUPOS = DatosGame.Mapas.<ID>.Patrullas {Inicio, Max, Cada, Distancia, Grupos [{Encuentro, Peso, Rutas}]}: los grupos que recorren esas rutas y se reponen (Docs/28).
Opcional: PUERTAS [(animacion de Puerta = <Tipo>_H o <Tipo>_V, tile x, tile y, ItemId que la abre)] (Docs/27; sin el ultimo, sin llave).
Opcional: AJUSTES, EVENTOS y SUELTO = DatosGame.Mapas.<ID>.Ajustes, Eventos y Suelto; sin ellos, un mapa nuevo hereda los de la escena base.
Opcional: SECTORES {Celdas, Lista} = las partes del nivel y su papel, para el reparto y el mapa (DatosGame.Mapas.<ID>.Planos.<ESCENA>; los pone backrooms.py, Docs/39);
PLANOS [semillas] = otros planos del mismo mapa (ADR-169): por cada una, otra escena (ESCENA + "_B", "_C"...) con los mismos Ids. En cada expedicion la semilla elige uno. Un plano suelto: --plano=B.
Opcional: TEMA = Id de DatosGame.Temas (atlas de 8 x 4 y luz); PALETA = datos de nuevo_tema.py: si el TEMA no existe, se crea con ellos; ZONAS_BOTIN [(Id de ZonasBotin, tile x, tile y, ancho, alto)]; INTERIOR = Id de DatosGame.Interiores para esas zonas;
SALAS_CAMBIAN [(Grupo de VersionesSala, tile x, tile y, ancho, alto)] = salas que eligen version en cada expedicion (Docs/29);
REPARTO = DatosGame.Mapas.<ID>.Reparto: reglas de lsReparto para ese mapa (Docs/37; sin el, un mapa nuevo hereda las de la escena base); TIPOS_SALIDA {Nombre: tipo de DatosGame.Extracciones};
BUCLE 1 = mapa sin fin: sus bordes casan (lsBucle, Docs/29); DESCRIPCION, PELIGRO 1-3, EN {Nombre, Descripcion}, DESDE_SANTUARIO 1 (abierto en la tele desde el principio), FIJA 1 (al descubrirlo se queda en la tele; sin ella solo se llega por portal), CATEGORIA (pestaña de la tele, por defecto Estratos), TRANSICION y SONIDO (ambiente): con ellos el mapa queda dado de alta entero, con su ficha.
Luego: python val/mapa.py salida.json  (desde Herramientas/)  (comprueba que nada quede en una pared y que los portales casen)."""
import sys, os, copy, importlib.util
sys.path[:0] = [q for a in [os.path.dirname(os.path.abspath(__file__))] for q in (a, os.path.join(a, "niveles"))]  # niveles: plantillas.py
from gd import *
REHACER = "--rehacer" in sys.argv
PLANO = next((a[8:] for a in sys.argv if a.startswith("--plano=")), "")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
src, dst, gen_path = args[:3]
base_name = args[3] if len(args) > 3 else "Mapa_Nivel0"
if PLANO:  # la misma ficha con otra semilla: hay que saberla antes de generar
    import plantillas, re; plantillas.SEMILLA = [int(q) for q in re.search(r"\bPLANOS=\[([\d, ]+)\]", open(gen_path, encoding="utf-8").read()).group(1).split(",")][ord(PLANO) - 66]
spec = importlib.util.spec_from_file_location("gen_mapa", gen_path); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
M.comprobar()
PRINCIPAL = M.ESCENA
if PLANO: M.ESCENA += "_" + PLANO
p = cargar(src)
T = M.T
dg = gvar(p, "DatosGame"); mapas = child(dg, "Mapas"); enemigos = set(to_py(child(dg, "Enemigos")))
base = escena(p, base_name); assert base, "no existe la escena base " + base_name
def mangle(n): return "".join(ch if ch.isalnum() else "_%d" % ord(ch) for ch in n)
sc = escena(p, M.ESCENA)
if sc is not None and not REHACER:
    sys.exit("La escena %s ya existe: se edita en GDevelop (ADR-021). Para rehacerla desde el generador y PERDER los retoques a mano, anade --rehacer." % M.ESCENA)
previo = child(mapas, M.ID)
if previo is not None and to_py(child(previo, "Escena")) != PRINCIPAL:
    sys.exit("El ID %s ya es de la escena %s: pon otro ID en el generador (con este se perderian los datos de ese mapa)." % (M.ID, to_py(child(previo, "Escena"))))
if sc is None:
    sc = copy.deepcopy(base); nuevos_uuid(sc); sc["name"] = M.ESCENA; sc["mangledName"] = mangle(M.ESCENA)
    p["layouts"].append(sc)
    (carpeta_de(p["layoutsFolderStructure"], base_name, "itemName") or p["layoutsFolderStructure"])["children"].append({"itemName": M.ESCENA})
    print("Escena nueva", M.ESCENA, "(copia de %s)" % base_name)
if child(mapas, M.ID) is None:
    de_base = next(c for c in mapas["children"] if to_py(child(c, "Escena")) == base_name)
    nuevo = copy.deepcopy(de_base); nuevos_uuid(nuevo); nuevo["name"] = M.ID; mapas["children"].append(nuevo)
    nuevo["children"] = [c for c in nuevo["children"] if c["name"] != "Requiere"]; setchild(nuevo, "Ambiente", [])  # son del mapa copiado
dm = child(mapas, M.ID)
child(child(dm, "Config"), "Nombre")["value"] = M.NOMBRE
child(dm, "Escena")["value"] = PRINCIPAL
setchild(dm, "Jefes", [{"Jefe": j, "Chance": c, "X": x * T, "Y": y * T} for j, c, x, y in M.JEFES])

def plantilla(n):
    for lay in (base, sc):
        i = next((i for i in (lay or {}).get("instances", []) if (i["name"] in enemigos if n == "Enemigo" else i["name"] == n)), None)
        if i: return i
    raise SystemExit("sin instancia de ejemplo para " + n)
def ivar(n, v): return {"name": n, "type": "number" if isinstance(v, (int, float)) else "string", "value": v}
def nueva(n, x, y, vars_=None, b=None, **kw):
    i = copy.deepcopy(b or plantilla(n)); i.update({"name": n, "persistentUuid": U(), "x": x, "y": y})
    if vars_ is not None: i["initialVariables"] = vars_
    i.update(kw); return i
def tm(n, g):
    i = copy.deepcopy(plantilla(n)); i.update({"persistentUuid": U(), "x": 0, "y": 0, "customSize": True, "width": M.W * T, "height": M.H * T})  # el tamano de la escena copiada lo dibujaria estirado
    i["stringProperties"] = [{"name": "tilemap", "value": json.dumps({"tileWidth": T, "tileHeight": T, "dimX": M.W, "dimY": M.H, "layers": [{"id": 0, "alpha": 1, "tiles": g}]}, separators=(",", ":"))}]
    return i
NUEVA = {"angle": 0, "customSize": False, "depth": 0, "height": 0, "keepRatio": True, "layer": "", "name": "", "persistentUuid": "", "width": 0, "x": 0, "y": 0, "zOrder": 4, "numberProperties": [], "stringProperties": [], "initialVariables": []}
ins = [tm("Suelos", M.suelo), tm("Decoraciones", M.deco), tm("Colisiones", M.col)]
anim = lambda o, n: next(i for i, a in enumerate(next(x for x in p["objects"] if x["name"] == o)["animations"]) if a["name"] == n)
dibujo = lambda o, n: [{"name": "animation", "value": anim(o, n)}]  # la animacion con la que se ve en el editor
for k, (t, c, r) in enumerate(M.CAJAS):
    ins.append(nueva("Contenedor", c * T + 16, r * T + 16, [ivar("Tipo", t), ivar("Id", "%s_Caja%d" % (M.ID, k + 1))] + ([ivar("Fija", 1)] if (c, r) in getattr(M, "CAJAS_FIJAS", ()) else []), b=NUEVA, zOrder=4, numberProperties=dibujo("Contenedor", t)))
for k, (a, c, r, *ll) in enumerate(getattr(M, "PUERTAS", [])):
    ins.append(nueva("Puerta", c * T, r * T, [ivar("Id", "%s_Puerta%d" % (M.ID, k + 1))] + [ivar("Llave", q) for q in ll], b=NUEVA, zOrder=4, numberProperties=dibujo("Puerta", a)))
for n, c, r, m, *extra in M.GUARDIAS:
    assert n in enemigos, "enemigo sin datos: " + n
    ins.append(nueva(n, c * T + 16, r * T + 16, [V("Colocacion", {"Arma": "", "Id": "", "Mirada": m, "Ruta": "", **dict(zip(("Ruta", "Arma"), extra))})], b=plantilla("Enemigo")))
for rt, orden, c, r in getattr(M, "PATRULLAS", []):
    ins.append(nueva("PuntoPatrulla", c * T + 16, r * T + 16, [ivar("Ruta", rt), ivar("Orden", orden)], b=plantilla("EnemySpawner")))
for c, r, ang in getattr(M, "APARICIONES", None) or [(*M.JUGADOR, 0)]:
    ins.append(nueva("PuntoAparicion", c * T + 16, r * T + 16, [], b=plantilla("PuntoAparicion"), angle=ang))
for n, t, c, r in M.EXTRACCION:
    ins.append(nueva("PuntoExtraccion", c * T, r * T, [ivar("Nombre", n), ivar("Tiempo", t), ivar("Tipo", getattr(M, "TIPOS_SALIDA", {}).get(n, ""))], opacity=255))
def portal(pid, dest, lleg, nom, c, r, forma="EscaleraBaja", sx=32, sy=66):  # sin destino = escalera entre pisos, que no se mueve de sitio (lsInterior, pieza Pisos); forma = animacion (DatosGame.Portales); sale a (sx, sy) px del Portal
    return nueva("Portal", c * T, r * T, [ivar("Id", pid), ivar("Destino", dest), ivar("Llegada", lleg), ivar("Nombre", nom), ivar("SalidaX", sx), ivar("SalidaY", sy)] + ([] if dest else [ivar("Fija", 1)]), b=NUEVA, zOrder=4, numberProperties=dibujo("Portal", forma))  # NUEVA: a su tamano y opaco
for q in M.PORTALES: ins.append(portal(*q))
for z, n, c, r, w, h in M.ZONAS:
    ins.append(nueva("ZonaTrigger", c * T, r * T, [ivar("IDZona", z), ivar("Cantidad", n)], width=w * T, height=h * T, customSize=True))
for k, (b, c, r, w, h) in enumerate(getattr(M, "ZONAS_BOTIN", [])):
    ins.append(nueva("ZonaTrigger", c * T, r * T, [ivar("IDZona", 101 + k), ivar("Cantidad", 0), ivar("Botin", b), ivar("Interior", "Piso" if (getattr(M, "PLANTAS", None) or [0] * (k + 1))[k] else getattr(M, "INTERIOR", ""))], width=w * T, height=h * T, customSize=True))
for k, (g, c, r, w, h) in enumerate(getattr(M, "SALAS_CAMBIAN", [])):
    ins.append(nueva("ZonaTrigger", c * T, r * T, [ivar("IDZona", 201 + k), ivar("Cantidad", 0), ivar("Sala", g)], width=w * T, height=h * T, customSize=True))
for sid, z, tipo, c, r in M.SPAWNERS:
    ins.append(nueva("EnemySpawner", c * T + 16, r * T + 16, [ivar("IDSpawner", sid), ivar("ZonaPertenece", z), ivar("Tipo", tipo)]))
sc["instances"] = ins
tema = getattr(M, "TEMA", "")
if tema:
    setchild(dm, "Tema", tema)
    if not child(child(dg, "Temas"), tema):
        import nuevo_tema; assert hasattr(M, "PALETA"), "el tema %s no existe y el generador no trae PALETA" % tema
        nuevo_tema.tema(p, tema, M.PALETA, nuevo_tema.crear(os.path.dirname(os.path.abspath(dst)), tema, M.PALETA)); print("Tema nuevo", tema)
    elif getattr(M, "PALETA", {}).get("Props"):  # el tema ya existia sin el catalogo: se le ponen las filas 8-11
        import nuevo_tema, arte_props; arte_props.poner(p, dst); nuevo_tema.crear(os.path.dirname(os.path.abspath(dst)), tema, M.PALETA)
        t_ = to_py(child(child(dg, "Temas"), tema)); nuevo_tema.con_props(t_); setchild(child(dg, "Temas"), tema, t_)
    atlas = to_py(child(child(dg, "Temas"), tema))["Tiles"]
    for o in sc["objects"]:
        if o["type"] == "TileMap::SimpleTileMap": o["content"].update(atlasImage=atlas, rowCount=12 if getattr(M, "PALETA", {}).get("Props") else 8, columnCount=8, tileSize=32, tilesWithHitBox="")
for o in sc["objects"]:
    if o["name"] == "Colisiones":
        o["content"]["tilesWithHitBox"] = ",".join(str(t) for t in sorted(set(int(x) for x in o["content"]["tilesWithHitBox"].split(",") if x) | set(M.TILE_HIT_COL)))
for esc, pid, lleg, c, r, *forma in M.ENLACES if not PLANO else []:
    otra = escena(p, esc); assert otra, "no existe la escena " + esc
    otra["instances"] = [i for i in otra["instances"] if not (i["name"] == "Portal" and any(v["name"] == "Id" and v["value"] == pid for v in i["initialVariables"]))]
    otra["instances"].append(portal(pid, M.ID, lleg, M.NOMBRE, c, r, *forma))
cfg = child(dg, "Config")
if getattr(M, "DESCRIPCION", ""):
    en = child(child(child(child(dg, "Idiomas"), "Traducciones"), "en"), "Textos")
    for t, v in ((child(dg, "Textos"), {"Nombre": M.NOMBRE, "Descripcion": M.DESCRIPCION}), (en, {k: v for k, v in getattr(M, "EN", {}).items() if k != "Categoria"})): setchild(child(child(t, "Expediciones"), "Mapas"), M.ID, v)
setchild(dm, "Bucle", getattr(M, "BUCLE", 0))
setchild(dm, "Fija", getattr(M, "FIJA", 0)); setchild(dm, "Categoria", getattr(M, "CATEGORIA", "Sectores"))
_exp = child(cfg, "Expediciones"); _cats = to_py(child(_exp, "Categorias"))
if getattr(M, "CATEGORIA", "Sectores") not in _cats:   # pestaña nueva, la ultima
    setchild(_exp, "Categorias", _cats + [M.CATEGORIA])
    for t, v in ((dg, M.CATEGORIA), (child(child(child(dg, "Idiomas"), "Traducciones"), "en"), getattr(M, "EN", {}).get("Categoria", M.CATEGORIA))): setchild(child(child(child(t, "Textos"), "Expediciones"), "Categorias"), M.CATEGORIA, v)
if getattr(M, "PELIGRO", 0): setchild(dm, "Peligro", M.PELIGRO)
if getattr(M, "GRUPOS", None): setchild(dm, "Patrullas", M.GRUPOS)
if getattr(M, "REPARTO", None): setchild(dm, "Reparto", M.REPARTO)
for k in ("Ajustes", "Eventos", "Suelto", "Climas"):
    if hasattr(M, k.upper()): setchild(dm, k, getattr(M, k.upper()))
if getattr(M, "TRANSICION", ""): setchild(dm, "Transicion", M.TRANSICION)
if getattr(M, "SONIDO", ""): setchild(child(child(cfg, "Sonido"), "Escenas"), M.ESCENA, {"Musica": "", "Ambiente": M.SONIDO})
sal = child(child(cfg, "Expediciones"), "Salidas")
if getattr(M, "DESDE_SANTUARIO", 0) and M.ID not in to_py(sal): sal["children"].append(V(None, M.ID))
S = getattr(M, "SECTORES", None); otros = child(dm, "Planos")
if S or PLANO or otros:  # con un solo plano y sin sectores no hace falta
    if otros is None: setchild(dm, "Planos", {}); otros = child(dm, "Planos")
    if PLANO and child(otros, PRINCIPAL) is None: setchild(otros, PRINCIPAL, {})
    setchild(otros, M.ESCENA, {"Celdas": S["Celdas"], "Sectores": [{"Id": s["Id"], "Papeles": s["Papeles"]} for s in S["Lista"]]} if S else {})
from indice_mapas import ficha
if not PLANO: setchild(dm, "Ficha", ficha(p, to_py(dg), M.ID))
from cartografia import escribe
escribe(p, M.ID, M.ESCENA)
guardar(p, dst)
print("Mapa %s (%s) %dx%d: %d cajas, %d guardias, %d extracciones, %d zonas, %d spawners, %d jefes, %d enlaces" % (
    M.ID, M.ESCENA, M.W, M.H, len(M.CAJAS), len(M.GUARDIAS), len(M.EXTRACCION), len(M.ZONAS), len(M.SPAWNERS), len(M.JEFES), len(M.ENLACES)))
if not PLANO:  # y sus otros planos, uno a uno sobre lo recien escrito
    import subprocess
    for k in range(len(getattr(M, "PLANOS", []))):
        if subprocess.run([sys.executable, *(["-B"] if sys.dont_write_bytecode else []), __file__, dst, dst, gen_path, base_name, "--plano=" + chr(66 + k), *(["--rehacer"] if REHACER else [])]).returncode: sys.exit("El plano %s no se ha podido crear" % chr(66 + k))
