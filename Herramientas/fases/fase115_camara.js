// Camara (Sis_Camara, fase 115, ADR-049): libreria game.lsCamara, unica duena de la camara del mundo. Nadie mas llama a setCamera* ni usa acciones de camara (el temblor, CameraShake, se suma aparte).
//   DatosGame.Config.Camara {Objetivo (objeto al que sigue), Zoom, Suavizado (mas = mas pegada; 0 = pegada del todo), Adelanto (0-1 hacia donde apuntas), AdelantoMax px, Limites 1 = no ensena fuera del mapa (objeto Suelos),
//     Capas.<Capa> {Sigue 0-1, Zoom 0-1} (cuanto acompana esa capa a la camara: 1 = igual que el mundo, 0.5 = fondo lejano, 0 = quieta), Escenas.<Escena> {lo que cambie en esa escena}, Focos.<Id> (ver foco)}
//   foco(scene, id, datos)  la camara deja al jugador y mira otra cosa; datos = null la devuelve. Manda el ultimo que se pidio. Llamarlo cada fotograma con el mismo `datos` no hace nada.
//     datos {ZoomX (x el zoom normal) o Zoom, Objeto e Id (el que tenga esa variable Id), o X e Y, Duracion s (lo que tarda en ir y en volver; 0 = corte)}. Sin Objeto ni X/Y sigue al jugador.
//   dt(scene)               segundos reales del fotograma, tambien con el tiempo de la escena parado.
//   paso(scene)             una vez por fotograma, al final de Sis_Camara.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsCamara && game.lsCamara.version === 1) return;
  const instancia = function (scene, nombre, id) { return scene.getObjects(nombre).find(function (o) { return !id || o.getVariables().get("Id").getAsString() === id; }); };
  game.lsCamara = {
    version: 1,
    instancia: instancia,
    estado: function (scene) {
      if (scene.lsCam) return scene.lsCam;
      const c = game.getVariables().get("DatosGame").getChild("Config").getChild("Camara").toJSObject();
      return (scene.lsCam = { cfg: Object.assign({}, c, (c.Escenas || {})[scene.getName()]), focos: [], datos: null, listo: false, mezcla: null, x: 0, y: 0, z: 1 });
    },
    foco: function (scene, id, datos) {
      const S = this.estado(scene), i = S.focos.findIndex(function (f) { return f.id === id; });
      if (i >= 0) { if (S.focos[i].datos === datos) return; S.focos.splice(i, 1); }
      if (datos) S.focos.push({ id: id, datos: datos });
    },
    dt: function (scene) { const tm = scene.getTimeManager(), k = tm.getTimeScale(); return k > 0 ? tm.getElapsedTime() / 1000 / k : 1 / 60; },
    // Donde deberia estar ahora mismo: {x, y, z}
    destino: function (scene, S, pl) {
      const c = S.cfg, d = S.datos || {}, z = d.Zoom || c.Zoom * (d.ZoomX || 1), W = game.getGameResolutionWidth() / z, H = game.getGameResolutionHeight() / z;
      const o = d.Objeto ? instancia(scene, d.Objeto, d.Id) || pl : pl;
      let x = d.X !== undefined ? d.X : o.getCenterXInScene(), y = d.Y !== undefined ? d.Y : o.getCenterYInScene();
      const est = scene.getVariables().get("EstadosGame");
      if (!S.datos && c.Adelanto > 0 && est.getChild("Pausa").getAsNumber() === 0 && est.getChild("UIAbierta").getAsNumber() === 0) {
        const I = game.getVariables().get("Input"), ax = (I.getChild("ApuntarX").getAsNumber() - S.x) * c.Adelanto, ay = (I.getChild("ApuntarY").getAsNumber() - S.y) * c.Adelanto; // desde la camara, no desde el jugador: si no, se realimenta
        const k = Math.min(1, c.AdelantoMax / (Math.hypot(ax, ay) || 1)); x += ax * k; y += ay * k;
      }
      const s = c.Limites ? scene.getObjects("Suelos")[0] : null;
      if (s) { // un eje en el que el mapa no llena la pantalla (o que aun esta cargando) no se limita
        if (s.getWidth() >= W) x = Math.min(Math.max(x, s.getX() + W / 2), s.getX() + s.getWidth() - W / 2);
        if (s.getHeight() >= H) y = Math.min(Math.max(y, s.getY() + H / 2), s.getY() + s.getHeight() - H / 2);
      }
      return { x: x, y: y, z: z };
    },
    paso: function (scene) {
      const S = this.estado(scene), c = S.cfg, pl = scene.getObjects(c.Objetivo)[0]; if (!pl) return;
      const dt = this.dt(scene), f = S.focos[S.focos.length - 1], datos = f ? f.datos : null, px = pl.getCenterXInScene(), py = pl.getCenterYInScene();
      const dura = datos !== S.datos ? (datos || S.datos).Duracion || 0 : -1; S.datos = datos; // -1 = el foco no ha cambiado
      const corte = !S.listo || dura === 0 || Math.hypot(px - S.px, py - S.py) > 200; // tambien si el jugador ha sido colocado en otro sitio
      S.listo = true; S.px = px; S.py = py;
      const d = this.destino(scene, S, pl);
      if (corte) { S.mezcla = null; S.x = d.x; S.y = d.y; S.z = d.z; }
      else {
        if (dura > 0) S.mezcla = { t: 0, d: dura, x: S.x - d.x, y: S.y - d.y, z: S.z - d.z };
        const m = S.mezcla;
        if (m) { // lo que falta para llegar se va reduciendo: vale tambien si el destino se mueve
          m.t += dt; const k = Math.min(1, m.t / m.d), r = 1 - k * k * (3 - 2 * k);
          S.x = d.x + m.x * r; S.y = d.y + m.y * r; S.z = d.z + m.z * r; if (k >= 1) S.mezcla = null;
        } else { const k = c.Suavizado > 0 ? 1 - Math.exp(-c.Suavizado * dt) : 1; S.x += (d.x - S.x) * k; S.y += (d.y - S.y) * k; S.z = d.z; }
      }
      const lay = scene.getLayer(""); lay.setCameraZoom(S.z); lay.setCameraX(S.x); lay.setCameraY(S.y);
      const W = game.getGameResolutionWidth() / 2, H = game.getGameResolutionHeight() / 2;
      Object.keys(c.Capas || {}).forEach(function (n) {
        if (!scene.hasLayer(n)) return;
        const q = c.Capas[n], l = scene.getLayer(n); l.setCameraZoom(1 + (S.z - 1) * q.Zoom); l.setCameraX(W + (S.x - W) * q.Sigue); l.setCameraY(H + (S.y - H) * q.Sigue);
      });
    }
  };
})(runtimeScene);
