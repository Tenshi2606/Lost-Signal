"""Fase 46 (S1, ADR-030): lsStats v1 + DatosGame.Config.Jugador.Base. SIN cambio de juego: mismos numeros que tenian las variables del Player.
lsRobot v4 (+stats, capa Equipo); la velocidad que calculaba el bloque de integridad pasa a un bloque nuevo que usa lsStats.
Uso: python3 Herramientas/fases/fase46_lsstats.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
# ---------- 1. datos ----------
D = gvar(p, "DatosGame"); cfg = child(D, "Config")
assert child(cfg, "Jugador") is None, "ya aplicada"
base = {"VelocidadAndar": 160, "FactorCorrer": 1.6, "FactorAgachado": 0.5, "EnergiaMax": 100, "EnergiaDrenaje": 20,
        "EnergiaRegen": 20, "EnergiaRegenRetardo": 1.2, "EnergiaUmbral": 25}
# los valores deben ser los que ya tiene el Player (no se inventa ninguno)
pl = next(o for o in p["objects"] if o["name"] == "Player"); pv = {v["name"]: to_py(v) for v in pl["variables"]}
for k, (g_, h) in {"VelocidadAndar": ("Movimiento", "VelocidadBase"), "FactorCorrer": ("Sprint", "MultiplicadorSprint"), "FactorAgachado": ("Movimiento", "MultiplicadorSigilo"),
                   "EnergiaMax": ("Sprint", "StaminaMaxima"), "EnergiaDrenaje": ("Sprint", "StaminaDrenaje"), "EnergiaRegen": ("Sprint", "StaminaRegen"),
                   "EnergiaRegenRetardo": ("Sprint", "RegenDelay"), "EnergiaUmbral": ("Sprint", "UmbralRecuperacion")}.items():
    assert pv[g_][h] == base[k], (k, pv[g_][h], base[k])
nuevo = V("Jugador", {"Base": base})
i = next(n for n, c in enumerate(cfg["children"]) if c["name"] == "KitBasico")  # orden alfabetico, como guarda GDevelop
cfg["children"].insert(i, nuevo)
# ---------- 2. bloque de integridad (lsRobot v4) ----------
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
ex = next(x for x in p["externalEvents"] if x["name"] == "Sis_Jugador")
cand = [b for b in bloques(ex["events"]) if b["inlineCode"][0].startswith("// Integridad del robot")]; assert len(cand) == 1
bl = cand[0]; t = "\n".join(bl["inlineCode"])
def rep(viejo, nuevo_):
    global t
    assert t.count(viejo) == 1, viejo[:60]; t = t.replace(viejo, nuevo_)
rep("// Deja Player.Vida.Actual/Maxima (los eventos de abajo lo pasan a Health: a 0 mueres) y la velocidad (armadura y tratamiento).",
    "// Deja Player.Vida.Actual/Maxima (los eventos de abajo lo pasan a Health: a 0 mueres). La velocidad y el sprint los calcula el bloque \"Estadisticas del jugador\" (lsStats).")
rep("game.lsRobot.version !== 3", "game.lsRobot.version !== 4"); rep("    version: 3,\n    cfg:", "    version: 4,\n    cfg:")
rep("    // Lineas de texto con lo que da un objeto (para la ficha del inventario)\n",
    "    // Capa \"equipo\" de lsStats (ADR-030): { Suma{attr:n}, Mult{attr:x} }. Pura: no escribe nada ni llama a lsStats.\n"
    "    stats: function (raiz) {\n      const A = game.lsRobot.armadura(raiz);\n"
    "      return { Suma: {}, Mult: { VelocidadAndar: (A && A.def.Velocidad > 0 ? A.def.Velocidad : 1) * game.lsRobot.modulos(raiz).vel } };\n    },\n"
    "    // Lineas de texto con lo que da un objeto (para la ficha del inventario)\n")
rep('''  const A = R.armadura(raiz);
  const mult = (A && A.def.Velocidad > 0 ? A.def.Velocidad : 1) * R.modulos(raiz).vel * (pv.get("Curacion").getChild("Usando").getAsNumber() === 1 ? c.FactorMovTratando : 1);
  const M = pv.get("Movimiento");
  M.getChild("VelocidadActual").setNumber(M.getChild("VelocidadBase").getAsNumber() * mult);
''', '')
rep("  const R = game.lsRobot, c = R.cfg();\n", "  const R = game.lsRobot;\n")
bl["inlineCode"] = t.split("\n")
# ---------- 3. bloque nuevo: lsStats ----------
NUEVO = r'''// Estadisticas del jugador (ADR-030, cada fotograma). game.lsStats calcula cada atributo por capas:
//   valor = (Base + suma de Suma) x producto de Mult. Base: DatosGame.Config.Jugador.Base. Proveedores = funciones puras (raiz) => { Suma{attr:n}, Mult{attr:x} } o null;
//   nunca llaman a lsStats (sin ciclos). Hoy solo lsRobot.stats (equipo); luego lsModulos (Santuario) y los temporales.
// Deja el resultado en las variables del Player que leen los eventos de movimiento y sprint (Movimiento.*, Sprint.*): son espejo, no se editan a mano.
// S1 = mismos valores que antes (160, x1,6, x0,5, 100/20/20, 1,2 s, 25). Una pasada por fotograma, como la velocidad de antes.
// El factor de tratamiento (Curacion.Usando) sigue aqui, aun no es una capa temporal.
(function (runtimeScene) {
  const game = runtimeScene.getGame(), R = game.lsRobot;
  const player = runtimeScene.getObjects("Player")[0];
  if (!R || !player) return;
  const g = game.getVariables(), pv = player.getVariables();
  if (!game.lsStats || game.lsStats.version !== 1) game.lsStats = {
    version: 1,
    // shortcut: Base cacheada al crear la libreria; si se edita en juego, recargar la escena.
    base: function () { return this._base || (this._base = g.get("DatosGame").getChild("Config").getChild("Jugador").getChild("Base").toJSObject()); },
    proveedores: [function (raiz) { return game.lsRobot && game.lsRobot.stats ? game.lsRobot.stats(raiz) : null; }],
    // Suma y Mult de todas las capas: { Suma{}, Mult{} }
    capas: function (raiz) {
      const r = { Suma: {}, Mult: {} };
      this.proveedores.forEach(function (f) {
        const c = f(raiz); if (!c) return;
        Object.keys(c.Suma || {}).forEach(function (a) { r.Suma[a] = (r.Suma[a] || 0) + c.Suma[a]; });
        Object.keys(c.Mult || {}).forEach(function (a) { r.Mult[a] = (r.Mult[a] === undefined ? 1 : r.Mult[a]) * c.Mult[a]; });
      });
      return r;
    },
    valor: function (a, raiz, capas) {
      const c = capas || this.capas(raiz), b = this.base();
      return (b[a] + (c.Suma[a] || 0)) * (c.Mult[a] === undefined ? 1 : c.Mult[a]);
    },
    todos: function (raiz) { const c = this.capas(raiz), b = this.base(), s = this, r = {}; Object.keys(b).forEach(function (a) { r[a] = s.valor(a, raiz, c); }); return r; },
    // Desglose para depurar o mostrar: { Base, Suma, Mult, Valor }
    resumen: function (a, raiz) { const c = this.capas(raiz); return { Base: this.base()[a], Suma: c.Suma[a] || 0, Mult: c.Mult[a] === undefined ? 1 : c.Mult[a], Valor: this.valor(a, raiz, c) }; }
  };
  const S = game.lsStats, raiz = g.get(runtimeScene.lsExpedicion ? "Expedicion" : "Perfil"), v = S.todos(raiz);
  const M = pv.get("Movimiento"), SP = pv.get("Sprint");
  M.getChild("VelocidadBase").setNumber(S.base().VelocidadAndar);
  M.getChild("MultiplicadorSigilo").setNumber(v.FactorAgachado);
  SP.getChild("MultiplicadorSprint").setNumber(v.FactorCorrer);
  SP.getChild("StaminaMaxima").setNumber(v.EnergiaMax);
  SP.getChild("StaminaDrenaje").setNumber(v.EnergiaDrenaje);
  SP.getChild("StaminaRegen").setNumber(v.EnergiaRegen);
  SP.getChild("RegenDelay").setNumber(v.EnergiaRegenRetardo);
  SP.getChild("UmbralRecuperacion").setNumber(v.EnergiaUmbral);
  const tratando = pv.get("Curacion").getChild("Usando").getAsNumber() === 1 ? R.cfg().FactorMovTratando : 1;
  M.getChild("VelocidadActual").setNumber(v.VelocidadAndar * tratando);
})(runtimeScene);'''
grupo = next(g_ for g_ in ex["events"] if g_.get("name") == "Integridad")
k = grupo["events"].index(bl); ev = copy.deepcopy(bl); ev["inlineCode"] = NUEVO.split("\n")
grupo["events"].insert(k + 1, ev)
guardar_validado(p, ruta)
print("fase 46 aplicada")
