"""Fase 70 (bloque A de la consolidacion, ADR-037): panel de saqueo sin pausa y busqueda objeto a objeto.
- Cajas y cuerpos (solo en expedicion): F abre el panel al momento. Sin lupa ni cuenta atras por caja (Contenedores.<Tipo>.Busqueda deja de usarse).
- Al tirar el botin cada objeto lleva Busqueda {Resto, Total} (s). Sin el campo = revelado (cajas viejas, lo que mete el jugador, el Santuario).
  Se busca UNO a la vez en orden de cuadricula (fila y luego columna); al revelarse (se borra el campo) empieza el siguiente. Lo hace lsInv.buscar.
- Tiempo = lsInv.tiempoSaqueo, la misma formula que la recogida del suelo con otra config: Config.Saqueo.Revelar {Base, PorCelda, PorRareza,
  PorValor, Categoria{Cat: factor}, Min, Max}; Items.<Id>.TiempoBusqueda lo fija. Config.Saqueo.Recogida y lsRecogida no cambian de comportamiento.
- Panel de saqueo = contexto aparte en Sis_Inventario (abrir(..., saqueo)): no pone Pausa, escala de tiempo 0, zoom ni menu de pausa. Sis_Contenedores
  (dueño del contexto, U.saqueo) avanza la busqueda, apaga disparar/recargar/armas y pide cerrar (U.cerrar) al moverte, rodar, recibir dano, alejarte
  (Config.Saqueo.CierreDistancia), perder el objetivo, morir o pulsar F. Tab y Esc cierran como siempre. Sis_Inventario dibuja el desconocido (casilla gris con ?)
  y no deja arrastrarlo, moverlo, apilar sobre el ni ver su ficha.
Uso: python3 Herramientas/fases/fase70_busqueda.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, *pares):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand)); b = cand[0]; t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:80], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")
def corta(marca, desde, hasta, nuevo):  # sustituye el trozo [desde, hasta) del bloque
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand)); b = cand[0]; t = "\n".join(b["inlineCode"])
    i, j = t.index(desde), t.index(hasta); assert t.count(desde) == 1 and i < j
    b["inlineCode"] = (t[:i] + nuevo + t[j:]).split("\n")

# ---------- datos ----------
DG = gvar(p, "DatosGame"); SQ = child(child(DG, "Config"), "Saqueo"); assert child(SQ, "Revelar") is None, "ya aplicada"
SQ["children"].append(V("Revelar", {"Base": 0.8, "PorCelda": 0.25, "PorRareza": 0.4, "PorValor": 0.004, "Categoria": {"Armas": 1.25}, "Min": 0.6, "Max": 6}))
SQ["children"].append(V("CierreDistancia", 64))
TI = child(child(DG, "Textos"), "Inventario"); TE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Inventario")
TI["children"].append(V("AyudaSaqueo", "Buscando objeto a objeto, el mundo sigue en marcha. Lo gris esta sin descubrir.   Moverte, rodar, recibir dano o alejarte cierra el panel (el progreso se guarda)   Clic derecho o doble toque: mover rapido   F/Tab/Esc: cerrar"))
TE["children"].append(V("AyudaSaqueo", "Searching one item at a time, the world keeps running. Grey = not found yet.   Moving, rolling, taking damage or walking away closes the panel (progress is kept)   Right click or double tap: quick move   F/Tab/Esc: close"))

# ---------- lsInv v19 (Sis_Objetos) ----------
parchea("// Sis_Objetos: libreria compartida",
  ("if (game.lsInv && game.lsInv.version === 18) return;", "if (game.lsInv && game.lsInv.version === 19) return;"),
  ("    version: 18,", "    version: 19,"),
  # meter no apila sobre un objeto sin descubrir
  ("if (e.ItemId !== inst.ItemId || e.Cantidad >= max) continue;", "if (e.ItemId !== inst.ItemId || e.Cantidad >= max || e.Busqueda) continue; // un objeto sin descubrir no se apila"),
  # el tiempo de busqueda ya no sale del tipo de contenedor
  ("w: c.Ancho, h: c.Alto, Busqueda: c.Busqueda || 0, Almacen: c.Almacen === 1 };", "w: c.Ancho, h: c.Alto, Almacen: c.Almacen === 1 };"),
  ("// Tipo de contenedor (DatosGame.Contenedores) -> { Nombre, TablaLoot, w, h, Busqueda (s de busqueda en un mapa) }", "// Tipo de contenedor (DatosGame.Contenedores) -> { Nombre, TablaLoot, w, h, Almacen }"))
b = [x for x in TODOS if "// Sis_Objetos: libreria compartida" in "\n".join(x["inlineCode"])][0]
t = "\n".join(b["inlineCode"])
i = t.index("    // Segundos para recoger un objeto del suelo (fase 65)"); j = t.index("    perfilDefecto: function () {")
assert t.count("    tiempoRecogida: function (id) {") == 1 and t.count("    // Segundos para recoger un objeto del suelo (fase 65)") == 1
nuevo = '''    // Formula comun de tiempos de saqueo: Base + (celdas-1) x PorCelda + Rareza x PorRareza + Valor x PorValor, por el factor de Categoria[<categoria del almacen>],
    // entre Min y Max (Max 0 = al momento). PorValor y Categoria son opcionales. campo = Items.<Id>.<campo> fija el tiempo de ese objeto.
    tiempoSaqueo: function (id, c, campo) {
      const d = L.def(id);
      if (d && typeof d[campo] === "number") return Math.max(0, d[campo]);
      const t = (c.Base + ((d ? d.Ancho * d.Alto : 1) - 1) * c.PorCelda + ((d && d.Rareza) || 0) * c.PorRareza + ((d && d.Valor) || 0) * (c.PorValor || 0)) * ((c.Categoria && c.Categoria[L.categoria(id)]) || 1);
      return Math.min(c.Max, Math.max(c.Min, t));
    },
    // Segundos para recoger un objeto del suelo (fase 65): Items.<Id>.TiempoRecogida o Config.Saqueo.Recogida
    tiempoRecogida: function (id) { return L.tiempoSaqueo(id, G().get("DatosGame").getChild("Config").getChild("Saqueo").getChild("Recogida").toJSObject(), "TiempoRecogida"); },
    // Segundos para descubrir un objeto dentro de una caja o cuerpo (fase 70): Items.<Id>.TiempoBusqueda o Config.Saqueo.Revelar
    tiempoBusqueda: function (id) { return L.tiempoSaqueo(id, G().get("DatosGame").getChild("Config").getChild("Saqueo").getChild("Revelar").toJSObject(), "TiempoBusqueda"); },
    // Busqueda por objeto (ADR-037): e.Busqueda = { Resto, Total } mientras no esta descubierto; sin el campo = descubierto.
    oculto: function (e) { return !!(e && e.Busqueda); },
    // Marca como sin descubrir todo lo que haya en la lista (recien tirado el botin); tiempo 0 = descubierto
    preparaBusqueda: function (arrVar) {
      const lista = arr(arrVar);
      lista.forEach(function (e) { const t = L.tiempoBusqueda(e.ItemId); if (t > 0) e.Busqueda = { Resto: t, Total: t }; });
      arrVar.fromJSObject(lista);
    },
    // Indice del objeto que se esta buscando: el primero sin descubrir en orden de cuadricula (fila y luego columna); -1 si no queda ninguno
    siguiente: function (lista) {
      let k = -1;
      lista.forEach(function (e, i) { if (L.oculto(e) && (k < 0 || e.Y < lista[k].Y || (e.Y === lista[k].Y && e.X < lista[k].X))) k = i; });
      return k;
    },
    // Avanza dt segundos la busqueda del objeto actual; al llegar a 0 se descubre y el siguiente empieza solo. -> { activo, revelado }
    buscar: function (arrVar, dt) {
      const lista = arr(arrVar), k = L.siguiente(lista);
      if (k < 0) return { activo: false, revelado: false };
      const resto = lista[k].Busqueda.Resto - dt;
      if (resto > 0) { arrVar.getChild(k).getChild("Busqueda").getChild("Resto").setNumber(resto); return { activo: true, revelado: false }; }
      delete lista[k].Busqueda; arrVar.fromJSObject(lista);
      return { activo: true, revelado: true };
    },
'''
b["inlineCode"] = (t[:i] + nuevo + t[j:]).split("\n")

# ---------- Sis_Contenedores ----------
M = "// Sis_Contenedores (Santuario y mapas)"
parchea(M,
  ("// Cuerpo (restos de un enemigo, los crea loot_enemigos.js): se busca igual que una caja con su TablaLoot.\n// El botin se tira la primera vez que se abre y queda en { Tipo, Contenido, Buscado, Progreso } por Id de caja (variable de instancia Id;",
   "// Cuerpo (restos de un enemigo, los crea loot_enemigos.js): se abre igual que una caja con su TablaLoot.\n// El botin se tira la primera vez que se abre y queda en { Tipo, Contenido, Buscado } por Id de caja (variable de instancia Id;"),
  # contexto de saqueo: va antes de los retornos por pausa para poder cerrar al morir
  ("  if (est.getChild(\"Pausa\").getAsNumber() === 1 || est.getChild(\"Muerte\").getAsNumber() >= 1) { runtimeScene.lsRecogida = null; return; } // abrir el inventario corta la recogida\n  if (runtimeScene.lsExpedicion && g.get(\"Expedicion\").getChild(\"Estado\").getAsString() !== \"EnCurso\") return;\n", ""),
  ("  const tecla = \"[color=#ffdd00][b]［\" + ETQ + \"］[/b][/color] \";\n",
   "  const tecla = \"[color=#ffdd00][b]［\" + ETQ + \"］[/b][/color] \";\n"
   "  // ---------- Panel de saqueo abierto (ADR-037): el mundo NO se pausa ----------\n"
   "  // Sis_Inventario lo dibuja (U.saqueo = { o: caja o cuerpo del mundo }). Aqui se avanza la busqueda (lsInv.buscar: un objeto a la vez) y se decide cerrarlo (U.cerrar = true):\n"
   "  // moverte o rodar (teclas de direccion, no el empuje), dano, alejarte (Config.Saqueo.CierreDistancia), objetivo perdido, muerte, pausa o F. Sin disparar ni recargar mientras esta abierto.\n"
   "  const Us = runtimeScene.lsInvUI;\n"
   "  if (Us && Us.abierto && Us.saqueo) {\n"
   "    const S0 = Us.saqueo, I0 = g.get(\"Input\"), pv0 = player.getVariables(), V0 = pv0.get(\"Vida\");\n"
   "    runtimeScene.lsBuscando = false; runtimeScene.lsRecogida = null;\n"
   "    [\"Disparo\", \"DisparoSoltar\", \"Recargar\", \"Arma1\", \"Arma2\"].forEach(function (k) { I0.getChild(k).setNumber(0); });\n"
   "    const vida = { a: V0.getChild(\"Actual\").getAsNumber(), m: V0.getChild(\"Maxima\").getAsNumber() };\n"
   "    const dano = pv0.get(\"Dano\").getChild(\"Pendiente\").getAsNumber() > 0 || (!!S0.vida && vida.m === S0.vida.m && vida.a < S0.vida.a - 0.001); // sin falsos cierres al cambiar de pieza (cambia la maxima)\n"
   "    S0.vida = vida;\n"
   "    const mueve = [\"Derecha\", \"Izquierda\", \"Arriba\", \"Abajo\", \"Rodar\"].some(function (k) { return I0.getChild(k).getAsNumber() === 1; }) || pv0.get(\"Rodar\").getChild(\"Activo\").getAsNumber() === 1;\n"
   "    const lejos = Math.hypot(S0.o.getCenterXInScene() - player.getCenterXInScene(), S0.o.getCenterYInScene() - player.getCenterYInScene()) > g.get(\"DatosGame\").getChild(\"Config\").getChild(\"Saqueo\").getChild(\"CierreDistancia\").getAsNumber();\n"
   "    const motivo = runtimeScene.getObjects(S0.o.getName()).indexOf(S0.o) < 0 ? \"objetivo perdido\" : est.getChild(\"Muerte\").getAsNumber() >= 1 ? \"muerte\" : est.getChild(\"Pausa\").getAsNumber() === 1 ? \"pausa\" :\n"
   "      mueve ? \"movimiento\" : dano ? \"dano\" : lejos ? \"lejos\" : I0.getChild(\"Interactuar\").getAsNumber() === 1 ? \"F\" : \"\";\n"
   "    if (motivo) { dbg(\"panel de saqueo cerrado: \" + motivo); Us.cerrar = true; }\n"
   "    else { const r = L.buscar(Us.otro, runtimeScene.getTimeManager().getElapsedTime() / 1000); if (r.activo) runtimeScene.lsBuscando = true; if (r.revelado) Us.sucio = true; } // lsBuscando = el ruido de Config.Ruido.Buscar\n"
   "    return;\n"
   "  }\n"
   "  if (est.getChild(\"Pausa\").getAsNumber() === 1 || est.getChild(\"Muerte\").getAsNumber() >= 1) { runtimeScene.lsRecogida = null; return; } // abrir el inventario corta la recogida\n"
   "  if (runtimeScene.lsExpedicion && g.get(\"Expedicion\").getChild(\"Estado\").getAsString() !== \"EnCurso\") return;\n"),
  ("  // En un mapa hay que BUSCAR antes de ver el botin: lupa con cuenta atras (DatosGame.Contenedores.<Tipo>.Busqueda, segundos).\n  // Moverse, disparar o recibir dano la corta (el progreso se conserva). En el Santuario se abre al momento.\n",
   "  // F abre el panel al momento. En un mapa (ADR-037) cada objeto sale sin descubrir y se busca dentro del panel (arriba); en el Santuario sale todo descubierto.\n"),
  ("  const abrir = function (b) {", "  const abrir = function (b, o) {"),
  ("    r.getChild(\"Tipo\").setString(b.tipo);\n    if (nuevo) { // botin tirado una sola vez\n      lista.fromJSObject([]);\n      L.tirar(b.def.TablaLoot).forEach(function (e) { L.meter(lista, e, b.def); });\n    }\n",
   "    r.getChild(\"Tipo\").setString(b.tipo);\n    if (enExp) r.getChild(\"Buscado\").setNumber(1); // abierta: la cuenta el resumen de la expedicion (Sis_Expedicion)\n    if (nuevo) { // botin tirado una sola vez\n      lista.fromJSObject([]);\n      L.tirar(b.def.TablaLoot).forEach(function (e) { L.meter(lista, e, b.def); });\n      if (enExp) L.preparaBusqueda(lista); // cada objeto con su propio tiempo, sin descubrir\n    }\n"),
  ("    U.pedir = { lista: lista, tipo: b.def, titulo: b.def.Nombre };", "    U.pedir = { lista: lista, tipo: b.def, titulo: b.def.Nombre, saqueo: enExp ? { o: o } : null };"),
  ("    const total = enExp ? (b.def.Busqueda || 0) : 0;\n    const buscado = total <= 0 || (r && r.getChild(\"Buscado\").getAsNumber() === 1);\n", ""),
  ("    const resto = r ? Math.max(0, total - r.getChild(\"Progreso\").getAsNumber()) : total;\n", ""),
  ("accion: buscado ? tx(abierto ? \"Registrar\" : \"Abrir\") : tx(\"Buscar\") + \" (\" + resto.toFixed(1) + \"s)\",\n      usar: function () { dbg((buscado ? \"abrir \" : \"buscar \") + b.id); if (buscado) abrir(b); else runtimeScene.lsBusqueda = { o: o, b: b, total: total }; } };",
   "accion: tx(abierto ? \"Registrar\" : \"Abrir\"), usar: function () { dbg(\"abrir \" + b.id); abrir(b, o); } };"),
  ("  if (!runtimeScene.lsBusqueda && !runtimeScene.lsRecogida) FUENTES.forEach(", "  if (!runtimeScene.lsRecogida) FUENTES.forEach("),
  ("  // Objetivos validos a tu alcance (no mientras buscas o recoges)", "  // Objetivos validos a tu alcance (no mientras recoges)"))
corta(M, "  const B = runtimeScene.lsBusqueda;", "  // ---------- Saqueo contextual (fase 65)", "  runtimeScene.lsBuscando = false;\n")

# ---------- Sis_Inventario ----------
parchea("// Sis_Inventario (interfaz): inventario por cuadricula.",
  ("// shortcut: sin rotar objetos ni dividir pilas;",
   "// Panel de saqueo (ADR-037, expedicion): abrir(..., saqueo) NO pausa (ni escala de tiempo, menu de pausa o zoom); Sis_Contenedores lo gobierna (U.saqueo, U.cerrar).\n"
   "// Los objetos con Busqueda se dibujan como casilla gris con ? y no se arrastran, mueven ni apilan; su ficha no sale.\n// shortcut: sin rotar objetos ni dividir pilas;"),
  ("  const abrir = function (lista, tipo, titulo, tienda, menu) {", "  const abrir = function (lista, tipo, titulo, tienda, menu, saqueo) {"),
  ("drag: null, sucio: true, mAntes: true, dAntes: true });\n    est.getChild(\"Pausa\").setNumber(1);\n    est.getChild(\"UIAbierta\").setNumber(1);\n",
   "drag: null, sucio: true, mAntes: true, dAntes: true, saqueo: saqueo || null, cerrar: false });\n    est.getChild(\"UIAbierta\").setNumber(1);\n    if (saqueo) return; // panel de saqueo: el mundo sigue\n    est.getChild(\"Pausa\").setNumber(1);\n"),
  ("    Object.assign(U, { abierto: false, otro: null, tienda: null, menu: null, drag: null, soltarUIA: true });\n",
   "    Object.assign(U, { abierto: false, otro: null, tienda: null, menu: null, drag: null, soltarUIA: true });\n    if (U.saqueo) { U.saqueo = null; U.cerrar = false; return; } // no habia pausa que deshacer\n"),
  ("  if (U.pedir && puedeAbrir()) { const p = U.pedir; U.pedir = null; U.pedirN = 0; abrir(p.lista, p.tipo, p.titulo, p.tienda, p.menu); }",
   "  if (U.abierto && U.cerrar) { cerrar(); return; } // lo pide Sis_Contenedores (panel de saqueo)\n  if (U.pedir && puedeAbrir()) { const p = U.pedir; U.pedir = null; U.pedirN = 0; abrir(p.lista, p.tipo, p.titulo, p.tienda, p.menu, p.saqueo); }"),
  ("return { e: e, x: p.x + e.X * C, y: p.y + e.Y * C, w: t.w * C, h: t.h * C }; });", "return { e: e, x: p.x + e.X * C, y: p.y + e.Y * C, w: t.w * C, h: t.h * C, oculto: L.oculto(e) }; });"),
  ("const itemBajo = panelBajo ? items(panelBajo).find(function (r) { return dentro(r, r.w, r.h); }) : null;", "const itemBajo = panelBajo ? items(panelBajo).find(function (r) { return !r.oculto && dentro(r, r.w, r.h); }) : null; // un objeto sin descubrir no se toca"),
  ("const iB = pB ? items(pB).find(function (r) { return dentro(r, r.w, r.h); }) : null;", "const iB = pB ? items(pB).find(function (r) { return !r.oculto && dentro(r, r.w, r.h); }) : null;"),
  ("  const firma = (robot ?", "  const lstS = U.saqueo && U.otro ? U.otro.toJSObject() : null, sigI = lstS ? L.siguiente(lstS) : -1, sigUid = sigI >= 0 ? lstS[sigI].uid : \"\"; // objeto que se busca ahora (panel de saqueo)\n  const sigTxt = sigI >= 0 ? sigUid + Math.ceil(lstS[sigI].Busqueda.Resto) : \"\";\n  const firma = (robot ?"),
  (": \"\"); // se redibujan los textos si cambia el estado (p. ej. al poner una pieza)", ": \"\") + \"|\" + sigTxt; // se redibujan los textos si cambia el estado (p. ej. al poner una pieza o la cuenta atras de la busqueda)"),
  ("  rect(ox, oy, W, H, \"0;0;0\", 90, null); // oscurece la escena: el foco queda en el jugador y los paneles", "  if (!U.saqueo) rect(ox, oy, W, H, \"0;0;0\", 90, null); // oscurece la escena: el foco queda en el jugador y los paneles (en el saqueo se ve el mundo)"),
  ("    items(p).forEach(function (r) {\n      const du = L.dur(r.e);",
   "    items(p).forEach(function (r) {\n"
   "      if (r.oculto) { // sin descubrir: casilla gris; el que se busca ahora lleva borde amarillo y barra de progreso\n"
   "        const act = r.e.uid === sigUid, B = r.e.Busqueda, f = B.Total > 0 ? Math.max(0, Math.min(1, 1 - B.Resto / B.Total)) : 0;\n"
   "        rect(r.x + 1, r.y + 1, r.w - 2, r.h - 2, \"58;58;64\", 240, act ? \"255;221;0\" : \"90;90;98\");\n"
   "        if (act) { rect(r.x + 4, r.y + r.h - 9, r.w - 8, 5, \"16;16;20\", 255, null); rect(r.x + 4, r.y + r.h - 9, (r.w - 8) * f, 5, \"255;221;0\", 255, null); }\n"
   "        return;\n"
   "      }\n"
   "      const du = L.dur(r.e);"),
  ("  const dibujarItem = function (r) {\n    const e = r.e, def = L.def(e.ItemId), creados = [];",
   "  const dibujarItem = function (r) {\n"
   "    if (r.oculto) { // sin identidad: solo ? y, en el que se busca, los segundos que faltan\n"
   "      const q = texto(\"?\", 0, 0, 24); q.setPosition(r.x + (r.w - q.getWidth()) / 2, r.y + (r.h - q.getHeight()) / 2 - 4);\n"
   "      const sg = r.e.uid === sigUid ? texto(Math.ceil(r.e.Busqueda.Resto) + \"s\", 0, 0, 12) : null; if (sg) sg.setPosition(r.x + r.w - sg.getWidth() - 4, r.y + 3);\n"
   "      return sg ? [q, sg] : [q];\n"
   "    }\n"
   "    const e = r.e, def = L.def(e.ItemId), creados = [];"),
  ("texto(U.menu && U.menu.tipo === \"equipo\" ? tx(\"AyudaEquipo\")", "texto(U.saqueo ? tx(\"AyudaSaqueo\") : U.menu && U.menu.tipo === \"equipo\" ? tx(\"AyudaEquipo\")"))
guardar(p, ruta)
print("fase 70 aplicada")
