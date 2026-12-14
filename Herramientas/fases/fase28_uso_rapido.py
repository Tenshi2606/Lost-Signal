"""Fase 28 (bloque 3): 3 ranuras de uso rapido. Q cicla la seleccionada, E (Input.Curar) usa la seleccionada.
Las ranuras son referencias (ItemId) en Perfil.Rapido; la cantidad sale de la mochila real. Uso: python3 fase28_uso_rapido.py Lost_Signal_Extraction.json"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *

ruta = sys.argv[1]
p = cargar(ruta)
DG = gvar(p, "DatosGame")

def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, viejo, nuevo):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    assert t.count(viejo) == 1, (marca, viejo[:60], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")

# ---------- Datos ----------
cfg = child(DG, "Config")
if not child(cfg, "UsoRapido"):
    cfg["children"].append(V("UsoRapido", {"Huecos": 3, "Tipos": ["reparacion"], "X": 36, "Y": 584, "Lado": 52, "Separacion": 8,
        "Fondo": "14;14;18", "Borde": "90;90;100", "Seleccion": "255;220;80", "Vacio": "60;60;70", "Agotado": "150;50;50"}))
TJ = child(child(DG, "Textos"), "Jugador")
if not child(TJ, "Rapido"):
    TJ["children"].append(V("Rapido", {"Titulo": "USO RAPIDO", "Vacia": "Ranura {n} vacia", "Agotada": "Sin existencias", "SinEfecto": "No hace nada ahora",
        "Ayuda": "clic derecho: vaciar", "Ciclar": "ciclar", "Usar": "usar"}))
CI = child(child(gvar(p, "ConfigGame"), "Input"), "Curar"); CI["value"] = "e"
EI = child(child(gvar(p, "ConfigGame"), "Input"), "EtiquetaCurar"); EI["value"] = "E"
ci = child(gvar(p, "ConfigGame"), "Input")
if not child(ci, "Rapido"): ci["children"] += [V("Rapido", "q"), V("EtiquetaRapido", "Q")]
iv = gvar(p, "Input")
if not child(iv, "Rapido"): iv["children"].append(V("Rapido", 0))
pf = gvar(p, "Perfil")
if not child(pf, "Rapido"): pf["children"].append(V("Rapido", ["", "", ""]))
tac = child(child(child(DG, "Config"), "Tactil"), "Botones")
rep = child(tac, "Reparar"); child(rep, "Texto")["value"] = "ITEM"
if not child(tac, "Rapido"):
    tac["children"].append(V("Rapido", {"Accion": "Rapido", "AccionMantener": "", "EnPausa": 0, "Mantener": 0, "R": 30, "Texto": "Q", "X": 1085, "Y": 325}))

# ---------- Sis_Input: Input.Rapido (q, al pulsar) ----------
inp = next(e for e in p["externalEvents"] if e["name"] == "Sis_Input")
def todos(evs):
    for i, e in enumerate(evs):
        yield evs, i, e
        yield from todos(e.get("events", []))
for lista, i, e in todos(inp["events"]):
    acts = e.get("actions", [])
    if acts and acts[-1]["parameters"][:1] == ["Input.Sigilo"] and acts[-1]["parameters"][2] == "0" and len(acts) > 5:
        acts.append({"type": {"value": "SetNumberVariable"}, "parameters": ["Input.Rapido", "=", "0"]}); break
else: raise SystemExit("no hay reinicio de Input")
for lista, i, e in todos(inp["events"]):
    if any(c["parameters"][-1:] == ["GlobalVariableString(ConfigGame.Input.Curar)"] for c in e.get("conditions", [])):
        n = copy.deepcopy(e)
        n["conditions"][0]["parameters"][-1] = "GlobalVariableString(ConfigGame.Input.Rapido)"
        n["actions"][0]["parameters"][0] = "Input.Rapido"
        lista.insert(i + 1, n); break
else: raise SystemExit("no hay evento Curar")

# ---------- lsInv: ranuras de uso rapido ----------
OBJ = "if (game.lsInv && game.lsInv.version === 9) return;"
parchea(OBJ, "    vacio: function () {", '''    // ---------- Uso rapido (DatosGame.Config.UsoRapido): ranuras = referencias a un ItemId (Perfil.Rapido), nunca guardan objetos ----------
    // La cantidad es la de la mochila real; la ranura seleccionada vive en Expedicion.Rapido.Sel (Q la cambia, E usa).
    rapidoCfg: function () { return G().get("DatosGame").getChild("Config").getChild("UsoRapido").toJSObject(); },
    rapidoCompat: function (def) { return !!def && L.rapidoCfg().Tipos.indexOf(def.Tipo) >= 0; },
    // Ranuras saneadas: lo invalido (objeto que ya no existe, no compatible o repetido) queda ""
    rapidoSlots: function () {
      const n = L.rapidoCfg().Huecos, a = arr(G().get("Perfil").getChild("Rapido")), r = [];
      for (let i = 0; i < n; i++) { const id = typeof a[i] === "string" ? a[i] : ""; r.push(id && L.rapidoCompat(L.def(id)) && r.indexOf(id) < 0 ? id : ""); }
      return r;
    },
    // Asigna (o vacia con "") la ranura i; un objeto va a una sola ranura. false si no es compatible.
    rapidoAsignar: function (i, itemId) {
      const r = L.rapidoSlots();
      if (!(i >= 0 && i < r.length)) return false;
      if (itemId) { if (!L.rapidoCompat(L.def(itemId))) return false; for (let j = 0; j < r.length; j++) if (r[j] === itemId) r[j] = ""; }
      r[i] = itemId || "";
      G().get("Perfil").getChild("Rapido").fromJSObject(r);
      return true;
    },
    rapidoCantidad: function (arrVar, itemId) { return itemId ? L.contar(arrVar, function (e) { return e.ItemId === itemId; }) : 0; },
    rapidoElegida: function () {
      const R = G().get("Expedicion").getChild("Rapido"), s = R.hasChild("Sel") ? R.getChild("Sel").getAsNumber() : 0;
      return s >= 0 && s < L.rapidoCfg().Huecos ? s : 0;
    },
    rapidoCiclar: function () { const n = L.rapidoCfg().Huecos, s = (L.rapidoElegida() + 1) % n; G().get("Expedicion").getChild("Rapido").getChild("Sel").setNumber(s); return s; },
    vacio: function () {''')
parchea(OBJ, 'ExpedicionEnCurso: "", Excedente: [],', 'ExpedicionEnCurso: "", Excedente: [], Rapido: ["", "", ""],')

# ---------- Expedicion: seleccion de la run ----------
parchea("// Sis_Expedicion (escena de mapa, cada fotograma)", 'Transito: 0, Llegada: "", Mapas: {},', 'Transito: 0, Llegada: "", Mapas: {}, Rapido: { Sel: 0 },')

# ---------- Carga: ranuras guardadas ----------
parchea("// Aplica Partida.Carga", '      if (typeof c.ExpedicionEnCurso === "string")',
        '      // Uso rapido (fase 28): las partidas viejas no lo tienen; se descarta lo que ya no existe o no es compatible\n      perfil.getChild("Rapido").fromJSObject(Array.isArray(c.Rapido) ? c.Rapido.map(function (x) { return typeof x === "string" ? x : ""; }) : []);\n      perfil.getChild("Rapido").fromJSObject(L.rapidoSlots());\n      if (typeof c.ExpedicionEnCurso === "string")')

# ---------- supervivencia.js: Q cicla, E usa la ranura elegida ----------
SUP = "// Supervivencia en expedicion"
t = "\n".join([b for b in TODOS if SUP in "\n".join(b["inlineCode"])][0]["inlineCode"])
i0 = t.index("  if (usando.getAsNumber() === 0) {\n    if (inp.getChild(\"Curar\")"); i1 = t.index("  const e = lista.find(function (x) { return x.uid === C.getChild(\"Uid\")")
nuevo = '''  // Uso rapido: Q (Input.Rapido) cambia de ranura; E (Input.Curar) usa SOLO la ranura elegida. Ranura vacia, sin existencias o sin efecto: no pasa nada y no se gasta nada.
  if (inp.getChild("Rapido").getAsNumber() === 1) L.rapidoCiclar();
  if (usando.getAsNumber() === 0) {
    if (inp.getChild("Curar").getAsNumber() !== 1) return;
    const i = L.rapidoElegida(), id = L.rapidoSlots()[i], TR = TX.getParent ? null : null;
    const T = DG.getChild("Textos").getChild("Jugador").getChild("Rapido").toJSObject();
    if (!id) { L.aviso(runtimeScene, T.Vacia.replace("{n}", String(i + 1)), 1.5); return; }
    const e0 = lista.find(function (x) { return x.ItemId === id; });
    if (!e0) { L.aviso(runtimeScene, T.Agotada, 1.5); return; }
    const d0 = trat(e0);
    if (!d0 || !R.sirve(d0, r)) { L.aviso(runtimeScene, T.SinEfecto, 1.5); return; }
    usando.setNumber(1); C.getChild("Progreso").setNumber(0); C.getChild("Uid").setString(e0.uid);
    return;
  }
'''.replace(", TR = TX.getParent ? null : null", "")
t = t[:i0] + nuevo + t[i1:]
[b for b in TODOS if SUP in "\n".join(b["inlineCode"])][0]["inlineCode"] = t.split("\n")
parchea(SUP, "//    Q (Input.Curar) elige solo: quitar estados > integridad > estructural.", "//    Q (Input.Rapido) cambia la ranura de uso rapido y E (Input.Curar) usa el objeto de la ranura elegida (Perfil.Rapido, lsInv.rapido*).")

# ---------- Inventario: ranuras de uso rapido (arrastrar un consumible = enlazarlo; clic derecho = vaciar) ----------
INV = "// Sis_Inventario (interfaz)"
parchea(INV, "  paneles.push(mochilaP);", '''  paneles.push(mochilaP);
  // Uso rapido: panel por ranura. No guarda objetos (v es un adaptador de solo lectura sobre Perfil.Rapido): soltar un consumible lo enlaza y el objeto vuelve a su sitio.
  const TR = g.get("DatosGame").getChild("Textos").getChild("Jugador").getChild("Rapido").toJSObject();
  L.rapidoSlots().forEach(function (id, i) {
    const v = { toJSObject: function () { const q = L.rapidoSlots()[i]; return q ? { uid: "rapido" + i, ItemId: q, Cantidad: L.rapidoCantidad(raiz.getChild("Mochila"), q), X: 0, Y: 0, Estado: { Cargador: 0 } } : L.vacio(); }, fromJSObject: function () {} };
    paneles.push({ slot: true, rapido: i, hueco: "Rapido" + i, x: ox + 40 + i * (2 * C + 14), y: oy + H - 130, w: 2, h: 2, v: v, titulo: i === 0 ? TR.Titulo + "   (" + TR.Ayuda + ")" : "", etiqueta: String(i + 1) });
  });''')
parchea(INV, "  const puedeSacar = function (p) {\n    if (p.hueco !== \"Mochila\"", "  const puedeSacar = function (p) {\n    if (p.rapido !== undefined) return false; // las ranuras de uso rapido no se arrastran\n    if (p.hueco !== \"Mochila\"")
parchea(INV, "  const destinoPanel = function (d, p) {\n    const def = L.def(d.e.ItemId), t = L.tam(d.e.ItemId);\n",
 '''  const destinoPanel = function (d, p) {
    const def = L.def(d.e.ItemId), t = L.tam(d.e.ItemId);
    if (p.rapido !== undefined) return { x: p.x, y: p.y, w: p.w * C, h: p.h * C, ok: !d.tienda && L.rapidoCompat(def), hacer: function () { L.rapidoAsignar(p.rapido, d.e.ItemId); devolver(d); return true; } };
''')
parchea(INV, "  const reparar = function (d) {", "  if (pulsaDer && !U.drag && panelBajo && panelBajo.rapido !== undefined) { L.rapidoAsignar(panelBajo.rapido, \"\"); U.sucio = true; }\n  const reparar = function (d) {")

# ---------- HUD ----------
hud = next(e for e in p["externalEvents"] if e["name"] == "Sis_UI_HUD")
ultimo = hud["events"][-1]; assert "inlineCode" in ultimo
js = r'''// Uso rapido en el HUD (Sis_UI_HUD). Config: DatosGame.Config.UsoRapido { Huecos, X, Y, Lado, Separacion, colores }.
// Tres casillas con el objeto de cada ranura (Perfil.Rapido), su cantidad en la mochila y el numero de ranura; la elegida lleva marco amarillo.
// Teclas (ConfigGame.Input.EtiquetaRapido / EtiquetaCurar): Q cambia de ranura, E usa la elegida. Solo dentro de una expedicion.
(function (runtimeScene) {
  const game = runtimeScene.getGame(), g = game.getVariables(), L = game.lsInv;
  const H = runtimeScene.lsHudRapido || (runtimeScene.lsHudRapido = { dib: null, t: [], firma: "" });
  const mostrar = !!L && !!runtimeScene.lsExpedicion && runtimeScene.hasLayer("Interfaz") && g.get("Expedicion").getChild("Estado").getAsString() === "EnCurso";
  if (!mostrar) { if (H.dib) H.dib.clear(); H.t.forEach(function (o) { o.hide(true); }); return; }
  if (!H.dib) { H.dib = runtimeScene.createObject("UI_Inv_Dibujo"); H.dib.setLayer("Interfaz"); H.dib.setZOrder(50); }
  const c = L.rapidoCfg(), slots = L.rapidoSlots(), sel = L.rapidoElegida(), mochila = g.get("Expedicion").getChild("Mochila");
  const ui = runtimeScene.getLayer("Interfaz"), X = ui.getCameraX() - game.getGameResolutionWidth() / 2 + c.X, Y = ui.getCameraY() - game.getGameResolutionHeight() / 2 + c.Y;
  const D = H.dib; D.clear();
  const caja = function (x, y, w, h, fill, op, borde, grosor) { D.setFillColor(fill); D.setFillOpacity(op); D.setOutlineSize(grosor || 0); D.setOutlineColor(borde || "0;0;0"); D.drawRectangle(x, y, x + w, y + h); };
  const texto = function (k, s, x, y, tam) {
    let o = H.t[k];
    if (!o) { o = H.t[k] = runtimeScene.createObject("UI_Inv_Texto"); if (!o) return; o.setLayer("Interfaz"); o.setZOrder(52); o.setCharacterSize(tam); }
    o.hide(false);
    if (o.lsS !== s) { o.lsS = s; o.setText(s); }
    o.setPosition(x, y);
  };
  const IN = g.get("ConfigGame").getChild("Input"), TR = g.get("DatosGame").getChild("Textos").getChild("Jugador").getChild("Rapido").toJSObject();
  slots.forEach(function (id, i) {
    const x = X + i * (c.Lado + c.Separacion), q = L.rapidoCantidad(mochila, id), def = id ? L.def(id) : null, es = i === sel;
    caja(x, Y, c.Lado, c.Lado, c.Fondo, 215, es ? c.Seleccion : c.Borde, es ? 3 : 1);
    if (id && q <= 0) caja(x + 1, Y + 1, c.Lado - 2, c.Lado - 2, c.Agotado, 110);
    texto(i * 3, String(i + 1), x + 4, Y + 2, 12);
    texto(i * 3 + 1, def ? (def.Corto || def.Nombre) : "", x + 4, Y + c.Lado / 2 - 6, 12);
    texto(i * 3 + 2, def ? "x" + q : "", x + c.Lado - 30, Y + c.Lado - 17, 13);
  });
  texto(slots.length * 3, "[" + IN.getChild("EtiquetaRapido").getAsString() + "] " + TR.Ciclar + "   [" + IN.getChild("EtiquetaCurar").getAsString() + "] " + TR.Usar, X, Y + c.Lado + 4, 11);
})(runtimeScene);'''
nuevo = copy.deepcopy(ultimo); nuevo["inlineCode"] = js.split("\n")
com = next(e for e in reversed(hud["events"]) if e["type"] == "BuiltinCommonInstructions::Comment")
com2 = copy.deepcopy(com); com2["comment"] = "Uso rapido: 3 casillas con el objeto de cada ranura (Q cambia, E usa)."
hud["events"] += [com2, nuevo]

guardar(p, ruta)
print("fase 28 (bloque 3) aplicada")
