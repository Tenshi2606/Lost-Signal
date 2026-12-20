"""Fase 81: maquina de estados de animacion centralizada (lsAnim).
- DatosGame.Animaciones.<Objeto>.Estados.<Estado> {Anim, Alt}: Anim = animacion del objeto ("" = aun sin dibujar); Alt = estado que se usa mientras tanto.
  Enemigos sin entrada propia usan Animaciones.Enemigo. Dibujar la animacion y poner su nombre en Anim = hecho, sin tocar eventos.
- Jugador: Idle, Caminar, Correr, Sigilo (Alt Caminar), Rodar (Alt Correr: cuando exista la animacion de rodar, Anim = su nombre), Muerte.
- lsAnim v1 (Sis_Jugador_Control, grupo «Animaciones y sonido»): estados, resolver, estadoJugador, aplicar(o, objeto, estado). Sustituye los 3 eventos que
  fijaban Estado.AnimacionDeseada (idle/walk/run); el evento que aplica el nombre (SetName) y los pasos siguen igual. Enemigos y demas: lsAnim.aplicar(o, nombre, estado).
Uso: python3 Herramientas/fases/fase81_animaciones.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
DG = gvar(p, "DatosGame"); assert child(DG, "Animaciones") is None, "ya aplicada"
DG["children"].append(V("Animaciones", {
  "Player": {"Estados": {"Idle": {"Anim": "idle", "Alt": ""}, "Caminar": {"Anim": "walk", "Alt": "Idle"}, "Correr": {"Anim": "run", "Alt": "Caminar"},
                         "Sigilo": {"Anim": "", "Alt": "Caminar"}, "Rodar": {"Anim": "", "Alt": "Correr"}, "Muerte": {"Anim": "death", "Alt": "Idle"}}},
  "Enemigo": {"Estados": {"Idle": {"Anim": "idle", "Alt": ""}, "Caminar": {"Anim": "walk", "Alt": "Idle"}, "Atacar": {"Anim": "attack", "Alt": "Idle"},
                          "Aparecer": {"Anim": "spawn", "Alt": "Idle"}, "Herido": {"Anim": "", "Alt": "Idle"}, "Muerte": {"Anim": "death", "Alt": "Idle"}}}}))
ex = next(e for e in p["externalEvents"] if e["name"] == "Sis_Jugador")
ctrl = next(g for g in ex["events"] if g.get("name") == "Sis_Jugador_Control")
grp = next(g for g in ctrl["events"] if g.get("name") == "Animaciones y sonido")
def js(e): return e.get("type", "").endswith("Standard") and any(a["type"]["value"] == "SetStringObjectVariable" and a["parameters"][1] == "Estado.AnimacionDeseada" for a in e.get("actions", []))
idx = [i for i, e in enumerate(grp["events"]) if js(e)]
assert len(idx) == 3 and idx == list(range(idx[0], idx[0] + 3)), idx
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
molde = next(e for e in todos(ex["events"]) if e.get("type") == "BuiltinCommonInstructions::JsCode" and any("game.lsMovimiento" in l for l in e["inlineCode"]))
cod = '''// Animaciones (Sis_Jugador_Control, fase 81): game.lsAnim = maquina de estados de animacion. Datos: DatosGame.Animaciones.<Objeto>.Estados.<Estado> {Anim, Alt}.
// Anim = animacion del objeto ("" = aun sin dibujar); Alt = estado que se usa mientras tanto. Enemigos sin entrada propia usan Animaciones.Enemigo.
// Otros objetos: game.lsAnim.aplicar(objeto, "Nombre", "Estado"). Aqui: estado del jugador -> Estado.AnimacionDeseada (lo aplica el evento siguiente).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsAnim || game.lsAnim.version !== 1) {
    const D = function () { return game.getVariables().get("DatosGame"); }, cache = {};
    game.lsAnim = {
      version: 1,
      estados: function (objeto) {
        if (cache[objeto]) return cache[objeto];
        const A = D().getChild("Animaciones"), n = A.hasChild(objeto) ? objeto : (D().getChild("Enemigos").hasChild(objeto) && A.hasChild("Enemigo") ? "Enemigo" : "");
        return (cache[objeto] = n ? A.getChild(n).getChild("Estados").toJSObject() : {});
      },
      // Animacion concreta de un estado: la suya o, si aun no existe, la de su Alt (maximo 8 saltos)
      resolver: function (objeto, estado) {
        const E = game.lsAnim.estados(objeto); let s = estado;
        for (let i = 0; i < 8 && s && E[s]; i++) { if (E[s].Anim) return E[s].Anim; s = E[s].Alt; }
        return "";
      },
      estadoJugador: function (p) {
        const v = p.getVariables(), n = function (a, b) { return v.get(a).getChild(b).getAsNumber(); };
        return n("Rodar", "Activo") === 1 ? "Rodar" : n("Sprint", "Activo") === 1 ? "Correr" : n("Movimiento", "EstaMoviendose") === 1 ? (n("Movimiento", "Sigilo") === 1 ? "Sigilo" : "Caminar") : "Idle";
      },
      aplicar: function (o, objeto, estado) { const a = game.lsAnim.resolver(objeto, estado); if (a && o.lsAnimActual !== a) { o.setAnimationName(a); o.lsAnimActual = a; } return a; }
    };
  }
  const A = game.lsAnim, p = runtimeScene.getObjects("Player")[0];
  if (!p || p.getVariables().get("Estado").getChild("Actual").getAsNumber() !== 0) return;
  const a = A.resolver("Player", A.estadoJugador(p));
  if (a) p.getVariables().get("Estado").getChild("AnimacionDeseada").setString(a);
})(runtimeScene);'''
nuevo = copy.deepcopy(molde); nuevo["inlineCode"] = cod.split("\n")
grp["events"][idx[0]:idx[0] + 3] = [nuevo]
guardar_validado(p, ruta); print("fase 81 aplicada")
