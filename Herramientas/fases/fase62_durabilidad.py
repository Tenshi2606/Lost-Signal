"""Fase 62 (bloque A, supervivencia): durabilidad de equipo y vista del estado del equipo.
- Opcional por objeto: Items.<Id>.DurabilidadMax (> 0) + Desgaste. Estado en la instancia: Estado.Durabilidad (falta = llena). Sin cambio de guardado.
- Umbrales y colores: DatosGame.Config.Durabilidad {Danado, Critico (fraccion), Colores{Bueno, Danado, Critico, Roto}}. lsInv.dur(e) (v16).
- Armas: Items.Arma_*.DurabilidadMax/Desgaste (por bala gastada, en Sis_Expedicion). A 0 no disparan (Input.Disparo = 0 + aviso).
- Armaduras: solo se desgasta la parte del dano que absorbe el chaleco (antes contaba tambien la proteccion de los modulos).
- Rotas (0): la pieza/complemento no da nada (lsRobot.modulos v5), el chaleco no protege. No desaparecen; se reparan en la Mesa (todo el equipo).
- Suelo: ItemRecolectable.Durabilidad (-1 = sin dato) al tirar, al guardar/restaurar el mapa y al recoger.
- Inventario: barra de durabilidad en cada objeto, linea en la ficha; en la expedicion Tab abre "Estado del equipo" (panel de lista, lsRobot.filasEquipo).
Uso: python3 Herramientas/fases/fase62_durabilidad.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
assert child(CF, "Durabilidad") is None, "ya aplicada"
CF["children"].append(V("Durabilidad", {"Danado": 0.5, "Critico": 0.2,
    "Colores": {"Bueno": "70;180;90", "Danado": "220;180;60", "Critico": "220;90;50", "Roto": "200;40;40"}}))
IT = child(DG, "Items")
for k, mx in {"Arma_Pistola": 400, "Arma_Rifle": 600, "Arma_Escopeta": 200, "Arma_SK9": 450, "Arma_SB24": 700, "Arma_SKD9": 300}.items():
    it = child(IT, k); it["children"] += [V("DurabilidadMax", mx), V("Desgaste", 1)]
setchild(child(child(CF, "UI"), "Paneles"), "equipo", {"Lib": "lsRobot", "Filas": "filasEquipo", "Vacio": "Inventario.EquipoVacio"})
TI = child(child(DG, "Textos"), "Inventario")
TE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Inventario")
TXT = {"Durabilidad": ("Durabilidad {dur}/{max} ({pct}%) · {estado}", "Durability {dur}/{max} ({pct}%) · {estado}"),
       "EstadoDur": ({"Bueno": "Bueno", "Danado": "Dañado", "Critico": "Crítico", "Roto": "INUTILIZADO"}, {"Bueno": "Good", "Danado": "Damaged", "Critico": "Critical", "Roto": "BROKEN"}),
       "EstadoEquipo": ("Estado del equipo", "Equipment status"),
       "EquipoVacio": ("vacío", "empty"),
       "SinDesgaste": ("Sin desgaste", "Does not wear"),
       "SinEfecto": ("Sin efecto:", "No effect:"),
       "Capacidad": ("Capacidad {w}x{h}", "Capacity {w}x{h}"),
       "ArmaRota": ("Arma inutilizada: repárala en la Mesa de trabajo", "Weapon broken: repair it at the Workbench"),
       "Huecos": ({"Arma1": "Arma 1", "Arma2": "Arma 2"}, {"Arma1": "Weapon 1", "Arma2": "Weapon 2"}),
       "AyudaEquipo": ("Estado real de lo que llevas equipado (rojo = inutilizado, no da efecto). Arrastra fuera para tirar.   Tab/Esc: cerrar",
                       "Real status of your equipped gear (red = broken, no effect). Drag outside to drop.   Tab/Esc: close")}
for k, (es, en) in TXT.items(): TI["children"].append(V(k, es)); TE["children"].append(V(k, en))
# Suelo: el objeto recolectable guarda la durabilidad (-1 = sin dato = llena)
IR = next(o for o in p["objects"] if o["name"] == "ItemRecolectable")
assert not any(v["name"] == "Durabilidad" for v in IR["variables"])
IR["variables"].append({"name": "Durabilidad", "type": "number", "value": -1})

# ---- lsInv v16: dur(e)
parchea("if (game.lsInv && game.lsInv.version === 15) return;",
  ("if (game.lsInv && game.lsInv.version === 15) return;", "if (game.lsInv && game.lsInv.version === 16) return;"),
  ("    version: 15,", "    version: 16,"),
  ("    maxPila: function (d) {",
   "    // Durabilidad (fase 62): { dur, max, frac, estado: Bueno|Danado|Critico|Roto, color, def } o null si el objeto no se desgasta (sin DurabilidadMax).\n"
   "    dur: function (e) {\n"
   "      const d = e && e.ItemId ? L.def(e.ItemId) : null;\n"
   "      if (!d || !(d.DurabilidadMax > 0)) return null;\n"
   "      const c = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Durabilidad\").toJSObject();\n"
   "      const dur = e.Estado && typeof e.Estado.Durabilidad === \"number\" ? Math.max(0, e.Estado.Durabilidad) : d.DurabilidadMax, f = dur / d.DurabilidadMax;\n"
   "      const est = dur <= 0 ? \"Roto\" : f <= c.Critico ? \"Critico\" : f <= c.Danado ? \"Danado\" : \"Bueno\";\n"
   "      return { dur: dur, max: d.DurabilidadMax, frac: f, estado: est, color: c.Colores[est], def: d };\n"
   "    },\n"
   "    maxPila: function (d) {"))

# ---- lsRobot v5: lo roto no da efecto; filas del panel "equipo"
parchea("if (!game.lsRobot || game.lsRobot.version !== 4)",
  ("if (!game.lsRobot || game.lsRobot.version !== 4) game.lsRobot = {\n    version: 4,",
   "if (!game.lsRobot || game.lsRobot.version !== 5) game.lsRobot = {\n    version: 5,"),
  ("        if (!d || d.Tipo !== H[k].Acepta) return;\n        const m = R.mod(d);",
   "        if (!d || d.Tipo !== H[k].Acepta) return;\n        const du = L.dur(eq[k]); if (du && du.dur <= 0) return; // inutilizada: no da nada (fase 62)\n        const m = R.mod(d);"),
  ("    // Estado del robot ahora: { Actual, Maxima, Estructural, Estados }",
   "    // Panel \"equipo\" del inventario (fase 62): una fila por hueco con el estado real del objeto equipado. id = \"Expedicion\" o \"Perfil\".\n"
   "    filasEquipo: function (id) {\n"
   "      const raiz = g.get(id === \"Perfil\" ? \"Perfil\" : \"Expedicion\"), eq = raiz.getChild(\"Equipo\").toJSObject() || {}, H = L.huecos(), R = game.lsRobot;\n"
   "      const T = g.get(\"DatosGame\").getChild(\"Textos\"), TI = T.getChild(\"Inventario\").toJSObject(), TM = T.getChild(\"Jugador\").getChild(\"Mod\").toJSObject();\n"
   "      const orden = [\"Arma1\", \"Arma2\", \"Cabeza\", \"Torso\", \"Brazos\", \"Piernas\", \"Mochila\", \"Acc1\", \"Acc2\", \"Acc3\"];\n"
   "      return orden.filter(function (k) { return H[k]; }).concat(Object.keys(H).filter(function (k) { return orden.indexOf(k) < 0; })).map(function (k) {\n"
   "        const e = eq[k] && eq[k].ItemId ? eq[k] : null, d = e ? L.def(e.ItemId) : null, du = d ? L.dur(e) : null;\n"
   "        const et = (TI.Huecos || {})[k] || H[k].Etiqueta || k;\n"
   "        if (!d) { const mb = g.get(\"DatosGame\").getChild(\"Config\").getChild(\"Inventario\").getChild(\"Mochila\").toJSObject();\n"
   "          return { id: k, titulo: et + \": \" + TI.EquipoVacio, lineas: [H[k].Acepta === \"mochila\" ? TI.Capacidad.replace(\"{w}\", mb.Ancho).replace(\"{h}\", mb.Alto) : \"\", \"\"], ok: false }; }\n"
   "        let bon;\n"
   "        if (d.Tipo === \"arma\") { const st = L.statsArma(e, R.modulos(raiz).arma); bon = TI.StatsArma.replace(/\\{(\\w+)\\}/g, function (_, s) { return typeof st[s] === \"number\" ? String(Math.round(st[s] * 100) / 100) : \"-\"; }); }\n"
   "        else if (d.Tipo === \"mochila\") bon = TI.Capacidad.replace(\"{w}\", d.CapAncho).replace(\"{h}\", d.CapAlto);\n"
   "        else bon = (d.Proteccion ? [TM.Proteccion + \" \" + Math.round(d.Proteccion * (du ? du.frac : 1) * 100) + \"%\"] : []).concat(R.resumen(d)).join(\"  \");\n"
   "        const l1 = du ? TI.Durabilidad.replace(\"{dur}\", Math.ceil(du.dur)).replace(\"{max}\", du.max).replace(\"{pct}\", Math.round(du.frac * 100)).replace(\"{estado}\", TI.EstadoDur[du.estado]) : TI.SinDesgaste;\n"
   "        return { id: k, titulo: et + \": \" + d.Nombre, lineas: [l1, (du && du.dur <= 0 ? TI.SinEfecto + \" \" : \"\") + bon], ok: false, color: du ? du.color : null };\n"
   "      });\n"
   "    },\n"
   "    // Estado del robot ahora: { Actual, Maxima, Estructural, Estados }"))

# ---- Supervivencia: el chaleco solo se desgasta por lo que absorbe el
parchea("// ---------- Dano ----------",
  ("    const prot = Math.min(S.ProteccionMax, R.modulos(E).prot + (arm ? arm.def.Proteccion * arm.dur / arm.max : 0));\n"
   "    const llega = dano * (1 - prot);\n"
   "    if (arm && arm.dur > 0) arm.v.getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(Math.max(0, arm.dur - dano * prot * arm.def.Desgaste));",
   "    const pa = arm ? arm.def.Proteccion * Math.max(0, arm.dur) / arm.max : 0, prot = Math.min(S.ProteccionMax, R.modulos(E).prot + pa);\n"
   "    const llega = dano * (1 - prot);\n"
   "    if (arm && arm.dur > 0) arm.v.getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(Math.max(0, arm.dur - dano * Math.min(pa, prot) * arm.def.Desgaste)); // solo lo que absorbe el chaleco (fase 62)"))

# ---- Sis_Expedicion: desgaste por disparo y arma inutilizada
parchea("// Sis_Expedicion (escena de mapa, cada fotograma).",
  ("  } else if (inst) {\n    inst.getChild(\"Estado\").getChild(\"Cargador\").setNumber(A.getChild(\"Cargador\").getAsNumber());\n  }",
   "  } else if (inst) {\n"
   "    const ie = inst.getChild(\"Estado\"), tiros = ie.getChild(\"Cargador\").getAsNumber() - A.getChild(\"Cargador\").getAsNumber();\n"
   "    const du = tiros > 0 ? L.dur(inst.toJSObject()) : null; // desgaste por bala gastada: Items.<Id>.Desgaste (fase 62)\n"
   "    if (du) ie.getChild(\"Durabilidad\").setNumber(Math.max(0, du.dur - tiros * (du.def.Desgaste || 0)));\n"
   "    ie.getChild(\"Cargador\").setNumber(A.getChild(\"Cargador\").getAsNumber());\n"
   "  }\n"
   "  // Arma inutilizada (durabilidad 0): no dispara. Sis_Armas va despues y dispara con Input.Disparo (Auto) o Input.DisparoSoltar (semi); aviso al apretar\n"
   "  const duA = inst ? L.dur(inst.toJSObject()) : null, IA = g.get(\"Input\"), disp = IA.getChild(\"Disparo\");\n"
   "  if (duA && duA.dur <= 0) {\n"
   "    if (disp.getAsNumber() === 1 && !runtimeScene.lsAvisoRota) L.aviso(runtimeScene, g.get(\"DatosGame\").getChild(\"Textos\").getChild(\"Inventario\").getChild(\"ArmaRota\").getAsString(), 2);\n"
   "    runtimeScene.lsAvisoRota = disp.getAsNumber() === 1;\n"
   "    disp.setNumber(0); IA.getChild(\"DisparoSoltar\").setNumber(0);\n"
   "  }"),
  ("    if (st.CapacidadCargador && A.getChild(\"Cargador\").getAsNumber() > st.CapacidadCargador) A.getChild(\"Cargador\").setNumber(st.CapacidadCargador);",
   "    if (st.CapacidadCargador && A.getChild(\"Cargador\").getAsNumber() > st.CapacidadCargador) { A.getChild(\"Cargador\").setNumber(st.CapacidadCargador); if (inst) inst.getChild(\"Estado\").getChild(\"Cargador\").setNumber(st.CapacidadCargador); } // no cuenta como disparo"))

# ---- Suelo: tirar, guardar/restaurar el mapa, recoger
parchea("const tirarAlSuelo = function (e) {",
  ("    v.get(\"Cargador\").setNumber(L.armaId(e) ? e.Estado.Cargador : -1);",
   "    v.get(\"Cargador\").setNumber(L.armaId(e) ? e.Estado.Cargador : -1);\n"
   "    v.get(\"Durabilidad\").setNumber(e.Estado && typeof e.Estado.Durabilidad === \"number\" ? e.Estado.Durabilidad : -1);"),
  ("  else if (tab && puedeAbrir()) abrir(enExp ? null : perfil.getChild(\"Alijo\"), enExp ? \"\" : \"Alijo\", tx(\"Alijo\"));",
   "  else if (tab && puedeAbrir()) abrir(enExp ? null : perfil.getChild(\"Alijo\"), enExp ? \"\" : \"Alijo\", tx(enExp ? \"EstadoEquipo\" : \"Alijo\"), null, enExp ? { tipo: \"equipo\", id: \"Expedicion\" } : null); // en la expedicion: estado del equipo (fase 62)"),
  ("    visibles.forEach(function (f, i) { const y = LP.y + i * (LP.h + LP.gap); U.botones.push(",
   "    visibles.forEach(function (f, i) { const y = LP.y + i * (LP.h + LP.gap); if (f.boton) U.botones.push("),
  ("rect(LP.x, y, LP.w, LP.h, TL.FondoFila, 255, FI && f.id === (U.menu || {}).sel ? \"255;255;255\" : TL.BordeFila); });",
   "rect(LP.x, y, LP.w, LP.h, TL.FondoFila, 255, FI && f.id === (U.menu || {}).sel ? \"255;255;255\" : f.color || TL.BordeFila); });"),
  ("    items(p).forEach(function (r) { rect(r.x + 1, r.y + 1, r.w - 2, r.h - 2, color(L.def(r.e.ItemId)), 190, itemBajo && !U.drag && r.e.uid === itemBajo.e.uid ? \"255;255;255\" : borde(L.def(r.e.ItemId))); });",
   "    items(p).forEach(function (r) {\n"
   "      const du = L.dur(r.e); // barra de durabilidad abajo; borde rojo si esta inutilizado (fase 62)\n"
   "      rect(r.x + 1, r.y + 1, r.w - 2, r.h - 2, color(L.def(r.e.ItemId)), 190, itemBajo && !U.drag && r.e.uid === itemBajo.e.uid ? \"255;255;255\" : du && du.dur <= 0 ? du.color : borde(L.def(r.e.ItemId)));\n"
   "      if (du) { rect(r.x + 3, r.y + r.h - 6, r.w - 6, 3, \"20;20;20\", 255, null); if (du.dur > 0) rect(r.x + 3, r.y + r.h - 6, (r.w - 6) * du.frac, 3, du.color, 255, null); }\n"
   "    });"),
  ("      const stTxt = st ?",
   "      const du = L.dur(e), durTxt = du ? \"\\n\" + tx(\"Durabilidad\").replace(\"{dur}\", Math.ceil(du.dur)).replace(\"{max}\", du.max).replace(\"{pct}\", Math.round(du.frac * 100)).replace(\"{estado}\", g.get(\"DatosGame\").getChild(\"Textos\").getChild(\"Inventario\").getChild(\"EstadoDur\").getChild(du.estado).getAsString()) : \"\";\n"
   "      const stTxt = st ?"),
  ("(cmpTxt ? \"\\n\" + cmpTxt : \"\") + stTxt +", "(cmpTxt ? \"\\n\" + cmpTxt : \"\") + durTxt + stTxt +"),
  ("    texto(U.menu ? TF.getChild(\"Ayuda\").getAsString() :",
   "    texto(U.menu && U.menu.tipo === \"equipo\" ? tx(\"AyudaEquipo\") : U.menu ? TF.getChild(\"Ayuda\").getAsString() :"))
parchea("// Expedicion.Mapas.<MapaId> = { Visitado,",
  ("Cargador: v.get(\"Cargador\").getAsNumber(), X: o.getX(), Y: o.getY() };",
   "Cargador: v.get(\"Cargador\").getAsNumber(), Durabilidad: v.get(\"Durabilidad\").getAsNumber(), X: o.getX(), Y: o.getY() };"),
  ("v.get(\"Cargador\").setNumber(s.Cargador); v.get(\"Recogido\").setNumber(0);",
   "v.get(\"Cargador\").setNumber(s.Cargador); v.get(\"Durabilidad\").setNumber(typeof s.Durabilidad === \"number\" ? s.Durabilidad : -1); v.get(\"Recogido\").setNumber(0);"))
parchea("  const recoger = function (o) {",
  ("    if (nueva && cargador >= 0) nueva.Estado.Cargador = cargador; // arma tirada antes: conserva su cargador",
   "    if (nueva && cargador >= 0) nueva.Estado.Cargador = cargador; // arma tirada antes: conserva su cargador\n"
   "    const durS = ov.get(\"Durabilidad\").getAsNumber();\n"
   "    if (nueva && durS >= 0) nueva.Estado.Durabilidad = durS; // y su durabilidad (fase 62)"))

# ---- Reparacion: todo el equipo con DurabilidadMax (armas incluidas), no solo el chaleco
parchea("      reparables: function () {",
  ("  if (!game.lsComercio || game.lsComercio.version !== 6) {", "  if (!game.lsComercio || game.lsComercio.version !== 7) {"),
  ("      version: 6,", "      version: 7,"),
  ("        const pf = G().get(\"Perfil\"), R = game.lsRobot, r = [], A = R && R.armadura(pf);\n"
   "        if (A && A.dur < A.max) r.push({ nombre: A.def.Nombre, dur: A.dur, max: A.max, poner: function () { A.v.getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(A.max); } });",
   "        const pf = G().get(\"Perfil\"), r = [], eqv = pf.getChild(\"Equipo\"), eq = eqv.toJSObject() || {};\n"
   "        Object.keys(eq).forEach(function (k) { const du = L.dur(eq[k]); if (du && du.dur < du.max) r.push({ nombre: du.def.Nombre, dur: du.dur, max: du.max, poner: function () { eqv.getChild(k).getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(du.max); } }); });"),
  ("      // ---------- Reparacion de chalecos (D7, ADR-033): equipado, mochila y alijo;",
   "      // ---------- Reparacion (D7, ADR-033; fase 62: todo lo que tenga DurabilidadMax, armas incluidas): equipado, mochila y alijo;"))
guardar(p, ruta)
print("fase 62 aplicada")
