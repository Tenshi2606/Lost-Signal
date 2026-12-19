"""Fase 59 (B4): movilidad (andar, correr, sigilo, rodar).
- Correr fuera de combate no gasta energia (Config.Combate.CosteCorrerFuera = 0); en combate sigue gastando CosteCorrerCombate.
  Correr sin gasto ya no para la recuperacion: el temporizador RegenStamina solo se reinicia si el sprint gasta (StaminaDrenaje > 0),
  y la recuperacion corre si no se esta gastando (Activo x Drenaje = 0).
- Sigilo (C) alterna: Sis_Input da un pulso (KeyFromTextJustPressed) y Sis_Jugador cambia Movimiento.Sigilo. Correr lo quita; no se entra
  corriendo. Boton tactil Sigilo (pulso).
- Rodar mas corto y sin encadenar: 470 px/s x 0,18 s = ~85 px (antes 105), Recuperacion 0,8 s, Coste 30; rodar reinicia la espera de
  recuperacion de energia (RegenStamina), asi que con energia llena salen 3 seguidos. Sin invulnerabilidad. Todo en Config.Jugador.Rodar.
Uso: python3 Herramientas/fases/fase59_movilidad.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def find(evs, pred):
    for e in evs:
        if pred(e): return e
        r = find(e.get("events", []), pred)
        if r: return r
cond = lambda t, *ps: {"type": {"value": t}, "parameters": list(ps)}
act = cond
std = lambda cs, acs, evs=None: {"type": "BuiltinCommonInstructions::Standard", "conditions": cs, "actions": acs, **({"events": evs} if evs else {})}
DG = gvar(p, "DatosGame"); CF = child(DG, "Config")
CB = child(CF, "Combate"); assert child(CB, "CosteCorrerFuera")["value"] == 20, "ya aplicada"
setchild(CB, "CosteCorrerFuera", 0)
RO = child(child(CF, "Jugador"), "Rodar")
for k, v in {"Velocidad": 470, "Duracion": 0.18, "Coste": 30, "Recuperacion": 0.8}.items(): setchild(RO, k, v)
BT = child(child(CF, "Tactil"), "Botones")
b = copy.deepcopy(child(BT, "Rodar")); nuevos_uuid(b); b["name"] = "Sigilo"
for k, v in {"Accion": "Sigilo", "Texto": "SIGILO", "X": 790, "Y": 640, "R": 34}.items(): setchild(b, k, v)
BT["children"].append(b)
# Sis_Input: C da un pulso
SI = next(e for e in p["externalEvents"] if e["name"] == "Sis_Input")
e = find(SI["events"], lambda e: any("ConfigGame.Input.Sigilo" in str(c["parameters"]) for c in e.get("conditions", [])))
assert e["conditions"][0]["type"]["value"] == "KeyFromTextPressed"; e["conditions"][0]["type"]["value"] = "KeyFromTextJustPressed"
# Sis_Jugador: sprint y sigilo
SJ = next(e for e in p["externalEvents"] if e["name"] == "Sis_Jugador")
g = find(SJ["events"], lambda e: e.get("name") == "Sprint del Jugador")
act_sprint = g["events"][1]; rt = act_sprint["actions"].pop()
assert rt["type"]["value"] == "ResetTimer"
act_sprint["events"] = [std([cond("NumberObjectVariable", "Player", "Sprint.StaminaDrenaje", ">", "0")], [rt])]  # correr sin gasto no para la recuperacion
reg = find(g["events"], lambda e: any("RegenStamina" in str(c["parameters"]) for c in e.get("conditions", [])))
c0 = reg["conditions"][0]; assert c0["parameters"][1] == "Sprint.Activo"
reg["conditions"][0] = cond("BuiltinCommonInstructions::CompareNumbers", "Player.Variable(Sprint.Activo) * Player.Variable(Sprint.StaminaDrenaje)", "=", "0")
i = next(n for n, e in enumerate(g["events"]) if e.get("comment", "").startswith("Paso lento"))
g["events"][i]["comment"] = "Sigilo (C alterna, Input.Sigilo = pulso): mas despacio (Movimiento.MultiplicadorSigilo) y menos ruido (Config.Ruido.Sigilo, ruido.js). Correr lo quita. Rodar reinicia la espera de recuperacion de energia (no se encadena gratis)."
viejos = g["events"][i + 1:i + 4]
assert [e["conditions"][0]["parameters"][:2] for e in viejos] == [["Input.Sigilo", "="], ["Input.Sigilo", "="], ["Player", "Sprint.Activo"]], viejos
setv = lambda var, val: act("SetNumberObjectVariable", "Player", var, "=", val)
g["events"][i + 1:i + 3] = [
  std([cond("NumberVariable", "Input.Sigilo", "=", "1"), cond("NumberObjectVariable", "Player", "Sprint.Activo", "=", "0"), cond("NumberObjectVariable", "Player", "Estado.Actual", "=", "0")],
      [setv("Movimiento.Sigilo", "1 - Player.Variable(Movimiento.Sigilo)"), setv("Movimiento.MultiplicadorVelocidad", "1")]),
  std([cond("NumberObjectVariable", "Player", "Movimiento.Sigilo", "=", "1"), cond("NumberObjectVariable", "Player", "Sprint.Activo", "=", "0")],
      [setv("Movimiento.MultiplicadorVelocidad", "Player.Variable(Movimiento.MultiplicadorSigilo)")])]
g["events"].append(std([cond("NumberObjectVariable", "Player", "Rodar.Activo", "=", "1")], [copy.deepcopy(rt)]))
for ex in p["externalEvents"]:  # cabecera de lsMovimiento
    blk = find(ex["events"], lambda e: "inlineCode" in e and any("Agacharse = sigilo (C): sin cambios." in l for l in e["inlineCode"]))
    if blk: blk["inlineCode"] = [l.replace("Agacharse = sigilo (C): sin cambios.", "Sigilo: C alterna (Sis_Jugador). Rodar reinicia la espera de recuperacion de energia (evento en Sprint del Jugador).") for l in blk["inlineCode"]]
guardar_validado(p, ruta)
