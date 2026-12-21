"""Fase 94 (combate, Docs/19): linea libre de muros compartida.
- lsEnemigos v8 `despejado(scene, x0, y0, x1, y1, paso)`: la prueba de muros (tilemap Colisiones) que hacia ia_enemigos para la vista, ahora en la libreria
  para que la usen tambien las explosiones (fase 95). ia_enemigos la llama con Config.IA.PasoVista: mismo resultado que antes.
Uso: python3 Herramientas/fases/fase94_combate_vista.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
def edita(marca, pares):
    c = [b for x in p["externalEvents"] for b in todos(x["events"]) if "inlineCode" in b and marca in b["inlineCode"][0]]; assert len(c) == 1, marca
    t = "\n".join(c[0]["inlineCode"])
    for v, n in pares: assert t.count(v) == 1, (v[:60], t.count(v)); t = t.replace(v, n)
    c[0]["inlineCode"] = t.split("\n")
edita("// Sis_Enemigos: libreria runtimeScene.getGame().lsEnemigos", [
 ("if (game.lsEnemigos && game.lsEnemigos.version === 7) return;", "if (game.lsEnemigos && game.lsEnemigos.version === 8) return;"),
 ("    version: 7,\n", "    version: 8,\n"
  "    // Linea de (x0,y0) a (x1,y1) sin muros (tilemap Colisiones), probando un punto cada `paso` px. La usan la vista de la IA y las explosiones (fase 94).\n"
  "    despejado: function (scene, x0, y0, x1, y1, paso) {\n"
  "      const m = scene.getObjects(\"Colisiones\"), n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / (paso || 8));\n"
  "      for (let i = 1; i < n; i++) { const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n; for (let k = 0; k < m.length; k++) if (m[k].isCollidingWithPoint(x, y)) return false; }\n"
  "      return true;\n"
  "    },\n"),
])
edita("// IA de enemigos (todos los tipos, cada fotograma)", [
 ("""  const vistaLibre = function (x0, y0, x1, y1) {
    const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / cfg.PasoVista);
    for (let i = 1; i < n; i++) {
      const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n;
      if (enMuro(x, y)) return false;
    }
    return true;
  };""", """  const vistaLibre = function (x0, y0, x1, y1) { return E.despejado(runtimeScene, x0, y0, x1, y1, cfg.PasoVista); }; // lsEnemigos (fase 94)"""),
])
guardar_validado(p, ruta); print("fase 94 aplicada")
