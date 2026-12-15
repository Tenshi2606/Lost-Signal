"""Fase 43: sin iluminacion (el usuario la quita: con la capa Lighting parpadeaban los tilemaps de Colisiones y suelo).
Borra objetos LuzJugador/Ambiente/TV_Selector, sus instancias, las capas Lighting, el comportamiento LightObstacle de Suelos
y el evento que movia LuzJugador (Sis_Jugador). Uso: python3 fase43_sin_luces.py Lost_Signal_Extraction.json"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
LUZ = {"LuzJugador", "Ambiente", "TV_Selector"}
def sin_carpeta(n):
    if "children" in n:
        n["children"] = [c for c in n["children"] if c.get("objectName") not in LUZ]
        for c in n["children"]: sin_carpeta(c)
        n["children"] = [c for c in n["children"] if "objectName" in c or c.get("children") or c.get("folderName") is None]
p["objects"] = [o for o in p["objects"] if o["name"] not in LUZ]; sin_carpeta(p["objectsFolderStructure"])
for l in p["layouts"]:
    l["objects"] = [o for o in l["objects"] if o["name"] not in LUZ]; sin_carpeta(l.get("objectsFolderStructure", {}))
    l["instances"] = [i for i in l["instances"] if i["name"] not in LUZ and i.get("layer") != "Lighting"]
    l["layers"] = [la for la in l["layers"] if not la.get("isLightingLayer")]
    for o in l["objects"]: o["behaviors"] = [b for b in o.get("behaviors", []) if not b["type"].startswith("Lighting")]
    l["behaviorsSharedData"] = [b for b in l.get("behaviorsSharedData", []) if not b["type"].startswith("Lighting")]
    for g in l.get("objectsGroups", []): g["objects"] = [o for o in g["objects"] if o["name"] not in LUZ]
for o in p["objects"]: o["behaviors"] = [b for b in o.get("behaviors", []) if not b["type"].startswith("Lighting")]
n = 0
def w(evs):
    global n
    keep = []
    for e in evs:
        if e.get("actions") and all(a["parameters"][:1] == ["LuzJugador"] for a in e["actions"]) and not e.get("conditions") and not e.get("events"): n += 1; continue
        w(e.get("events", [])); keep.append(e)
    evs[:] = keep
for x in p["externalEvents"]: w(x["events"])
assert n == 1, n
s = json.dumps(p, ensure_ascii=False)
assert "Lighting::" not in s and "LuzJugador" not in s and "TV_Selector" not in s, "quedan referencias a luces"
guardar(p, ruta); print("ok")
# Ingles por defecto (peticion del usuario): sin opcion guardada, ConfigGame.Idioma = 1 (= "en" en DatosGame.Idiomas.Orden).
# Se aplico aparte: child(gvar(p, "ConfigGame"), "Idioma")["value"] = 1
