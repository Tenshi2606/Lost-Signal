"""Fase 78 (bloque I): el Santuario recuerda tu ultima posicion.
- Perfil.Posicion.Guardada (0/1): lo pone a 1 Base_Hub al moverte; salir a una expedicion lo pone a 0 (al volver, punto de aparicion normal).
  Sin Guardada (partida vieja, perfil nuevo) no se aplica nada: el 400,400 por defecto podia caer dentro de un muro.
- Base_Hub, grupo «Posicion del Santuario»: al empezar (tras la carga) coloca al Player en Perfil.Posicion; si choca con Colisiones o Solidos vuelve a 832,1152.
  Parado y con la posicion cambiada, guarda como mucho cada 10 s (Guardado.PedirPosicion; temporizador de escena PosGuardado).
Uso: python3 Herramientas/fases/fase78_posicion.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, *pares):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
PF = gvar(p, "Perfil"); pos = child(PF, "Posicion"); assert child(pos, "Guardada") is None, "ya aplicada"
pos["children"].append(V("Guardada", 0))
hub = escena(p, "Base_Hub"); gv = next(v for v in hub["variables"] if v["name"] == "Guardado"); gv["children"].append(V("PosSucia", 0))
c = lambda t, *a: {"type": {"value": t}, "parameters": list(a)}
# la copia de posicion al moverte marca el perfil como "con posicion" y pendiente de guardar
cont = next(g for g in hub["events"] if g.get("name") == "Sistemas Continuos")
mov = next(e for e in cont["events"] if any(a["type"]["value"] == "SetNumberVariable" and a["parameters"][0] == "Perfil.Posicion.X" for a in e.get("actions", [])))
mov["actions"] += [c("SetNumberVariable", "Perfil.Posicion.Guardada", "=", "1"), c("SetNumberVariable", "Guardado.PosSucia", "=", "1")]
ev = lambda conds, acts, sub=None: {"type": "BuiltinCommonInstructions::Standard", "conditions": conds, "actions": acts, **({"events": sub} if sub else {})}
vuelta = lambda obj: ev([c("CollisionNP", "Player", obj, "", "", "")], [c("SetX", "Player", "=", "832"), c("SetY", "Player", "=", "1152")])
grupo = {"type": "BuiltinCommonInstructions::Group", "name": "Posicion del Santuario", "source": "", "folded": True, "colorR": 74, "colorG": 176, "colorB": 228, "creationTime": 0, "parameters": [], "events": [
  {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0},
   "comment": "Fase 78: tras la carga (evento anterior) coloca al Player en la ultima posicion guardada; si cae en un muro, vuelve al punto de aparicion. Guarda parado, como mucho cada 10 s."},
  ev([c("SceneJustBegins", ""), c("BuiltinCommonInstructions::Once"), c("NumberVariable", "Perfil.Posicion.Guardada", "=", "1")],
     [c("SetX", "Player", "=", "Perfil.Posicion.X"), c("SetY", "Player", "=", "Perfil.Posicion.Y")], [vuelta("Colisiones"), vuelta("Solidos")]),
  ev([c("NumberObjectVariable", "Player", "Movimiento.EstaMoviendose", "=", "0"), c("NumberVariable", "Guardado.PosSucia", "=", "1"), c("CompareTimer", "", "\"PosGuardado\"", ">=", "10")],
     [c("SetNumberVariable", "Guardado.PedirPosicion", "=", "1"), c("SetNumberVariable", "Guardado.PosSucia", "=", "0"), c("ResetTimer", "", "\"PosGuardado\"")])]}
i = next(k for k, e in enumerate(hub["events"]) if e.get("name") == "Cargar Datos Partida (modulo)")
hub["events"].insert(i + 1, grupo)
parchea("kitBasico: function (equipoVar, mochilaVar, alijoVar) {",
  ("if (game.lsInv && game.lsInv.version === 22) return;", "if (game.lsInv && game.lsInv.version === 23) return;"), ("    version: 22,", "    version: 23,"),
  ("Posicion: { X: 400, Y: 400 }", "Posicion: { X: 400, Y: 400, Guardada: 0 }"))
parchea("perfil.getChild(\"Posicion\").getChild(\"X\").setNumber(num(c.Posicion.X, 400));",
  ("      perfil.getChild(\"Posicion\").getChild(\"Y\").setNumber(num(c.Posicion.Y, 400));\n",
   "      perfil.getChild(\"Posicion\").getChild(\"Y\").setNumber(num(c.Posicion.Y, 400));\n      perfil.getChild(\"Posicion\").getChild(\"Guardada\").setNumber(num(c.Posicion.Guardada, 0)); // partidas viejas: sin posicion\n"))
parchea("perfil.getChild(\"ExpedicionEnCurso\").setString(E.getChild(\"Id\").getAsString());",
  ("      perfil.getChild(\"ExpedicionEnCurso\").setString(E.getChild(\"Id\").getAsString());\n",
   "      perfil.getChild(\"ExpedicionEnCurso\").setString(E.getChild(\"Id\").getAsString());\n      perfil.getChild(\"Posicion\").getChild(\"Guardada\").setNumber(0); // al volver, punto de aparicion normal\n"))
guardar_validado(p, ruta); print("fase 78 aplicada")
