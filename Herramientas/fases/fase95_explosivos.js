// Explosivos (Sis_Armas, fase 95): game.lsExplosivos. Granadas y cualquier explosion, por datos:
//   DatosGame.Explosiones.<Id> {Efecto (que hace: "Dano"; humo, cegadora, incendiaria = otra entrada en EFECTOS), Radio px, Dano (centro), DanoMin (borde; caida lineal),
//     TipoDano (color del numero), Muros 1/0 (un muro tapa), Jugador (x dano al jugador; 0 = no le dana), Temblor s, Sonido (DatosGame.Sonidos), Visual {Objeto, Animacion, Escala, Duracion s}}
//   Items.<Id> Tipo "arrojadizo" {Explosion (Id de arriba), Lanzar {Alcance px, Velocidad px/s, Mecha s, Objeto, Animacion, Giro grados/s}}: se lanza con E desde el uso rapido (supervivencia.js).
// Ciclo: lanzar() crea el objeto y lo apunta en runtimeScene.lsArrojados -> paso() lo mueve hasta el punto o un muro (Colisiones) -> a los Mecha s explotar() lo borra,
//   crea el visual (runtimeScene.lsExplosiones, se borra a los Visual.Duracion s), suena, tiembla y aplica su Efecto. Nada se guarda: al cambiar de escena desaparece.
// El dano a enemigos entra solo por lsEnemigos.danar (ADR-028); al jugador por Player.Dano.Pendiente (supervivencia.js: armadura, gracia y aviso).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsExplosivos || game.lsExplosivos.version !== 1) {
    const g = function () { return game.getVariables(); };
    const DG = function () { return g().get("DatosGame"); };
    game.lsExplosivos = {
      version: 1,
      def: function (id) { const X = DG().getChild("Explosiones"); return id && X.hasChild(id) ? X.getChild(id).toJSObject() : null; },
      // Linea libre de muros (tilemap Colisiones), la misma prueba que la vista de los enemigos
      libre: function (scene, x0, y0, x1, y1) { const E = game.lsEnemigos; return !E || !E.despejado || E.despejado(scene, x0, y0, x1, y1, 8); },
      // Lo que hace cada Efecto. Devuelve cuantos objetivos alcanzo.
      EFECTOS: {
        Dano: function (scene, x, y, d) {
          const X = game.lsExplosivos, E = game.lsEnemigos, R = d.Radio, n = function (dist) { return Math.round(d.Dano - (d.Dano - (d.DanoMin || 0)) * dist / R); };
          let tocados = 0;
          (E ? E.nombres() : []).forEach(function (nom) {
            scene.getObjects(nom).slice().forEach(function (e) {
              const es = e.getVariables().get("Estado");
              if (es.getChild("Inicializado").getAsNumber() !== 1 || es.getChild("Muriendo").getAsNumber() === 1) return;
              const ex = e.getCenterXInScene(), ey = e.getCenterYInScene(), dist = Math.hypot(ex - x, ey - y);
              if (dist > R || (d.Muros !== 0 && !X.libre(scene, x, y, ex, ey))) return;
              if (E.danar(e, n(dist), d.TipoDano || "Normal")) tocados++;
            });
          });
          const pl = scene.getObjects("Player")[0];
          if (d.Jugador > 0 && pl) {
            const px = pl.getCenterXInScene(), py = pl.getCenterYInScene(), dist = Math.hypot(px - x, py - y);
            if (dist <= R && (d.Muros === 0 || X.libre(scene, x, y, px, py))) {
              const D = pl.getVariables().get("Dano"); D.getChild("Pendiente").add(n(dist) * d.Jugador); D.getChild("Fuente").setString("Explosion"); tocados++;
            }
          }
          return tocados;
        }
      },
      explotar: function (scene, x, y, id) {
        const d = this.def(id); if (!d) { console.warn("[Explosivos] sin DatosGame.Explosiones." + id); return 0; }
        const v = d.Visual || {};
        const vivas = scene.lsExplosiones || (scene.lsExplosiones = []);
        const o = v.Objeto && vivas.length < 16 ? scene.createObject(v.Objeto) : null; // tope de visuales vivos (como Astraflare); el dano se aplica igual
        if (o) {
          if (v.Animacion) o.setAnimationName(v.Animacion);
          if (v.Escala) o.setScale(v.Escala);
          o.setZOrder(6); o.setPosition(x - o.getWidth() / 2, y - o.getHeight() / 2);
          vivas.push({ o: o, t: v.Duracion || 0.5 });
        }
        const ahora = scene.getTimeManager().getTimeFromStart();
        if (d.Sonido && game.lsSonido && !(ahora - (scene.lsUltimaExplosion || -1e9) < 80)) { scene.lsUltimaExplosion = ahora; game.lsSonido.tocar(scene, d.Sonido); } // varias a la vez = un sonido
        const pl = scene.getObjects("Player")[0];
        if (pl && d.Temblor > 0) { const T = pl.getVariables().get("Armas").getChild("Temblor"); T.setNumber(Math.max(T.getAsNumber(), d.Temblor)); } // lo hace el evento de temblor de las armas
        const f = this.EFECTOS[d.Efecto || "Dano"];
        if (!f) { console.warn("[Explosivos] Efecto sin programar: " + d.Efecto); return 0; }
        return f(scene, x, y, d);
      },
      // Lanza un arrojadizo (Items.<itemId>) desde (x0, y0) hacia (tx, ty), sin pasar de Lanzar.Alcance. Devuelve el objeto o null.
      lanzar: function (scene, itemId, x0, y0, tx, ty) {
        const it = game.lsInv ? game.lsInv.def(itemId) : null, L = it && it.Lanzar;
        if (!L || !this.def(it.Explosion)) { console.warn("[Explosivos] " + itemId + " no se puede lanzar (Lanzar/Explosion)"); return null; }
        const o = scene.createObject(L.Objeto || "Arrojadizo"); if (!o) return null;
        if (L.Animacion) o.setAnimationName(L.Animacion);
        o.setZOrder(5); o.setPosition(x0 - o.getWidth() / 2, y0 - o.getHeight() / 2);
        const dx = tx - x0, dy = ty - y0, dist = Math.min(L.Alcance, Math.hypot(dx, dy)), k = Math.hypot(dx, dy) || 1;
        (scene.lsArrojados || (scene.lsArrojados = [])).push({ o: o, id: it.Explosion, vx: dx / k * L.Velocidad, vy: dy / k * L.Velocidad, resto: dist, mecha: L.Mecha, giro: L.Giro || 0 });
        return o;
      },
      // Cada fotograma (Sis_Armas): vuelo, mecha y limpieza. Pausa = todo quieto.
      paso: function (scene) {
        if (scene.getVariables().get("EstadosGame").getChild("Pausa").getAsNumber() === 1) return;
        const dt = scene.getTimeManager().getElapsedTime() / 1000, self = this, muros = scene.getObjects("Colisiones");
        const enMuro = function (x, y) { for (let k = 0; k < muros.length; k++) if (muros[k].isCollidingWithPoint(x, y)) return true; return false; };
        scene.lsArrojados = (scene.lsArrojados || []).filter(function (a) {
          if (a.resto > 0) {
            const l = Math.hypot(a.vx, a.vy) * dt, s = Math.min(l, a.resto), k = s / (l || 1);
            const nx = a.o.getCenterXInScene() + a.vx * dt * k, ny = a.o.getCenterYInScene() + a.vy * dt * k;
            if (enMuro(nx, ny)) a.resto = 0; // choca y se queda donde estaba
            else { a.o.setX(a.o.getX() + a.vx * dt * k); a.o.setY(a.o.getY() + a.vy * dt * k); a.resto -= s; if (a.giro) a.o.setAngle(a.o.getAngle() + a.giro * dt); }
          }
          a.mecha -= dt;
          if (a.mecha > 0) return true;
          const x = a.o.getCenterXInScene(), y = a.o.getCenterYInScene();
          a.o.deleteFromScene();
          self.explotar(scene, x, y, a.id);
          return false;
        });
        scene.lsExplosiones = (scene.lsExplosiones || []).filter(function (v) { v.t -= dt; if (v.t > 0) return true; v.o.deleteFromScene(); return false; });
      }
    };
  }
  if (runtimeScene.lsExpedicion) game.lsExplosivos.paso(runtimeScene);
})(runtimeScene);
