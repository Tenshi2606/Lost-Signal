// Laboratorio de navegacion y de combate a distancia sin motor: ejecuta el lsNav, lsIA y registro REALES del proyecto en las 15 salas de laboratorio.py, sobre un modelo propio del Pathfinding,
// de los sprites (caja, mascara, giro, escala), del tilemap y del empuje de los muros, escrito a partir del codigo de GDevelop 5.6.289 (igual en 5.7.290 en lo que toca a rutas).
// Es una aproximacion: detecta fallos de logica y geometria, pero lo que vale es ver a los enemigos en GDevelop (Docs/12).
// Uso: node Herramientas/val/navegacion.js Lost_Signal_Extraction.json [--fps=60] [--publica] [--semilla=1] [--ronda=240]   (--publica = como si GDevelop no tuviera la funcion interna de los margenes exactos)
const fs = require("fs"), path = require("path"), assert = require("assert");
const ruta = process.argv[2], proj = JSON.parse(fs.readFileSync(ruta, "utf8")), FPS = +(process.argv.find(a => a.startsWith("--fps=")) || "--fps=60").slice(6);
let semilla = +(process.argv.find(a => a.startsWith("--semilla=")) || "--semilla=1").slice(10); Math.random = () => { semilla = (semilla + 0x6D2B79F5) | 0; let t = Math.imul(semilla ^ (semilla >>> 15), 1 | semilla); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; // azar con semilla: el mismo resultado cada vez
const DT = 1 / FPS, REC = Object.fromEntries(proj.resources.resources.map(r => [r.name, r.file]));
// ---------- variables ----------
const js = v => v.type === "structure" ? Object.fromEntries((v.children || []).map(c => [c.name, js(c)])) : v.type === "array" ? (v.children || []).map(js) : v.value;
class Var { constructor(p, k) { this.p = p; this.k = k; }
  getChild(n) { let x = this.p[this.k]; if (x === undefined || x === null || typeof x !== "object") x = this.p[this.k] = {}; if (x[n] === undefined) x[n] = {}; return new Var(x, n); }
  hasChild(n) { const x = this.p[this.k]; return !!x && typeof x === "object" && x[n] !== undefined; }
  getAllChildren() { const x = this.p[this.k]; return Object.fromEntries(Object.keys(x || {}).map(k => [k, new Var(x, k)])); }
  getAsNumber() { return Number(this.p[this.k]) || 0; } getAsString() { const x = this.p[this.k]; return typeof x === "object" ? "" : String(x); }
  setNumber(n) { this.p[this.k] = n; } setString(s) { this.p[this.k] = s; } add(n) { this.setNumber(this.getAsNumber() + n); }
  toJSObject() { return JSON.parse(JSON.stringify(this.p[this.k])); } fromJSObject(o) { this.p[this.k] = JSON.parse(JSON.stringify(o)); } }
const caja = vars => { const r = Object.fromEntries(vars.map(v => [v.name, js(v)])); return { r, get: n => new Var(r, n) }; };
const globales = caja(proj.variables), capa = proj.layouts.find(l => l.name === "Mapa_Nivel0"), DEF = {}; // de la escena solo se usan sus objetos (tilemap)
const SALAS = JSON.parse(require("child_process").execFileSync("python3", ["-I", path.join(__dirname, "laboratorio.py")], { encoding: "utf8" }));
for (const o of [...proj.objects, ...capa.objects]) DEF[o.name] = o;
const tamPNG = {}, tam = n => tamPNG[n] || (tamPNG[n] = (b => [b.readUInt32BE(16), b.readUInt32BE(20)])(fs.readFileSync(path.join(path.dirname(path.resolve(ruta)), REC[n]))));
// ---------- objetos ----------
let nid = 0;
class Obj {
  constructor(sc, name) { this.sc = sc; this.name = name; this.id = nid++; this.x = this.y = 0; this.s = 1; this.fl = false; this.v = caja(DEF[name].variables || []); this.angle = 0; if ((DEF[name].behaviors || []).some(b => b.name === "PathfindingObstacle")) this.obs = { imp: true, coste: 8, setImpassable(b) { this.imp = b; }, setCost(n) { this.coste = n; } }; this.anima(0);
    if ((DEF[name].behaviors || []).some(b => b.name === "Pathfinding")) this.pf = new Pathfinding(this); }
  anima(k) { const A = DEF[this.name].animations && DEF[this.name].animations[k], s = A && A.directions[0].sprites[0]; if (A) { this.an = A.name; this.nf = A.directions[0].sprites.length; this.fr = 0; }
    if (s) { const [w, h] = tam(s.image), m = s.hasCustomCollisionMask ? s.customCollisionMask[0] : [{ x: 0, y: 0 }, { x: w, y: h }];
      this.g = { w, h, ox: s.originPoint.x, oy: s.originPoint.y, cx: s.centerPoint.automatic ? w / 2 : s.centerPoint.x, cy: s.centerPoint.automatic ? h / 2 : s.centerPoint.y, m: [Math.min(...m.map(q => q.x)), Math.min(...m.map(q => q.y)), Math.max(...m.map(q => q.x)), Math.max(...m.map(q => q.y))] }; } }
  getAnimationName() { return this.an; } getAnimationFrameCount() { return this.nf; } setAnimationFrame(k) { this.fr = k; } getAnimationFrame() { return this.fr; } pauseAnimation() {}
  getVariables() { return this.v; } getName() { return this.name; } getX() { return this.x; } getY() { return this.y; } setX(x) { this.x = x; } setY(y) { this.y = y; } setPosition(x, y) { this.x = x; this.y = y; }
  getBehavior(n) { return n === "Pathfinding" ? this.pf || null : n === "PathfindingObstacle" ? this.obs || null : null; }
  setScale(s) { this.s = s; } isFlippedX() { return this.fl; } flipX(b) { this.fl = !!b; } getWidth() { return this.g.w * this.s; } getHeight() { return this.g.h * this.s; }
  getDrawableX() { const g = this.g; return this.fl ? this.x + (-g.ox - g.w + 2 * g.cx) * this.s : this.x - g.ox * this.s; } getDrawableY() { return this.y - this.g.oy * this.s; }
  getCenterXInScene() { return this.getDrawableX() + (this.fl ? this.g.w - this.g.cx : this.g.cx) * this.s; } getCenterYInScene() { return this.getDrawableY() + this.g.cy * this.s; }
  // Como en el motor (runtimeobject.ts): getAABB de un objeto sin girar = fotograma entero; la mascara solo sale por getHitBoxes.
  getAABB() { const x = this.getDrawableX(), y = this.getDrawableY(); return { min: [x, y], max: [x + this.getWidth(), y + this.getHeight()] }; }
  getHitBoxes() { const g = this.g, a = this.fl ? 2 * g.cx - g.m[2] : g.m[0], b = this.fl ? 2 * g.cx - g.m[0] : g.m[2], l = this.x + (a - g.ox) * this.s, r = this.x + (b - g.ox) * this.s, t = this.y + (g.m[1] - g.oy) * this.s, d = this.y + (g.m[3] - g.oy) * this.s; return [{ vertices: [[l, t], [r, t], [r, d], [l, d]] }]; }
  cuerpo() { const v = this.getHitBoxes()[0].vertices; return { min: v[0], max: v[2] }; }
  getHitBoxesAround() { return this.getHitBoxes(); } // un sprite devuelve todas sus mascaras, sin filtrar por zona
  deleteFromScene() { const a = this.sc.objs[this.name], i = a.indexOf(this); if (i >= 0) a.splice(i, 1); }
}
for (const m of ["setLayer", "setZOrder", "setCharacterSize", "setColor", "setAnimationName", "hide", "setFillColor", "setFillOpacity", "setOutlineSize", "drawCircle", "drawLineV2"]) Obj.prototype[m] = () => {};
Obj.prototype.setText = function (t) { this.text = t; };
const caja4 = c => { c.vertices = [c.min, [c.max[0], c.min[1]], c.max, [c.min[0], c.max[1]]]; return c; };
class Muros extends Obj { // Simple tilemap: solo devuelve los tiles que toca la zona
  constructor(sc, inst) { super(sc, "Colisiones"); this.x = inst.x; this.y = inst.y; this.t = JSON.parse(inst.stringProperties.find(s => s.name === "tilemap").value); this.f = this.t.layers[0].tiles; this.hit = new Set(DEF.Colisiones.content.tilesWithHitBox.split(",").map(Number)); }
  solido(c, r) { const t = (this.f[r] || [])[c]; return t !== undefined && t !== -1 && this.hit.has(t & 0x1FFFFFFF); }
  getWidth() { return this.t.dimX * 32; } getHeight() { return this.t.dimY * 32; } getDrawableX() { return this.x; } getDrawableY() { return this.y; }
  isCollidingWithPoint(x, y) { return this.solido(Math.floor((x - this.x) / 32), Math.floor((y - this.y) / 32)); }
  getHitBoxesAround(l, t, r, b) { const o = []; for (let j = Math.floor((t - this.y) / 32); j <= Math.floor((b - this.y) / 32); j++) for (let i = Math.floor((l - this.x) / 32); i <= Math.floor((r - this.x) / 32); i++) if (this.solido(i, j)) o.push(caja4({ min: [this.x + i * 32, this.y + j * 32], max: [this.x + i * 32 + 32, this.y + j * 32 + 32] })); return o; }
}
const MGR = { getAllObstaclesAround(x, y, r, res) { res.length = 0; for (const n of ["Colisiones", "Contenedor", "Puerta"]) for (const o of MGR.sc.getObjects(n)) { const a = o.getDrawableX(), b = o.getDrawableY(); if (a <= x + r && a + o.getWidth() >= x - r && b <= y + r && b + o.getHeight() >= y - r) res.push({ owner: o, isImpassable: () => !o.obs || o.obs.imp, getCost: () => o.obs ? o.obs.coste : 1 }); } } };
globalThis.gdjs = { PathfindingObstaclesManager: { getManager: () => MGR } };
class Buscador { setObjectSize(l, t, r, b) { Object.assign(this, { l, t, r, b }); return this; } }
// ---------- modelo del Pathfinding: A* de 8 direcciones sobre celdas donde cabe la caja + margen, tope de 50 x distancia, y avance por tramos ----------
class Pathfinding {
  constructor(e) { const b = DEF[e.name].behaviors.find(b => b.name === "Pathfinding"); Object.assign(this, { e, cw: b.cellWidth, ch: b.cellHeight, ox: b.gridOffsetX, oy: b.gridOffsetY, eb: b.extraBorder, ac: b.acceleration, max: b.maxSpeed, sp: 0, path: [], seg: 0, d: 0, tot: 0, fin: false, ok: false, ang: 0, diag: true }); if (!process.argv.includes("--publica")) this._searchContext = new Buscador(); }
  getCellWidth() { return this.cw; } getCellHeight() { return this.ch; } getGridOffsetX() { return this.ox; } getGridOffsetY() { return this.oy; } setGridOffsetX(v) { this.ox = v; } setGridOffsetY(v) { this.oy = v; } getExtraBorder() { return this.eb; } setExtraBorder(v) { this.eb = v; }
  setMaxSpeed(v) { this.max = Math.max(0, v); if (this.sp > this.max) this.sp = this.max; } getMaxSpeed() { return this.max; } getSpeed() { return this.sp; } getMovementAngle() { return this.ang; } pathFound() { return this.ok; } allowDiagonals(b) { this.diag = b; } destinationReached() { return this.fin; }
  getNodeCount() { return this.path.length; } getNodeX(i) { return this.path[i][0]; } getNodeY(i) { return this.path[i][1]; } getNextNodeIndex() { return Math.min(this.seg + 1, this.path.length - 1); }
  getNextNodeX() { return this.path.length ? this.path[this.getNextNodeIndex()][0] : 0; } getNextNodeY() { return this.path.length ? this.path[this.getNextNodeIndex()][1] : 0; }
  getLastNodeX() { return this.path.length < 2 ? 0 : this.path[Math.min(this.seg, this.path.length - 1)][0]; } getLastNodeY() { return this.path.length < 2 ? 0 : this.path[Math.min(this.seg, this.path.length - 1)][1]; }
  // null = no cabe; si no, lo que cuesta pisar la celda (un obstaculo que se puede pasar suma su coste)
  coste(i, j) { const e = this.e, x = i * this.cw + this.ox, y = j * this.ch + this.oy, { l, t, r, b } = this.bus, res = [];
    MGR.getAllObstaclesAround(x, y, 2 * Math.max(this.cw, this.ch), res);
    const toca = res.filter(({ owner: o }) => Math.floor((o.getDrawableX() - r - this.ox) / this.cw) < i && i < Math.ceil((o.getDrawableX() + o.getWidth() + l - this.ox) / this.cw) && Math.floor((o.getDrawableY() - b - this.oy) / this.ch) < j && j < Math.ceil((o.getDrawableY() + o.getHeight() + t - this.oy) / this.ch) && o.getHitBoxesAround(x - l, y - t, x + r - 1, y + b - 1).length);
    return toca.some(q => q.isImpassable()) ? null : toca.reduce((s, q) => s + q.getCost(), 0) || 1; }
  moveTo(sc, x, y) { const e = this.e, R = Math.round, L = e.x - e.getDrawableX(), A = e.y - e.getDrawableY(); this.bus = this._searchContext || new Buscador();
    this.bus.setObjectSize(L + this.eb, A + this.eb, e.getWidth() - L + this.eb, e.getHeight() - A + this.eb); const tx = R((x - this.ox) / this.cw), ty = R((y - this.oy) / this.ch), sx = R((e.x - this.ox) / this.cw), sy = R((e.y - this.oy) / this.ch);
    if (tx === sx && ty === sy) { this.path = [[e.x, e.y], [x, y]]; this.entra(0); this.ok = true; return; }
    const K = (i, j) => i + "," + j, h = (i, j) => this.diag ? Math.hypot(i - tx, j - ty) : Math.abs(i - tx) + Math.abs(j - ty), nodos = new Map([[K(sx, sy), { i: sx, j: sy, g: 0, w: 1, f: h(sx, sy), p: null }]]), ab = [nodos.get(K(sx, sy))]; let it = 0; const tope = h(sx, sy) * 50;
    while (ab.length) { if (it++ > tope) break; let m = 0; for (let k = 1; k < ab.length; k++) if (ab[k].f < ab[m].f) m = k; const n = ab.splice(m, 1)[0]; n.c = true;
      if (n.i === tx && n.j === ty) { this.path = []; for (let q = n; q; q = q.p) this.path.unshift([q.i * this.cw + this.ox, q.j * this.ch + this.oy]); this.path[0] = [e.x, e.y]; this.entra(0); this.ok = true; return; }
      for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { if ((!a && !b) || (a && b && !this.diag)) continue; const k = K(n.i + a, n.j + b); let q = nodos.get(k); if (!q) { q = { i: n.i + a, j: n.j + b, g: Infinity, w: this.coste(n.i + a, n.j + b) }; q.muro = q.w === null; nodos.set(k, q); } if (q.muro || q.c) continue;
        const g = n.g + Math.hypot(a, b) * (q.w + n.w) / 2; if (g < q.g) { if (q.g === Infinity) ab.push(q); q.g = g; q.f = g + h(q.i, q.j); q.p = n; } } }
    this.ok = false; }
  entra(s) { this.seg = s; if (s < this.path.length - 1) { const [a, b] = [this.path[s], this.path[s + 1]]; this.tot = Math.hypot(b[0] - a[0], b[1] - a[1]); this.d = 0; this.fin = false; this.ang = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI + 360) % 360; } else { this.fin = true; this.sp = 0; } }
  paso() { if (!this.path.length || this.fin) return; const v0 = this.sp; this.sp = Math.min(this.max, this.sp + this.ac * DT); this.d += (this.sp + v0) / 2 * DT; const q = this.tot - this.d; if (q <= 0) { this.entra(this.seg + 1); this.d = -q; }
    const a = this.path[this.seg], b = this.path[this.seg + 1]; if (b) { const k = this.d / this.tot; this.e.setPosition(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); } else this.e.setPosition(...this.path[this.path.length - 1]); }
}
// ---------- escena ----------
const svars = { r: { Laboratorio: SALAS.Laboratorio, EstadosGame: { Pausa: 0, Muerte: 0 } }, get: n => new Var(svars.r, n) }, juego = { getVariables: () => globales }, sc = { objs: {}, getGame: () => juego, getVariables: () => svars, getObjects: n => sc.objs[n] || (sc.objs[n] = []), createObject: n => { const o = new Obj(sc, n); sc.getObjects(n).push(o); return o; }, getTimeManager: () => ({ getElapsedTime: () => DT * 1000, getTimeFromStart: () => reloj }) };
let reloj = 0; MGR.sc = sc; sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: SALAS.W, dimY: SALAS.H, layers: [{ tiles: SALAS.Muros.map(f => f.map(m => m ? 8 : -1)) }] }) }] }));
for (const [x, y] of SALAS.Cajas) { const o = sc.createObject("Contenedor"); o.setPosition(x, y); o.setScale(16 / o.g.w); }
sc.createObject("Player").setPosition(-5000, -5000);
const bloque = marca => { let r; (function w(es) { for (const e of es) { const c = e.inlineCode && [].concat(e.inlineCode).join("\n"); if (c && c.startsWith(marca)) r = c; w(e.events || []); } })(proj.externalEvents.flatMap(x => x.events)); assert(r, "falta el bloque " + marca); return new Function("runtimeScene", r); };
const [ENE, NAV, IA] = ["// Sis_Enemigos: libreria", "// Navegacion de enemigos", "// IA de enemigos"].map(bloque), LAB = new Function("runtimeScene", fs.readFileSync(path.join(__dirname, "laboratorio.js"), "utf8")), nombres = Object.keys(globales.r.DatosGame.Enemigos);
const muros = sc.getObjects("Colisiones")[0], tabla = console.table; let filas; console.table = f => { filas = f; };
function empuja(e, muros) { // Colision con tilemap: SeparateFromObjects (por el eje mas corto, tile a tile)
  const b = e.cuerpo(); let mx = 0, my = 0;
  for (const h of muros.getHitBoxesAround(b.min[0], b.min[1], b.max[0], b.max[1])) { const a = [b.max[0] - h.min[0], h.max[0] - b.min[0], b.max[1] - h.min[1], h.max[1] - b.min[1]], m = Math.min(...a); if (m <= 0) continue; const q = a.indexOf(m), s = q % 2 ? m : -m; if (q < 2) { if (Math.abs(s) > Math.abs(mx)) mx = s; } else if (Math.abs(s) > Math.abs(my)) my = s; }
  if (mx || my) e.setPosition(e.x + mx, e.y + my);
}
const vecinos = {}; let ms = 0, n = 0, pico = 0;
for (let f = 0; f < 60 * FPS && !filas; f++) {
  reloj += DT * 1000;
  for (const k of nombres) for (const e of sc.getObjects(k)) e.pf.paso(); // el comportamiento mueve antes de los eventos
  const t0 = performance.now(); ENE(sc); NAV(sc); IA(sc); const t = performance.now() - t0; ms += t; n++; pico = Math.max(pico, t);
  for (const k of nombres) for (const e of sc.getObjects(k)) {
    e.v.get("Estado").getChild("Inicializado").setNumber(1);
    empuja(e, muros);
  }
  LAB(sc);
}
console.table = tabla; assert(filas, "el laboratorio no termino"); console.table(filas);
console.log("IA completa: " + (ms / n).toFixed(3) + " ms/fotograma, pico " + pico.toFixed(1) + " ms (Node, no el motor)");
const mal = filas.filter(f => !f.ok); assert.equal(filas.length, 15); 
if (mal.length) { console.log("MAL: " + mal.map(f => f.sala).join(" | ")); process.exit(1); }

// ---------- Combate a distancia: un robot de cada tipo contra un jugador quieto, en una sala con un muro corto y dos cajas ----------
const W = 24, H = 20, borde = (i, j) => !i || !j || i === W - 1 || j === H - 1, res = [];
for (const tipo of nombres.filter(k => globales.r.DatosGame.Enemigos[k].Combate.Tipo === "arma")) {
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: W, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: W }, (_, i) => borde(i, j) || (i === 13 && j > 4 && j < 9) ? 8 : -1)) }] }) }] }));
  for (const [x, y] of [[416, 400], [560, 200]]) { const o = sc.createObject("Contenedor"); o.setPosition(x, y); }
  const pl = sc.createObject("Player"), e = sc.createObject(tipo), N = juego.lsNav; pl.setPosition(250, 320); e.setPosition(520, 420); juego.lsEnemigos.preparar(sc, e, tipo, false);
  const v = e.v, a = n => v.get("IA").getChild(n), arma = e.lsArmado = { recarga: false }, r = { tipo, dispara: 0, tapado: 0, cubierto: 0, sitios: 0, dist: 0 }; let quieto = null, n = 0;
  v.get("Estado").getChild("Inicializado").setNumber(1); a("Estado").setString("persigue");
  for (let f = 0; f < 60 * FPS; f++) {
    reloj += DT * 1000; arma.recarga = f % (8 * FPS) > 6 * FPS; e.pf.paso(); NAV(sc); IA(sc); empuja(e, sc.getObjects("Colisiones")[0]);
    const h = e.cuerpo(), libre = N.recta(sc, e.getCenterXInScene(), e.getCenterYInScene(), pl.getCenterXInScene(), pl.getCenterYInScene(), 2) > 1; assert(!muroToca(h), tipo + " dentro de un muro");
    if (a("Ataca").getAsNumber() === 1) { r.dispara += DT; if (!libre) r.tapado += DT; r.dist += Math.hypot(e.x - pl.x, e.y - pl.y); n++; }
    if (!libre) r.cubierto += DT;
    if (e.pf.getSpeed() < 1) { if (!quieto || Math.hypot(e.x - quieto[0], e.y - quieto[1]) > 24) { quieto = [e.x, e.y]; r.sitios++; } }
  }
  r.dist = Math.round(r.dist / n); for (const k of ["dispara", "tapado", "cubierto"]) r[k] = +r[k].toFixed(1); res.push(r);
}
function muroToca(b) { return sc.getObjects("Colisiones")[0].getHitBoxesAround(b.min[0] + 2, b.min[1] + 2, b.max[0] - 2, b.max[1] - 2).length > 0; }
console.table(res); const de = t => res.find(r => r.tipo === t);
for (const r of res) { const S = globales.r.DatosGame.Enemigos[r.tipo].Combate.Distancia; assert(r.dispara > 10, r.tipo + " casi no dispara"); assert(r.tapado < 1, r.tipo + " dispara con la bala tapada"); assert(r.dist > S.Minima * 0.7 && r.dist < S.Ataque, r.tipo + " fuera de su distancia"); }
if (de("RobotGuardia") && de("RobotEscopeta")) { assert(de("RobotGuardia").cubierto > 5, "el prudente usa coberturas"); assert(de("RobotGuardia").cubierto > de("RobotEscopeta").cubierto, "el agresivo se cubre menos"); }

// ---------- Puertas (lsPuertas, Docs/27): dos salas unidas solo por una puerta cerrada y el jugador, con ruido, al otro lado ----------
const PU = bloque("// Puertas (Sis_Puertas"), puertas = [];
juego.lsMapa = { estado: () => new Var(svars.r, "MapaPrueba") }; globales.r.Expedicion.Estado = "EnCurso"; // lo que le hace falta de los demas sistemas
for (const [tipo, puerta] of [["RobotGuardia", "Metal"], ["SkornBruto", "Madera"], ["Skorn", "Madera"], ["RobotGuardia", "Blindada"], ["SkornBruto", "Blindada"]]) for (const H of [true, false]) {
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; svars.r.MapaPrueba = {}; sc.lsExpedicion = {};
  const N0 = 21, muro = (i, j) => !i || !j || i === N0 - 1 || j === N0 - 1 || (H ? j === 10 && i !== 9 && i !== 10 : i === 10 && j !== 9 && j !== 10);
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: N0, dimY: N0, layers: [{ tiles: Array.from({ length: N0 }, (_, j) => Array.from({ length: N0 }, (_, i) => muro(i, j) ? 8 : -1)) }] }) }] }));
  const d = sc.createObject("Puerta"), k = DEF.Puerta.animations.findIndex(a => a.name === puerta + (H ? "_H" : "_V")); d.anima(k); d.setPosition(...(H ? [288, 320] : [320, 288]));
  const pl = sc.createObject("Player"), e = sc.createObject(tipo), N = juego.lsNav; pl.separateFromObjects = () => {}; pl.setPosition(...(H ? [320, 440] : [440, 320])); e.setPosition(...(H ? [320, 220] : [220, 320])); juego.lsEnemigos.preparar(sc, e, tipo, false);
  e.v.get("Estado").getChild("Inicializado").setNumber(1); e.lsArmado = { recarga: false }; let q = null, t = 0;
  for (let f = 0; f < 14 * FPS; f++) {
    reloj += DT * 1000; if (f % (4 * FPS) === 1) juego.lsIA.ruido(sc, pl.x, pl.y, 0, 2000); // te oye
    e.pf.paso(); ENE(sc); NAV(sc); PU(sc); IA(sc); empuja(e, sc.getObjects("Colisiones")[0]); q = juego.lsPuertas.lista(sc)[0]; const c = e.cuerpo();
    if (q.tapa) { assert(!juego.lsEnemigos.despejado(sc, e.x, e.y, pl.x, pl.y), "una puerta cerrada tapa la vista"); assert(!(c.max[0] > q.l + 1 && c.min[0] < q.r - 1 && c.max[1] > q.a + 1 && c.min[1] < q.b - 1), tipo + " atraviesa la puerta cerrada " + puerta); }
    if (!q.tapa) { t = f * DT; break; } // quien lleva arma no cruza si ya te tiene a tiro
  }
  puertas.push({ tipo, puerta: d.an, pasa: t > 0, segundos: +t.toFixed(1), abierta: q.abierta, rota: q.rota });
}
console.table(puertas);
for (const r of puertas) { const E = globales.r.DatosGame.Enemigos[r.tipo].IA.Puertas, D = globales.r.DatosGame.Puertas[r.puerta.slice(0, -2)], debe = E === "abre" ? D.Robots === 1 : E === "rompe" && D.Vida > 0; assert.equal(r.pasa, debe, r.tipo + " ante " + r.puerta); assert.equal(r.rota, debe && E === "rompe"); }

// ---------- Alarma del Explorador (IA.Alarma): te ve, guarda la distancia, y los que estan tras un muro acuden ----------
{ sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; const vfx = [], dt = globales.r.DatosGame.Enemigos.Explorador.Combate.Distancia; juego.lsFx = { crear: (s, id) => vfx.push(id), rastro() {} };
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: W, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: W }, (_, i) => borde(i, j) || (i === 13 && j > 3) ? 8 : -1)) }] }) }] }));
  const pl = sc.createObject("Player"), pon = (t, x, y) => { const e = sc.createObject(t); e.setPosition(x, y); juego.lsEnemigos.preparar(sc, e, t, false); e.v.get("Estado").getChild("Inicializado").setNumber(1); return e; }, est = e => e.v.get("IA").getChild("Estado").getAsString();
  pl.setPosition(120, 320); const x = pon("Explorador", 340, 320), k = pon("Skorn", 600, 520), v = pon("RobotGuardia", 640, 420); v.lsArmado = { recarga: false }; x.v.get("Colocacion").getChild("Mirada").setNumber(180); let acude = [0, 0], cerca = 1e9;
  for (let f = 0; f < 14 * FPS; f++) { reloj += DT * 1000; for (const e of [x, k, v]) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of [x, k, v]) empuja(e, sc.getObjects("Colisiones")[0]); if (f > 8 * FPS) cerca = Math.min(cerca, Math.hypot(x.x - pl.x, x.y - pl.y)); [k, v].forEach((e, i) => { if (vfx.length && est(e) !== "guardia" && est(e) !== "alerta") acude[i] = 1; }); }
  console.log("Explorador: alarmas " + vfx.length + ", acuden " + acude + ", a " + Math.round(cerca) + " px como poco"); assert(vfx.length >= 2 && vfx.length <= 4 && vfx.every(q => q === "Alarma"), "da la alarma cada IA.Alarma.Cada s"); assert.deepEqual(acude, [1, 1], "los de detras del muro acuden"); assert(cerca > dt.Minima * 0.6, "guarda la distancia"); }

// ---------- Patrullas (lsPatrullas): los mapas de verdad, con sus muros, cajas, puertas y rutas, y el jugador escondido en una entrada ----------
const PAT = bloque("// Patrullas (Sis_Enemigos"), rondas = [];
for (const [mid, md] of Object.entries(globales.r.DatosGame.Mapas)) { const c = md.Patrullas, L = proj.layouts.find(l => l.name === md.Escena); if (!c) continue;
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; svars.r.MapaPrueba = {}; sc.lsExpedicion = {}; globales.r.Expedicion.MapaActual = mid; sc.lsSeguidos = []; juego.lsMapa = { estado: () => new Var(svars.r, "MapaPrueba"), log() {}, seguir: (s, e, id) => s.lsSeguidos.push({ o: e, id }) };
  const N = juego.lsNav; sc.getObjects("Colisiones").push(new Muros(sc, L.instances.find(i => i.name === "Colisiones")));
  for (const i of L.instances) if (["Contenedor", "Puerta", "PuntoPatrulla"].includes(i.name)) { const o = sc.createObject(i.name), a = (i.numberProperties.find(q => q.name === "animation") || {}).value; if (a !== undefined) o.anima(a); o.setPosition(i.x, i.y); for (const v of i.initialVariables) o.v.r[v.name] = js(v); }
  const ap = L.instances.find(i => i.name === "PuntoAparicion"), pl = sc.createObject("Player"); pl.separateFromObjects = () => {}; pl.setPosition(ap.x, ap.y); const vivos = () => nombres.flatMap(k => sc.getObjects(k)), visto = {}, SEG = +(process.argv.find(a => a.startsWith("--ronda=")) || "--ronda=240").slice(8); let max = 0, muro = 0, ms = 0;
  for (let f = 0; f < SEG * FPS; f++) { reloj += DT * 1000; for (const e of vivos()) e.pf.paso(); const t0 = performance.now(); ENE(sc); NAV(sc); PU(sc); PAT(sc); IA(sc); ms += performance.now() - t0; pl.setPosition(ap.x, ap.y);
    for (const e of vivos()) { e.v.get("Estado").getChild("Inicializado").setNumber(1); e.v.get("Estado").getChild("SpawnAnimacion").setNumber(0); if (!e.lsArmado) e.lsArmado = { recarga: false }; empuja(e, sc.getObjects("Colisiones")[0]); }
    const G = sc.lsPat.grupos; for (const k of Object.keys(G)) { const q = visto[k] || (visto[k] = { ruta: G[k].ruta, puntos: new Set(), n: G[k].m.length, sep: [] }); q.puntos.add(G[k].iR); if (f % FPS === 0) q.sep.push(Math.max(...G[k].m.map(e => Math.hypot(e.x - G[k].m[0].x, e.y - G[k].m[0].y)))); } max = Math.max(max, Object.keys(G).length);
    if (f === Math.round(20 * FPS)) for (const e of sc.lsPat.grupos[1].m) { e.v.get("Estado").getChild("Muriendo").setNumber(1); e.deleteFromScene(); } } // el primer grupo cae: tiene que salir otro
  for (const [k, q] of Object.entries(visto)) rondas.push({ mapa: mid, grupo: k, ruta: q.ruta, son: q.n, puntos: q.puntos.size, juntos: Math.round(q.sep.sort((a, b) => a - b)[q.sep.length >> 1]) });
  console.log(mid + ": hasta " + max + " grupos, " + (ms / SEG / FPS).toFixed(2) + " ms/fotograma"); assert(max <= c.Max, "no pasa de Max"); assert(Object.keys(visto).length > c.Inicio, "se reponen"); }
console.table(rondas); for (const r of rondas) if (r.grupo > 1 && r.grupo <= 3) assert(r.puntos >= 3, r.mapa + " grupo " + r.grupo + " no recorre su ruta"), assert(r.juntos < 160, r.mapa + " grupo " + r.grupo + " no va junto");
console.log("LABORATORIO OK (modelo, no motor)");
