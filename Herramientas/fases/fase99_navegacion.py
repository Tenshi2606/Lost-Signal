"""Fase 99: navegacion de enemigos segun su tamano real (ADR-039, Docs/21).
- lsNav (fase99_lsnav.js): obstaculos, rutas, movimiento y separacion, delante de lsIA v2 (fase99_lsia.js), que se queda con percepcion y comportamiento.
- Config.IA.FrenoCola; escena Prueba_IA rehecha con las 15 salas del laboratorio (Herramientas/prueba_ia.py) y su registro (fase99_lab.js).
Uso: python3 -I Herramientas/fases/fase99_navegacion.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy, subprocess, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(AQUI, ".."); sys.path.insert(0, H)
from gd import *
ruta = sys.argv[1]
def corre(guion, *a): subprocess.run([sys.executable, "-I", os.path.join(H, guion), *a], check=True)
def lee(n): return open(os.path.join(AQUI, n), encoding="utf-8").read().rstrip("\n").split("\n")
def buscar(evs, cabecera):
    for i, e in enumerate(evs):
        if (e.get("inlineCode") or [""])[0].startswith(cabecera): return evs, i
        r = buscar(e.get("events", []), cabecera)
        if r: return r
GEN = os.path.join(H, "prueba_ia.py")
corre("nuevo_mapa.py", ruta, ruta, GEN, "Mapa_Gasolinera", "--rehacer")
p = cargar(ruta); evs = next(x for x in p["externalEvents"] if x["name"] == "Sis_Enemigos")["events"]
lista, i = buscar(evs, "// IA de enemigos"); lista[i]["inlineCode"] = lee("fase99_lsia.js")
nav = copy.deepcopy(lista[i]); nav["inlineCode"] = lee("fase99_lsnav.js")
if not buscar(evs, "// Navegacion de enemigos"): lista.insert(i, nav)
else: l2, j = buscar(evs, "// Navegacion de enemigos"); l2[j] = nav
setchild(child(child(gvar(p, "DatosGame"), "Config"), "IA"), "FrenoCola", 0.35)
spec = importlib.util.spec_from_file_location("gen", GEN); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
sc = escena(p, "Prueba_IA")
sc["variables"] = [v for v in sc["variables"] if v["name"] != "Laboratorio"] + [V("Laboratorio", M.LABORATORIO)]
lab = copy.deepcopy(nav); lab["inlineCode"] = lee("fase99_lab.js")
sc["events"] = [e for e in sc["events"] if e.get("name") != "Laboratorio de navegacion"] + [{"colorB": 228, "colorG": 176, "colorR": 74, "creationTime": 0, "name": "Laboratorio de navegacion", "source": "", "type": "BuiltinCommonInstructions::Group", "events": [lab], "parameters": []}]
guardar(p, ruta)
corre("indice_mapas.py", ruta)
print("fase 99: lsNav, lsIA v2 y laboratorio de Prueba_IA")
