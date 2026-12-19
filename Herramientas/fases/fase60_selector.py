"""Fase 60 (B5): el centro de expediciones respeta las conexiones entre mapas y muestra una ficha del mapa elegido.
- DatosGame.Config.Expediciones.Salidas = mapas a los que se sale desde el Santuario (la tele). El resto se alcanza siguiendo
  Mapas.<Id>.Ficha.Portales (indice_mapas.py): la Mina sale como "se llega desde Gasolinera", sin boton Partir. Sin excepciones por mapa.
- lsExpediciones v2: rutas() (recorrido desde las salidas), filas() (salidas con Partir; el resto informativas), ficha(id) {titulo, lineas, imagen}.
  Todo sale de datos: Ficha (enemigos, zonas, cajas -> botin por TablasLoot, extracciones con tiempo, portales), Jefes, Requiere, Peligro.
  Imagen = Mapas.<Id>.Imagen (animacion del objeto UI_Inv_Icono); sin ella, recuadro de marcador.
- Sis_Inventario (generico): Config.UI.Paneles.<tipo>.Ficha = funcion de la libreria; clic en una fila la elige (U.menu.sel) y la ficha
  se pinta debajo de la lista en el mismo fotograma.
Uso: python3 Herramientas/fases/fase60_selector.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
DG = gvar(p, "DatosGame"); CF = child(DG, "Config")
assert child(CF, "Expediciones") is None, "ya aplicada"
CF["children"].insert(next(n for n, c in enumerate(CF["children"]) if c["name"] == "UI"), V("Expediciones", {"Salidas": ["Gasolinera"]}))
setchild(child(child(CF, "UI"), "Paneles"), "expediciones", {"Lib": "lsExpediciones", "Filas": "filas", "Vacio": "Misiones.SinEncargos", "Ficha": "ficha"})
for m in child(DG, "Mapas")["children"]: m["children"].append(V("Imagen", ""))
TX = {"PorPortal": ("Por portal", "Via portal"), "Desde": ("Se llega desde {mapa}", "Reached from {mapa}"), "DesdeSantuario": ("Sales desde el Santuario", "Departs from the Sanctuary"),
      "Botin": ("Botin", "Loot"), "Portales": ("Portales", "Portals"), "SinImagen": ("Sin vista previa", "No preview"), "Zonas": ("en zonas", "in zones"), "Cumplido": ("(cumplido)", "(met)")}
te = child(child(DG, "Textos"), "Expediciones"); tn = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Expediciones")
for k, (es, en) in TX.items(): te["children"].insert(len(te["children"]) - 1, V(k, es)); tn["children"].insert(len(tn["children"]) - 1, V(k, en))
parchea("game.lsExpediciones = {",
  ("// filas() -> filas del panel de lista del inventario { id, titulo, lineas[], boton, ok, hacer() }. Partir deja la escena en partirA y Sis_Comercio (que tiene la escena) hace la transicion.",
   "// filas() -> filas del panel de lista del inventario { id, titulo, lineas[], boton, ok, hacer() }. Partir deja la escena en partirA y Sis_Comercio (que tiene la escena) hace la transicion.\n"
   "// v2 (fase 60): solo se parte a Config.Expediciones.Salidas; los demas mapas se alcanzan por Ficha.Portales (rutas()) y salen sin boton. ficha(id) = tarjeta del mapa elegido."),
  ("  if (game.lsExpediciones && game.lsExpediciones.version === 1) return;", "  if (game.lsExpediciones && game.lsExpediciones.version === 2) return;"),
  ("  game.lsExpediciones = {\n    version: 1,", "  const X = game.lsExpediciones = {\n    version: 2,"),
  ("    filas: function () {\n      const DGv = G().get(\"DatosGame\"), T = DGv.getChild(\"Textos\").getChild(\"Expediciones\"), t = function (k) { return T.getChild(k).getAsString(); };\n      const Mp = DGv.getChild(\"Mapas\").toJSObject(), Tm = T.getChild(\"Mapas\").toJSObject();",
   "    // { IdMapa: { desde: \"\" (sale el Santuario) | IdMapa del portal } } en orden de recorrido (salidas primero)\n"
   "    rutas: function () {\n"
   "      const DGv = G().get(\"DatosGame\"), Mp = DGv.getChild(\"Mapas\").toJSObject(), r = {}, cola = [];\n"
   "      (DGv.getChild(\"Config\").getChild(\"Expediciones\").getChild(\"Salidas\").toJSObject() || []).forEach(function (id) { if (Mp[id] && !r[id]) { r[id] = { desde: \"\" }; cola.push(id); } });\n"
   "      while (cola.length) { const a = cola.shift(); ((Mp[a].Ficha || {}).Portales || []).forEach(function (pt) { if (Mp[pt.Destino] && !r[pt.Destino]) { r[pt.Destino] = { desde: a }; cola.push(pt.Destino); } }); }\n"
   "      return r;\n"
   "    },\n"
   "    nombre: function (id) { const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Expediciones\").getChild(\"Mapas\"); return T.hasChild(id) && T.getChild(id).hasChild(\"Nombre\") ? T.getChild(id).getChild(\"Nombre\").getAsString() : id; },\n"
   "    filas: function () {\n"
   "      const DGv = G().get(\"DatosGame\"), T = DGv.getChild(\"Textos\").getChild(\"Expediciones\"), t = function (k) { return T.getChild(k).getAsString(); };\n"
   "      const Mp = DGv.getChild(\"Mapas\").toJSObject(), Tm = T.getChild(\"Mapas\").toJSObject(), R = X.rutas();"),
  ("      return Object.keys(Mp).map(function (id) {\n        const m = Mp[id], f = m.Ficha || {}, x = Tm[id] || {};",
   "      return Object.keys(R).map(function (id) {\n        const m = Mp[id], f = m.Ficha || {}, x = Tm[id] || {};"),
  ("        if (game.lsProgreso && !game.lsProgreso.cumple(m.Requiere)) {",
   "        if (R[id].desde) { fila.ok = false; fila.boton = t(\"PorPortal\"); fila.lineas[1] = t(\"Desde\").replace(\"{mapa}\", X.nombre(R[id].desde)); return fila; }\n"
   "        if (game.lsProgreso && !game.lsProgreso.cumple(m.Requiere)) {"),
  ("        return fila;\n      });\n    }\n  };",
   "        return fila;\n      });\n    },\n"
   "    // Ficha del mapa: todo sale de datos (Ficha generada, Jefes, TablasLoot de sus cajas, Requiere). Botin = objetos con mas peso en las tablas de sus cajas.\n"
   "    ficha: function (id) {\n"
   "      const DGv = G().get(\"DatosGame\"), Mp = DGv.getChild(\"Mapas\").toJSObject(), m = Mp[id]; if (!m) return null;\n"
   "      const T = DGv.getChild(\"Textos\").getChild(\"Expediciones\"), t = function (k) { return T.getChild(k).getAsString(); }, L = game.lsInv, f = m.Ficha || {}, r = X.rutas()[id] || { desde: \"\" };\n"
   "      const EN = DGv.getChild(\"Enemigos\").toJSObject(), JE = DGv.getChild(\"Jefes\").toJSObject(), CT = DGv.getChild(\"Contenedores\").toJSObject(), TL = DGv.getChild(\"TablasLoot\").toJSObject();\n"
   "      const lista = function (o, fn) { return Object.keys(o || {}).map(function (k) { return fn(k, o[k]); }).join(\", \"); };\n"
   "      const peso = {}; Object.keys(f.Cajas || {}).forEach(function (c) { const tb = TL[(CT[c] || {}).TablaLoot] || {}; (tb.Entradas || []).forEach(function (e) { if (e.ItemId) peso[e.ItemId] = (peso[e.ItemId] || 0) + (e.Peso || 1) * f.Cajas[c]; }); });\n"
   "      const botin = Object.keys(peso).sort(function (a, b) { return peso[b] - peso[a]; }).slice(0, 4).map(L.nombre).join(\", \");\n"
   "      const zonas = (f.Zonas || []).reduce(function (s, z) { return s + z.Cantidad; }, 0), cumple = !game.lsProgreso || game.lsProgreso.cumple(m.Requiere);\n"
   "      const l = [r.desde ? t(\"Desde\").replace(\"{mapa}\", X.nombre(r.desde)) : t(\"DesdeSantuario\")];\n"
   "      if ((m.Requiere || []).length) l.push(t(\"Requiere\") + \": \" + m.Requiere.map(L.nombre).join(\", \") + (cumple ? \" \" + t(\"Cumplido\") : \"\"));\n"
   "      l.push(t(\"Enemigos\") + \": \" + lista(f.Enemigos, function (k, n) { return (((EN[k] || {}).Basico || {}).Nombre || k) + \" x\" + n; }) + (zonas ? \" (+\" + zonas + \" \" + t(\"Zonas\") + \")\" : \"\"));\n"
   "      if ((m.Jefes || []).length) l.push(t(\"Jefe\") + \": \" + m.Jefes.map(function (j) { return ((JE[j.Jefe] || {}).Nombre || j.Jefe) + \" \" + Math.round(j.Chance * 100) + \"%\"; }).join(\", \"));\n"
   "      if (botin) l.push(t(\"Botin\") + \": \" + botin);\n"
   "      l.push(t(\"Salidas\") + \": \" + (f.Extracciones || []).map(function (e) { return e.Nombre + \" \" + e.Tiempo + \" s\"; }).join(\", \"));\n"
   "      if ((f.Portales || []).length) l.push(t(\"Portales\") + \": \" + f.Portales.map(function (pt) { return X.nombre(pt.Destino); }).join(\", \"));\n"
   "      return { titulo: X.nombre(id) + \"   \" + t(\"Peligro\") + \" \" + (m.Peligro || 1) + \"/3\", lineas: l, imagen: m.Imagen || \"\", sinImagen: t(\"SinImagen\") };\n"
   "    }\n  };"))
parchea("U.pest = [];",
  ("  let lista = filas ? enCat() : null;\n",
   "  let lista = filas ? enCat() : null;\n"
   "  // Ficha (Config.UI.Paneles.<tipo>.Ficha): la fila elegida (U.menu.sel) se describe debajo de la lista, que se encoge a sus filas\n"
   "  const FI = lista && PNL.Ficha && typeof MN[PNL.Ficha] === \"function\" ? function (id) { return MN[PNL.Ficha](id); } : null;\n"
   "  if (FI) { LP.n = Math.min(LP.n, Math.max(1, lista.length)); if (!lista.some(function (f) { return f.id === U.menu.sel; })) U.menu.sel = lista.length ? lista[0].id : \"\"; }\n"),
  ("    if (b && b.pagina) { U.pag += b.pagina; U.sucio = true; }",
   "    if (FI && pulsa && !U.drag && !(b && b.pagina)) { const i = visibles.findIndex(function (f, k) { return dentro({ x: LP.x, y: LP.y + k * (LP.h + LP.gap) }, LP.w, LP.h); }); if (i >= 0 && visibles[i].id !== U.menu.sel) { U.menu.sel = visibles[i].id; U.sucio = true; } }\n"
   "    if (b && b.pagina) { U.pag += b.pagina; U.sucio = true; }"),
  ("    visibles.forEach(function (f, i) { const y = LP.y + i * (LP.h + LP.gap); rect(LP.x, y, LP.w, LP.h, TL.FondoFila, 255, TL.BordeFila); });",
   "    visibles.forEach(function (f, i) { const y = LP.y + i * (LP.h + LP.gap); rect(LP.x, y, LP.w, LP.h, TL.FondoFila, 255, FI && f.id === (U.menu || {}).sel ? \"255;255;255\" : TL.BordeFila); });\n"
   "    if (FI) { LP.fy = LP.y + LP.n * (LP.h + LP.gap) + 10; LP.fh = Math.max(140, oy + H - 60 - LP.fy); rect(LP.x - 6, LP.fy, LP.w + 12, LP.fh, TL.Fondo, TL.Opacidad, TL.Borde); rect(LP.x + 6, LP.fy + 10, 160, 90, \"34;34;40\", 255, TL.BordeFila); }"),
  ("      U.botones.forEach(function (k) { const t = texto(k.pagina",
   "      const fi = FI && U.menu && U.menu.sel ? FI(U.menu.sel) : null; // U.menu = null si una fila acaba de cerrar el panel\n"
   "      if (fi) {\n"
   "        if (fi.imagen) { const s = runtimeScene.createObject(\"UI_Inv_Icono\"); s.setLayer(\"Interfaz\"); s.setZOrder(1001); s.setAnimationName(fi.imagen); s.setScale(Math.min(152 / s.getWidth(), 82 / s.getHeight())); s.setPosition(LP.x + 86 - s.getWidth() / 2, LP.fy + 55 - s.getHeight() / 2); U.objs.push(s); }\n"
   "        else { const t = texto(fi.sinImagen || \"\", 0, 0, 12); t.setPosition(LP.x + 86 - t.getWidth() / 2, LP.fy + 55 - t.getHeight() / 2); }\n"
   "        texto(fi.titulo, LP.x + 178, LP.fy + 12, 16);\n"
   "        fi.lineas.forEach(function (l, j) { const y = LP.fy + 112 + j * 18; if (y < LP.fy + LP.fh - 16) texto(l.length > 70 ? l.slice(0, 68) + \"...\" : l, LP.x + 6, y, 13); });\n"
   "      }\n"
   "      U.botones.forEach(function (k) { const t = texto(k.pagina"))
parchea("U.pest = [];", ('U.pestL.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.menu.cat ?', 'U.pestL.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === (U.menu || {}).cat ?'))
guardar_validado(p, ruta)
