"""Fase 117 (ADR-052): el almacen General guarda cualquier cosa y Ordenar reparte todo el almacen.
- lsInv v26: acepta(seccion, objeto), secciones(objeto, preferida), meter(..., seccion) y ordenarAlijo(lista). El sitio libre de la cuadricula es el unico limite (se quitan cupo/usado/admite).
- Un objeto entra en la pestaña que miras si lo acepta; si no, en la de su categoria; si esta llena o cerrada, en General. Las demas secciones solo aceptan su categoria.
- Ordenar en el almacen: ordena todas las secciones y lleva a cada una lo suyo que este en General, mientras quepa.
Uso: python3 -I Herramientas/fases/fase117_almacen.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
cambia_js(p, "// Sis_Objetos: libreria compartida", ("version === 25", "version === 26"), ("    version: 25,", "    version: 26,"),
 ("""    // Almacen (ADR-031): categoria = Items.<Id>.Categoria o Config.Almacen.Categorias[Tipo] o "General". Cupo en celdas (Ancho x Alto de cada pila);
    // General = lo que queda del alijo (con las filas de las mejoras). Solo cuenta en el "Alijo"; lo que ya excede un cupo se queda (solo se frenan entradas nuevas).
""", """    // Almacen: categoria = Items.<Id>.Categoria o Config.Almacen.Categorias[Tipo] o "General". General acepta cualquier objeto; las demas secciones, solo su categoria (ADR-052).
"""),
 ("""    cupo: function (sec) { const g = L.gridAlijo(sec); return g.w * g.h; },
""", ""),
 ("""    usado: function (lista, sec) { return lista.reduce(function (s, e) { const t = L.tam(e.ItemId); return L.sec(e) === sec ? s + t.w * t.h : s; }, 0); },
    // true si cabe una pila nueva de ese objeto en el cupo de su categoria
    admite: function (lista, itemId) { const c = L.seccion(itemId), t = L.tam(itemId); return L.usado(lista, c) + t.w * t.h <= L.cupo(c); },
    // Mete una instancia en una cuadricula (array de variables): primero apila, luego busca hueco (en el Alijo, solo si hay cupo; sinCupo = migraciones y cargas).
    // Devuelve la cantidad que no cupo (0 = entro todo).
    meter: function (arrVar, inst, tipo, sinCupo) {""", """    acepta: function (sec, itemId) { return sec === "General" || sec === L.seccion(itemId); },
    // Secciones donde puede entrar, por orden: la preferida (la pestana que se ve) si lo acepta, la de su categoria y General
    secciones: function (itemId, pref) { return [pref, L.seccion(itemId), "General"].filter(function (s, i, a) { return s && L.acepta(s, itemId) && a.indexOf(s) === i; }); },
    // Ordena todo el alijo: cada seccion recibe lo suyo que este en General (si no cabe todo, se quedan alli los mas grandes) y luego se recoloca cada una.
    // -> { lista, movidos }. Una seccion que no se puede recolocar se deja como estaba: nunca se pierde nada.
    ordenarAlijo: function (lista) {
      const out = [], SS = Object.keys(L.almacenCfg().Secciones || {}), area = function (e) { const t = L.tam(e.ItemId); return t.w * t.h; };
      const guarda = function (l, s) { l.forEach(function (e) { e.Seccion = s; out.push(e); }); };
      let general = lista.filter(function (e) { return SS.indexOf(L.sec(e)) < 0; }), movidos = 0;
      SS.forEach(function (s) {
        const suyos = lista.filter(function (e) { return L.sec(e) === s; }), entran = general.filter(function (e) { return L.seccion(e.ItemId) === s; }).sort(function (a, b) { return area(a) - area(b); });
        let r = L.ordenar(suyos.concat(entran), L.gridAlijo(s));
        while (!r && entran.length) { entran.pop(); r = L.ordenar(suyos.concat(entran), L.gridAlijo(s)); }
        guarda(r || suyos, s); movidos += entran.length;
        general = general.filter(function (e) { return entran.indexOf(e) < 0; });
      });
      guarda(L.ordenar(general, L.gridAlijo("General")) || general, "General");
      return { lista: out, movidos: movidos };
    },
    // Mete una instancia en una cuadricula (array de variables): primero apila, luego busca hueco. En el Alijo, por secciones (sec = la preferida).
    // Devuelve la cantidad que no cupo (0 = entro todo).
    meter: function (arrVar, inst, tipo, sec) {"""),
 ("""      const S = tipo === "Alijo" ? L.seccion(inst.ItemId) : "", lista = arr(arrVar), grid = S ? L.gridAlijo(S) : L.grid(tipo), t = L.tam(inst.ItemId), max = L.maxPila(d);
""", """      const SS = tipo === "Alijo" ? L.secciones(inst.ItemId, sec) : [""], lista = arr(arrVar), t = L.tam(inst.ItemId), max = L.maxPila(d);
"""),
 ("""        const p = L.hueco(S ? lista.filter(function (e) { return L.sec(e) === S; }) : lista, t.w, t.h, grid);
        if (!p || (tipo === "Alijo" && !sinCupo && !L.admite(lista, inst.ItemId))) break;
""", """        let p = null, S = "";
        for (S of SS) if ((p = L.hueco(S ? lista.filter(function (e) { return L.sec(e) === S; }) : lista, t.w, t.h, S ? L.gridAlijo(S) : L.grid(tipo)))) break;
        if (!p) break;
"""),
 ("""L.meter(alijoVar, inst, "Alijo", true)""", """L.meter(alijoVar, inst, "Alijo")"""))
cambia_js(p, "// Aplica Partida.Carga", ("""L.meter(A, e, "Alijo", true)""", """L.meter(A, e, "Alijo")""", 2))
cambia_js(p, "// Sis_Inventario (interfaz)",
 ("""  // Almacen (ADR-031): aviso si el cupo de la categoria impide meter el objeto en el alijo
  const avisoCupo = function (lista, itemId) {
    if (L.admite(lista, itemId)) return;
    const c = L.seccion(itemId);
    L.aviso(runtimeScene, tx("CupoLleno").replace("{cat}", tx("Cat" + c)).replace("{n}", L.usado(lista, c)).replace("{max}", L.cupo(c)), 2);
  };
""", ""),
 ("""            const lista = d.v.toJSObject(), tt = L.tam(actual.ItemId), S = d.tipo === "Alijo" ? L.seccion(actual.ItemId) : "";
            const grid = p.hueco === "Mochila" && d.tipo === "Mochila" ? L.gridMochila(def) : S ? L.gridAlijo(S) : L.grid(d.tipo), mismos = S ? lista.filter(function (e) { return L.sec(e) === S; }) : lista;
            const pos = (!S || L.sec(d.e) === S) && L.libre(mismos, tt.w, tt.h, d.e.X, d.e.Y, grid) ? { x: d.e.X, y: d.e.Y } : L.hueco(mismos, tt.w, tt.h, grid);
            if (S) actual.Seccion = S;
            if (!pos || (d.tipo === "Alijo" && !L.admite(lista, actual.ItemId))) return false;
            actual.X""", """            const lista = d.v.toJSObject(), tt = L.tam(actual.ItemId), deS = d.tipo === "Alijo" ? L.sec(d.e) : "";
            let pos = null;
            for (const S of deS ? L.secciones(actual.ItemId, deS) : [""]) {
              const grid = p.hueco === "Mochila" && d.tipo === "Mochila" ? L.gridMochila(def) : S ? L.gridAlijo(S) : L.grid(d.tipo), mismos = S ? lista.filter(function (e) { return L.sec(e) === S; }) : lista;
              pos = S === deS && L.libre(mismos, tt.w, tt.h, d.e.X, d.e.Y, grid) ? { x: d.e.X, y: d.e.Y } : L.hueco(mismos, tt.w, tt.h, grid);
              if (pos) { if (S) actual.Seccion = S; break; }
            }
            if (!pos) return false;
            actual.X"""),
 ("""    const secOk = !p.sec || (d.tipo === "Alijo" ? L.sec(d.e) : L.seccion(d.e.ItemId)) === p.sec; // solo entran objetos de la seccion que se ve
    const cupoOk = p.tipo !== "Alijo" || d.tipo === "Alijo" || L.admite(lista, d.e.ItemId), hay = secOk && L.libre(propia, t.w, t.h, cx, cy, grid);
    return { x: p.x + cx * C, y: p.y + cy * C, w: t.w * C, h: t.h * C, ok: hay && cupoOk, cupoLleno: hay && !cupoOk, secMal""", """    const secOk = !p.sec || (d.tipo === "Alijo" && L.sec(d.e) === p.sec) || L.acepta(p.sec, d.e.ItemId); // General acepta todo; las demas, su categoria
    return { x: p.x + cx * C, y: p.y + cy * C, w: t.w * C, h: t.h * C, ok: secOk && L.libre(propia, t.w, t.h, cx, cy, grid), secMal"""),
 ("""L.meter(hasta.v, e, hasta.tipo);
      if (resto > 0) { e.Cantidad = resto; if (hasta.tipo === "Alijo") avisoCupo(hasta.v.toJSObject(), e.ItemId); devolver""", """L.meter(hasta.v, e, hasta.tipo, hasta.sec);
      if (resto > 0) { e.Cantidad = resto; if (hasta.tipo === "Alijo") L.aviso(runtimeScene, tx("AlmacenLleno"), 2); devolver"""),
 ("""if (dest.cupoLleno) avisoCupo(panelBajo.v.toJSObject(), d.e.ItemId); else if (dest.secMal)""", """if (dest.secMal)"""),
 ("(mochila y la seccion del almacen que se ve)", "(mochila; en el almacen, todas las secciones a la vez)"),
 ("""    const todo = bI.p.v.toJSObject(), S = bI.p.sec, otras = S ? todo.filter(function (e) { return L.sec(e) !== S; }) : [];
    const o = L.ordenar(S ? todo.filter(function (e) { return L.sec(e) === S; }) : todo, S ? L.gridAlijo(S) : L.grid(bI.p.tipo));
    if (o) bI.p.v.fromJSObject(otras.concat(o)); else L.aviso(runtimeScene, tx("NoOrdena"), 2);
""", """    const todo = bI.p.v.toJSObject(), A = bI.p === pAl ? L.ordenarAlijo(todo) : null, o = A ? A.lista : L.ordenar(todo, L.grid(bI.p.tipo));
    if (o) bI.p.v.fromJSObject(o);
    if (!o || A) L.aviso(runtimeScene, o ? tx("Ordenado").replace("{n}", A.movidos) : tx("NoOrdena"), 2);
"""))
DG = gvar(p, "DatosGame"); en = child(child(child(DG, "Idiomas"), "Traducciones"), "en")
for raiz, t in ((DG, {"AlmacenLleno": "No queda sitio en el almacen", "Ordenado": "Almacen ordenado: {n} objetos llevados a su seccion"}), (en, {"AlmacenLleno": "No room left in storage", "Ordenado": "Storage sorted: {n} items moved to their section"})):
    I = child(child(raiz, "Textos"), "Inventario"); I["children"] = [c for c in I["children"] if c["name"] != "CupoLleno"]
    for k, v in t.items(): setchild(I, k, v)
guardar(p, ruta); print("Fase 117: almacen General y ordenar todo")
