// IA de enemigos (Sis_Enemigos, ADR-038, Docs/20): libreria game.lsIA. Una sola IA para todos los tipos; lo que cambia es dato (DatosGame.Enemigos.<Objeto>).
//   Basico.TipoMovimiento: melee (se acerca) | rango (guarda distancia RangoMinimo-RangoOptimo) | fijo (torreta: no anda). Basico.TipoAtaque: melee | distancia.
//   Deteccion: Vision px + Angulo (cono) | Cerca px (360 grados) | Oido px (a los que oye un ruido de nivel 100) | Perder px | Olvido s (busca antes de volver) | Correa px desde su puesto
//              Reaccion s (duda antes de perseguir) | Busqueda px (radio que rastrea al perderte; 0 = mira desde el sitio) | Avisa px (al verte llama a los cercanos; 0 = no).
//   Patrulla: Radio px, Espera s, Velocidad factor. Variable de instancia Ruta = nombre de unos PuntoPatrulla (Ruta, Orden): patrulla por puntos, en bucle.
//   Perfil (opcional, en Enemigos.<X> o Jefes.<Id>): entrada de PERFILES que cambia algun estado (jefes y especiales).
// Cada enemigo piensa cada Config.IA.Tick s (los que estan lejos y en guardia, cada TickLejos): estimulos -> estado -> navegar -> mirar.
// Estados (IA.Estado): guardia, alerta, investiga (oyo algo), persigue, busca (te perdio), vuelve. Los muros tapan la vista, no el oido.
// Lo leen otros: IA.Estado/SinVer/UltX/UltY, IA.Ataca = 1 (puede atacar ya: lo usan el golpe y ataque_distancia), Estado.Encombate = 1 (persigue o busca).
// ir() es lo unico que llama al Pathfinding. Sin ruta el enemigo se para y cambia de plan: nunca se teletransporta. La posicion de un enemigo es su punto de origen.
// Depurar: ConfigGame.Debug.IA = 1 (rutas en pantalla y coste en consola cada 5 s); Debug.ConosEnemigos = 1 (conos y oido).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsIA || game.lsIA.version !== 1) {
    const RAD = Math.PI / 180, OBS = [], P = [0, 0];
    const K = {}; // datos del fotograma, compartidos por todos los enemigos (se reutiliza: sin basura por fotograma)
    const difAng = function (a, b) { return Math.abs(((a - b) % 360 + 540) % 360 - 180); };
    const lejos = function (c, x, y) { return Math.hypot(x - c.e.getX(), y - c.e.getY()); };
    const casa = function (c) { c.vCasaX.setNumber(c.e.getX()); c.vCasaY.setNumber(c.e.getY()); };
    const L = game.lsIA = {
      version: 1,
      medidas: { ms: 0, max: 0, frames: 0, rutas: 0, fallos: 0, activos: 0, t: 0 },

      // Definiciones convertidas una vez por escena (DatosGame no cambia en juego)
      defs: function (scene) {
        if (scene.lsIADefs) return scene.lsIADefs;
        const D = game.getVariables().get("DatosGame"), rutas = {};
        scene.getObjects("PuntoPatrulla").forEach(function (o) {
          const v = o.getVariables(), r = v.get("Ruta").getAsString();
          (rutas[r] || (rutas[r] = [])).push({ x: o.getX(), y: o.getY(), n: v.get("Orden").getAsNumber() }); o.hide(true);
        });
        Object.keys(rutas).forEach(function (r) { rutas[r].sort(function (a, b) { return a.n - b.n; }); });
        const en = D.getChild("Enemigos").toJSObject();
        return scene.lsIADefs = { IA: D.getChild("Config").getChild("IA").toJSObject(), Enemigos: en, nombres: Object.keys(en), Jefes: D.getChild("Jefes").toJSObject() || {}, rutas: rutas };
      },

      // Ruido en (x, y): lo oye quien este a Oido * nivel / 100, o a menos de `alcance` px si se da. Van a (haciaX, haciaY) o al propio ruido.
      ruido: function (scene, x, y, nivel, alcance, haciaX, haciaY) {
        const l = scene.lsRuidos || (scene.lsRuidos = []);
        l.push({ id: L.nRuido = (L.nRuido || 0) + 1, x: x, y: y, k: nivel / 100, alcance: alcance || 0, hx: haciaX === undefined ? x : haciaX, hy: haciaY === undefined ? y : haciaY, t: L.defs(scene).IA.TickLejos + 0.1 });
      },

      // Memoria de un enemigo (vive en la instancia; lsEnemigos.preparar la borra porque el motor recicla objetos). Referencias a sus variables: no se buscan por nombre cada vez.
      memoria: function (scene, e, def) {
        const v = e.getVariables(), Es = v.get("Estado"), ia = v.get("IA"), S = v.get("Stats"), J = K.D.Jefes[v.get("Jefe").getAsString()], pf = e.getBehavior("Pathfinding");
        const nom = (J && J.Perfil) || def.Perfil || "comun", id = v.get("Identificacion").getChild("IDPropio").getAsNumber();
        if (!L.PERFILES[nom]) console.warn("[IA] Perfil sin programar en lsIA.PERFILES: " + nom);
        if (pf) { // rejilla alineada con la caja del enemigo: cabe justo en un pasillo de su ancho
          pf.setGridOffsetX((e.getX() - e.getDrawableX()) % pf.getCellWidth()); pf.setGridOffsetY((e.getY() - e.getDrawableY()) % pf.getCellHeight());
        }
        return e.lsIA = {
          e: e, pf: pf, def: def, id: id, perfil: L.PERFILES[nom] || L.PERFILES.comun, fijo: def.Basico.TipoMovimiento === "fijo", ruta: K.D.rutas[v.get("Ruta").getAsString()] || null,
          vEstado: ia.getChild("Estado"), vSinVer: ia.getChild("SinVer"), vUltX: ia.getChild("UltX"), vUltY: ia.getChild("UltY"), vCasaX: ia.getChild("CasaX"), vCasaY: ia.getChild("CasaY"),
          vMirada: ia.getChild("Mirada"), vBase: ia.getChild("MiradaBase"), vVidaVista: ia.getChild("VidaVista"), vAtaca: ia.getChild("Ataca"), vVida: S.getChild("VidaActual"), vVel: S.getChild("VelocidadActual"),
          vRango: S.getChild("RangoAtaque"), vInicializado: Es.getChild("Inicializado"), vMuriendo: Es.getChild("Muriendo"), vSpawn: Es.getChild("SpawnAnimacion"), vAtaque: Es.getChild("EstadoAtaque"), vCombate: Es.getChild("Encombate"),
          vigila: ia.getChild("MiradaBase").getAsNumber(), // hacia donde mira en su puesto
          t: (id % 6) / 6 * K.cfg.Tick, dt: 0, tE: 0, antes: "", oyo: 0, ve: false, // reparto: no piensan todos en el mismo fotograma
          px: null, py: 0, repath: 0, fallos: 0, quieto: 0, lx: e.getX(), ly: e.getY(), // navegacion
          espera: Math.random() * 2, pat: null, iR: -1, llego: false, tL: 0 // patrulla y busqueda
        };
      },

      // ---------- Percepcion ----------
      // Rellena c.dist, c.ang, c.ve (te ve de verdad), c.herido y cambia de estado segun lo que nota.
      percibir: function (scene, c) {
        const d = c.def.Deteccion, vida = c.vVida.getAsNumber(), herido = K.vivo && vida < c.vVidaVista.getAsNumber();
        let est = c.estado;
        c.vVidaVista.setNumber(vida); c.herido = herido;
        const alerta = est === "persigue" || est === "busca" || est === "alerta";
        const dCasa = lejos(c, c.vCasaX.getAsNumber(), c.vCasaY.getAsNumber());
        const sordo = est === "vuelve" && dCasa > d.Correa * 0.5; // volviendo de lejos no se engancha otra vez en el borde de la correa (salvo que le hieran)
        const enRango = alerta ? c.dist <= d.Perder : !sordo && (c.dist <= d.Cerca || (c.dist <= d.Vision && difAng(c.ang, c.vMirada.getAsNumber()) <= d.Angulo / 2));
        c.ve = K.vivo && enRango && game.lsEnemigos.despejado(scene, c.ex, c.ey, K.px, K.py, K.cfg.PasoVista);
        if (c.ve || herido) {
          c.vUltX.setNumber(K.px); c.vUltY.setNumber(K.py); c.vSinVer.setNumber(0); c.llego = false;
          if (herido || est === "persigue" || est === "busca" || (est === "alerta" ? c.tE >= d.Reaccion : !(d.Reaccion > 0))) {
            if (est !== "persigue" && est !== "busca" && d.Avisa > 0) L.ruido(scene, c.ex, c.ey, 0, d.Avisa, K.px, K.py);
            est = "persigue";
          } else est = "alerta";
        } else if (!sordo && est !== "persigue" && L.oir(scene, c, d)) {
          c.llego = false; c.vSinVer.setNumber(0); if (est !== "busca") { est = "investiga"; c.tE = 0; }
        } else if (alerta) {
          c.vSinVer.add(c.dt);
          est = !K.vivo || c.dist > d.Perder ? "vuelve" : est === "alerta" ? "investiga" : "busca";
        }
        if (dCasa > d.Correa && !herido && est !== "guardia") est = "vuelve";
        c.estado = est;
      },
      // Oye al jugador (Player.Ruido, ruido.js) o un ruido suelto (lsRuidos): apunta a donde ir
      oir: function (scene, c, d) {
        if (K.vivo && c.dist <= d.Oido * K.ruido) { c.vUltX.setNumber(K.px); c.vUltY.setNumber(K.py); return true; }
        const l = scene.lsRuidos; if (!l) return false;
        for (let i = l.length - 1; i >= 0; i--) {
          const r = l[i]; if (r.id <= c.oyo) break;
          if (Math.hypot(r.x - c.ex, r.y - c.ey) <= (r.alcance || d.Oido * r.k)) { c.oyo = l[l.length - 1].id; c.vUltX.setNumber(r.hx); c.vUltY.setNumber(r.hy); return true; }
        }
        if (l.length) c.oyo = l[l.length - 1].id;
        return false;
      },

      // ---------- Navegacion ----------
      // Punto de la rejilla donde acabaria (x, y) si la caja del enemigo cabe ahi (misma prueba que _getNode del Pathfinding); si no, null. Vale para cualquier objeto con «Obstaculo de pathfinding».
      celda: function (scene, c, x, y) {
        const e = c.e, pf = c.pf, cw = pf.getCellWidth(), ch = pf.getCellHeight(), ox = pf.getGridOffsetX(), oy = pf.getGridOffsetY(), eb = pf.getExtraBorder();
        const i = Math.round((x - ox) / cw), j = Math.round((y - oy) / ch), nx = i * cw + ox, ny = j * ch + oy;
        const izq = e.getX() - e.getDrawableX() + eb, arr = e.getY() - e.getDrawableY() + eb, der = e.getWidth() - izq + 2 * eb, aba = e.getHeight() - arr + 2 * eb;
        gdjs.PathfindingObstaclesManager.getManager(scene).getAllObstaclesAround(nx, ny, 2 * Math.max(cw, ch), OBS);
        for (let k = 0; k < OBS.length; k++) {
          if (!OBS[k].isImpassable()) continue;
          const o = OBS[k].owner, x0 = o.getDrawableX(), y0 = o.getDrawableY();
          if (i <= Math.floor((x0 - der - ox) / cw) || i >= Math.ceil((x0 + o.getWidth() + izq - ox) / cw) || j <= Math.floor((y0 - aba - oy) / ch) || j >= Math.ceil((y0 + o.getHeight() + arr - oy) / ch)) continue;
          for (const h of o.getHitBoxesAround(nx - izq, ny - arr, nx + der - 1, ny + aba - 1)) return null;
        }
        P[0] = nx; P[1] = ny; return P;
      },
      // Destino utilizable: el pedido o, si no cabe, retrocede hacia el enemigo (8 px cada vez, max. 64)
      destino: function (scene, c, x, y) {
        let r = L.celda(scene, c, x, y); if (r) return r;
        const dx = c.e.getX() - x, dy = c.e.getY() - y, d = Math.hypot(dx, dy) || 1;
        for (let s = 8; s <= 64 && s < d; s += 8) if ((r = L.celda(scene, c, x + dx / d * s, y + dy / d * s))) return r;
        return null;
      },
      parar: function (scene, c) { c.px = null; if (c.pf && !c.pf.destinationReached()) c.pf.moveTo(scene, c.e.getX(), c.e.getY()); }, // ir a donde ya esta = quieto (el motor sigue la ruta vieja si no)
      // Va hacia (x, y). Devuelve true cuando llega o cuando lo da por imposible (c.fallos > 0). Pide ruta solo si el destino se movio, la anterior fallo o se atasco.
      ir: function (scene, c, x, y, factor) {
        if (c.fijo || !c.pf) return true;
        if (c.vAtaque.getAsNumber() !== 0) return false; // atacando: los eventos del golpe lo tienen parado
        const cfg = K.cfg;
        c.pf.setMaxSpeed(c.vVel.getAsNumber() * factor);
        c.repath -= c.dt;
        const mueve = c.px === null || Math.hypot(x - c.px, y - c.py) > cfg.Umbral;
        if (!mueve && !c.fallos) {
          if (c.pf.destinationReached()) return true;
          c.quieto = lejos(c, c.lx, c.ly) < c.pf.getMaxSpeed() * c.dt * 0.1 ? c.quieto + c.dt : 0; c.lx = c.e.getX(); c.ly = c.e.getY();
          if (c.quieto <= cfg.Atascado) return false;
          c.fallos = 1; c.repath = 0; // no avanza: otra ruta desde donde esta
        }
        if (c.px !== null && c.repath > 0) return false;
        if (K.rutas <= 0) { c.t = 0; return false; } // cupo de rutas del fotograma: le toca en el siguiente
        const d = L.destino(scene, c, x, y);
        c.px = x; c.py = y; c.quieto = 0;
        if (d) { K.rutas--; L.medidas.rutas++; c.pf.moveTo(scene, d[0], d[1]); if (c.pf.pathFound()) { c.fallos = 0; c.repath = cfg.Repath * (0.8 + Math.random() * 0.4); return false; } }
        L.medidas.fallos++; c.fallos++; L.parar(scene, c); c.px = x; c.repath = cfg.Repath * cfg.RepathFallo;
        return c.fallos >= cfg.MaxFallos;
      },
      // Pasea por puntos al azar alrededor de (cx, cy): solo puntos donde cabe y con linea libre desde donde esta (ruta corta y barata)
      pasear: function (scene, c, cx, cy, radio, espera, factor) {
        if (c.pat) { if (L.ir(scene, c, c.pat[0], c.pat[1], factor)) { c.pat = null; c.espera = espera * (0.5 + Math.random()); } return; }
        c.espera -= c.dt; if (c.espera > 0 || c.fijo || !c.pf) return;
        const a = Math.random() * 2 * Math.PI, r = radio * (0.3 + Math.random() * 0.7), d = L.celda(scene, c, cx + Math.cos(a) * r, cy + Math.sin(a) * r);
        if (d && game.lsEnemigos.despejado(scene, c.e.getX(), c.e.getY(), d[0], d[1], 8)) { c.pat = [d[0], d[1]]; c.px = null; L.ir(scene, c, d[0], d[1], factor); } else c.espera = 0.3;
      },

      // ---------- Estados: cada uno decide a donde ir; si cambia c.estado, el nuevo actua en el mismo tick ----------
      ESTADOS: {
        guardia: function (scene, c) {
          const p = c.def.Patrulla;
          if (c.ruta) {
            if (c.iR < 0) { let m = 1e9; c.ruta.forEach(function (q, i) { const d = lejos(c, q.x, q.y); if (d < m) { m = d; c.iR = i; } }); } // entra por el punto mas cercano
            if (c.espera > 0) { c.espera -= c.dt; return; }
            const q = c.ruta[c.iR];
            if (L.ir(scene, c, q.x, q.y, p.Velocidad)) { c.iR = (c.iR + 1) % c.ruta.length; c.espera = p.Espera; c.px = null; c.fallos = 0; casa(c); } // su puesto (correa y vuelta) avanza con la ruta
          } else if (p.Radio > 0) L.pasear(scene, c, c.vCasaX.getAsNumber(), c.vCasaY.getAsNumber(), p.Radio, p.Espera, p.Velocidad);
        },
        alerta: function (scene, c) { L.parar(scene, c); },
        persigue: function (scene, c) {
          const S = c.def.Basico, a0 = (c.ang + 180) * RAD;
          if (S.TipoMovimiento === "rango") { // guarda distancia por su lado del jugador; dentro de la franja se queda y dispara
            if (c.dist >= S.RangoMinimo && c.dist <= S.RangoOptimo * 1.15) { L.parar(scene, c); return; }
            const a = a0 + (c.id % 5 - 2) * 12 * RAD;
            L.ir(scene, c, K.px + Math.cos(a) * S.RangoOptimo, K.py + Math.sin(a) * S.RangoOptimo, 1);
          } else {
            const a = (c.id % 12) * 30 * RAD, r = c.vRango.getAsNumber() * 0.8, x = K.px + Math.cos(a) * r, y = K.py + Math.sin(a) * r;
            if (c.dist < K.cfg.Rodear && !c.fijo && c.pf && L.celda(scene, c, x, y)) L.ir(scene, c, x, y, 1); // cada uno a su hueco alrededor del jugador
            else L.ir(scene, c, K.px, K.py, 1);
          }
        },
        busca: function (scene, c) { // al ultimo sitio donde te noto; alli rastrea Olvido s
          const d = c.def.Deteccion, x = c.vUltX.getAsNumber(), y = c.vUltY.getAsNumber();
          if (!c.llego) { if (!L.ir(scene, c, x, y, 1) && c.tE < K.cfg.ViajeMax) return; c.llego = true; c.tL = 0; c.pat = null; c.espera = 0.4; c.fallos = 0; }
          c.tL += c.dt;
          if (c.tL > d.Olvido) c.estado = "vuelve"; else if (d.Busqueda > 0) L.pasear(scene, c, x, y, d.Busqueda, 0.5, 1);
        },
        investiga: function (scene, c) { L.ESTADOS.busca(scene, c); },
        vuelve: function (scene, c) {
          const x = c.vCasaX.getAsNumber(), y = c.vCasaY.getAsNumber();
          if (lejos(c, x, y) >= 12 && !L.ir(scene, c, x, y, 1)) return;
          if (c.fallos) casa(c); // no puede volver: se queda aqui de guardia
          c.estado = "guardia"; if (!c.ruta && !(c.def.Patrulla.Radio > 0)) c.vBase.setNumber(c.vigila);
        }
      },
      // Jefes y especiales: { Nombre: { estado: function (scene, c) {...} } }. Lo que no define usa ESTADOS. c = memoria del enemigo; L.ir / L.pasear / L.parar para moverse.
      PERFILES: { comun: {} },

      pensar: function (scene, c) {
        c.estado = c.vEstado.getAsString() || "guardia";
        if (c.estado !== c.antes) L.entra(c);
        c.tE += c.dt;
        L.percibir(scene, c);
        for (let n = 0; n < 3; n++) { // como mucho 3 cambios seguidos
          if (c.estado !== c.antes) L.entra(c);
          (c.perfil[c.estado] || L.ESTADOS[c.estado])(scene, c);
          if (c.estado === c.antes) break;
        }
        const atacando = c.vAtaque.getAsNumber() !== 0, v = c.pf && !c.fijo && !c.pf.destinationReached() ? c.pf.getSpeed() : 0;
        let m;
        if (c.ve || c.herido || atacando) m = c.ang;
        else if (v > 5) { m = c.pf.getMovementAngle(); c.vBase.setNumber(m); }
        else m = c.vBase.getAsNumber() + Math.sin(K.t * K.cfg.GiroVelocidad + c.id) * K.cfg.GiroAmplitud;
        if ((c.ve || c.herido) && c.estado !== "guardia") c.vBase.setNumber(c.ang);
        c.vMirada.setNumber(m); c.vEstado.setString(c.estado);
        c.vCombate.setNumber(c.estado === "persigue" || c.estado === "busca" ? 1 : 0);
        c.vAtaca.setNumber(c.ve && c.estado === "persigue" && c.dist <= c.vRango.getAsNumber() ? 1 : 0);
        c.e.flipX(Math.cos(m * RAD) > 0);
      },
      entra: function (c) {
        if (c.antes && c.estado === "guardia") c.espera = c.def.Patrulla.Espera; // al aparecer conserva su espera al azar: no salen todos a la vez
        c.antes = c.estado; c.tE = 0; c.quieto = 0; c.repath = 0; c.pat = null; c.iR = -1; c.llego = false;
        if (c.fallos) { c.fallos = 0; c.px = null; } // si no, conserva la ruta: si el destino nuevo es casi el mismo no se recalcula
      },

      // Un fotograma de todos los enemigos
      paso: function (scene) {
        const E = game.lsEnemigos, player = scene.getObjects("Player")[0], g = game.getVariables(), est = scene.getVariables().get("EstadosGame"), tm = scene.getTimeManager(), dt = tm.getElapsedTime() / 1000;
        if (!E || !player || dt <= 0 || est.getChild("Pausa").getAsNumber() === 1) return;
        const D = K.D = L.defs(scene), cfg = K.cfg = D.IA;
        K.px = player.getCenterXInScene(); K.py = player.getCenterYInScene(); K.vivo = est.getChild("Muerte").getAsNumber() === 0;
        K.ruido = player.getVariables().get("Ruido").getChild("Nivel").getAsNumber() / 100; K.t = tm.getTimeFromStart() / 1000; K.rutas = cfg.MaxRutasFrame;
        const l = scene.lsRuidos; if (l) while (l.length && (l[0].t -= dt) <= 0) l.shift(); // caducan en orden
        const dbg = g.get("ConfigGame").getChild("Debug"), medir = dbg.getChild("IA").getAsNumber() === 1, t0 = medir ? performance.now() : 0;
        let activos = 0;
        for (let i = 0; i < D.nombres.length; i++) {
          const def = D.Enemigos[D.nombres[i]], os = scene.getObjects(D.nombres[i]);
          for (let j = 0; j < os.length; j++) {
            const c = os[j].lsIA || L.memoria(scene, os[j], def);
            if (c.vInicializado.getAsNumber() !== 1 || c.vMuriendo.getAsNumber() === 1 || c.vSpawn.getAsNumber() === 1) continue;
            c.t -= dt; c.dt += dt;
            if (c.t > 0) continue;
            c.ex = c.e.getCenterXInScene(); c.ey = c.e.getCenterYInScene(); c.dist = Math.hypot(K.px - c.ex, K.py - c.ey); c.ang = Math.atan2(K.py - c.ey, K.px - c.ex) / RAD;
            c.t = cfg.Tick;
            // Lejos y en guardia: solo atiende a ruidos y golpes (no se ve ni patrulla)
            if (c.dist > cfg.DistActiva && c.vEstado.getAsString() === "guardia" && c.vVida.getAsNumber() >= c.vVidaVista.getAsNumber() && !(scene.lsRuidos && scene.lsRuidos.length)) c.t = cfg.TickLejos;
            else { activos++; L.pensar(scene, c); }
            c.dt = 0;
          }
        }
        if (medir) L.medir(performance.now() - t0, dt, activos);
        if (medir || dbg.getChild("ConosEnemigos").getAsNumber() === 1) L.dibujar(scene, medir, dbg.getChild("ConosEnemigos").getAsNumber() === 1);
      },

      // ---------- Depuracion ----------
      medir: function (ms, dt, activos) {
        const m = L.medidas; m.ms += ms; m.max = Math.max(m.max, ms); m.frames++; m.activos = Math.max(m.activos, activos); m.t += dt;
        if (m.t < 5) return;
        console.log("[IA] " + (m.ms / m.frames).toFixed(3) + " ms/fotograma (max " + m.max.toFixed(2) + "), piensan a la vez " + m.activos + ", rutas/s " + (m.rutas / m.t).toFixed(1) + ", sin ruta " + m.fallos);
        L.medidas = { ms: 0, max: 0, frames: 0, rutas: 0, fallos: 0, activos: 0, t: 0 };
      },
      dibujar: function (scene, rutas, conos) {
        const d = scene.lsConos || (scene.lsConos = scene.createObject("UI_Inv_Dibujo")); if (!d) return;
        d.setLayer(""); d.setZOrder(5); d.setOutlineSize(0);
        K.D.nombres.forEach(function (n) { scene.getObjects(n).forEach(function (e) {
          const c = e.lsIA; if (!c || c.vMuriendo.getAsNumber() === 1) return;
          const est = c.vEstado.getAsString(), ex = e.getCenterXInScene(), ey = e.getCenterYInScene(), D = c.def.Deteccion, m = c.vMirada.getAsNumber();
          d.setFillColor(est === "persigue" ? "255;60;60" : est === "alerta" ? "255;150;40" : est === "guardia" ? "255;230;80" : "120;160;255");
          if (conos) {
            d.setFillOpacity(45); d.drawCircle(ex, ey, Math.max(D.Cerca, D.Oido * K.ruido)); d.beginFillPath(ex, ey);
            for (let k = 0; k <= 8; k++) { const a = (m - D.Angulo / 2 + D.Angulo * k / 8) * RAD; d.drawPathLineTo(ex + Math.cos(a) * D.Vision, ey + Math.sin(a) * D.Vision); }
            d.endFillPath();
          }
          if (!rutas) return;
          d.setFillOpacity(200); d.drawCircle(ex, ey - 24, c.fallos ? 5 : 3);
          if (c.pf && !c.pf.destinationReached()) { let x = e.getX(), y = e.getY(); for (let k = c.pf.getNextNodeIndex(); k < c.pf.getNodeCount(); k++) { const nx = c.pf.getNodeX(k), ny = c.pf.getNodeY(k); d.drawLineV2(x, y, nx, ny, 2); x = nx; y = ny; } }
        }); });
      }
    };
  }
  game.lsIA.paso(runtimeScene);
})(runtimeScene);
