"""Fase 52 (S6, ADR-034): indice de mapas generado + centro de expediciones.
- Mapas.<Id>.Ficha (generada por Herramientas/indice_mapas.py; val/mapa.py comprueba su Firma) + Mapas.<Id>.Peligro (1-3, a mano).
- Textos.Expediciones (+ ingles): textos del panel y Nombre/Descripcion de cada mapa.
- lsExpediciones v1 (Sis_Objetos, nuevo: el Santuario no incluye Sis_Expedicion/lsMapa): filas() para el panel de lista y partirA.
- TV_MapaSelector (F) abre el panel "expediciones" en vez del selector antiguo (el grupo "Selector Mapas System" queda DESACTIVADO, no borrado).
  Partir = la misma transicion del selector antiguo (la hace Sis_Comercio, que tiene la escena).
Uso: python3 Herramientas/fases/fase52_expediciones.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
import indice_mapas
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
DG = gvar(p, "DatosGame"); M = child(DG, "Mapas"); TX = child(DG, "Textos")
assert child(TX, "Expediciones") is None, "ya aplicada"
# ---------- 1. datos ----------
D = to_py(DG)
for m, pel in (("Gasolinera", 1), ("Mina", 2)):
    setchild(child(M, m), "Peligro", pel)
    setchild(child(M, m), "Ficha", indice_mapas.ficha(p, D, m))
es = {"Usar": "Expediciones", "Peligro": "Peligro", "Enemigos": "Enemigos", "Cajas": "Cajas", "Salidas": "Salidas", "Jefe": "Jefe", "Partir": "Partir", "Bloqueada": "Bloqueado", "Requiere": "Requiere",
      "Mapas": {"Gasolinera": {"Nombre": "Gasolinera", "Descripcion": "Estacion abandonada junto a la carretera. Zona de inicio."},
                "Mina": {"Nombre": "Mina", "Descripcion": "Galerias profundas: mas botin y mas peligro."}}}
en = {"Usar": "Expeditions", "Peligro": "Danger", "Enemigos": "Enemies", "Cajas": "Crates", "Salidas": "Exits", "Jefe": "Boss", "Partir": "Depart", "Bloqueada": "Locked", "Requiere": "Requires",
      "Mapas": {"Gasolinera": {"Descripcion": "Abandoned gas station by the road. Starting area."}, "Mina": {"Descripcion": "Deep tunnels: more loot, more danger."}}}
TX["children"].append(V("Expediciones", es))
TXen = child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"); TXen["children"].append(V("Expediciones", en))
# ---------- 2. lsExpediciones v1 (Sis_Objetos, despues de lsModulos: el Santuario no incluye Sis_Expedicion, donde vive lsMapa) ----------
CODIGO = r"""// Centro de expediciones (Sis_Objetos, ADR-034): libreria game.lsExpediciones. Datos: DatosGame.Mapas.<Id> { Escena, Peligro, Requiere, Ficha (indice_mapas.py), Jefes }, DatosGame.Textos.Expediciones.
// filas() -> filas del panel de lista del inventario { id, titulo, lineas[], boton, ok, hacer() }. Partir deja la escena en partirA y Sis_Comercio (que tiene la escena) hace la transicion.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsExpediciones && game.lsExpediciones.version === 1) return;
  const G = function () { return game.getVariables(); };
  game.lsExpediciones = {
    version: 1,
    partirA: "",
    filas: function () {
      const DGv = G().get("DatosGame"), T = DGv.getChild("Textos").getChild("Expediciones"), t = function (k) { return T.getChild(k).getAsString(); };
      const Mp = DGv.getChild("Mapas").toJSObject(), Tm = T.getChild("Mapas").toJSObject();
      const suma = function (o) { return Object.keys(o || {}).reduce(function (s, k) { return s + o[k]; }, 0); };
      return Object.keys(Mp).map(function (id) {
        const m = Mp[id], f = m.Ficha || {}, x = Tm[id] || {};
        const jefe = (m.Jefes || []).reduce(function (s, j) { return Math.max(s, j.Chance); }, 0);
        const fila = { id: id, titulo: (x.Nombre || id) + "   " + t("Peligro") + " " + (m.Peligro || 1) + "/3", lineas: [x.Descripcion || "", ""], boton: t("Partir"), ok: true, hacer: null };
        if (game.lsProgreso && !game.lsProgreso.cumple(m.Requiere)) { fila.ok = false; fila.boton = t("Bloqueada"); fila.lineas[1] = t("Requiere") + " " + (m.Requiere || []).map(game.lsInv.nombre).join(", "); return fila; }
        fila.lineas[1] = t("Enemigos") + " " + (suma(f.Enemigos) + (f.Zonas || []).reduce(function (s, z) { return s + z.Cantidad; }, 0)) + "  " + t("Cajas") + " " + suma(f.Cajas) + "  " + t("Salidas") + " " + (f.Extracciones || []).length + (jefe ? "  " + t("Jefe") + " " + Math.round(jefe * 100) + "%" : "");
        fila.hacer = function () { game.lsExpediciones.partirA = m.Escena; return "@cerrar"; };
        return fila;
      });
    }
  };
})(runtimeScene);"""
import copy
def inserta(evs):
    for i, e in enumerate(evs):
        if "inlineCode" in e and "game.lsModulos = " in "\n".join(e["inlineCode"]):
            n = copy.deepcopy(e); n["inlineCode"] = CODIGO.split("\n"); evs.insert(i + 1, n); return True
        if inserta(e.get("events", [])): return True
assert inserta(next(x for x in p["externalEvents"] if x["name"] == "Sis_Objetos")["events"])
# ---------- 3. panel de lista: tipo "expediciones" y cierre al partir ----------
parchea('const MN = U.menu ? (U.menu.tipo === "fabricar"',
  ('const MN = U.menu ? (U.menu.tipo === "fabricar" ? game.lsComercio : U.menu.tipo === "modulos" ? game.lsModulos : game.lsMisiones) : null;',
   'const MN = U.menu ? (U.menu.tipo === "fabricar" ? game.lsComercio : U.menu.tipo === "modulos" ? game.lsModulos : U.menu.tipo === "expediciones" ? game.lsExpediciones : game.lsMisiones) : null;'),
  ('const msg = b.fila.hacer(); if (msg) L.aviso(runtimeScene, msg, 3); U.sucio = true;',
   'const msg = b.fila.hacer(); if (msg === "@cerrar") cerrar(); else { if (msg) L.aviso(runtimeScene, msg, 3); U.sucio = true; }'))
# ---------- 4. Sis_Comercio: TV_MapaSelector abre el panel; Partir hace la transicion ----------
parchea("Sis_Comercio (Santuario): libreria",
  ("  if (!P || !player || runtimeScene.lsExpedicion) return;\n", """  if (!P || !player || runtimeScene.lsExpedicion) return;
  if (game.lsExpediciones && game.lsExpediciones.partirA) { // Partir (centro de expediciones): la misma transicion que el selector antiguo
    const esc = game.lsExpediciones.partirA, gv = G(); game.lsExpediciones.partirA = "";
    gv.get("Partida").getChild("Actual").getChild("EscenaBase").setString("Base_Hub");
    gv.get("ConfigGame").getChild("Transicion").getChild("TransicionDestino").setString(esc);
    gv.get("ConfigGame").getChild("Transicion").getChild("Espera").setNumber(0.6);
    runtimeScene.getVariables().get("UI").getChild("Transiciones").getChild("TransicionEstado").setNumber(1);
    return;
  }
"""),
  ("  if (mesa) { // mesa de trabajo", """  let tv = null; // centro de expediciones: la tele del selector de mapas
  if (game.lsExpediciones) (runtimeScene.getObjects("TV_MapaSelector") || []).forEach(function (o) {
    const d = Math.hypot(o.getCenterXInScene() - px, o.getCenterYInScene() - py);
    if (d < dmin) { dmin = d; tv = o; mesa = null; mejor = null; }
  });
  if (tv) {
    const ETQt = g.get("ConfigGame").getChild("Input").getChild("EtiquetaInteractuar").getAsString(), TXe = g.get("DatosGame").getChild("Textos").getChild("Expediciones");
    P.proponer("Comerciar", dmin, "[color=#ffdd00][b]［" + ETQt + "］[/b][/color] [color=#00ccff]" + TXe.getChild("Usar").getAsString() + "[/color]");
    if (pulsaF) UI.pedir = { lista: null, tipo: "", titulo: TXe.getChild("Usar").getAsString(), menu: { tipo: "expediciones", id: "" } };
    return;
  }
  if (mesa) { // mesa de trabajo"""))
# ---------- 5. selector antiguo desactivado ----------
def grupo(evs):
    for e in evs:
        if e.get("name") == "Selector Mapas System": return e
        r = grupo(e.get("events", []))
        if r: return r
sel = grupo(escena(p, "Base_Hub")["events"]); assert sel and not sel.get("disabled")
sel["disabled"] = True
guardar_validado(p, ruta)
