"""Fase 29: (1) enemigos de zona vivos se conservan al salir del mapa (Vivos con Tipo + Id estable de zona);
(2) el hueco Armadura desaparece: los chalecos pasan a ser piezas de Torso con durabilidad (migracion al cargar).
Uso: python3 fase29_persistencia_armadura.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame")
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, viejo, nuevo):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"]); assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")

# ---------- 1. enemigos de zona ----------
MAPA = "// Estado de cada mapa durante la expedicion"
parchea(MAPA, "Vida: e.o.getVariables().get(\"Stats\").getChild(\"VidaActual\").getAsNumber() };", "Vida: e.o.getVariables().get(\"Stats\").getChild(\"VidaActual\").getAsNumber(), Tipo: e.n };")
parchea(MAPA, "    M.getChild(\"Visitado\").setNumber(1);\n    const llegada", "    runtimeScene.lsVisitaPrevia = M.getChild(\"Visitado\").getAsNumber() === 1;\n    M.getChild(\"Visitado\").setNumber(1);\n    const llegada")
parchea(MAPA, "  // ---------- Cada fotograma: seguidos que mueren", '''  // Enemigos de zona que seguian vivos al salir (Vivos con Tipo y Id "Zona<IDZona>_<n>"): se recrean donde estaban, con su vida. Esperan a que exista lsEnemigos.
  if (runtimeScene.lsVisitaPrevia && !runtimeScene.lsZonaRecreada && game.lsEnemigos) {
    runtimeScene.lsZonaRecreada = true;
    const vivos = M.getChild("Vivos").toJSObject() || {}, muertos = M.getChild("Muertos");
    Object.keys(vivos).forEach(function (id) {
      const v = vivos[id];
      if (!v.Tipo || muertos.hasChild(id) || (runtimeScene.lsSeguidos || []).some(function (s) { return s.id === id; })) return;
      const o = runtimeScene.createObject(v.Tipo);
      if (!o) return;
      o.setPosition(v.X, v.Y); o.setZOrder(6);
      if (!game.lsEnemigos.preparar(runtimeScene, o, v.Tipo, true)) { o.deleteFromScene(); return; }
      LM.seguir(runtimeScene, o, id);
    });
  }
  // ---------- Cada fotograma: seguidos que mueren''')
parchea(MAPA, "// shortcut: los enemigos de zona que sigan vivos al salir del mapa no se guardan (la zona ya no se repite); guardarlos si hace falta.", "// Enemigos de zona (spawn): Id \"Zona<IDZona>_<n>\" (zona.js); si siguen vivos al salir se guardan en Vivos con su Tipo y se recrean al volver (posicion y vida; la IA vuelve a empezar en guardia).")
ZON = "// Spawn por zona: cuando el jugador entra"
parchea(ZON, "      e.setZOrder(6);\n      if (!E.preparar(runtimeScene, e, tipo, true)) { e.deleteFromScene(); continue; }",
 "      e.setZOrder(6);\n      if (!E.preparar(runtimeScene, e, tipo, true)) { e.deleteFromScene(); continue; }\n      const LM = runtimeScene.getGame().lsMapa; if (LM && runtimeScene.lsExpedicion) LM.seguir(runtimeScene, e, \"Zona\" + id + \"_\" + i); // Id estable: muerto/vivo se conserva por mapa")

# ---------- 2. Armadura -> pieza de Torso con durabilidad ----------
items = child(DG, "Items")
for c in items["children"]:
    d = to_py(c)
    if d.get("Tipo") == "armadura":
        for k in c["children"]:
            if k["name"] == "Tipo": k["value"] = "pieza"
        c["children"].append(V("Parte", "Torso"))
equipo = child(child(DG, "Jugador"), "Equipo")
equipo["children"] = [c for c in equipo["children"] if c["name"] != "Armadura"]
vend = child(child(DG, "Vendedores"), "Mecanico")
child(vend, "Compra")["children"] = [c for c in child(vend, "Compra")["children"] if c.get("value") != "armadura"]

SJ = "// Integridad del robot (Santuario y mapas"
t = "\n".join([b for b in TODOS if SJ in "\n".join(b["inlineCode"])][0]["inlineCode"])
i0 = t.index("    // Armadura equipada (hueco Armadura)"); i1 = t.index("    // Estado del robot ahora")
nuevo = '''    // Pieza con durabilidad equipada (chaleco: pieza de Torso con DurabilidadMax): { v (variable del objeto), def, dur, max } o null
    armadura: function (raiz) {
      const eq = raiz.getChild("Equipo"), H = L.huecos(), k = Object.keys(H).find(function (s) {
        if (H[s].Acepta !== "pieza" || !eq.hasChild(s)) return false;
        const e = eq.getChild(s).toJSObject(), d = e && e.ItemId ? L.def(e.ItemId) : null;
        return !!d && d.DurabilidadMax > 0;
      });
      if (!k) return null;
      const v = eq.getChild(k), e = v.toJSObject(), d = L.def(e.ItemId);
      const dur = e.Estado && typeof e.Estado.Durabilidad === "number" ? e.Estado.Durabilidad : d.DurabilidadMax;
      return { v: v, def: d, dur: dur, max: d.DurabilidadMax };
    },
'''
t = t[:i0] + nuevo + t[i1:]
[b for b in TODOS if SJ in "\n".join(b["inlineCode"])][0]["inlineCode"] = t.split("\n")

CAR = "// Aplica Partida.Carga"
parchea(CAR, "      Object.keys(L.huecos()).forEach(function (s) {\n        const e = c.Equipo && c.Equipo[s];\n        if (valida(e) && L.encaja(L.def(e.ItemId), s)) perfil.getChild(\"Equipo\").getChild(s).fromJSObject(limpia(e));\n      });",
 '''      // Migracion fase 29: el hueco Armadura ya no existe; su chaleco (ahora pieza de Torso) va al Torso si esta libre, si no al alijo.
      const eqIn = Object.assign({}, c.Equipo || {});
      if (valida(eqIn.Armadura)) { const a = renombra(eqIn.Armadura); if (!valida(eqIn.Torso)) eqIn.Torso = a; else sobra.push(limpia(a)); }
      Object.keys(L.huecos()).forEach(function (s) {
        const e = eqIn[s];
        if (valida(e) && L.encaja(L.def(e.ItemId), s)) perfil.getChild("Equipo").getChild(s).fromJSObject(limpia(e));
        else if (valida(e)) sobra.push(limpia(e)); // no encaja (hueco o objeto cambiado): no se pierde
      });''')
guardar(p, ruta); print("fase 29 aplicada")
