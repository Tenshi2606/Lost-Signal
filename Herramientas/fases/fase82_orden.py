"""Fase 82: orden y limpieza (sin cambiar comportamiento).
- Todo evento de primer nivel dentro de un grupo con nombre (regla fase 39): Base_Hub [TEXTOS] y Escena_Mapa diagnostico quedaban sueltos.
- Se borra un evento vacio de Escena_Mapa (sin acciones ni subeventos).
- Bug: EnemySpawner Patio_B de Mapa_Gasolinera estaba encima de una pared (val/mapa.py): se mueve a la casilla libre mas cercana. Hay que repetir indice_mapas.py.
- Carpetas de objetos: Santuario, Extraccion e Inventario pasan dentro de Assets (una sola raiz).
Uso: python3 Herramientas/fases/fase82_orden.py Lost_Signal_Extraction.json   (cerrar GDevelop antes; despues, python3 Herramientas/indice_mapas.py ...)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
grupo = lambda n, evs: {"type": "BuiltinCommonInstructions::Group", "name": n, "source": "", "folded": True, "colorR": 74, "colorG": 176, "colorB": 228, "creationTime": 0, "parameters": [], "events": evs}
# Base_Hub
hub = escena(p, "Base_Hub"); ev = hub["events"]
i = next(k for k, e in enumerate(ev) if e.get("comment", "").strip().startswith("[TEXTOS]")); assert ev[i + 1]["type"].endswith("Standard")
ev[i:i + 2] = [grupo("Textos estaticos del Hub", ev[i:i + 2])]
# Escena_Mapa
em = next(e for e in p["externalEvents"] if e["name"] == "Escena_Mapa"); ev = em["events"]
vacio = [k for k, e in enumerate(ev) if e["type"].endswith("Standard") and not e.get("actions") and not e.get("events")]; assert len(vacio) == 1; del ev[vacio[0]]
i = next(k for k, e in enumerate(ev) if e.get("comment", "").strip().startswith("Diagnostico del mapa")); assert "inlineCode" in ev[i + 1]
ev[i:i + 2] = [grupo("Diagnostico del mapa", ev[i:i + 2])]
# spawner sobre pared
m = escena(p, "Mapa_Gasolinera")
def tm(n):
    i = next(i for i in m["instances"] if i["name"] == n)
    return i["x"], i["y"], json.loads(next(s for s in i["stringProperties"] if s["name"] == "tilemap")["value"])
cx, cy, col = tm("Colisiones"); sx, sy, su = tm("Suelos"); ts = col["tileWidth"]; rows = col["layers"][0]["tiles"]
def libre(x, y):
    c, r = int((x - cx) // ts), int((y - cy) // ts)
    return sx <= x < sx + su["dimX"] * ts and sy <= y < sy + su["dimY"] * ts and 0 <= r < len(rows) and 0 <= c < len(rows[r]) and rows[r][c] == -1
sp = next(i for i in m["instances"] if i["name"] == "EnemySpawner" and i["x"] == 1585 and i["y"] == 882)
c0, r0 = int((sp["x"] + 16 - cx) // ts), int((sp["y"] + 16 - cy) // ts); best = None
for d in range(1, 6):
    cand = [(c, r) for c in range(c0 - d, c0 + d + 1) for r in range(r0 - d, r0 + d + 1) if max(abs(c - c0), abs(r - r0)) == d and libre(cx + c * ts + ts / 2, cy + r * ts + ts / 2)]
    if cand: best = min(cand, key=lambda t: (t[0] - c0) ** 2 + (t[1] - r0) ** 2); break
assert best, "sin casilla libre cerca"
sp["x"], sp["y"] = cx + best[0] * ts + ts / 2 - 16, cy + best[1] * ts + ts / 2 - 16; print("spawner Patio_B ->", sp["x"], sp["y"])
# carpetas de objetos
raiz = p["objectsFolderStructure"]["children"]; ass = next(c for c in raiz if c.get("folderName") == "Assets")
for n in ("Santuario", "Extraccion", "Inventario"):
    f = next(c for c in raiz if c.get("folderName") == n); raiz.remove(f); ass["children"].append(f)
guardar_validado(p, ruta); print("fase 82 aplicada")
