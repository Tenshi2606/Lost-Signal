"""Fase 83 (bloque D): comercio con casillas de trato.
- La tienda ya no compra/vende al soltar: dos casillas (Comprar / Vender) bajo el panel del vendedor, total y boton «Hacer trato».
- Lo puesto a vender SALE de la mochila/equipo a una lista protegida (U.trato.venta: no se puede tirar ni usar); cerrar sin trato lo devuelve
  (mochila -> alijo -> Perfil.Excedente: nunca se pierde). Lo puesto a comprar son clones del stock (no se gasta nada hasta el trato).
- lsComercio v12: tratoCuenta (cobras/pagas) y trato(id, compra, venta) ATOMICO: valida (interes del vendedor, dinero, material, mejoras repetidas),
  guarda una copia de creditos/alijo/mochila, aplica y, si algo no cabe, la restaura y no cambia nada. tratoDevolver(lista).
- Textos.Comercio (es/en). Las categorias/pestañas de tienda del ADR de la propuesta no se hacen (no se pidieron).
Uso: python3 Herramientas/fases/fase83_trato.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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

# ---------- lsComercio v12 ----------
LIB = r'''      // ---------- Trato (fase 83, bloque D) ----------
      // Casillas de trato: compra = clones del stock (cada uno con Tienda {Precio, Coste}); venta = objetos sacados de la mochila/equipo (la interfaz los guarda aparte).
      // tratoCuenta solo calcula. trato() es atomico: valida, apunta creditos/alijo/mochila, aplica y, si algo no cabe, lo restaura y no cambia nada.
      tratoCuenta: function (id, compra, venta) {
        const T = { ingreso: 0, precio: 0, coste: {} };
        venta.forEach(function (e) { T.ingreso += C.precioVenta(id, e); });
        compra.forEach(function (e) {
          const t = e.Tienda || { Precio: 0, Coste: {} }; T.precio += t.Precio;
          Object.keys(t.Coste || {}).forEach(function (k) { T.coste[k] = (T.coste[k] || 0) + t.Coste[k]; });
        });
        return T;
      },
      trato: function (id, compra, venta) {
        const PG = game.lsProgreso, T = C.tratoCuenta(id, compra, venta), P = G().get("Perfil");
        if (!compra.length && !venta.length) return { ok: false, motivo: "TratoVacio" };
        if (venta.some(function (e) { return C.precioVenta(id, e) <= 0; })) return { ok: false, motivo: "NoCompra" };
        const mej = compra.filter(function (e) { return PG && PG.esMejora(e.ItemId); });
        if (mej.some(function (e, i) { return PG.tiene(e.ItemId) || mej.findIndex(function (z) { return z.ItemId === e.ItemId; }) !== i; })) return { ok: false, motivo: "TratoMejora" };
        if (C.creditos().getAsNumber() + T.ingreso < T.precio || !Object.keys(T.coste).every(function (k) { return C.materiales(k) >= T.coste[k]; })) return { ok: false, motivo: "NoDinero" };
        const copia = { c: C.creditos().getAsNumber(), a: P.getChild("Alijo").toJSObject(), m: P.getChild("Mochila").toJSObject() };
        const deshacer = function (motivo) { C.creditos().setNumber(copia.c); P.getChild("Alijo").fromJSObject(copia.a); P.getChild("Mochila").fromJSObject(copia.m); return { ok: false, motivo: motivo }; };
        C.cobrar(T.ingreso);
        if (!C.pagar({ Precio: T.precio, Coste: T.coste })) return deshacer("NoDinero");
        for (const e of compra) {
          if (mej.indexOf(e) >= 0) continue;
          const c = JSON.parse(JSON.stringify(e)); delete c.Tienda;
          if (L.meter(P.getChild("Mochila"), c, "Mochila") > 0) return deshacer("SinSitio");
        }
        for (const e of mej) if (!PG.comprar(e.ItemId)) return deshacer("TratoMejora"); // shortcut: si falla la 2a mejora la 1a queda instalada (ya cobrada); no hay mas de una por tienda hoy
        return { ok: true, neto: T.ingreso - T.precio };
      },
      // Devuelve lo apartado para vender: mochila, si no cabe alijo y, si tampoco, Perfil.Excedente (nunca se pierde)
      tratoDevolver: function (lista) {
        const P = G().get("Perfil");
        (lista || []).forEach(function (e) {
          delete e.Tienda;
          let r = L.meter(P.getChild("Mochila"), e, "Mochila");
          if (r > 0) { e.Cantidad = r; r = L.meter(P.getChild("Alijo"), e, "Alijo"); }
          if (r > 0) { e.Cantidad = r; const x = P.getChild("Excedente"); x.fromJSObject(x.toJSObject().concat([e])); }
        });
      },
'''
parchea("// Sis_Comercio (Santuario)",
        ("game.lsComercio.version !== 11", "game.lsComercio.version !== 12"), ("      version: 11,", "      version: 12,"),
        ("      costeTexto: function (t) {", LIB + "      costeTexto: function (t) {"))

# ---------- Sis_Inventario ----------
ZONAS = r'''  const tc = function (k) { return TC.getChild(k).getAsString(); };
  // Casillas de trato (fase 83): Comprar (clones del stock) y Vender (lista protegida: salen de la mochila hasta el trato). Viven en U.trato; v = adaptador de la lista.
  let zC = null, zV = null;
  if (CO && U.trato) {
    const zw = 5, zh = 4, zy = oy + 70 + otroP.h * C + 60, ad = function (k) { return { toJSObject: function () { return U.trato[k]; }, fromJSObject: function (l) { U.trato[k] = l; } }; };
    zC = { zona: "compra", x: ox + W - 40 - zw * C, y: zy, w: zw, h: zh, v: ad("compra"), tipo: { w: zw, h: zh }, titulo: tc("ZonaCompra") };
    zV = { zona: "venta", x: zC.x - 12 - zw * C, y: zy, w: zw, h: zh, v: ad("venta"), tipo: { w: zw, h: zh }, titulo: tc("ZonaVenta") };
    paneles.push(zC, zV);
  }
  const btnT = zC ? { x: zC.x + zC.w * C - 150, y: zC.y + zC.h * C + 16, w: 150, h: 34 } : null;
  const cuenta = btnT ? CO.tratoCuenta(U.tienda, U.trato.compra, U.trato.venta) : null;
  const repetida = function (c) { const PG = game.lsProgreso; return !!PG && PG.esMejora(c.ItemId) && U.trato.compra.some(function (z) { return z.ItemId === c.ItemId && z.uid !== c.uid; }); }; // una mejora se compra una vez
  const avisoVenta = function (e) { const t = L.tam(e.ItemId); return CO.precioVenta(U.tienda, e) <= 0 ? "NoCompra" : L.hueco(U.trato.venta, t.w, t.h, zV.tipo) ? "" : "TratoLleno"; };
  const aVenta = function (e) { const av = avisoVenta(e); if (av) return av; const t = L.tam(e.ItemId), q = L.hueco(U.trato.venta, t.w, t.h, zV.tipo); e.X = q.x; e.Y = q.y; delete e.Seccion; U.trato.venta.push(e); return ""; };
  const aCompra = function (c) { const t = L.tam(c.ItemId), q = L.hueco(U.trato.compra, t.w, t.h, zC.tipo); if (repetida(c)) return "TratoMejora"; if (!q) return "TratoLleno"; c.X = q.x; c.Y = q.y; U.trato.compra.push(c); return ""; };'''
DESTINO_VIEJO = '''    if (p.tienda) { // vender: el objeto desaparece y cobras; lo que viene de la tienda vuelve solo
      if (d.tienda) return null;
      const precio = CO.precioVenta(U.tienda, d.e);
      return { x: p.x, y: p.y, w: p.w * C, h: p.h * C, ok: precio > 0, venta: true, hacer: function () { CO.cobrar(precio); return true; } };
    }
    const r0 = destinoPanel(d, p);
    if (d.tienda && r0) { // comprar: sin intercambios ni pilas a medias (se paga entero)
      const actual = p.slot ? p.v.toJSObject() : null;
      if ((actual && actual.ItemId) || (r0.pila !== undefined && r0.pila < d.e.Cantidad)) r0.ok = false;
    }
    return r0;'''
DESTINO_NUEVO = '''    if (d.tienda || d.zonaC) { // lo de la tienda o de la casilla de compra solo se queda en la casilla de compra; soltarlo sobre la tienda lo quita
      if (p.zona === "compra") { const rc = destinoPanel(d, p); if (repetida(d.e)) { rc.ok = false; rc.aviso = "TratoMejora"; } return rc; }
      return p.tienda && d.zonaC ? { x: p.x, y: p.y, w: p.w * C, h: p.h * C, ok: true, hacer: function () { return true; } } : null;
    }
    if (p.zona === "compra") return null;
    if (p.tienda || p.zona === "venta") { // poner a vender: sale del inventario a la casilla de venta; no se cobra hasta el trato
      if (p.zona) { const rv = destinoPanel(d, p); if (CO.precioVenta(U.tienda, d.e) <= 0) { rv.ok = false; rv.aviso = "NoCompra"; } return rv; }
      const av = avisoVenta(d.e);
      return { x: p.x, y: p.y, w: p.w * C, h: p.h * C, ok: !av, aviso: av, hacer: function () { return !aVenta(d.e); } };
    }
    return destinoPanel(d, p);'''
i0 = None
parchea("// Sis_Inventario (interfaz)",
  ("// Tienda (Sis_Comercio pide abrir con tienda: Id): su panel es el de la derecha. Arrastrar ahi = vender (lsComercio.precioVenta);",
   "// Tienda (Sis_Comercio pide abrir con tienda: Id): su panel es el de la derecha. Trato (fase 83): dos casillas, Comprar y Vender, bajo el panel; no se paga ni se cobra al soltar."),
  ("// arrastrar desde ahi = comprar (clon: el stock no cambia; se paga al soltar). Solo se vende/compra con mochila y equipo.",
   "// Lo puesto a vender sale de la mochila a U.trato.venta (protegido) y vuelve al cerrar; «Hacer trato» llama a lsComercio.trato (atomico). Clic derecho/doble toque = poner o quitar."),
  ("dAntes: true, saqueo: saqueo || null, cerrar: false });", "dAntes: true, saqueo: saqueo || null, cerrar: false, trato: tienda ? { compra: [], venta: [] } : null });"),
  ("    if (U.drag) devolver(U.drag);\n    limpiar();", "    if (U.drag) devolver(U.drag);\n    if (U.trato) game.lsComercio.tratoDevolver(U.trato.venta); // lo puesto a vender vuelve a la mochila (fase 83)\n    limpiar();"),
  ("Object.assign(U, { abierto: false, otro: null, tienda: null, menu: null, drag: null, soltarUIA: true, ctx: null, fijo: null });", "Object.assign(U, { abierto: false, otro: null, tienda: null, trato: null, menu: null, drag: null, soltarUIA: true, ctx: null, fijo: null });"),
  ("  const tc = function (k) { return TC.getChild(k).getAsString(); };", ZONAS),
  (DESTINO_VIEJO, DESTINO_NUEVO),
  ("tienda: !!p.tienda, dx: mx - itemBajo.x", "tienda: !!p.tienda, zonaC: p.zona === \"compra\", dx: mx - itemBajo.x"),
  ('const ks = (L.armaId(f.r.e) ? ["Inspeccionar"] : []).concat(f.p.tienda ? [] : ["Soltar"]);', 'const ks = (L.armaId(f.r.e) ? ["Inspeccionar"] : []).concat(f.p.tienda || f.p.zona ? [] : ["Soltar"]);'),
  ("if (L.armaId(f.r.e) && !f.p.tienda) U.armaSel = uid;", "if (L.armaId(f.r.e) && !f.p.tienda && !f.p.zona) U.armaSel = uid;"),
  ("    else if (d.tienda) { if (dest.ok) comprar(d.e, dest.hacer); }\n    else if (dest.venta && !dest.ok) vender(d.e, d);\n",
   "    else if (d.tienda || d.zonaC) { if (!(dest.ok && dest.hacer())) { if (dest.aviso) L.aviso(runtimeScene, tc(dest.aviso), 2); devolver(d); } }\n    else if (dest.aviso && !dest.ok) { L.aviso(runtimeScene, tc(dest.aviso), 2); devolver(d); }\n"),
  ("  // Panel de lista: pestanas (el clic cambia la lista ya, antes de dibujar), botones de cada fila y paginas",
   '''  if (btnT && pulsa && !U.drag && dentro(btnT, btnT.w, btnT.h)) { // Hacer trato (fase 83)
    const r = CO.trato(U.tienda, U.trato.compra, U.trato.venta);
    if (r.ok) { U.trato.compra = []; U.trato.venta = []; U.otro.fromJSObject(CO.stock(U.tienda)); }
    L.aviso(runtimeScene, tc(r.ok ? "TratoHecho" : r.motivo), 2); U.sucio = true;
  }
  // Panel de lista: pestanas (el clic cambia la lista ya, antes de dibujar), botones de cada fila y paginas'''),
  ("  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat",
   "  if (btnT) { const sobre = dentro(btnT, btnT.w, btnT.h); rect(btnT.x, btnT.y, btnT.w, btnT.h, sobre ? \"80;190;100\" : \"50;140;70\", 255, sobre ? \"255;255;255\" : \"20;20;20\"); }\n  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat"),
  ("      lista.forEach(dibujarItem);\n    });\n    if (robot) {",
   '''      lista.forEach(dibujarItem);
    });
    if (btnT) { // boton y totales del trato
      const tb = texto(tc("TratoBoton"), 0, 0, 14); tb.setPosition(btnT.x + (btnT.w - tb.getWidth()) / 2, btnT.y + (btnT.h - tb.getHeight()) / 2);
      texto(tc("TratoCobras").replace("{n}", cuenta.ingreso + " " + moneda), zV.x, btnT.y - 2, 13, btnT.x - zV.x - 8, 18);
      texto(tc("TratoPagas").replace("{n}", CO.costeTexto({ Precio: cuenta.precio, Coste: cuenta.coste })), zV.x, btnT.y + 16, 13, btnT.x - zV.x - 8, 34);
    }
    if (robot) {'''))
# comprar / vender / rapidoTienda
t = "\n".join([b for b in TODOS if "// Sis_Inventario (interfaz)" in "\n".join(b["inlineCode"])][0]["inlineCode"])
a = t.index("  const comprar = function (e, hacer) {"); b = t.index("  const clon = function (e)")
c = t.index("  const rapidoTienda = function (p, e) {"); d = t.index("  if (CO && pulsaDer && !U.drag && itemBajo")
assert a < b < c < d
NUEVO_RAPIDO = '''  const rapidoTienda = function (p, e) { // clic derecho / doble toque con tienda abierta: poner en su casilla o quitar de ella
    let av = "";
    if (p.zona === "compra") U.trato.compra = U.trato.compra.filter(function (x) { return x.uid !== e.uid; });
    else if (p.zona === "venta") { U.trato.venta = U.trato.venta.filter(function (x) { return x.uid !== e.uid; }); CO.tratoDevolver([e]); }
    else if (p.tienda) av = aCompra(clon(e));
    else {
      av = aVenta(e);
      if (!av) { if (p.slot) p.v.fromJSObject(L.vacio()); else p.v.fromJSObject(p.v.toJSObject().filter(function (x) { return x.uid !== e.uid; })); }
    }
    if (av) L.aviso(runtimeScene, tc(av), 2);
    U.sucio = true;
  };
'''
t = t[:a] + t[b:c] + NUEVO_RAPIDO + t[d:]
[bb for bb in TODOS if "// Sis_Inventario (interfaz)" in "\n".join(bb["inlineCode"])][0]["inlineCode"] = t.split("\n")

# ---------- textos ----------
DG = gvar(p, "DatosGame"); TXC = child(child(DG, "Textos"), "Comercio")
ES = {"Ayuda": "Arrastra a las casillas Comprar (desde su panel) y Vender (desde tu inventario), o clic derecho / doble toque   Lo puesto a vender queda guardado hasta cerrar   Hacer trato paga y cobra de una vez   Numero bajo el objeto = precio (+ = tambien material)   Tab/Esc: cerrar",
      "ZonaCompra": "Comprar", "ZonaVenta": "Vender", "TratoBoton": "Hacer trato", "TratoHecho": "Trato hecho", "TratoVacio": "No hay nada en las casillas",
      "TratoMejora": "Esa mejora ya la tienes o esta repetida", "TratoLleno": "No cabe en la casilla", "TratoCobras": "Cobras: {n}", "TratoPagas": "Pagas: {n}"}
EN = {"Ayuda": "Drag to the Buy (from their panel) and Sell (from your inventory) slots, or right click / double tap   What you put up for sale is kept aside until you close   Make deal pays and charges at once   Number under the item = price (+ = material too)   Tab/Esc: close",
      "ZonaCompra": "Buy", "ZonaVenta": "Sell", "TratoBoton": "Make deal", "TratoHecho": "Deal done", "TratoVacio": "Nothing in the slots",
      "TratoMejora": "You already have that upgrade or it is repeated", "TratoLleno": "Does not fit in the slot", "TratoCobras": "You get: {n}", "TratoPagas": "You pay: {n}"}
for k, v in ES.items(): setchild(TXC, k, v)
TXE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Comercio")
for k, v in EN.items(): setchild(TXE, k, v)
guardar_validado(p, ruta); print("fase 83 aplicada")
