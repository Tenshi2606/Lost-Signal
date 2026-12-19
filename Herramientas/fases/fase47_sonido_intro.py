"""Fase 47: sonido del logo de la intro (sfx_intro_solarin.wav, ya en la raiz del repo desde el commit 'fix', sin recurso ni evento).
Anade el recurso de audio y un PlaySound (volumen = ConfigGame.Audio.VolumenSFX) donde arranca el logo (Estado 10, solo la primera vez por sesion).
Limite: PlaySound no se puede cortar; si se salta la intro con una tecla, el sonido (3,9 s) termina solo. Uso: python3 Herramientas/fases/fase47_sonido_intro.py Lost_Signal_Extraction.json"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); NOM = "sfx_intro_solarin.wav"
assert os.path.exists(os.path.join(os.path.dirname(os.path.abspath(ruta)), NOM)), "falta " + NOM
assert not any(r["name"] == NOM for r in p["resources"]["resources"]), "ya aplicada"
# recurso: copia la forma de otro audio sin origen de tienda
plantilla = next(r for r in p["resources"]["resources"] if r["kind"] == "audio")
r = {k: v for k, v in plantilla.items() if k != "origin"}; r.update({"file": NOM, "name": NOM, "userAdded": True})
p["resources"]["resources"].append(r)
# accion: copia la forma de la PlaySound que ya usa el CRT (puerta), con el recurso nuevo
ex = next(x for x in p["externalEvents"] if x["name"] == "Sis_Menu_Principal")
grupo = next(g for g in ex["events"] if g.get("name") == "Intro Menu Principal")
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
ev = next(e for e in todos(grupo["events"]) if any(a["parameters"][:3] == ["Menus.Estado.Intro.Estado", "=", "10"] for a in e.get("actions", [])))
puerta = next(a for e in todos(grupo["events"]) for a in e.get("actions", []) if a["type"]["value"] == "PlaySound")
a = copy.deepcopy(puerta); a["parameters"][1] = NOM; ev["actions"].append(a)
guardar_validado(p, ruta)
open(ruta, "a").write("\n")
print("fase 47 aplicada")
