"""Fase 74 (ajustes del bloque B + menu de objeto): 
- Texto de carga en verde (< 75 %), amarillo (cerca del limite) y rojo (por encima del maximo). La barra bajo la mochila se dibuja por fotograma (antes quedaba en la parte que solo se redibuja al cambiar).
- Tocar (clic y soltar sin mover) o mantener ~0,45 s un objeto abre un menu junto a el: Inspeccionar (arma = abre su panel de accesorios; otro objeto = deja fija su ficha hasta el siguiente clic)
  y Soltar (cualquier objeto, solo en expedicion; en el Santuario avisa). Arrastrar, clic derecho y doble toque (mover rapido) siguen igual; ya no se elige el arma solo por pulsarla.
Uso: python3 Herramientas/fases/fase74_menu_objeto.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
    assert len(cand) == 1, (marca, len(cand)); b = cand[0]; t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:90], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
DG = gvar(p, "DatosGame"); TI = child(child(DG, "Textos"), "Inventario"); assert child(TI, "Soltar") is None, "ya aplicada"
TI["children"] += [V("Inspeccionar", "Inspeccionar"), V("Soltar", "Soltar"), V("SoloExpedicion", "Solo se puede soltar en expedicion")]
TE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Inventario")
TE["children"] += [V("Inspeccionar", "Inspect"), V("Soltar", "Drop"), V("SoloExpedicion", "You can only drop items on an expedition")]

CARGA_VIEJA = '''      if (p === mochilaP && game.lsStats && game.lsStats.carga) { // carga (fase 73): barra y kg bajo la mochila; verde < 75 %, ambar < 100 %, rojo desde el 100 %
      const K = game.lsStats.carga(raiz), cl = K.pct >= 1 ? "220;70;60" : K.pct >= 0.75 ? "230;180;60" : "90;190;110", by = p.y + p.h * C + 8;
      rect(p.x, by, p.w * C, 4, "34;34;40", 255, null); rect(p.x, by, p.w * C * Math.min(1, K.pct), 4, cl, 255, null);
      texto(tx("Carga") + " " + (Math.round(K.peso * 10) / 10) + " / " + Math.round(K.max) + " kg", p.x, by + 6, 13);
    }
'''
CTX = '''  // ---------- Menu de un objeto (fase 74): tocar o mantener = Inspeccionar / Soltar ----------
  // U.ctx = { uid, x, y, w, h, ops[{k, x, y, w, h}] }. Arrastrar, clic derecho y doble toque siguen igual. Soltar vale para todos los objetos (solo en expedicion; el suelo no se guarda).
  const localiza = function (uid) { for (const q of paneles) { if (q.rapido !== undefined) continue; const r = items(q).find(function (z) { return !z.oculto && z.e.uid === uid; }); if (r) return { p: q, r: r }; } return null; };
  const abreCtx = function (uid) {
    const f = localiza(uid); if (!f) return;
    const ks = f.p.tienda ? ["Inspeccionar"] : ["Inspeccionar", "Soltar"], w = 130, h = 26, x = Math.min(f.r.x + f.r.w + 6, ox + W - w - 8), y = Math.min(f.r.y, oy + H - ks.length * (h + 2) - 8);
    U.ctx = { uid: uid, x: x, y: y, w: w, h: h, ops: ks.map(function (k, i) { return { k: k, x: x, y: y + i * (h + 2), w: w, h: h }; }) }; U.sucio = true;
  };
  const cierraCtx = function () { if (U.ctx) { U.ctx = null; U.sucio = true; } };
  const accionCtx = function (k, uid) {
    const f = localiza(uid); if (!f) return;
    if (k === "Inspeccionar") { if (L.armaId(f.r.e) && !f.p.tienda) U.armaSel = uid; else U.fijo = uid; U.sucio = true; return; }
    if (!enExp) { L.aviso(runtimeScene, tx("SoloExpedicion"), 2); return; }
    if (f.p.slot) f.p.v.fromJSObject(L.vacio()); else f.p.v.fromJSObject(f.p.v.toJSObject().filter(function (z) { return z.uid !== uid; }));
    if (tirarAlSuelo(f.r.e)) { if (U.armaSel === uid) U.armaSel = null; } else devolver({ e: f.r.e, v: f.p.v, slot: !!f.p.slot });
    U.sucio = true;
  };
  let ctxPulsado = false;
  if (pulsa) U.fijo = null;
  if (U.ctx && pulsa) {
    const op = U.ctx.ops.find(function (o) { return dentro(o, o.w, o.h); });
    if (op) { ctxPulsado = true; const uid = U.ctx.uid; cierraCtx(); accionCtx(op.k, uid); } else cierraCtx();
  }
'''
HOLD = '''  // Mantener pulsado ~0,45 s sin mover = abrir el menu del objeto (se cancela el arrastre y el objeto vuelve a su sitio)
  if (U.drag && down && U.toque && !U.ctx && Math.hypot(mx - U.toque.x, my - U.toque.y) < 8 && performance.now() - U.toque.t0 > 450) {
    const d = U.drag, uid = U.toque.uid; U.drag = null; U.toque = null; devolver(d); U.sucio = true; abreCtx(uid);
  }
'''
parchea("const mochilaP = {",
  ('[U.dib, U.dibTip].forEach(function (o) { if (o) o.deleteFromScene(); });\n    U.dib = null; U.dibTip = null;', '[U.dib, U.dibTip, U.dibCtx].forEach(function (o) { if (o) o.deleteFromScene(); });\n    U.dib = null; U.dibTip = null; U.dibCtx = null;'),
  ("Object.assign(U, { abierto: false, otro: null, tienda: null, menu: null, drag: null, soltarUIA: true });", "Object.assign(U, { abierto: false, otro: null, tienda: null, menu: null, drag: null, soltarUIA: true, ctx: null, fijo: null });"),
  # carga: barra por fotograma + texto coloreado
  (CARGA_VIEJA.replace("      if (p === mochilaP && game.lsStats", "    if (p === mochilaP && game.lsStats") if False else CARGA_VIEJA.lstrip(" "), ''),
  ('      if (p.titulo) texto(p.titulo + (p.slot ? "" :', '      if (p === mochilaP && KC) texto(tx("Carga") + " " + (Math.round(KC.peso * 10) / 10) + " / " + Math.round(KC.max) + " kg", p.x, p.y + p.h * C + 14, 13).setColor(colCarga(KC));\n      if (p.titulo) texto(p.titulo + (p.slot ? "" :'),
  ('  if (!U.saqueo) rect(ox, oy, W, H, "0;0;0", 90, null);', '  const KC = game.lsStats && game.lsStats.carga ? game.lsStats.carga(raiz) : null; // carga (fase 73/74): verde < 75 %, amarillo cerca del limite, rojo por encima del maximo\n  const colCarga = function (K) { return K.pct > 1 ? "235;70;60" : K.pct >= 0.75 ? "240;200;60" : "90;200;110"; };\n  if (!U.saqueo) rect(ox, oy, W, H, "0;0;0", 90, null);'),
  ('    rect(p.x - 6, p.y - 6, p.w * C + 12, p.h * C + 12, "16;16;20", 225, "90;90;100");', '    rect(p.x - 6, p.y - 6, p.w * C + 12, p.h * C + 12, "16;16;20", 225, "90;90;100");\n    if (p === mochilaP && KC) { const by = p.y + p.h * C + 8; rect(p.x, by, p.w * C, 4, "34;34;40", 255, null); rect(p.x, by, p.w * C * Math.min(1, KC.pct), 4, colCarga(KC), 255, null); }'),
  # menu
  ('  if (pulsa && !U.drag && itemBajo && puedeSacar(panelBajo)) {\n    const p = panelBajo;\n    U.toque = { uid: itemBajo.e.uid, x: mx, y: my };\n    if (L.armaId(itemBajo.e)) U.armaSel = itemBajo.e.uid;\n',
   CTX + '  if (pulsa && !U.drag && !ctxPulsado && itemBajo && puedeSacar(panelBajo)) {\n    const p = panelBajo;\n    U.toque = { uid: itemBajo.e.uid, x: mx, y: my, t0: performance.now() };\n'),
  ('  const dest = U.drag ? destino(U.drag) : null;', HOLD + '  const dest = U.drag ? destino(U.drag) : null;'),
  ('        U.ultToque = null;\n        const pB =', '        U.ultToque = null; cierraCtx();\n        const pB ='),
  ('      } else U.ultToque = { uid: uid, t: ahora };', '      } else { U.ultToque = { uid: uid, t: ahora }; abreCtx(uid); }'),
  ('    U.tip = texto("", 0, 0, 13,', '    if (U.ctx) U.ctx.ops.forEach(function (o) { texto(tx(o.k), o.x + 10, o.y + 5, 14).setZOrder(1011); });\n    U.tip = texto("", 0, 0, 13,'),
  ('  // Ficha del objeto bajo el raton\n', '''  // Menu de objeto (fase 74): fondo por fotograma por encima de los iconos; los textos se crean al abrirlo (arriba)
  if (!U.dibCtx) { U.dibCtx = runtimeScene.createObject("UI_Inv_Dibujo"); U.dibCtx.setLayer("Interfaz"); U.dibCtx.setZOrder(1008); }
  if (U.ctx) U.ctx.ops.forEach(function (o) { const Q = U.dibCtx; Q.setFillColor(dentro(o, o.w, o.h) ? "70;70;96" : "28;28;36"); Q.setFillOpacity(245); Q.setOutlineSize(1); Q.setOutlineColor("255;221;0"); Q.drawRectangle(o.x, o.y, o.x + o.w, o.y + o.h); });
  // Ficha del objeto bajo el raton (o la fija por Inspeccionar)
'''),
  ('    const e = !U.drag && itemBajo ? itemBajo.e : null;', '    const fj = U.fijo && !U.drag ? localiza(U.fijo) : null, e = !U.drag && !U.ctx && itemBajo ? itemBajo.e : (fj ? fj.r.e : null);'),
  ("// Doble toque/clic sobre un objeto = mover rapido (lo mismo que clic derecho; pensado para movil).", "// Doble toque/clic sobre un objeto = mover rapido (lo mismo que clic derecho; pensado para movil). Tocar o mantener un objeto = menu Inspeccionar / Soltar (fase 74)."))
guardar(p, ruta)
