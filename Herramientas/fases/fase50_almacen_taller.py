"""Fase 50 (S5): pestanas de categoria en el almacen + estacion Taller (modulo) + reparacion de chalecos de pago (ADR-031/033, D7).
- Almacen: pestanas Todo + una por categoria sobre el alijo; tocar una resalta esa categoria (las demas se atenuan). Una categoria se abre con su modulo
  (Config.Almacen.Desbloqueo {Cat: "Modulo:Nivel"}; sin entrada = siempre abierta). Solo afecta a la vista: los cupos y el contenido no cambian.
- Taller: modulo Taller (nivel 1) + mesa Mesas.Taller {Requiere, Reparar:1} + instancia MesaTrabajo Id Taller en Base_Hub (colocar donde quieras en el editor).
  Municion y Chaleco ligero se fabrican en el Taller. Sin su modulo la mesa sale bloqueada con el motivo.
- Reparacion: Config.Reparacion.CreditosPorPunto; la lista del Taller trae una fila "Reparar" por chaleco danado (equipado, mochila o alijo).
  Se quita la reparacion automatica y gratis de salud.js (Santuario).
lsInv v14 (catAbierta), lsComercio v5 (reparables, filasReparacion, mesa bloqueada).
Uso: python3 Herramientas/fases/fase50_almacen_taller.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
D = gvar(p, "DatosGame"); cfg = child(D, "Config")
assert child(cfg, "Reparacion") is None, "ya aplicada"
# ---------- 1. datos ----------
alm = child(cfg, "Almacen"); setchild(alm, "Desbloqueo", {"Armas": "Armeria:1", "Municion": "DepMunicion:1", "Medicina": "DepMedico:1"})
cfg["children"].insert(next(n for n, c in enumerate(cfg["children"]) if c["name"] == "FeedbackArma"), V("Reparacion", {"CreditosPorPunto": 0.3}))
mods = child(D, "Modulos")
mods["children"].append(V("Taller", {"Orden": 7, "Nombre": "Taller", "Descripcion": "Abre el Taller: municion, chalecos y reparacion de chalecos.",
    "Niveles": [{"Coste": {"Creditos": 250, "Componentes": 2}, "Requiere": [], "Efectos": {}, "Sustituye": []}]}))
mesas = child(D, "Mesas"); mesas["children"].append(V("Taller", {"Nombre": "Taller", "Requiere": ["Taller:1"], "Reparar": 1}))
rec = child(D, "Recetas")
for r in ("Rec_Municion9mm", "Rec_ChalecoLigero"): setchild(child(rec, r), "Banco", "Taller")
TXT = {"Reparar": {"Titulo": "Reparar {nombre}", "Boton": "Reparar", "Falta": "Te faltan creditos", "Hecho": "Reparado: {nombre}"}}
tx = child(D, "Textos"); setchild(tx, "Reparar", TXT["Reparar"])
inv = child(tx, "Inventario"); setchild(inv, "Todo", "Todo"); setchild(inv, "Bloqueada", "Requiere: {mod}")
idi = child(child(child(D, "Idiomas"), "Traducciones"), "en"); txe = child(idi, "Textos")
setchild(txe, "Reparar", {"Titulo": "Repair {nombre}", "Boton": "Repair", "Falta": "Not enough credits", "Hecho": "Repaired: {nombre}"})
inve = child(txe, "Inventario"); setchild(inve, "Todo", "All"); setchild(inve, "Bloqueada", "Requires: {mod}")
setchild(child(idi, "Modulos"), "Taller", {"Nombre": "Workshop", "Descripcion": "Opens the Workshop: ammo, vests and vest repair."})
setchild(child(idi, "Mesas"), "Taller", {"Nombre": "Workshop"})
hub = escena(p, "Base_Hub")
m0 = next(i for i in hub["instances"] if i["name"] == "MesaTrabajo")
m1 = copy.deepcopy(m0); nuevos_uuid(m1); m1["x"] = 432
next(v for v in m1["initialVariables"] if v["name"] == "Id")["value"] = "Taller"
hub["instances"].insert(hub["instances"].index(m0) + 1, m1)
# ---------- 2. lsInv v14: categoria abierta ----------
parchea("// Sis_Objetos", ("game.lsInv.version === 13", "game.lsInv.version === 14"), ("    version: 13,", "    version: 14,"),
  ("    usado: function (lista, cat) {",
   "    // Una categoria se abre con su modulo (Config.Almacen.Desbloqueo): solo cambia la pestana, no los cupos ni el contenido\n"
   "    catAbierta: function (cat) { const d = L.almacenCfg().Desbloqueo || {}; return !d[cat] || !game.lsProgreso || game.lsProgreso.cumple([d[cat]]); },\n"
   "    usado: function (lista, cat) {"))
# ---------- 3. lsComercio v5: reparacion y mesa bloqueada ----------
REP = r"""      // ---------- Reparacion de chalecos (D7, ADR-033): equipado, mochila y alijo; precio = puntos que faltan x Config.Reparacion.CreditosPorPunto ----------
      reparables: function () {
        const pf = G().get("Perfil"), R = game.lsRobot, r = [], A = R && R.armadura(pf);
        if (A && A.dur < A.max) r.push({ nombre: A.def.Nombre, dur: A.dur, max: A.max, poner: function () { A.v.getChild("Estado").getChild("Durabilidad").setNumber(A.max); } });
        ["Mochila", "Alijo"].forEach(function (k) {
          const v = pf.getChild(k);
          (v.toJSObject() || []).forEach(function (e, i) {
            const d = L.def(e.ItemId); if (!d || !(d.DurabilidadMax > 0)) return;
            const dur = e.Estado && typeof e.Estado.Durabilidad === "number" ? e.Estado.Durabilidad : d.DurabilidadMax;
            if (dur < d.DurabilidadMax) r.push({ nombre: d.Nombre, dur: dur, max: d.DurabilidadMax, poner: function () { const l = v.toJSObject(); l[i].Estado = Object.assign({}, l[i].Estado, { Durabilidad: d.DurabilidadMax }); v.fromJSObject(l); } });
          });
        });
        return r;
      },
      filasReparacion: function () {
        const T = G().get("DatosGame").getChild("Textos").getChild("Reparar"), t = function (k) { return T.getChild(k).getAsString(); };
        const ppp = G().get("DatosGame").getChild("Config").getChild("Reparacion").getChild("CreditosPorPunto").getAsNumber();
        return C.reparables().map(function (x, i) {
          const pago = { Precio: Math.ceil((x.max - x.dur) * ppp), Coste: {} }, ok = C.puedePagar(pago);
          return { id: "rep" + i, titulo: t("Titulo").replace("{nombre}", x.nombre) + "  " + Math.ceil(x.dur) + "/" + x.max, lineas: [C.costeTexto(pago), ""], boton: ok ? t("Boton") : t("Falta"), ok: ok,
            hacer: function () { if (!C.pagar(pago)) return t("Falta"); x.poner(); return t("Hecho").replace("{nombre}", x.nombre); } };
        });
      },
"""
parchea("// Sis_Comercio", ("game.lsComercio.version !== 4", "game.lsComercio.version !== 5"), ("      version: 4,", "      version: 5,"),
  ("      filasMesa: function (mesaId) {\n        const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Fabricar\"), t = function (k) { return T.getChild(k).getAsString(); };\n",
   "      filasMesa: function (mesaId) {\n        const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Fabricar\"), t = function (k) { return T.getChild(k).getAsString(); };\n"
   "        const md = C.mesa(mesaId); // estacion sin su modulo: una sola fila bloqueada con el motivo\n"
   "        if (md && game.lsProgreso && !game.lsProgreso.cumple(md.Requiere)) return [{ id: \"bloq\", titulo: md.Nombre, lineas: [t(\"Requiere\") + \" \" + (md.Requiere || []).map(function (r) { return game.lsModulos ? game.lsModulos.nombreReq(r) : r; }).join(\", \"), \"\"], boton: t(\"Bloqueada\"), ok: false, hacer: null }];\n"),
  ("        return C.recetas(mesaId).map(function (rid) {", "        const filas = C.recetas(mesaId).map(function (rid) {"),
  ("      costeTexto: function (t) {", REP + "      costeTexto: function (t) {"))
# el cierre de filasMesa: justo antes de reparables
parchea("// Sis_Comercio", ("        });\n      },\n      // ---------- Reparacion de chalecos", "        });\n        return md && md.Reparar ? filas.concat(C.filasReparacion()) : filas;\n      },\n      // ---------- Reparacion de chalecos"))
# ---------- 4. salud.js: se quita la reparacion automatica y gratis ----------
parchea("    const A = R.armadura(raiz);\n    if (A && A.dur < A.max)",
  ("    max = act = R.maxima(raiz, 0);\n    const A = R.armadura(raiz);\n    if (A && A.dur < A.max) A.v.getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(A.max);\n",
   "    max = act = R.maxima(raiz, 0); // el chaleco ya no se repara solo: es un servicio de pago del Taller (lsComercio.filasReparacion)\n"))
# ---------- 5. interfaz: pestanas del almacen ----------
parchea("// Sis_Inventario (interfaz)",
  ("pag: 0, botones: [], drag: null, sucio: true, mAntes: true, dAntes: true });", "pag: 0, cat: \"\", botones: [], drag: null, sucio: true, mAntes: true, dAntes: true });"),
  ("  // Panel de lista: botones de cada fila y paginas\n  U.botones = [];\n",
   "  // Pestanas del almacen (Todo + categorias): tocar una resalta esa categoria; una cerrada pide su modulo\n"
   "  U.pest = [];\n"
   "  const pAl = paneles.find(function (p) { return p.tipo === \"Alijo\" && !p.tienda && !p.slot; });\n"
   "  if (pAl) {\n"
   "    const cats = [\"\"].concat(L.almacenCfg().Orden), w = Math.floor(pAl.w * C / cats.length);\n"
   "    cats.forEach(function (c, i) { U.pest.push({ x: pAl.x + i * w, y: pAl.y - 15, w: w - 2, h: 14, cat: c, ok: c === \"\" || L.catAbierta(c) }); });\n"
   "    const t = pulsa && !U.drag ? U.pest.find(function (k) { return dentro(k, k.w, k.h); }) : null;\n"
   "    if (t && t.ok && U.cat !== t.cat) { U.cat = t.cat; U.sucio = true; }\n"
   "    else if (t && !t.ok) L.aviso(runtimeScene, tx(\"Bloqueada\").replace(\"{mod}\", game.lsModulos ? game.lsModulos.nombreReq(L.almacenCfg().Desbloqueo[t.cat]) : t.cat), 2);\n"
   "  }\n"
   "  // Panel de lista: botones de cada fila y paginas\n  U.botones = [];\n"),
  ("    items(p).forEach(function (r) { rect(r.x + 1, r.y + 1, r.w - 2, r.h - 2, color(L.def(r.e.ItemId)), 190, itemBajo",
   "    items(p).forEach(function (r) { rect(r.x + 1, r.y + 1, r.w - 2, r.h - 2, color(L.def(r.e.ItemId)), U.cat && p.tipo === \"Alijo\" && !p.tienda && L.categoria(r.e.ItemId) !== U.cat ? 50 : 190, itemBajo"),
  ("  if (filas) {\n    rect(LP.x - 6, LP.y - 6,", "  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat ? \"70;120;190\" : k.ok ? \"50;50;60\" : \"36;36;40\", 255, \"90;90;100\"); });\n  if (filas) {\n    rect(LP.x - 6, LP.y - 6,"),
  ("      if (p.tipo === \"Alijo\" && !p.tienda) { const A = p.v.toJSObject(); texto(L.almacenCfg().Orden.map(function (c) { return tx(\"Cat\" + c) + \" \" + L.usado(A, c) + \"/\" + L.cupo(c); }).join(\"  \"), p.x, p.y - 13, 10); }\n",
   "      if (p.tipo === \"Alijo\" && !p.tienda) { const A = p.v.toJSObject(); U.pest.forEach(function (k) { texto(k.cat === \"\" ? tx(\"Todo\") : tx(\"Cat\" + k.cat) + \" \" + L.usado(A, k.cat) + \"/\" + L.cupo(k.cat), k.x + 3, k.y + 1, 10); }); }\n"),
  ("      lista.forEach(dibujarItem);", "      lista.filter(function (r) { return !U.cat || p.tipo !== \"Alijo\" || p.tienda || L.categoria(r.e.ItemId) === U.cat; }).forEach(dibujarItem);"))
guardar_validado(p, ruta); open(ruta, "a").write("\n")
print("fase 50 aplicada")
