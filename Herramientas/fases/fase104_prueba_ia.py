"""Fase 104: escena Prueba_IA nueva (Herramientas/prueba_ia.py): 16 cuartos, uno por enemigo o situacion, mas las 15 salas del laboratorio de navegacion.
Uso: python3 -I Herramientas/fases/fase104_prueba_ia.py Lost_Signal_Extraction.json   (cerrar GDevelop antes; pierde los retoques a mano de esa escena)"""
import sys, os, subprocess, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(AQUI, ".."); sys.path.insert(0, H)
from gd import *
ruta = sys.argv[1]; GEN = os.path.join(H, "prueba_ia.py")
def corre(guion, *a): subprocess.run([sys.executable, "-I", os.path.join(H, guion), *a], check=True)
corre("nuevo_mapa.py", ruta, ruta, GEN, "Mapa_Gasolinera", "--rehacer")
spec = importlib.util.spec_from_file_location("gen", GEN); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
p = cargar(ruta); sc = escena(p, "Prueba_IA")
datos = {"Laboratorio": M.LABORATORIO, "Carteles": M.CARTELES, "Kit": {"Equipo": M.KIT["Equipo"], "Mochila": [{"ItemId": i, "Cantidad": n} for i, n in M.KIT["Mochila"]]}}
sc["variables"] = [v for v in sc["variables"] if v["name"] not in datos] + [V(k, v) for k, v in datos.items()]
lab = next(e for e in sc["events"] if e.get("name") == "Laboratorio de navegacion"); js = next(e for e in lab["events"] if "inlineCode" in e)
js["inlineCode"] = open(os.path.join(AQUI, "fase99_lab.js"), encoding="utf-8").read().rstrip("\n").split("\n")
guardar(p, ruta); corre("indice_mapas.py", ruta)
print("fase 104: Prueba_IA con %d cuartos y %d salas" % (len(M.ARENAS), len(M.SALAS)))
