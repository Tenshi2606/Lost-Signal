"""Fase 63 (bloque B): integridad persistente y servicio medico.
- Perfil.Robot {Actual (-1 = llena), Estructural}: se guarda. Al extraer se copia de Expedicion.Robot (sin curar); los estados (fuga...) no pasan.
  Al salir de expedicion, Expedicion.Robot parte de Perfil.Robot. En el Santuario salud.js muestra Perfil.Robot (no cura sola).
- Muerte/abandono: regla actual sin cambios (vuelves entero), pero ahora por datos: Supervivencia.TrasMuerte {Actual (-1 = llena), Estructural}.
- Servicio medico (lsComercio v8): filasMedico() = estado + reparacion parcial/completa con coste (Config.Medico) y confirmacion en dos pasos;
  sin dinero o sin nada que curar no cobra. Panel de lista "medico" (Config.UI.Paneles.medico); lo abre el NPC (bloque C).
- Carga: partidas viejas sin Robot = entero.
Uso: python3 Herramientas/fases/fase63_salud.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
PF = gvar(p, "Perfil"); assert child(PF, "Robot") is None, "ya aplicada"
PF["children"].append(V("Robot", {"Actual": -1, "Estructural": 0}))
DG = gvar(p, "DatosGame"); CF = child(DG, "Config")
child(DG, "Supervivencia")["children"].append(V("TrasMuerte", {"Actual": -1, "Estructural": 0}))
CF["children"].append(V("Medico", {"Parcial": 25, "CreditosPorPunto": 1, "CreditosPorEstructural": 2}))
setchild(child(child(CF, "UI"), "Paneles"), "medico", {"Lib": "lsComercio", "Filas": "filasMedico", "Vacio": "Medico.Nada"})
TX = child(DG, "Textos"); TE = child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos")
TX["children"].append(V("Medico", {
    "Titulo": "Servicio médico", "Estado": "Integridad {act}/{max}", "Estructural": "Daño estructural {n} (integridad máxima -{n})", "Sano": "Estás entero",
    "Parcial": "Reparación parcial (+{n})", "Completa": "Reparación completa", "QuitaEstructural": "Quita {n} de daño estructural",
    "Boton": "Reparar", "Confirmar": "Confirmar", "Cancelar": "Cancelar", "CancelarTitulo": "Cancelar el servicio", "Falta": "Te faltan créditos",
    "NoHace": "No necesitas reparación", "Hecho": "Integridad {act}/{max}", "Nada": "Nada que reparar"}))
TE["children"].append(V("Medico", {
    "Titulo": "Medical service", "Estado": "Integrity {act}/{max}", "Estructural": "Structural damage {n} (max integrity -{n})", "Sano": "You are intact",
    "Parcial": "Partial repair (+{n})", "Completa": "Full repair", "QuitaEstructural": "Removes {n} structural damage",
    "Boton": "Repair", "Confirmar": "Confirm", "Cancelar": "Cancel", "CancelarTitulo": "Cancel the service", "Falta": "Not enough credits",
    "NoHace": "You need no repair", "Hecho": "Integrity {act}/{max}", "Nada": "Nothing to repair"}))

# salud.js: en el Santuario la integridad sale de Perfil.Robot
parchea("// Integridad del robot (Santuario y mapas, cada fotograma).",
  ("// En el Santuario el robot esta siempre entero y la armadura equipada se repara.",
   "// En el Santuario la integridad es la de Perfil.Robot {Actual (-1 = llena), Estructural} (fase 63: no se cura sola; servicio medico)."),
  ("    max = act = R.maxima(raiz, 0); // el chaleco ya no se repara solo: es un servicio de pago del Taller (lsComercio.filasReparacion)",
   "    const PR = raiz.getChild(\"Robot\"), a = PR.getChild(\"Actual\").getAsNumber(); // el chaleco tampoco se repara solo (lsComercio.filasReparacion)\n"
   "    max = R.maxima(raiz, PR.getChild(\"Estructural\").getAsNumber());\n"
   "    act = a < 0 ? max : Math.min(max, a);"))
# expedicion.js: sale con la integridad del perfil; al extraer vuelve tal cual; al morir, Supervivencia.TrasMuerte
parchea("// Sis_Expedicion (escena de mapa, cada fotograma).",
  ("      Robot: { Actual: -1, Estructural: 0, Estados: {} }, // integridad de esta expedicion (salud.js / supervivencia.js)",
   "      Robot: Object.assign({ Actual: -1, Estructural: 0 }, perfil.getChild(\"Robot\").toJSObject(), { Estados: {} }), // sale con la integridad del perfil (fase 63)"),
  ("      perfil.getChild(\"Mochila\").fromJSObject(lista);\n      est.getChild(\"Extracciones\").add(1);",
   "      perfil.getChild(\"Mochila\").fromJSObject(lista);\n"
   "      const rb = E.getChild(\"Robot\").toJSObject() || {}; perfil.getChild(\"Robot\").fromJSObject({ Actual: typeof rb.Actual === \"number\" ? rb.Actual : -1, Estructural: rb.Estructural || 0 }); // sin curar; los estados no pasan\n"
   "      est.getChild(\"Extracciones\").add(1);"),
  ("      est.getChild(tipo === \"Muerto\" ? \"Muertes\" : \"Abandonos\").add(1);",
   "      est.getChild(tipo === \"Muerto\" ? \"Muertes\" : \"Abandonos\").add(1);\n"
   "      perfil.getChild(\"Robot\").fromJSObject(g.get(\"DatosGame\").getChild(\"Supervivencia\").getChild(\"TrasMuerte\").toJSObject()); // regla de muerte por datos (hoy: entero)"))
# carga: Robot (viejas sin el = entero)
parchea("// Aplica Partida.Carga (ya clasificada) sobre el Perfil v3, con validacion.",
  ("    // Progresion (B5): antes que el alijo,",
   "    // Integridad del Santuario (fase 63). Partidas viejas: entero.\n"
   "    { const rb = c.Robot || {}; perfil.getChild(\"Robot\").fromJSObject({ Actual: typeof rb.Actual === \"number\" && rb.Actual >= 0 ? rb.Actual : -1, Estructural: num(rb.Estructural, 0) }); }\n"
   "    // Progresion (B5): antes que el alijo,"))
# lsComercio v8: servicio medico
parchea("      filasReparacion: function () {",
  ("  if (!game.lsComercio || game.lsComercio.version !== 7) {", "  if (!game.lsComercio || game.lsComercio.version !== 8) {"),
  ("      version: 7,", "      version: 8,"),
  ("      costeTexto: function (t) {",
   "      // ---------- Servicio medico (fase 63): integridad del Santuario (Perfil.Robot). Coste en Config.Medico; confirmar en dos pasos ----------\n"
   "      salud: function () {\n"
   "        const pf = G().get(\"Perfil\"), rb = pf.getChild(\"Robot\").toJSObject() || {}, est = rb.Estructural || 0;\n"
   "        const R = game.lsRobot, max = R ? R.maxima(pf, est) : 100, base = R ? R.maxima(pf, 0) : 100;\n"
   "        return { act: rb.Actual >= 0 ? Math.min(max, rb.Actual) : max, max: max, est: Math.min(est, base - max + est), base: base };\n"
   "      },\n"
   "      opcionMedico: function (tipo) {\n"
   "        const s = C.salud(), M = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Medico\").toJSObject();\n"
   "        if (tipo === \"Parcial\") { const n = Math.min(M.Parcial, s.max - s.act); return { n: n, e: 0, pago: { Precio: Math.ceil(n * M.CreditosPorPunto), Coste: {} } }; }\n"
   "        const n = s.base - s.act; return { n: n, e: s.est, pago: { Precio: Math.ceil((s.max - s.act) * M.CreditosPorPunto + s.est * M.CreditosPorEstructural), Coste: {} } };\n"
   "      },\n"
   "      curar: function (tipo) {\n"
   "        const o = C.opcionMedico(tipo), s = C.salud();\n"
   "        if (o.n <= 0 && o.e <= 0) return false;\n"
   "        if (!C.pagar(o.pago)) return false; // sin dinero no cobra ni cura\n"
   "        const R = G().get(\"Perfil\").getChild(\"Robot\");\n"
   "        if (tipo === \"Parcial\") R.fromJSObject({ Actual: Math.min(s.max, s.act + o.n), Estructural: s.est });\n"
   "        else R.fromJSObject({ Actual: -1, Estructural: 0 });\n"
   "        return true;\n"
   "      },\n"
   "      filasMedico: function () {\n"
   "        const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Medico\").toJSObject(), s = C.salud(), M = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Medico\").toJSObject();\n"
   "        const f = [{ id: \"estado\", titulo: T.Estado.replace(\"{act}\", Math.ceil(s.act)).replace(\"{max}\", s.max), lineas: [s.est > 0 ? T.Estructural.replace(/\\{n\\}/g, s.est) : (s.act >= s.max ? T.Sano : \"\"), \"\"], ok: false }];\n"
   "        [\"Parcial\", \"Completa\"].forEach(function (tipo) {\n"
   "          const o = C.opcionMedico(tipo), hace = o.n > 0 || o.e > 0, ok = hace && C.puedePagar(o.pago), conf = C.medicoPend === tipo;\n"
   "          f.push({ id: tipo, titulo: tipo === \"Parcial\" ? T.Parcial.replace(\"{n}\", M.Parcial) : T.Completa,\n"
   "            lineas: [hace ? C.costeTexto(o.pago) : T.NoHace, o.e > 0 ? T.QuitaEstructural.replace(\"{n}\", o.e) : \"\"],\n"
   "            boton: !hace ? \"-\" : !ok ? T.Falta : conf ? T.Confirmar : T.Boton, ok: ok, color: conf ? \"220;180;60\" : null,\n"
   "            hacer: function () {\n"
   "              if (C.medicoPend !== tipo) { C.medicoPend = tipo; return \"\"; } // primer clic: pide confirmar\n"
   "              C.medicoPend = null;\n"
   "              if (!C.curar(tipo)) return T.Falta;\n"
   "              const s2 = C.salud(); return T.Hecho.replace(\"{act}\", Math.ceil(s2.act)).replace(\"{max}\", s2.max);\n"
   "            } });\n"
   "        });\n"
   "        if (C.medicoPend) f.push({ id: \"cancelar\", titulo: T.CancelarTitulo, lineas: [\"\", \"\"], boton: T.Cancelar, ok: true, hacer: function () { C.medicoPend = null; return \"\"; } });\n"
   "        return f;\n"
   "      },\n"
   "      costeTexto: function (t) {"))
# perfil por defecto (partida nueva) con Robot: sin el, salud.js leeria Actual 0 en el Santuario (lsInv v17)
parchea("    perfilDefecto: function () {",
  ("if (game.lsInv && game.lsInv.version === 16) return;", "if (game.lsInv && game.lsInv.version === 17) return;"),
  ("    version: 16,", "    version: 17,"),
  ("Santuario: { Modulos: {} },\n", "Santuario: { Modulos: {} }, Robot: { Actual: -1, Estructural: 0 },\n"))
guardar(p, ruta)
print("fase 63 aplicada")
