"""Fase 37: histeresis en el fundido de Traspasables/Decoraciones (Sis_Mundo_Transparencias).
Antes: al pisar el borde de un tile, la colision se activaba/desactivaba cada fotograma y el tween se relanzaba (Once se rearma)
  yendo y viniendo entre opacidad 50/100 y 255 = parpadeo del mapa entero.
Ahora: mientras hay colision se reinicia un temporizador; solo se restaura la opacidad cuando lleva 0.25 s sin colision.
Uso: python3 fase37_transparencias.py Lost_Signal_Extraction.json"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
ex = next(e for e in p["externalEvents"] if e["name"] == "Sis_Mundo_Comun")
def grupos_de(evs):
    for e in evs:
        if e.get("name") in ("Z Indez Paredes", "Z Indez Decoracion"): yield e
        yield from grupos_de(e.get("events", []))
grupos = sorted(grupos_de(ex["events"]), key=lambda g: g["name"] != "Z Indez Paredes")
assert len(grupos) == 2, len(grupos)
for g, timer in zip(grupos, ("TranspParedes", "TranspDeco")):
    evs = g["events"]; assert len(evs) == 3, g["name"]
    colision, restaura = evs[1], evs[2]
    assert not any(c["type"].get("inverted") for c in colision["conditions"]) and restaura["conditions"][0]["type"].get("inverted")
    reinicia = copy.deepcopy(colision)
    reinicia["conditions"] = [c for c in reinicia["conditions"] if "Once" not in c["type"]["value"]]
    reinicia["actions"] = [{"type": {"value": "ResetTimer"}, "parameters": ["", f'"{timer}"']}]
    restaura["conditions"].insert(1, {"type": {"value": "CompareTimer"}, "parameters": ["", f'"{timer}"', ">=", "0.25"]})
    evs.insert(1, reinicia)
guardar(p, ruta); print("fase 37 aplicada")
