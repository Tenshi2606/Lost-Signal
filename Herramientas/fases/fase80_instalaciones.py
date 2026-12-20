"""Fase 80 (bloque H): instalaciones visibles por modulo en el Santuario.
- DatosGame.Modulos.<Id>.Niveles[n].Instalaciones [{Id, Animacion, X, Y, Escala, Color, Sustituye[Id de instalacion]}] (todo por datos).
- Objeto Instalacion (Sprite, placeholder key.png tintado; sprite definitivo = animacion nueva con el nombre de `Animacion`).
- lsModulos v2: instalaciones() (lista segun el nivel guardado: niveles 1..n, menos las sustituidas) y sincroniza(scene): borra y recrea las instancias
  solo cuando cambia el nivel de algun modulo (firma). Sin estado propio: siempre se derivan de Perfil.Santuario.Modulos, asi no se duplican.
- Sis_Comercio (solo Santuario) la llama cada fotograma tras las guardas de escena. Posiciones = provisionales (dentro de cada sala, ver Docs/10).
Uso: python3 Herramientas/fases/fase80_instalaciones.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
assert not any(o["name"] == "Instalacion" for o in p["objects"]), "ya aplicada"
# objeto: copia de ItemRecolectable sin variables ni efectos, con una animacion por modulo (+ Generica)
base = next(o for o in p["objects"] if o["name"] == "ItemRecolectable"); o = copy.deepcopy(base)
nuevos_uuid(o); o["name"] = "Instalacion"; o["variables"] = []; o["effects"] = []
anim = copy.deepcopy(base["animations"][0])
DG = gvar(p, "DatosGame"); MOD = child(DG, "Modulos")
nombres = ["Generica"] + [m["name"] for m in MOD["children"]]
o["animations"] = []
for n in nombres:
    a = copy.deepcopy(anim); a["name"] = n; o["animations"].append(a)
p["objects"].append(o)
carp = {"folderName": "Santuario", "children": [{"objectName": "Instalacion"}]}
p["objectsFolderStructure"]["children"].insert(0, carp)
# datos: (modulo, nivel) -> [(Id, X, Y, Escala, Color, Sustituye)]  posiciones provisionales dentro de cada sala
I = {("Almacen", 1): [("Estanteria1", 590, 460, 2, "180;140;90", [])], ("Almacen", 2): [("Estanteria2", 500, 470, 2, "200;160;100", [])],
     ("Armeria", 1): [("Rack1", 1136, 500, 2, "160;160;170", [])], ("Armeria", 2): [("Rack2", 1176, 500, 2, "190;190;200", [])],
     ("DepMunicion", 1): [("Municion1", 560, 700, 2, "200;170;60", [])], ("DepMunicion", 2): [("Municion2", 590, 740, 2, "230;200;70", [])],
     ("DepMedico", 1): [("Medico1", 480, 690, 2, "220;90;90", [])], ("DepMedico", 2): [("Medico2", 500, 650, 2, "240;120;120", [])],
     ("Reactor", 1): [("Reactor1", 1180, 740, 2, "90;200;220", [])], ("Reactor", 2): [("Reactor2", 1180, 780, 3, "70;220;240", ["Reactor1"])], ("Reactor", 3): [("Reactor3", 1120, 790, 3, "120;240;255", [])],
     ("Comunicaciones", 1): [("Antena1", 1090, 740, 2, "150;120;220", [])], ("Comunicaciones", 2): [("Antena2", 1090, 780, 2, "170;140;240", [])], ("Comunicaciones", 3): [("Antena3", 1060, 700, 2, "190;160;255", [])],
     ("Taller", 1): [("Banco1", 600, 400, 2, "230;140;60", [])]}
for m in MOD["children"]:
    for i, nv in enumerate(child(m, "Niveles")["children"]):
        lst = [{"Id": a, "Animacion": m["name"], "X": x, "Y": y, "Escala": e, "Color": c, "Sustituye": s} for a, x, y, e, c, s in I.get((m["name"], i + 1), [])]
        nv["children"].append(V("Instalaciones", lst))
parchea("const Mo = game.lsModulos = {",
  ("game.lsModulos.version === 1) return;", "game.lsModulos.version === 2) return;"), ("    version: 1,", "    version: 2,"),
  ("    valor: function (clave) {",
   "    // Instalaciones visibles (fase 80): las de los niveles 1..n de cada modulo, menos las que otra instalacion activa sustituye. Solo datos + Perfil.\n"
   "    instalaciones: function () {\n"
   "      const t = Mo.est(), r = [];\n"
   "      Object.keys(t).forEach(function (id) { const n = Mo.nivel(id); for (let i = 0; i < n; i++) (t[id].Niveles[i].Instalaciones || []).forEach(function (x) { r.push(x); }); });\n"
   "      const fuera = {}; r.forEach(function (x) { (x.Sustituye || []).forEach(function (s) { fuera[s] = 1; }); });\n"
   "      return r.filter(function (x) { return !fuera[x.Id]; });\n"
   "    },\n"
   "    // Reconstruye las instancias solo si cambio algun nivel; siempre borra y recrea (nunca se duplican).\n"
   "    sincroniza: function (scene) {\n"
   "      const sig = Mo.ids().map(function (id) { return Mo.nivel(id); }).join(\",\");\n"
   "      if (scene.lsInstSig === sig) return;\n"
   "      scene.lsInstSig = sig;\n"
   "      scene.getObjects(\"Instalacion\").slice().forEach(function (o) { o.deleteFromScene(); });\n"
   "      Mo.instalaciones().forEach(function (x) {\n"
   "        const o = scene.createObject(\"Instalacion\"); if (!o) return;\n"
   "        o.setAnimationName(x.Animacion || \"Generica\"); o.setScale(x.Escala || 1); if (x.Color) o.setColor(x.Color);\n"
   "        o.setPosition(x.X, x.Y); o.setZOrder(3);\n"
   "      });\n"
   "    },\n"
   "    valor: function (clave) {"))
parchea("  if (!P || !player || runtimeScene.lsExpedicion) return;",
  ("  if (!P || !player || runtimeScene.lsExpedicion) return;\n", "  if (!P || !player || runtimeScene.lsExpedicion) return;\n  if (game.lsModulos && game.lsModulos.sincroniza) game.lsModulos.sincroniza(runtimeScene); // instalaciones segun el nivel de cada modulo (fase 80)\n"))
guardar_validado(p, ruta); print("fase 80 aplicada")
