// Prueba Herramientas/editor.html en un Chromium sin ventana, con una copia del proyecto en memoria: el archivo no se toca.
// Crea un objeto, un arma y un enemigo, mete errores a proposito, guarda y pasa los validadores a lo guardado.
//   Uso: node Herramientas/val/editor.js Lost_Signal_Extraction.json [foto.png]   (necesita playwright: cabecera de motor.js)
const fs = require("fs"), os = require("os"), path = require("path"), assert = require("assert"), { createRequire } = require("module"), { pathToFileURL } = require("url"), { spawnSync } = require("child_process");
let pw; try { pw = createRequire(path.join(path.resolve(process.env.LS_MOTOR || path.join(os.tmpdir(), "ls_motor")), "x.js"))("playwright"); } catch (e) { pw = require("playwright"); }
const json = path.resolve(process.argv[2]), texto = fs.readFileSync(json, "utf8");
(async () => {
  const b = await pw.chromium.launch(), p = await b.newPage({ viewport: { width: 1400, height: 850 }, deviceScaleFactor: 2 }), mal = []; p.setDefaultTimeout(5000);
  p.on("pageerror", e => mal.push(String(e))); p.on("dialog", d => d.accept());
  await p.exposeFunction("leeProyecto", () => texto);
  await p.goto(pathToFileURL(path.join(__dirname, "..", "editor.html")).href);
  assert(await p.evaluate(() => isSecureContext && !!window.showOpenFilePicker), "desde un archivo local no se puede abrir el proyecto");
  await p.evaluate(async () => { // un archivo de mentira
    const A = window.archivo = { t: await window.leeProyecto(), f: 1 };
    window.showOpenFilePicker = async () => [{ getFile: async () => ({ name: "p.json", lastModified: A.f, text: async () => A.t }), createWritable: async () => { let n = ""; return { write: async t => { n += t; }, close: async () => { A.t = n; A.f++; } }; } }];
  });
  await p.click("#abrir"); await p.waitForSelector("#tabla tbody tr");
  const estado = () => p.textContent("#estado"), pest = t => p.click(`#pestanas button:text-is("${t}")`), elige = id => p.click(`#tabla button.id:text-is("${id}")`);
  const nuevo = async (t, base, id) => { await pest(t); await elige(base); await p.click("#duplicar"); await p.fill('[aria-label="Id nuevo"]', id); await p.click('#ficha form button'); };
  const celda = (id, c) => p.locator(`#tabla [aria-label="${id} ${c}"]`), guarda = () => p.isEnabled("#guardar");
  assert.equal(await p.evaluate(() => fallos.length), 0, "el proyecto de siempre no puede dar avisos: " + JSON.stringify(await p.evaluate(() => fallos.slice(0, 5))));
  const ref = await p.evaluate(() => Object.fromEntries(["TablasLoot.*.Entradas.[].ItemId", "Recetas.*.Resultado", "Items.*.Icono", "Items.*.ArmaId", "Enemigos.*.Loot.Tabla", "Encuentros.*.Tipos.[].Tipo"].map(k => [k, S.pat[k].ref && S.pat[k].ref.n])));
  assert.deepEqual(ref, { "TablasLoot.*.Entradas.[].ItemId": "Items", "Recetas.*.Resultado": "Items", "Items.*.Icono": ref["Items.*.Icono"], "Items.*.ArmaId": "Armas", "Enemigos.*.Loot.Tabla": "TablasLoot", "Encuentros.*.Tipos.[].Tipo": "Enemigos" }); assert(/^dibujos de/.test(ref["Items.*.Icono"]), "el icono no se comprueba");
  assert.equal(await p.evaluate(() => S.pat["Recetas.*.Coste"].mapa.n), "Items");

  await nuevo("Objetos", "Cinta", "Cinta"); assert(/Ya existe/.test(await p.textContent("#ficha [role=alert]")), "pisa uno que existe");
  await p.fill('[aria-label="Id nuevo"]', "Cinta ñ"); await p.click("#ficha form button"); assert(/sin espacios/.test(await p.textContent("#ficha [role=alert]")));
  await p.fill('[aria-label="Id nuevo"]', "PruebaCinta"); await p.click("#ficha form button");
  await p.fill('#ficha [aria-label="PruebaCinta Nombre"]', "Cinta de prueba"); await p.fill('#ficha [aria-label="Items.Nombre en inglés"]', "Test tape");
  await celda("PruebaCinta", "Valor").fill("-5"); assert(!await guarda(), "deja guardar un valor negativo");
  await celda("PruebaCinta", "Valor").fill(""); assert(!await guarda(), "deja guardar un numero vacio");
  await celda("PruebaCinta", "Valor").fill("30"); assert(await guarda(), await p.textContent("#avisos"));
  await p.fill('#ficha [aria-label="PruebaCinta Icono"]', "NoExiste"); assert(!await guarda(), "deja guardar un icono que no existe");
  await p.fill('#ficha [aria-label="PruebaCinta Icono"]', "Cinta");
  await pest("Botín"); await elige("Contenedor_Basico"); const n = await p.evaluate(() => baja(DG, "TablasLoot.Contenedor_Basico.Entradas").children.length);
  await p.click('#ficha button:text-is("+ Añadir")'); await p.fill(`#ficha [aria-label="Contenedor_Basico Entradas ${n} ItemId"]`, "PruebaCintaa"); assert(!await guarda(), "deja guardar un objeto que no existe");
  await p.fill(`#ficha [aria-label="Contenedor_Basico Entradas ${n} ItemId"]`, "PruebaCinta");
  await p.fill(`#ficha [aria-label="Contenedor_Basico Entradas ${n} Min"]`, "9"); await p.fill(`#ficha [aria-label="Contenedor_Basico Entradas ${n} Max"]`, "2"); assert(!await guarda(), "deja guardar un minimo mayor que el maximo");
  await p.fill(`#ficha [aria-label="Contenedor_Basico Entradas ${n} Min"]`, "1");
  await nuevo("Recetas", "Rec_Cinta", "Rec_Prueba"); await celda("Rec_Prueba", "Resultado").fill("PruebaCinta"); await p.locator("#ficha details select").first().selectOption("Cables");
  await nuevo("Armas", "Pistola", "PruebaRevolver"); await celda("PruebaRevolver", "Dano").fill("35");
  await nuevo("Enemigos", "RobotGuardia", "PruebaRobot"); await celda("PruebaRobot", "Stats.Vida").fill("50"); await celda("PruebaRobot", "Equipo.Arma1").fill("Arma_PruebaRevolver");
  await nuevo("Enemigos", "Skorn", "PruebaFuera"); await p.click('#ficha button:text-is("Borrar")');
  await nuevo("Grupos de enemigos", "Ronda_Robots", "Ronda_Prueba"); await p.fill('#ficha [aria-label="Ronda_Prueba Tipos 0 Tipo"]', "PruebaRobot");
  if (process.argv[3]) { await pest("Armas"); await elige("PruebaRevolver"); await p.screenshot({ path: process.argv[3] }); }
  assert(await guarda(), await p.textContent("#avisos")); await p.click("#guardar"); await p.waitForFunction(() => !sucio); assert(/Guardado/.test(await estado()), await estado());
  const sale = await p.evaluate(() => archivo.t);

  await pest("Objetos"); await celda("Cinta", "Valor").fill("9"); await p.evaluate(() => { archivo.f = 99; }); await p.click("#guardar"); await p.waitForFunction(() => /ha cambiado/.test($("estado").textContent)); // GDevelop guardo entre medias
  assert.equal(await p.evaluate(() => archivo.t), sale, "pisa un archivo que ha cambiado fuera");
  await p.evaluate(() => { fecha = 99; }); await p.click("#original"); await p.waitForFunction(() => !sucio); assert(await p.evaluate(() => archivo.t) === texto, "Volver al original no lo deja igual");
  await b.close(); assert.deepEqual(mal, []);

  // solo ha cambiado lo que se ha tocado
  const A = JSON.parse(texto), B = JSON.parse(sale), dg = q => q.variables.find(v => v.name === "DatosGame"), h = (v, k) => v.children.find(c => c.name === k);
  Object.keys(A).filter(k => !["variables", "objects", "objectsGroups", "objectsFolderStructure"].includes(k)).forEach(k => assert.equal(JSON.stringify(B[k]), JSON.stringify(A[k]), "ha cambiado " + k));
  dg(A).children.filter(r => r.name !== "Idiomas").forEach(r => r.children && r.children.forEach((e, i) => { if (e.name !== "Contenedor_Basico") assert.equal(JSON.stringify(h(dg(B), r.name).children[i]), JSON.stringify(e), "ha cambiado " + r.name + "." + e.name); }));
  assert.equal(B.objects.length, A.objects.length + 1); assert(!sale.includes("PruebaFuera"), "queda algo de lo borrado"); assert(sale.includes("Test tape"));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "ls_editor_"));
  try {
    fs.symlinkSync(path.join(path.dirname(json), "assets"), path.join(tmp, "assets"), "junction"); fs.writeFileSync(path.join(tmp, "p.json"), sale);
    for (const v of ["datos", "enemigos", "mapa", "librerias"]) { const r = spawnSync(process.platform === "win32" ? "python" : "python3", ["-I", path.join(__dirname, v + ".py"), path.join(tmp, "p.json")], { encoding: "utf8" }); assert.equal(r.status, 0, v + ".py: " + (r.stdout + r.stderr).slice(-1500)); }
  } finally { if (process.env.LS_SALIDA) fs.copyFileSync(path.join(tmp, "p.json"), process.env.LS_SALIDA); fs.rmSync(tmp, { recursive: true, force: true }); }
  console.log("OK editor: crea, avisa, guarda solo lo tocado y lo guardado pasa los validadores");
})().catch(e => { console.error(String(e.stack || e).slice(0, 3000)); process.exit(1); });
