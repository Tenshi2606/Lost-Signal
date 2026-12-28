// Juega el proyecto con el motor real de GDevelop (exportado con gdcore-tools) en un Chromium sin ventana, con teclas, raton o dedos al azar.
// Falla con cualquier excepcion o error de consola: es lo unico que ve lo que las demas pruebas no llevan (objetos, capas, textos y eventos de verdad).
//   Preparar una vez, fuera del repositorio: npm i --prefix <carpeta> gdcore-tools@2.0.0-gd-v5.7.290-autobuild playwright
//   Uso: LS_MOTOR=<carpeta> node Herramientas/val/motor.js Lost_Signal_Extraction.json [escena ...] [--semilla=1] [--fotogramas=2000] [--tactil] [--fotos=dir]
//   Sin escenas, todas las jugables. No prueba la red (P2P), un movil real ni el rendimiento. El reloj es falso: 17 ms por fotograma.
const fs = require("fs"), os = require("os"), path = require("path"), http = require("http"), { createRequire } = require("module"), { pathToFileURL } = require("url");
const args = process.argv.slice(2), op = {}; args.filter(a => a.startsWith("--")).forEach(a => { const [k, v] = a.slice(2).split("="); op[k] = v === undefined ? true : v; });
const [json, ...pide] = args.filter(a => !a.startsWith("--")), DE = path.resolve(process.env.LS_MOTOR || path.join(os.tmpdir(), "ls_motor"));
if (!fs.existsSync(path.join(DE, "node_modules/gdcore-tools"))) { console.error("Falta gdcore-tools en " + DE + " (LS_MOTOR). Como prepararlo: cabecera de este archivo."); process.exit(2); }
let pw; try { pw = createRequire(DE + "/x.js")("playwright"); } catch (e) { pw = require("playwright"); }
const JUGABLES = ["Santuario"].concat(JSON.parse(fs.readFileSync(json, "utf8")).layouts.map(l => l.name).filter(n => n.startsWith("Mapa_")));
const ESCENAS = pide.length ? pide : JUGABLES, N = +(op.fotogramas || 2000), SEMILLA = +(op.semilla || 1), OBJ = ["Contenedor", "PuntoExtraccion", "Portal", "Skorn", "Interruptor", "Terminal", "Cuerpo", "Puerta", "Vendedor", "MesaTrabajo", "Instalacion", "TV_MapaSelector"];
const RUIDO = /gdevelop-app|GPU stall|Driver Message \(OpenGL, Performance|ERR_FAILED|resource ""|No path was found/; // avisos del motor que no son del juego

// Dentro de la pagina: reloj falso, paso a mano y ayudas
const dentro = semilla => {
  let cola = [], T = 0, a = semilla * 7919 + 1; const D0 = Date.now();
  performance.now = () => T; Date.now = () => D0 + T;
  Math.random = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  window.requestAnimationFrame = f => cola.push(f); window.cancelAnimationFrame = () => {};
  window.paso = (n, dibuja) => { // solo se dibuja el ultimo fotograma, si se pide: dibujar es lo lento
    const R = window.juego && window.juego.getRenderer().getPIXIRenderer(); if (R && !R.lsRender) { R.lsRender = R.render; R.render = function (o, q) { if (window.dibuja || q && q.renderTexture) return R.lsRender.apply(R, arguments); }; }
    for (let i = 0; i < n; i++) { window.dibuja = dibuja && i === n - 1; T += 17; const c = cola; cola = []; c.forEach(f => f(T)); }
  };
  window.V = r => r.split(".").reduce((v, k, i) => i ? v.getChild(k) : v.get(k), window.juego.getVariables());
  window.escena = () => window.juego.getSceneStack().getCurrentScene();
};
const alAzar = ([tactil, OBJ]) => { // unas teclas, el raton o los dedos y, a veces, un salto junto a algo que se usa
  const J = window.juego, I = J.getInputManager(), s = window.escena(), W = J.getGameResolutionWidth(), H = J.getGameResolutionHeight(), az = n => Math.random() * n, T = [87, 65, 83, 68, 87, 65, 83, 68, 16, 32, 69, 81, 71, 70, 70, 70, 70, 82, 86, 67, 9, 77, 49, 50, 88, 27];
  const M = window.mano || (window.mano = { teclas: [], dedos: [], n: 10 });
  M.teclas = M.teclas.filter(k => { if (Math.random() < 0.5) { I.onKeyReleased(k); return false; } return true; });
  for (let i = 0; i < 2; i++) { const k = T[az(T.length) | 0]; if (!M.teclas.includes(k)) { I.onKeyPressed(k); M.teclas.push(k); } }
  if (tactil) { M.dedos = M.dedos.filter(d => { if (Math.random() < 0.5) { I.onTouchEnd(d); return false; } I.onTouchMove(d, az(W), az(H)); return true; }); if (M.dedos.length < 3) { I.onTouchStart(++M.n, az(W), az(H)); M.dedos.push(M.n); } }
  else { I.onMouseMove(az(W), az(H)); if (Math.random() < 0.5) I.onMouseButtonPressed(Math.random() < 0.8 ? 0 : 1); else { I.onMouseButtonReleased(0); I.onMouseButtonReleased(1); } if (Math.random() < 0.2) I.onMouseWheel(Math.random() < 0.5 ? 120 : -120); }
  const pl = s.getObjects("Player")[0], ev = s.getVariables();
  if (pl && Math.random() < 0.15 && !ev.get("EstadosGame").getChild("UIAbierta").getAsNumber()) { const c = OBJ.flatMap(n => s.getObjects(n) || []), o = c[az(c.length) | 0]; if (o) pl.setPosition(o.getX() + 10, o.getY() + 30); }
};

(async () => {
  const sal = fs.mkdtempSync(path.join(os.tmpdir(), "ls_juego_"));
  process.on("exit", () => fs.rmSync(sal, { recursive: true, force: true }));
  const gd = await import(pathToFileURL(path.join(DE, "node_modules/gdcore-tools/src/index.mjs")).href);
  gd.exportProject(await gd.loadProject(path.resolve(json)), sal);
  const idx = path.join(sal, "index.html"), h = fs.readFileSync(idx, "utf8"); if (!h.includes("var game = new")) throw new Error("index.html ha cambiado de forma");
  fs.writeFileSync(idx, h.replace("var game = new", "var game = window.juego = new"));
  const TIPO = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png" };
  const srv = http.createServer((q, r) => { const f = path.join(sal, path.normalize(decodeURIComponent(q.url.split("?")[0])).replace(/\/$/, "/index.html")); if (!f.startsWith(sal) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": TIPO[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0, "127.0.0.1");
  await new Promise(r => srv.once("listening", r));
  const b = await pw.chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"] });
  let mal = 0;
  const juega = async destino => {
    const c = await b.newContext({ viewport: op.tactil ? { width: 1100, height: 500 } : { width: 1280, height: 720 }, hasTouch: !!op.tactil }), p = await c.newPage(), errores = new Set(), visto = {};
    p.on("console", m => { const t = m.type() + ": " + m.text(); if (["error", "warning"].includes(m.type()) && !RUIDO.test(t)) errores.add(t.slice(0, 600)); });
    p.on("pageerror", e => errores.add(String(e.stack || e).slice(0, 900)));
    await p.route(u => u.hostname !== "127.0.0.1", r => r.abort());
    await p.addInitScript(dentro, SEMILLA);
    const anda = async n => { for (; n > 0; n -= 30) { await p.evaluate(k => window.paso(k), Math.min(n, 30)); for (let i = 0; i < 300 && await p.evaluate(() => window.juego.getSceneStack()._isNextLayoutLoading); i++) { await p.evaluate(() => window.paso(1)); await p.waitForTimeout(50); } } };
    const donde = () => p.evaluate(() => window.escena().getName()), tecla = async k => { await p.evaluate(k => window.juego.getInputManager().onKeyPressed(k), k); await anda(4); await p.evaluate(k => window.juego.getInputManager().onKeyReleased(k), k); await anda(4); };
    const espera = async (f, veces, haz) => { for (let i = 0; i < veces; i++) { if (await f()) return true; await haz(); } return f(); };
    try {
      await p.goto("http://127.0.0.1:" + srv.address().port + "/");
      if (!await espera(() => p.evaluate(() => !!(window.juego && window.escena())), 400, async () => { await p.evaluate(() => window.paso(1)); await p.waitForTimeout(50); })) throw new Error("el juego no arranca");
      await anda(700);
      if (!await espera(async () => await donde() === "Santuario", 16, async () => { await tecla(13); await anda(100); })) throw new Error("no se llega al Santuario desde el menu");
      await p.evaluate(t => { window.V("ConfigGame.Input.Tactil").setNumber(t ? 1 : 0); window.V("Perfil.Creditos").setNumber(9000); }, !!op.tactil); await anda(200);
      if (destino !== "Santuario") { await p.evaluate(m => { const J = window.juego, D = J.lsDatos, id = D.mapaDe(m); let s = 1; while (s < 999 && D.escena(id, s) !== m) s++; D.semilla = s; J.lsExpediciones.partirA = m; }, destino); // la semilla que lleva a ese plano (ADR-169)
        if (!await espera(async () => await donde() === destino, 20, () => anda(30))) throw new Error("no se llega a " + destino); await anda(200); }
      for (let f = 0; f < N; f += 30) { await p.evaluate(alAzar, [!!op.tactil, OBJ]); await anda(30); const e = await donde(); visto[e] = (visto[e] || 0) + 30; }
      if (op.fotos) { fs.mkdirSync(op.fotos, { recursive: true }); await p.evaluate(() => window.paso(1, true)); await p.screenshot({ path: path.join(op.fotos, destino + ".png") }); }
    } catch (e) { errores.add(String(e.message).slice(0, 1200)); }
    await c.close(); mal += errores.size;
    console.log((errores.size ? "MAL " : "bien ") + destino + " " + JSON.stringify(visto)); errores.forEach(e => console.log("   " + e));
  };
  const cola = ESCENAS.slice(); await Promise.all([0, 1, 2].map(async () => { while (cola.length) await juega(cola.shift()); }));
  await b.close(); srv.close(); console.log(mal ? mal + " ERRORES" : "SIN ERRORES (semilla " + SEMILLA + ")"); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
