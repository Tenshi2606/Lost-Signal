// Movimiento (Sis_Jugador_Control, ADR-035) y acciones del jugador: game.lsMovimiento. Rodar = Config.Jugador.Rodar {Velocidad (<= 600: a 20 FPS el paso es < 32 px), Duracion s, Coste (energia en combate), CosteFuera (fuera de combate y Santuario; fase 69), Recuperacion s, Inmune 0/1}.
// Estado en Player.Rodar {Activo, Tiempo, Recuperacion, DirX, DirY}. entrada() (al final de Sis_Input, tras teclas, tactil y transicion) gestiona el rodar y las reglas de accion; mientras rueda apaga armas,
// interactuar, uso rapido, correr y sigilo (BLOQUEA). velocidad() (aqui, tras el suavizado y antes del SetX/SetY) fija la velocidad: las colisiones son las de siempre.
// Reglas de accion (fase 92, Docs/18 J1): DatosGame.Config.Jugador.Acciones.<Id> {Entradas[Input.*], ImpedidaPor[ids], Cancela[ids]}. Las acciones con estado salen de las variables
// que ya existen (ACTIVA): Rodar = Rodar.Activo, Tratar = Curacion.Usando, Recargar = Armas.Recarga.Recargando, Muerto = Estado.Actual 3 o EstadosGame.Muerte. Disparar y Dano son instantaneas.
// accion(scene) = "Libre" | id | "Conflicto" (dos activas incompatibles: aviso en consola, no se esconde). puede(scene, id) = ninguna de ImpedidaPor activa y sin conflicto.
// cancela(scene, id) = para las de Cancela que esten activas (devuelve sus ids). entrada() apaga las Entradas de lo que no puede empezar y cancela lo que choca con lo que empieza.
// Recarga automatica (cargador 0 y reserva > 0): entrada() pide Input.Recargar si puede (antes la iniciaba un evento de Sis_Armas sin mirar el tratamiento).
// Sigilo: C alterna (Sis_Jugador). Rodar reinicia la espera de recuperacion de energia (evento en Sprint del Jugador).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  const player = runtimeScene.getObjects("Player")[0];
  if (!game.lsMovimiento || game.lsMovimiento.version !== 4) {
    const g = function () { return game.getVariables(); };
    const BLOQUEA = ["Arma1", "Arma2", "Interactuar", "InteractuarMantener", "Rapido", "Correr", "Sigilo"]; // Disparo, Recargar y Curar: por Acciones
    const ACTIVA = {
      Muerto: function (pv, scene) { return pv.get("Estado").getChild("Actual").getAsNumber() === 3 || scene.getVariables().get("EstadosGame").getChild("Muerte").getAsNumber() !== 0; },
      Rodar: function (pv) { return pv.get("Rodar").getChild("Activo").getAsNumber() === 1; },
      Tratar: function (pv) { return pv.get("Curacion").getChild("Usando").getAsNumber() === 1; },
      Recargar: function (pv) { return pv.get("Armas").getChild("Recarga").getChild("Recargando").getAsNumber() === 1; }
    };
    const PARAR = {
      Tratar: function (pv) { const c = pv.get("Curacion"); c.getChild("Usando").setNumber(0); c.getChild("Progreso").setNumber(0); c.getChild("Uid").setString(""); },
      Recargar: function (pv) { pv.get("Armas").getChild("Recarga").getChild("Recargando").setNumber(0); }
    };
    game.lsMovimiento = {
      version: 4,
      conflictos: 0, // veces que se vio un conflicto (diagnostico)
      cfg: function () { return g().get("DatosGame").getChild("Config").getChild("Jugador").getChild("Rodar").toJSObject(); },
      // shortcut: reglas cacheadas al crear la libreria (DatosGame no cambia en juego); si se editan en juego, recargar la escena.
      reglas: function () { return this._reglas || (this._reglas = g().get("DatosGame").getChild("Config").getChild("Jugador").getChild("Acciones").toJSObject()); },
      pv: function (scene) { const pl = scene.getObjects("Player")[0]; return pl ? pl.getVariables() : null; },
      activas: function (scene) { const pv = this.pv(scene); return pv ? Object.keys(ACTIVA).filter(function (k) { return ACTIVA[k](pv, scene); }) : []; },
      choca: function (a, b) { const R = this.reglas(), ra = R[a] || {}, rb = R[b] || {}; const en = function (l, x) { return (l || []).indexOf(x) >= 0; }; return en(ra.ImpedidaPor, b) || en(rb.ImpedidaPor, a) || en(ra.Cancela, b) || en(rb.Cancela, a); },
      accion: function (scene) {
        const A = this.activas(scene), self = this;
        if (A.length > 1 && A.indexOf("Muerto") < 0 && A.some(function (a, i) { return A.slice(i + 1).some(function (b) { return self.choca(a, b); }); })) {
          const firma = A.join("+"); if (this._ultimo !== firma) { this.conflictos++; console.warn("[Acciones] conflicto: " + firma + " activas a la vez"); } this._ultimo = firma;
          return "Conflicto";
        }
        this._ultimo = "";
        return A.indexOf("Muerto") >= 0 ? "Muerto" : A.length ? A[0] : "Libre";
      },
      puede: function (scene, id) {
        if (this.accion(scene) === "Conflicto") return false;
        const imp = (this.reglas()[id] || {}).ImpedidaPor || [], A = this.activas(scene);
        return !imp.some(function (k) { return A.indexOf(k) >= 0; });
      },
      cancela: function (scene, id) {
        const pv = this.pv(scene); if (!pv) return [];
        return ((this.reglas()[id] || {}).Cancela || []).filter(function (k) {
          if (!ACTIVA[k] || !ACTIVA[k](pv, scene)) return false;
          if (!PARAR[k]) { console.warn("[Acciones] no se sabe cancelar " + k); return false; }
          PARAR[k](pv); return true;
        });
      },
      // Energia que cuesta rodar ahora: en combate (Expedicion.Combate.Activo, lsCombate) Coste; si no, CosteFuera
      // x 1 / mult de carga (peso, fase 73; lsStats.contexto.carga)
      coste: function (scene, c) { const S = game.lsStats, k = S ? (S.contexto && S.contexto.carga ? 1 / S.contexto.carga.mult : 1) : 1; return k * (scene.lsExpedicion && g().get("Expedicion").getChild("Combate").getChild("Activo").getAsNumber() === 1 ? c.Coste : (c.CosteFuera || 0)); },
      activo: function (pv) { return pv.get("Rodar").getChild("Activo").getAsNumber() === 1; },
      entrada: function (scene) {
        const pl = scene.getObjects("Player")[0]; if (!pl) return;
        const pv = pl.getVariables(), R = pv.get("Rodar"), I = g().get("Input"), est = scene.getVariables().get("EstadosGame");
        if (est.getChild("Pausa").getAsNumber() === 1) return;
        const dt = scene.getTimeManager().getElapsedTime() / 1000, c = this.cfg(), self = this, reglas = this.reglas();
        const rec = R.getChild("Recuperacion"); if (rec.getAsNumber() > 0) rec.setNumber(Math.max(0, rec.getAsNumber() - dt));
        if (R.getChild("Activo").getAsNumber() === 1) {
          const t = R.getChild("Tiempo").getAsNumber() - dt;
          if (t <= 0 || est.getChild("Muerte").getAsNumber() !== 0) { R.getChild("Activo").setNumber(0); R.getChild("Tiempo").setNumber(0); rec.setNumber(c.Recuperacion); const M = pv.get("Movimiento"); M.getChild("VelocidadX").setNumber(0); M.getChild("VelocidadY").setNumber(0); }
          else R.getChild("Tiempo").setNumber(t);
        } else if (I.getChild("Rodar").getAsNumber() === 1 && rec.getAsNumber() <= 0) {
          const SP = pv.get("Sprint").getChild("StaminaActual"), coste = this.coste(scene, c);
          if (pv.get("Estado").getChild("Actual").getAsNumber() === 0 && this.puede(scene, "Rodar") && SP.getAsNumber() >= coste) {
            let dx = I.getChild("Derecha").getAsNumber() - I.getChild("Izquierda").getAsNumber(), dy = I.getChild("Abajo").getAsNumber() - I.getChild("Arriba").getAsNumber();
            if (dx === 0 && dy === 0) { dx = I.getChild("ApuntarX").getAsNumber() - pl.getCenterXInScene(); dy = I.getChild("ApuntarY").getAsNumber() - pl.getCenterYInScene(); }
            const n = Math.hypot(dx, dy) || 1;
            SP.setNumber(SP.getAsNumber() - coste);
            this.cancela(scene, "Rodar");
            R.getChild("DirX").setNumber(dx / n); R.getChild("DirY").setNumber(dy / n); R.getChild("Tiempo").setNumber(c.Duracion); R.getChild("Activo").setNumber(1);
          }
        }
        if (R.getChild("Activo").getAsNumber() === 1) BLOQUEA.forEach(function (k) { I.getChild(k).setNumber(0); });
        // Recarga automatica: se pide como una recarga normal, asi pasa por las mismas reglas y el mismo evento
        if (scene.lsExpedicion && g().get("Expedicion").hasChild("ArmaActual")) {
          const AA = g().get("Expedicion").getChild("ArmaActual");
          if (AA.getChild("Cargador").getAsNumber() === 0 && AA.getChild("Reserva").getAsNumber() > 0 && !ACTIVA.Recargar(pv)) I.getChild("Recargar").setNumber(1);
        }
        // Reglas: lo que no puede empezar pierde su entrada; lo que empieza cancela lo suyo
        Object.keys(reglas).forEach(function (id) {
          const ent = (reglas[id].Entradas || []).filter(function (k) { return I.hasChild(k) && I.getChild(k).getAsNumber() === 1; });
          if (!ent.length || id === "Rodar") return; // Rodar ya se decidio arriba
          if (!self.puede(scene, id)) ent.forEach(function (k) { I.getChild(k).setNumber(0); });
          else self.cancela(scene, id);
        });
      },
      velocidad: function (pl) {
        const pv = pl.getVariables(), R = pv.get("Rodar"); if (R.getChild("Activo").getAsNumber() !== 1) return;
        const v = this.cfg().Velocidad, M = pv.get("Movimiento");
        M.getChild("VelocidadX").setNumber(R.getChild("DirX").getAsNumber() * v); M.getChild("VelocidadY").setNumber(R.getChild("DirY").getAsNumber() * v);
      }
    };
  }
  if (player) game.lsMovimiento.velocidad(player);
})(runtimeScene);
