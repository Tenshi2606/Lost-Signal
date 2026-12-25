// Laboratorio de navegacion y de combate a distancia sin motor: ejecuta el lsNav, lsIA y registro REALES del proyecto en las 15 salas de laboratorio.py, sobre un modelo propio del Pathfinding,
// de los sprites (caja, mascara, giro, escala), del tilemap y del empuje de los muros, escrito a partir del codigo de GDevelop 5.6.289 (igual en 5.7.290 en lo que toca a rutas).
// Es una aproximacion: detecta fallos de logica y geometria, pero lo que vale es ver a los enemigos en GDevelop (Docs/12).
// Uso: node Herramientas/val/navegacion.js Lost_Signal_Extraction.json [--fps=60] [--publica] [--semilla=1] [--ronda=240]   (--publica = como si GDevelop no tuviera la funcion interna de los margenes exactos)
const fs = require("fs"), path = require("path"), assert = require("assert");
const ruta = process.argv[2], proj = require("./junta.js")(JSON.parse(fs.readFileSync(ruta, "utf8"))), FPS = +(process.argv.find(a => a.startsWith("--fps=")) || "--fps=60").slice(6);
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
  constructor(sc, name) { this.sc = sc; this.name = name; this.id = nid++; this.x = this.y = 0; this.s = 1; this.fl = false; this.v = caja(DEF[name].variables || []); this.angle = 0; if (DEF[name].type === "PrimitiveDrawing::Drawer") this.drawRectangle = () => {}; if ((DEF[name].behaviors || []).some(b => b.name === "PathfindingObstacle")) this.obs = { imp: true, coste: 8, setImpassable(b) { this.imp = b; }, setCost(n) { this.coste = n; } }; this.anima(0);
    if ((DEF[name].behaviors || []).some(b => b.name === "Pathfinding")) this.pf = new Pathfinding(this); }
  anima(k) { const A = DEF[this.name].animations && DEF[this.name].animations[k], s = A && A.directions[0].sprites[0]; if (A) { this.an = A.name; this.nf = A.directions[0].sprites.length; this.fr = 0; }
    if (s) { const [w, h] = tam(s.image), m = s.hasCustomCollisionMask ? s.customCollisionMask[0] : [{ x: 0, y: 0 }, { x: w, y: h }];
      this.g = { w, h, ox: s.originPoint.x, oy: s.originPoint.y, cx: s.centerPoint.automatic ? w / 2 : s.centerPoint.x, cy: s.centerPoint.automatic ? h / 2 : s.centerPoint.y, m: [Math.min(...m.map(q => q.x)), Math.min(...m.map(q => q.y)), Math.max(...m.map(q => q.x)), Math.max(...m.map(q => q.y))] }; } }
  getAnimationName() { return this.an; } getAnimationFrameCount() { return this.nf; } setAnimationFrame(k) { this.fr = k; } getAnimationFrame() { return this.fr; } pauseAnimation() {}
  getVariables() { return this.v; } getRuntimeScene() { return this.sc; } getName() { return this.name; } getX() { return this.x; } getY() { return this.y; } setX(x) { this.x = x; } setY(y) { this.y = y; } setPosition(x, y) { this.x = x; this.y = y; }
  getBehavior(n) { return n === "Pathfinding" ? this.pf || null : n === "PathfindingObstacle" ? this.obs || null : null; }
  setScale(s) { this.s = s; } isFlippedX() { return this.fl; } flipX(b) { this.fl = !!b; } getWidth() { return this.g.w * this.s; } getHeight() { return this.g.h * this.s; }
  getDrawableX() { const g = this.g; return this.fl ? this.x + (-g.ox - g.w + 2 * g.cx) * this.s : this.x - g.ox * this.s; } getDrawableY() { return this.y - this.g.oy * this.s; }
  getCenterXInScene() { return this.getDrawableX() + (this.fl ? this.g.w - this.g.cx : this.g.cx) * this.s; } getCenterYInScene() { return this.getDrawableY() + this.g.cy * this.s; }
  // Como en el motor (runtimeobject.ts): getAABB de un objeto sin girar = fotograma entero; la mascara solo sale por getHitBoxes.
  getAABB() { const x = this.getDrawableX(), y = this.getDrawableY(); return { min: [x, y], max: [x + this.getWidth(), y + this.getHeight()] }; }
  getHitBoxes() { const g = this.g, a = this.fl ? 2 * g.cx - g.m[2] : g.m[0], b = this.fl ? 2 * g.cx - g.m[0] : g.m[2], l = this.x + (a - g.ox) * this.s, r = this.x + (b - g.ox) * this.s, t = this.y + (g.m[1] - g.oy) * this.s, d = this.y + (g.m[3] - g.oy) * this.s; return [{ vertices: [[l, t], [r, t], [r, d], [l, d]] }]; }
  cuerpo() { const v = this.getHitBoxes()[0].vertices; return { min: v[0], max: v[2] }; }
  getHitBoxesAround() { return this.getHitBoxes(); } // un sprite devuelve todas sus mascaras, sin filtrar por zona
  getLayer() { return ""; } getZOrder() { return 0; }
  deleteFromScene() { const a = this.sc.objs[this.name], i = a.indexOf(this); if (i >= 0) a.splice(i, 1); }
}
for (const m of ["setLayer", "setZOrder", "setCharacterSize", "setColor", "setAnimationName", "hide", "setFillColor", "setFillOpacity", "setOutlineSize", "setOutlineColor", "setOutlineOpacity", "beginFillPath", "drawPathLineTo", "endFillPath", "drawCircle", "drawLineV2"]) Obj.prototype[m] = () => {};
Obj.prototype.setText = function (t) { this.text = t; };
const caja4 = c => { c.vertices = [c.min, [c.max[0], c.min[1]], c.max, [c.min[0], c.max[1]]]; return c; };
class Muros extends Obj { // Simple tilemap: solo devuelve los tiles que toca la zona
  constructor(sc, inst) { super(sc, "Colisiones"); this.sp = inst.stringProperties; this.x = inst.x; this.y = inst.y; this.t = JSON.parse(inst.stringProperties.find(s => s.name === "tilemap").value); this.f = this.t.layers[0].tiles; this.hit = new Set(DEF.Colisiones.content.tilesWithHitBox.split(",").map(Number)); }
  solido(c, r) { const t = (this.f[r] || [])[c]; return t !== undefined && t !== -1 && this.hit.has(t & 0x1FFFFFFF); }
  getWidth() { return this.t.dimX * 32; } getHeight() { return this.t.dimY * 32; } getDrawableX() { return this.x; } getDrawableY() { return this.y; }
  getStringProperties() { return this.sp; } getCenterXInScene() { return this.x + this.getWidth() / 2; } getCenterYInScene() { return this.y + this.getHeight() / 2; }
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
  setMaxSpeed(v) { this.max = Math.max(0, v); if (this.sp > this.max) this.sp = this.max; } getMaxSpeed() { return this.max; } getAcceleration() { return this.ac; } setAcceleration(v) { this.ac = v; } getSpeed() { return this.sp; } getMovementAngle() { return this.ang; } pathFound() { return this.ok; } allowDiagonals(b) { this.diag = b; } destinationReached() { return this.fin; }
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
let reloj = 0; MGR.sc = sc; sc.getAdhocListOfAllInstances = () => Object.values(sc.objs).flat(); sc.createObjectsFrom = l => l.forEach(d => { assert.equal(d.name, "Colisiones"); sc.getObjects(d.name).push(new Muros(sc, d)); }); sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: SALAS.W, dimY: SALAS.H, layers: [{ tiles: SALAS.Muros.map(f => f.map(m => m ? 8 : -1)) }] }) }] }));
for (const [x, y] of SALAS.Cajas) { const o = sc.createObject("Contenedor"); o.setPosition(x, y); o.setScale(16 / o.g.w); }
sc.createObject("Player").setPosition(-5000, -5000);
const bloque = marca => { let r; (function w(es) { for (const e of es) { const c = e.inlineCode && [].concat(e.inlineCode).join("\n"); if (c && c.startsWith(marca)) r = c; w(e.events || []); } })(proj.externalEvents.flatMap(x => x.events)); assert(r, "falta el bloque " + marca); return new Function("runtimeScene", r); };
bloque("// Base comun (Sis_Base")(sc); const BUC = bloque("// Mapas sin fin (Sis_Nivel");
const [ENE, NAV, IA1, ATQ] = ["// Sis_Enemigos: libreria", "// Navegacion de enemigos", "// IA de enemigos", "// Ataques de jefe"].map(bloque), IA = s => { IA1(s); ATQ(s); }, LAB = new Function("runtimeScene", fs.readFileSync(path.join(__dirname, "laboratorio.js"), "utf8")), nombres = Object.keys(globales.r.DatosGame.Enemigos);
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
const mano = () => ({ recarga: false, rafagas: 0, raf: 1, apunta: 0, a: { Rafaga: 1 } }); // lo que la IA mira de lsArmado
const W = 24, H = 20, borde = (i, j) => !i || !j || i === W - 1 || j === H - 1, res = [];
for (const tipo of nombres.filter(k => globales.r.DatosGame.Enemigos[k].Combate.Tipo === "arma")) {
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: W, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: W }, (_, i) => borde(i, j) || (i === 13 && j > 4 && j < 9) ? 8 : -1)) }] }) }] }));
  for (const [x, y] of [[416, 400], [560, 200]]) { const o = sc.createObject("Contenedor"); o.setPosition(x, y); }
  const pl = sc.createObject("Player"), e = sc.createObject(tipo), N = juego.lsNav; pl.setPosition(250, 320); e.setPosition(520, 420); juego.lsEnemigos.preparar(sc, e, tipo, false);
  const v = e.v, a = n => v.get("IA").getChild(n), arma = e.lsArmado = mano(), r = { tipo, dispara: 0, tapado: 0, cubierto: 0, sitios: 0, asoma: 0, saltos: 0, recarga: 0, alDescubierto: 0, lejos: 0, dist: 0 }; let quieto = null, n = 0, tr = 0, antes = null, sal = null;
  v.get("Estado").getChild("Inicializado").setNumber(1); a("Estado").setString("persigue");
  for (let f = 0; f < 60 * FPS; f++) {
    reloj += DT * 1000; arma.recarga = f % (8 * FPS) > 6 * FPS; e.pf.paso(); NAV(sc); IA(sc); empuja(e, sc.getObjects("Colisiones")[0]);
    const h = e.cuerpo(), libre = N.recta(sc, e.getCenterXInScene(), e.getCenterYInScene(), pl.getCenterXInScene(), pl.getCenterYInScene(), 2) > 1; assert(!muroToca(h), tipo + " dentro de un muro");
    if (a("Ataca").getAsNumber() === 1) { r.dispara += DT; if (!libre) r.tapado += DT; r.dist += Math.hypot(e.x - pl.x, e.y - pl.y); n++; }
    if (!libre) r.cubierto += DT;
    if (arma.recarga) { r.recarga += DT; if (libre) r.alDescubierto += DT; r.lejos += Math.hypot(e.x - pl.x, e.y - pl.y) * DT; }
    if (a("Ataca").getAsNumber() === 1 && !arma.recarga && (tr += DT) > 1) { tr = 0; arma.rafagas++; } // una rafaga por segundo a tiro
    { const t = e.lsIA && e.lsIA.tac, fase = t ? t.fase : ""; if (fase === "cubierto" && antes !== "cubierto" && !arma.recarga) r.asoma++; antes = fase; if (e.lsIA && e.lsIA.salto && !sal && e.lsIA.estela) r.saltos++; sal = e.lsIA && e.lsIA.salto; }
    if (e.pf.getSpeed() < 1) { if (!quieto || Math.hypot(e.x - quieto[0], e.y - quieto[1]) > 24) { quieto = [e.x, e.y]; r.sitios++; } }
  }
  r.dist = Math.round(r.dist / n); r.lejos = Math.round(r.lejos / r.recarga); for (const k of ["dispara", "tapado", "cubierto", "recarga", "alDescubierto"]) r[k] = +r[k].toFixed(1); res.push(r);
}
function muroToca(b) { return sc.getObjects("Colisiones")[0].getHitBoxesAround(b.min[0] + 2, b.min[1] + 2, b.max[0] - 2, b.max[1] - 2).length > 0; }
console.table(res); const de = t => res.find(r => r.tipo === t);
for (const r of res) { const S = globales.r.DatosGame.Enemigos[r.tipo].Combate.Distancia; assert(r.dispara > 10, r.tipo + " casi no dispara"); assert(r.tapado < 1, r.tipo + " dispara con la bala tapada"); assert(r.dist > S.Minima * 0.7 && r.dist < S.Ataque, r.tipo + " fuera de su distancia"); }
if (de("RobotGuardia") && de("RobotEscopeta")) { assert(de("RobotGuardia").cubierto > 5, "el prudente usa coberturas"); assert(de("RobotGuardia").cubierto > de("RobotEscopeta").cubierto, "el agresivo se cubre menos"); }

for (const r of res) { const I = globales.r.DatosGame.Enemigos[r.tipo].IA, T = I.Tactica; if (T.Agresividad < 1) assert(r.alDescubierto < r.recarga * 0.5 || r.lejos > r.dist * 1.25, r.tipo + " recarga a la vista y sin apartarse"); if (T.Asoma) assert(r.asoma > 4, r.tipo + " no se asoma: " + r.asoma); assert(I.Dash ? r.saltos >= Math.min(8, 14 / I.Dash.Cada) : r.saltos === 0, r.tipo + " impulsos " + r.saltos); }

// ---------- Puertas (lsPuertas, Docs/27): dos salas unidas solo por una puerta cerrada y el jugador, con ruido, al otro lado ----------
const PU = bloque("// Puertas (Sis_Puertas"), puertas = []; globales.r.DatosGame.Puertas.Madera.Abierta = 0; // aqui se prueba cerrada (de serie, parte empieza abierta)
juego.lsMapa = { estado: () => new Var(svars.r, "MapaPrueba") }; globales.r.Expedicion.Estado = "EnCurso"; // lo que le hace falta de los demas sistemas
for (const [tipo, puerta] of [["RobotGuardia", "Metal"], ["SkornBruto", "Madera"], ["Skorn", "Madera"], ["RobotGuardia", "Blindada"], ["SkornBruto", "Blindada"]]) for (const H of [true, false]) {
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; svars.r.MapaPrueba = {}; sc.lsExpedicion = {};
  const N0 = 21, muro = (i, j) => !i || !j || i === N0 - 1 || j === N0 - 1 || (H ? j === 10 && i !== 9 && i !== 10 : i === 10 && j !== 9 && j !== 10);
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: N0, dimY: N0, layers: [{ tiles: Array.from({ length: N0 }, (_, j) => Array.from({ length: N0 }, (_, i) => muro(i, j) ? 8 : -1)) }] }) }] }));
  const d = sc.createObject("Puerta"), k = DEF.Puerta.animations.findIndex(a => a.name === puerta + (H ? "_H" : "_V")); d.anima(k); d.setPosition(...(H ? [288, 320] : [320, 288]));
  const pl = sc.createObject("Player"), e = sc.createObject(tipo), N = juego.lsNav; pl.separateFromObjects = () => {}; pl.setPosition(...(H ? [320, 440] : [440, 320])); e.setPosition(...(H ? [320, 220] : [220, 320])); juego.lsEnemigos.preparar(sc, e, tipo, false);
  e.v.get("Estado").getChild("Inicializado").setNumber(1); e.lsArmado = mano(); let q = null, t = 0;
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
  pl.setPosition(120, 320); const x = pon("Explorador", 340, 320), k = pon("Skorn", 600, 520), v = pon("RobotGuardia", 640, 420); v.lsArmado = mano(); x.v.get("Colocacion").getChild("Mirada").setNumber(180); let acude = [0, 0], cerca = 1e9;
  for (let f = 0; f < 14 * FPS; f++) { reloj += DT * 1000; for (const e of [x, k, v]) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of [x, k, v]) empuja(e, sc.getObjects("Colisiones")[0]); if (f > 8 * FPS) cerca = Math.min(cerca, Math.hypot(x.x - pl.x, x.y - pl.y)); [k, v].forEach((e, i) => { if (vfx.length && est(e) !== "guardia" && est(e) !== "alerta") acude[i] = 1; }); }
  console.log("Explorador: alarmas " + vfx.length + ", acuden " + acude + ", a " + Math.round(cerca) + " px como poco"); assert(vfx.length >= 1 && vfx.length <= 4 && vfx.every(q => q === "Alarma"), "da la alarma (y otra cada IA.Alarma.Cada s mientras te vea)"); assert.deepEqual(acude, [1, 1], "los de detras del muro acuden"); assert(cerca > dt.Preferida, "huye de ti"); }

// ---------- Maniobras (lsIA v10): zigzag, rodear en grupo y esquivar balas ----------
{ const sala = () => { sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
    sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: W, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: W }, (_, i) => borde(i, j) ? 8 : -1)) }] }) }] })); const pl = sc.createObject("Player"); pl.setPosition(120, 320); return pl; };
  const pon = (t, x, y) => { const e = sc.createObject(t); e.setPosition(x, y); juego.lsEnemigos.preparar(sc, e, t, false); e.v.get("Estado").getChild("Inicializado").setNumber(1); e.v.get("IA").getChild("Estado").setString("persigue"); e.lsArmado = mano(); return e; };
  const anda = (es, seg, cada) => { for (let f = 0; f < seg * FPS; f++) { reloj += DT * 1000; for (const e of es) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of es) { empuja(e, sc.getObjects("Colisiones")[0]); assert(!muroToca(e.cuerpo()), "maniobra dentro de un muro"); } if (cada(f) === false) return f * DT; } return Infinity; };
  const E = globales.r.DatosGame.Enemigos, r = {};
  for (const con of [1, 0]) { const Z = E.Skorn.IA.Zigzag; if (!con) delete E.Skorn.IA.Zigzag; const pl = sala(), e = pon("Skorn", 640, 320); let dy = [320, 320]; r["zigzag" + con] = +anda([e], 20, () => { dy = [Math.min(dy[0], e.y), Math.max(dy[1], e.y)]; return Math.hypot(e.x - pl.x, e.y - pl.y) > 40; }).toFixed(1); r["ancho" + con] = Math.round(dy[1] - dy[0]); E.Skorn.IA.Zigzag = Z; }
  { const pl = sala(); pl.setPosition(384, 320); const es = [pon("Skorn", 640, 300), pon("Skorn", 660, 340), pon("Skorn", 690, 320)], a = []; anda(es, 14, () => { es.forEach((e, i) => { if (a[i] === undefined && Math.hypot(e.x - pl.x, e.y - pl.y) < 70) a[i] = Math.atan2(e.y - pl.y, e.x - pl.x) * 180 / Math.PI; }); return a.filter(q => q !== undefined).length < 3; });
    assert.equal(a.filter(q => q !== undefined).length, 3, "los tres llegan"); r.abanico = Math.round(Math.max(...a) - Math.min(...a)); }
  { // Francotirador (EST-76): si te echas encima se aparta, y al perderte vigila donde te vio en vez de ir a buscarte
    const S = E.RobotTirador.Combate.Distancia, lejos = (e, pl) => Math.hypot(e.x - pl.x, e.y - pl.y), pl = sala(); pl.setPosition(300, 320); const e = pon("RobotTirador", 360, 320); let t = 0; anda([e], 6, f => { t = f * DT; return lejos(e, pl) < S.Minima; }); r.aparta = +t.toFixed(1); assert(t < 3, "se aparta de ti");
    pl.setPosition(100, 320); e.setPosition(380, 320); anda([e], 1, () => true); const M = juego.lsEnemigos.despejado; juego.lsEnemigos.despejado = (s, a, b, c, d, p) => Math.hypot(c - pl.getCenterXInScene(), d - pl.getCenterYInScene()) > 1 && M.call(juego.lsEnemigos, s, a, b, c, d, p); let cerca = 1e9; anda([e], E.RobotTirador.IA.Tactica.Vigila - 0.5, () => { cerca = Math.min(cerca, lejos(e, pl)); }); assert.equal(e.v.get("IA").getChild("Estado").getAsString(), "busca"); juego.lsEnemigos.despejado = M; r.vigila = Math.round(cerca); assert(cerca > S.Minima, "no va a por ti"); }
  { // Retirada (EST-78): malherido se tapa, se cura una vez con lo suyo y vuelve; si le dan mientras tanto se corta sin gastarlo; a descubierto y sin donde ir, pelea
    const I0 = juego.lsInv, muro = () => { sc.getObjects("Colisiones")[0].deleteFromScene(); sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: W, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: W }, (_, i) => borde(i, j) || (i === 13 && j > 7 && j < 12) ? 8 : -1)) }] }) }] })); };
    juego.lsInv = { def: id => globales.r.DatosGame.Items[id], statsArma: () => ({}), ajustes: () => ({}), dentroTope: () => true }; const vida = e => e.v.get("Stats").getChild("VidaActual"), max = e => e.v.get("Stats").getChild("VidaMaxima").getAsNumber();
    const una = corta => { const pl = sala(); muro(); const e = pon("RobotAsalto", 380, 320); anda([e], 0.5, () => true); vida(e).setNumber(max(e) * 0.3); let usa = 0, corte = 0, fin = 0, ataca = 0; anda([e], 14, f => { const q = e.lsIA.cura; if (q && q.usa) { usa++; if (e.v.get("IA").getChild("Ataca").getAsNumber()) ataca++; if (corta && !corte && usa > 20) { corte = f; vida(e).add(-1); } } if (!fin && vida(e).getAsNumber() > max(e) * 0.5) fin = f * DT; return !(fin || (corte && f > corte + 20)); }); return { e, usa, fin, corte, ataca }; };
    const a = una(false); assert(a.fin > 3, "se cura: " + a.fin); assert.equal(a.ataca, 0, "curandose no dispara"); assert.equal(a.e.lsIA.cura.quedan.KitReparacion, 0); r.cura = +a.fin.toFixed(1); vida(a.e).setNumber(max(a.e) * 0.2); let otra = 0; anda([a.e], 6, () => { if (a.e.lsIA.cura.usa) otra++; }); assert.equal(otra, 0, "solo lo que lleva");
    const b = una(true); assert(b.corte, "llego a curarse"); assert.equal(b.e.lsIA.cura.usa, "", "un golpe lo corta"); assert.equal(b.e.lsIA.cura.quedan.KitReparacion, 1, "y no lo gasta"); assert(vida(b.e).getAsNumber() < max(b.e) * 0.31); juego.lsInv = I0; }
  for (const con of [1, 0]) { const Q = E.RobotAsalto.IA.Esquiva; if (!con) delete E.RobotAsalto.IA.Esquiva; const pl = sala(), e = pon("RobotAsalto", 330, 320); let dan = 0, n = 0, b = null;
    anda([e], 90, f => { if (!b && f % 90 === 0) { b = sc.createObject("Bala"); const x = pl.getCenterXInScene(), y = pl.getCenterYInScene(); b.setPosition(x, y); b.a = Math.atan2(e.getCenterYInScene() - y, e.getCenterXInScene() - x); b.getAngle = () => b.a * 180 / Math.PI; b.v = { get: () => ({ getAsString: () => "" }) }; b.getVariables = () => b.v; n++; }
      if (b) { b.setPosition(b.x + Math.cos(b.a) * 1000 * DT, b.y + Math.sin(b.a) * 1000 * DT); const c = e.cuerpo(); if (b.x > c.min[0] - 8 && b.x < c.max[0] + 8 && b.y > c.min[1] && b.y < c.max[1]) { dan++; b.x = 1e5; } if (Math.hypot(b.x - pl.x, b.y - pl.y) > 700) { sc.objs.Bala = []; b = null; } } });
    r["aciertos" + con] = +(dan / n).toFixed(2); E.RobotAsalto.IA.Esquiva = Q; }
  { // Acechador (P4.3): si le apuntas da vueltas y no entra hasta que se le acaba la paciencia; de espaldas ataca ya; si le das, tambien
    const A = E.SkornAcechador.IA.Acecha, I = globales.r.Input, prueba = (como, disparo) => { const pl = sala(); pl.setPosition(384, 320); const e = pon("SkornAcechador", 384 + A.Distancia, 320); let giro = 0, min = 1e9, d0 = null; const t = anda([e], 12, f => { const x = pl.getCenterXInScene(), y = pl.getCenterYInScene(), a = Math.atan2(e.getCenterYInScene() - y, e.getCenterXInScene() - x) + (como === "espalda" ? Math.PI : 0); if (d0 === null) d0 = a;
      I.ApuntarX = x + 300 * Math.cos(como === "fijo" ? d0 : a); I.ApuntarY = y + 300 * Math.sin(como === "fijo" ? d0 : a); if (disparo && f === 30) e.v.get("Stats").getChild("VidaActual").add(-1); giro = Math.max(giro, Math.abs(Math.atan2(Math.sin(a - d0), Math.cos(a - d0)))); return Math.hypot(e.x - pl.x, e.y - pl.y) > 40; }); return { t: +t.toFixed(1), giro: Math.round(giro * 180 / Math.PI) }; };
    r.acecho = { mirado: prueba("mira"), espalda: prueba("espalda"), fijo: prueba("fijo"), herido: prueba("mira", true) }; const q = r.acecho;
    assert(q.mirado.t >= A.Paciencia && q.mirado.t < A.Paciencia + 4, "mirado, aguanta y luego ataca"); assert(q.mirado.giro > 40, "da vueltas"); assert(q.espalda.t < 2.5, "de espaldas ataca ya"); assert(q.fijo.t < q.mirado.t, "si no lo sigues con la mirada, entra por el lado"); assert(q.herido.t < q.mirado.t, "si le das, salta a por ti"); }
  console.log("Maniobras: " + JSON.stringify(r)); assert(r.ancho1 > 20 && r.ancho0 < 10, "corre en zigzag"); assert(r.zigzag1 < r.zigzag0 * 1.5, "sin tardar mucho mas"); assert(r.abanico > 60, "el grupo te rodea"); assert(r.aciertos1 < r.aciertos0, "esquiva parte de las balas"); }

// ---------- Pelea entre bandos (fase 160): dos escuadras se buscan y se disparan sin verte; si te acercas mas que el rival, van a por ti; contigo lejos, esperan ----------
{ sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: 40, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: 40 }, (_, i) => !i || !j || i === 39 || j === H - 1 ? 8 : -1)) }] }) }] }));
  const pl = sc.createObject("Player"), es = []; sc.lsSeguidos = es.lista = [];
  const pon = (t, x, y, b) => { const e = sc.createObject(t); e.setPosition(x, y); juego.lsEnemigos.preparar(sc, e, t, false); e.v.get("Estado").getChild("Inicializado").setNumber(1); e.lsArmado = mano(); e.lsBando = b; sc.lsSeguidos.push({ o: e, n: t, id: "x" }); es.push(e); return e; };
  const anda = seg => { let ataca = 0; for (let f = 0; f < seg * FPS; f++) { reloj += DT * 1000; for (const e of es) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of es) empuja(e, sc.getObjects("Colisiones")[0]); if (es.some(e => e.v.get("IA").getChild("Ataca").getAsNumber() === 1)) ataca += DT; } return ataca; }, rival = e => !!e.lsIA.objetivo.lsBando && e.lsIA.objetivo.lsBando !== e.lsBando;
  pl.setPosition(60, 60); const a = [pon("RobotGuardia", 980, 300, "A"), pon("RobotAsalto", 1010, 330, "A")], b = [pon("RobotGuardia", 1180, 300, "B"), pon("RobotEscopeta", 1200, 330, "B")];
  assert.equal(anda(5), 0, "lejos de ti no empiezan"); pl.setPosition(560, 500); let suyos = 0, t = 0; for (let k = 0; k < 16; k++) { t += anda(0.5); suyos += es.filter(rival).length / es.length / 16; } console.log("Bandos: disparan " + t.toFixed(1) + " s de 8, a su rival " + Math.round(suyos * 100) + " %"); assert(t > 4, "se disparan"); assert(suyos > 0.5, "cada uno a su rival");
  pl.setPosition(a[0].x - 40, a[0].y); anda(0.5); assert.equal(a[0].lsIA.objetivo, pl, "el mas cercano eres tu"); { const d = o => Math.hypot(o.getCenterXInScene() - b[1].getCenterXInScene(), o.getCenterYInScene() - b[1].getCenterYInScene()); assert.equal(rival(b[1]), Math.min(...a.map(d)) < d(pl), "cada uno, al mas cercano"); }
  pl.setPosition(560, 500); for (const e of b) e.v.get("Stats").getChild("VidaActual").setNumber(0); anda(0.5); assert(a.every(e => e.lsIA.objetivo === pl), "sin rivales vivos, como cualquier enemigo"); }

// ---------- Cazador (IA.Objetivos, EST-79): pelea con todos; va antes a por ti si te ve, y a por quien le da; los demas le contestan solo si lo tienen a la vista ----------
{ const E = globales.r.DatosGame.Enemigos, O0 = E.RobotAsalto.IA.Objetivos; E.RobotAsalto.IA.Objetivos = { Cada: 0.5, Memoria: 6, Jugador: 180, Agresor: 260, Cambia: 60, Oculto: 100 };
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; sc.lsHayCaza = true; sc.lsSeguidos = [];
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: 44, dimY: 20, layers: [{ tiles: Array.from({ length: 20 }, (_, j) => Array.from({ length: 44 }, (_, i) => !i || !j || i === 43 || j === 19 ? 8 : -1)) }] }) }] }));
  const pl = sc.createObject("Player"), es = [], pon = (t, x, y, b) => { const e = sc.createObject(t); e.setPosition(x, y); juego.lsEnemigos.preparar(sc, e, t, false); const s = e.v.get("Estado"); s.getChild("Inicializado").setNumber(1); if (e.lsEquipo !== undefined && /^Robot/.test(t)) e.lsArmado = mano(); e.lsBando = b; sc.lsSeguidos.push({ o: e, n: t, id: "x" }); es.push(e); return e; };
  const anda = (seg, cada) => { for (let f = 0; f < seg * FPS; f++) { reloj += DT * 1000; for (const e of es) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of es) empuja(e, sc.getObjects("Colisiones")[0]); if (cada) cada(); } };
  pl.setPosition(1000, 560); const caza = pon("RobotAsalto", 500, 300, "*RobotAsalto"), sk = pon("Skorn", 640, 300, ""), g = pon("RobotGuardia", 300, 300, ""); caza.v.get("IA").getChild("MiradaBase").setNumber(0); caza.v.get("IA").getChild("Mirada").setNumber(0);
  anda(1); assert.equal(caza.lsIA.objetivo, sk, "va a por la criatura que tiene delante"); assert.equal(sk.lsIA.objetivo, caza, "y ella a por el"); let cambios = 0, antes = caza.lsIA.objetivo; anda(4, () => { if (caza.lsIA.objetivo !== antes) { cambios++; antes = caza.lsIA.objetivo; } }); assert(cambios <= 3, "no va de uno a otro: " + cambios);
  sk.setPosition(caza.x + 160, caza.y); pl.setPosition(caza.x + 520, caza.y + 120); juego.lsEnemigos.danar(caza, 1, "Rival", g); anda(0.7); assert.equal(caza.lsIA.objetivo, g, "a por quien le da");
  g.v.get("Stats").getChild("VidaActual").setNumber(0); anda(0.7); assert.notEqual(caza.lsIA.objetivo, g, "muerto, a otro");
  sk.v.get("Stats").getChild("VidaActual").setNumber(0); pon("Skorn", caza.x - 150, caza.y, ""); pl.setPosition(caza.x + 230, caza.y); caza.lsIA.metas.t = 0; anda(0.15); assert.equal(caza.lsIA.objetivo, pl, "si te ve, tu antes que un robot algo mas cerca");
  sc.objs.Player[0].setPosition(caza.x, caza.y + 5000); anda(8); assert(juego.lsEnemigos.rivales(sc, sk, sk.x, sk.y).length === 0, "contigo lejos nadie pelea"); assert.equal(juego.lsEnemigos.hostil("", ""), false); assert(juego.lsEnemigos.hostil("*A", "")); assert(!juego.lsEnemigos.hostil("A", "")); console.log("Cazador: OK, " + cambios + " cambios de objetivo en 4 s");
  if (O0) E.RobotAsalto.IA.Objetivos = O0; else delete E.RobotAsalto.IA.Objetivos; }

// ---------- Jefe por patrones (P4.4, ADR-101): cada ataque avisa, tiene al menos dos respuestas y deja hueco ----------
{ const EX = bloque("// Explosivos (Sis_Armas"), J = globales.r.DatosGame.Jefes.SkornCapataz, F = globales.r.DatosGame.Config.Jefes, r = {}, fx = juego.lsFx, mapa = juego.lsMapa; juego.lsFx = { crear() {}, rastro() {} };
  const sala = (vida, x, y, px, py) => { sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; svars.r.MapaJefe = {}; juego.lsMapa = { estado: () => new Var(svars.r, "MapaJefe"), seguir: (s, e, id) => { e.v.get("Identificacion").getChild("IdMapa").setString(id); }, log() {} }; EX(sc);
    sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: 40, dimY: 30, layers: [{ tiles: Array.from({ length: 30 }, (_, j) => Array.from({ length: 40 }, (_, i) => !i || !j || i === 39 || j === 29 ? 8 : -1)) }] }) }] }));
    const pl = sc.createObject("Player"), e = sc.createObject("Skorn"); pl.setPosition(px, py); e.setPosition(x, y); juego.lsEnemigos.preparar(sc, e, "Skorn", false); const v = e.v; v.get("Identificacion").getChild("Jefe").setString("SkornCapataz"); v.get("Identificacion").getChild("IdMapa").setString("Jefe_X"); v.get("Estado").getChild("Inicializado").setNumber(1);
    v.get("Stats").getChild("VidaMaxima").setNumber(75); v.get("Stats").getChild("VidaActual").setNumber(75 * vida); v.get("IA").getChild("VidaVista").setNumber(75 * vida); v.get("IA").getChild("Estado").setString("persigue"); e.setScale(J.Escala); return { pl, e, c: () => e.lsIA }; };
  const anda = (S, seg, cada) => { let dano = 0, golpes = 0; const D = S.pl.v.get("Dano").getChild("Pendiente"); D.setNumber(0); for (let f = 0; f < seg * FPS; f++) { reloj += DT * 1000; const todos = nombres.flatMap(k => sc.getObjects(k)); for (const e of todos) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of todos) empuja(e, sc.getObjects("Colisiones")[0]); assert(!muroToca(S.e.cuerpo()), "el jefe dentro de un muro");
      if (D.getAsNumber() > 0) { dano += D.getAsNumber(); golpes++; D.setNumber(0); } if (cada && cada(f, S.c()) === false) break; } return { dano, golpes }; };
  const tipo = c => c.P ? c.P.d.Tipo + ":" + c.P.paso : "", lado = (S, v) => () => { S.pl.setPosition(S.pl.x, S.pl.y + v * DT); };
  const una = (S, mueve) => { let ha = false; return anda(S, 6, (f, c) => { if (tipo(c).startsWith("Embestida")) ha = true; mueve && mueve(f, c); return !(ha && !c.P); }); };
  { const S = sala(1, 700, 450, 500, 450), q = una(S); assert.equal(q.golpes, 1, "quieto en su camino: un golpe por embestida"); r.quieto = q.dano; }
  { const S = sala(1, 700, 450, 500, 450), q = una(S, lado(S, 130)); assert.equal(q.golpes, 0, "andando de lado se esquiva"); }
  { const S = sala(1, 420, 450, 180, 450), q = una(S, (f, c) => { if (c.P && c.P.t > c.P.aviso - c.P.d.Fija && c.P.paso === "aviso" || c.P && c.P.paso === "va") S.pl.setPosition(S.pl.x, S.pl.y + 200 * DT); }), e = S.e, C = J.Patrones[0].Choque; assert.equal(q.golpes, 0, "apartarse al fijarse tambien vale"); assert(juego.lsEnemigos.aturdido(e), "contra el muro se queda aturdido"); r.aturde = +e.lsAturde.t.toFixed(2); assert(Math.abs(r.aturde - C.Aturde) < 0.1, "entero, aunque sea jefe");
    const P = e.v.get("Dano").getChild("Pendiente"); P.setNumber(0); juego.lsEnemigos.danar(e, 10); assert(Math.abs(P.getAsNumber() - 10 * C.Debil) < 1e-9, "aturdido recibe mas"); P.setNumber(0); let quieto = 0; anda(S, C.Aturde + 0.5, (f, c) => { if (!c.P && juego.lsEnemigos.aturdido(e)) quieto += DT; }); r.hueco = +quieto.toFixed(1); juego.lsEnemigos.danar(e, 10); assert.equal(P.getAsNumber(), 10, "y despues, normal"); }
  { const S = sala(1, 700, 450, 500, 450); let corta = false; const q = anda(S, 3, (f, c) => { if (!corta && tipo(c) === "Embestida:aviso" && c.P.t > 0.4) { corta = juego.lsEnemigos.aturdir(S.e, 1.5); } }); assert(corta && !q.golpes, "aturdirlo mientras avisa lo corta"); }
  { const S = sala(0.5, 540, 450, 500, 450); let fase = -1; anda(S, 3, (f, c) => { fase = c.fase; return !tipo(c).startsWith("Area"); }); assert.equal(fase, 1); assert.equal(tipo(S.c()), "Area:aviso", "de cerca, golpe de area"); const q = anda(S, 1.5); assert.equal(q.golpes, 1, "si te quedas, te da"); r.area = q.dano; }
  { const S = sala(0.5, 540, 450, 500, 450); anda(S, 3, (f, c) => !tipo(c).startsWith("Area")); const q = anda(S, 1.5, () => { S.pl.setPosition(S.pl.x - 130 * DT, S.pl.y); }); assert.equal(q.golpes, 0, "andando da tiempo a salir del circulo"); }
  { const S = sala(1, 700, 450, 500, 450); anda(S, 0.2); S.e.v.get("Stats").getChild("VidaActual").setNumber(20); const vistos = new Set(); let calma = 0, dobles = 0, antes = 0, max = 0;
    const q = anda(S, F.Cambio - 0.1, (f, c) => { vistos.add(tipo(c).split(":")[0]); }); assert.equal(q.golpes, 0); assert.deepEqual([...vistos].filter(Boolean), ["Cambio"], "al cambiar de fase no ataca");
    anda(S, 30, (f, c) => { const g = f * DT * 130 / 200; S.pl.setPosition(500 + 200 * Math.cos(g), 450 + 200 * Math.sin(g)); const n = c.P ? c.P.van : 0; if (n > 0) dobles = 1; if (tipo(c) === "Refuerzos:va") antes++; max = Math.max(max, sc.getObjects("Skorn").length); S.e.v.get("Stats").getChild("VidaActual").setNumber(20); }); r.skorns = max; assert.equal(max, 3, "llama a dos, una sola vez"); assert(dobles, "encadena una segunda embestida"); assert.equal(svars.r.MapaJefe.Llamadas.Jefe_X, 1); }
  console.log("Jefe: " + JSON.stringify(r)); juego.lsFx = fx; juego.lsMapa = mapa; delete juego.lsExplosivos; delete svars.r.MapaJefe; }

// ---------- Busqueda en grupo (P4.2): varios te pierden a la vez en una sala con columnas; se reparten los rincones ----------
for (const [tipos, cuantos] of [[["Skorn", "SkornAcechador"], 4], [["RobotGuardia", "RobotAsalto"], 2], [["Skorn"], 1]]) { sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
  const col = (i, j) => i % 7 === 3 && j % 6 === 3, F = Array.from({ length: 30 }, (_, j) => Array.from({ length: 40 }, (_, i) => !i || !j || i === 39 || j === 29 || col(i, j) ? 8 : -1));
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: 40, dimY: 30, layers: [{ tiles: F }] }) }] }));
  const pl = sc.createObject("Player"), es = []; sc.lsSeguidos = []; pl.setPosition(60, 60);
  for (let i = 0; i < cuantos; i++) { const t = tipos[i % tipos.length], e = sc.createObject(t); e.setPosition(280 + 30 * (i % 2), 430 + 40 * i); juego.lsEnemigos.preparar(sc, e, t, false); e.v.get("Estado").getChild("Inicializado").setNumber(1); e.lsArmado = mano(); es.push(e); }
  const cfg = globales.r.DatosGame.Config.IA, S = [640, 480], mira = es.map(() => []), llegan = new Set(); let f = 0;
  const paso = () => { reloj += DT * 1000; for (const e of es) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of es) empuja(e, sc.getObjects("Colisiones")[0]); };
  for (; f < 2; f++) paso(); juego.lsIA.ruido(sc, S[0], S[1], 0, 2000); let fin = false; // todos oyen lo mismo
  for (f = 0; f < 25 * FPS && !fin; f++) { paso(); es.forEach((e, i) => { const c = e.lsIA; if (c.pat && c.estado === "investiga" && !mira[i].includes(c.pat)) mira[i].push(c.pat); if (Math.hypot(e.x - S[0], e.y - S[1]) < 30) llegan.add(i); }); fin = es.every(e => e.lsIA.estado === "vuelve" || e.lsIA.estado === "guardia") && f > 60; }
  const pares = []; mira.forEach((a, i) => mira.slice(i + 1).forEach(b => a.forEach(p => b.forEach(q => pares.push(Math.hypot(p[0] - q[0], p[1] - q[1])))))); const lejosDe = Math.max(...mira.flat().map(p => Math.hypot(p[0] - S[0], p[1] - S[1])));
  console.log("Busqueda de " + cuantos + ": rincones " + mira.map(m => m.length).join("+") + ", los mas juntos a " + Math.round(Math.min(...pares)) + " px, hasta " + Math.round(lejosDe) + " px del sitio");
  assert(fin, "acaban y vuelven"); assert(mira.every(m => m.length), "todos miran algun rincon"); assert(pares.every(d => d >= cfg.Rincon - 0.01), "dos no miran el mismo rincon"); assert(llegan.size >= 1, "alguien mira donde sono");
  assert(lejosDe <= 140 * Math.sqrt(cuantos) + 40, "sin irse lejos"); }

// ---------- Patrullas (lsPatrullas) en los mapas de verdad, sin fin (lsBucle): con sus muros, cajas, puertas y rutas ----------
// quieto: el jugador escondido en la entrada mas apartada de las rutas, los grupos hacen sus rondas. viaje: el jugador cruza el mapa en diagonal sin parar (atraviesa muros) y da varias vueltas enteras.
const PAT = bloque("// Patrullas (Sis_Enemigos"), rondas = [], SEG = +(process.argv.find(a => a.startsWith("--ronda=")) || "--ronda=240").slice(8);
for (const [mid, md] of Object.entries(globales.r.DatosGame.Mapas)) for (const viaje of [false, true]) { const c = md.Patrullas, L = proj.layouts.find(l => l.name === md.Escena); if (!c) continue;
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; svars.r.MapaPrueba = {}; sc.lsExpedicion = {}; sc.lsMapaEstado = true; sc.lsNivelEstado = { listo: true }; globales.r.Mapa = md; globales.r.Expedicion.MapaActual = mid; sc.lsSeguidos = []; juego.lsMapa = { estado: () => new Var(svars.r, "MapaPrueba"), log() {}, seguir: (s, e, id) => s.lsSeguidos.push({ o: e, id }) };
  const m0 = new Muros(sc, L.instances.find(i => i.name === "Colisiones")), AN = m0.getWidth(), AL = m0.getHeight(); sc.getObjects("Colisiones").push(m0);
  for (const i of L.instances) if (["Contenedor", "Puerta", "PuntoPatrulla"].includes(i.name)) { const o = sc.createObject(i.name), a = (i.numberProperties.find(q => q.name === "animation") || {}).value; if (a !== undefined) o.anima(a); o.setPosition(i.x, i.y); for (const v of i.initialVariables) o.v.r[v.name] = js(v); }
  juego.lsIA.defs(sc); PU(sc); // como en el juego: puertas y rutas se leen antes de que el mapa empiece a dar vueltas
  const d1 = (a, b, n) => Math.abs(a - b - Math.round((a - b) / n) * n), rutas = L.instances.filter(i => i.name === "PuntoPatrulla"), lejos = i => Math.min(...rutas.map(q => Math.hypot(d1(i.x, q.x, AN), d1(i.y, q.y, AL))));
  const ap = L.instances.filter(i => i.name === "PuntoAparicion").sort((a, b) => lejos(b) - lejos(a))[0], pl = sc.createObject("Player"); pl.separateFromObjects = () => {}; pl.setPosition(ap.x, ap.y); const vivos = () => nombres.flatMap(k => sc.getObjects(k)), visto = {}; let max = 0, ms = 0, cambios = 0;
  for (let f = 0; f < SEG * FPS; f++) { reloj += DT * 1000; for (const e of vivos()) e.pf.paso(); const t0 = performance.now(); BUC(sc); ENE(sc); NAV(sc); PU(sc); PAT(sc); IA(sc); ms += performance.now() - t0; if (viaje) pl.setPosition(ap.x + 170 * f * DT, ap.y + 110 * f * DT); else pl.setPosition(ap.x, ap.y);
    for (const e of vivos()) { e.v.get("Estado").getChild("Inicializado").setNumber(1); e.v.get("Estado").getChild("SpawnAnimacion").setNumber(0); if (!e.lsArmado) e.lsArmado = mano();
      const x0 = e.x, y0 = e.y; for (const m of sc.getObjects("Colisiones")) empuja(e, m); if (f % 5 === 0) { assert(Math.hypot(e.x - x0, e.y - y0) < 24, "los muros lo empujan de golpe: hay uno donde no debe"); const b = e.cuerpo(), q = (x, y) => m0.solido(Math.floor((((x % AN) + AN) % AN) / 32), Math.floor((((y % AL) + AL) % AL) / 32)); assert(!q((b.min[0] + b.max[0]) / 2, (b.min[1] + b.max[1]) / 2), e.name + " dentro de un muro"); }
      if (e.lsAntes && Math.hypot(e.x - e.lsAntes[0], e.y - e.lsAntes[1]) > 500) { cambios++; const d = Math.hypot(e.x - pl.x, e.y - pl.y); assert(d > 900, "un enemigo da la vuelta a la vista: a " + Math.round(d)); } e.lsAntes = [e.x, e.y]; }
    if (f % 30 === 29) { for (const o of sc.getAdhocListOfAllInstances()) if (o.name !== "Player" && o.name !== "Colisiones" && !o.drawRectangle) assert(Math.abs(o.getCenterXInScene() - pl.x) < AN / 2 + 100 && Math.abs(o.getCenterYInScene() - pl.y) < AL / 2 + 100, o.name + " se queda atras");
      for (let k = 0; k < 6; k++) { const x = pl.x + (Math.random() - 0.5) * 1.9 * AN, y = pl.y + (Math.random() - 0.5) * 1.9 * AL, hay = sc.getObjects("Colisiones").filter(m => x >= m.x && x < m.x + AN && y >= m.y && y < m.y + AL); assert.equal(hay.length, 1, "un muro y solo uno en cada punto"); assert.equal(hay[0].isCollidingWithPoint(x, y), m0.solido(Math.floor((((x % AN) + AN) % AN) / 32), Math.floor((((y % AL) + AL) % AL) / 32)), "el mapa se repite igual"); }
      for (const q of juego.lsPuertas.lista(sc)) { const b = juego.lsNav.cuerpo(q.o); assert(Math.abs(q.l - b.min[0]) < 1 && Math.abs(q.b - b.max[1]) < 1, "la puerta y sus datos van juntos"); } }
    const G = sc.lsPat.grupos; for (const k of Object.keys(G)) { const q = visto[k] || (visto[k] = { ruta: G[k].ruta, puntos: new Set(), n: G[k].m.length, sep: [] }); q.puntos.add(G[k].iR); if (f % FPS === 0) q.sep.push(Math.max(...G[k].m.map(e => { const d = juego.lsBucle.cerca(sc, e.x, e.y, G[k].m[0].x, G[k].m[0].y); return Math.hypot(d[0] - G[k].m[0].x, d[1] - G[k].m[0].y); }))); } max = Math.max(max, Object.keys(G).length);
    if (!viaje && f === Math.round(20 * FPS)) for (const e of sc.lsPat.grupos[1].m) { e.v.get("Estado").getChild("Muriendo").setNumber(1); e.deleteFromScene(); } } // el primer grupo cae: tiene que salir otro
  if (!viaje) for (const [k, q] of Object.entries(visto)) rondas.push({ mapa: mid, grupo: k, ruta: q.ruta, son: q.n, puntos: q.puntos.size, juntos: Math.round(q.sep.sort((a, b) => a - b)[q.sep.length >> 1]) });
  console.log(mid + (viaje ? " de viaje, " + (170 * SEG / AN).toFixed(1) + " vueltas" : "") + ": hasta " + max + " grupos, " + (ms / SEG / FPS).toFixed(2) + " ms/fotograma, " + cambios + " enemigos pasan al otro lado"); assert(max <= c.Max, "no pasa de Max"); if (!viaje) assert(Object.keys(visto).length > c.Inicio, "se reponen"); else assert(cambios > 5, "de viaje, los enemigos pasan al otro lado"); }
// Persecucion a traves de los bordes: sala sin fin de 40 x 40 con columnas; el jugador da una vuelta a lo ancho y otra a lo alto, por donde no hay columnas. El que lo ve de cerca no lo suelta ni una vez
{ sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k]; Object.assign(sc, { lsExpedicion: {}, lsMapaEstado: true, lsNivelEstado: { listo: true } }); globales.r.Mapa = { Bucle: 1 }; const A = 40 * 32;
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: 40, dimY: 40, layers: [{ tiles: Array.from({ length: 40 }, (_, j) => Array.from({ length: 40 }, (_, i) => i % 10 === 3 && j % 10 === 6 ? 8 : -1)) }] }) }] }));
  const pl = sc.createObject("Player"), e = sc.createObject("Skorn"); pl.setPosition(600, 600); e.setPosition(480, 600); juego.lsEnemigos.preparar(sc, e, "Skorn", false); e.v.get("Estado").getChild("Inicializado").setNumber(1); juego.lsIA.defs(sc).Enemigos.Skorn.IA.Deteccion.Correa = 1e6; let lejos = 0, suelta = 0; const n = 57 * FPS; // sin correa: aqui se mira el borde
  for (let f = 0; f < n; f++) { reloj += DT * 1000; e.pf.paso(); BUC(sc); ENE(sc); NAV(sc); IA(sc); for (const m of sc.getObjects("Colisiones")) empuja(e, m); if (f > 3 * FPS) { if (pl.x < 600 + 1.1 * A) pl.x += 55 * DT; else pl.y += 55 * DT; lejos = Math.max(lejos, Math.hypot(e.x - pl.x, e.y - pl.y)); if (e.v.r.IA.Estado !== "persigue") suelta++; } }
  console.log("Persecucion sin fin: " + ((pl.x - 600) / A).toFixed(1) + " vueltas a lo ancho y " + ((pl.y - 600) / A).toFixed(1) + " a lo alto, a " + Math.round(lejos) + " px como mucho"); assert(pl.x - 600 > A && pl.y - 600 > A && lejos < 160 && suelta < 2 * FPS, "te persigue al cruzar los bordes"); }
console.table(rondas); for (const r of rondas) if (r.grupo > 1 && r.grupo <= 3) assert(r.puntos >= 3, r.mapa + " grupo " + r.grupo + " no recorre su ruta"), assert(r.juntos < 160, r.mapa + " grupo " + r.grupo + " no va junto");
// ---------- Empuje (P1.3): empujado contra muros y cajas desde cerca, recto y en diagonal; nadie acaba dentro de algo solido y luego sigue andando. Al final: no cambia el azar de las pruebas de antes ----------
for (const tipo of nombres) {
  sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
  sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: W, dimY: H, layers: [{ tiles: Array.from({ length: H }, (_, j) => Array.from({ length: W }, (_, i) => borde(i, j) || (i === 13 && j > 4 && j < 9) ? 8 : -1)) }] }) }] }));
  const caja = sc.createObject("Contenedor"), pl = sc.createObject("Player"), e = sc.createObject(tipo), E = juego.lsEnemigos; caja.setPosition(560, 420); pl.setPosition(250, 320); e.setPosition(500, 320); E.preparar(sc, e, tipo, false); e.lsPeso = 1; e.lsArmado = mano();
  e.v.get("Estado").getChild("Inicializado").setNumber(1); e.v.get("IA").getChild("Estado").setString("persigue"); const paso = () => { reloj += DT * 1000; e.pf.paso(); NAV(sc); IA(sc); }; paso(); e.lsIA.tPat = e.lsIA.tDash = Infinity; e.lsIA.salto = null; // sin embestidas ni impulsos: aqui solo el empuje
  const cu = e.cuerpo(), mx = (cu.max[0] - cu.min[0]) / 2, my = (cu.max[1] - cu.min[1]) / 2, ox = e.x - cu.min[0] - mx, oy = e.y - cu.min[1] - my, K = caja.cuerpo(), kx = (K.min[0] + K.max[0]) / 2, ky = (K.min[1] + K.max[1]) / 2; // en centros del cuerpo
  for (const [x, y, dx, dy] of [[W * 32 - 44 - mx, 320, 1, 0], [600, 44 + my, 0, -1], [600, H * 32 - 44 - my, 0, 1], [44 + mx, 44 + my, -1, -1], [W * 32 - 44 - mx, H * 32 - 44 - my, 1, 1], [404 - mx, 224, 1, 0], [K.min[0] - 12 - mx, ky, 1, 0], [kx, K.min[1] - 12 - my, 0, 1]]) {
    e.setPosition(x + ox, y + oy); juego.lsNav.mover(sc, e.lsIA.nav, 0, 0); e.lsEmpuje = null; assert(E.empujar(e, 46, dx, dy)); let lejos = 0;
    for (let f = 0; f < 0.25 * FPS; f++) { paso(); const c = e.cuerpo(), q = Math.hypot(e.x - x - ox, e.y - y - oy); lejos = Math.max(lejos, q);
      assert(!muroToca(c), tipo + " empujado dentro de un muro desde " + [x, y]); assert(c.max[0] <= K.min[0] + 1 || c.min[0] >= K.max[0] - 1 || c.max[1] <= K.min[1] + 1 || c.min[1] >= K.max[1] - 1, tipo + " empujado dentro de una caja"); }
    assert(lejos > 4 && lejos < 30, tipo + ": retrocede hasta el muro y no mas: " + lejos.toFixed(1));
  }
  e.setPosition(500, 320); juego.lsNav.mover(sc, e.lsIA.nav, 0, 0); e.lsEmpuje = null; E.empujar(e, 46, 1, 0); for (let f = 0; f < 0.2 * FPS; f++) paso(); const x0 = e.x; assert(x0 > 535, tipo + ": en campo abierto retrocede entero"); let anda = 0; for (let f = 0; f < 3 * FPS; f++) { paso(); anda = Math.max(anda, Math.abs(e.x - x0)); } assert(anda > 10 || globales.r.DatosGame.Enemigos[tipo].Combate.Tipo !== "melee", tipo + ": despues sigue andando");
}
// ---------- Miedo, companero caido y embestida de un enemigo comun (fase 219) ----------
{ const sala = muro => { sc.objs = {}; for (const k of Object.keys(sc)) if (k.startsWith("ls")) delete sc[k];
    sc.getObjects("Colisiones").push(new Muros(sc, { x: 0, y: 0, stringProperties: [{ name: "tilemap", value: JSON.stringify({ dimX: 40, dimY: 30, layers: [{ tiles: Array.from({ length: 30 }, (_, j) => Array.from({ length: 40 }, (_, i) => !i || !j || i === 39 || j === 29 || (muro && i === muro && j > 2) ? 8 : -1)) }] }) }] })); return sc.createObject("Player"); };
  const pon = (t, x, y, est) => { const e = sc.createObject(t); e.setPosition(x, y); juego.lsEnemigos.preparar(sc, e, t, false); e.v.get("Estado").getChild("Inicializado").setNumber(1); if (est) e.v.get("IA").getChild("Estado").setString(est); return e; }, hiere = (e, k) => { const S = e.v.get("Stats"); S.getChild("VidaActual").setNumber(S.getChild("VidaMaxima").getAsNumber() * k); e.v.get("IA").getChild("VidaVista").setNumber(S.getChild("VidaActual").getAsNumber()); }, est = e => e.v.get("IA").getChild("Estado").getAsString();
  const anda = (es, seg, cada) => { for (let f = 0; f < seg * FPS; f++) { reloj += DT * 1000; for (const e of es) e.pf.paso(); ENE(sc); NAV(sc); IA(sc); for (const e of es) { empuja(e, sc.getObjects("Colisiones")[0]); assert(!muroToca(e.cuerpo()), "dentro de un muro"); } if (cada && cada(f) === false) return f * DT; } return Infinity; }, d = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), M = globales.r.DatosGame.Enemigos.Skorn.IA.Miedo, r = {};
  { const pl = sala(); pl.setPosition(200, 450); const e = pon("Skorn", 330, 450, "persigue"), o = pon("Skorn", 680, 450); anda([e, o], .3); assert(!(e.lsIA.miedo > 0), "sano no huye"); hiere(e, .3); let lejos = 0, avisado = 0, ataca = 0; const t = anda([e, o], 14, () => { if (e.lsIA.miedo > 0) { lejos = Math.max(lejos, d(e, pl)); ataca += e.lsIA.vAtaca.getAsNumber(); } if (e.lsIA.miedo < 0 && est(o) !== "guardia") avisado = 1; return !(e.lsIA.miedo < 0 && d(e, pl) < 50); }); r.miedo = { lejos: Math.round(lejos), vuelve: +t.toFixed(1) }; assert(lejos > 250, "corre hacia el otro: " + lejos); assert.equal(ataca, 0); assert.equal(avisado, 1, "y lo trae"); assert(t < 14, "vuelve a por ti, sin huir otra vez"); }
  { const pl = sala(); pl.setPosition(200, 450); const e = pon("Skorn", 330, 450, "persigue"), o = pon("Skorn", 360, 480, "persigue"); anda([e, o], .2); hiere(e, .3); anda([e, o], 3); assert.equal(e.lsIA.miedo, 0, "acompanado aguanta"); }
  { const pl = sala(12); pl.setPosition(100, 700); const a = pon("RobotGuardia", 800, 450), b = pon("RobotGuardia", 640, 450), c = pon("RobotGuardia", 1100, 200); [a, b, c].forEach(e => { e.lsArmado = mano(); e.v.get("Colocacion").getChild("Mirada").setNumber(e === a ? 180 : 0); }); a.lsBando = b.lsBando = c.lsBando = ""; for (const e of [a, b, c]) { e.v.get("IA").getChild("MiradaBase").setNumber(e === a ? 180 : 0); e.v.get("IA").getChild("Mirada").setNumber(e === a ? 180 : 0); } anda([a, b, c], .3); assert.equal(est(a), "guardia"); b.v.get("Estado").getChild("Muriendo").setNumber(1); anda([a, c], 2, () => est(a) === "guardia"); assert.deepEqual([est(a), a.lsIA.motivo, est(c)], ["investiga", "aviso", "guardia"], "quien ve caer a uno va a mirar; quien no, no"); const t = anda([a, c], 12, () => d(a, b) > 40); assert(t < 12, "llega hasta el"); anda([a, c], 25); assert.equal(est(a), "guardia", "y al final vuelve"); assert.equal(sc.lsCaidos.length, 0); r.caido = +t.toFixed(1); }
  { const P = globales.r.DatosGame.Enemigos.SkornBruto.IA.Patrones[0], prueba = v => { const pl = sala(); pl.setPosition(300, 450); const e = pon("SkornBruto", 500, 450, "persigue"), D = pl.v.get("Dano").getChild("Pendiente"); D.setNumber(0); let ha = false; anda([e], 5, () => { if (e.lsIA.P) { ha = true; pl.setPosition(pl.x, pl.y + v * DT); } return !(ha && !e.lsIA.P); }); assert(ha, "embiste"); const n = D.getAsNumber(); D.setNumber(0); return n; };
    r.bruto = prueba(0); assert(Math.abs(r.bruto - globales.r.DatosGame.Enemigos.SkornBruto.Combate.Dano * P.Dano) < 1e-6, "un golpe"); assert.equal(prueba(130), 0, "andando de lado se esquiva"); }
  // manada (fase 222): seis crias entran juntas; la que se queda sola se asusta una vez aunque este entera
  { const pl = sala(); pl.setPosition(200, 450); const es = Array.from({ length: 6 }, (_, i) => pon("SkornCria", 600 + (i % 3) * 30, 430 + (i >> 1) * 20, "persigue")); let huye = 0; const t = anda(es, 12, () => { huye += es.filter(e => e.lsIA && e.lsIA.miedo > 0).length; return es.filter(e => d(e, pl) < 60).length < 4; }); assert.equal(huye, 0, "juntas no huyen"); assert(t < 12, "llegan"); r.manada = +t.toFixed(1); }
  { const pl = sala(); pl.setPosition(200, 450); const e = pon("SkornCria", 330, 450, "persigue"); let huye = false; const t = anda([e], 14, () => { huye = huye || e.lsIA.miedo > 0; return !(e.lsIA.miedo < 0 && d(e, pl) < 50); }); assert(huye, "sola, se asusta"); assert(t < 14, "y vuelve"); }
  console.log("Fase 219: " + JSON.stringify(r)); }

console.log("LABORATORIO OK (modelo, no motor)");
