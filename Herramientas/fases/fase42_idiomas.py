"""Fase 42: idiomas (base adaptada del sistema de Astraflare).
- DatosGame.Idiomas = {Base, Orden [codigos], Lista.<cod>.Nombre, Traducciones.<cod> = arbol parcial de DatosGame (solo textos)}.
- lsIdioma v1 (Sis_Config_AudioVideo): guarda la base la primera vez y aplica la capa del idioma encima (hojas de texto no vacias).
- ConfigGame.Idioma = indice en Orden; se guarda en ConfigGlobal "Idioma/Indice" (igual que el resto de opciones).
- Menu principal > Opciones > General: boton "Idioma: <nombre>" que cambia al siguiente.
- Los "Atras" de opciones comparaban el texto literal "Atras": ahora comparan DatosGame.Textos.Botones.Atras (si no, en ingles no guardaba).
Uso: python3 fase42_idiomas.py Lost_Signal_Extraction.json"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def A(tipo, *ps): return {"type": {"value": tipo}, "parameters": list(ps)}
def C(tipo, *ps): return {"type": {"value": tipo}, "parameters": list(ps)}
def STD(conds, acts, evs=None, folded=False):
    e = {"type": "BuiltinCommonInstructions::Standard", "conditions": conds, "actions": acts}
    if evs: e["events"] = evs
    if folded: e["folded"] = True
    return e
def COM(t): return {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0}, "comment": t}
def JS(code): return {"type": "BuiltinCommonInstructions::JsCode", "inlineCode": code.strip("\n").split("\n"), "parameterObjects": "", "useStrict": True, "eventsSheetExpanded": False}

dg = gvar(p, "DatosGame")
assert not child(dg, "Idiomas")
# ---------- textos nuevos (base es) ----------
tx = child(dg, "Textos")
child(tx, "Botones")["children"].append(V("Idioma", "Idioma"))
child(tx, "Opciones")["children"].append(V("Idioma", "Idioma"))

EN = json.load(open(os.path.join(os.path.dirname(__file__), "fase42_en.json"), encoding="utf-8"))
dg["children"].append(V("Idiomas", {"Base": "es", "Orden": ["es", "en"],
    "Lista": {"es": {"Nombre": "Español"}, "en": {"Nombre": "English"}},
    "Traducciones": {"en": EN}}))
cg = gvar(p, "ConfigGame"); assert not child(cg, "Idioma"); cg["children"].append(V("Idioma", 0))

# ---------- lsIdioma + carga (Sis_Config_AudioVideo) ----------
LIB = r'''
// lsIdioma (Sis_Config_AudioVideo): idiomas por datos (adaptado de Astraflare: base + capa del idioma activo).
//   DatosGame.Idiomas = { Base: "es", Orden: [codigos], Lista.<cod>.Nombre, Traducciones.<cod> = arbol parcial de DatosGame }.
//   Solo se aplican hojas de texto no vacias que ya existen en la base (lo que falta se queda en el idioma base).
//   Excepcion documentada (ADR-029): esta libreria reescribe los textos de DatosGame; el resto del juego los lee como siempre.
//   ConfigGame.Idioma = indice en Orden (se guarda en ConfigGlobal "Idioma/Indice" con eventos).
//   API: version, actual, codigos(), aplicar(cod) -> bool, siguiente() -> cod, nombre(cod).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsIdioma || game.lsIdioma.version !== 1) {
    const G = function () { return game.getVariables(); }, DG = function () { return G().get("DatosGame"); };
    const ant = game.lsIdioma;
    const datos = function () { return DG().getChild("Idiomas").toJSObject() || {}; };
    const capa = function (dst, ov) { // pone ov encima de dst: solo textos no vacios sobre textos existentes
      Object.keys(ov || {}).forEach(function (k) {
        const v = ov[k];
        if (typeof v === "string") { if (v !== "" && typeof dst[k] === "string") dst[k] = v; }
        else if (v && typeof v === "object" && dst[k] && typeof dst[k] === "object") capa(dst[k], v);
      });
    };
    const L = {
      version: 1,
      base: ant ? ant.base : {}, // copia original de cada rama tocada (se toma una vez, antes de traducir nada)
      actual: ant ? ant.actual : "",
      codigos: function () { const o = datos().Orden; return Array.isArray(o) && o.length ? o : [datos().Base || "es"]; },
      nombre: function (cod) { const l = datos().Lista || {}; return l[cod] && l[cod].Nombre || cod; },
      aplicar: function (cod) {
        const D = datos(), tr = D.Traducciones || {}, ramas = {};
        if (cod !== D.Base && !tr[cod]) return false;
        Object.keys(tr).forEach(function (c) { Object.keys(tr[c] || {}).forEach(function (k) { ramas[k] = 1; }); });
        ramas.Textos = 1;
        Object.keys(ramas).forEach(function (k) {
          if (!DG().hasChild(k)) return;
          if (!L.base[k]) L.base[k] = DG().getChild(k).toJSObject();
          const r = JSON.parse(JSON.stringify(L.base[k]));
          if (cod !== D.Base) capa(r, (tr[cod] || {})[k]);
          if (k === "Textos" && r.Botones) r.Botones.Idioma = ((r.Opciones && r.Opciones.Idioma) || "Idioma") + ": " + L.nombre(cod);
          DG().getChild(k).fromJSObject(r);
        });
        L.actual = cod;
        G().get("ConfigGame").getChild("Idioma").setNumber(Math.max(0, L.codigos().indexOf(cod)));
        return true;
      },
      siguiente: function () { const c = L.codigos(), i = c.indexOf(L.actual); L.aplicar(c[(i + 1) % c.length]); return L.actual; }
    };
    game.lsIdioma = L;
  }
  const L = game.lsIdioma, c = L.codigos(), cod = c[runtimeScene.getGame().getVariables().get("ConfigGame").getChild("Idioma").getAsNumber() | 0] || c[0];
  if (L.actual !== cod) L.aplicar(cod);
})(runtimeScene);
'''
grupo = {"colorB": 226, "colorG": 144, "colorR": 74, "creationTime": 0, "folded": True, "name": "Sistema Idioma", "source": "", "type": "BuiltinCommonInstructions::Group", "parameters": [],
  "events": [COM("Idioma: carga el indice guardado y aplica los textos (lsIdioma). Traducciones en DatosGame.Idiomas."),
    STD([C("SceneJustBegins", "")], [], [
      STD([], [A("ReadNumberFromStorage", "\"ConfigGlobal\"", "\"Idioma/Indice\"", "", "Temporal.GuardarPartida.TempCargaValor")], [
        STD([C("GroupExists", "\"ConfigGlobal\"", "\"Idioma/Indice\"")], [A("SetNumberVariable", "ConfigGame.Idioma", "=", "GlobalVariable(Temporal.GuardarPartida.TempCargaValor)")])]),
      JS(LIB)], folded=True)]}
cav = ext("Sis_Config_AudioVideo"); cav["events"].insert(0, grupo)

# "Atras" literal -> texto traducido
n = 0
for ex in p["externalEvents"]:
    def w(evs):
        global n
        for e in evs:
            for c in e.get("conditions", []):
                if c["type"]["value"] == "TextContainerCapability::TextContainerBehavior::Value" and c["parameters"][3] == "\"Atras\"":
                    c["parameters"][3] = "GlobalVariableString(DatosGame.Textos.Botones.Atras)"; n += 1
            w(e.get("events", []))
    w(ex["events"])
assert n == 5, n

# ---------- boton en Opciones > General (menu principal) ----------
md = child(child(gvar(p, "Menus"), "Data"), "Principal"); go = child(md, "GeneralOpciones")
for k, v in (("Etiquetas", "Idioma"), ("Acciones", "Idioma"), ("Destinos", "")): child(go, k)["children"].append(V(None, v))
child(go, "Cantidad")["value"] = 2

mp = ext("Sis_Menu_Principal")
def clic(evs):
    for e in evs:
        cs = [c["type"]["value"] for c in e.get("conditions", [])]
        if "IsCursorOnObject" in cs and any(c["parameters"][:1] == ["BotonTexto"] for c in e["conditions"]) and any(a["parameters"][:1] == ["Menus.Estado.Click.Accion"] for a in e.get("actions", [])): return e
        r = clic(e.get("events", []))
        if r: return r
ev = clic(mp["events"]); assert ev
SON = next(a for s in ev["events"] for a in s.get("actions", []) if a["type"]["value"] == "PlaySound")
ev["events"].append(STD([C("StringVariable", "Menus.Estado.Click.Accion", "=", "\"Idioma\"")],
  [A("PickAllInstances", "", "BotonTexto"), A("Delete", "BotonTexto", ""), A("SetStringVariable", "Menus.Estado.UI.Generada", "=", "\"\""), json.loads(json.dumps(SON))], [
   JS("// Cambiar idioma (boton de Opciones > General)\nconst L = runtimeScene.getGame().lsIdioma; if (L) L.siguiente();"),
   STD([], [A("EcrireFichierExp", "\"ConfigGlobal\"", "\"Idioma/Indice\"", "GlobalVariable(ConfigGame.Idioma)")])]))
guardar(p, ruta)
print("ok")
