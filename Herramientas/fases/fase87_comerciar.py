"""Fase 87: dejar UNA opcion de comercio en el dialogo del NPC y volver a las dos casillas Comprar / Vender.
- NPC: «Comprar» y «Vender» (hacian lo mismo: abrir la tienda) pasan a ser UNA opcion «Comerciar» (Config.NPC.Opciones.Comerciar, Textos.NPC).
- Tienda: otra vez dos casillas (Comprar y Vender, 5x3) con las pestañas de categoria y el valor visible (-pagas / +cobras) de la fase 86; un solo boton «Hacer trato».
Uso: python3 Herramientas/fases/fase87_comerciar.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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


M = "Sis_Inventario"
ZONA = r"""  // Casillas de trato (fases 83 y 87): Comprar (clones del stock) y Vender (lista protegida: salen de la mochila hasta el trato). Viven en U.trato {compra, venta}; v = adaptador de la lista.
  let zC = null, zV = null;
  if (CO && U.trato) {
    const zw = 5, zh = 3, zy = oy + 70 + otroP.h * C + 60, ad = function (k) { return { toJSObject: function () { return U.trato[k]; }, fromJSObject: function (l) { U.trato[k] = l; } }; };
    zC = { zona: "compra", x: ox + W - 40 - zw * C, y: zy, w: zw, h: zh, v: ad("compra"), tipo: { w: zw, h: zh }, titulo: tc("ZonaCompra") };
    zV = { zona: "venta", x: zC.x - 12 - zw * C, y: zy, w: zw, h: zh, v: ad("venta"), tipo: { w: zw, h: zh }, titulo: tc("ZonaVenta") };
    paneles.push(zC, zV);
    if (otroP && U.cats && U.cats.length > 1) otroP.tabs = true; // pestañas de categoria sobre el panel del vendedor
  }
  const btnT = zC ? { x: zC.x + zC.w * C - 150, y: zC.y + zC.h * C + 16, w: 150, h: 34 } : null;
  const cuenta = btnT ? CO.tratoCuenta(U.tienda, U.trato.compra, U.trato.venta) : null;
  const repetida = function (c) { const PG = game.lsProgreso; return !!PG && PG.esMejora(c.ItemId) && U.trato.compra.some(function (z) { return z.ItemId === c.ItemId && z.uid !== c.uid; }); }; // una mejora se compra una vez
  const avisoVenta = function (e) { const t = L.tam(e.ItemId); return CO.precioVenta(U.tienda, e) <= 0 ? "NoCompra" : L.hueco(U.trato.venta, t.w, t.h, zV.tipo) ? "" : "TratoLleno"; };
  const aVenta = function (e) { const av = avisoVenta(e); if (av) return av; const t = L.tam(e.ItemId), q = L.hueco(U.trato.venta, t.w, t.h, zV.tipo); e.X = q.x; e.Y = q.y; delete e.Seccion; U.trato.venta.push(e); return ""; };
  const aCompra = function (c) { const t = L.tam(c.ItemId), q = L.hueco(U.trato.compra, t.w, t.h, zC.tipo); if (repetida(c)) return "TratoMejora"; if (!q) return "TratoLleno"; c.X = q.x; c.Y = q.y; U.trato.compra.push(c); return ""; };"""
edita("UNA lista U.trato.lista", [
 ("trato: tienda ? { lista: [] } : null", "trato: tienda ? { compra: [], venta: [] } : null"),
 ("game.lsComercio.tratoDevolver(U.trato.lista.filter(function (e) { return !e.Tienda; }));", "game.lsComercio.tratoDevolver(U.trato.venta);"),
 ("a la casilla U.trato.lista (protegido)", "a la casilla U.trato.venta (protegido)"),
 ("      if (p.zona) { const rc = destinoPanel(d, p);", '      if (p.zona === "compra") { const rc = destinoPanel(d, p);'),
 ("    if (p.tienda || p.zona) { // poner a vender", '    if (p.zona === "compra") return null;\n    if (p.tienda || p.zona === "venta") { // poner a vender'),
 ("      if (p.zona) { const rv = destinoPanel(d, p);", '      if (p.zona === "venta") { const rv = destinoPanel(d, p);'),
 ("    if (p.zona) { U.trato.lista = U.trato.lista.filter(function (x) { return x.uid !== e.uid; }); if (!e.Tienda) CO.tratoDevolver([e]); } // quitar de la casilla: la compra se descarta, la venta vuelve",
  '    if (p.zona === "compra") U.trato.compra = U.trato.compra.filter(function (x) { return x.uid !== e.uid; }); // quitar de la casilla: la compra se descarta, la venta vuelve\n    else if (p.zona === "venta") { U.trato.venta = U.trato.venta.filter(function (x) { return x.uid !== e.uid; }); CO.tratoDevolver([e]); }'),
 ("zonaC: !!p.zona && !!itemBajo.e.Tienda, zonaV: !!p.zona && !itemBajo.e.Tienda,", 'zonaC: p.zona === "compra", zonaV: p.zona === "venta",'),
 ("const r = CO.trato(U.tienda, enCompra(U.trato.lista), enVenta(U.trato.lista));", "const r = CO.trato(U.tienda, U.trato.compra, U.trato.venta);"),
 ("if (r.ok) { U.trato.lista = []; refrescaTienda(); }", "if (r.ok) { U.trato.compra = []; U.trato.venta = []; refrescaTienda(); }"),
 ("const enT = !!U.trato && U.trato.lista.some(function (z) { return z.uid === e.uid; });", "const enT = !!U.trato && U.trato.compra.concat(U.trato.venta).some(function (z) { return z.uid === e.uid; });"),
], lineas=[
 ("texto(tc(\"TratoCobras\")", "      texto(tc(\"TratoCobras\").replace(\"{n}\", cuenta.ingreso + \" \" + moneda), zV.x, btnT.y - 2, 13, btnT.x - zV.x - 8, 18);"),
 ("texto(tc(\"TratoPagas\")", "      texto(tc(\"TratoPagas\").replace(\"{n}\", CO.costeTexto({ Precio: cuenta.precio, Coste: cuenta.coste })), zV.x, btnT.y + 16, 13, btnT.x - zV.x - 8, 34);"),
], bloques_=[("  // Casilla de trato (fases 83 y 86)", "  const aCompra = function (c)", ZONA)])
# enCompra/enVenta ya no existen: fuera del bloque sustituido no quedan usos (se comprueba)
t = "\n".join(bloque("fases 83 y 87")["inlineCode"])
for x in ("enCompra", "enVenta", "zT", "trato.lista"): assert x not in t, x

# ---------- datos del NPC ----------
DG = gvar(p, "DatosGame"); OP = child(child(child(DG, "Config"), "NPC"), "Opciones")
assert child(OP, "Comerciar") is None, "ya aplicada"
OP["children"] = [c for c in OP["children"] if c["name"] not in ("Comprar", "Vender")]
OP["children"].insert(0, V("Comerciar", {"Accion": "tienda"}))
for v in child(DG, "Vendedores")["children"]:
    dl = child(v, "Dialogo")
    if not dl: continue
    ops = child(dl, "Opciones"); nuevas = []
    for o in ops["children"]:
        if o.get("value") == "Vender": continue
        if o.get("value") == "Comprar": o["value"] = "Comerciar"
        nuevas.append(o)
    ops["children"] = nuevas
ES = {"Comerciar": ("Comerciar", "Ver lo que vende y venderle objetos de tu mochila o alijo")}
EN = {"Comerciar": ("Trade", "See what they sell and sell them items from your backpack or stash")}
for T, M in ((child(child(DG, "Textos"), "NPC"), ES), (child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "NPC"), EN)):
    for sec, i in (("Opciones", 0), ("Ayudas", 1)):
        S = child(T, sec); S["children"] = [c for c in S["children"] if c["name"] not in ("Comprar", "Vender")]
        S["children"].insert(0, V("Comerciar", M["Comerciar"][i]))
# casillas: de vuelta Comprar / Vender
ES = {"ZonaCompra": "Comprar", "ZonaVenta": "Vender", "Ayuda": "Arrastra a las casillas Comprar (desde su panel) y Vender (desde tu inventario), o clic derecho / doble toque   Cada objeto muestra lo que pagas (-) o cobras (+)   Lo puesto a vender queda guardado hasta cerrar   Hacer trato paga y cobra de una vez   Tab/Esc: cerrar"}
EN = {"ZonaCompra": "Buy", "ZonaVenta": "Sell", "Ayuda": "Drag to the Buy (from their panel) and Sell (from your inventory) slots, or right click / double tap   Each item shows what you pay (-) or get (+)   What you put up for sale is kept aside until you close   Make deal pays and charges at once   Tab/Esc: close"}
for T, M in ((child(child(DG, "Textos"), "Comercio"), ES), (child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Comercio"), EN)):
    T["children"] = [c for c in T["children"] if c["name"] != "ZonaTrato"]
    for k, v in M.items(): setchild(T, k, v)
guardar_validado(p, ruta); print("fase 87 aplicada")
