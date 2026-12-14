"""Fase 35: HUD ordenado. Solo cambia posiciones (datos + 1 instancia del layout UI_HUD), sin tocar JS ni eventos.
Abajo-izq: texto de vida, barra de vida (260x20), barra de armadura, barra de stamina. Abajo-centro: uso rapido. Arriba-izq: ruido.
Uso: python3 fase35_hud.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
cfg = child(gvar(p, "DatosGame"), "Config")
def fija(bloque, **kv):
    b = child(cfg, bloque)
    for k, v in kv.items():
        c = child(b, k); assert c is not None, (bloque, k); c["value"] = v
fija("HUDVida", X=36, Y=668, Ancho=260, Alto=20)
fija("UsoRapido", X=554, Y=630)
fija("Ruido", **{})  # comprueba que existe
m = child(child(cfg, "Ruido"), "Medidor")
for k, v in (("X", 24), ("Y", 36)): child(m, k)["value"] = v
lay = next(l for l in p["externalLayouts"] if l["name"] == "UI_HUD")
ins = (lay["layoutData"] if "layoutData" in lay else lay)["instances"]
b = next(i for i in ins if i["name"] == "UI_BarraStamina"); b["x"], b["y"], b["width"] = 36, 698, 140
guardar(p, ruta)
