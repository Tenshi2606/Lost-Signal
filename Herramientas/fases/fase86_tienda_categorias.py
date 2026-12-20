"""Fase 86: tienda con categorias y una sola casilla de trato.
- Una unica casilla «Trato» (8x3) sustituye a Comprar/Vender (hacian lo mismo): lo que viene de la tienda es una compra, lo que viene de tu inventario una venta.
  Al colocar un objeto se ve su valor al momento (-precio en rojo = pagas, +valor en verde = cobras); debajo, totales y «Hacer trato».
- Categorias de tienda por datos: Config.Comercio.Categorias.<Cat> {Orden, Tipos[]} (Tipo de objeto -> categoria; sin categoria = Config.Comercio.Otros),
  Vendedores.<Id>.Categorias = orden preferido (opcional). Pestañas sobre el panel del vendedor (solo con 2 o mas). Textos.Comercio.Cat<Cat>.
- lsComercio v13: catDe(itemId), categorias(id), stock(id, cat) (solo esa categoria, colocada desde la esquina).
Uso: python3 Herramientas/fases/fase86_tienda_categorias.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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

# ---------- lsComercio v13 ----------
CATS = r'''      // Categorias de tienda (fase 86): Config.Comercio.Categorias.<Cat> {Orden, Tipos[]}; sin categoria = Config.Comercio.Otros. Vendedores.<Id>.Categorias = orden preferido.
      catDe: function (itemId) {
        const K = G().get("DatosGame").getChild("Config").getChild("Comercio").toJSObject(), d = L.def(itemId);
        return Object.keys(K.Categorias).find(function (c) { return K.Categorias[c].Tipos.indexOf(d && d.Tipo) >= 0; }) || K.Otros;
      },
      categorias: function (id) { // [{cat, n}] segun lo que vende ahora: son las pestañas de la tienda
        const K = G().get("DatosGame").getChild("Config").getChild("Comercio").toJSObject(), v = C.vendedor(id), n = {}, pref = (v && v.Categorias) || [];
        C.stock(id).forEach(function (e) { const c = C.catDe(e.ItemId); n[c] = (n[c] || 0) + 1; });
        const orden = function (c) { const i = pref.indexOf(c); return i >= 0 ? i - 1000 : (K.Categorias[c] || {}).Orden || 999; };
        return Object.keys(n).sort(function (a, b) { return orden(a) - orden(b); }).map(function (c) { return { cat: c, n: n[c] }; });
      },
'''
edita("// Sis_Comercio (Santuario)", [
    ("game.lsComercio.version !== 12", "game.lsComercio.version !== 13"), ("      version: 12,", "      version: 13,"),
    ("      stock: function (id) {", CATS + "      stock: function (id, cat) { // cat opcional: solo esa categoria"),
    ("          if (!e) return;\n          const t = L.tam(e.ItemId), pos", "          if (!e || (cat && C.catDe(e.ItemId) !== cat)) return;\n          const t = L.tam(e.ItemId), pos"),
    ("    stock.fromJSObject(C.stock(id));", "    stock.fromJSObject(C.stock(id, (C.categorias(id)[0] || {}).cat)); // abre en la primera categoria")])

# ---------- Sis_Inventario ----------
ZONA = r'''  // Casilla de trato (fases 83 y 86): UNA lista U.trato.lista. Con Tienda = compra (clon del stock); sin Tienda = venta (sale de la mochila, protegida hasta el trato). v = adaptador.
  let zT = null;
  if (CO && U.trato) {
    const zw = 8, zh = 3;
    zT = { zona: "trato", x: ox + W - 40 - zw * C, y: oy + 70 + otroP.h * C + 60, w: zw, h: zh, v: { toJSObject: function () { return U.trato.lista; }, fromJSObject: function (l) { U.trato.lista = l; } }, tipo: { w: zw, h: zh }, titulo: tc("ZonaTrato") };
    paneles.push(zT);
    if (otroP && U.cats && U.cats.length > 1) otroP.tabs = true; // pestañas de categoria sobre el panel del vendedor
  }
  const btnT = zT ? { x: zT.x + zT.w * C - 150, y: zT.y + zT.h * C + 54, w: 150, h: 34 } : null;
  const enCompra = function (l) { return l.filter(function (e) { return !!e.Tienda; }); }, enVenta = function (l) { return l.filter(function (e) { return !e.Tienda; }); };
  const cuenta = btnT ? CO.tratoCuenta(U.tienda, enCompra(U.trato.lista), enVenta(U.trato.lista)) : null;
  const repetida = function (c) { const PG = game.lsProgreso; return !!PG && PG.esMejora(c.ItemId) && U.trato.lista.some(function (z) { return !!z.Tienda && z.ItemId === c.ItemId && z.uid !== c.uid; }); }; // una mejora se compra una vez
  const avisoVenta = function (e) { const t = L.tam(e.ItemId); return CO.precioVenta(U.tienda, e) <= 0 ? "NoCompra" : L.hueco(U.trato.lista, t.w, t.h, zT.tipo) ? "" : "TratoLleno"; };
  const aVenta = function (e) { const av = avisoVenta(e); if (av) return av; const t = L.tam(e.ItemId), q = L.hueco(U.trato.lista, t.w, t.h, zT.tipo); e.X = q.x; e.Y = q.y; delete e.Seccion; U.trato.lista.push(e); return ""; };
  const aCompra = function (c) { const t = L.tam(c.ItemId), q = L.hueco(U.trato.lista, t.w, t.h, zT.tipo); if (repetida(c)) return "TratoMejora"; if (!q) return "TratoLleno"; c.X = q.x; c.Y = q.y; U.trato.lista.push(c); return ""; };
  const refrescaTienda = function () { // tras un trato o al cambiar de pestaña: categorias y stock de la categoria elegida
    U.cats = CO.categorias(U.tienda); if (!U.cats.some(function (k) { return k.cat === U.catT; })) U.catT = U.cats.length ? U.cats[0].cat : "";
    U.otro.fromJSObject(CO.stock(U.tienda, U.catT));
  };'''
DEST_VIEJO = '''      if (p.zona === "compra") { const rc = destinoPanel(d, p); if (repetida(d.e)) { rc.ok = false; rc.aviso = "TratoMejora"; } return rc; }'''
DEST_NUEVO = '''      if (p.zona) { const rc = destinoPanel(d, p); if (repetida(d.e)) { rc.ok = false; rc.aviso = "TratoMejora"; } return rc; }'''
edita("// Sis_Inventario (interfaz)", [
    ("Lo puesto a vender sale de la mochila a U.trato.venta (protegido) y vuelve al cerrar;", "Lo puesto a vender sale de la mochila a la casilla U.trato.lista (protegido) y vuelve al cerrar; pestañas = categorias (Config.Comercio);"),
    ("trato: tienda ? { compra: [], venta: [] } : null });", "trato: tienda ? { lista: [] } : null, cats: tienda ? game.lsComercio.categorias(tienda) : null, catT: \"\" });\n    if (tienda && U.cats.length) U.catT = U.cats[0].cat;"),
    ("game.lsComercio.tratoDevolver(U.trato.venta);", "game.lsComercio.tratoDevolver(U.trato.lista.filter(function (e) { return !e.Tienda; }));"),
    ("tienda: null, trato: null, menu: null,", "tienda: null, trato: null, cats: null, menu: null,"),
    (DEST_VIEJO, DEST_NUEVO),
    ("    if (p.zona === \"compra\") return null;\n    if (p.tienda || p.zona === \"venta\") {", "    if (p.tienda || p.zona) {"),
    ("      if (p.zona) { const rv = destinoPanel(d, p); if (CO.precioVenta(U.tienda, d.e) <= 0) { rv.ok = false; rv.aviso = \"NoCompra\"; } return rv; }\n      const av = avisoVenta(d.e);",
     "      if (p.zona) { const rv = destinoPanel(d, p); if (CO.precioVenta(U.tienda, d.e) <= 0) { rv.ok = false; rv.aviso = \"NoCompra\"; } return rv; }\n      if (d.zonaV) return null; // lo puesto a vender, soltado sobre la tienda, vuelve a la casilla\n      const av = avisoVenta(d.e);"),
    ("    if (p.zona === \"compra\") U.trato.compra = U.trato.compra.filter(function (x) { return x.uid !== e.uid; });\n    else if (p.zona === \"venta\") { U.trato.venta = U.trato.venta.filter(function (x) { return x.uid !== e.uid; }); CO.tratoDevolver([e]); }",
     "    if (p.zona) { U.trato.lista = U.trato.lista.filter(function (x) { return x.uid !== e.uid; }); if (!e.Tienda) CO.tratoDevolver([e]); } // quitar de la casilla: la compra se descarta, la venta vuelve"),
    ("tienda: !!p.tienda, zonaC: p.zona === \"compra\", dx:", "tienda: !!p.tienda, zonaC: !!p.zona && !!itemBajo.e.Tienda, zonaV: !!p.zona && !itemBajo.e.Tienda, dx:"),
    ("    const r = CO.trato(U.tienda, U.trato.compra, U.trato.venta);\n    if (r.ok) { U.trato.compra = []; U.trato.venta = []; U.otro.fromJSObject(CO.stock(U.tienda)); }",
     "    const r = CO.trato(U.tienda, enCompra(U.trato.lista), enVenta(U.trato.lista));\n    if (r.ok) { U.trato.lista = []; refrescaTienda(); }"),
    ("  if (btnT) { const sobre = dentro(btnT, btnT.w, btnT.h); rect(", "  U.pestT.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.catT ? \"70;120;190\" : \"50;50;60\", 255, \"90;90;100\"); });\n  if (btnT) { const sobre = dentro(btnT, btnT.w, btnT.h); rect("),
    ("  // Pestanas del almacen (Todo + categorias): tocar una resalta esa categoria; una cerrada pide su modulo",
     "  // Pestañas de categoria de la tienda (fase 86): el clic cambia el stock ya, antes de dibujar\n  U.pestT = otroP && otroP.tabs ? U.cats.map(function (k, i) { const w = 84; return { x: otroP.x + otroP.w * C - (U.cats.length - i) * w, y: otroP.y - 26, w: w - 2, h: 20, cat: k.cat }; }) : [];\n  const tT = pulsa && !U.drag ? U.pestT.find(function (k) { return dentro(k, k.w, k.h); }) : null;\n  if (tT && tT.cat !== U.catT) { U.catT = tT.cat; refrescaTienda(); U.sucio = true; }\n  // Pestanas del almacen (Todo + categorias): tocar una resalta esa categoria; una cerrada pide su modulo"),
    ("p.x, p.y - (p.sec ? 50 : 28), 16);", "p.x, p.y - (p.sec || p.tabs ? 50 : 28), 16);"),
    ("      const tb = texto(tc(\"TratoBoton\")", "      U.pestT.forEach(function (k) { const t = texto(tc(\"Cat\" + k.cat), 0, 0, 11); t.setPosition(k.x + (k.w - t.getWidth()) / 2, k.y + (k.h - t.getHeight()) / 2); });\n      const tb = texto(tc(\"TratoBoton\")"),
    ("texto(tc(\"TratoCobras\").replace(\"{n}\", cuenta.ingreso + \" \" + moneda), zV.x, btnT.y - 2, 13, btnT.x - zV.x - 8, 18);", "texto(tc(\"TratoCobras\").replace(\"{n}\", cuenta.ingreso + \" \" + moneda), zT.x, zT.y + zT.h * C + 10, 13, zT.w * C, 18);"),
    ("zV.x, btnT.y + 16, 13, btnT.x - zV.x - 8, 34);", "zT.x, zT.y + zT.h * C + 28, 13, zT.w * C, 18);"),
    ("    const pie = e.Tienda ? String(e.Tienda.Precio) + (Object.keys(e.Tienda.Coste || {}).length ? \"+\" : \"\") : L.armaId(e)",
     "    const enT = !!U.trato && U.trato.lista.some(function (z) { return z.uid === e.uid; }); // en la casilla de trato se ve al momento lo que pagas (-) o cobras (+)\n    const pie = enT ? (e.Tienda ? \"-\" + e.Tienda.Precio + (Object.keys(e.Tienda.Coste || {}).length ? \"+\" : \"\") : \"+\" + CO.precioVenta(U.tienda, e)) : e.Tienda ? String(e.Tienda.Precio) + (Object.keys(e.Tienda.Coste || {}).length ? \"+\" : \"\") : L.armaId(e)"),
    ("    if (pie) { const t = texto(pie, 0, 0, 12);", "    if (pie) { const t = texto(pie, 0, 0, 12); if (enT) t.setColor(e.Tienda ? \"235;110;100\" : \"110;220;130\");"),
], bloques_=[("  // Casillas de trato (fase 83)", "  const aCompra = function (c)", ZONA)])

# ---------- datos ----------
DG = gvar(p, "DatosGame"); CFG = child(DG, "Config")
assert child(CFG, "Comercio") is None, "ya aplicada"
CFG["children"].append(V("Comercio", {"Categorias": {"Armas": {"Orden": 1, "Tipos": ["arma"]}, "Municion": {"Orden": 2, "Tipos": ["municion"]}, "Accesorios": {"Orden": 3, "Tipos": ["accesorio"]},
    "Equipo": {"Orden": 4, "Tipos": ["pieza", "complemento", "mochila"]}, "Reparacion": {"Orden": 5, "Tipos": ["reparacion"]}, "Materiales": {"Orden": 6, "Tipos": ["material", "valor", "llave"]}, "Mejoras": {"Orden": 7, "Tipos": ["mejora"]}}, "Otros": "Otros"}))
ES = {"CatArmas": "Armas", "CatMunicion": "Municion", "CatAccesorios": "Accesorios", "CatEquipo": "Equipo", "CatReparacion": "Reparacion", "CatMateriales": "Materiales", "CatMejoras": "Mejoras", "CatOtros": "Otros",
      "ZonaTrato": "Trato", "Ayuda": "Arrastra aqui lo que quieres comprar (desde su panel) y vender (desde tu inventario), o clic derecho / doble toque   Cada objeto muestra lo que pagas (-) o cobras (+)   Lo puesto a vender queda guardado hasta cerrar   Hacer trato paga y cobra de una vez   Tab/Esc: cerrar"}
EN = {"CatArmas": "Weapons", "CatMunicion": "Ammo", "CatAccesorios": "Attachments", "CatEquipo": "Gear", "CatReparacion": "Repair", "CatMateriales": "Materials", "CatMejoras": "Upgrades", "CatOtros": "Other",
      "ZonaTrato": "Deal", "Ayuda": "Drag here what you want to buy (from their panel) and sell (from your inventory), or right click / double tap   Each item shows what you pay (-) or get (+)   What you put up for sale is kept aside until you close   Make deal pays and charges at once   Tab/Esc: close"}
TXC = child(child(DG, "Textos"), "Comercio"); TXE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Comercio")
for T, M in ((TXC, ES), (TXE, EN)):
    T["children"] = [c for c in T["children"] if c["name"] not in ("ZonaCompra", "ZonaVenta")]
    for k, v in M.items(): setchild(T, k, v)
guardar_validado(p, ruta); print("fase 86 aplicada")
