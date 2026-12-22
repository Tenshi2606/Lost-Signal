// Enemigos equipados (Sis_Enemigos, fases 103 y 108, ADR-040/041): los que tienen algo en DatosGame.Enemigos.<X>.Equipo llevan los mismos objetos que el jugador, con los mismos numeros.
//   Equipo {<Hueco de Jugador.Equipo>: ItemId}: Arma1 y Arma2; piezas y complementos dan integridad, proteccion y velocidad (lsRobot). La variable de instancia Arma (ItemId) cambia el Arma1 de uno concreto.
//   Combate.Arma {Rafaga (disparos seguidos), Cadencia (x la del arma), Recarga (x la del arma), Dispersion (grados de error), VelocidadBala (x), Giro (suavidad al apuntar)}. Combate.Dano MULTIPLICA el dano del arma.
//   Combate.Cadencia = pausa entre rafagas. No gasta municion: el cargador solo marca cuando recarga. Con Arma2, al vaciar una saca la otra y la guardada se recarga sola.
// lsEnemigos.preparar lo viste (e.lsEquipo). Dispara cuando la IA lo decide (IA.Ataca = 1). e.lsArmado.recarga = el arma en la mano se esta recargando (la IA aprovecha para cubrirse).
// Encima solo lleva la barra de integridad y chaleco (Config.BarraEnemigo y los colores de Config.HUDVida): sin nombre ni textos.
(function (runtimeScene) {
  const scene = runtimeScene, game = scene.getGame(), W = game.lsArmas, L = game.lsInv, R = game.lsRobot, I = game.lsIA, S0 = game.lsSonido;
  const player = scene.getObjects("Player")[0], est = scene.getVariables().get("EstadosGame"), dt = scene.getTimeManager().getElapsedTime() / 1000;
  if (!W || !L || !R || !I || !player || dt <= 0 || est.getChild("Pausa").getAsNumber() === 1) return;
  const RAD = Math.PI / 180, D = I.defs(scene), px = player.getCenterXInScene(), py = player.getCenterYInScene(), vivo = est.getChild("Muerte").getAsNumber() === 0;
  const G = scene.lsArmados || (scene.lsArmados = { lista: [], cfg: null, dib: null }), suena = function (n, x, y) { if (S0) S0.tocar(scene, n, x, y); };
  if (!G.cfg) {
    const g = game.getVariables().get("DatosGame").getChild("Config"); G.cfg = Object.assign(g.getChild("HUDVida").toJSObject(), g.getChild("BarraEnemigo").toJSObject());
    G.dib = scene.createObject("UI_Inv_Dibujo"); G.dib.setLayer(""); G.dib.setZOrder(55);
  }
  // Altas: cada enemigo equipado y vivo
  D.nombres.forEach(function (n) {
    if (!D.Enemigos[n].Equipo) return;
    scene.getObjects(n).forEach(function (e) {
      if (e.lsArmado || !e.lsEquipo || e.getVariables().get("Estado").getChild("Muriendo").getAsNumber() === 1) return;
      const def = D.Enemigos[n], mods = R.modulosDe(e.lsEquipo).arma, a = Object.assign({ Rafaga: 1, Cadencia: 1, Recarga: 1, Dispersion: 0, VelocidadBala: 1, Giro: 10 }, def.Combate.Arma);
      const armas = ["Arma1", "Arma2"].filter(function (h) { return e.lsEquipo[h]; }).map(function (h) { return { inst: e.lsEquipo[h], id: L.armaId(e.lsEquipo[h]), st: L.statsArma(e.lsEquipo[h], mods), rec: 0 }; });
      G.lista.push(e.lsArmado = { e: e, n: n, def: def, a: a, armas: armas, i: 0, arma: armas.length ? W.crear(scene, e) : null, cd: 0, raf: a.Rafaga, recarga: false });
    });
  });
  G.dib.clear();
  G.lista = G.lista.filter(function (M) {
    const e = M.e, v = e.getVariables(), Es = v.get("Estado");
    if (e.lsArmado !== M || scene.getObjects(M.n).indexOf(e) < 0 || Es.getChild("Muriendo").getAsNumber() === 1) { // murio, lo borraron o el motor lo reciclo
      if (M.arma) M.arma.deleteFromScene(); if (e.lsArmado === M) e.lsArmado = null; return false;
    }
    const ia = v.get("IA"), S = v.get("Stats"), x = e.getPointX("Center"), y = e.getPointY("Center"), pf = e.getBehavior("Pathfinding"), estado = ia.getChild("Estado").getAsString();
    if (M.arma) {
      const saca = function (i) { M.i = i; M.raf = M.a.Rafaga; M.cd = 0.5; suena("CambioArma", x, y); };
      M.armas.forEach(function (w, i) { if (w.rec > 0 && (w.rec -= dt) <= 0) { w.inst.Estado.Cargador = w.st.CapacidadCargador; if (i === M.i) suena("RecargaFin", x, y); } });
      if (M.i && M.armas[0].rec <= 0 && M.raf === M.a.Rafaga) saca(0); // la principal ya esta lista
      let w = M.armas[M.i];
      const ve = vivo && ia.getChild("SinVer").getAsNumber() === 0 && (estado === "persigue" || estado === "alerta"), ang = ve ? Math.atan2(py - y, px - x) / RAD : ia.getChild("Mirada").getAsNumber();
      const falta = W.sostener(scene, M.arma, { id: w.id, x: x, y: y, angulo: ang, izquierda: Math.cos(ang * RAD) < 0, quieto: !pf || pf.getSpeed() <= 1, giro: M.a.Giro, fase: e.id });
      M.cd = Math.max(0, M.cd - dt);
      if (w.rec <= 0 && M.cd <= 0 && vivo && M.def.Combate.Tipo === "arma" && ia.getChild("Ataca").getAsNumber() === 1 && Es.getChild("Inicializado").getAsNumber() === 1 && Es.getChild("SpawnAnimacion").getAsNumber() === 0 && falta <= D.IA.ErrorDisparo) {
        W.disparar(scene, M.arma, w.st, { id: w.id, dano: w.st.Dano * S.getChild("DanoActual").getAsNumber(), penetracion: 0, error: M.a.Dispersion, velocidad: M.a.VelocidadBala, enemigo: M.n, desde: [x, y] });
        const cad = w.st.Cadencia * M.a.Cadencia;
        w.inst.Estado.Cargador--; M.raf--; M.cd = cad;
        if (M.raf <= 0) { M.raf = M.a.Rafaga; M.cd = Math.max(cad, S.getChild("CadenciaAtaque").getAsNumber()); }
        if (w.inst.Estado.Cargador <= 0) {
          w.rec = w.st.TiempoRecarga * M.a.Recarga; M.raf = M.a.Rafaga;
          const otra = M.armas.findIndex(function (q) { return q.rec <= 0 && q.st.DistanciaMax >= Math.hypot(px - x, py - y); });
          if (otra >= 0) { saca(otra); w = M.armas[otra]; } else suena("Recarga", x, y);
        }
      }
      M.recarga = w.rec > 0;
    }
    // Barra: solo si esta alerta o herido
    const vida = S.getChild("VidaActual").getAsNumber(), max = S.getChild("VidaMaxima").getAsNumber();
    if (estado !== "guardia" || vida < max) {
      const A = R.armaduraDe(e.lsEquipo);
      R.barra(G.dib, x - G.cfg.Ancho / 2, e.getDrawableY() - G.cfg.Sube, { Actual: vida, Maxima: max, Base: max, Armadura: A ? A.dur / A.max : 0 }, G.cfg, 1, false);
    }
    return true;
  });
})(runtimeScene);
