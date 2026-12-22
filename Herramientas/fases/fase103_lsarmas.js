// Armas en mano (Sis_Armas, fase 103, ADR-040): libreria game.lsArmas = sostener, apuntar y disparar un arma, igual para el jugador y para cualquier enemigo con arma.
//   crear(scene, dueno)            objeto Arma para un enemigo (la del jugador es la instancia puesta en el mapa: delJugador).
//   sostener(scene, arma, m)       m = {id (ArmaId = animacion), x, y, angulo, izquierda, quieto, giro, fase}. Coloca, gira, voltea, balancea en reposo y aplica el retroceso.
//                                  giro 0 = apunta al momento (jugador); > 0 = gira suave (por segundo, igual a cualquier FPS). Devuelve los grados que le faltan para apuntar.
//   disparar(scene, arma, st, o)   st = lsInv.statsArma. o = {id, dano, critico {Prob, Mult}, penetracion, error (grados), velocidad (x), enemigo (nombre del que dispara; "" = jugador), volumen (0-1)}.
//                                  Crea las balas y el fogonazo, suena y da el retroceso. Los limites de cada bala los pone el evento «Bala recien creada» (Sis_Enemigos_Balas).
//   cfg(id)                        sensacion del arma: Config.FeedbackArma + Armas.<Id>.Feedback (Sonido, Volumen, TonoMin/Max, Retroceso px, RetrocesoVuelve s, FlotaPx, FlotaRitmo, Temblor s, PausaImpacto s, ColorEnemigo).
// Despues de la libreria: el arma del jugador en este fotograma.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsArmas || game.lsArmas.version !== 1) {
    const RAD = Math.PI / 180, LADO = 32, ESCALA_BALA = 0.5, cache = {};
    const D = function () { return game.getVariables().get("DatosGame"); };
    const mano = function (arma) { return arma.lsMano || (arma.lsMano = { ang: null, retro: 0, max: 0, vuelve: 0.08 }); };
    const atras = function (arma, S) { const a = arma.getAngle() * RAD; arma.setPosition(arma.getX() - Math.cos(a) * S.retro, arma.getY() - Math.sin(a) * S.retro); };
    const A = game.lsArmas = {
      version: 1,
      // shortcut: cacheado por arma (DatosGame no cambia en juego)
      cfg: function (id) {
        if (cache[id]) return cache[id];
        const base = D().getChild("Config").getChild("FeedbackArma").toJSObject(), armas = D().getChild("Armas");
        return (cache[id] = Object.assign(base, id && armas.hasChild(id) && armas.getChild(id).hasChild("Feedback") ? armas.getChild(id).getChild("Feedback").toJSObject() : {}));
      },
      delJugador: function (scene) { return scene.getObjects("Arma").find(function (a) { return !a.lsDueno; }) || null; },
      crear: function (scene, dueno) {
        const a = scene.createObject("Arma"); if (!a) return null;
        const k = LADO * Math.abs(dueno.getScale());
        a.lsDueno = dueno; a.lsMano = null; a.setWidth(k); a.setHeight(k); a.setZOrder(dueno.getZOrder() + 1); return a;
      },
      sostener: function (scene, arma, m) {
        const S = mano(arma), tm = scene.getTimeManager(), dt = tm.getElapsedTime() / 1000, f = A.cfg(m.id);
        if (m.id && arma.getAnimationName() !== m.id) arma.setAnimationName(m.id);
        const falta = S.ang === null ? 0 : ((m.angulo - S.ang) % 360 + 540) % 360 - 180;
        S.ang = S.ang === null || !(m.giro > 0) ? m.angulo : S.ang + falta * (1 - Math.exp(-m.giro * dt));
        arma.setPosition(m.x, m.y + (m.quieto ? Math.sin(tm.getTimeFromStart() / 1000 * f.FlotaRitmo + (m.fase || 0)) * f.FlotaPx : 0));
        arma.setAngle(S.ang); arma.flipY(!!m.izquierda);
        if (S.retro > 0) { atras(arma, S); S.retro = Math.max(0, S.retro - S.max * dt / S.vuelve); }
        return Math.abs(((m.angulo - S.ang) % 360 + 540) % 360 - 180);
      },
      disparar: function (scene, arma, st, o) {
        const f = A.cfg(o.id), x = arma.getPointX("Disparo"), y = arma.getPointY("Disparo"), n = Math.max(1, st.Proyectiles || 1);
        for (let i = 0; i < n; i++) {
          const b = scene.createObject(st.ObjetoProyectil); if (!b) return false;
          const v = b.getVariables(), crit = o.critico && Math.ceil(Math.random() * 100) <= Math.round(o.critico.Prob * 100);
          b.setAnimationName(st.AnimProyectil); b.setPosition(x, y); b.setZOrder(5); b.setScale(ESCALA_BALA * (st.EscalaProyectil || 1));
          b.setAngle(arma.getAngle() + (i - Math.floor(n / 2)) * (st.Spread || 0) + (Math.random() * 2 - 1) * (o.error || 0));
          if (o.enemigo && f.ColorEnemigo) b.setColor(f.ColorEnemigo);
          v.get("DanoPropio").setNumber(o.dano * (crit ? o.critico.Mult : 1)); v.get("EfectoPropio").setString(crit ? "Critico" : "");
          v.get("ExplosionPropia").setString(st.ExplosionProyectil || ""); v.get("PenetracionB").setNumber(o.penetracion || 0); v.get("EnemigosAtravesados").setNumber(0);
          v.get("Enemigo").setString(o.enemigo || ""); v.get("VelocidadMax").setNumber(st.VelocidadProyectil * (o.velocidad || 1)); v.get("DistanciaMax").setNumber(st.DistanciaMax); v.get("Nueva").setNumber(1);
        }
        const e = scene.createObject("Effect_Arma"); if (e) { e.setPosition(x, y); e.setAngle(arma.getAngle()); e.setScale(ESCALA_BALA); }
        const vol = o.volumen === undefined ? 1 : o.volumen;
        if (f.Sonido && vol > 0) gdjs.evtTools.sound.playSound(scene, f.Sonido, false, game.getVariables().get("ConfigGame").getChild("Audio").getChild("VolumenSFX").getAsNumber() * f.Volumen * vol, f.TonoMin + Math.random() * Math.max(0, f.TonoMax - f.TonoMin));
        const S = mano(arma); S.retro = S.max = f.Retroceso || 0; S.vuelve = f.RetrocesoVuelve; atras(arma, S);
        return true;
      },
      // ---------- Jugador ----------
      // El arma sigue al jugador y al cursor (Input.Apuntar*). Muerto: se desvanece. Tambien la pausa de impacto (Player.Armas.Impacto = 1, lo marca Sis_Enemigos).
      jugador: function (scene) {
        const pl = scene.getObjects("Player")[0], arma = A.delJugador(scene); if (!pl || !arma) return;
        const pv = pl.getVariables(), est = scene.getVariables().get("EstadosGame"), I = game.getVariables().get("Input"), tm = scene.getTimeManager(), id = pv.get("Armas").getChild("Slots").getChild("NombreActual").getAsString();
        const P = scene.lsPausaImpacto || (scene.lsPausaImpacto = { hasta: 0 }), ahora = performance.now(), imp = pv.get("Armas").getChild("Impacto"); // reloj real: el del juego esta casi parado
        if (imp.getAsNumber() === 1) { imp.setNumber(0); const p = A.cfg(id).PausaImpacto; if (p > 0 && tm.getTimeScale() === 1 && !scene.lsTransicion) { tm.setTimeScale(0.05); P.hasta = ahora + p * 1000; } }
        if (P.hasta && ahora >= P.hasta) { if (tm.getTimeScale() === 0.05) tm.setTimeScale(1); P.hasta = 0; }
        arma.hide(!id);
        if (est.getChild("Pausa").getAsNumber() !== 0) return;
        if (est.getChild("Muerte").getAsNumber() !== 0) { arma.setOpacity(Math.max(0, arma.getOpacity() - 255 * tm.getElapsedTime() / 500)); return; }
        const x = pl.getPointX("Center"), y = pl.getPointY("Center"), ax = I.getChild("ApuntarX").getAsNumber(), ay = I.getChild("ApuntarY").getAsNumber();
        A.sostener(scene, arma, { id: id, x: x, y: y, angulo: Math.atan2(ay - y, ax - x) / RAD, izquierda: ax < pl.getCenterXInScene(), quieto: pv.get("Movimiento").getChild("EstaMoviendose").getAsNumber() === 0, giro: 0 });
      },
      // Un disparo del jugador con el arma actual (lo piden los eventos Auto y Semiauto)
      disparoJugador: function (scene) {
        const pl = scene.getObjects("Player")[0], arma = A.delJugador(scene); if (!pl || !arma) return;
        const pv = pl.getVariables(), g = game.getVariables(), st = g.get("Expedicion").getChild("ArmaActual").getChild("Stats").toJSObject(), S = pv.get("Stats"), id = pv.get("Armas").getChild("Slots").getChild("NombreActual").getAsString();
        A.disparar(scene, arma, st, { id: id, dano: st.Dano, critico: { Prob: S.getChild("ProbabilidadCritico").getAsNumber(), Mult: S.getChild("DanoCritico").getAsNumber() }, penetracion: (st.Penetracion || 0) + S.getChild("PenetracionExtra").getAsNumber(), enemigo: "" });
        if (A.cfg(id).Temblor > 0) pv.get("Armas").getChild("Temblor").setNumber(A.cfg(id).Temblor);
        g.get("Mapa").getChild("Combate").getChild("Ruido").setNumber(1);
      }
    };
  }
  game.lsArmas.jugador(runtimeScene);
})(runtimeScene);
