"""Fase 79 (bloque G): los controles de Opciones ya no parpadean con los valores del editor.
Causa: el fundido de entrada de SonidoButtons/VideoButtons empieza en Click.Destino, pero los valores reales (sliders, toggles, textos) solo se ponian cuando
MenuMostrado cambiaba, 0,3 s despues (Wait). Esos 0,3 s se veian los valores del editor.
Arreglo: un evento por panel, en el mismo fotograma de Click.Destino (Once), copia de ConfigGame a sliders/toggles/textos. Los eventos antiguos se dejan (inofensivos).
Uso: python3 Herramientas/fases/fase79_menus_sync.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
ex = next(e for e in p["externalEvents"] if e["name"] == "Sis_Config_AudioVideo")
grupo = lambda n: next(g for g in ex["events"] if g.get("name") == n)
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
def con_cond(g, tipo, obj, invertida=False):
    r = [e for e in todos(g["events"]) if any(c["type"]["value"].endswith(tipo) and c["parameters"][0] == obj and bool(c["type"].get("inverted")) == invertida for c in e.get("conditions", []))]
    assert len(r) == 1, (tipo, obj, len(r)); return r[0]
c = lambda t, *a: {"type": {"value": t}, "parameters": list(a)}
std = lambda conds, acts, sub=None: {"type": "BuiltinCommonInstructions::Standard", "conditions": conds, "actions": acts, **({"events": sub} if sub else {})}
com = lambda t: {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0}, "comment": t}
destino = lambda d: c("StringVariable", "Menus.Estado.Click.Destino", "=", f"\"{d}\"")
def inserta(g, antes, evs):
    i = next(k for k, e in enumerate(g["events"]) if e.get("comment", "").startswith(antes))
    g["events"][i:i] = evs
# Audio: sliders y textos
ga = grupo("Sistema Audio")
init = next(e for e in ga["events"] if any(a["type"]["value"].endswith("SetValue") and a["parameters"][0] == "Slider_Master" for a in e.get("actions", [])) and e.get("conditions"))
frame_ev = next(e for e in ga["events"] if any(a["parameters"][0] == "Texto_Master" for a in e.get("actions", [])))
txt = [a for a in frame_ev["actions"] if a["parameters"][0] in ("Texto_Master", "Texto_Musica", "Texto_SFX")]
inserta(ga, "Inicializar sliders", [com("Fase 79: al pedir el panel (mismo fotograma que el fundido) se copian los volumenes a sliders y textos; antes salian los valores del editor 0,3 s."),
  std([destino("SonidoOpciones"), c("BuiltinCommonInstructions::Once")], copy.deepcopy(init["actions"]) + copy.deepcopy(txt))])
# Video y Controles: toggles y textos
for nombre, tog, var, si, no in (("Sistema Video", "Toggle_Fullscreen", "ConfigGame.Video.PantallaCompleta", None, None), ("Sistema Controles", "Toggle_Tactil", "ConfigGame.Input.Tactil", None, None)):
    g = grupo(nombre)
    on = con_cond(g, "IsChecked", tog); off = con_cond(g, "IsChecked", tog, True)
    tOn = [a for a in on["actions"] if a["type"]["value"].endswith("SetValue")]; tOff = [a for a in off["actions"] if a["type"]["value"].endswith("SetValue")]
    setOn = [a for e in todos(g["events"]) for a in e.get("actions", []) if a["type"]["value"].endswith("SetChecked") and a["parameters"][0] == tog and a["parameters"][1] == ""]
    setOff = [a for e in todos(g["events"]) for a in e.get("actions", []) if a["type"]["value"].endswith("SetChecked") and a["parameters"][0] == tog and a["parameters"][1] == "no"]
    assert len(tOn) == len(tOff) == 1 and len(setOn) == len(setOff) == 1, nombre
    inserta(g, "Inicializar Toggle", [com("Fase 79: al pedir el panel se copia la opcion al interruptor y a su texto (antes: 0,3 s con el valor del editor)."),
      std([destino("GeneralOpciones"), c("BuiltinCommonInstructions::Once")], [], [
        std([c("NumberVariable", var, "=", "1")], copy.deepcopy(setOn) + copy.deepcopy(tOn)),
        std([c("NumberVariable", var, "=", "0")], copy.deepcopy(setOff) + copy.deepcopy(tOff))])])
guardar_validado(p, ruta); print("fase 79 aplicada")
