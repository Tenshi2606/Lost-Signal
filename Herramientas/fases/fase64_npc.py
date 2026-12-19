"""Fase 64 (bloque C): dialogo comun de los NPC del Santuario por datos.
- DatosGame.Vendedores.<Id>.Dialogo = { Descripcion, Saludo, Retrato (animacion de UI_Inv_Icono; vacio = nombre), Charla [frases], Opciones [Id | {Id, Requiere[]}] }.
- Catalogo de opciones: DatosGame.Config.NPC.Opciones.<Id> = { Accion: tienda|panel|hablar|salir, Panel (tipo de Config.UI.Paneles), Id (id del panel; por defecto el NPC), Cat }.
  Textos: Textos.NPC.Opciones/Ayudas. Reutiliza la tienda, misiones, modulos, mesa (reparar) y medico; no hay interfaz propia por NPC.
- Panel de lista "npc" (lsComercio v9: filasNPC + fichaNPC): filas = opciones, ficha = retrato, descripcion y saludo/respuesta.
- Al elegir una opcion se cierra el dialogo y se abre el servicio (lsComercio.pedido -> Sis_Comercio -> lsInvUI.pedir). Sin Dialogo: como antes.
Uso: python3 Herramientas/fases/fase64_npc.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
DG = gvar(p, "DatosGame"); CF = child(DG, "Config"); assert child(CF, "NPC") is None, "ya aplicada"
CF["children"].append(V("NPC", {"Opciones": {
    "Comprar": {"Accion": "tienda"}, "Vender": {"Accion": "tienda"},
    "Fabricar": {"Accion": "panel", "Panel": "fabricar", "Id": "Taller"},
    "Reparar": {"Accion": "panel", "Panel": "fabricar", "Id": "Taller", "Cat": "Reparacion"},
    "Curarse": {"Accion": "panel", "Panel": "medico"}, "Misiones": {"Accion": "panel", "Panel": "misiones"},
    "Entregar": {"Accion": "panel", "Panel": "misiones"}, "Modulos": {"Accion": "panel", "Panel": "modulos"},
    "Hablar": {"Accion": "hablar"}, "Salir": {"Accion": "salir"}}}))
setchild(child(child(CF, "UI"), "Paneles"), "npc", {"Lib": "lsComercio", "Filas": "filasNPC", "Vacio": "NPC.Vacio", "Ficha": "fichaNPC"})
OPS = ["Comprar", "Vender", "Fabricar", "Reparar", "Curarse", "Misiones", "Entregar", "Modulos", "Hablar", "Salir"]
ES = {"Opciones": dict(zip(OPS, ["Comprar", "Vender", "Fabricar", "Reparar", "Curarme", "Encargos", "Entregar", "Módulos", "Hablar", "Salir"])),
      "Ayudas": dict(zip(OPS, ["Ver lo que vende", "Venderle objetos de tu mochila o alijo", "Fabricar en la mesa de trabajo", "Reparar armas y chalecos (de pago)",
                               "Consultar tu integridad y repararla (de pago)", "Ver, aceptar y entregar encargos", "Entregar encargos terminados",
                               "Instalar módulos del Santuario", "Charlar un rato", "Despedirse"])),
      "Requiere": "Requiere", "Vacio": "No tiene nada que ofrecer"}
EN = {"Opciones": dict(zip(OPS, ["Buy", "Sell", "Craft", "Repair", "Heal me", "Jobs", "Turn in", "Modules", "Talk", "Leave"])),
      "Ayudas": dict(zip(OPS, ["See what they sell", "Sell items from your backpack or stash", "Craft at the workbench", "Repair weapons and vests (paid)",
                               "Check your integrity and repair it (paid)", "See, accept and turn in jobs", "Turn in finished jobs",
                               "Install Sanctuary modules", "Chat for a while", "Say goodbye"])),
      "Requiere": "Requires", "Vacio": "Nothing to offer"}
TX = child(DG, "Textos"); TR = child(child(child(DG, "Idiomas"), "Traducciones"), "en"); TE = child(TR, "Textos")
TX["children"].append(V("NPC", ES)); TE["children"].append(V("NPC", EN))
DLG = {
  "Armero": (["Comprar", "Vender", "Hablar", "Salir"],
    ("Vende armas, munición y accesorios; compra lo que traigas de eso.", "¿Buscas algo que haga ruido?", ["Limpia el arma después de cada salida.", "Las balas de la Mina se pagan bien."]),
    ("Sells weapons, ammo and attachments; buys those too.", "Looking for something loud?", ["Clean your weapon after every run.", "Ammo from the Mine sells well."])),
  "Chatarrero": (["Comprar", "Vender", "Hablar", "Salir"],
    ("Compra casi cualquier cosa, aunque paga poco.", "Todo vale algo. Poco, pero algo.", ["La chatarra de la Gasolinera es la más fácil.", "No me traigas cosas rotas... bueno, sí."]),
    ("Buys almost anything, but pays little.", "Everything is worth something. Not much, but something.", ["Gas station scrap is the easiest.", "Don't bring me broken stuff... well, do."])),
  "Encargado": (["Misiones", "Hablar", "Salir"],
    ("Reparte los encargos del Santuario y paga al entregarlos.", "Hay trabajo si lo quieres.", ["Los encargos solo cuentan si vuelves vivo.", "Termina uno antes de pedir otro."]),
    ("Hands out the Sanctuary's jobs and pays on delivery.", "There's work if you want it.", ["Jobs only count if you come back alive.", "Finish one before asking for another."])),
  "Ingeniero": (["Modulos", "Hablar", "Salir"],
    ("Instala y mejora los módulos del Santuario.", "Con material y créditos te amplío la base.", ["El Taller abre la reparación y las armas.", "El almacén crece con sus módulos."]),
    ("Installs and upgrades the Sanctuary's modules.", "With materials and credits I can expand the base.", ["The Workshop unlocks repair and weapons.", "The stash grows with its modules."])),
  "Mecanico": (["Comprar", "Vender", "Curarse", "Reparar", "Hablar", "Salir"],
    ("Mecánico y médico del Santuario: vende piezas y kits, y repara tu chasis.", "Vaya abolladuras traes. ¿Te echo un vistazo?", ["Extraer no te arregla: pasa por aquí.", "El daño estructural baja tu máximo hasta que lo repare."]),
    ("Sanctuary mechanic and medic: sells parts and kits, and repairs your chassis.", "Nice dents you've got. Want me to take a look?", ["Extracting doesn't fix you: come see me.", "Structural damage lowers your max until I repair it."]))}
VE = child(DG, "Vendedores"); TVE = child(TR, "Vendedores") or None
if TVE is None: TR["children"].append(V("Vendedores", {})); TVE = child(TR, "Vendedores")
for vid, (ops, (desc, sal, ch), (desc_en, sal_en, ch_en)) in DLG.items():
    v = child(VE, vid); assert v is not None, vid
    v["children"].append(V("Dialogo", {"Descripcion": desc, "Saludo": sal, "Retrato": "", "Charla": ch, "Opciones": ops}))
    tv = child(TVE, vid)
    if tv is None: TVE["children"].append(V(vid, {})); tv = child(TVE, vid)
    tv["children"].append(V("Dialogo", {"Descripcion": desc_en, "Saludo": sal_en, "Charla": ch_en}))

# lsComercio v9: dialogo
parchea("      filasReparacion: function () {",
  ("  if (!game.lsComercio || game.lsComercio.version !== 8) {", "  if (!game.lsComercio || game.lsComercio.version !== 9) {"),
  ("      version: 8,", "      version: 9,"),
  ("      costeTexto: function (t) {",
   "      // ---------- Dialogo de NPC (fase 64): Vendedores.<Id>.Dialogo + Config.NPC.Opciones; panel de lista \"npc\" (id = NPC) ----------\n"
   "      npcResp: {}, npcN: {}, pedido: null,\n"
   "      filasNPC: function (id) {\n"
   "        const v = C.vendedor(id), D = (v && v.Dialogo) || {}, OP = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"NPC\").getChild(\"Opciones\").toJSObject();\n"
   "        const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"NPC\").toJSObject(), PG = game.lsProgreso, MO = game.lsModulos;\n"
   "        return (D.Opciones || []).map(function (o, i) {\n"
   "          const op = typeof o === \"string\" ? { Id: o } : o, def = OP[op.Id] || {}, req = op.Requiere || [], ok = !!def.Accion && (!PG || PG.cumple(req));\n"
   "          const falta = req.map(function (r) { return MO ? MO.nombreReq(r) : r; }).join(\", \");\n"
   "          return { id: id + \"|\" + i, titulo: (T.Ayudas || {})[op.Id] || \"\", lineas: [ok || !req.length ? \"\" : T.Requiere + \": \" + falta, \"\"], boton: (T.Opciones || {})[op.Id] || op.Id, ok: ok,\n"
   "            hacer: function () { return C.opcionNPC(id, op.Id); } };\n"
   "        });\n"
   "      },\n"
   "      opcionNPC: function (id, opId) {\n"
   "        const def = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"NPC\").getChild(\"Opciones\").toJSObject()[opId] || {}, v = C.vendedor(id);\n"
   "        if (def.Accion === \"hablar\") { const ch = (v.Dialogo && v.Dialogo.Charla) || []; C.npcN[id] = ((C.npcN[id] === undefined ? -1 : C.npcN[id]) + 1) % Math.max(1, ch.length); C.npcResp[id] = ch[C.npcN[id]] || \"\"; return \"\"; }\n"
   "        if (def.Accion === \"tienda\") C.pedido = { tienda: id };\n"
   "        else if (def.Accion === \"panel\") C.pedido = { titulo: v.Nombre, menu: { tipo: def.Panel, id: def.Id || id, cat: def.Cat } };\n"
   "        return \"@cerrar\"; // salir, o se cierra el dialogo y Sis_Comercio abre el servicio\n"
   "      },\n"
   "      fichaNPC: function (sel) {\n"
   "        const id = String(sel).split(\"|\")[0], v = C.vendedor(id); if (!v) return null;\n"
   "        const D = v.Dialogo || {}, parte = function (s, n) { const out = []; let l = \"\"; String(s || \"\").split(\" \").forEach(function (w) { if ((l + \" \" + w).trim().length > n) { out.push(l); l = w; } else l = (l + \" \" + w).trim(); }); if (l) out.push(l); return out; };\n"
   "        return { titulo: v.Nombre, lado: parte(\"«\" + (C.npcResp[id] || D.Saludo || \"\") + \"»\", 40).slice(0, 4), lineas: parte(D.Descripcion, 66), imagen: D.Retrato || \"\", sinImagen: v.Nombre };\n"
   "      },\n"
   "      costeTexto: function (t) {"),
  # Sis_Comercio: el servicio elegido se abre al cerrarse el dialogo
  ("  const est = runtimeScene.getVariables().get(\"EstadosGame\");\n  if (est.getChild(\"Pausa\").getAsNumber() === 1) return;",
   "  const abrirTienda = function (id, v) {\n"
   "    const stock = runtimeScene.getVariables().get(\"Tienda\").getChild(\"Stock\");\n"
   "    stock.fromJSObject(C.stock(id));\n"
   "    (runtimeScene.lsInvUI || (runtimeScene.lsInvUI = {})).pedir = { lista: stock, tipo: { w: v.Ancho, h: v.Alto }, titulo: v.Nombre, tienda: id };\n"
   "  };\n"
   "  if (C.pedido) { // opcion elegida en el dialogo del NPC (fase 64)\n"
   "    const q = C.pedido; C.pedido = null;\n"
   "    if (q.tienda) abrirTienda(q.tienda, C.vendedor(q.tienda));\n"
   "    else (runtimeScene.lsInvUI || (runtimeScene.lsInvUI = {})).pedir = { lista: null, tipo: \"\", titulo: q.titulo, menu: q.menu };\n"
   "  }\n"
   "  const est = runtimeScene.getVariables().get(\"EstadosGame\");\n  if (est.getChild(\"Pausa\").getAsNumber() === 1) return;"),
  ("TX.getChild(v.Misiones || v.Modulos ? \"Hablar\" : \"Comerciar\")", "TX.getChild(v.Dialogo || v.Misiones || v.Modulos ? \"Hablar\" : \"Comerciar\")"),
  ("  if (g.get(\"Input\").getChild(\"Interactuar\").getAsNumber() === 1 && g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() === \"Comerciar\" && v.Modulos) {",
   "  if (pulsaF && v.Dialogo) { C.npcResp[id] = \"\"; UI.pedir = { lista: null, tipo: \"\", titulo: v.Nombre, menu: { tipo: \"npc\", id: id } }; return; } // dialogo comun (fase 64)\n"
   "  if (g.get(\"Input\").getChild(\"Interactuar\").getAsNumber() === 1 && g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() === \"Comerciar\" && v.Modulos) {"),
  ("  if (g.get(\"Input\").getChild(\"Interactuar\").getAsNumber() === 1 && g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() === \"Comerciar\") {\n"
   "    const stock = runtimeScene.getVariables().get(\"Tienda\").getChild(\"Stock\");\n"
   "    stock.fromJSObject(C.stock(id));\n"
   "    const U = runtimeScene.lsInvUI || (runtimeScene.lsInvUI = {});\n"
   "    U.pedir = { lista: stock, tipo: { w: v.Ancho, h: v.Alto }, titulo: v.Nombre, tienda: id };\n"
   "  }",
   "  if (pulsaF) abrirTienda(id, v);"))
# ficha generica del panel de lista: lineas opcionales `lado` junto a la imagen, bajo el titulo
parchea("const tirarAlSuelo = function (e) {",
  ("        texto(fi.titulo, LP.x + 178, LP.fy + 12, 16);",
   "        texto(fi.titulo, LP.x + 178, LP.fy + 12, 16);\n        (fi.lado || []).forEach(function (l, j) { texto(l, LP.x + 178, LP.fy + 38 + j * 16, 13); }); // texto corto junto a la imagen (fase 64: saludo del NPC)"))
guardar(p, ruta)
print("fase 64 aplicada")
