"""Fase 65 (bloque D): saqueo contextual y tiempo de recogida.
- Selector comun en Sis_Contenedores: FUENTES = [{obj, tipo (de DatosGame.Interaccion.Tipos), clase, rango, info(o)}]. info devuelve
  {nombre, accion, vacio, usar()} o null (no valido). Cada tipo conserva su logica: caja/cuerpo buscan y abren, el suelo empieza la recogida.
  Otro interactuable = otra entrada en FUENTES (sin tocar el selector).
- Seleccion estable: se mantiene el objetivo mientras sea valido; sin rueda cambia al mas cercano solo si esta Config.Saqueo.Histeresis px
  mas cerca. La rueda (Input.Rueda, Sis_Input) recorre los objetivos en orden fijo y fija la eleccion; si desaparece, elige el mas cercano.
  Un solo aviso: [F] accion nombre · tipo  (i/n · rueda). Con varios, marca sobre el elegido.
- Recogida con tiempo: lsInv.tiempoRecogida(id) (v18) = Items.<Id>.TiempoRecogida o Base + (celdas-1) x PorCelda + Rareza x PorRareza,
  entre Min y Max (Config.Saqueo.Recogida). El objeto entra al terminar (recoger() de siempre: si no cabe se queda en el suelo).
  Cancela (sin perder nada): moverse, disparar, recibir dano, alejarse, rueda, abrir el inventario, objeto que desaparece. Max = 0 = al momento.
Uso: python3 Herramientas/fases/fase65_saqueo.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand)); return cand[0]
def parchea(marca, *pares):
    b = bloque(marca); t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
DG = gvar(p, "DatosGame"); CF = child(DG, "Config"); assert child(CF, "Saqueo") is None, "ya aplicada"
CF["children"].append(V("Saqueo", {"Histeresis": 24, "Recogida": {"Base": 0.25, "PorCelda": 0.06, "PorRareza": 0.15, "Min": 0.2, "Max": 1.5}}))
gvar(p, "Input")["children"].append(V("Rueda", 0))
TX = child(child(DG, "Textos"), "Expedicion"); TE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Expedicion")
for k, (es, en) in {"Rueda": ("rueda", "wheel"), "Recogiendo": ("Recogiendo", "Picking up"), "Vacio": ("vacío", "empty"),
                    "Clase": ({"Contenedor": "caja", "Cuerpo": "cuerpo", "Suelo": "suelo"}, {"Contenedor": "crate", "Cuerpo": "body", "Suelo": "ground"})}.items():
    TX["children"].append(V(k, es)); TE["children"].append(V(k, en))

# Sis_Input: rueda del raton -> Input.Rueda (+1 arriba, -1 abajo, 0 nada; InputManager.getMouseWheelDelta de gdjs)
parchea("// Apuntado + controles tactiles (Sis_Input",
  ("  const im = game.getInputManager();\n  const player = runtimeScene.getObjects(\"Player\")[0];",
   "  const im = game.getInputManager();\n  inp.getChild(\"Rueda\").setNumber(Math.sign(im.getMouseWheelDelta())); // fase 65: cambia de objetivo al saquear\n  const player = runtimeScene.getObjects(\"Player\")[0];"))

# lsInv v18: tiempo de recogida por datos
parchea("    perfilDefecto: function () {",
  ("if (game.lsInv && game.lsInv.version === 17) return;", "if (game.lsInv && game.lsInv.version === 18) return;"),
  ("    version: 17,", "    version: 18,"),
  ("    perfilDefecto: function () {",
   "    // Segundos para recoger un objeto del suelo (fase 65): Items.<Id>.TiempoRecogida o la formula de Config.Saqueo.Recogida (Max 0 = al momento)\n"
   "    tiempoRecogida: function (id) {\n"
   "      const c = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Saqueo\").getChild(\"Recogida\").toJSObject(), d = L.def(id);\n"
   "      if (d && typeof d.TiempoRecogida === \"number\") return Math.max(0, d.TiempoRecogida);\n"
   "      const t = c.Base + ((d ? d.Ancho * d.Alto : 1) - 1) * c.PorCelda + ((d && d.Rareza) || 0) * c.PorRareza;\n"
   "      return Math.min(c.Max, Math.max(c.Min, t));\n"
   "    },\n"
   "    perfilDefecto: function () {"))

# Sis_Contenedores: selector + recogida con tiempo
b = bloque("// Objetos del suelo (ItemRecolectable: ItemId, Cantidad, Cargador)")
t = "\n".join(b["inlineCode"])
viejo = "  if (est.getChild(\"Pausa\").getAsNumber() === 1 || est.getChild(\"Muerte\").getAsNumber() >= 1) return;"
assert t.count(viejo) == 1
t = t.replace(viejo, "  if (est.getChild(\"Pausa\").getAsNumber() === 1 || est.getChild(\"Muerte\").getAsNumber() >= 1) { runtimeScene.lsRecogida = null; return; } // abrir el inventario corta la recogida")
i0 = t.index("  let cerca = null;\n"); i1 = t.index("  const recoger = function (o) {"); i2 = t.index("  const libre = function (o)"); fin = t.rindex("})(runtimeScene);")
recoger = t[i1:i2]
nuevo = (
"  // ---------- Saqueo contextual (fase 65): un selector comun para cajas, cuerpos y suelo ----------\n"
"  // Contrato de una fuente: { obj, tipo (Interaccion.Tipos), clase (Textos.Expedicion.Clase), rango, info(o) -> { nombre, accion, vacio, usar() } | null }.\n"
"  // Otro interactuable de saqueo = otra entrada en FUENTES. La rueda (Input.Rueda) cambia el elegido; F (Interactuar) lo usa.\n"
+ recoger +
"  const libre = function (o) { return o.getVariables().get(\"Recogido\").getAsNumber() === 0; };\n"
"  const inp = g.get(\"Input\"), tactil = g.get(\"ConfigGame\").getChild(\"Input\").getChild(\"Tactil\").getAsNumber() === 1;\n"
"  const SQ = g.get(\"DatosGame\").getChild(\"Config\").getChild(\"Saqueo\"), CL = TX.getChild(\"Clase\");\n"
"  const dt = runtimeScene.getTimeManager().getElapsedTime() / 1000;\n"
"  const quieto = function () { return pv.get(\"Movimiento\").getChild(\"EstaMoviendose\").getAsNumber() !== 1 && inp.getChild(\"Disparo\").getAsNumber() !== 1 && pv.get(\"Dano\").getChild(\"Pendiente\").getAsNumber() <= 0; };\n"
"  const lienzo = function () { const l = runtimeScene.lsLupa || (runtimeScene.lsLupa = runtimeScene.createObject(\"UI_Inv_Dibujo\")); l.setLayer(\"\"); l.setZOrder(60); return l; };\n"
"  // Recogida en curso: el objeto entra al terminar; se corta sin perder nada\n"
"  const empezar = function (o) {\n"
"    const total = L.tiempoRecogida(o.getVariables().get(\"ItemId\").getAsString());\n"
"    if (total <= 0) recoger(o); else runtimeScene.lsRecogida = { o: o, t: 0, total: total };\n"
"  };\n"
"  const RC = runtimeScene.lsRecogida;\n"
"  if (RC) {\n"
"    const vivo = runtimeScene.getObjects(\"ItemRecolectable\").indexOf(RC.o) >= 0 && libre(RC.o);\n"
"    const d = vivo ? Math.hypot(RC.o.getCenterXInScene() - px, RC.o.getCenterYInScene() - py) : Infinity;\n"
"    if (!vivo || d > P.rango(\"Recoger\") * 1.5 || !quieto() || inp.getChild(\"Rueda\").getAsNumber() !== 0) { dbg(\"recogida cortada\"); runtimeScene.lsRecogida = null; }\n"
"    else {\n"
"      RC.t += dt;\n"
"      const ov = RC.o.getVariables(), cant = Math.max(1, ov.get(\"Cantidad\").getAsNumber());\n"
"      P.proponer(\"Buscando\", 0, \"[color=#ffdd66]\" + tx(\"Recogiendo\") + \" \" + L.nombre(ov.get(\"ItemId\").getAsString()) + (cant > 1 ? \" x\" + cant : \"\") + \" \" + Math.max(0, RC.total - RC.t).toFixed(1) + \"s[/color]\");\n"
"      const l = lienzo(), cx = RC.o.getCenterXInScene(), cy = RC.o.getY() - 14;\n"
"      l.setOutlineSize(0); l.setFillColor(\"20;20;24\"); l.setFillOpacity(160); l.drawCircle(cx, cy, 10);\n"
"      l.setFillColor(\"120;220;140\"); l.setFillOpacity(255); l.drawTorus(cx, cy, 7, 10, -90, -90 + 360 * Math.min(1, RC.t / RC.total));\n"
"      if (RC.t >= RC.total) { runtimeScene.lsRecogida = null; recoger(RC.o); } // una sola vez: se borra antes de meterlo\n"
"    }\n"
"  }\n"
"  const infoBuscable = function (o) {\n"
"    const b = datosDe(o); if (!b || !b.id) return null;\n"
"    const r = almacen.hasChild(b.id) ? almacen.getChild(b.id) : null;\n"
"    const total = enExp ? (b.def.Busqueda || 0) : 0;\n"
"    const buscado = total <= 0 || (r && r.getChild(\"Buscado\").getAsNumber() === 1);\n"
"    const abierto = !!r && r.hasChild(\"Contenido\");\n"
"    const resto = r ? Math.max(0, total - r.getChild(\"Progreso\").getAsNumber()) : total;\n"
"    const vacio = abierto && (r.getChild(\"Contenido\").toJSObject() || []).length === 0;\n"
"    return { nombre: b.def.Nombre, vacio: vacio, accion: buscado ? tx(abierto ? \"Registrar\" : \"Abrir\") : tx(\"Buscar\") + \" (\" + resto.toFixed(1) + \"s)\",\n"
"      usar: function () { dbg((buscado ? \"abrir \" : \"buscar \") + b.id); if (buscado) abrir(b); else runtimeScene.lsBusqueda = { o: o, b: b, total: total }; } };\n"
"  };\n"
"  const FUENTES = [\n"
"    { obj: \"Contenedor\", tipo: \"Contenedor\", clase: \"Contenedor\", rango: P.rango(\"Contenedor\"), info: infoBuscable },\n"
"    { obj: \"Cuerpo\", tipo: \"Contenedor\", clase: \"Cuerpo\", rango: P.rango(\"Contenedor\"), info: infoBuscable },\n"
"    { obj: \"ItemRecolectable\", tipo: \"Recoger\", clase: \"Suelo\", rango: P.rango(\"Recoger\"), info: function (o) {\n"
"      if (!libre(o)) return null;\n"
"      const ov = o.getVariables(), cant = Math.max(1, ov.get(\"Cantidad\").getAsNumber());\n"
"      return { nombre: L.nombre(ov.get(\"ItemId\").getAsString()) + (cant > 1 ? \" x\" + cant : \"\"), vacio: false, accion: tx(\"Recoger\"), usar: function () { empezar(o); } };\n"
"    } }\n"
"  ];\n"
"  // Clic / toque sobre un objeto del suelo a tu alcance: misma recogida (contorno amarillo \"Contorno\" con el raton encima)\n"
"  const sobre = function (o, x, y) { const m = 8; return x >= o.getAABBLeft() - m && x <= o.getAABBRight() + m && y >= o.getAABBTop() - m && y <= o.getAABBBottom() + m; };\n"
"  const alcance = function (o) { return Math.hypot(o.getCenterXInScene() - px, o.getCenterYInScene() - py) < P.rango(\"Recoger\"); };\n"
"  const hx = inp.getChild(\"ApuntarX\").getAsNumber(), hy = inp.getChild(\"ApuntarY\").getAsNumber();\n"
"  let bajo = null;\n"
"  for (const o of runtimeScene.getObjects(\"ItemRecolectable\")) {\n"
"    const encima = !tactil && !bajo && libre(o) && alcance(o) && sobre(o, hx, hy);\n"
"    if (encima) bajo = o;\n"
"    if (o.isEffectEnabled(\"Contorno\") !== encima) o.enableEffect(\"Contorno\", encima);\n"
"  }\n"
"  if (bajo) inp.getChild(\"Disparo\").setNumber(0); // clic para recoger, no para disparar\n"
"  if (inp.getChild(\"Tocar\").getAsNumber() === 1 && !runtimeScene.lsRecogida) {\n"
"    const tx0 = inp.getChild(\"TocarX\").getAsNumber(), ty0 = inp.getChild(\"TocarY\").getAsNumber();\n"
"    const t = runtimeScene.getObjects(\"ItemRecolectable\").find(function (o) { return libre(o) && alcance(o) && sobre(o, tx0, ty0); });\n"
"    if (t) { inp.getChild(\"Disparo\").setNumber(0); empezar(t); }\n"
"  }\n"
"  // Objetivos validos a tu alcance (no mientras buscas o recoges)\n"
"  const S = runtimeScene.lsSaqueo || (runtimeScene.lsSaqueo = { sel: null, manual: false, sid: 0 });\n"
"  const cands = [];\n"
"  if (!runtimeScene.lsBusqueda && !runtimeScene.lsRecogida) FUENTES.forEach(function (F) {\n"
"    runtimeScene.getObjects(F.obj).forEach(function (o) {\n"
"      const d = Math.hypot(o.getCenterXInScene() - px, o.getCenterYInScene() - py);\n"
"      if (d >= F.rango) return;\n"
"      const i = F.info(o); if (!i) return;\n"
"      if (!o.lsSid) o.lsSid = ++S.sid; // orden fijo para la rueda (no salta con la distancia)\n"
"      cands.push(Object.assign(i, { o: o, d: d, tipo: F.tipo, clase: F.clase }));\n"
"    });\n"
"  });\n"
"  cands.sort(function (a, b) { return (a.vacio - b.vacio) || (a.o.lsSid - b.o.lsSid); }); // los ya vaciados al final\n"
"  const cerca = cands.reduce(function (m, c) { return !m || (c.vacio === m.vacio ? c.d < m.d : !c.vacio) ? c : m; }, null);\n"
"  let sel = cands.find(function (c) { return c.o === S.sel; }) || null;\n"
"  if (!sel) { sel = cerca; S.manual = false; }\n"
"  else if (!S.manual && cerca !== sel && cerca.d + SQ.getChild(\"Histeresis\").getAsNumber() < sel.d) sel = cerca;\n"
"  const rueda = inp.getChild(\"Rueda\").getAsNumber();\n"
"  if (rueda !== 0 && cands.length > 1) { sel = cands[(cands.indexOf(sel) + (rueda > 0 ? -1 : 1) + cands.length) % cands.length]; S.manual = true; }\n"
"  S.sel = sel ? sel.o : null; S.n = cands.length;\n"
"  if (sel) {\n"
"    const k = cands.indexOf(sel) + 1;\n"
"    P.proponer(sel.tipo, sel.d, tecla + \"[color=#00ccff]\" + sel.accion + \"[/color] \" + sel.nombre + \" [color=#aaaaaa]· \" + (CL.hasChild(sel.clase) ? CL.getChild(sel.clase).getAsString() : sel.clase) +\n"
"      (sel.vacio ? \" (\" + tx(\"Vacio\") + \")\" : \"\") + (cands.length > 1 ? \"   \" + k + \"/\" + cands.length + \" · \" + tx(\"Rueda\") : \"\") + \"[/color]\");\n"
"    if (cands.length > 1) { const l = lienzo(), cx = sel.o.getCenterXInScene(), cy = sel.o.getY() - 6; l.setOutlineSize(0); l.setFillColor(\"255;221;0\"); l.setFillOpacity(230); l.drawCircle(cx, cy - 4, 3); }\n"
"    if (usar(sel.tipo)) sel.usar();\n"
"    else if (inp.getChild(\"Interactuar\").getAsNumber() === 1) dbg(\"F junto a \" + sel.nombre + \" pero gana '\" + g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() + \"'\");\n"
"  }\n")
t = t[:i0] + nuevo + t[fin:]
b["inlineCode"] = t.split("\n")
guardar(p, ruta)
print("fase 65 aplicada")
