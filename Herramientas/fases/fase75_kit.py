"""Fase 75 (bloque E): el kit inicial lo da un NPC (Encargado), ya no se da solo al cargar.
- Config.KitBasico = { Objetos [{ItemId, Cantidad, Hueco?}], Condiciones {SinArma, UnaPorExpedicion} } (antes Arma/Municion/CantidadMunicion).
- Perfil.Kit { Entregas, UltimaExpedicion (-1 = nunca) }: se guarda; la entrega solo se repite si Estadisticas.Expediciones > UltimaExpedicion.
- lsInv v21: kitPerdido (sin arma en equipo, mochila ni alijo), kitCumple (-> "" o clave de Textos.Kit), kitDar (Hueco libre -> hueco; si no, mochila; lo que no quepa, alijo).
  kitBasico queda solo para la vista previa directa de un mapa (Sis_Expedicion). Se quita la entrega automatica de Sis_Guardado_Carga.
- lsComercio v11: filasKit; panel de lista "kit"; opcion de NPC "Kit" en el Encargado.
Uso: python3 Herramientas/fases/fase75_kit.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
PF = gvar(p, "Perfil"); assert child(PF, "Kit") is None, "ya aplicada"
PF["children"].append(V("Kit", {"Entregas": 0, "UltimaExpedicion": -1}))
DG = gvar(p, "DatosGame"); CF = child(DG, "Config")
setchild(CF, "KitBasico", {"Objetos": [
    {"ItemId": "Arma_Pistola", "Cantidad": 1, "Hueco": "Arma1"}, {"ItemId": "Municion_9mm", "Cantidad": 36},
    {"ItemId": "Cinta", "Cantidad": 2}, {"ItemId": "MochilaPequena", "Cantidad": 1, "Hueco": "Mochila"}],
    "Condiciones": {"SinArma": 1, "UnaPorExpedicion": 1}})
# el orden de claves de Config.KitBasico no importa; setchild lo deja al final de Config
setchild(child(child(CF, "UI"), "Paneles"), "kit", {"Lib": "lsComercio", "Filas": "filasKit", "Vacio": "Kit.Nada"})
setchild(child(child(CF, "NPC"), "Opciones"), "Kit", {"Accion": "panel", "Panel": "kit"})
ops = child(child(child(DG, "Vendedores"), "Encargado"), "Dialogo"); ops = child(ops, "Opciones")
ops["children"].insert(1, V(None, "Kit"))
TX = child(DG, "Textos"); TE = child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos")
for T, o, a, k in ((TX, "Kit inicial", "Pedir el equipo básico si lo has perdido", {
        "Titulo": "Kit inicial", "Boton": "Recibir", "Hecho": "Kit entregado", "Nada": "Sin kit", "Contiene": "Incluye: {lista}",
        "TieneArma": "Aún tienes un arma (equipo, mochila o alijo)", "Espera": "Sal a una expedición antes de pedir otro"}),
        (TE, "Starter kit", "Ask for the basic gear if you lost it", {
        "Titulo": "Starter kit", "Boton": "Receive", "Hecho": "Kit delivered", "Nada": "No kit", "Contiene": "Includes: {lista}",
        "TieneArma": "You still have a weapon (equipment, backpack or stash)", "Espera": "Go on an expedition before asking for another"})):
    n = child(T, "NPC"); child(n, "Opciones")["children"].append(V("Kit", o)); child(n, "Ayudas")["children"].append(V("Kit", a))
    T["children"].append(V("Kit", k))

parchea("kitBasico: function (equipoVar, mochilaVar, alijoVar) {",
  ("if (game.lsInv && game.lsInv.version === 20) return;", "if (game.lsInv && game.lsInv.version === 21) return;"), ("    version: 20,", "    version: 21,"),
  ("      const k = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"KitBasico\").toJSObject();\n"
   "      const arma = L.nueva(k.Arma, 1);\n"
   "      if (!arma) return false;\n"
   "      equipoVar.getChild(\"Arma1\").fromJSObject(arma);\n"
   "      L.meter(mochilaVar, L.nueva(k.Municion, k.CantidadMunicion), \"Mochila\");\n"
   "      return true;\n    },",
   "      return L.kitDar(equipoVar, mochilaVar, alijoVar);\n    },\n"
   "    // Kit inicial por datos (fase 75, Config.KitBasico.Objetos). Un objeto con Hueco libre va a ese hueco (la mochila primero, para que quepa el resto);\n"
   "    // si no, a la mochila; lo que no quepa, al alijo. No toca Perfil.Kit (lo anota quien lo pide).\n"
   "    kitDar: function (equipoVar, mochilaVar, alijoVar) {\n"
   "      const k = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"KitBasico\").toJSObject(), os = (k.Objetos || []).slice();\n"
   "      os.sort(function (a, b) { return (b.Hueco === \"Mochila\" ? 1 : 0) - (a.Hueco === \"Mochila\" ? 1 : 0); });\n"
   "      let n = 0;\n"
   "      os.forEach(function (o) {\n"
   "        const inst = L.nueva(o.ItemId, o.Cantidad || 1); if (!inst) return;\n"
   "        if (o.Hueco && equipoVar.hasChild(o.Hueco) && !equipoVar.getChild(o.Hueco).toJSObject().ItemId) { equipoVar.getChild(o.Hueco).fromJSObject(inst); n++; return; }\n"
   "        let resto = L.meter(mochilaVar, inst, \"Mochila\");\n"
   "        if (resto > 0 && alijoVar) { inst.Cantidad = resto; resto = L.meter(alijoVar, inst, \"Alijo\", true); }\n"
   "        n++;\n"
   "      });\n"
   "      return n > 0;\n    },\n"
   "    // Kit perdido = ningun arma en equipo, mochila ni alijo (la que esta guardada en el alijo cuenta como tenida).\n"
   "    kitPerdido: function (perfil) {\n"
   "      const eq = perfil.getChild(\"Equipo\").toJSObject();\n"
   "      if (L.armaId(eq.Arma1) || L.armaId(eq.Arma2)) return false;\n"
   "      const tiene = function (v) { return L.contar(v, function (e) { return !!L.armaId(e); }) > 0; };\n"
   "      return !tiene(perfil.getChild(\"Mochila\")) && !tiene(perfil.getChild(\"Alijo\"));\n    },\n"
   "    // \"\" = se puede entregar; si no, la clave de Textos.Kit con el motivo. Condiciones por datos.\n"
   "    kitCumple: function (perfil) {\n"
   "      const c = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"KitBasico\").getChild(\"Condiciones\").toJSObject();\n"
   "      if (c.SinArma && !L.kitPerdido(perfil)) return \"TieneArma\";\n"
   "      if (c.UnaPorExpedicion && perfil.getChild(\"Kit\").getChild(\"UltimaExpedicion\").getAsNumber() >= perfil.getChild(\"Estadisticas\").getChild(\"Expediciones\").getAsNumber()) return \"Espera\";\n"
   "      return \"\";\n    },\n"
   "    // Entrega y anota (Perfil.Kit). Devuelve false si no se cumple.\n"
   "    kitEntregar: function (perfil) {\n"
   "      if (L.kitCumple(perfil) || !L.kitDar(perfil.getChild(\"Equipo\"), perfil.getChild(\"Mochila\"), perfil.getChild(\"Alijo\"))) return false;\n"
   "      const K = perfil.getChild(\"Kit\"); K.getChild(\"Entregas\").add(1); K.getChild(\"UltimaExpedicion\").setNumber(perfil.getChild(\"Estadisticas\").getChild(\"Expediciones\").getAsNumber());\n"
   "      return true;\n    },"),
  ("Santuario: { Modulos: {} }, Robot:", "Santuario: { Modulos: {} }, Kit: { Entregas: 0, UltimaExpedicion: -1 }, Robot:"))
# sin entrega automatica; la carga lee Perfil.Kit (partidas viejas: sin entregas)
parchea("if (L.kitBasico(perfil.getChild(\"Equipo\")",
  ("  if (L.kitBasico(perfil.getChild(\"Equipo\"), perfil.getChild(\"Mochila\"), perfil.getChild(\"Alijo\"))) guardar = true;\n", ""),
  ("      const est = perfil.getChild(\"Estadisticas\");\n",
   "      if (c.Kit) perfil.getChild(\"Kit\").fromJSObject({ Entregas: num(c.Kit.Entregas, 0), UltimaExpedicion: num(c.Kit.UltimaExpedicion, -1) });\n      const est = perfil.getChild(\"Estadisticas\");\n"))
parchea("filasMedico: function () {",
  ("if (!game.lsComercio || game.lsComercio.version !== 10)", "if (!game.lsComercio || game.lsComercio.version !== 11)"), ("      version: 10,", "      version: 11,"),
  ("      // ---------- Dialogo de NPC (fase 64)",
   "      // Kit inicial (fase 75): una fila con lo que incluye y el motivo si no se puede pedir.\n"
   "      filasKit: function () {\n"
   "        const T = G().get(\"DatosGame\").getChild(\"Textos\").getChild(\"Kit\").toJSObject(), P = G().get(\"Perfil\"), mot = L.kitCumple(P);\n"
   "        const lista = G().get(\"DatosGame\").getChild(\"Config\").getChild(\"KitBasico\").getChild(\"Objetos\").toJSObject().map(function (o) { return o.Cantidad + \" \" + L.nombre(o.ItemId); }).join(\", \");\n"
   "        return [{ id: \"kit\", titulo: T.Titulo, lineas: [T.Contiene.replace(\"{lista}\", lista), mot ? T[mot] : \"\"], boton: mot ? \"-\" : T.Boton, ok: !mot,\n"
   "          hacer: function () { return L.kitEntregar(P) ? T.Hecho : T[L.kitCumple(P) || \"Nada\"]; } }];\n"
   "      },\n"
   "      // ---------- Dialogo de NPC (fase 64)"))
guardar_validado(p, ruta)
print("fase 75 aplicada")
