"""Fase 90: viaje a expediciones roto + tactil en movil.
- Bug (fase 88): lsExpediciones subio a v4 pero su guarda seguia en `=== 3`: la libreria se recreaba cada fotograma y borraba `partirA`, asi que «Partir» nunca viajaba.
  Guarda corregida; `val/librerias.py` ahora exige que la version de la guarda coincida con `version:` del objeto; `sim.js` prueba que `partirA` sobrevive a Sis_Objetos.
- Tactil: se enciende solo una vez por arranque en Android/iOS (agente de usuario; se puede apagar en Opciones) y `Config.Tactil` se lee una vez por escena en vez de copiarse cada fotograma.
Uso: python3 Herramientas/fases/fase90_viaje_tactil.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def bloque(marca):
    c = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]; assert len(c) == 1, (marca, len(c)); return c[0]
def edita(marca, reemplazos, lineas=(), bloques_=()):
    b = bloque(marca); t = "\n".join(b["inlineCode"])
    for viejo, nuevo in reemplazos:
        assert t.count(viejo) == 1, (viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    L = t.split("\n")
    for ini, fin, nuevo in bloques_:  # sustituye desde la linea que contiene `ini` hasta la que contiene `fin` (ambas unicas)
        a = [i for i, l in enumerate(L) if ini in l]; z = [i for i, l in enumerate(L) if fin in l]; assert len(a) == 1 and len(z) == 1 and a[0] <= z[0], (ini[:50], fin[:50])
        L[a[0]:z[0] + 1] = [nuevo]
    for sub, nuevo in lineas:  # reemplaza la linea entera que contiene `sub` (debe ser unica)
        k = [i for i, l in enumerate(L) if sub in l]; assert len(k) == 1, (sub[:70], len(k)); L[k[0]] = nuevo
    b["inlineCode"] = "\n".join(L).split("\n")





edita("// Apuntado + controles tactiles (Sis_Input", [
 ("  const player = runtimeScene.getObjects(\"Player\")[0];\n  if (!player) return;\n  const T = runtimeScene.lsTactil",
  "  if (!game.lsTactilAuto) { // shortcut: una vez por arranque; en movil el tactil se enciende solo (Opciones lo apaga hasta el siguiente arranque)\n    game.lsTactilAuto = true;\n    if (typeof navigator !== \"undefined\" && /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent || \"\")) g.get(\"ConfigGame\").getChild(\"Input\").getChild(\"Tactil\").setNumber(1);\n  }\n  const player = runtimeScene.getObjects(\"Player\")[0];\n  if (!player) return;\n  const T = runtimeScene.lsTactil"),
 ("  const cfg = g.get(\"DatosGame\").getChild(\"Config\").getChild(\"Tactil\").toJSObject();", "  const cfg = T.cfg || (T.cfg = g.get(\"DatosGame\").getChild(\"Config\").getChild(\"Tactil\").toJSObject()); // DatosGame es de solo lectura: una copia por escena, no por fotograma"),
])
guardar_validado(p, ruta); print("fase 90 aplicada")
