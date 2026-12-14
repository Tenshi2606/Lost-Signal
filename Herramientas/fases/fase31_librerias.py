"""Fase 31 (ADR-020): lsRobot usa `version` como el resto de librerias. Uso: python3 fase31_librerias.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
b = [b for ex in p["externalEvents"] for b in bloques(ex["events"]) if "// Integridad del robot (Santuario y mapas" in "\n".join(b["inlineCode"])]
assert len(b) == 1
t = "\n".join(b[0]["inlineCode"])
for a, n in [("game.lsRobot.v !== 2", "game.lsRobot.version !== 3"), ("    v: 2,", "    version: 3,")]:
    assert t.count(a) == 1, a; t = t.replace(a, n)
b[0]["inlineCode"] = t.split("\n")
guardar(p, ruta); print("fase 31 aplicada")
