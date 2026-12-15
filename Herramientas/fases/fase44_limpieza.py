"""Fase 44: limpieza (peticion del usuario: variables, eventos e imagenes sin uso).
- Recursos que nada nombra fuera de la lista de recursos -> fuera del proyecto.
- Archivos de recursos versionados (png/aac/wav/ttf) que ningun recurso usa -> git rm (siguen en el historial de git).
- Objeto global PausaTitulo (sin instancias ni referencias), Temporal.Iter, variable de escena Base_Hub.Mundo.
Uso (desde la raiz): python3 Herramientas/fases/fase44_limpieza.py Lost_Signal_Extraction.json"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
res = p["resources"]["resources"]
resto = json.dumps({k: v for k, v in p.items() if k != "resources"}, ensure_ascii=False)
usados = [r for r in res if r["name"] in resto]
quitados = [r["name"] for r in res if r not in usados]
p["resources"]["resources"] = usados
def sin(n, nombre):
    if "children" in n:
        n["children"] = [c for c in n["children"] if c.get("objectName") != nombre]
        for c in n["children"]: sin(c, nombre)
assert "PausaTitulo" not in resto.replace('"name": "PausaTitulo"', "").replace('"objectName": "PausaTitulo"', "")
p["objects"] = [o for o in p["objects"] if o["name"] != "PausaTitulo"]; sin(p["objectsFolderStructure"], "PausaTitulo")
t = gvar(p, "Temporal"); t["children"] = [c for c in t["children"] if c["name"] != "Iter"]
h = escena(p, "Base_Hub"); h["variables"] = [v for v in h["variables"] if v["name"] != "Mundo"]
guardar(p, ruta)
ficheros = {r["file"] for r in usados}
git = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files"], capture_output=True, text=True).stdout.splitlines()
borrar = [f for f in git if f.lower().endswith((".png", ".aac", ".wav", ".mp3", ".ogg", ".ttf", ".otf")) and not f.startswith(("Herramientas/", "Docs/")) and f not in ficheros]
for i in range(0, len(borrar), 50): subprocess.run(["git", "rm", "-q", "--"] + borrar[i:i + 50], check=True)
print("recursos quitados:", len(quitados), "archivos borrados:", len(borrar))
