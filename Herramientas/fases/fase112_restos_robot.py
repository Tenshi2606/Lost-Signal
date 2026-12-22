"""Fase 112 (ADR-046, Docs/22): al registrar un robot se ven sus huecos como los del jugador.
- lsEnemigos v12: botin() -> {Equipo {hueco: objeto, vacio o Destruido}, Lleva []}. Los huecos son las claves de Enemigos.<X>.Equipo: cada robot, su interfaz.
- El cuerpo guarda Equipo; Sis_Contenedores lo pasa al panel (Cajas[Id].Equipo) y Sis_Inventario lo dibuja con las posiciones de Jugador.Equipo.<Hueco>.Pos.
- Robots con un arma y sus tres complementos (sin Arma2; el codigo la sigue admitiendo si se anade la clave).
Uso: python3 -I Herramientas/fases/fase112_restos_robot.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame")
for e in child(DG, "Enemigos")["children"]:
    q = child(e, "Equipo")
    if not q or not q["children"]: continue
    d = to_py(q); d.pop("Arma2", None); setchild(e, "Equipo", dict(sorted({**d, "Acc1": "", "Acc2": "", "Acc3": ""}.items())))
cu = child(child(DG, "Contenedores"), "Cuerpo"); setchild(cu, "Ancho", 5); setchild(cu, "Alto", 5)  # cabe bajo el arma, junto a las piezas
EN = child(child(child(DG, "Idiomas"), "Traducciones"), "en")
for raiz, t in ((DG, {"Destruido": "DESTRUIDO", "OtrosObjetos": "LLEVABA ENCIMA"}), (EN, {"Destruido": "DESTROYED", "OtrosObjetos": "CARRIED"})):
    for k, v in t.items(): setchild(child(child(raiz, "Textos"), "Inventario"), k, v)

cambia_js(p, "// Sis_Enemigos: libreria", ("version === 11", "version === 12"), ("version: 11", "version: 12"),
 ("    // Lo que deja al morir ademas de su Tabla: Loot {Arma y Piezas 0-1 (cada cosa puesta, con su desgaste; el arma sale descargada)", """    // Lo que deja al morir ademas de su Tabla: { Equipo {un hueco por clave de Enemigos.<X>.Equipo: el objeto, vacio, o vacio con Destruido = ItemId}, Lleva [municion y objetos] }.
    // Loot {Arma y Piezas 0-1 (que cada cosa puesta sobreviva, con su desgaste; el arma sale descargada)"""),
 ("l = DGm.getChild(\"Enemigos\").getChild(nombre).getChild(\"Loot\").toJSObject() || {}, eq = e.lsEquipo || {}, out = [];", "def = DGm.getChild(\"Enemigos\").getChild(nombre).toJSObject(), l = def.Loot || {}, eq = e.lsEquipo || {}, out = [], puesto = {};"),
 ("""      Object.keys(eq).forEach(function (h) {
        const i = eq[h], arma = L.armaId(i);
        if (Math.random() < ((arma ? l.Arma : l.Piezas) || 0)) { if (arma) i.Estado.Cargador = 0; out.push(i); }
""", """      Object.keys(Object.assign({}, def.Equipo, eq)).forEach(function (h) {
        const i = eq[h], arma = i ? L.armaId(i) : "", vive = i && Math.random() < ((arma ? l.Arma : l.Piezas) || 0);
        if (vive && arma) i.Estado.Cargador = 0;
        puesto[h] = vive ? i : Object.assign(L.vacio(), { Destruido: i ? i.ItemId : "" });
"""), ("""pon(o.ItemId, o); });
      return out;""", """pon(o.ItemId, o); });
      return { Equipo: puesto, Lleva: out };"""))
cambia_js(p, "// Cuerpos: cada enemigo", ("if (EL) c.Lleva = EL.botin(o, nombre); // armas, piezas, municion y objetos de su Loot", "if (EL) Object.assign(c, EL.botin(o, nombre)); // Equipo (sus huecos) y Lleva (municion y objetos de su Loot)"))
cambia_js(p, "// Estado de cada mapa", ("Escala, Lleva [objetos puestos] }", "Escala, Equipo {hueco: objeto}, Lleva [objetos] }"))
cambia_js(p, "// Sis_Contenedores", ("(b.def.TablaLoot)).forEach(function (e) { L.meter(lista, e, b.def); });", "(b.def.TablaLoot)).forEach(function (e) { L.meter(lista, e, b.def); });\n      if (cu && cu.Equipo && Object.keys(cu.Equipo).length) r.getChild(\"Equipo\").fromJSObject(cu.Equipo); // lo puesto: sus huecos, a la vista desde el principio (fase 112)"),
 ("// lo que llevaba puesto (fase 103)", "// lo que llevaba (fase 103)"),
 ("titulo: b.def.Nombre, saqueo: enExp ? { o: o } : null };", "titulo: b.def.Nombre, saqueo: enExp ? { o: o } : null, equipo: r.hasChild(\"Equipo\") ? r.getChild(\"Equipo\") : null };"),
 ("    const vacio = abierto && (r.getChild(\"Contenido\").toJSObject() || []).length === 0;", "    const eq = abierto && r.hasChild(\"Equipo\") ? r.getChild(\"Equipo\").toJSObject() : {};\n    const vacio = abierto && (r.getChild(\"Contenido\").toJSObject() || []).length === 0 && !Object.keys(eq).some(function (h) { return eq[h].ItemId; });"))
cambia_js(p, "// Sis_Inventario (interfaz)",
 ("// shortcut: sin rotar objetos", """// Restos de un robot (fase 112): U.equipo = sus huecos (Cajas[Id].Equipo), dibujados como los del jugador (mismas Pos y etiquetas) con lo que llevaba encima debajo del arma. Panel con cuerpo: true.
// shortcut: sin rotar objetos"""),
 ("tienda, menu, saqueo) {", "tienda, menu, saqueo, equipo) {"), ("menu: menu || null, pag: 0", "menu: menu || null, equipo: equipo || null, pag: 0"),
 ("p.menu, p.saqueo); }", "p.menu, p.saqueo, p.equipo); }"), ("otro: null, tienda: null, trato: null", "otro: null, equipo: null, tienda: null, trato: null"),
 ("""titulo: U.otroTitulo, tienda: U.tienda, sec: sec };
    paneles.push(otroP);""", """titulo: U.otroTitulo, tienda: U.tienda, sec: sec };
    paneles.push(otroP);
    if (U.equipo) {
      const xE = ox + W - 40 - (6 * C + 28), xA = xE - 5 * C - 12; let nA = 0; // piezas a la derecha (3 columnas) y armas a su izquierda, como en el jugador
      Object.keys(U.equipo.getAllChildren()).forEach(function (k) {
        const h = J.Equipo[k], arma = h && h.Acepta === "arma"; if (!arma && !(h && h.Pos)) { console.warn("[Inventario] hueco sin sitio en los restos: " + k); return; }
        const v = U.equipo.getChild(k);
        paneles.push({ slot: true, cuerpo: true, hueco: k, x: arma ? xA : xE + h.Pos.Col * (2 * C + 14), y: fila(arma ? nA : h.Pos.Fila), w: h.Ancho, h: h.Alto, v: v, roto: v.toJSObject().Destruido || "",
          titulo: arma && !nA ? U.otroTitulo : "", etiqueta: arma ? k.replace("Arma", "") : h.Etiqueta || k });
        if (arma) nA++;
      });
      Object.assign(otroP, { x: xA, y: fila(nA) + 22, titulo: nA ? tx("OtrosObjetos") : U.otroTitulo });
    }"""),
 ('if (p.hueco !== "Mochila" || cabeMochila(null)) return true;', 'if (p.hueco !== "Mochila" || p.cuerpo || cabeMochila(null)) return true;'),
 ('(p.hueco !== "Mochila" || cabeMochila(def)) };', '(p.hueco !== "Mochila" || p.cuerpo || cabeMochila(def)) };'),
 ("const huecoLibre = p.slot ? null : paneles.find(function (s) { return s.slot && acepta(s,", "const huecoLibre = p.slot && !p.cuerpo ? null : paneles.find(function (s) { return s.slot && !s.cuerpo && acepta(s,"),
 ("""    visibles().forEach(function (e) { const x = visibles()""", """    const puestos = function () { return paneles.filter(function (q) { return q.cuerpo && q.v.toJSObject().ItemId; }); };
    puestos().forEach(function (q) { moverRapido(q, q.v.toJSObject()); }); // los huecos de los restos tambien
    visibles().forEach(function (e) { const x = visibles()"""),
 ('if (visibles().length) L.aviso', 'if (visibles().length || puestos().length) L.aviso'),
 ("if (p.slot && !lista.length) texto(p.etiqueta, p.x + 4, p.y + 2, 12);", """if (p.slot && !lista.length) texto(p.etiqueta, p.x + 4, p.y + 2, 12);
      if (p.roto && !lista.length) { const dr = L.def(p.roto) || {}; texto((dr.Corto || dr.Nombre || p.roto) + " " + tx("Destruido"), p.x + 4, p.y + 20, 11, p.w * C - 8, p.h * C - 22).setColor("200;90;80"); } // lo llevaba, pero no ha sobrevivido"""))
guardar(p, ruta); print("Fase 112: restos de los robots con sus huecos")
