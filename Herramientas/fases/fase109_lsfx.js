// Efectos visuales (Sis_Objetos, fase 109, ADR-043): libreria game.lsFx, unica puerta para crear particulas y sprites de efecto. Vale para jugador, enemigos, robots, jefes, armas, explosiones y ambiente.
//   DatosGame.VFX.<Id> {Objeto ("" = solo sonido y temblor), Animacion, Escala, Color y ColorFin ("r;g;b", "" = los del objeto), Cantidad (particulas; 0 = las del objeto), Flujo (rastros: por segundo),
//     Baja (rastros: px bajo el centro), Duracion s (0 = lo que dure su animacion), Z, Sonido (DatosGame.Sonidos), Temblor s}
//   Quien usa cual: Config.VFX {Max (vivos a la vez), Distancia px (mas lejos del jugador no se dibuja), Disparo, Muro, Jugador {Pasos, Impacto, Muerte}, Enemigo {Pasos, Impacto, Muerte}};
//     un tipo cambia lo suyo en Enemigos.<X>.VFX, un jefe en Jefes.<Id>.VFX ("" = sin ese efecto) y una explosion en Explosiones.<Id>.VFX.
//   crear(scene, id, x, y, angulo)  un efecto suelto centrado ahi; suena y tiembla. Devuelve el objeto o null.
//   rastro(scene, o, id, k)         polvo que deja `o` mientras se llame cada fotograma (k = x Flujo). Sale por detras de su marcha; al dejar de llamar se apaga solo.
//   de(scene, enemigo, jefe)        {Pasos, Impacto, Muerte} de ese tipo ("" = jugador).
//   paso(scene)                     una vez por fotograma (aqui abajo): caducidad, rastros sin dueno y Mapas.<Id>.Ambiente [{VFX, X, Y, Cada s}].
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsFx || game.lsFx.version !== 1) {
    const D = function () { return game.getVariables().get("DatosGame"); };
    const estado = function (scene) { // por escena: al cambiar de mapa el motor borra los objetos
      return scene.lsVfx || (scene.lsVfx = { cfg: D().getChild("Config").getChild("VFX").toJSObject(), defs: D().getChild("VFX").toJSObject(), quien: {}, vivos: [], rastros: [], ambiente: null });
    };
    const cerca = function (scene, G, x, y) { const pl = scene.getObjects("Player")[0]; return !pl || Math.hypot(pl.getCenterXInScene() - x, pl.getCenterYInScene() - y) <= G.cfg.Distancia; };
    const viste = function (o, d) { // emisor de particulas o sprite
      o.setZOrder(d.Z);
      if (o.setFlow) { if (d.Color) o.setParticleColor1(d.Color); if (d.ColorFin) o.setParticleColor2(d.ColorFin); if (d.Cantidad > 0) { o.setMaxParticlesCount(d.Cantidad); o.setTank(d.Cantidad); } }
      else { if (d.Animacion) o.setAnimationName(d.Animacion); if (d.Color) o.setColor(d.Color); o.setScale(d.Escala || 1); }
    };
    const F = game.lsFx = {
      version: 1,
      de: function (scene, enemigo, jefe) {
        const G = estado(scene), k = enemigo + "|" + (jefe || ""); if (G.quien[k]) return G.quien[k];
        const suyo = function (rama, id) { const R = D().getChild(rama); return id && R.hasChild(id) && R.getChild(id).hasChild("VFX") ? R.getChild(id).getChild("VFX").toJSObject() : {}; };
        return (G.quien[k] = Object.assign({}, enemigo ? G.cfg.Enemigo : G.cfg.Jugador, suyo("Enemigos", enemigo), suyo("Jefes", jefe)));
      },
      crear: function (scene, id, x, y, angulo) {
        if (!id) return null;
        const G = estado(scene), d = G.defs[id]; if (!d) { console.warn("[VFX] sin DatosGame.VFX." + id); return null; }
        if (d.Sonido && game.lsSonido) game.lsSonido.tocar(scene, d.Sonido, x, y);
        if (!cerca(scene, G, x, y)) return null;
        const pl = d.Temblor > 0 && scene.getObjects("Player")[0];
        if (pl) { const T = pl.getVariables().get("Armas").getChild("Temblor"); T.setNumber(Math.max(T.getAsNumber(), d.Temblor)); } // lo hace el evento de temblor (Sis_Armas)
        const o = d.Objeto && G.vivos.length < G.cfg.Max ? scene.createObject(d.Objeto) : null; if (!o) return null;
        viste(o, d); o.setAngle(angulo || 0); o.setPosition(x, y);
        if (!o.setFlow) o.setPosition(2 * x - o.getCenterXInScene(), 2 * y - o.getCenterYInScene()); // un sprite se centra en el punto
        G.vivos.push({ o: o, t: d.Duracion > 0 ? d.Duracion : Infinity });
        return o;
      },
      rastro: function (scene, o, id, k) {
        const G = estado(scene), d = G.defs[id]; if (!d) return;
        const x = o.getCenterXInScene(), y = o.getCenterYInScene(); let R = o.lsRastro;
        if (!cerca(scene, G, x, y)) return;
        if (!R || R.id !== id || G.rastros.indexOf(R) < 0) { // nuevo, o el motor reciclo el objeto
          if (G.rastros.length >= G.cfg.Max) return;
          const e = scene.createObject(d.Objeto); if (!e) return;
          viste(e, d); G.rastros.push(R = o.lsRastro = { o: e, id: id, x: x, y: y, sin: 0, t: 0 });
        } else if (!R.o.isEmitting()) R.o.startEmission();
        R.sin = R.t = 0;
        if (Math.hypot(x - R.x, y - R.y) > 0.5) R.o.setAngle(Math.atan2(R.y - y, R.x - x) * 180 / Math.PI);
        R.x = x; R.y = y; R.o.setFlow(d.Flujo * (k || 1)); R.o.setPosition(x, y + d.Baja * Math.abs(o.getScale ? o.getScale() : 1));
      },
      paso: function (scene) {
        const G = estado(scene), est = scene.getVariables().get("EstadosGame"), dt = scene.getTimeManager().getElapsedTime() / 1000;
        G.rastros = G.rastros.filter(function (R) {
          if (R.sin++ < 1) return true; // lo pidieron en el fotograma anterior
          if (R.o.isEmitting()) R.o.stopEmission();
          if ((R.t += dt) < 0.6) return true; // deja caer el polvo que ya salio
          R.o.deleteFromScene(); return false;
        });
        if (est.getChild("Pausa").getAsNumber() === 1) return;
        G.vivos = G.vivos.filter(function (v) { v.t -= dt; if (v.t > 0 && !(v.t === Infinity && v.o.hasAnimationEnded && v.o.hasAnimationEnded())) return true; v.o.deleteFromScene(); return false; });
        if (!G.ambiente) {
          const M = game.getVariables().get("Mapa");
          if (!M.hasChild("Escena") || M.getChild("Escena").getAsString() !== scene.getName()) return; // el Santuario, o el mapa aun sin cargar
          G.ambiente = ((M.hasChild("Ambiente") && M.getChild("Ambiente").toJSObject()) || []).map(function (a) { return Object.assign({ t: Math.random() * a.Cada }, a); });
        }
        G.ambiente.forEach(function (a) { a.t -= dt; if (a.t > 0) return; a.t = a.Cada * (0.5 + Math.random()); if (cerca(scene, G, a.X, a.Y)) F.crear(scene, a.VFX, a.X, a.Y); });
      }
    };
  }
  game.lsFx.paso(runtimeScene);
})(runtimeScene);
