"""Fase 55: Santuario (Base_Hub) reorganizado segun el boceto del usuario (ADR-021: el usuario pidio rehacerlo). Generador: Herramientas/santuario.py.
Reemplaza los cuatro tilemaps de Base_Hub (48x48) y recoloca jugador, tele de mapas, vendedores, mesas y cajas; no crea ni borra objetos.
Uso: python3 Herramientas/fases/fase55_santuario.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, json, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
spec = importlib.util.spec_from_file_location("santuario", os.path.join(os.path.dirname(__file__), "..", "santuario.py")); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
S.comprobar(); T = S.T
hub = escena(p, "Base_Hub"); inst = hub["instances"]
assert json.loads(next(s for s in next(i for i in inst if i["name"] == "Suelos")["stringProperties"] if s["name"] == "tilemap")["value"])["dimX"] == 40, "ya aplicada"
def cap(n, g):
    i = next(i for i in inst if i["name"] == n)
    next(s for s in i["stringProperties"] if s["name"] == "tilemap")["value"] = S.tilemap_json(g)
cap("Suelos", S.suelo); cap("Decoraciones", S.deco); cap("Colisiones", S.col); cap("Traspasables", [[-1] * S.W for _ in range(S.H)])
def uno(n, pred=lambda i: True):
    r = [i for i in inst if i["name"] == n and pred(i)]; assert len(r) == 1, (n, len(r)); return r[0]
vid = lambda i: next((v["value"] for v in i["initialVariables"] if v["name"] == "Id"), None)
jx, jy = S.JUGADOR[0] * T, S.JUGADOR[1] * T
uno("Player").update(x=jx, y=jy); uno("PlayerCentro").update(x=jx, y=jy - 6); uno("Polvo_Caminar").update(x=jx + 5, y=jy + 44)
uno("TV_MapaSelector").update(x=S.TV[0] * T, y=S.TV[1] * T)
for n, c, r in S.VENDEDORES: uno("Vendedor", lambda i: vid(i) == n).update(x=c * T, y=r * T)
for n, c, r in S.MESAS: uno("MesaTrabajo", lambda i: vid(i) == n).update(x=c * T, y=r * T)
for n, c, r in S.CAJAS: uno("Contenedor", lambda i: vid(i) == n).update(x=c * T + 4, y=r * T + 4)
for o in hub["objects"] + p["objects"]:
    if o["name"] == "Colisiones" and "content" in o:
        o["content"]["tilesWithHitBox"] = ",".join(str(t) for t in sorted(set(int(x) for x in o["content"]["tilesWithHitBox"].split(",") if x) | set(S.TILE_HIT_COL)))
guardar_validado(p, ruta)
