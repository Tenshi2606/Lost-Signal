"""Fase 41: mesa de trabajo con interfaz propia de fabricacion, lista de misiones en el NPC, precios en la tienda y doble toque (movil).
- DatosGame.Mesas.<Id> {Nombre}; objeto MesaTrabajo (Santuario, variable Id). Recetas.Banco = Id de mesa. El vendedor Fabricador desaparece (su sitio = la mesa).
- lsComercio v4: mesa, receta, recetas, fabricar, filasMesa (el stock de las tiendas ya no lleva recetas).
- lsMisiones v2: filas(npc) (aceptar / entregar desde la lista).
- Sis_Inventario: panel de lista generico (U.menu = {tipo: fabricar|misiones, id}) a la derecha, con botones grandes y paginas; doble toque = mover rapido.
Uso: python3 fase41_mesa_misiones.py Lost_Signal_Extraction.json"""
import sys, os, copy, uuid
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
    t = "\n".join(cand[0]["inlineCode"]); assert t.count(viejo) == 1, (marca, viejo[:80], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")

# ================= lsComercio v4 =================
COM = "// Sis_Comercio (Santuario)"
parchea(COM, "game.lsComercio.version !== 3", "game.lsComercio.version !== 4")
parchea(COM, "      version: 3,\n", "      version: 4,\n")
parchea(COM, "//   Fabricacion: DatosGame.Recetas.<Id> { Resultado, Cantidad, Coste { ItemId: n, Creditos: n }, Banco = Id de vendedor, Requiere [mejoras] }: se anaden a su Vende.\n",
 "//   Fabricacion: DatosGame.Recetas.<Id> { Resultado, Cantidad, Coste { ItemId: n, Creditos: n }, Banco = Id de mesa, Requiere [mejoras] }.\n"
 "//     Mesas: DatosGame.Mesas.<Id> { Nombre } + instancia de MesaTrabajo con variable Id. F abre su lista de recetas (panel de lista del inventario).\n")
parchea(COM, "        const R = G().get(\"DatosGame\").getChild(\"Recetas\").toJSObject(); // fabricar = comprar con materiales (inmediato)\n"
 "        const recetas = Object.keys(R).filter(function (k) { return R[k].Banco === id; }).map(function (k) {\n"
 "          const c = Object.assign({}, R[k].Coste), cr = c.Creditos || 0; delete c.Creditos;\n"
 "          return { ItemId: R[k].Resultado, Cantidad: R[k].Cantidad || 1, Precio: cr, Coste: c, Requiere: R[k].Requiere };\n"
 "        });\n"
 "        (v.Vende || []).concat(recetas).forEach(function (o) {\n",
 "        (v.Vende || []).forEach(function (o) {\n")
parchea(COM, "      costeTexto: function (t) {",
 r'''      // ---------- Fabricacion (mesas) ----------
      mesa: function (id) { const m = G().get("DatosGame").getChild("Mesas"); return id && m.hasChild(id) ? m.getChild(id).toJSObject() : null; },
      receta: function (rid) { const R = G().get("DatosGame").getChild("Recetas"); return R.hasChild(rid) ? R.getChild(rid).toJSObject() : null; },
      recetas: function (mesaId) { const R = G().get("DatosGame").getChild("Recetas").toJSObject() || {}; return Object.keys(R).filter(function (k) { return R[k].Banco === mesaId; }); },
      pagoReceta: function (r) { const c = Object.assign({}, r.Coste), cr = c.Creditos || 0; delete c.Creditos; return { Precio: cr, Coste: c }; },
      // Fabrica al momento: el resultado va a la mochila y, si no cabe, al alijo. Si no cabe en ninguno no se cobra. Devuelve la clave de texto del resultado.
      fabricar: function (rid) {
        const r = C.receta(rid), PG = game.lsProgreso, pf = G().get("Perfil");
        if (!r) return "Error";
        if (PG && !PG.cumple(r.Requiere)) return "Bloqueada";
        const t = C.pagoReceta(r);
        if (!C.puedePagar(t)) return "Falta";
        let donde = "Hecho";
        const m = pf.getChild("Mochila"), m0 = m.toJSObject();
        if (L.meter(m, L.nueva(r.Resultado, r.Cantidad || 1), "Mochila") > 0) {
          m.fromJSObject(m0);
          const a = pf.getChild("Alijo"), a0 = a.toJSObject();
          if (L.meter(a, L.nueva(r.Resultado, r.Cantidad || 1), "Alijo") > 0) { a.fromJSObject(a0); return "SinSitio"; }
          donde = "HechoAlijo";
        }
        C.pagar(t);
        return donde;
      },
      // Filas para el panel de lista: { id, titulo, lineas[], boton, ok, hacer() -> texto del aviso }
      filasMesa: function (mesaId) {
        const T = G().get("DatosGame").getChild("Textos").getChild("Fabricar"), t = function (k) { return T.getChild(k).getAsString(); };
        const PG = game.lsProgreso, moneda = G().get("DatosGame").getChild("Economia").getChild("Moneda").getAsString();
        return C.recetas(mesaId).map(function (rid) {
          const r = C.receta(rid), pago = C.pagoReceta(r), d = L.def(r.Resultado) || {};
          const n = r.Cantidad || 1, nombre = L.nombre(r.Resultado) + (n > 1 ? " x" + n : "");
          const bloq = PG && !PG.cumple(r.Requiere);
          const mat = Object.keys(pago.Coste).map(function (k) { return L.nombre(k) + " " + C.materiales(k) + "/" + pago.Coste[k]; });
          if (pago.Precio) mat.push(moneda + " " + C.creditos().getAsNumber() + "/" + pago.Precio);
          const ok = !bloq && C.puedePagar(pago);
          return { id: rid, titulo: nombre, lineas: [bloq ? t("Requiere") + " " + (r.Requiere || []).map(L.nombre).join(", ") : mat.join("   "), d.Descripcion || ""],
            boton: bloq ? t("Bloqueada") : ok ? t("Fabricar") : t("Falta"), ok: ok,
            hacer: function () { const k = C.fabricar(rid); return (T.hasChild(k) ? t(k) : k).replace("{nombre}", nombre); } };
        });
      },
      costeTexto: function (t) {''')
# Interaccion: mesas y NPC de misiones abren el panel de lista
parchea(COM, "  const vend = runtimeScene.getObjects(\"Vendedor\");\n", "  const vend = runtimeScene.getObjects(\"Vendedor\"), mesas = runtimeScene.getObjects(\"MesaTrabajo\") || [];\n")
parchea(COM, "  if (!mejor) return;\n  const id = mejor.getVariables().get(\"Id\").getAsString(), v = C.vendedor(id);\n",
 r'''  let mesa = null;
  mesas.forEach(function (o) {
    const d = Math.hypot(o.getCenterXInScene() - px, o.getCenterYInScene() - py);
    if (d < dmin && C.mesa(o.getVariables().get("Id").getAsString())) { dmin = d; mesa = o; }
  });
  const UI = runtimeScene.lsInvUI || (runtimeScene.lsInvUI = {});
  const pulsaF = g.get("Input").getChild("Interactuar").getAsNumber() === 1 && g.get("Interaccion").getChild("Tipo").getAsString() === "Comerciar";
  if (mesa) { // mesa de trabajo: su propia interfaz de fabricacion (panel de lista del inventario)
    const mid = mesa.getVariables().get("Id").getAsString(), md = C.mesa(mid);
    const ETQm = g.get("ConfigGame").getChild("Input").getChild("EtiquetaInteractuar").getAsString();
    P.proponer("Comerciar", dmin, "[color=#ffdd00][b]［" + ETQm + "］[/b][/color] [color=#00ccff]" + g.get("DatosGame").getChild("Textos").getChild("Fabricar").getChild("Usar").getAsString() + "[/color] " + md.Nombre);
    if (pulsaF) UI.pedir = { lista: null, tipo: "", titulo: md.Nombre, menu: { tipo: "fabricar", id: mid } };
    return;
  }
  if (!mejor) return;
  const id = mejor.getVariables().get("Id").getAsString(), v = C.vendedor(id);
''')
parchea(COM, "    if (game.lsMisiones) game.lsMisiones.hablar(runtimeScene, id);\n",
 "    if (game.lsMisiones) UI.pedir = { lista: null, tipo: \"\", titulo: v.Nombre, menu: { tipo: \"misiones\", id: id } }; // lista de encargos\n")

# ================= lsMisiones v2: filas =================
MIS = "// Misiones (Sis_Objetos)"
parchea(MIS, "game.lsMisiones.version === 1", "game.lsMisiones.version === 2")
parchea(MIS, "    version: 1,\n", "    version: 2,\n")
parchea(MIS, "    // F ante un vendedor con Misiones: entrega la primera completa, si no acepta la primera libre\n",
 r'''    // Lista de encargos de un NPC para el panel de lista del inventario: { id, titulo, lineas[], boton, ok, hacer() -> aviso }
    filas: function (npc) {
      const T = D().getChild("Textos").getChild("Misiones"), t = function (k) { return T.getChild(k).getAsString(); }, L = game.lsInv;
      const v = D().getChild("Vendedores"), ids = v.hasChild(npc) && v.getChild(npc).hasChild("Misiones") ? v.getChild(npc).getChild("Misiones").toJSObject() || [] : [];
      const moneda = D().getChild("Economia").getChild("Moneda").getAsString();
      return ids.filter(function (id) { return M.def(id); }).map(function (id) {
        const m = M.def(id), r = m.Recompensa || {}, activa = M.activas().indexOf(id) >= 0;
        const premio = t("Recompensa") + " " + [r.Creditos ? r.Creditos + " " + moneda : ""].concat((r.Items || []).map(function (it) { return L.nombre(it.ItemId) + (it.Cantidad > 1 ? " x" + it.Cantidad : ""); })).filter(Boolean).join(", ");
        const objetivos = m.Objetivos.map(function (o, i) { return M.texto(id, i); }).join("   ");
        const f = { id: id, titulo: m.Nombre, lineas: [activa ? objetivos : (m.Texto || objetivos), premio], boton: "", ok: false, hacer: null };
        if (M.hecha(id)) { f.boton = t("Hecha"); f.lineas = [m.Texto || "", premio]; }
        else if (activa && M.completa(id)) { f.boton = t("Entregar"); f.ok = true; f.hacer = function () { M.entregar(id); return t("Entregada").replace("{nombre}", m.Nombre).replace("{creditos}", String(r.Creditos || 0)); }; }
        else if (activa) f.boton = t("BotonEnCurso");
        else if (game.lsProgreso && !game.lsProgreso.cumple(m.Requiere)) { f.boton = t("Bloqueada"); f.lineas[1] = t("Requiere") + " " + (m.Requiere || []).map(L.nombre).join(", "); }
        else if (M.activas().length >= M.max()) f.boton = t("Maximo").replace("{n}", String(M.max()));
        else { f.boton = t("Aceptar"); f.ok = true; f.hacer = function () { return M.aceptar(id) ? t("Aceptada").replace("{nombre}", m.Nombre).replace("{texto}", m.Texto || "") : t("Lleno"); }; }
        return f;
      });
    },
    // Atajo sin interfaz (lo usan las pruebas): entrega la primera completa del NPC, si no acepta la primera libre
''')

# ================= Sis_Inventario: panel de lista, doble toque, precios =================
INV = "// Sis_Inventario (interfaz)"
parchea(INV, "// shortcut: sin rotar objetos ni dividir pilas; anadirlo cuando el juego lo necesite.\n",
 "// Panel de lista (U.menu = { tipo: fabricar|misiones, id }): filas con boton grande (mesas de trabajo, encargos). Las filas las dan lsComercio.filasMesa / lsMisiones.filas.\n"
 "// Doble toque/clic sobre un objeto = mover rapido (lo mismo que clic derecho; pensado para movil).\n"
 "// shortcut: sin rotar objetos ni dividir pilas; anadirlo cuando el juego lo necesite.\n")
parchea(INV, "  const abrir = function (lista, tipo, titulo, tienda) {\n    Object.assign(U, { abierto: true, otro: lista, otroTipo: tipo, otroTitulo: titulo, tienda: tienda || null,",
 "  const abrir = function (lista, tipo, titulo, tienda, menu) {\n    Object.assign(U, { abierto: true, otro: lista, otroTipo: tipo, otroTitulo: titulo, tienda: tienda || null, menu: menu || null, pag: 0, botones: [],")
parchea(INV, "    Object.assign(U, { abierto: false, otro: null, tienda: null, drag: null, soltarUIA: true });",
 "    Object.assign(U, { abierto: false, otro: null, tienda: null, menu: null, drag: null, soltarUIA: true });")
parchea(INV, "abrir(p.lista, p.tipo, p.titulo, p.tienda); }", "abrir(p.lista, p.tipo, p.titulo, p.tienda, p.menu); }")
# filas del menu (antes de la firma para redibujar textos si cambian)
parchea(INV, "  const creditos = perfil.getChild(\"Creditos\").getAsNumber(), moneda",
 r'''  const MN = U.menu ? (U.menu.tipo === "fabricar" ? game.lsComercio : game.lsMisiones) : null;
  const filas = MN ? (U.menu.tipo === "fabricar" ? MN.filasMesa(U.menu.id) : MN.filas(U.menu.id)) : null;
  const TF = g.get("DatosGame").getChild("Textos").getChild("Fabricar");
  const LP = { w: 470, h: 68, gap: 6 }; // panel de lista: filas grandes (raton y dedo)
  LP.x = ox + W - 40 - LP.w; LP.y = oy + 70; LP.n = Math.max(1, Math.floor((H - 70 - 150) / (LP.h + LP.gap)));
  if (filas) U.pag = Math.max(0, Math.min(U.pag || 0, Math.ceil(filas.length / LP.n) - 1));
  const visibles = filas ? filas.slice(U.pag * LP.n, U.pag * LP.n + LP.n) : [];
  const creditos = perfil.getChild("Creditos").getAsNumber(), moneda''')
parchea(INV, "(armaSel ? armaSel.uid + JSON.stringify((armaSel.Estado && armaSel.Estado.Piezas) || {}) : \"\");",
 "(armaSel ? armaSel.uid + JSON.stringify((armaSel.Estado && armaSel.Estado.Piezas) || {}) : \"\") + \"|\" + (filas ? (U.pag || 0) + JSON.stringify(visibles.map(function (f) { return [f.titulo, f.lineas, f.boton, f.ok]; })) : \"\");")
# raton: quick move como funcion; doble toque; botones de lista
parchea(INV, "  else if (pulsaDer && !U.drag && itemBajo && puedeSacar(panelBajo)) {\n    const p = panelBajo, e = itemBajo.e;\n",
 "  const moverRapido = function (p, e) {\n")
parchea(INV, "      if (resto > 0) { e.Cantidad = resto; devolver({ e: e, v: p.v, slot: !!p.slot }); }\n      U.sucio = true;\n    }\n  }\n",
 "      if (resto > 0) { e.Cantidad = resto; devolver({ e: e, v: p.v, slot: !!p.slot }); }\n      U.sucio = true;\n    }\n  };\n"
 "  if (!CO && pulsaDer && !U.drag && itemBajo && puedeSacar(panelBajo)) moverRapido(panelBajo, itemBajo.e);\n")
# el bloque de compra/venta por clic derecho pasa a funcion reutilizable por el doble toque
parchea(INV, "  if (CO && pulsaDer && !U.drag && itemBajo && puedeSacar(panelBajo)) {\n    const p = panelBajo, e = itemBajo.e;\n    if (p.tienda)",
 "  const rapidoTienda = function (p, e) {\n    if (p.tienda)")
parchea(INV, "      vender(e, { e: e, v: p.v, slot: !!p.slot });\n    }\n    U.sucio = true;\n  }\n",
 "      vender(e, { e: e, v: p.v, slot: !!p.slot });\n    }\n    U.sucio = true;\n  };\n"
 "  if (CO && pulsaDer && !U.drag && itemBajo && puedeSacar(panelBajo)) rapidoTienda(panelBajo, itemBajo.e);\n")
parchea(INV, "  if (pulsa && !U.drag && itemBajo && puedeSacar(panelBajo)) {\n    const p = panelBajo;\n",
 "  if (pulsa && !U.drag && itemBajo && puedeSacar(panelBajo)) {\n    const p = panelBajo;\n    U.toque = { uid: itemBajo.e.uid, x: mx, y: my };\n")
parchea(INV, "    else if (!(dest.ok && dest.hacer())) devolver(d);\n  }\n",
 r'''    else if (!(dest.ok && dest.hacer())) devolver(d);
    // Doble toque (sin mover): mover rapido el objeto, como el clic derecho
    if (U.toque && Math.hypot(mx - U.toque.x, my - U.toque.y) < 8) {
      const ahora = performance.now(), uid = U.toque.uid;
      if (U.ultToque && U.ultToque.uid === uid && ahora - U.ultToque.t < 350) {
        U.ultToque = null;
        const pB = paneles.find(function (q) { return dentro(q, q.w * C, q.h * C); });
        const iB = pB ? items(pB).find(function (r) { return dentro(r, r.w, r.h); }) : null;
        if (iB && puedeSacar(pB)) { if (CO) rapidoTienda(pB, iB.e); else moverRapido(pB, iB.e); }
      } else U.ultToque = { uid: uid, t: ahora };
    }
    U.toque = null;
  }
  // Panel de lista: botones de cada fila y paginas
  U.botones = [];
  if (filas) {
    visibles.forEach(function (f, i) { const y = LP.y + i * (LP.h + LP.gap); U.botones.push({ x: LP.x + LP.w - 140, y: y + LP.h / 2 - 20, w: 128, h: 40, ok: f.ok, fila: f }); });
    if (U.pag > 0) U.botones.push({ x: LP.x + LP.w - 110, y: LP.y - 40, w: 50, h: 32, ok: true, pagina: -1 });
    if ((U.pag + 1) * LP.n < filas.length) U.botones.push({ x: LP.x + LP.w - 54, y: LP.y - 40, w: 50, h: 32, ok: true, pagina: 1 });
    const b = pulsa && !U.drag ? U.botones.find(function (k) { return dentro(k, k.w, k.h); }) : null;
    if (b && b.pagina) { U.pag += b.pagina; U.sucio = true; }
    else if (b && b.ok && b.fila.hacer) { const msg = b.fila.hacer(); if (msg) L.aviso(runtimeScene, msg, 3); U.sucio = true; }
  }
''')
# dibujo del panel de lista
parchea(INV, "  if (robot) {\n    const b = robot, base = Math.max(1, RO.maxima(raiz, 0))",
 r'''  if (filas) {
    rect(LP.x - 6, LP.y - 6, LP.w + 12, LP.n * (LP.h + LP.gap) + 4, "16;16;20", 225, "90;90;100");
    visibles.forEach(function (f, i) { const y = LP.y + i * (LP.h + LP.gap); rect(LP.x, y, LP.w, LP.h, "34;34;40", 255, "60;60;70"); });
    U.botones.forEach(function (k) { const sobre = dentro(k, k.w, k.h); rect(k.x, k.y, k.w, k.h, k.ok ? (sobre ? "80;190;100" : "50;140;70") : "60;60;66", 255, sobre ? "255;255;255" : "20;20;20"); });
  }
  if (robot) {
    const b = robot, base = Math.max(1, RO.maxima(raiz, 0))''')
parchea(INV, "    texto(U.tienda ? tc(\"Ayuda\") : tx(\"Ayuda\"), ox + 40, oy + H - 44, 13);\n",
 r'''    if (filas) {
      texto(U.otroTitulo || "", LP.x, LP.y - 34, 16);
      if (!filas.length) texto(U.menu.tipo === "fabricar" ? TF.getChild("Vacia").getAsString() : g.get("DatosGame").getChild("Textos").getChild("Misiones").getChild("SinEncargos").getAsString(), LP.x + 10, LP.y + 10, 14);
      visibles.forEach(function (f, i) {
        const y = LP.y + i * (LP.h + LP.gap);
        texto(f.titulo, LP.x + 10, y + 6, 15);
        f.lineas.forEach(function (l, j) { if (l) texto(l.length > 62 ? l.slice(0, 60) + "..." : l, LP.x + 10, y + 28 + j * 18, 12); });
      });
      U.botones.forEach(function (k) { const t = texto(k.pagina ? (k.pagina < 0 ? "<" : ">") : k.fila.boton, 0, 0, 14); t.setPosition(k.x + (k.w - t.getWidth()) / 2, k.y + (k.h - t.getHeight()) / 2); });
    }
    texto(U.menu ? TF.getChild("Ayuda").getAsString() : U.tienda ? tc("Ayuda") : tx("Ayuda"), ox + 40, oy + H - 44, 13);
''')
# precio bajo cada objeto de la tienda
parchea(INV, "    const pie = L.armaId(e) ? String(e.Estado.Cargador) : (L.maxPila(def) > 1 ? \"x\" + e.Cantidad : \"\");",
 "    const pie = e.Tienda ? String(e.Tienda.Precio) + (Object.keys(e.Tienda.Coste || {}).length ? \"+\" : \"\") : L.armaId(e) ? String(e.Estado.Cargador) : (L.maxPila(def) > 1 ? \"x\" + e.Cantidad : \"\");")

# ================= Datos =================
dg = gvar(p, "DatosGame")
assert not child(dg, "Mesas"); dg["children"].append(V("Mesas", {"Fabricador": {"Nombre": "Mesa de trabajo"}}))
vd = child(dg, "Vendedores"); vd["children"] = [c for c in vd["children"] if c["name"] != "Fabricador"]
tx = child(dg, "Textos")
assert not child(tx, "Fabricar")
tx["children"].append(V("Fabricar", {"Usar": "Usar", "Fabricar": "Fabricar", "Falta": "Falta material", "Bloqueada": "Bloqueada", "Requiere": "Requiere:",
    "Hecho": "Fabricado: {nombre}", "HechoAlijo": "Fabricado: {nombre} (mochila llena: va al alijo)", "SinSitio": "No cabe ni en la mochila ni en el alijo",
    "Error": "Receta desconocida", "Vacia": "Esta mesa no tiene recetas",
    "Ayuda": "Elige una receta y pulsa Fabricar: gasta material del alijo y luego de la mochila; el resultado va a la mochila (o al alijo).   Tab/Esc: cerrar"}))
tm = child(tx, "Misiones")
for k, v in {"Aceptar": "Aceptar", "Entregar": "Entregar", "BotonEnCurso": "En curso", "Hecha": "Hecha", "Bloqueada": "Bloqueada", "Requiere": "Requiere:", "Maximo": "Maximo {n}", "Recompensa": "Recompensa:"}.items():
    assert not child(tm, k); tm["children"].append(V(k, v))
ay = child(child(tx, "Inventario"), "Ayuda"); ay["value"] = ay["value"].replace("Clic derecho: mover rapido", "Clic derecho o doble toque: mover rapido")
ayc = child(child(tx, "Comercio"), "Ayuda"); ayc["value"] = ayc["value"].replace("Clic derecho: rapido", "Clic derecho o doble toque: rapido   Numero bajo el objeto = precio (+ = tambien material)")

# ================= Objeto MesaTrabajo (Santuario) en el sitio del Fabricador =================
hub = escena(p, "Base_Hub")
vend = next(o for o in hub["objects"] if o["name"] == "Vendedor")
mesa = copy.deepcopy(vend); mesa["name"] = "MesaTrabajo"; nuevos_uuid(mesa)
spr = mesa["animations"][0]["directions"][0]
spr["sprites"] = [copy.deepcopy(spr["sprites"][0])]; spr["sprites"][0]["image"] = "Tragaperras.png"
s0 = spr["sprites"][0]; s0["hasCustomCollisionMask"] = False; s0["customCollisionMask"] = []
s0["originPoint"] = {"name": "origine", "x": 0, "y": 0}; s0["centerPoint"] = {"automatic": True, "name": "centre", "x": 0, "y": 0}
mesa["animations"] = [mesa["animations"][0]]; mesa["animations"][0]["name"] = "idle"
hub["objects"].append(mesa)
ins = [i for i in hub["instances"] if i["name"] == "Vendedor" and any(v["name"] == "Id" and v["value"] == "Fabricador" for v in i["initialVariables"])]
assert len(ins) == 1
i0 = ins[0]; i0["name"] = "MesaTrabajo"; i0["persistentUuid"] = str(uuid.uuid4())
for k in ("width", "height"): i0.pop(k, None)
i0["customSize"] = True; i0["width"] = 48; i0["height"] = 48; i0["x"] -= 24; i0["y"] -= 24  # el Vendedor tenia el origen en el centro
sol = next(g for g in p["objectsGroups"] if g["name"] == "Solidos"); sol["objects"].append({"name": "MesaTrabajo"})
# carpeta del editor (si la escena usa carpetas de objetos)
guardar(p, ruta); print("fase 41 aplicada")
