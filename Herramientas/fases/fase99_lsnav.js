// Navegacion de enemigos (Sis_Enemigos, ADR-039, Docs/21): libreria game.lsNav. La usa lsIA y sirve para cualquier objeto con el comportamiento Pathfinding.
//   Obstaculos: huella, choca, celda, destino, corta -> que es solido y donde cabe este objeto. Solido = todo objeto con «Obstaculo de pathfinding» (hoy Colisiones y Contenedor).
//   Navegacion: ir, parar, olvidar -> pedir, reutilizar, renovar y cancelar rutas. ir() es lo unico que llama a moveTo.
//   Movimiento: avanza -> vigila que la ruta se recorre de verdad (atascos, algo solido que aparece en medio). El desplazamiento lo hace el Pathfinding.
//   Separacion: ocupada, freno -> dos objetos no eligen el mismo sitio y el de detras afloja. Nunca empuja: la posicion solo la cambia la ruta (y el muro, en eventos).
// El tamano sale de la mascara de colision del sprite x su escala: un enemigo nuevo no necesita configurar nada (val/enemigos.py avisa si no encaja).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsNav && game.lsNav.version === 3) return;
  const OBS = [], P = [0, 0], RAD = Math.PI / 180, ANILLOS = [];
  for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) ANILLOS.push([i, j]);
  ANILLOS.sort(function (a, b) { return Math.hypot(a[0], a[1]) - Math.hypot(b[0], b[1]); }); // celdas alrededor de un destino, de cerca a lejos
  const mod = function (a, b) { return ((a % b) + b) % b; };
  const N = game.lsNav = {
    version: 3,
    cfg: null, cupo: 0, todos: [], // Config.IA, rutas que quedan este fotograma y objetos vivos (los pone quien la usa con fotograma())
    medidas: { rutas: 0, fallos: 0, atascos: 0, cortes: 0, ms: 0, max: 0 },

    fotograma: function (cfg) { N.cfg = cfg; N.cupo = cfg.MaxRutasFrame; N.todos.length = 0; },
    crear: function (e) {
      const n = { e: e, pf: e.getBehavior("Pathfinding"), ancho: -1, giro: null, radio: 0, exacto: false, l: 0, t: 0, r: 0, b: 0, cl: 0, ct: 0, cr: 0, cb: 0, // margenes que usa el buscador (l, t, r, b) y los del cuerpo (c*); solo difieren sin margenes exactos
        px: null, py: 0, rx: e.getX(), ry: e.getY(), // destino pedido (px null = ninguno) y sitio reservado
        repath: 0, fallos: 0, atascos: 0, quieto: 0, lx: e.getX(), ly: e.getY(), espera: false, rutas: 0 };
      n.exacto = N.exacto(n); return n;
    },

    // Caja de la mascara de colision en la escena. OJO: e.getAABB() da el fotograma ENTERO en un objeto sin girar (runtimeobject.ts), no el cuerpo.
    cuerpo: function (e) {
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; const h = e.getHitBoxes();
      for (let i = 0; i < h.length; i++) for (let j = 0; j < h[i].vertices.length; j++) { const v = h[i].vertices[j]; if (v[0] < x0) x0 = v[0]; if (v[0] > x1) x1 = v[0]; if (v[1] < y0) y0 = v[1]; if (v[1] > y1) y1 = v[1]; }
      return { min: [x0, y0], max: [x1, y1] };
    },

    // ---------- Obstaculos ----------
    // Ajusta el Pathfinding al cuerpo real (mascara x escala x giro): rejilla con el centro de la mascara en el centro de los tiles y margenes n.l/t/r/b desde el origen.
    // Solo se recalcula si cambia la escala o el giro (al girar, la caja de un sprite asimetrico se mueve).
    huella: function (n) {
      const e = n.e, pf = n.pf, w = e.getWidth(), g = e.isFlippedX(); if (w === n.ancho && g === n.giro) return;
      n.ancho = w; n.giro = g;
      const b = N.cuerpo(e), x = e.getX(), y = e.getY(), cw = pf.getCellWidth(), ch = pf.getCellHeight(), cx = (b.min[0] + b.max[0]) / 2, cy = (b.min[1] + b.max[1]) / 2;
      pf.setGridOffsetX(mod(x - cx, cw)); pf.setGridOffsetY(mod(y - cy, ch));
      n.radio = (b.max[0] - b.min[0] + b.max[1] - b.min[1]) / 4;
      n.l = x - b.min[0] - 0.5; n.t = y - b.min[1] - 0.5; n.r = b.max[0] - x + 0.5; n.b = b.max[1] - y + 0.5; // el motor resta 1 a derecha y abajo: medio px de holgura por lado
      n.cl = n.l; n.ct = n.t; n.cr = n.r; n.cb = n.b;
      if (!n.exacto) N.aproxima(n, cx, cy, (b.max[0] - b.min[0]) / 2, (b.max[1] - b.min[1]) / 2);
    },
    // Margenes exactos: el motor rehace en cada moveTo los de su buscador con el fotograma entero; aqui esa llamada pone los del cuerpo.
    // _searchContext es interno de GDevelop (visto en 5.6.289 y 5.7.290): si un dia no existe, aproxima(). Revisar al actualizar el editor (Docs/21).
    exacto: function (n) {
      const c = n.pf && n.pf._searchContext; if (!c || typeof c.setObjectSize !== "function") return false;
      const pon = Object.getPrototypeOf(c).setObjectSize;
      c.setObjectSize = function () { return pon.call(c, n.l, n.t, n.r, n.b); };
      return true;
    },
    // Solo con funciones publicas: un margen igual en los 4 lados que quita el aire del fotograma. Vale contra muros; contra cajas se queda corto unos px.
    aproxima: function (n, cx, cy, mx, my) {
      const e = n.e, pf = n.pf, x = e.getDrawableX(), y = e.getDrawableY(), w = e.getWidth(), h = e.getHeight(); let alto = Infinity, bajo = -Infinity;
      const lado = function (caja, medio, c) { const k = Math.ceil((medio - 0.01) / c) * c; alto = Math.min(alto, k - caja); bajo = Math.max(bajo, k - c - caja); }; // el cuerpo necesita k px libres; la caja debe quedar entre k - c y k
      lado(cx - x, mx, pf.getCellWidth()); lado(x + w - cx, mx, pf.getCellWidth()); lado(cy - y, my, pf.getCellHeight()); lado(y + h - cy, my, pf.getCellHeight());
      const m = Math.max(alto - 0.5, bajo + 0.5); pf.setExtraBorder(m); // si no hay margen que valga para los 4 lados, manda no intentar lo imposible
      n.l = e.getX() - x + m; n.t = e.getY() - y + m; n.r = w - e.getX() + x + m; n.b = h - e.getY() + y + m;
    },
    // Algo solido en ese rectangulo alrededor de (x, y)? Misma prueba que _getNode del Pathfinding.
    choca: function (scene, n, x, y, l, t, r, b) {
      gdjs.PathfindingObstaclesManager.getManager(scene).getAllObstaclesAround(x, y, 2 * Math.max(n.pf.getCellWidth(), n.pf.getCellHeight()), OBS);
      for (let k = 0; k < OBS.length; k++) {
        if (!OBS[k].isImpassable()) continue;
        const o = OBS[k].owner, x0 = o.getDrawableX(), y0 = o.getDrawableY();
        if (x <= x0 - r || x >= x0 + o.getWidth() + l || y <= y0 - b || y >= y0 + o.getHeight() + t) continue;
        for (const h of o.getHitBoxesAround(x - l, y - t, x + r - 1, y + b - 1)) return true;
      }
      return false;
    },
    // Punto de la rejilla donde acabaria (x, y) si el objeto cabe ahi; si no, null. Devuelve siempre el mismo array.
    celda: function (scene, n, x, y) {
      N.huella(n);
      const pf = n.pf, cw = pf.getCellWidth(), ch = pf.getCellHeight(), ox = pf.getGridOffsetX(), oy = pf.getGridOffsetY();
      const nx = Math.round((x - ox) / cw) * cw + ox, ny = Math.round((y - oy) / ch) * ch + oy;
      if (N.choca(scene, n, nx, ny, n.l, n.t, n.r, n.b)) return null;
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

    // La ruta recien pedida roza (> 1 px) la esquina de un muro o de una caja en algun paso diagonal? El motor solo mira los extremos del paso.
    corta: function (scene, n) {
      const pf = n.pf;
      for (let k = 1; k < pf.getNodeCount(); k++) {
        const x0 = pf.getNodeX(k - 1), y0 = pf.getNodeY(k - 1), dx = pf.getNodeX(k) - x0, dy = pf.getNodeY(k) - y0;
        if (Math.abs(dx) > 1 && Math.abs(dy) > 1) for (let q = 0.25; q < 1; q += 0.25) if (N.choca(scene, n, x0 + dx * q, y0 + dy * q, n.cl - 1, n.ct - 1, n.cr - 1, n.cb - 1)) return true;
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
      const k = pf.getNextNodeIndex() + 1;
      if (!N.celda(scene, n, pf.getNextNodeX(), pf.getNextNodeY()) || (k < pf.getNodeCount() && !N.celda(scene, n, pf.getNodeX(k), pf.getNodeY(k)))) { // aparecio algo solido en los dos pasos siguientes: no entra (entre dos pensamientos puede pasar un nodo)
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
      if (pf.pathFound() && N.corta(scene, n)) { // la misma ruta en angulo recto (el muro lo empujaria a tirones y la caja la pisaria)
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
