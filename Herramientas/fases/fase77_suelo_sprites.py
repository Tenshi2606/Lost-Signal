"""Fase 77 (bloque F): los objetos del suelo se ven con el icono de su objeto.
- ItemRecolectable recibe una copia de cada animacion de UI_Inv_Icono (mismos recursos, origen en el centro); Idle (key.png) = placeholder.
- lsInv v22: soltar(scene, {ItemId, Cantidad, Cargador, Durabilidad}, x, y): crea el objeto, rellena variables, pone la animacion Items.<Id>.Icono (si no, Idle)
  y lo escala para que su lado mayor sea Config.Suelo.Tam. Sustituye las dos copias de Sis_Inventario (tirar) y Sis_Expedicion (restaurar).
- Sprite nuevo = animacion con el nombre de Icono en UI_Inv_Icono y en ItemRecolectable (val/datos.py lo comprueba). Sin tocar logica.
Uso: python3 Herramientas/fases/fase77_suelo_sprites.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
from PIL import Image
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
ob = {o["name"]: o for o in p["objects"]}
IR, UI = ob["ItemRecolectable"], ob["UI_Inv_Icono"]
assert [a["name"] for a in IR["animations"]] == ["Idle"], "ya aplicada"
for a in UI["animations"]:
    n = copy.deepcopy(a); n["name"] = a["name"]
    for d in n["directions"]:
        for s in d["sprites"]:
            w, h = Image.open(s["image"]).size
            s["originPoint"] = {"name": "origine", "x": w // 2, "y": h // 2}; s["hasCustomCollisionMask"] = False; s["customCollisionMask"] = []
    IR["animations"].append(n)
CF = child(gvar(p, "DatosGame"), "Config")
CF["children"].append(V("Suelo", {"Tam": 28}))
parchea("kitBasico: function (equipoVar, mochilaVar, alijoVar) {",
  ("if (game.lsInv && game.lsInv.version === 21) return;", "if (game.lsInv && game.lsInv.version === 22) return;"), ("    version: 21,", "    version: 22,"),
  ("    // Kit perdido = ningun",
   "    // Objeto del suelo (fase 77): d = {ItemId, Cantidad, Cargador, Durabilidad}. Animacion = Items.<Id>.Icono o Idle (placeholder); lado mayor = Config.Suelo.Tam.\n"
   "    soltar: function (scene, d, x, y) {\n"
   "      const o = scene.createObject(\"ItemRecolectable\"); if (!o) return null;\n"
   "      const def = L.def(d.ItemId), v = o.getVariables();\n"
   "      o.setAnimationName(def && def.Icono ? def.Icono : \"Idle\"); o.setScale(1);\n"
   "      const tam = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Suelo\").getChild(\"Tam\").getAsNumber(), m = Math.max(o.getWidth(), o.getHeight());\n"
   "      if (m > tam) o.setScale(tam / m);\n"
   "      o.setPosition(x, y); o.setZOrder(4);\n"
   "      v.get(\"ItemId\").setString(d.ItemId); v.get(\"Cantidad\").setNumber(d.Cantidad); v.get(\"Recogido\").setNumber(0);\n"
   "      v.get(\"Cargador\").setNumber(typeof d.Cargador === \"number\" ? d.Cargador : -1); v.get(\"Durabilidad\").setNumber(typeof d.Durabilidad === \"number\" ? d.Durabilidad : -1);\n"
   "      return o;\n    },\n"
   "    // Kit perdido = ningun"))
parchea("const tirarAlSuelo = function (e) {",
  ("    const o = runtimeScene.createObject(\"ItemRecolectable\");\n    if (!o) return false;\n    o.setPosition(player.getCenterXInScene() + Math.random() * 30 - 15, player.getCenterYInScene() + Math.random() * 30 - 15);\n    o.setZOrder(4);\n"
   "    const v = o.getVariables();\n    v.get(\"ItemId\").setString(e.ItemId);\n    v.get(\"Cantidad\").setNumber(e.Cantidad);\n    v.get(\"Recogido\").setNumber(0);\n"
   "    v.get(\"Cargador\").setNumber(L.armaId(e) ? e.Estado.Cargador : -1);\n    v.get(\"Durabilidad\").setNumber(e.Estado && typeof e.Estado.Durabilidad === \"number\" ? e.Estado.Durabilidad : -1);\n",
   "    if (!L.soltar(runtimeScene, { ItemId: e.ItemId, Cantidad: e.Cantidad, Cargador: L.armaId(e) ? e.Estado.Cargador : -1, Durabilidad: e.Estado && e.Estado.Durabilidad },\n"
   "      player.getCenterXInScene() + Math.random() * 30 - 15, player.getCenterYInScene() + Math.random() * 30 - 15)) return false;\n"))
parchea("        const o = runtimeScene.createObject(\"ItemRecolectable\");\n        if (!o) return;\n        o.setPosition(s.X, s.Y); o.setZOrder(4);",
  ("        const o = runtimeScene.createObject(\"ItemRecolectable\");\n        if (!o) return;\n        o.setPosition(s.X, s.Y); o.setZOrder(4);\n"
   "        const v = o.getVariables();\n"
   "        v.get(\"ItemId\").setString(s.ItemId); v.get(\"Cantidad\").setNumber(s.Cantidad); v.get(\"Cargador\").setNumber(s.Cargador); v.get(\"Durabilidad\").setNumber(typeof s.Durabilidad === \"number\" ? s.Durabilidad : -1); v.get(\"Recogido\").setNumber(0);\n",
   "        game.lsInv.soltar(runtimeScene, s, s.X, s.Y);\n"))
guardar_validado(p, ruta); print("fase 77 aplicada")
