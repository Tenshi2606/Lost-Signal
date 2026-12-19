"""Fase 69 (bloque C de la consolidacion): rodar gratis fuera de combate.
- lsMovimiento v2: coste(scene) = Config.Jugador.Rodar.Coste solo en expedicion con Expedicion.Combate.Activo = 1 (la deteccion de
  combate de siempre, lsCombate); fuera de combate y en el Santuario = Rodar.CosteFuera (0). Sin energia suficiente solo se bloquea si cuesta.
  El bloque B (peso) multiplicara este coste aqui, en un solo sitio.
Uso: python3 Herramientas/fases/fase69_rodar_combate.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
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
    assert len(cand) == 1, (marca, len(cand)); b = cand[0]; t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
RO = child(child(child(gvar(p, "DatosGame"), "Config"), "Jugador"), "Rodar"); assert child(RO, "CosteFuera") is None, "ya aplicada"
RO["children"].append(V("CosteFuera", 0))
parchea("// Movimiento (Sis_Jugador_Control",
  ("Rodar = Config.Jugador.Rodar {Velocidad (<= 600: a 20 FPS el paso es < 32 px), Duracion s, Coste (energia), Recuperacion s, Inmune 0/1}.",
   "Rodar = Config.Jugador.Rodar {Velocidad (<= 600: a 20 FPS el paso es < 32 px), Duracion s, Coste (energia en combate), CosteFuera (fuera de combate y Santuario; fase 69), Recuperacion s, Inmune 0/1}."),
  ("if (!game.lsMovimiento || game.lsMovimiento.version !== 1) {", "if (!game.lsMovimiento || game.lsMovimiento.version !== 2) {"),
  ("      version: 1,", "      version: 2,"),
  ("      activo: function (pv) {",
   "      // Energia que cuesta rodar ahora: en combate (Expedicion.Combate.Activo, lsCombate) Coste; si no, CosteFuera\n"
   "      coste: function (scene, c) { return scene.lsExpedicion && g().get(\"Expedicion\").getChild(\"Combate\").getChild(\"Activo\").getAsNumber() === 1 ? c.Coste : (c.CosteFuera || 0); },\n"
   "      activo: function (pv) {"),
  ("          const SP = pv.get(\"Sprint\").getChild(\"StaminaActual\");\n", "          const SP = pv.get(\"Sprint\").getChild(\"StaminaActual\"), coste = this.coste(scene, c);\n"),
  ("SP.getAsNumber() >= c.Coste) {", "SP.getAsNumber() >= coste) {"),
  ("            SP.setNumber(SP.getAsNumber() - c.Coste);", "            SP.setNumber(SP.getAsNumber() - coste);"))
guardar(p, ruta)
print("fase 69 aplicada")
