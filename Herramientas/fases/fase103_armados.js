// Enemigos equipados (Sis_Enemigos, fase 103, ADR-040): los que tienen DatosGame.Enemigos.<X>.Equipo llevan los mismos objetos que el jugador, con los mismos numeros.
//   Equipo {<Hueco de Jugador.Equipo>: ItemId}: Arma1 = su arma; piezas y complementos dan integridad, proteccion y velocidad (lsRobot). La variable de instancia Arma (ItemId) cambia el arma de uno concreto.
//   Arma {Rafaga (disparos seguidos), Punteria (grados de error), Velocidad (x la de la bala), Giro (suavidad al apuntar), Soltar (0-1: que al morir cada cosa puesta quede en su cuerpo)}.
//   Con Basico.TipoAtaque = "arma" dispara cuando la IA lo decide (IA.Ataca = 1). Basico.Dano MULTIPLICA el dano del arma; CadenciaAtaque = pausa entre rafagas; el cargador y la recarga son los del arma.
// lsEnemigos.preparar lo viste (e.lsEquipo). Aqui: arma en la mano (lsArmas), disparo, recarga y su barra (nombre, integridad y chaleco: Config.BarraEnemigo y los colores de Config.HUDVida).
(function (runtimeScene) {
  const scene = runtimeScene, game = scene.getGame(), W = game.lsArmas, L = game.lsInv, R = game.lsRobot, I = game.lsIA;
  const player = scene.getObjects("Player")[0], est = scene.getVariables().get("EstadosGame"), dt = scene.getTimeManager().getElapsedTime() / 1000;
  if (!W || !L || !R || !I || !player || dt <= 0 || est.getChild("Pausa").getAsNumber() === 1) return;
  const RAD = Math.PI / 180, D = I.defs(scene), px = player.getCenterXInScene(), py = player.getCenterYInScene(), vivo = est.getChild("Muerte").getAsNumber() === 0;
  const G = scene.lsArmados || (scene.lsArmados = { lista: [], cfg: null, dib: null });
  if (!G.cfg) {
    const g = game.getVariables().get("DatosGame"); G.cfg = Object.assign(g.getChild("Config").getChild("HUDVida").toJSObject(), g.getChild("Config").getChild("BarraEnemigo").toJSObject());
    G.recarga = g.getChild("Textos").getChild("HUD").getChild("Recargando").getAsString(); G.dib = scene.createObject("UI_Inv_Dibujo"); G.dib.setLayer(""); G.dib.setZOrder(55);
  }
  // Altas: cada enemigo equipado y vivo
  D.nombres.forEach(function (n) {
    if (!D.Enemigos[n].Equipo) return;
    scene.getObjects(n).forEach(function (e) {
      if (e.lsArmado || !e.lsEquipo || e.getVariables().get("Estado").getChild("Muriendo").getAsNumber() === 1) return;
      const def = D.Enemigos[n], inst = e.lsEquipo.Arma1, id = inst ? L.armaId(inst) : "", txt = scene.createObject("UI_Inv_Texto");
      txt.setLayer(""); txt.setZOrder(56); txt.setCharacterSize(G.cfg.Letra); txt.setColor(G.cfg.ColorTexto);
      const M = e.lsArmado = { e: e, n: n, def: def, a: Object.assign({ Rafaga: 1, Punteria: 0, Velocidad: 1, Giro: 10 }, def.Arma), id: id, inst: inst, arma: id ? W.crear(scene, e) : null, txt: txt,
        st: id ? L.statsArma(inst, R.modulosDe(e.lsEquipo).arma) : null, cd: 0, raf: 0, rec: 0, nombre: def.Basico.Nombre + (id ? " - " + L.nombre(inst.ItemId) : "") };
      M.raf = M.a.Rafaga; G.lista.push(M);
    });
  });
  G.dib.clear();
  G.lista = G.lista.filter(function (M) {
    const e = M.e, v = e.getVariables(), Es = v.get("Estado");
    if (e.lsArmado !== M || scene.getObjects(M.n).indexOf(e) < 0 || Es.getChild("Muriendo").getAsNumber() === 1) { // murio, lo borraron o el motor lo reciclo
      if (M.arma) M.arma.deleteFromScene(); M.txt.deleteFromScene(); if (e.lsArmado === M) e.lsArmado = null; return false;
    }
    const ia = v.get("IA"), S = v.get("Stats"), x = e.getPointX("Center"), y = e.getPointY("Center"), pf = e.getBehavior("Pathfinding"), estado = ia.getChild("Estado").getAsString();
    if (M.arma) {
      const ve = vivo && ia.getChild("SinVer").getAsNumber() === 0 && (estado === "persigue" || estado === "alerta"), ang = ve ? Math.atan2(py - y, px - x) / RAD : ia.getChild("Mirada").getAsNumber();
      const falta = W.sostener(scene, M.arma, { id: M.id, x: x, y: y, angulo: ang, izquierda: Math.cos(ang * RAD) < 0, quieto: !pf || pf.getSpeed() <= 1, giro: M.a.Giro, fase: e.id });
      M.cd = Math.max(0, M.cd - dt);
      const c = M.inst.Estado;
      if (M.rec > 0) { M.rec -= dt; if (M.rec <= 0) c.Cargador = M.st.CapacidadCargador; }
      else if (M.def.Basico.TipoAtaque === "arma" && vivo && ia.getChild("Ataca").getAsNumber() === 1 && Es.getChild("Inicializado").getAsNumber() === 1 && Es.getChild("SpawnAnimacion").getAsNumber() === 0 && M.cd <= 0 && falta <= G.cfg.ErrorDisparo) {
        W.disparar(scene, M.arma, M.st, { id: M.id, dano: M.st.Dano * S.getChild("DanoActual").getAsNumber(), penetracion: 0, error: M.a.Punteria, velocidad: M.a.Velocidad, enemigo: M.n, volumen: Math.max(0, 1 - Math.hypot(px - x, py - y) / G.cfg.OirDisparo) });
        c.Cargador--; M.raf--; M.cd = M.st.Cadencia;
        if (M.raf <= 0) { M.raf = M.a.Rafaga; M.cd = Math.max(M.st.Cadencia, S.getChild("CadenciaAtaque").getAsNumber()); }
        if (c.Cargador <= 0) { M.rec = M.st.TiempoRecarga; M.raf = M.a.Rafaga; }
      }
    }
    // Barra: solo si esta alerta o herido
    const vida = S.getChild("VidaActual").getAsNumber(), max = S.getChild("VidaMaxima").getAsNumber(), se = estado !== "guardia" || vida < max;
    M.txt.hide(!se);
    if (se) {
      const A = R.armaduraDe(e.lsEquipo), bx = x - G.cfg.Ancho / 2, by = e.getDrawableY() - G.cfg.Sube, t = M.rec > 0 ? G.recarga + M.rec.toFixed(1) : M.nombre;
      R.barra(G.dib, bx, by, { Actual: vida, Maxima: max, Base: max, Armadura: A ? A.dur / A.max : 0 }, G.cfg, 1, false);
      if (t !== M.t) { M.t = t; M.txt.setText(t); }
      M.txt.setPosition(x - M.txt.getWidth() / 2, by - M.txt.getHeight() - 1);
    }
    return true;
  });
})(runtimeScene);
