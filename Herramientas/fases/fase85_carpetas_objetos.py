"""Fase 85: carpetas de objetos ordenadas (solo organizacion del editor: no cambia nombres de objeto ni eventos).
Global (Assets): 1 Jugador, 2 Armas, 3 Enemigos, 4 Saqueo, 5 Mundo, 6 Interfaz. Escenas: 1 Tiles (siempre primera), 2 Servicios / 2 Temporal, 3 Selector...
Contenedor y Cuerpo estaban en «Armas/Arma/Compra»: pasan a 4 Saqueo. Todo objeto vive en una carpeta (nada suelto en la raiz).
Uso: python3 Herramientas/fases/fase85_carpetas_objetos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def objs(n): return sorted(c["objectName"] for c in n.get("children", []) if "objectName" in c) + sum((objs(c) for c in n.get("children", []) if "folderName" in c), [])
def folder(n, name): return next(c for c in n["children"] if c.get("folderName") == name)
def obj(n, name):  # saca (y devuelve) un objeto de su carpeta
    for c in n.get("children", []):
        if c.get("objectName") == name: n["children"].remove(c); return c
        if "folderName" in c:
            r = obj(c, name)
            if r: return r
def F(name, *children): return {"folderName": name, "children": list(children)}
antes = sorted(objs(p["objectsFolderStructure"]))
A = p["objectsFolderStructure"]["children"][0]; assert A["folderName"] == "Assets"
cont, cuerpo, item = obj(A, "Contenedor"), obj(A, "Cuerpo"), obj(A, "ItemRecolectable")
armas = folder(A, "Armas"); armas["children"] = [c for c in armas["children"] if not (c.get("folderName") == "Arma")] + [F("Arma", {"objectName": "Arma"})]
armas["children"].sort(key=lambda c: c["folderName"] != "Arma")
jug = folder(A, "Jugador"); folder(jug, "Pathfinding")["folderName"] = "Guia"
zona = obj(A, "ZonaTrigger"); inter = folder(A, "Interfaz"); inter["children"].append(folder(A, "Inventario"))
A["children"] = [F("1 Jugador", *jug["children"]), F("2 Armas", *armas["children"]), F("3 Enemigos", *folder(A, "Enemigos")["children"]),
                 F("4 Saqueo", item, cont, cuerpo),
                 F("5 Mundo", F("Zonas", zona), F("Extraccion", *folder(A, "Extraccion")["children"]), F("Santuario", *folder(A, "Santuario")["children"])),
                 F("6 Interfaz", *inter["children"])]
assert sorted(objs(p["objectsFolderStructure"])) == antes, "cambio el conjunto de objetos"
ORDEN_TILES = ["Suelos", "Decoraciones", "Traspasables", "Colisiones"]
for l in p["layouts"]:
    r = l["objectsFolderStructure"]; a0 = sorted(objs(r)); ch = r["children"]
    for c in ch:
        if c.get("folderName") == "Tiles":
            c["folderName"] = "1 Tiles"; c["children"].sort(key=lambda o: ORDEN_TILES.index(o["objectName"]))
        elif c.get("folderName") == "Temporal": c["folderName"] = "2 Temporal"
        elif c.get("folderName") == "Selector de Mapas UI": c["folderName"] = "3 Selector de Mapas"
        elif c.get("folderName") == "Comercio": c["folderName"] = "2 Servicios"
        elif c.get("folderName") == "Menu Principal": c["folderName"] = "1 Menu Principal"
    if l["name"] == "Base_Hub":
        mesa = next(c for c in ch if c.get("objectName") == "MesaTrabajo"); ch.remove(mesa); folder(r, "2 Servicios")["children"].append(mesa)
    ch.sort(key=lambda c: c["folderName"])
    assert sorted(objs(r)) == a0 and all("folderName" in c for c in ch), l["name"]
guardar_validado(p, ruta); print("fase 85 aplicada")
