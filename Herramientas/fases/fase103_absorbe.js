// Equipo de los enemigos (fase 103): sus piezas y su chaleco absorben dano con la misma cuenta que las del jugador (lsRobot.absorber), antes de aplicarlo.
(function (runtimeScene) {
  const R = runtimeScene.getGame().lsRobot, G = runtimeScene.lsArmados; if (!R || !G) return;
  G.lista.forEach(function (M) {
    const P = M.e.getVariables().get("Dano").getChild("Pendiente"), n = P.getAsNumber(); if (!(n > 0) || M.e.lsArmado !== M) return;
    const A = R.armaduraDe(M.e.lsEquipo), r = R.absorber(R.modulosDe(M.e.lsEquipo), A, n);
    if (A && r.desgaste > 0) M.e.lsEquipo[A.hueco].Estado.Durabilidad = Math.max(0, A.dur - r.desgaste);
    P.setNumber(Math.max(1, Math.round(r.llega)));
  });
})(runtimeScene);
