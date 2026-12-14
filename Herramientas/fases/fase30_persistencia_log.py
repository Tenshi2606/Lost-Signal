"""Fase 30: instrumentacion de persistencia de enemigos (ConfigGame.Debug.Mapa = 1 -> consola "[Persist] ...")
y volcar() registra tambien los que mueren en el mismo fotograma que se cruza el portal. Uso: python3 fase30_persistencia_log.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, viejo, nuevo):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"]); assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")
MAPA = "// Estado de cada mapa durante la expedicion"
parchea(MAPA, "game.lsMapa.version !== 3", "game.lsMapa.version !== 4")
parchea(MAPA, "      version: 3,\n", '''      version: 4,
      // Instrumentacion temporal: ConfigGame.Debug.Mapa = 1 -> "[Persist] <mapa> ..." en consola
      log: function () { if (g.get("ConfigGame").getChild("Debug").getChild("Mapa").getAsNumber() === 1) console.log.apply(console, ["[Persist] " + g.get("Expedicion").getChild("MapaActual").getAsString()].concat([].slice.call(arguments))); },
''')
parchea(MAPA, "        o.getVariables().get(\"IdMapa\").setString(id);\n        t.push(e);",
 "        o.getVariables().get(\"IdMapa\").setString(id);\n        game.lsMapa.log(\"seguir\", id, e.n, e.vida !== undefined ? \"restaurado X=\" + Math.round(o.getX()) + \" Y=\" + Math.round(o.getY()) + \" vida=\" + e.vida : \"nuevo\");\n        t.push(e);")
parchea(MAPA, "          if (scene.getObjects(e.n).indexOf(e.o) < 0 || e.o.getVariables().get(\"Estado\").getChild(\"Muriendo\").getAsNumber() === 1) return;\n          vivos[e.id]",
 "          if (scene.getObjects(e.n).indexOf(e.o) < 0 || e.o.getVariables().get(\"Estado\").getChild(\"Muriendo\").getAsNumber() === 1) { M.getChild(\"Muertos\").getChild(e.id).setNumber(1); return; } // murio en este mismo fotograma\n          vivos[e.id]")
parchea(MAPA, "        M.getChild(\"Vivos\").fromJSObject(vivos);\n", "        M.getChild(\"Vivos\").fromJSObject(vivos);\n        game.lsMapa.log(\"volcar: vivos=\" + JSON.stringify(Object.keys(vivos)) + \" muertos=\" + JSON.stringify(Object.keys(M.getChild(\"Muertos\").toJSObject() || {})));\n")
parchea(MAPA, "        if (muertos.hasChild(id)) o.deleteFromScene(); else LM.seguir(runtimeScene, o, id);",
 "        if (muertos.hasChild(id)) { LM.log(\"omitido (en Muertos)\", id, n); o.deleteFromScene(); } else LM.seguir(runtimeScene, o, id);")
parchea(MAPA, "      if (!v.Tipo || muertos.hasChild(id) || (runtimeScene.lsSeguidos || []).some(function (s) { return s.id === id; })) return;\n      const o = runtimeScene.createObject(v.Tipo);\n      if (!o) return;",
 "      if (!v.Tipo || muertos.hasChild(id) || (runtimeScene.lsSeguidos || []).some(function (s) { return s.id === id; })) { if (v.Tipo) LM.log(\"zona: no se recrea\", id, muertos.hasChild(id) ? \"(muerto)\" : \"(ya en escena)\"); return; }\n      const o = runtimeScene.createObject(v.Tipo);\n      if (!o) return;\n      LM.log(\"zona: recreado\", id, v.Tipo);")
parchea(MAPA, "      M.getChild(\"Muertos\").getChild(e.id).setNumber(1); // desaparecer = morir",
 "      if (!M.getChild(\"Muertos\").hasChild(e.id)) LM.log(\"muerto registrado\", e.id, e.n);\n      M.getChild(\"Muertos\").getChild(e.id).setNumber(1); // desaparecer = morir")
ZON = "// Spawn por zona: cuando el jugador entra"
parchea(ZON, "if (LM && runtimeScene.lsExpedicion) LM.seguir(runtimeScene, e, \"Zona\" + id + \"_\" + i);", "if (LM && runtimeScene.lsExpedicion) { LM.log(\"zona \" + id + \": spawn\", \"Zona\" + id + \"_\" + i, tipo); LM.seguir(runtimeScene, e, \"Zona\" + id + \"_\" + i); }")
guardar(p, ruta); print("fase 30 aplicada")
