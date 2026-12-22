"""Comprobador de enemigos (plantilla unica). Cada clave de DatosGame.Enemigos:
- es un objeto global del grupo Enemys (y al reves: todo el grupo tiene datos),
- tiene el mismo arbol de variables que la plantilla (Skorn) y comportamiento Pathfinding,
- tiene las animaciones que pide su juego (DatosGame.Animaciones.<X>, Basico.Animaciones o Enemigo) y una animacion con su nombre en el objeto Cuerpo,
- Pathfinding como lo espera lsNav (celda 16, sin margen, desfase ni suavizado propios) y mascara de tamano navegable (imprime por donde cabe cada uno),
- trae Basico, Deteccion y Patrulla con todos sus campos numericos y un TipoMovimiento/TipoAtaque que la IA conoce.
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
CAMPOS = {"Basico": ["Vida", "VelocidadBase", "Dano", "RangoAtaque", "RangoMinimo", "RangoOptimo", "CadenciaAtaque", "TiempoPreparacion", "DuracionHitbox"],
          "Deteccion": ["Vision", "Angulo", "Oido", "Perder", "Olvido", "Correa", "Cerca", "Reaccion", "Busqueda", "Avisa"],
          "Patrulla": ["Radio", "Espera", "Velocidad"]}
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
    anims = {a["name"] for a in o.get("animations", [])}
    AN = D["Animaciones"]; bas = D["Enemigos"][n].get("Basico", {})
    for a in {e["Anim"] for e in AN[n if n in AN else bas.get("Animaciones") or "Enemigo"]["Estados"].values() if e["Anim"]}:
        if a not in anims: mal(n, "sin animacion", a)
    for sec, campos in CAMPOS.items():
        d = D["Enemigos"][n].get(sec) or {}
        for c in campos:
            if not isinstance(d.get(c), (int, float)): mal(n, "falta %s.%s" % (sec, c))
    if "Cuerpo" in G and n not in {x["name"] for x in G["Cuerpo"]["animations"]}: mal(n, "sin animacion en el objeto Cuerpo (ultimo fotograma de su death)")
    b = D["Enemigos"][n].get("Basico", {})
    if b.get("TipoMovimiento") not in ("melee", "rango", "fijo"): mal(n, "TipoMovimiento desconocido", b.get("TipoMovimiento"))
    if b.get("TipoAtaque") not in ("melee", "distancia", "arma"): mal(n, "TipoAtaque desconocido", b.get("TipoAtaque"))
    if b.get("TipoAtaque") == "distancia" and not D["Enemigos"][n].get("Disparo"): mal(n, "dispara pero no tiene bloque Disparo")
    if b.get("TablaLoot") and b["TablaLoot"] not in D["TablasLoot"]: mal(n, "TablaLoot desconocida", b["TablaLoot"])
tallas = [(n, n, d["Basico"].get("Escala") or 1) for n, d in D["Enemigos"].items() if n in G] + [("jefe " + k, j["Objeto"], j.get("Escala") or 1) for k, j in D["Jefes"].items() if j["Objeto"] in G]
for quien, n, e in tallas:
    h = huella(p, sys.argv[1], n, e); an, al = h[6:]; pasa = lambda t: 1 if t <= 32 else 2
    print("  %-20s cuerpo %.0fx%.0f px, cabe en pasillos de %d tile(s) en vertical y %d en horizontal" % (quien, an, al, pasa(an), pasa(al)))
    if max(h[:4]) > 32: print("  AVISO %s: su cuerpo pasa de 32 px desde el origen; el Pathfinding no mira cajas tan lejos y podria pisarlas (Docs/21)" % quien)
print("Enemigos:", sorted(D["Enemigos"]))
print("SIN ERRORES" if not errores else "%d errores" % errores)
sys.exit(1 if errores else 0)
