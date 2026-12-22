"""Fase 102: particula, sonidos y temblor de los enemigos por datos (fase102_efectos.js). Quita de los eventos la particula fija,
el sonido de la bala y una limpieza que nunca se cumplia (el cronometro "VidaSangre" no se arrancaba: los emisores se acumulaban).
Uso: python3 -I Herramientas/fases/fase102_efectos.py Lost_Signal_Extraction.json"""
import sys, os, json, copy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
evs = next(x for x in p["externalEvents"] if x["name"] == "Sis_Enemigos")["events"]
G = {e["name"]: e for e in evs if e.get("name")}
def acciones(es):
    for e in es:
        yield e
        yield from acciones(e.get("events", []))
def fuera(grupo, pred):
    n = 0
    for e in acciones(G[grupo]["events"]):
        if "actions" in e:
            a = [x for x in e["actions"] if not pred(x)]; n += len(e["actions"]) - len(a); e["actions"] = a
    return n
suena = [x for e in acciones(G["Sis_Enemigos_BalasJugador"]["events"]) for x in e.get("actions", []) if x["type"]["value"] == "PlaySound" and x["parameters"][1].startswith("837b")]
assert len(suena) == 1; recurso = suena[0]["parameters"][1]
assert fuera("Sis_Enemigos_BalasJugador", lambda x: x == suena[0]) == 1
assert fuera("Sis_Enemigos_DanoRecibido", lambda x: x["type"]["value"] == "Create" and x["parameters"][1] == "SangreImpacto") == 1
B = G["Sis_Enemigos_BalasJugador"]["events"]
quita = [e for e in B if "VidaSangre" in json.dumps(e.get("conditions", []))]; assert len(quita) == 1; B.remove(quita[0])
def primer_js(es): return next(e for e in acciones(es) if e.get("inlineCode"))
js = copy.deepcopy(primer_js(evs)); js["inlineCode"] = open(os.path.join(AQUI, "fase102_efectos.js"), encoding="utf-8").read().rstrip("\n").split("\n")
js["parameterObjects"] = ""
D = G["Sis_Enemigos_DanoRecibido"]["events"]; D.insert(1 if D[0]["type"].endswith("Comment") else 0, js)
DG = gvar(p, "DatosGame")
setchild(child(DG, "Config"), "EfectosEnemigo", {"Particula": "SangreImpacto", "ParticulaDura": 0.5, "SonidoImpacto": "GolpeEnemigo", "SonidoMuerte": "", "TemblorMuerte": 0})
setchild(child(DG, "Sonidos"), "GolpeEnemigo", {"Recurso": recurso, "Volumen": 1, "TonoMin": 1, "TonoMax": 1})
guardar(p, ruta)
print("fase 102: efectos de enemigos por datos")
