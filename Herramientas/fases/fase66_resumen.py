"""Fase 66 (bloque E): resumen de expedicion al volver al Santuario.
- Sis_Expedicion apunta al salir Expedicion.Inicio {T (Date.now), Objetos (unidades), Valor} y, al terminar, amplia Expedicion.Resultado con
  datos que ya registra el juego: Mapas (visitados), Duracion (s, reloj real), Kills (Stats.Kills), Jefes (Muertos "Jefe_*"), Cajas (Buscado),
  Misiones (con progreso en la run), Listas (completas tras consolidar; solo al extraer), Unidades (lo que vuelve o se pierde), Inicio/InicioValor.
  Botin/BotinValor (fase 61) = lo nuevo. Sin recompensas: las misiones se cobran en el Santuario, no al extraer.
- Panel de lista "resumen" (lsExpediciones v3 filasResumen): Sis_Comercio lo abre una vez al volver (Resultado.Visto) si
  Config.Expediciones.Resumen = 1. Boton Continuar = cerrar.
Uso: python3 Herramientas/fases/fase66_resumen.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
DG = gvar(p, "DatosGame"); CF = child(DG, "Config"); CE = child(CF, "Expediciones"); assert child(CE, "Resumen") is None, "ya aplicada"
CE["children"].append(V("Resumen", 1))
child(child(CF, "UI"), "Paneles")["children"].append(V("resumen", {"Lib": "lsExpediciones", "Filas": "filasResumen", "Vacio": "Resumen.Titulo"}))
EX = gvar(p, "Expedicion"); R = child(EX, "Resultado")
for k, v in {"Unidades": 0, "Inicio": 0, "InicioValor": 0, "Duracion": 0, "Mapas": [], "Kills": 0, "Jefes": 0, "Cajas": 0, "Misiones": 0, "Listas": 0, "Visto": 0}.items():
    R["children"].append(V(k, v))
EX["children"].append(V("Inicio", {"T": 0, "Objetos": 0, "Valor": 0}))
TXT = {
  "Titulo": ("Resumen de expedición", "Expedition summary"),
  "Extraido": ("Extracción completada", "Extraction complete"), "Muerto": ("Has caído", "You fell"), "Abandonado": ("Expedición abandonada", "Expedition abandoned"),
  "Mapas": ("Mapas: {m}", "Maps: {m}"), "Tiempo": ("Tiempo: {t}", "Time: {t}"),
  "Objetos": ("Objetos", "Items"),
  "AlSalir": ("Llevabas al salir: {n} (valor {v})", "Carried out: {n} (value {v})"),
  "Botin": ("Botín nuevo: {n} (valor {v})", "New loot: {n} (value {v})"),
  "Extraidos": ("Vuelve contigo: {n} objetos (valor {v})", "Brought back: {n} items (value {v})"),
  "Perdidos": ("Perdido: {n} objetos (valor {v})", "Lost: {n} items (value {v})"),
  "Combate": ("Combate y saqueo", "Combat and looting"),
  "Enemigos": ("Enemigos eliminados: {n} · jefes: {j}", "Enemies killed: {n} · bosses: {j}"),
  "Cajas": ("Contenedores registrados: {n}", "Containers searched: {n}"),
  "Misiones": ("Misiones", "Missions"),
  "MisionesProgreso": ("Avanzaste {n} · listas para entregar: {m}", "Progressed {n} · ready to hand in: {m}"),
  "MisionesPerdidas": ("Progreso perdido en {n}", "Progress lost in {n}"),
  "Continuar": ("Volver al Santuario", "Back to the Sanctuary"), "Boton": ("Continuar", "Continue"),
}
TX = child(DG, "Textos"); TE = child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos")
TX["children"].append(V("Resumen", {k: es for k, (es, en) in TXT.items()})); TE["children"].append(V("Resumen", {k: en for k, (es, en) in TXT.items()}))

# Sis_Expedicion: inicio y resultado ampliado
parchea("  // ---------- Cierre de expedicion ----------",
  ("  // ---------- Inicio (una vez por carga de escena)",
   "  // Unidades y valor de lo que llevas encima (mochila + equipo): resumen de la expedicion (fase 66)\n"
   "  const cuenta = function () { const q = E.getChild(\"Equipo\").toJSObject() || {}, l = (E.getChild(\"Mochila\").toJSObject() || []).concat(Object.keys(q).map(function (k) { return q[k]; }).filter(function (e) { return e && e.ItemId; }));\n"
   "    return { Objetos: l.reduce(function (s, e) { return s + (e.Cantidad || 1); }, 0), Valor: L.valor(l) }; };\n\n"
   "  // ---------- Inicio (una vez por carga de escena)"),
  ("    botin(true); // lo que llevas al salir no es botin\n",
   "    botin(true); // lo que llevas al salir no es botin\n    E.getChild(\"Inicio\").fromJSObject(Object.assign({ T: Date.now() }, cuenta()));\n"),
  ("    const est = perfil.getChild(\"Estadisticas\");\n    est.getChild(\"Expediciones\").add(1);",
   "    const est = perfil.getChild(\"Estadisticas\");\n    est.getChild(\"Expediciones\").add(1);\n"
   "    const fin = cuenta(), ini = E.getChild(\"Inicio\").toJSObject() || {}, Mp = E.getChild(\"Mapas\").toJSObject() || {}, LM = game.lsMisiones;\n"
   "    const mis = LM && LM.enCurso() ? LM.enCurso().toJSObject() || {} : {}, conProg = Object.keys(mis).filter(function (id) { return Object.keys(mis[id] || {}).some(function (i) { return mis[id][i] > 0; }); });\n"
   "    let jefes = 0, cajas = 0; Object.keys(Mp).forEach(function (m) { jefes += Object.keys(Mp[m].Muertos || {}).filter(function (k) { return k.indexOf(\"Jefe_\") === 0; }).length;\n"
   "      cajas += Object.keys(Mp[m].Cajas || {}).filter(function (k) { return Mp[m].Cajas[k].Buscado === 1; }).length; });"),
  ("    E.getChild(\"Resultado\").fromJSObject({ Tipo: tipo, Objetos: llevado.length, Valor: L.valor(llevado), Botin: bt.Objetos, BotinValor: bt.Valor });",
   "    E.getChild(\"Resultado\").fromJSObject({ Tipo: tipo, Objetos: llevado.length, Valor: L.valor(llevado), Botin: bt.Objetos, BotinValor: bt.Valor,\n"
   "      Unidades: fin.Objetos, Inicio: ini.Objetos || 0, InicioValor: ini.Valor || 0, Duracion: ini.T ? Math.round((Date.now() - ini.T) / 1000) : 0,\n"
   "      Mapas: Object.keys(Mp).filter(function (m) { return Mp[m].Visitado === 1; }), Kills: E.getChild(\"Stats\").getChild(\"Kills\").getAsNumber(), Jefes: jefes, Cajas: cajas,\n"
   "      Misiones: conProg.length, Listas: tipo === \"Extraido\" && LM ? conProg.filter(function (id) { return LM.completa(id); }).length : 0, Visto: 0 });"))

# lsExpediciones v3: filas del resumen (solo lee Expedicion.Resultado)
parchea("if (game.lsExpediciones && game.lsExpediciones.version === 2) return;",
  ("if (game.lsExpediciones && game.lsExpediciones.version === 2) return;", "if (game.lsExpediciones && game.lsExpediciones.version === 3) return;"),
  ("    version: 2,", "    version: 3,"),
  ("    partirA: \"\",",
   "    partirA: \"\",\n"
   "    // v3 (fase 66): resumen de la ultima expedicion (Expedicion.Resultado); Continuar cierra\n"
   "    filasResumen: function () {\n"
   "      const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Resumen\").toJSObject(), R = G().get(\"Expedicion\").getChild(\"Resultado\").toJSObject(), ok = R.Tipo === \"Extraido\";\n"
   "      const nv = function (s, n, v) { return s.replace(\"{n}\", n).replace(\"{v}\", v); }, d = R.Duracion || 0, mm = Math.floor(d / 60), ss = d % 60;\n"
   "      const f = [{ id: \"resultado\", titulo: T[R.Tipo] || R.Tipo, lineas: [T.Mapas.replace(\"{m}\", (R.Mapas || []).map(X.nombre).join(\", \") || \"-\"), T.Tiempo.replace(\"{t}\", mm + \":\" + (ss < 10 ? \"0\" : \"\") + ss)], ok: false, color: ok ? \"80;180;90\" : \"200;70;60\" },\n"
   "        { id: \"objetos\", titulo: nv(ok ? T.Extraidos : T.Perdidos, R.Unidades, R.Valor), lineas: [nv(T.AlSalir, R.Inicio, R.InicioValor), nv(T.Botin, R.Botin, R.BotinValor)], ok: false },\n"
   "        { id: \"combate\", titulo: T.Combate, lineas: [T.Enemigos.replace(\"{n}\", R.Kills).replace(\"{j}\", R.Jefes), T.Cajas.replace(\"{n}\", R.Cajas)], ok: false }];\n"
   "      if (R.Misiones > 0) f.push({ id: \"misiones\", titulo: T.Misiones, lineas: [ok ? T.MisionesProgreso.replace(\"{n}\", R.Misiones).replace(\"{m}\", R.Listas) : T.MisionesPerdidas.replace(\"{n}\", R.Misiones), \"\"], ok: false });\n"
   "      f.push({ id: \"continuar\", titulo: T.Continuar, lineas: [\"\", \"\"], boton: T.Boton, ok: true, hacer: function () { return \"@cerrar\"; } });\n"
   "      return f;\n"
   "    },"))

# Sis_Comercio (Santuario): abre el resumen una vez al volver
parchea("  if (C.pedido) { // opcion elegida en el dialogo del NPC (fase 64)",
  ("  const est = runtimeScene.getVariables().get(\"EstadosGame\");\n  if (est.getChild(\"Pausa\").getAsNumber() === 1) return;",
   "  const Rs = G().get(\"Expedicion\").getChild(\"Resultado\"); // resumen de la expedicion al volver, una vez (fase 66)\n"
   "  if (game.lsExpediciones && Rs.getChild(\"Tipo\").getAsString() && Rs.getChild(\"Visto\").getAsNumber() !== 1 && G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Expediciones\").getChild(\"Resumen\").getAsNumber() === 1 && !(runtimeScene.lsInvUI && runtimeScene.lsInvUI.abierto)) {\n"
   "    Rs.getChild(\"Visto\").setNumber(1);\n"
   "    (runtimeScene.lsInvUI || (runtimeScene.lsInvUI = {})).pedir = { lista: null, tipo: \"\", titulo: G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Resumen\").getChild(\"Titulo\").getAsString(), menu: { tipo: \"resumen\", id: \"\" } };\n"
   "  }\n"
   "  const est = runtimeScene.getVariables().get(\"EstadosGame\");\n  if (est.getChild(\"Pausa\").getAsNumber() === 1) return;"))
guardar(p, ruta)
print("fase 66 aplicada")
