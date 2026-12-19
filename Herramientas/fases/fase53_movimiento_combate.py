"""Fase 53 (S2, ADR-035): rodar, estado de combate y capa temporal de lsStats.
- Rodar (Espacio, Input.Rodar): Config.Jugador.Rodar {Velocidad, Duracion, Coste, Recuperacion, Inmune}. lsMovimiento (Sis_Jugador): entrada() desde Sis_Input
  (estado, energia, direccion, bloquea disparar/recargar/arma/interactuar/uso rapido/correr/sigilo) y velocidad() entre el suavizado y el SetX/SetY del movimiento
  (mismo pipeline: las colisiones siguen siendo las de siempre). Sin invulnerabilidad salvo Inmune = 1 (supervivencia.js descarta el dano pendiente).
- Combate: lsCombate (Sis_Enemigos, tras la IA) escribe Expedicion.Combate {Activo, Amenazas, Salida}. Config.Combate {TiempoSalida, DistMax, CosteCorrerCombate, CosteCorrerFuera}.
  Amenaza = enemigo con Estado.Encombate = 1 (persigue/busca) a menos de DistMax; tambien entra al perder integridad.
- lsStats v3: proveedor temporal (tratamiento = FactorMovTratando, coste de correr segun combate, Expedicion.Efectos.<Id> {Suma{}, Mult{}}). Con CosteCorrerFuera = CosteCorrerCombate = 20 (hoy) nada cambia.
Uso: python3 Herramientas/fases/fase53_movimiento_combate.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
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
def js(codigo): return {"type": "BuiltinCommonInstructions::JsCode", "inlineCode": codigo.split("\n"), "parameterObjects": "", "useStrict": True, "eventsSheetExpanded": False}
def externo(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def inserta_tras(evs, pred, nuevo, despues=True):
    for i, e in enumerate(evs):
        if pred(e): evs.insert(i + 1 if despues else i, nuevo); return True
        if inserta_tras(e.get("events", []), pred, nuevo, despues): return True
def grupo(evs, nombre):
    for e in evs:
        if e.get("name") == nombre: return e
        r = grupo(e.get("events", []), nombre)
        if r: return r
DG = gvar(p, "DatosGame"); cfg = child(DG, "Config")
assert child(child(cfg, "Jugador"), "Rodar") is None, "ya aplicada"
# ---------- 1. datos ----------
setchild(child(cfg, "Jugador"), "Rodar", {"Velocidad": 420, "Duracion": 0.25, "Coste": 25, "Recuperacion": 0.6, "Inmune": 0})
cfg["children"].insert(next(n for n, c in enumerate(cfg["children"]) if c["name"] == "FeedbackArma"), V("Combate", {"TiempoSalida": 6, "DistMax": 900, "CosteCorrerCombate": 20, "CosteCorrerFuera": 20}))
setchild(child(gvar(p, "ConfigGame"), "Input"), "Rodar", "Space")
gvar(p, "Input")["children"].append(V("Rodar", 0))
setchild(gvar(p, "Expedicion"), "Combate", {"Activo": 0, "Amenazas": 0, "Salida": 0})
setchild(gvar(p, "Expedicion"), "Efectos", {})
child(child(cfg, "Tactil"), "Botones")["children"].append(V("Rodar", {"Accion": "Rodar", "AccionMantener": "", "EnPausa": 0, "Mantener": 0, "R": 36, "Texto": "ROLL", "X": 880, "Y": 560}))
pl = next(o for o in p["objects"] if o["name"] == "Player")
pl["variables"].append(V("Rodar", {"Activo": 0, "Tiempo": 0, "Recuperacion": 0, "DirX": 0, "DirY": 0}))
# ---------- 2. Sis_Input ----------
gi = grupo(externo("Sis_Input")["events"], "Sis_Input")
reset = next(e for e in gi["events"] if any(a["parameters"][0] == "Input.Rapido" for a in e.get("actions", [])) and len(e["actions"]) > 10)
reset["actions"].append(copy.deepcopy(next(a for a in reset["actions"] if a["parameters"][0] == "Input.Rapido")))
reset["actions"][-1]["parameters"][0] = "Input.Rodar"
tecla = next(e for e in gi["events"] if any("ConfigGame.Input.Rapido" in str(c["parameters"]) for c in e.get("conditions", [])))
nuevo = copy.deepcopy(tecla); nuevo["conditions"][0]["parameters"][1] = "GlobalVariableString(ConfigGame.Input.Rodar)"; nuevo["actions"][0]["parameters"][0] = "Input.Rodar"
nuevos_uuid(nuevo); gi["events"].insert(gi["events"].index(tecla) + 1, nuevo)
gi["events"].append(js("""// Rodar (ADR-035): despues de leer las teclas y antes de que nadie lea Input.*; lsMovimiento vive en Sis_Jugador.
(function (runtimeScene) { const M = runtimeScene.getGame().lsMovimiento; if (M) M.entrada(runtimeScene); })(runtimeScene);"""))
# ---------- 3. Sis_Jugador: lsMovimiento + velocidad del rodar ----------
MOV = r"""// Movimiento (Sis_Jugador_Control, ADR-035): game.lsMovimiento. Rodar = Config.Jugador.Rodar {Velocidad (<= 600: a 20 FPS el paso es < 32 px), Duracion s, Coste (energia), Recuperacion s, Inmune 0/1}.
// Estado en Player.Rodar {Activo, Tiempo, Recuperacion, DirX, DirY}. entrada() (desde Sis_Input) lo gestiona y, mientras rueda, apaga las entradas de disparar, recargar, armas,
// interactuar, uso rapido, correr y sigilo. velocidad() (aqui, tras el suavizado y antes del SetX/SetY) fija la velocidad: las colisiones son las de siempre.
// No se rueda con tratamiento en curso, muerto, en pausa, en recuperacion o sin energia. Agacharse = sigilo (C): sin cambios.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  const player = runtimeScene.getObjects("Player")[0];
  if (!game.lsMovimiento || game.lsMovimiento.version !== 1) {
    const g = function () { return game.getVariables(); };
    const BLOQUEA = ["Disparo", "Recargar", "Arma1", "Arma2", "Interactuar", "InteractuarMantener", "Curar", "Rapido", "Correr", "Sigilo"];
    game.lsMovimiento = {
      version: 1,
      cfg: function () { return g().get("DatosGame").getChild("Config").getChild("Jugador").getChild("Rodar").toJSObject(); },
      activo: function (pv) { return pv.get("Rodar").getChild("Activo").getAsNumber() === 1; },
      entrada: function (scene) {
        const pl = scene.getObjects("Player")[0]; if (!pl) return;
        const pv = pl.getVariables(), R = pv.get("Rodar"), I = g().get("Input"), est = scene.getVariables().get("EstadosGame");
        if (est.getChild("Pausa").getAsNumber() === 1) return;
        const dt = scene.getTimeManager().getElapsedTime() / 1000, c = this.cfg();
        const rec = R.getChild("Recuperacion"); if (rec.getAsNumber() > 0) rec.setNumber(Math.max(0, rec.getAsNumber() - dt));
        if (R.getChild("Activo").getAsNumber() === 1) {
          const t = R.getChild("Tiempo").getAsNumber() - dt;
          if (t <= 0 || est.getChild("Muerte").getAsNumber() !== 0) { R.getChild("Activo").setNumber(0); R.getChild("Tiempo").setNumber(0); rec.setNumber(c.Recuperacion); const M = pv.get("Movimiento"); M.getChild("VelocidadX").setNumber(0); M.getChild("VelocidadY").setNumber(0); }
          else R.getChild("Tiempo").setNumber(t);
        } else if (I.getChild("Rodar").getAsNumber() === 1 && rec.getAsNumber() <= 0) {
          const SP = pv.get("Sprint").getChild("StaminaActual");
          if (est.getChild("Muerte").getAsNumber() === 0 && pv.get("Estado").getChild("Actual").getAsNumber() === 0 && pv.get("Curacion").getChild("Usando").getAsNumber() === 0 && SP.getAsNumber() >= c.Coste) {
            let dx = I.getChild("Derecha").getAsNumber() - I.getChild("Izquierda").getAsNumber(), dy = I.getChild("Abajo").getAsNumber() - I.getChild("Arriba").getAsNumber();
            if (dx === 0 && dy === 0) { dx = I.getChild("ApuntarX").getAsNumber() - pl.getCenterXInScene(); dy = I.getChild("ApuntarY").getAsNumber() - pl.getCenterYInScene(); }
            const n = Math.hypot(dx, dy) || 1;
            SP.setNumber(SP.getAsNumber() - c.Coste);
            R.getChild("DirX").setNumber(dx / n); R.getChild("DirY").setNumber(dy / n); R.getChild("Tiempo").setNumber(c.Duracion); R.getChild("Activo").setNumber(1);
          }
        }
        if (R.getChild("Activo").getAsNumber() === 1) BLOQUEA.forEach(function (k) { I.getChild(k).setNumber(0); });
      },
      velocidad: function (pl) {
        const pv = pl.getVariables(), R = pv.get("Rodar"); if (R.getChild("Activo").getAsNumber() !== 1) return;
        const v = this.cfg().Velocidad, M = pv.get("Movimiento");
        M.getChild("VelocidadX").setNumber(R.getChild("DirX").getAsNumber() * v); M.getChild("VelocidadY").setNumber(R.getChild("DirY").getAsNumber() * v);
      }
    };
  }
  if (player) game.lsMovimiento.velocidad(player);
})(runtimeScene);"""
mov = grupo(externo("Sis_Jugador")["events"], "Movimiento (direccion, velocidad, posicion)")
princ = next(e for e in mov["events"] if e.get("type") == "BuiltinCommonInstructions::Standard")
lerp = next(e for e in princ["events"] if any("lerp" in str(a["parameters"]) for a in e.get("actions", [])))
princ["events"].insert(princ["events"].index(lerp) + 1, js(MOV))
# ---------- 4. lsCombate (Sis_Enemigos, tras la IA) ----------
COMB = r"""// Estado de combate (Sis_Enemigos, ADR-035): game.lsCombate escribe Expedicion.Combate {Activo, Amenazas, Salida}. Config en DatosGame.Config.Combate.
// Amenaza = enemigo vivo con Estado.Encombate = 1 (persigue o busca; lo deja ia_enemigos) a menos de DistMax. Tambien entra al perder integridad.
// Sale tras TiempoSalida s sin amenazas (cualquier amenaza reinicia la cuenta). Solo en expedicion. Lo lee lsStats (coste de correr).
(function (runtimeScene) {
  const game = runtimeScene.getGame(), E = game.lsEnemigos, player = runtimeScene.getObjects("Player")[0];
  if (!E || !player || !runtimeScene.lsExpedicion) return;
  const g = game.getVariables(), est = runtimeScene.getVariables().get("EstadosGame");
  const dt = runtimeScene.getTimeManager().getElapsedTime() / 1000;
  if (est.getChild("Pausa").getAsNumber() === 1 || dt <= 0) return;
  const C = g.get("Expedicion").getChild("Combate"), cfg = g.get("DatosGame").getChild("Config").getChild("Combate").toJSObject();
  const vida = player.getVariables().get("Vida").getChild("Actual").getAsNumber();
  if (!game.lsCombate || game.lsCombate.version !== 1) game.lsCombate = { version: 1, escena: null, vida: vida };
  const L = game.lsCombate;
  if (L.escena !== runtimeScene) { L.escena = runtimeScene; L.vida = vida; C.getChild("Activo").setNumber(0); C.getChild("Amenazas").setNumber(0); C.getChild("Salida").setNumber(0); }
  const px = player.getCenterXInScene(), py = player.getCenterYInScene();
  let n = 0;
  E.nombres().forEach(function (nombre) {
    runtimeScene.getObjects(nombre).forEach(function (e) {
      const Es = e.getVariables().get("Estado");
      if (Es.getChild("Encombate").getAsNumber() === 1 && Es.getChild("Muriendo").getAsNumber() !== 1 && Math.hypot(e.getCenterXInScene() - px, e.getCenterYInScene() - py) <= cfg.DistMax) n++;
    });
  });
  const herido = vida < L.vida - 0.001; L.vida = vida;
  C.getChild("Amenazas").setNumber(n);
  if (n > 0 || herido) { C.getChild("Activo").setNumber(1); C.getChild("Salida").setNumber(cfg.TiempoSalida); }
  else if (C.getChild("Activo").getAsNumber() === 1) {
    const s = C.getChild("Salida").getAsNumber() - dt;
    if (s <= 0) { C.getChild("Activo").setNumber(0); C.getChild("Salida").setNumber(0); } else C.getChild("Salida").setNumber(s);
  }
})(runtimeScene);"""
assert inserta_tras(externo("Sis_Enemigos")["events"], lambda e: "inlineCode" in e and "// IA de enemigos (todos los tipos" in "\n".join(e["inlineCode"]), js(COMB))
# ---------- 5. lsStats v3: proveedor temporal ----------
parchea("game.lsStats = {",
  ('//   nunca llaman a lsStats (sin ciclos). Hoy solo lsRobot.stats (equipo); luego lsModulos (Santuario) y los temporales.', '//   nunca llaman a lsStats (sin ciclos). Capas: lsRobot.stats (equipo), lsModulos (Santuario) y la temporal (tratamiento, combate, Expedicion.Efectos).'),
  ('// El factor de tratamiento (Curacion.Usando) sigue aqui, aun no es una capa temporal.\n', ''),
  ('if (!game.lsStats || game.lsStats.version !== 2) game.lsStats = {\n    version: 2,', 'if (!game.lsStats || game.lsStats.version !== 3) game.lsStats = {\n    version: 3,\n    contexto: null, // { pv, enExp } lo fija cada fotograma quien calcula (los proveedores son puros: leen esto y los datos)'),
  ('      function () { return game.lsModulos ? game.lsModulos.stats() : null; }], // Santuario (S4)',
   '''      function () { return game.lsModulos ? game.lsModulos.stats() : null; }, // Santuario (S4)
      function () { // temporal (S2): tratamiento, coste de correr segun combate y efectos de la expedicion (Expedicion.Efectos.<Id> { Suma{}, Mult{} }, los crea quien los da)
        const c = game.lsStats.contexto, r = { Suma: {}, Mult: {} }; if (!c) return r;
        if (c.pv.get("Curacion").getChild("Usando").getAsNumber() === 1) r.Mult.VelocidadAndar = game.lsRobot.cfg().FactorMovTratando;
        const b = game.lsStats.base().EnergiaDrenaje, CB = g.get("DatosGame").getChild("Config").getChild("Combate");
        if (b > 0) r.Mult.EnergiaDrenaje = CB.getChild(c.enExp && g.get("Expedicion").getChild("Combate").getChild("Activo").getAsNumber() === 1 ? "CosteCorrerCombate" : "CosteCorrerFuera").getAsNumber() / b;
        if (c.enExp) { const ef = g.get("Expedicion").getChild("Efectos").toJSObject() || {}; Object.keys(ef).forEach(function (id) {
          Object.keys(ef[id].Suma || {}).forEach(function (a) { r.Suma[a] = (r.Suma[a] || 0) + ef[id].Suma[a]; });
          Object.keys(ef[id].Mult || {}).forEach(function (a) { r.Mult[a] = (r.Mult[a] === undefined ? 1 : r.Mult[a]) * ef[id].Mult[a]; }); }); }
        return r;
      }],'''),
  ('  const S = game.lsStats, raiz = g.get(runtimeScene.lsExpedicion ? "Expedicion" : "Perfil"), v = S.todos(raiz);', '  const S = game.lsStats, raiz = g.get(runtimeScene.lsExpedicion ? "Expedicion" : "Perfil"); S.contexto = { pv: pv, enExp: !!runtimeScene.lsExpedicion }; const v = S.todos(raiz);'),
  ('  const tratando = pv.get("Curacion").getChild("Usando").getAsNumber() === 1 ? R.cfg().FactorMovTratando : 1;\n  M.getChild("VelocidadActual").setNumber(v.VelocidadAndar * tratando);', '  M.getChild("VelocidadActual").setNumber(v.VelocidadAndar);'))
# ---------- 6. supervivencia.js: rodar con Inmune descarta el dano pendiente ----------
parchea("const cg = f && EN.hasChild(f)",
  ('  const D = pv.get("Dano"), DP = D.getChild("Pendiente");\n  if (DP.getAsNumber() > 0) {',
   '  const D = pv.get("Dano"), DP = D.getChild("Pendiente");\n  if (DP.getAsNumber() > 0 && pv.get("Rodar").getChild("Activo").getAsNumber() === 1 && DG.getChild("Config").getChild("Jugador").getChild("Rodar").getChild("Inmune").getAsNumber() === 1) DP.setNumber(0); // rodar inmune (opcional, ADR-035)\n  if (DP.getAsNumber() > 0) {'))
guardar_validado(p, ruta)
