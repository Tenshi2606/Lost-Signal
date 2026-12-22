// Navegacion de enemigos (Sis_Enemigos, ADR-039, Docs/21): libreria game.lsNav. La usa lsIA y sirve para cualquier objeto con el comportamiento Pathfinding.
//   Obstaculos: huella, celda, destino, corta -> que es solido y donde cabe este objeto. Solido = todo objeto con «Obstaculo de pathfinding» (hoy Colisiones y Contenedor).
//   Navegacion: ir, parar, olvidar -> pedir, reutilizar, renovar y cancelar rutas. ir() es lo unico que llama a moveTo.
//   Movimiento: avanza -> vigila que la ruta se recorre de verdad (atascos, algo solido que aparece en medio). El desplazamiento lo hace el Pathfinding.
//   Separacion: ocupada, freno -> dos objetos no eligen el mismo sitio y el de detras afloja. Nunca empuja: la posicion solo la cambia la ruta (y el muro, en eventos).
// El tamano sale de la mascara de colision del sprite x su escala: un enemigo nuevo no necesita configurar nada (val/enemigos.py avisa si no encaja).
// shortcut: el Pathfinding solo admite un margen igual en los 4 lados, asi que la huella es exacta contra muros y aproximada contra cajas; limites y alternativa en Docs/21.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsNav && game.lsNav.version === 1) return;
  const OBS = [], P = [0, 0], RAD = Math.PI / 180, ANILLOS = [];
  for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) ANILLOS.push([i, j]);
  ANILLOS.sort(function (a, b) { return Math.hypot(a[0], a[1]) - Math.hypot(b[0], b[1]); }); // celdas alrededor de un destino, de cerca a lejos
  const mod = function (a, b) { return ((a % b) + b) % b; };
  const N = game.lsNav = {
    version: 1,
    cfg: null, cupo: 0, todos: [], // Config.IA, rutas que quedan este fotograma y objetos vivos (los pone quien la usa con fotograma())
    medidas: { rutas: 0, fallos: 0, atascos: 0, cortes: 0, ms: 0, max: 0 },

    fotograma: function (cfg) { N.cfg = cfg; N.cupo = cfg.MaxRutasFrame; N.todos.length = 0; },
    crear: function (e) {
      return { e: e, pf: e.getBehavior("Pathfinding"), ancho: -1, giro: null, radio: 0, roza: false,
        px: null, py: 0, rx: e.getX(), ry: e.getY(), // destino pedido (px null = ninguno) y sitio reservado
        repath: 0, fallos: 0, atascos: 0, quieto: 0, lx: e.getX(), ly: e.getY(), espera: false, rutas: 0 };
    },

    // ---------- Obstaculos ----------
    // Ajusta el Pathfinding al cuerpo real: rejilla con el centro de la mascara en el centro de los tiles y margen que quita el aire del fotograma.
    // Solo se recalcula si cambia la escala o el giro (al girar, la caja de un sprite asimetrico se mueve).
    huella: function (n) {
      const e = n.e, pf = n.pf, w = e.getWidth(), g = e.isFlippedX(); if (w === n.ancho && g === n.giro) return;
      n.ancho = w; n.giro = g;
      const b = e.getAABB(), cw = pf.getCellWidth(), ch = pf.getCellHeight(), cx = (b.min[0] + b.max[0]) / 2, cy = (b.min[1] + b.max[1]) / 2, x = e.getDrawableX(), y = e.getDrawableY();
      let alto = Infinity, bajo = -Infinity;
      const lado = function (caja, medio, c) { const k = Math.ceil((medio - 0.01) / c) * c; alto = Math.min(alto, k - caja); bajo = Math.max(bajo, k - c - caja); }; // el cuerpo necesita k px libres; la caja debe quedar entre k - c y k
      const mx = (b.max[0] - b.min[0]) / 2, my = (b.max[1] - b.min[1]) / 2;
      lado(cx - x, mx, cw); lado(x + w - cx, mx, cw); lado(cy - y, my, ch); lado(y + e.getHeight() - cy, my, ch);
      pf.setExtraBorder(Math.max(alto - 0.5, bajo + 0.5)); // si no hay margen que valga para los 4 lados, manda no intentar lo imposible
      pf.setGridOffsetX(mod(e.getX() - cx, cw)); pf.setGridOffsetY(mod(e.getY() - cy, ch));
      n.radio = (mx + my) / 2; n.roza = mx + my > Math.min(cw, ch) + 2; // cuerpo que en un paso diagonal tocaria la esquina de un muro
    },
    // Punto de la rejilla donde acabaria (x, y) si el objeto cabe ahi (misma prueba que _getNode del Pathfinding); si no, null. Devuelve siempre el mismo array.
    celda: function (scene, n, x, y) {
      N.huella(n);
      const e = n.e, pf = n.pf, cw = pf.getCellWidth(), ch = pf.getCellHeight(), ox = pf.getGridOffsetX(), oy = pf.getGridOffsetY(), eb = pf.getExtraBorder();
      const nx = Math.round((x - ox) / cw) * cw + ox, ny = Math.round((y - oy) / ch) * ch + oy;
      const izq = e.getX() - e.getDrawableX() + eb, arr = e.getY() - e.getDrawableY() + eb, der = e.getWidth() - izq + 2 * eb, aba = e.getHeight() - arr + 2 * eb;
      gdjs.PathfindingObstaclesManager.getManager(scene).getAllObstaclesAround(nx, ny, 2 * Math.max(cw, ch), OBS);
      for (let k = 0; k < OBS.length; k++) {
        if (!OBS[k].isImpassable()) continue;
        const o = OBS[k].owner, x0 = o.getDrawableX(), y0 = o.getDrawableY();
        if (nx <= x0 - der || nx >= x0 + o.getWidth() + izq || ny <= y0 - aba || ny >= y0 + o.getHeight() + arr) continue;
        for (const h of o.getHitBoxesAround(nx - izq, ny - arr, nx + der - 1, ny + aba - 1)) return null;
      }
      P[0] = nx; P[1] = ny; return P;
    },
    // Destino utilizable: la celda pedida o la mas cercana donde quepa, sin otro alli y sin cambiar de lado de un muro. Todas ocupadas: comparte. Nada a 3 celdas: null.
    destino: function (scene, n, x, y) {
      N.huella(n);
      const cw = n.pf.getCellWidth(), ch = n.pf.getCellHeight(), E = game.lsEnemigos; let sx = null, sy = 0;
      for (let i = 0; i < ANILLOS.length; i++) {
        const r = N.celda(scene, n, x + ANILLOS[i][0] * cw, y + ANILLOS[i][1] * ch);
        if (!r || (i && E && !E.despejado(scene, x, y, r[0], r[1], 8))) continue;
        if (!N.ocupada(n, r[0], r[1])) return r;
        if (sx === null) { sx = r[0]; sy = r[1]; }
      }
      if (sx === null) return null;
      P[0] = sx; P[1] = sy; return P;
    },

    // La ruta recien pedida corta alguna esquina en diagonal?
    corta: function (scene, n) {
      const pf = n.pf;
      for (let k = 1; k < pf.getNodeCount(); k++) {
        const x0 = pf.getNodeX(k - 1), y0 = pf.getNodeY(k - 1), x1 = pf.getNodeX(k), y1 = pf.getNodeY(k);
        if (Math.abs(x1 - x0) > 1 && Math.abs(y1 - y0) > 1 && (!N.celda(scene, n, x1, y0) || !N.celda(scene, n, x0, y1))) return true;
      }
      return false;
    },

    // ---------- Separacion ----------
    ocupada: function (n, x, y) {
      for (let i = 0; i < N.todos.length; i++) { const o = N.todos[i]; if (o !== n && Math.hypot(o.rx - x, o.ry - y) < (o.radio + n.radio) * 0.8) return true; }
      return false;
    },
    // 1 = paso libre; Config.IA.FrenoCola si otro va delante en la misma direccion. Nunca 0 ni con los que vienen de frente: en un pasillo de un tile se cruzan, no se bloquean.
    freno: function (n) {
      if (!n.pf.getSpeed() || n.pf.destinationReached()) return 1;
      const x = n.e.getX(), y = n.e.getY(), a = n.pf.getMovementAngle(), dx = Math.cos(a * RAD), dy = Math.sin(a * RAD);
      for (let i = 0; i < N.todos.length; i++) {
        const o = N.todos[i]; if (o === n || !o.pf || o.pf.destinationReached()) continue;
        const ax = o.e.getX() - x, ay = o.e.getY() - y, d = Math.hypot(ax, ay); if (d > n.radio + o.radio) continue;
        const b = o.pf.getMovementAngle() * RAD, bx = Math.cos(b), by = Math.sin(b); if (dx * bx + dy * by <= 0) continue;
        const delante = ax * dx + ay * dy, detras = -(ax * bx + ay * by); // lo que me adelanta y lo que yo le adelanto
        if (delante > 0 && (delante > detras || (delante === detras && N.todos.indexOf(n) > i))) return N.cfg.FrenoCola;
      }
      return 1;
    },

    // ---------- Movimiento ----------
    // La ruta en curso sirve? false = hay que pedir otra
    avanza: function (scene, n, dt) {
      const cfg = N.cfg, pf = n.pf, m = Math.hypot(n.e.getX() - n.lx, n.e.getY() - n.ly);
      n.lx = n.e.getX(); n.ly = n.e.getY();
      if (!N.celda(scene, n, pf.getNextNodeX(), pf.getNextNodeY())) { // aparecio algo solido: no entra
        N.medidas.cortes++; pf.setMaxSpeed(0); return false;
      }
      if (m >= pf.getMaxSpeed() * dt * 0.1) { n.quieto = 0; return true; }
      n.quieto += dt; if (n.quieto <= cfg.Atascado) return true;
      N.medidas.atascos++; n.atascos++; n.repath = 0; return false;
    },

    // ---------- Navegacion ----------
    // Lleva el objeto a (x, y) a `vel` px/s; se llama en cada pensamiento (dt = s desde el anterior). true = ha llegado o lo da por imposible (n.fallos > 0).
    // Pide ruta solo si el destino se movio mas de Umbral, la anterior fallo, se corto o se atasco; nunca antes de Repath s ni por encima del cupo del fotograma.
    ir: function (scene, n, x, y, vel, dt) {
      const cfg = N.cfg, pf = n.pf; if (!pf) return true;
      pf.setMaxSpeed(vel * N.freno(n)); n.repath -= dt; n.espera = false;
      const mueve = n.px === null || Math.hypot(x - n.px, y - n.py) > cfg.Umbral;
      if (mueve) n.atascos = 0;
      if (!mueve && !n.fallos) {
        if (pf.destinationReached()) { n.atascos = 0; return true; }
        if (N.avanza(scene, n, dt)) return false;
        if (n.atascos >= cfg.MaxFallos) return N.falla(scene, n, x, y, cfg.MaxFallos); // la ruta existe pero no se puede recorrer
      }
      if (n.px !== null && n.repath > 0) return false;
      if (N.cupo <= 0) { n.espera = true; return false; } // le toca en el siguiente fotograma
      N.cupo--;
      const d = N.destino(scene, n, x, y); if (!d) return N.falla(scene, n, x, y, n.fallos + 1);
      const t0 = performance.now(); n.rutas++; N.medidas.rutas++; n.rx = d[0]; n.ry = d[1];
      pf.allowDiagonals(true); pf.moveTo(scene, n.rx, n.ry);
      if (n.roza && pf.pathFound() && N.corta(scene, n)) { // cuerpo ancho junto a una esquina: la misma ruta en angulo recto (el muro lo empujaria a tirones)
        pf.allowDiagonals(false); pf.moveTo(scene, n.rx, n.ry);
        if (!pf.pathFound()) { pf.allowDiagonals(true); pf.moveTo(scene, n.rx, n.ry); }
      }
      const ms = performance.now() - t0; N.medidas.ms += ms; N.medidas.max = Math.max(N.medidas.max, ms);
      if (!pf.pathFound()) return N.falla(scene, n, x, y, n.fallos + 1);
      n.px = x; n.py = y; n.quieto = 0; n.fallos = 0; n.lx = n.e.getX(); n.ly = n.e.getY(); n.repath = cfg.Repath * (0.8 + Math.random() * 0.4);
      return false;
    },
    // Sin ruta: se para donde esta y no vuelve a pedir hasta Repath x RepathFallo s
    falla: function (scene, n, x, y, veces) {
      N.medidas.fallos++; N.parar(scene, n); n.px = x; n.py = y; n.fallos = veces; n.atascos = 0; n.repath = N.cfg.Repath * N.cfg.RepathFallo;
      return veces >= N.cfg.MaxFallos;
    },
    parar: function (scene, n) { // el motor sigue la ruta vieja hasta el final aunque ya no sirva: ir a donde ya esta la cancela
      n.px = null; n.rx = n.e.getX(); n.ry = n.e.getY(); n.quieto = 0;
      if (n.pf && !n.pf.destinationReached()) n.pf.moveTo(scene, n.rx, n.ry);
    },
    olvidar: function (n) { n.px = null; n.fallos = 0; n.atascos = 0; n.quieto = 0; n.repath = 0; } // la proxima llamada a ir() pide ruta nueva; mientras, sigue andando
  };
})(runtimeScene);
