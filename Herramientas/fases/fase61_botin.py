"""Fase 61 (B6): contador del botin de la expedicion.
- Expedicion.Botin {Objetos, Valor, SinValor}: lo que has metido en tu mochila/equipo durante esta expedicion. Expedicion.BotinBase {Pilas, Unicos}
  = lo que llevabas al salir. Objetos unicos (pila 1) por uid: lo tuyo nunca cuenta. Pilas por ItemId con base = minimo visto (gastar municion propia
  y luego recoger mas cuenta lo recogido). Lo que sueltas o devuelves deja de contar. Valor solo con Items.<Id>.Valor > 0; el resto va en SinValor.
- Se calcula en Sis_Expedicion (cada 0,25 s; cada fotograma con el inventario abierto) y al terminar: Resultado.Botin / BotinValor.
- Inventario: en la expedicion, linea de botin arriba a la izquierda; en el Santuario, resultado de la ultima expedicion (extraido o perdido).
- Estado de la run: no toca Perfil ni el guardado.
Uso: python3 Herramientas/fases/fase61_botin.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
DG = gvar(p, "DatosGame")
TI = child(child(DG, "Textos"), "Inventario"); assert child(TI, "Botin") is None, "ya aplicada"
TXT = {"Botin": ("Botín de esta expedición: {n} objetos · valor ~{v} {moneda}", "Loot this expedition: {n} items · value ~{v} {moneda}"),
       "BotinSinValor": (" (+{k} sin precio)", " (+{k} unpriced)"),
       "UltimaExtraido": ("Última expedición: extraído con {n} objetos de botín (~{v} {moneda})", "Last expedition: extracted with {n} loot items (~{v} {moneda})"),
       "UltimaPerdida": ("Última expedición: perdiste {n} objetos de botín", "Last expedition: you lost {n} loot items")}
TE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Inventario")
for k, (es, en) in TXT.items(): TI["children"].append(V(k, es)); TE["children"].append(V(k, en))
# Variable global Expedicion: declarar las ramas nuevas (sintaxis simplificada: deben existir)
EX = gvar(p, "Expedicion")
EX["children"].append(V("Botin", {"Objetos": 0, "Valor": 0, "SinValor": 0}))
EX["children"].append(V("BotinBase", {"Pilas": {}, "Unicos": {}}))
res = child(EX, "Resultado"); res["children"] += [V("Botin", 0), V("BotinValor", 0)]
parchea("// Sis_Expedicion (escena de mapa, cada fotograma).",
  ("      Resultado: { Tipo: \"\", Objetos: 0, Valor: 0 }\n    });",
   "      Resultado: { Tipo: \"\", Objetos: 0, Valor: 0, Botin: 0, BotinValor: 0 },\n      Botin: { Objetos: 0, Valor: 0, SinValor: 0 }, BotinBase: { Pilas: {}, Unicos: {} }\n    });"),
  ("      sv.get(\"Guardado\").getChild(\"Pedir\").setNumber(1);\n    }\n    }\n  }\n",
   "      sv.get(\"Guardado\").getChild(\"Pedir\").setNumber(1);\n    }\n    botin(true); // lo que llevas al salir no es botin\n    }\n  }\n"),
  ("  // ---------- Inicio (una vez por carga de escena)",
   "  // ---------- Botin de la expedicion (fase 61): lo que entra en tu mochila/equipo durante la run ----------\n"
   "  // Unicos (pila 1) por uid: lo que llevabas nunca cuenta. Pilas por ItemId con base = minimo visto (gastar lo propio y recoger mas = botin).\n"
   "  // Lo que sueltas o devuelves deja de contar. Valor solo con Items.<Id>.Valor > 0; el resto en SinValor (no se inventan precios).\n"
   "  const botin = function (base) {\n"
   "    const pil = {}, uni = {}, ver = function (e) { if (!e || !e.ItemId) return; if (L.maxPila(L.def(e.ItemId)) > 1) pil[e.ItemId] = (pil[e.ItemId] || 0) + e.Cantidad; else uni[e.uid] = e.ItemId;\n"
   "      const pz = e.Estado && e.Estado.Piezas; Object.keys(pz || {}).forEach(function (k) { ver(pz[k]); }); };\n"
   "    (E.getChild(\"Mochila\").toJSObject() || []).forEach(ver); const q = E.getChild(\"Equipo\").toJSObject() || {}; Object.keys(q).forEach(function (k) { ver(q[k]); });\n"
   "    const B = E.getChild(\"BotinBase\"); if (base) B.fromJSObject({ Pilas: pil, Unicos: uni });\n"
   "    const b = B.toJSObject(), bp = b.Pilas || {}, bu = b.Unicos || {}, r = { Objetos: 0, Valor: 0, SinValor: 0 };\n"
   "    const suma = function (id, n) { if (n <= 0) return; const v = (L.def(id) || {}).Valor; r.Objetos += n; if (v > 0) r.Valor += v * n; else r.SinValor += n; };\n"
   "    Object.keys(bp).forEach(function (id) { const n = Math.min(bp[id], pil[id] || 0); if (n !== bp[id]) { bp[id] = n; B.getChild(\"Pilas\").getChild(id).setNumber(n); } });\n"
   "    Object.keys(pil).forEach(function (id) { suma(id, pil[id] - (bp[id] || 0)); });\n"
   "    Object.keys(uni).forEach(function (u) { if (!bu[u]) suma(uni[u], 1); });\n"
   "    E.getChild(\"Botin\").fromJSObject(r);\n"
   "    return r;\n"
   "  };\n\n"
   "  // ---------- Inicio (una vez por carga de escena)"),
  ("    E.getChild(\"Resultado\").fromJSObject({ Tipo: tipo, Objetos: llevado.length, Valor: L.valor(llevado) });",
   "    const bt = botin(false);\n    E.getChild(\"Resultado\").fromJSObject({ Tipo: tipo, Objetos: llevado.length, Valor: L.valor(llevado), Botin: bt.Objetos, BotinValor: bt.Valor });"),
  ("  if (!enCurso || pausa || muerto) return;\n",
   "  runtimeScene.lsBotinT = (runtimeScene.lsBotinT || 0) - dt;\n"
   "  if (enCurso && (pausa || runtimeScene.lsBotinT <= 0)) { runtimeScene.lsBotinT = 0.25; botin(false); } // con el inventario abierto, al momento\n"
   "  if (!enCurso || pausa || muerto) return;\n"))
parchea("U.pest = [];",
  ("  if (firma !== U.firma) { U.firma = firma; U.sucio = true; }",
   "  const BT = g.get(\"Expedicion\").getChild(enExp ? \"Botin\" : \"Resultado\").toJSObject(); // botin de la run (fase 61); en el Santuario, el de la ultima\n"
   "  if (firma + JSON.stringify(BT) !== U.firma) { U.firma = firma + JSON.stringify(BT); U.sucio = true; }"),
  ("    if (!enExp) texto(tc(\"Creditos\") + \" \" + creditos + \" \" + moneda, ox + 40, oy + 20, 18);",
   "    if (!enExp) texto(tc(\"Creditos\") + \" \" + creditos + \" \" + moneda, ox + 40, oy + 20, 18);\n"
   "    const rep = function (s, n, v) { return s.replace(\"{n}\", n).replace(\"{v}\", Math.round(v)).replace(\"{moneda}\", moneda); };\n"
   "    if (enExp) texto(rep(tx(\"Botin\"), BT.Objetos, BT.Valor) + (BT.SinValor ? tx(\"BotinSinValor\").replace(\"{k}\", BT.SinValor) : \"\"), ox + 40, oy + 20, 16);\n"
   "    else if (BT.Tipo && BT.Botin > 0) texto(rep(tx(BT.Tipo === \"Extraido\" ? \"UltimaExtraido\" : \"UltimaPerdida\"), BT.Botin, BT.BotinValor), ox + 300, oy + 24, 13);"))
guardar_validado(p, ruta)
