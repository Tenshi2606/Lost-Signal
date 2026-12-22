"""Fase 110 (ADR-044, Docs/22 §5): combate a distancia de lsIA (v5). Todo enemigo con IA.Movimiento = "rango" busca sitio para disparar, se cubre y cambia de sitio; Combate.Tipo = "arma" no dispara si un muro o una caja tapa la bala.
Como de valiente es cada uno sale de Enemigos.<X>.IA.Tactica; no hay codigo por robot.
Uso: python3 -I Herramientas/fases/fase110_ia_combate.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame"); EN = child(DG, "Enemigos")
setchild(child(child(DG, "Config"), "IA"), "CoberturaRadio", 192)
T = lambda a, b, e, r: {"Agresividad": a, "BuscaCobertura": b, "Exposicion": e, "Recuperacion": r}
for n, t in {"RobotGuardia": T(0.3, 5, 3.5, 1.8), "RobotAsalto": T(0.5, 6, 4.5, 1.2), "RobotEscopeta": T(0.9, 10, 0, 0.8)}.items(): setchild(child(child(EN, n), "IA"), "Tactica", t)
cambia_js(p, "// IA de enemigos (Sis_Enemigos", ("game.lsIA.version !== 4", "game.lsIA.version !== 5"), ("      version: 4,", "      version: 5,"),
 ("//   (opcional, en Enemigos.<X>.IA o Jefes.<Id>): Perfil:", """//   Tactica (solo Movimiento rango): Agresividad 0-1 (0 = se cubre siempre que puede, 1 = nunca) | BuscaCobertura s (minimo entre dos busquedas de cobertura) | Exposicion s (tiempo a tiro antes de cambiar de sitio; 0 = no le importa) | Recuperacion s (minimo que pasa a cubierto).
//   (opcional, en Enemigos.<X>.IA o Jefes.<Id>): Perfil:"""),
 ("Los muros tapan la vista, no el oido.", "Los muros tapan la vista, no el oido. Las cajas no tapan la vista pero si las balas: quien lleva arma mira tambien la linea de tiro (lsNav.recta)."),
 ("        } else if (alerta) {\n          c.vSinVer.add(c.dt);\n          est = !K.vivo", "        } else if (alerta) {\n          c.vSinVer.add(c.dt);\n          if (!(est === \"persigue\" && K.vivo && c.tac && c.tac.fase && c.dist <= d.Perder)) // a cubierto no te ve a proposito: aguanta\n            est = !K.vivo"),
 ("""          const S = c.def.Combate.Distancia, a0 = (c.ang + 180) * RAD;
          if (c.def.IA.Movimiento === "rango") { // guarda distancia por su lado del jugador; dentro de la franja se queda y dispara
            if (c.dist >= S.Minima && c.dist <= S.Preferida * 1.15) { L.parar(scene, c); return; }
            const a = a0 + (c.id % 5 - 2) * 12 * RAD;
            L.ir(scene, c, K.px + Math.cos(a) * S.Preferida, K.py + Math.sin(a) * S.Preferida, 1);
          } else {""", """          if (c.def.IA.Movimiento === "rango") L.tirador(scene, c);
          else {"""),
 ("""      // Jefes y especiales: { Nombre:""", """      // ---------- Combate a distancia (Movimiento rango, dentro de persigue) ----------
      // tac.fase "" = disparando o yendo a un sitio de tiro (tac.p); "cubierto" = yendo a una cobertura o esperando en ella. Recargar, que le den o llevar Exposicion s a tiro le hacen buscar cobertura; sin ella, cambia de sitio.
      tirador: function (scene, c) {
        const S = c.def.Combate.Distancia, T = c.def.IA.Tactica, t = c.tac || (c.tac = { fase: "", p: null, t: 0, quieto: 0, expuesto: 0, prox: 0, mira: 0 }), recarga = !!(c.e.lsArmado && c.e.lsArmado.recarga);
        t.prox -= c.dt; t.mira -= c.dt; t.t += c.dt; if (c.tiro) t.expuesto += c.dt;
        if (t.fase) {
          const llego = L.ir(scene, c, t.p[0], t.p[1], 1); if (llego) t.quieto += c.dt;
          if (!(c.nav.fallos || (llego && c.tiro) || (llego && t.quieto >= T.Recuperacion && !recarga) || t.t > 4 + T.Recuperacion + (recarga ? 4 : 0))) return; // te tiene a tiro = ya no es cobertura
          t.fase = ""; t.p = null; t.expuesto = 0;
        }
        if (c.tiro && t.prox <= 0 && K.buscan > 0 && (recarga || c.herido || (T.Exposicion > 0 && t.expuesto >= T.Exposicion))) {
          t.prox = T.BuscaCobertura; t.expuesto = 0;
          const q = Math.random() >= T.Agresividad ? L.cobertura(scene, c) : null;
          if (q) { t.fase = "cubierto"; t.t = t.quieto = 0; }
          t.p = q || L.puesto(scene, c, 48);
        }
        if (t.p && !t.fase && t.mira <= 0) { t.mira = 0.5; const d = Math.hypot(t.p[0] - K.px, t.p[1] - K.py); if (d < S.Minima * 0.8 || d > c.vRango.getAsNumber() || !L.tiroDesde(scene, c, t.p[0], t.p[1])) t.p = null; } // el jugador se movio: ese sitio ya no vale
        if (t.p) { if (!L.ir(scene, c, t.p[0], t.p[1], 1)) return; if (!t.fase) t.p = null; return; }
        if (c.tiro && c.dist >= S.Minima && c.dist <= S.Preferida * 1.15) { L.parar(scene, c); return; }
        if (t.mira <= 0 && K.buscan > 0) { t.mira = 0.7; t.p = L.puesto(scene, c, 0); if (t.p) { L.ir(scene, c, t.p[0], t.p[1], 1); return; } }
        if (c.dist > S.Preferida || !c.tiro) L.ir(scene, c, K.px, K.py, 1); else L.parar(scene, c); // no hay sitio bueno: se acerca, o aguanta donde esta
      },
      // Desde (x, y) la bala llega al jugador? El centro del cuerpo no es su origen.
      tiroDesde: function (scene, c, x, y) { return N.recta(scene, x + c.ex - c.e.getX(), y + c.ey - c.e.getY(), K.px, K.py, 4) > 1; },
      // Mejor sitio para disparar alrededor del jugador: a su distancia, con tiro limpio, donde quepa, sin otro alli y a mano; el prudente prefiere tener algo solido al lado. lejosDe = a cuanto debe quedar de donde esta.
      puesto: function (scene, c, lejosDe) {
        const S = c.def.Combate.Distancia, x0 = c.e.getX(), y0 = c.e.getY(), pru = 60 * (1 - c.def.IA.Tactica.Agresividad); let q = null, mejor = Infinity; K.buscan--;
        for (let i = 0; i < 24; i++) {
          const a = c.ang * RAD + Math.PI + (i % 12) * Math.PI / 6, r = i < 12 ? S.Preferida : (S.Minima + S.Preferida) / 2, d = N.celda(scene, c.nav, K.px + Math.cos(a) * r, K.py + Math.sin(a) * r); if (!d) continue;
          const x = d[0], y = d[1], paseo = Math.hypot(x - x0, y - y0); if (paseo < lejosDe || paseo - pru >= mejor || N.ocupada(c.nav, x, y) || !L.tiroDesde(scene, c, x, y)) continue;
          const nota = paseo - (pru && [[48, 0], [-48, 0], [0, 48], [0, -48]].some(function (v) { return !N.celda(scene, c.nav, x + v[0], y + v[1]); }) ? pru : 0);
          if (nota < mejor) { mejor = nota; q = [x, y]; }
        }
        return q;
      },
      // Sitio mas cercano donde un muro o una caja para las balas del jugador, al que se llega en linea recta (sin rodear) y sin pegarse a el
      cobertura: function (scene, c) {
        const x0 = c.e.getX(), y0 = c.e.getY(), min = c.def.Combate.Distancia.Minima; K.buscan--;
        for (let r = 32; r <= K.cfg.CoberturaRadio; r += 32) {
          let q = null, mejor = -Infinity;
          for (let i = 0; i < 16; i++) {
            const a = i * Math.PI / 8, d = N.celda(scene, c.nav, x0 + Math.cos(a) * r, y0 + Math.sin(a) * r); if (!d) continue;
            const x = d[0], y = d[1], dj = Math.hypot(x - K.px, y - K.py);
            if (dj < min || dj <= mejor || N.ocupada(c.nav, x, y) || L.tiroDesde(scene, c, x, y) || !game.lsEnemigos.despejado(scene, x0, y0, x, y, 8)) continue;
            mejor = dj; q = [x, y]; // a igual paseo, la mas alejada del jugador
          }
          if (q) return q;
        }
        return null;
      },
      // Jefes y especiales: { Nombre:"""),
 ("        (c.perfil.percibir || L.percibir)(scene, c);\n", "        (c.perfil.percibir || L.percibir)(scene, c);\n        c.tiro = !!c.ve && (c.def.Combate.Tipo !== \"arma\" || N.recta(scene, c.ex, c.ey, K.px, K.py, 4) > 1);\n"),
 ("c.vAtaca.setNumber(c.ve && c.estado", "c.vAtaca.setNumber(c.tiro && c.estado"),
 ("        c.antes = c.estado; c.tE = 0;", "        if (c.tac) { c.tac.fase = \"\"; c.tac.p = null; }\n        c.antes = c.estado; c.tE = 0;"),
 ("        N.fotograma(cfg);\n", "        N.fotograma(cfg); K.buscan = 1; // una busqueda de sitio o cobertura por fotograma entre todos\n"),
 ('", cortadas " + n.cortes);', '", cortadas " + n.cortes + (N.todos.some(function (o) { return o.pf && !o.exacto; }) ? ". MARGENES APROXIMADOS: GDevelop ya no tiene la funcion interna de lsNav (Docs/21)" : ""));'))
guardar(p, ruta); print("fase 110 lista")
