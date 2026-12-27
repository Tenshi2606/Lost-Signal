"""Indice de mapas (ADR-034, S6): escribe DatosGame.Mapas.<Id>.Ficha desde las instancias de la escena del mapa.
Ficha = {Enemigos{Tipo:n}, Zonas[{Id,Cantidad}], Cajas{Tipo:n}, Extracciones[{Nombre,Tiempo,Tipo}], Portales[{Id,Destino}], ZonasBotin[Id], Firma}.
Firma = hash de las instancias relevantes: val/mapa.py falla si no coincide (se editó el mapa sin regenerar).
Flujo: editar el mapa en GDevelop -> cerrarlo -> python3 Herramientas/indice_mapas.py Lost_Signal_Extraction.json
Lo que no se deriva (Peligro, Nombre/Descripcion en Textos.Mapas.<Id>) se escribe a mano."""
import sys, os, hashlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
EXTRA = ("Contenedor", "PuntoExtraccion", "ZonaTrigger", "EnemySpawner", "Portal")
def vars_(i): return {v["name"]: to_py(v) for v in i.get("initialVariables", [])}
def relevantes(p, D, escena):
    nombres = set(D["Enemigos"]) | set(EXTRA)
    return sorted(((i["name"], round(i["x"]), round(i["y"]), json.dumps(vars_(i), sort_keys=True, ensure_ascii=False)) for i in escena["instances"] if i["name"] in nombres))
def ficha(p, D, id_mapa, nombre=None):
    esc = escena(p, nombre or D["Mapas"][id_mapa]["Escena"]); rel = relevantes(p, D, esc)
    f = {"Enemigos": {}, "Zonas": [], "Cajas": {}, "Extracciones": [], "Portales": [], "ZonasBotin": []}
    for n, x, y, v in rel:
        v = json.loads(v)
        if n in D["Enemigos"]: f["Enemigos"][n] = f["Enemigos"].get(n, 0) + 1
        elif n == "Contenedor": f["Cajas"][v.get("Tipo", "")] = f["Cajas"].get(v.get("Tipo", ""), 0) + 1
        elif n == "ZonaTrigger" and v.get("Botin"): f["ZonasBotin"].append(v["Botin"])
        elif n == "ZonaTrigger" and not v.get("Sala"): f["Zonas"].append({"Id": v.get("IDZona", 0), "Cantidad": v.get("Cantidad", 0)})
        elif n == "PuntoExtraccion": f["Extracciones"].append({"Nombre": v.get("Nombre", ""), "Tiempo": v.get("Tiempo", 0), "Tipo": v.get("Tipo") or "Libre"})
        elif n == "Portal" and v.get("Destino"): f["Portales"].append({"Id": v.get("Id", ""), "Destino": v.get("Destino", "")})
    f["Firma"] = hashlib.sha256(json.dumps(rel, ensure_ascii=False).encode()).hexdigest()[:16]
    return f
if __name__ == "__main__":
    ruta = sys.argv[1]; p = cargar(ruta); D = to_py(gvar(p, "DatosGame")); M = child(gvar(p, "DatosGame"), "Mapas")
    for m in M["children"]:
        setchild(m, "Ficha", ficha(p, D, m["name"])); print(m["name"], "ficha escrita")
    from cartografia import escribe  # el plano del mapa sale de la misma escena
    if any([escribe(p, m, e)[1] for m in D["Mapas"] for e in planos_de(D, m)]): sys.exit("No se guarda: corrige los errores de arriba.")
    guardar_validado(p, ruta)
