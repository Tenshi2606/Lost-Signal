"""Fase 107 (ADR-042, Docs/22 §3): las balas se comprueban por el tramo que han recorrido, no solo donde estan. Mismo objeto Bala, mismo comportamiento y mismo lsArmas.
- lsNav v4: recta() = primer solido de una linea (muros y cajas, los del Pathfinding); toca() = corte de un tramo con una caja.
- lsArmas v2: balas() = choque, dano, penetracion, explosion y borrado de todas las balas. Sustituye a los eventos de choque de Sis_Enemigos_Balas.
Uso: python3 -I Herramientas/fases/fase107_balas.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
NAV, ARMAS = "// Navegacion de enemigos (Sis_Enemigos", "// Armas en mano (Sis_Armas"
cambia_js(p, NAV, ("game.lsNav.version === 3", "game.lsNav.version === 4"), ("    version: 3,", "    version: 4,"),
 ("//   Obstaculos: huella, choca, celda, destino, corta ->", "//   Obstaculos: huella, choca, celda, destino, corta, recta ->"),
 ("    // Punto de la rejilla donde acabaria", """    // Donde entra el tramo (x0,y0)-(x1,y1) en la caja l,t,r,b: fraccion 0-1 del tramo, o 2 si no la toca
    toca: function (x0, y0, x1, y1, l, t, r, b) {
      let a = 0, z = 1; const dx = x1 - x0, dy = y1 - y0;
      if (Math.abs(dx) < 1e-9) { if (x0 < l || x0 > r) return 2; } else { const u = (l - x0) / dx, v = (r - x0) / dx; a = Math.max(a, Math.min(u, v)); z = Math.min(z, Math.max(u, v)); }
      if (Math.abs(dy) < 1e-9) { if (y0 < t || y0 > b) return 2; } else { const u = (t - y0) / dy, v = (b - y0) / dy; a = Math.max(a, Math.min(u, v)); z = Math.min(z, Math.max(u, v)); }
      return a <= z ? a : 2;
    },
    // Primer solido (muro o caja) en esa linea: fraccion 0-1 donde lo toca, o 2 si esta libre. g = medio grosor de lo que pasa. La usan las balas y la linea de tiro.
    recta: function (scene, x0, y0, x1, y1, g) {
      const l = Math.min(x0, x1) - g, t = Math.min(y0, y1) - g, r = Math.max(x0, x1) + g, b = Math.max(y0, y1) + g; let q = 2;
      gdjs.PathfindingObstaclesManager.getManager(scene).getAllObstaclesAround((l + r) / 2, (t + b) / 2, Math.max(r - l, b - t) / 2 + 1, OBS);
      for (let k = 0; k < OBS.length; k++) {
        if (!OBS[k].isImpassable()) continue;
        for (const h of OBS[k].owner.getHitBoxesAround(l, t, r, b)) {
          let hl = Infinity, ht = Infinity, hr = -Infinity, hb = -Infinity; const vs = h.vertices;
          for (let i = 0; i < vs.length; i++) { const v = vs[i]; if (v[0] < hl) hl = v[0]; if (v[0] > hr) hr = v[0]; if (v[1] < ht) ht = v[1]; if (v[1] > hb) hb = v[1]; }
          const u = N.toca(x0, y0, x1, y1, hl - g, ht - g, hr + g, hb + g); if (u < q) q = u;
        }
      }
      return q;
    },
    // Punto de la rejilla donde acabaria"""))
cambia_js(p, ARMAS, ("game.lsArmas.version !== 1", "game.lsArmas.version !== 2"), ("      version: 1,", "      version: 2,"),
 ("LADO = 32, ESCALA_BALA = 0.5, cache", "LADO = 32, ESCALA_BALA = 0.5, GROSOR = 2, cache"), # medio grosor de la bala dibujada
 ("enemigo (nombre del que dispara; \"\" = jugador), volumen (0-1)}.", "enemigo (nombre del que dispara; \"\" = jugador), desde [x, y] (centro del que dispara), volumen (0-1)}."),
 ("//   cfg(id)  ", """//   balas(scene)                   todas las balas, una vez por fotograma (Sis_Enemigos_Balas): mira el tramo recorrido desde el fotograma anterior, asi una bala rapida no se salta
//                                  a nadie ni una esquina. Gana lo primero que toca: muro o caja (lsNav.recta), enemigo o jugador; cada cuerpo una vez por bala.
//                                  El primer tramo sale del centro del que dispara: con la boca del arma metida en un muro, la bala se queda en el muro.
//   cfg(id)  """),
 ("v.get(\"Nueva\").setNumber(1);\n        }", """v.get("Nueva").setNumber(1);
          b.lsTramo = { x: o.desde ? o.desde[0] : x, y: o.desde ? o.desde[1] : y, dados: [] };
        }"""),
 ("      // ---------- Jugador ----------", """      balas: function (scene) {
        const N = game.lsNav, E = game.lsEnemigos, X = game.lsExplosivos, lista = scene.getObjects("Bala"); if (!N || !E || !X || !lista.length) return;
        const pl = scene.getObjects("Player")[0], vivo = pl && scene.getVariables().get("EstadosGame").getChild("Muerte").getAsNumber() === 0, blancos = []; let puestos = false;
        lista.slice().forEach(function (b) {
          const T = b.lsTramo, v = b.getVariables(); if (!T) return;
          const x0 = T.x, y0 = T.y, x1 = b.getX(), y1 = b.getY(), de = v.get("Enemigo").getAsString(); if (x0 === x1 && y0 === y1) return;
          T.x = x1; T.y = y1;
          const muro = N.recta(scene, x0, y0, x1, y1, GROSOR), corte = function (e) { const c = N.cuerpo(e); return N.toca(x0, y0, x1, y1, c.min[0] - GROSOR, c.min[1] - GROSOR, c.max[0] + GROSOR, c.max[1] + GROSOR); };
          let fin = muro, dado = false;
          if (de) { if (vivo) { const q = corte(pl); if (q < fin) { fin = q; dado = true; const D = pl.getVariables().get("Dano"); D.getChild("Pendiente").add(v.get("DanoPropio").getAsNumber()); D.getChild("Fuente").setString(de); } } }
          else {
            if (!puestos) { puestos = true; E.nombres().forEach(function (n) { scene.getObjects(n).forEach(function (e) { const s = e.getVariables().get("Estado"); if (s.getChild("Inicializado").getAsNumber() === 1 && s.getChild("SpawnAnimacion").getAsNumber() === 0 && s.getChild("Muriendo").getAsNumber() === 0) blancos.push(e); }); }); }
            const tocados = blancos.filter(function (e) { return T.dados.indexOf(e) < 0; }).map(function (e) { return { e: e, q: corte(e) }; }).filter(function (t) { return t.q < muro && t.q <= 1; }).sort(function (a, c) { return a.q - c.q; });
            for (let i = 0; i < tocados.length && !dado; i++) {
              T.dados.push(tocados[i].e); v.get("EnemigosAtravesados").add(1);
              E.danar(tocados[i].e, v.get("DanoPropio").getAsNumber(), v.get("EfectoPropio").getAsString() === "Critico" ? "Critico" : "Normal");
              if (pl) pl.getVariables().get("Armas").getChild("Impacto").setNumber(1);
              if (T.dados.length > v.get("PenetracionB").getAsNumber()) { fin = tocados[i].q; dado = true; }
            }
          }
          if (fin > 1) return;
          b.setPosition(x0 + (x1 - x0) * fin, y0 + (y1 - y0) * fin);
          if (v.get("ExplosionPropia").getAsString()) X.proyectil(scene, b);
          b.deleteFromScene();
        });
      },
      // ---------- Jugador ----------"""),
 ("S.getChild(\"PenetracionExtra\").getAsNumber(), enemigo: \"\" });", "S.getChild(\"PenetracionExtra\").getAsNumber(), enemigo: \"\", desde: [pl.getPointX(\"Center\"), pl.getPointY(\"Center\")] });"))
cambia_js(p, "// Enemigos equipados (Sis_Enemigos", ("velocidad: M.a.Velocidad, enemigo: M.n,", "velocidad: M.a.Velocidad, enemigo: M.n, desde: [x, y],"))
g = grupo(p, "Sis_Enemigos", "Sis_Enemigos_Balas"); ev = g["events"]
limites = next(e for e in ev if '"Nueva"' in json.dumps(e.get("conditions", []))); i = ev.index(limites)
ev[0]["comment"] = "Todas las balas (las crea lsArmas.disparar). Bala.Enemigo = \"\" si es del jugador; si no, el enemigo que disparo (no dana a otros enemigos)."
g["events"] = [ev[0], ev[i - 1], limites, comentario("Choque, dano y borrado: lsArmas.balas recorre el tramo de cada bala. Lo primero que toca la para (muro, caja, enemigo o jugador)."),
    evento_js("// Balas en vuelo (Sis_Enemigos, fase 107)\nconst W = runtimeScene.getGame().lsArmas; if (W && W.balas) W.balas(runtimeScene);")]
guardar(p, ruta); print("fase 107 lista")
