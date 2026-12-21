"""Fase 93 (J2 de Docs/18): interrupcion por dano y gracia.
- Config.Jugador.Acciones.Dano.Cancela = [Tratar, Recargar]: un golpe corta tambien la recarga.
- Un golpe que entra reinicia la espera de recuperacion de energia (temporizador RegenStamina, el mismo de correr y rodar); los ticks de estado no.
- Config.Jugador.Gracia (s, 0 = desactivada, por defecto 0): tras un golpe que entra, los golpes durante ese tiempo no entran ni avisan.
  La cuenta la marca el golpe que entra; uno ignorado no la alarga. Vive en runtimeScene.lsGracia (no es variable del jugador ni se guarda). Los ticks de estado no la miran.
Uso: python3 Herramientas/fases/fase93_j2_gracia.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
b = [b for x in p["externalEvents"] for b in todos(x["events"]) if "inlineCode" in b and "// Supervivencia en expedicion" in b["inlineCode"][0]]; assert len(b) == 1; b = b[0]
t = "\n".join(b["inlineCode"]); assert "lsGracia" not in t, "ya aplicada"
for v, n in [
 ("  const D = pv.get(\"Dano\"), DP = D.getChild(\"Pendiente\");\n",
  "  const D = pv.get(\"Dano\"), DP = D.getChild(\"Pendiente\");\n"
  "  // Gracia (fase 93, Config.Jugador.Gracia s; 0 = no): tras un golpe que entra, lo que llegue en ese tiempo se ignora (sin aviso). Solo la marca un golpe que entra: no se alarga.\n"
  "  if (runtimeScene.lsGracia > 0 && est.getChild(\"Pausa\").getAsNumber() !== 1) runtimeScene.lsGracia = Math.max(0, runtimeScene.lsGracia - runtimeScene.getTimeManager().getElapsedTime() / 1000);\n"
  "  if (DP.getAsNumber() > 0 && runtimeScene.lsGracia > 0) { DP.setNumber(0); D.getChild(\"Fuente\").setString(\"\"); }\n"),
 ("    if (cort.indexOf(\"Tratar\") >= 0) L.aviso(runtimeScene, tx(\"Interrumpido\"), 1.5);\n",
  "    if (cort.indexOf(\"Tratar\") >= 0) L.aviso(runtimeScene, tx(\"Interrumpido\"), 1.5);\n"
  "    if (typeof gdjs !== \"undefined\" && gdjs.evtTools.runtimeScene) gdjs.evtTools.runtimeScene.resetTimer(runtimeScene, \"RegenStamina\"); // un golpe reinicia la espera de energia (como correr y rodar)\n"
  "    const gr = DG.getChild(\"Config\").getChild(\"Jugador\").getChild(\"Gracia\").getAsNumber(); if (gr > 0) runtimeScene.lsGracia = gr;\n"),
 ("//    El dano estructural baja la maxima", "//    Un golpe que entra corta lo de Config.Jugador.Acciones.Dano.Cancela, reinicia RegenStamina y abre Config.Jugador.Gracia s sin dano (fase 93).\n//    El dano estructural baja la maxima"),
]:
    assert t.count(v) == 1, v[:60]; t = t.replace(v, n)
b["inlineCode"] = t.split("\n")
J = child(child(gvar(p, "DatosGame"), "Config"), "Jugador")
dano = child(child(J, "Acciones"), "Dano"); setchild(dano, "Cancela", ["Tratar", "Recargar"])
setchild(J, "Gracia", 0)
guardar_validado(p, ruta); print("fase 93 aplicada")
