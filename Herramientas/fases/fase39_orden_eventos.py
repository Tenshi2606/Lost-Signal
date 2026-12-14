"""Fase 39: orden de eventos externos. Cada "Comentario + eventos sueltos" de primer nivel pasa a un Grupo con nombre del comentario.
Solo envuelve (mismo orden, mismos eventos, ninguno cambia de sitio): la ejecucion no cambia. No toca Escena_Mapa (Links) ni grupos existentes.
Uso: python3 fase39_orden_eventos.py Lost_Signal_Extraction.json"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
T = lambda e: e["type"].split("::")[-1]
def nombre(c, usados):
    n = re.split(r"[:.(\n]", c.strip(), maxsplit=1)[0].strip()[:48].strip() or "Seccion"
    k, base = n, 2
    while k in usados: k = f"{n} {base}"; base += 1
    usados.add(k); return k
def grupo(nom, evs): return {"colorB": 226, "colorG": 144, "colorR": 74, "creationTime": 0, "folded": True, "name": nom, "source": "", "type": "BuiltinCommonInstructions::Group", "events": evs, "parameters": []}
total = 0
for ex in p["externalEvents"]:
    if ex["name"] == "Escena_Mapa": continue
    usados = {e.get("name") for e in ex["events"] if T(e) == "Group"}; nuevo = []; i = 0; ev = ex["events"]
    while i < len(ev):
        e = ev[i]
        if T(e) == "Comment":
            j = i + 1
            while j < len(ev) and T(ev[j]) not in ("Comment", "Group", "Link"): j += 1
            if j > i + 1: nuevo.append(grupo(nombre(e["comment"], usados), ev[i:j])); total += 1; i = j; continue
        nuevo.append(e); i += 1
    ex["events"] = nuevo
guardar(p, ruta); print("fase 39: %d grupos nuevos" % total)
