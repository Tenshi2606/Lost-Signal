"""Fase 101: muros de mapa con tiles de 32 completos. Media pared (17) -> ladrillo entero (42), cristal fino (15, 40) -> cristal entero (89),
y fuera los recortes de papel sueltos (0, 1) de Decoraciones. Las casillas solidas son las mismas: solo cambia el dibujo.
Rellena tambien los huecos sueltos del suelo de las salas.
Los muebles (8, 57, 58, 59) se quedan: son objetos, no paredes. Uso: python3 -I Herramientas/fases/fase101_tiles_completos.py Lost_Signal_Extraction.json"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); FLAGS = 0xE0000000
CAMBIOS = {"Colisiones": {17: 42, 15: 89, 40: 89}, "Decoraciones": {0: -1, 1: -1}}
for m in [l for l in p["layouts"] if l["name"].startswith("Mapa_")]:
    n = 0
    for i in m["instances"]:
        if i["name"] not in CAMBIOS: continue
        s = next(s for s in i["stringProperties"] if s["name"] == "tilemap"); t = json.loads(s["value"]); mapa = CAMBIOS[i["name"]]; antes = n
        for fila in t["layers"][0]["tiles"]:
            for c, v in enumerate(fila):
                if v == -1 or (v & ~FLAGS) not in mapa: continue
                nuevo = mapa[v & ~FLAGS]; fila[c] = -1 if nuevo == -1 else nuevo | (v & FLAGS); n += 1
        if n != antes: s["value"] = json.dumps(t, separators=(",", ":"))
    # Huecos sueltos en el suelo de las salas (donde estaban los recortes): se rellenan con la baldosa gris (5).
    colis = json.loads(next(s["value"] for i in m["instances"] if i["name"] == "Colisiones" for s in i["stringProperties"] if s["name"] == "tilemap"))["layers"][0]["tiles"]
    for i in [i for i in m["instances"] if i["name"] == "Decoraciones"]:
        s = next(s for s in i["stringProperties"] if s["name"] == "tilemap"); t = json.loads(s["value"]); T = t["layers"][0]["tiles"]; huecos = 0
        for _ in range(3):
            nuevas = [(r, c) for r in range(1, len(T) - 1) for c in range(1, len(T[r]) - 1) if T[r][c] == -1 and colis[r][c] == -1 and
                      sum(T[a][b] != -1 and T[a][b] & ~FLAGS in (5, 54) or colis[a][b] != -1 for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))) >= 3 and
                      any(T[a][b] != -1 and T[a][b] & ~FLAGS == 5 for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)))]
            for r, c in nuevas: T[r][c] = 5
            huecos += len(nuevas)
        if huecos: s["value"] = json.dumps(t, separators=(",", ":"))
        print(m["name"], "huecos de suelo rellenados:", huecos)
    o = next(o for o in m["objects"] + p["objects"] if o["name"] == "Colisiones")
    hit = [int(x) for x in o["content"]["tilesWithHitBox"].split(",")]
    if 89 not in hit: o["content"]["tilesWithHitBox"] = ",".join(map(str, sorted(hit + [89])))
    print(m["name"], "casillas cambiadas:", n)
guardar(p, ruta)
