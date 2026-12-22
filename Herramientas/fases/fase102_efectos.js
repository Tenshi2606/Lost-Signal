// Efectos de enemigos (Sis_Enemigos, fase 102): particula, sonidos y temblor por datos para cualquier enemigo.
// DatosGame.Config.EfectosEnemigo {Particula, ParticulaDura (s), SonidoImpacto, SonidoMuerte, TemblorMuerte (s)} y, por tipo,
// DatosGame.Enemigos.<Obj>.Efectos con las claves que cambian ("" o 0 = sin ese efecto). Va antes de aplicar el dano del fotograma.
(function (runtimeScene) {
  const game = runtimeScene.getGame(), D = game.getVariables().get("DatosGame"), defs = D.getChild("Enemigos");
  const base = D.getChild("Config").getChild("EfectosEnemigo").toJSObject(), cache = {};
  const fx = runtimeScene.lsFx || (runtimeScene.lsFx = []), ahora = runtimeScene.getTimeManager().getTimeFromStart() / 1000;
  while (fx.length && fx[0].fin <= ahora) fx.shift().o.deleteFromScene(); // el emisor no se borra solo
  const de = function (n) {
    if (!cache[n]) cache[n] = Object.assign({}, base, defs.getChild(n).hasChild("Efectos") ? defs.getChild(n).getChild("Efectos").toJSObject() : {});
    return cache[n];
  };
  const suena = function (s) { if (s && game.lsSonido) game.lsSonido.tocar(runtimeScene, s); };
  for (const nombre of Object.keys(defs.toJSObject() || {})) {
    for (const e of runtimeScene.getObjects(nombre)) {
      const v = e.getVariables(), muriendo = v.get("Estado").getChild("Muriendo").getAsNumber() === 1;
      if (!muriendo && v.get("Dano").getChild("Pendiente").getAsNumber() > 0) {
        const f = de(nombre); suena(f.SonidoImpacto);
        if (f.Particula) { const o = runtimeScene.createObject(f.Particula); o.setPosition(e.getX(), e.getY()); fx.push({ o: o, fin: ahora + f.ParticulaDura }); }
      } else if (muriendo && !e.lsMuerto) {
        e.lsMuerto = true; const f = de(nombre); suena(f.SonidoMuerte);
        const pl = f.TemblorMuerte > 0 && runtimeScene.getObjects("Player")[0];
        if (pl) { const T = pl.getVariables().get("Armas").getChild("Temblor"); T.setNumber(Math.max(T.getAsNumber(), f.TemblorMuerte)); } // lo mueve el evento de temblor de las armas
      }
    }
  }
})(runtimeScene);
