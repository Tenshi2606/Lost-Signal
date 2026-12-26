"""Comprobador de enemigos (plantilla unica). Cada clave de DatosGame.Enemigos:
- es un objeto global del grupo Enemys (y al reves: todo el grupo tiene datos),
- tiene el mismo arbol de variables que la plantilla (Skorn) y comportamiento Pathfinding,
- tiene las animaciones que pide su juego (DatosGame.Animaciones.<X>, Config.Animaciones o Enemigo) y una animacion con su nombre en el objeto Cuerpo,
- Pathfinding como lo espera lsNav (celda 16, sin margen, desfase ni suavizado propios) y mascara de tamano navegable (imprime por donde cabe cada uno),
- trae sus categorias (Docs/22 §2) con todos los campos numericos, y un IA.Movimiento y Combate.Tipo que la IA conoce.
Uso: python3 -I val/enemigos.py proyecto.json"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import huella
p = json.load(open(sys.argv[1], encoding="utf-8"))
def to_py(v):
    t = v.get("type")
    if t == "structure": return {c["name"]: to_py(c) for c in v.get("children", [])}
    if t == "array": return [to_py(c) for c in v.get("children", [])]
    return v.get("value")
def forma(vs):  # nombres y tipos, sin valores
    return {v["name"]: (forma(v.get("children", [])) if v["type"] == "structure" else v["type"]) for v in vs}
D = to_py(next(v for v in p["variables"] if v["name"] == "DatosGame"))
G = {o["name"]: o for o in p["objects"]}
grupo = [o["name"] for o in next(g for g in p["objectsGroups"] if g["name"] == "Enemys")["objects"]]
PLANTILLA = "Skorn"
CAMPOS = {"Config": ["Escala", "MiraDerecha", "Etiqueta"], "Stats": ["Vida", "Velocidad"], "Combate": ["Dano", "Cadencia"], "Combate.Distancia": ["Ataque", "Minima", "Preferida"],
          "IA.Deteccion": ["Vision", "Angulo", "Oido", "Perder", "Olvido", "Correa", "Cerca", "Reaccion", "Busqueda", "Avisa"],
          "IA.Patrulla": ["Radio", "Espera", "Velocidad"]}
errores = 0
def mal(*a):
    global errores; errores += 1; print("  ERROR", *a)
base = forma(G[PLANTILLA]["variables"])
for n in sorted(set(D["Enemigos"]) | set(grupo)):
    if n not in G: mal(n, "no es un objeto global"); continue
    if n not in grupo: mal(n, "no esta en el grupo Enemys")
    if n not in D["Enemigos"]: mal(n, "sin datos en DatosGame.Enemigos"); continue
    o = G[n]
    if forma(o["variables"]) != base: mal(n, "variables distintas de la plantilla", PLANTILLA, "(copia el arbol de", PLANTILLA + ")")
    pf = next((b for b in o["behaviors"] if b["type"] == "PathfindingBehavior::PathfindingBehavior" and b["name"] == "Pathfinding"), None)
    if not pf: mal(n, "sin comportamiento Pathfinding")
    elif (pf["cellWidth"], pf["cellHeight"], pf["extraBorder"], pf["smoothingMaxCellGap"], pf["allowDiagonals"]) != (16, 16, 0, 0, True): mal(n, "Pathfinding con valores propios: celda 16x16, margen 0, suavizado 0, diagonales si (lsNav lo ajusta al tamano)")
    if not any(e["name"] == "Silueta" for e in o["effects"]): mal(n, "sin el efecto Silueta (copialo de", PLANTILLA + "): no se veria al atacar escondido (Docs/30)")
    anims = {a["name"] for a in o.get("animations", [])}
    AN = D["Animaciones"]; E = D["Enemigos"][n]; K = E.get("Combate") or {}; mov = (E.get("IA") or {}).get("Movimiento")
    for a in {e["Anim"] for e in AN[n if n in AN else (E.get("Config") or {}).get("Animaciones") or "Enemigo"]["Estados"].values() if e["Anim"]}:
        if a not in anims: mal(n, "sin animacion", a)
    if "Basico" in E: mal(n, "tiene datos viejos (Basico): copia la forma de otro enemigo (Docs/22 §2)")
    pide = dict(CAMPOS)
    if K.get("Tipo") == "arma": pide.pop("Combate.Distancia"); pide.update({"Combate.Arma": ["Rafaga", "Cadencia", "Recarga", "Dispersion", "VelocidadBala", "Giro"], "Loot": ["Arma", "Piezas"], "Loot.Municion": ["Chance", "Min", "Max"]})
    elif K.get("Tipo") != "ninguno": pide["Combate.Golpe"] = ["Preparacion", "Duracion", "Fija"]
    if mov == "rango" and K.get("Tipo") != "arma": pide["IA.Tactica"] = ["Agresividad", "BuscaCobertura", "Exposicion", "Recuperacion"]
    for man, campos in (("Zigzag", ["Paso", "Ancho", "Velocidad"]), ("Esquiva", ["Chance", "Distancia", "Paso", "Velocidad", "Impulso", "Cada"]), ("Dash", ["Cada", "Paso", "Velocidad", "Impulso"]), ("Acecha", ["Distancia", "Angulo", "Paciencia"]), ("Huida", ["Distancia", "Aliados", "Velocidad"]), ("Energia", ["Max", "Regen", "Retardo", "Rodar", "Reserva"]), ("Cautela", ["Distancia", "Mira", "Cada", "Sigilo"]), ("Engano", ["Chance", "Cada", "Dura", "Gesto", "Vida", "Perdona"])): # Docs/31 §3
        if man == "Dash" and man in E["IA"] and E["IA"][man]["Velocidad"] * E["Stats"]["Velocidad"] > 600: mal(n, "IA.Dash pasa de 600 px/s")
        if man in E["IA"] or (man == "Huida" and E["IA"].get("Perfil") == "vigia"): pide["IA." + man] = campos
    if "Energia" in E["IA"] and E["IA"]["Energia"].get("Rodar", 0) > E["IA"]["Energia"].get("Max", 0): mal(n, "IA.Energia: Rodar cuesta mas que Max, nunca rodaria")
    if ("Cautela" in E["IA"] or "Engano" in E["IA"]) and "Esquiva" not in E["IA"]: mal(n, "IA.Cautela e IA.Engano necesitan IA.Esquiva (Docs/20)")
    for sec, campos in pide.items():
        d = E
        for x in sec.split("."): d = (d or {}).get(x) or {}
        for c in campos:
            if not isinstance(d.get(c), (int, float)): mal(n, "falta %s.%s" % (sec, c))
    if "Cuerpo" in G and n not in {x["name"] for x in G["Cuerpo"]["animations"]}: mal(n, "sin animacion en el objeto Cuerpo (ultimo fotograma de su death)")
    if mov not in ("melee", "rango", "fijo"): mal(n, "IA.Movimiento desconocido", mov)
    if K.get("Tipo") not in ("melee", "arma", "ninguno"): mal(n, "Combate.Tipo desconocido", K.get("Tipo"))
tallas = [(n, n, d["Config"].get("Escala") or 1) for n, d in D["Enemigos"].items() if n in G] + [("jefe " + k, j["Objeto"], j.get("Escala") or 1) for k, j in D["Jefes"].items() if j["Objeto"] in G]
for quien, n, e in tallas:
    h = huella(p, sys.argv[1], n, e); an, al = h[6:]; pasa = lambda t: 1 if t <= 32 else 2
    print("  %-20s cuerpo %.0fx%.0f px, cabe en pasillos de %d tile(s) en vertical y %d en horizontal" % (quien, an, al, pasa(an), pasa(al)))
    if max(h[:4]) > 32: print("  AVISO %s: su cuerpo pasa de 32 px desde el origen; el Pathfinding no mira cajas tan lejos y podria pisarlas (Docs/21)" % quien)
print("Enemigos:", sorted(D["Enemigos"]))
print("SIN ERRORES" if not errores else "%d errores" % errores)
sys.exit(1 if errores else 0)
