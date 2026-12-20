"""Fase 89: ordenar inventario y almacen, Tomar todo y comparar con lo que llevas puesto.
- lsInv v24 ordenar(lista, grid): junta pilas del mismo objeto y recoloca por categoria (Config.Comercio.Categorias.Orden) y tamano; si no cabria todo prueba
  por tamano; si tampoco, null (no se toca nada). Boton «Ordenar» junto a la mochila y en el almacen (solo la seccion que se ve).
- Boton «Tomar todo» bajo cajas y cuerpos: pasa a la mochila (o a su hueco de equipo libre, como el clic derecho) cada objeto ya descubierto; lo que no cabe se queda.
- lsRobot v7 comparar(): ademas de piezas y complementos, mochilas (capacidad y carga) y armas (stats de Textos.Inventario.StatsArma, actual -> nuevo);
  tambien carga y resistencias; nada si el objeto ya va puesto.
Uso: python3 Herramientas/fases/fase89_ordenar_tomar_comparar.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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




ORDENAR = r"""    // Ordenar (fase 89): junta pilas del mismo objeto y recoloca por categoria de tienda (Config.Comercio.Categorias.Orden) y tamano.
    // Si asi no cabe todo, prueba de mayor a menor; si tampoco, null (quien llama no toca nada). Devuelve una lista nueva.
    ordenar: function (lista, grid) {
      const CF = G().get("DatosGame").getChild("Config"), K = CF.hasChild("Comercio") ? CF.getChild("Comercio").getChild("Categorias").toJSObject() : {};
      const ord = function (e) { const t = (L.def(e.ItemId) || {}).Tipo, c = Object.keys(K).find(function (k) { return (K[k].Tipos || []).indexOf(t) >= 0; }); return c ? K[c].Orden : 999; };
      const area = function (e) { const t = L.tam(e.ItemId); return t.w * t.h; }, r = [];
      JSON.parse(JSON.stringify(lista)).forEach(function (e) {
        const d = L.def(e.ItemId), max = d ? L.maxPila(d) : 1;
        if (max > 1 && !e.Busqueda) r.forEach(function (o) { if (e.Cantidad > 0 && o.ItemId === e.ItemId && !o.Busqueda && o.Cantidad < max) { const n = Math.min(e.Cantidad, max - o.Cantidad); o.Cantidad += n; e.Cantidad -= n; } });
        if (e.Cantidad > 0) r.push(e);
      });
      const porTipo = function (a, b) { return ord(a) - ord(b) || area(b) - area(a) || (a.ItemId < b.ItemId ? -1 : a.ItemId > b.ItemId ? 1 : 0) || b.Cantidad - a.Cantidad; };
      const colocar = function (cmp) { const out = []; for (const e of r.slice().sort(cmp)) { const t = L.tam(e.ItemId), q = L.hueco(out, t.w, t.h, grid); if (!q) return null; e.X = q.x; e.Y = q.y; out.push(e); } return out; };
      return colocar(porTipo) || colocar(function (a, b) { return area(b) - area(a) || porTipo(a, b); });
    },
    hueco: function (lista, w, h, grid) {"""
edita("if (game.lsInv && game.lsInv.version === 23) return;", [
 ("if (game.lsInv && game.lsInv.version === 23) return;", "if (game.lsInv && game.lsInv.version === 24) return;"),
 ("    version: 23,", "    version: 24,"),
 ("    hueco: function (lista, w, h, grid) {", ORDENAR),
])

COMPARAR = r"""    // Compara 'e' con lo equipado en un hueco compatible (nada si 'e' ya va puesto o no hay con que). Piezas y complementos: integridad, proteccion,
    // velocidad, carga y resistencias; mochila: ademas capacidad; arma (fase 89): los stats de Textos.Inventario.StatsArma como "actual -> nuevo".
    comparar: function (e, raiz) {
      const d = e && L.def(e.ItemId);
      if (!d || ["pieza", "complemento", "mochila", "arma"].indexOf(d.Tipo) < 0) return "";
      const eq = raiz.getChild("Equipo").toJSObject() || {}, H = L.huecos(), R = game.lsRobot;
      if (Object.keys(eq).some(function (s) { return eq[s] && eq[s].uid === e.uid; })) return "";
      const k = Object.keys(H).find(function (s) { return L.encaja(d, s) && eq[s] && eq[s].ItemId; });
      if (!k) return "";
      const o = L.def(eq[k].ItemId), T = g.get("DatosGame").getChild("Textos").getChild("Jugador").getChild("Mod").toJSObject(), l = [];
      const sg = function (x) { return (x > 0 ? "+" : "") + x; }, n = function (x) { return Math.round(x * 100) / 100; };
      if (d.Tipo === "arma") {
        const am = R.modulos(raiz).arma, a = L.statsArma(e, am), b = L.statsArma(eq[k], am);
        g.get("DatosGame").getChild("Textos").getChild("Inventario").getChild("StatsArma").getAsString().split(/\s{2,}/).forEach(function (seg) {
          const m = seg.match(/\{(\w+)\}/), s = m && m[1];
          if (s && typeof a[s] === "number" && typeof b[s] === "number" && n(a[s]) !== n(b[s])) l.push(seg.replace(m[0], n(b[s]) + " -> " + n(a[s])));
        });
      } else {
        const a = R.mod(d), b = R.mod(o), EST = g.get("DatosGame").getChild("Estados").toJSObject();
        if (d.Tipo === "mochila" && (d.CapAncho !== o.CapAncho || d.CapAlto !== o.CapAlto)) l.push(T.Capacidad + " " + o.CapAncho + "x" + o.CapAlto + " -> " + d.CapAncho + "x" + d.CapAlto);
        if (a.Integridad !== b.Integridad) l.push(T.Integridad + " " + sg(a.Integridad - b.Integridad));
        if (Math.abs(a.Proteccion - b.Proteccion) > 1e-9) l.push(T.Proteccion + " " + sg(Math.round((a.Proteccion - b.Proteccion) * 100)) + "%");
        if (a.Velocidad !== b.Velocidad) l.push(T.Velocidad + " " + sg(Math.round((a.Velocidad / b.Velocidad - 1) * 100)) + "%");
        if (a.Carga !== b.Carga) l.push(T.Carga + " " + sg(n(a.Carga - b.Carga)) + " kg");
        Object.keys(Object.assign({}, a.Resist, b.Resist)).forEach(function (id) { const x = Math.round(((a.Resist[id] || 0) - (b.Resist[id] || 0)) * 100); if (x) l.push(T.Resiste + " " + (EST[id] ? EST[id].Nombre : id) + " " + sg(x) + "%"); });
      }
      return T.Equipado + ": " + o.Nombre + " (" + (l.length ? l.join("  ") : T.Igual) + ")";
    },"""
edita("game.lsRobot.version !== 6", [
 ("game.lsRobot.version !== 6", "game.lsRobot.version !== 7"),
 ("    version: 6,\n    cfg:", "    version: 7,\n    cfg:"),
], bloques_=[("    // Compara una instancia 'e' con lo que hay equipado", "      return T.Equipado + \": \" + o.Nombre", COMPARAR)])
# el bloque sustituido termina en la linea del return: quitar el "}," que la seguia
b = bloque("game.lsRobot.version !== 7"); t = "\n".join(b["inlineCode"])
viejo = '(l.length ? l.join("  ") : T.Igual) + ")";\n    },\n    },'
assert t.count(viejo) == 1; b["inlineCode"] = t.replace(viejo, '(l.length ? l.join("  ") : T.Igual) + ")";\n    },').split("\n")

BOTONES = r"""  }
  // Ordenar (mochila y la seccion del almacen que se ve) y Tomar todo (cajas y cuerpos), fase 89: el clic actua antes de dibujar
  U.botInv = [{ k: "Ordenar", p: mochilaP, x: mochilaP.x + mochilaP.w * C + 10, y: mochilaP.y, w: 78, h: 22 }];
  if (pAl) U.botInv.push({ k: "Ordenar", p: pAl, x: pAl.x + pAl.w * C - 78, y: pAl.y - 52, w: 78, h: 22 });
  if (otroP && !otroP.tienda && otroP.tipo !== "Alijo") U.botInv.push({ k: "TomarTodo", p: otroP, x: otroP.x + otroP.w * C - 110, y: otroP.y + otroP.h * C + 10, w: 110, h: 26 });
  const bI = pulsa && !U.drag ? U.botInv.find(function (b) { return dentro(b, b.w, b.h); }) : null;
  if (bI && bI.k === "Ordenar") {
    const todo = bI.p.v.toJSObject(), S = bI.p.sec, otras = S ? todo.filter(function (e) { return L.sec(e) !== S; }) : [];
    const o = L.ordenar(S ? todo.filter(function (e) { return L.sec(e) === S; }) : todo, S ? L.gridAlijo(S) : L.grid(bI.p.tipo));
    if (o) bI.p.v.fromJSObject(otras.concat(o)); else L.aviso(runtimeScene, tx("NoOrdena"), 2);
    U.sucio = true;
  } else if (bI) { // como el clic derecho, objeto a objeto; lo que no se ve (sin descubrir) se queda
    const visibles = function () { return bI.p.v.toJSObject().filter(function (e) { return !L.oculto(e); }); };
    visibles().forEach(function (e) { const x = visibles().find(function (z) { return z.uid === e.uid; }); if (x) moverRapido(bI.p, x); });
    if (visibles().length) L.aviso(runtimeScene, tx("NoCabeTodo"), 2);
    U.sucio = true;
  }"""
edita("fases 83 y 87", [
 ('    L.aviso(runtimeScene, tc(r.ok ? "TratoHecho" : r.motivo), 2); U.sucio = true;\n  }', '    L.aviso(runtimeScene, tc(r.ok ? "TratoHecho" : r.motivo), 2); U.sucio = true;\n' + BOTONES),
 ('  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat ?', '  U.botInv.forEach(function (b) { const s = dentro(b, b.w, b.h); rect(b.x, b.y, b.w, b.h, s ? "70;120;190" : "50;50;60", 255, s ? "255;255;255" : "90;90;100"); });\n  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat ?'),
 ('      lista.forEach(dibujarItem);\n    });', '      lista.forEach(dibujarItem);\n    });\n    U.botInv.forEach(function (b) { const t = texto(tx(b.k), 0, 0, 12); t.setPosition(b.x + (b.w - t.getWidth()) / 2, b.y + (b.h - t.getHeight()) / 2); });'),
])

# ---------- textos ----------
DG = gvar(p, "DatosGame"); TX = child(DG, "Textos"); EN = child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos")
assert child(child(TX, "Inventario"), "Ordenar") is None, "ya aplicada"
for T, M in ((child(TX, "Inventario"), {"Ordenar": "Ordenar", "TomarTodo": "Tomar todo", "NoOrdena": "No se puede ordenar: no cabría todo", "NoCabeTodo": "No cabe todo en la mochila"}),
             (child(EN, "Inventario"), {"Ordenar": "Sort", "TomarTodo": "Take all", "NoOrdena": "Can't sort: not everything would fit", "NoCabeTodo": "Not everything fits in your backpack"}),
             (child(child(TX, "Jugador"), "Mod"), {"Capacidad": "Capacidad"}), (child(child(EN, "Jugador"), "Mod"), {"Capacidad": "Capacity"})):
    for k, v in M.items(): setchild(T, k, v)
guardar_validado(p, ruta); print("fase 89 aplicada")
