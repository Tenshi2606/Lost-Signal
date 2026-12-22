"""Fase 106: fuera SkornTirador, SkornTorreta y su segundo sistema de proyectiles (ProyectilEnemigo); fuera la escena Prueba_IA; robots en Gasolinera y Mina.
Los robots ocupan el sitio de los tiradores: mismo numero de enemigos por mapa. Los spawners sin Tipo pasan a elegir de un encuentro de su zona (antes: cualquier enemigo del juego).
Uso: python3 -I Herramientas/fases/fase106_sin_tiradores.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, subprocess
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, H)
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame")
FUERA = {"SkornTirador", "SkornTorreta", "ProyectilEnemigo"}
def sin(v, n): k = len(v["children"]); v["children"] = [c for c in v["children"] if c["name"] != n]; assert len(v["children"]) == k - 1, n
# Escena de pruebas
p["layouts"] = [l for l in p["layouts"] if l["name"] != "Prueba_IA"]
def saca(f, clave, malos): f["children"] = [c for c in f.get("children", []) if c.get(clave) not in malos]; [saca(c, clave, malos) for c in f["children"] if "children" in c]
saca(p["layoutsFolderStructure"], "itemName", {"Prueba_IA"}); sin(child(DG, "Mapas"), "PruebaIA")
for t in [DG] + child(child(DG, "Idiomas"), "Traducciones")["children"]:
    for camino in (["Textos", "Expediciones", "Mapas"], ["Mapas"]):
        v = t
        for k in camino: v = v and child(v, k)
        if v and child(v, "PruebaIA"): sin(v, "PruebaIA")
# Objetos, grupo, carpetas, cuerpos y datos
p["objects"] = [o for o in p["objects"] if o["name"] not in FUERA]; saca(p["objectsFolderStructure"], "objectName", FUERA)
g = next(g for g in p["objectsGroups"] if g["name"] == "Enemys"); g["objects"] = [o for o in g["objects"] if o["name"] not in FUERA]
cu = next(o for o in p["objects"] if o["name"] == "Cuerpo"); cu["animations"] = [a for a in cu["animations"] if a["name"] not in FUERA]
for n in ("SkornTirador", "SkornTorreta"): sin(child(DG, "Enemigos"), n)
EN = next(x for x in p["externalEvents"] if x["name"] == "Sis_Enemigos"); EN["events"] = [e for e in EN["events"] if e.get("name") != "Sis_Enemigos_AtaqueDistancia"]
# Encuentros por zona
setchild(DG, "Encuentros", {
    "Patrulla_Skorn": {"Cantidad": 3, "Tipos": [{"Tipo": "Skorn", "Peso": 3}, {"Tipo": "SkornAcechador", "Peso": 1}]},
    "Patio_Gasolinera": {"Cantidad": 3, "Tipos": [{"Tipo": "Skorn", "Peso": 3}, {"Tipo": "RobotGuardia", "Peso": 1}]},
    "Tuneles_Mina": {"Cantidad": 3, "Tipos": [{"Tipo": "Skorn", "Peso": 2}, {"Tipo": "SkornAcechador", "Peso": 2}, {"Tipo": "SkornBruto", "Peso": 1}]},
    "Ascensor_Mina": {"Cantidad": 3, "Tipos": [{"Tipo": "Skorn", "Peso": 2}, {"Tipo": "RobotGuardia", "Peso": 1}]}})
# Mapas: (x, y) del enemigo que se cambia -> nuevo tipo
CAMBIOS = {"Mapa_Gasolinera": {(512, 192): "RobotGuardia", (1312, 448): "RobotGuardia"},                              # surtidores; cruce hacia la caja rica
           "Mapa_Mina": {(1184, 192): "RobotGuardia", (1792, 480): "RobotAsalto", (1248, 1088): "RobotEscopeta"}}     # sala norte; paso al Pozo; sala de columnas con la caja rica
ZONAS = {"Mapa_Gasolinera": {2: "Patio_Gasolinera"}, "Mapa_Mina": {1: "Tuneles_Mina", 2: "Ascensor_Mina"}}
def ponvar(i, n, v):
    x = next((x for x in i["initialVariables"] if x["name"] == n), None)
    if x: x["value"] = v
    else: i["initialVariables"].append({"name": n, "type": "string", "value": v})
for esc, cambios in CAMBIOS.items():
    ins = escena(p, esc)["instances"]
    for i in ins:
        q = (round(i["x"]), round(i["y"]))
        if i["name"] in FUERA: i["name"] = cambios.pop(q)
        v = {x["name"]: x["value"] for x in i["initialVariables"]}
        if i["name"] == "ZonaTrigger" and v["IDZona"] in ZONAS[esc]: ponvar(i, "Encuentro", ZONAS[esc][v["IDZona"]])
        if i["name"] == "EnemySpawner" and v.get("Tipo") in FUERA: ponvar(i, "Tipo", "RobotAsalto")  # retaguardia del ascensor
    assert not cambios, cambios
guardar(p, ruta)
subprocess.run([sys.executable, "-I", os.path.join(H, "indice_mapas.py"), ruta], check=True)
s = open(ruta, encoding="utf-8").read()
for n in FUERA | {"Prueba_IA", "PruebaIA"}: assert '"%s"' % n not in s, n
print("fase 106 lista")
