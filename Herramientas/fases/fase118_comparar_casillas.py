"""Fase 118 (ADR-053): ficha de comparar y casillas del inventario.
- lsRobot v9: comparar(e, raiz) devuelve datos {con, filas[{t, a, b, d, s}]} (a = lo equipado, b = lo nuevo, d = diferencia, s = 1 mejora / -1 empeora / 0 igual); la dibuja Sis_Inventario con los dos iconos.
- Aspecto y stats donde menos es mejor: Config.UI.Comparar. Casillas: Config.Inventario.Celda 36 (antes 40), rejilla con lineas visibles (Config.UI.Casilla), complementos y ranuras de armado mas pequeños.
- Iconos del inventario recortados a su dibujo (assets/iconos/, sin el margen transparente que los hacia diminutos). Necesita Pillow solo al ejecutar esta fase.
Uso: python3 -I Herramientas/fases/fase118_comparar_casillas.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, re
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
DG = gvar(p, "DatosGame"); UI = child(child(DG, "Config"), "UI"); en = child(child(child(DG, "Idiomas"), "Traducciones"), "en")
setchild(UI, "Casilla", {"Fondo": "30;30;36", "Linea": "84;86;104", "Grosor": 2})
setchild(UI, "Comparar", {"Ancho": 360, "Fila": 18, "Mejor": "90;220;110", "Peor": "240;90;80", "Igual": "170;170;178", "MenosEsMejor": ["Cadencia", "Peso", "Ruido", "Spread", "TiempoRecarga"]})
child(child(child(DG, "Config"), "Inventario"), "Celda")["value"] = 36
for k in ("Acc1", "Acc2", "Acc3"):
    h = child(child(child(DG, "Jugador"), "Equipo"), k); child(h, "Ancho")["value"] = child(h, "Alto")["value"] = 1.5
for raiz, t in ((DG, "NUEVO"), (en, "NEW")): setchild(child(child(raiz, "Textos"), "Inventario"), "Nuevo", t)

from PIL import Image
raiz_p = os.path.dirname(os.path.abspath(ruta)); os.makedirs(os.path.join(raiz_p, "assets/iconos"), exist_ok=True); R = p["resources"]["resources"]
for a in next(o for o in p["objects"] if o["name"] == "UI_Inv_Icono")["animations"]:
    sp = a["directions"][0]["sprites"][0]; rec = next(r for r in R if r["name"] == sp["image"]); im = Image.open(os.path.join(raiz_p, rec["file"])).convert("RGBA"); f = "assets/iconos/%s.png" % a["name"]
    im.crop(im.getbbox()).save(os.path.join(raiz_p, f)); R.append({**copy.deepcopy(rec), "file": f, "name": f}); R[-1].pop("metadata", None); sp["image"] = f

b = bloque_js(p, "// Integridad del robot"); s = "\n".join(b["inlineCode"])
ini = s.index("    // Compara 'e' con lo equipado"); fin = s.index("    // Integridad maxima con un dano estructural dado")
s = s[:ini] + """\
    // Compara 'e' con lo equipado en un hueco compatible; null si 'e' ya va puesto o no hay con que. -> { con (instancia equipada), filas [{ t, a, b, d, s }] }
    // t = stat, a = equipado, b = nuevo, d = diferencia (textos); s = 1 mejora, -1 empeora, 0 igual (Config.UI.Comparar.MenosEsMejor: stats donde bajar es mejor).
    // Armas: los stats de Textos.Inventario.StatsArma con sus accesorios. Piezas, complementos y mochilas: los de su Mod, capacidad, durabilidad y peso.
    comparar: function (e, raiz) {
      const d = e && L.def(e.ItemId);
      if (!d || ["pieza", "complemento", "mochila", "arma"].indexOf(d.Tipo) < 0) return null;
      const eq = raiz.getChild("Equipo").toJSObject() || {}, H = L.huecos(), R = game.lsRobot;
      if (Object.keys(eq).some(function (s) { return eq[s] && eq[s].uid === e.uid; })) return null;
      const k = Object.keys(H).find(function (s) { return L.encaja(d, s) && eq[s] && eq[s].ItemId; });
      if (!k) return null;
      const DG = g.get("DatosGame"), TI = DG.getChild("Textos").getChild("Inventario"), T = DG.getChild("Textos").getChild("Jugador").getChild("Mod").toJSObject(), menos = DG.getChild("Config").getChild("UI").getChild("Comparar").getChild("MenosEsMejor").toJSObject();
      const o = L.def(eq[k].ItemId), filas = [], n = function (x) { return Math.round(x * 100) / 100; }, nombre = {};
      TI.getChild("StatsArma").getAsString().split(/\\s{2,}/).forEach(function (seg) { const m = seg.match(/\\{(\\w+)\\}/); if (m) nombre[m[1]] = seg.replace(m[0], "").trim(); });
      const fila = function (t, a, b, un, id, ta, tb) { // ta/tb: texto propio (capacidad); un = unidad
        const x = n(b - a); filas.push({ t: t, a: ta || n(a) + un, b: tb || n(b) + un, d: x ? (x > 0 ? "+" : "") + x + (ta ? "" : un) : T.Igual, s: x ? ((x > 0) === (menos.indexOf(id) < 0) ? 1 : -1) : 0 });
      };
      const si = function (t, a, b, un, id) { if (a || b) fila(t, a || 0, b || 0, un, id); }; // un stat que ninguno toca no sale
      if (d.Tipo === "arma") {
        const am = R.modulos(raiz).arma, a = L.statsArma(eq[k], am), b = L.statsArma(e, am);
        Object.keys(nombre).forEach(function (s) { if (typeof a[s] === "number" && typeof b[s] === "number") fila(nombre[s], a[s], b[s], "", s); });
      } else {
        const con = function (x) { const m = R.mod(x), ch = x.DurabilidadMax > 0; if (ch) { m.Proteccion += x.Proteccion || 0; m.Velocidad *= x.Velocidad > 0 ? x.Velocidad : 1; } return m; }; // chaleco: su proteccion y velocidad van fuera de Mod
        const a = con(o), b = con(d), EST = DG.getChild("Estados").toJSObject(), claves = function (x, y) { return Object.keys(Object.assign({}, x, y)); };
        if (d.Tipo === "mochila") fila(T.Capacidad, o.CapAncho * o.CapAlto, d.CapAncho * d.CapAlto, "", "", o.CapAncho + "x" + o.CapAlto, d.CapAncho + "x" + d.CapAlto);
        si(T.Integridad, a.Integridad, b.Integridad, "", "Integridad"); si(T.Proteccion, a.Proteccion * 100, b.Proteccion * 100, "%", "Proteccion");
        si(T.Velocidad, (a.Velocidad - 1) * 100, (b.Velocidad - 1) * 100, "%", "Velocidad"); si(T.Carga, a.Carga, b.Carga, " kg", "Carga");
        claves(a.Resist, b.Resist).forEach(function (id) { si(T.Resiste + " " + (EST[id] ? EST[id].Nombre : id), (a.Resist[id] || 0) * 100, (b.Resist[id] || 0) * 100, "%", id); });
        const am = a.Arma.Mult || {}, bm = b.Arma.Mult || {}, as = a.Arma.Suma || {}, bs = b.Arma.Suma || {};
        claves(am, bm).forEach(function (s) { si(T.Arma + ": " + (nombre[s] || s), ((am[s] || 1) - 1) * 100, ((bm[s] || 1) - 1) * 100, "%", s); });
        claves(as, bs).forEach(function (s) { si(T.Arma + ": " + (nombre[s] || s), as[s], bs[s], "", s); });
        si(TI.getChild("Durabilidad").getAsString().split(" ")[0], o.DurabilidadMax, d.DurabilidadMax, "", "Durabilidad");
      }
      si(TI.getChild("Peso").getAsString(), L.pesoDe(eq[k]), L.pesoDe(e), " kg", "Peso");
      return { con: eq[k], filas: filas };
    },
""" + s[fin:]
v = re.findall(r"lsRobot\.version !== (\d+)|version: (\d+)", s); print("lsRobot", v)
s = s.replace("version !== 8", "version !== 9").replace("version: 8,", "version: 9,"); b["inlineCode"] = s.split("\n")

cambia_js(p, "// Sis_Inventario (interfaz)",
 ("const limpiar = function () { U.objs.forEach(function (o) { o.deleteFromScene(); }); U.objs = []; U.tip = null; };", "const limpiar = function () { U.objs.forEach(function (o) { o.deleteFromScene(); }); U.objs = []; U.tip = null; U.cmp = { clave: \"\", objs: [] }; };"),
 ("""  const paneles = [];
""", """  const xHueco = function (x0, h) { return x0 + h.Pos.Col * (2 * C + 14) + (2 - h.Ancho) * C / 2; }; // un hueco mas estrecho (complementos) va centrado en su columna
  const paneles = [];
"""),
 ("x: xPartes + h.Pos.Col * (2 * C + 14), y:", "x: xHueco(xPartes, h), y:"),
 ("x: arma ? xA : xE + h.Pos.Col * (2 * C + 14), y:", "x: arma ? xA : xHueco(xE, h), y:"),
 ("x: ox + 40 + i * (2 * C + 12), y: mochilaP.y + gm.h * C + 66, w: 2, h: 1,", "x: ox + 40 + i * (1.6 * C + 10), y: mochilaP.y + gm.h * C + 66, w: 1.6, h: 1,"),
 ("""    if (p.slot) rect(p.x, p.y, p.w * C, p.h * C, "34;34;40", 255, "60;60;70");
    else for (let j = 0; j < p.h; j++) for (let i = 0; i < p.w; i++) rect(p.x + i * C, p.y + j * C, C, C, "34;34;40", 255, "60;60;70");
""", """    rect(p.x, p.y, p.w * C, p.h * C, CA.Fondo, 255, null); // casillas: fondo y una linea por fila y columna (no un rectangulo por casilla)
    const gr = CA.Grosor, nx = p.slot ? 1 : p.w, ny = p.slot ? 1 : p.h, aw = p.w * C, ah = p.h * C;
    for (let i = 0; i <= nx; i++) rect(p.x + i * aw / nx - gr / 2, p.y - gr / 2, gr, ah + gr, CA.Linea, 255, null);
    for (let j = 0; j <= ny; j++) rect(p.x - gr / 2, p.y + j * ah / ny - gr / 2, aw + gr, gr, CA.Linea, 255, null);
"""),
 ("""  const KC = game.lsStats &&""", """  const CA = UIc.getChild("Casilla").toJSObject();
  const KC = game.lsStats &&"""),
 ("""if (p.slot && !lista.length) texto(p.etiqueta, p.x + 4, p.y + 2, 12);""", """if (p.slot && !lista.length) texto(p.etiqueta, p.x + 4, p.y + 2, p.w < 2 ? 11 : 12, p.w * C - 5, p.h * C - 4);"""),
 ("""const modTxt = RO ? RO.resumen(def).join("  ") : "", cmpTxt = RO ? RO.comparar(e, raiz) : "";""", """const cm = RO ? RO.comparar(e, raiz) : null, modTxt = RO && !cm ? RO.resumen(def).join("  ") : ""; // con comparacion, los stats van en su tabla"""),
 ("""      const stTxt = st ?""", """      const stTxt = st && !cm ?"""),
 (""" + (cmpTxt ? "\\n" + cmpTxt : "")""", ""),
 ("""      U.tip.setPosition(Math.min(mx + 18, ox + W - U.tip.getWidth() - 12), Math.min(my + 18, oy + H - U.tip.getHeight() - 12));
""", """      const cw = cm ? CM.Ancho : 0, ch = cm ? 122 + cm.filas.length * CM.Fila : 0, an = Math.max(U.tip.getWidth(), cw), al = U.tip.getHeight() + (cm ? 12 + ch : 0);
      U.tip.setPosition(Math.max(ox + 8, Math.min(mx + 18, ox + W - an - 12)), Math.max(oy + 8, Math.min(my + 18, oy + H - al - 12)));
      comparacion(cm, e, U.tip.getX() - 6, U.tip.getY() + U.tip.getHeight() + 12);
"""),
 ('T.setFillColor("8;8;10"); T.setFillOpacity(235);', 'T.setFillColor("8;8;10"); T.setFillOpacity(250);'),
 ("""      T.drawRectangle(U.tip.getX() - 6, U.tip.getY() - 4, U.tip.getX() + U.tip.getWidth() + 6, U.tip.getY() + U.tip.getHeight() + 4);
    }
""", """      T.drawRectangle(U.tip.getX() - 6, U.tip.getY() - 4, U.tip.getX() - 6 + an + (cm ? 0 : 12), U.tip.getY() + U.tip.getHeight() + 4);
      if (cm) {
        const x = U.tip.getX() - 6, y = U.tip.getY() + U.tip.getHeight() + 12, caja = function (x0, y0, w, h, f, b) { T.setFillColor(f); T.setOutlineColor(b); T.setOutlineSize(b ? 1 : 0); T.drawRectangle(x0, y0, x0 + w, y0 + h); };
        caja(x, y, cw, ch, "8;8;10", CM.Igual);
        [cm.con, e].forEach(function (q, i) { caja(x + 8 + i * cw / 2, y + 22, cw / 2 - 16, 56, color(L.def(q.ItemId)), borde(L.def(q.ItemId))); });
        cm.filas.forEach(function (f, i) { if (i % 2 === 0) caja(x + 4, y + 114 + i * CM.Fila, cw - 8, CM.Fila, "30;30;36", null); });
      }
    } else comparacion(null);
"""),
 ("creados.push(texto(def.Corto || def.Nombre, r.x + 3, r.y + 2, 11, r.w - 6, r.h - 16));", "creados.push(r.w < 1.5 * C ? texto((def.Corto || def.Nombre).replace(/^(\\S{4})\\S{2,}.*/, '$1.'), r.x + 2, r.y + 2, 10, r.w - 2, r.h - 14) : texto(def.Corto || def.Nombre, r.x + 3, r.y + 2, 11, r.w - 6, r.h - 16));"),
 ("""  // Ficha del objeto bajo el raton (o la fija por Inspeccionar)
""", """  // Comparar (fase 118): los dos objetos con su icono y una fila por stat (equipado, nuevo, diferencia en color). Los textos se crean al cambiar de objeto; por fotograma solo se mueven.
  const CM = UIc.getChild("Comparar").toJSObject();
  const comparacion = function (cm, e, x, y) {
    const K = U.cmp || (U.cmp = { clave: "", objs: [] }), clave = cm ? cm.con.uid + e.uid + JSON.stringify(cm.filas) : "";
    if (clave !== K.clave) {
      const viejos = K.objs.map(function (q) { return q.o; }); viejos.forEach(function (o) { o.deleteFromScene(); }); U.objs = U.objs.filter(function (o) { return viejos.indexOf(o) < 0; });
      K.clave = clave; K.objs = [];
      const pon = function (o, z) { o.setZOrder(z || 1010); K.objs.push({ o: o, x: o.getX(), y: o.getY() }); return o; };
      const der = function (s, xr, yy, c) { const t = texto(s, 0, yy, 13); t.setPosition(xr - t.getWidth(), yy); t.setColor(c); pon(t); };
      if (cm) {
        const m = CM.Ancho / 2, TM = TJ.getChild("Mod").getChild("Equipado").getAsString().toUpperCase();
        [[cm.con, TM], [e, tx("Nuevo")]].forEach(function (q, i) {
          const x0 = 8 + i * m; pon(texto(q[1], x0, 4, 12)).setColor(CM.Igual);
          dibujarItem({ e: Object.assign({}, q[0], { Tienda: undefined, Cantidad: 1 }), x: x0, y: 22, w: m - 16, h: 56 }).forEach(function (o) { pon(o); });
          pon(texto(L.nombre(q[0].ItemId), x0, 82, 13, m - 16, 30));
        });
        cm.filas.forEach(function (f, i) {
          const yy = 115 + i * CM.Fila, c = f.s > 0 ? CM.Mejor : f.s < 0 ? CM.Peor : CM.Igual;
          pon(texto(f.t, 8, yy, 13, 140, CM.Fila)); der(f.a, 204, yy, CM.Igual); der(f.b, 264, yy, c); der(f.d, CM.Ancho - 8, yy, c);
        });
      }
    }
    K.objs.forEach(function (q) { q.o.setPosition(x + q.x, y + q.y); });
  };
  // Ficha del objeto bajo el raton (o la fija por Inspeccionar)
"""))
setchild(child(child(DG, "Items"), "Compensador"), "Corto", "Freno")  # "Comp." se confundia con Componentes
guardar(p, ruta); print("Fase 118: comparar y casillas")
