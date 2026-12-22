// Menus (Sis_Menu_Comun, fase 119, ADR-054): libreria game.lsMenu, la misma para el menu principal y el de pausa. Raton, teclado y tactil; dibuja solo cuando algo cambia.
//   Menus.Data.<Contexto> = { Inicio, Capa, X (centro del panel), Velo 0-255 (oscurece la escena), Titulo (clave de Textos.Menu), Menus.<Menu> }
//     <Menu> = { Titulo, Panel, Volver (menu anterior; sin el, Atras reanuda en pausa), Botones [...] }   Titulo y Texto = claves de Textos.Menu y Textos.Botones
//       Panel "" = lista de Botones | "partidas" (Menus.Config.Partidas huecos) | "opciones" (lsOpciones) | "texto" (Contenido = "Rama.Clave" de Textos)
//       Boton = { Texto, Menu (abre otro menu) o Accion (de ACCIONES), Destino, Escena (solo si el nombre de la escena empieza asi), Si (condicion de COND), Confirma (clave de Textos.Menu: pregunta antes), Peligro 1 }
//   Aspecto: Menus.Config.Estilo. Entrada: Input.Menu* y Input.TeclaNueva (Sis_Input); aqui no se lee ninguna tecla.
//   API: paso(scene, contexto, activo) cada fotograma; partida(n) -> {n, existe, info}; crear/borrar/entrar(scene, n).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsMenu && game.lsMenu.version === 1) return;
  const g = game.getVariables(), M = g.get("Menus"), CFG = M.getChild("Config").toJSObject(), DATA = M.getChild("Data").toJSObject(), E = CFG.Estilo;
  const TX = function (rama, k) { const v = g.get("DatosGame").getChild("Textos").getChild(rama); return k && v.hasChild(k) ? v.getChild(k).getAsString() : ""; };
  const I = function (k) { return g.get("Input").getChild(k).getAsNumber(); };
  const op = function () { return game.lsOpciones; };
  const suena = function (scene, n) {
    const s = g.get("DatosGame").getChild("Sonidos").getChild(n).toJSObject();
    gdjs.evtTools.sound.playSound(scene, s.Recurso, false, g.get("ConfigGame").getChild("Audio").getChild("VolumenSFX").getAsNumber() * s.Volumen, s.TonoMin + Math.random() * (s.TonoMax - s.TonoMin));
  };
  // ---------- Partidas (archivos "Partida<n>") ----------
  const ST = function () { return gdjs.evtTools.storage; }, archivo = function (n) { return "Partida" + n; }, tmp = function (k) { return g.get("Temporal").getChild("GuardarPartida").getChild(k); };
  const partida = function (n) {
    const f = archivo(n), r = { n: n, existe: ST().elementExistsInJSONFile(f, "Meta/Existe"), info: null };
    if (!r.existe || !ST().elementExistsInJSONFile(f, "Perfil")) return r;
    tmp("TempCargaTexto").setString(""); ST().readStringFromJSONFile(f, "Perfil", null, tmp("TempCargaTexto"));
    tmp("TempCargaValor").setNumber(0); ST().readNumberFromJSONFile(f, "Meta/Fecha", null, tmp("TempCargaValor"));
    try { const p = JSON.parse(tmp("TempCargaTexto").getAsString()), s = p.Estadisticas || {}; r.info = { Creditos: p.Creditos | 0, Expediciones: s.Expediciones | 0, Extracciones: s.Extracciones | 0, Fecha: tmp("TempCargaValor").getAsNumber() }; } catch (e) { r.danada = true; }
    return r;
  };
  const ultima = function () { const v = tmp("TempCargaValor"); v.setNumber(0); ST().readNumberFromJSONFile("ConfigGlobal", "Partida/Ultima", null, v); const n = v.getAsNumber(); return n > 0 && partida(n).existe ? n : 0; };
  const viajar = function (scene, destino) {
    const t = g.get("ConfigGame").getChild("Transicion"); t.getChild("TransicionDestino").setString(destino); t.getChild("Espera").setNumber(0.1);
    scene.getVariables().get("UI").getChild("Transiciones").getChild("TransicionEstado").setNumber(1);
    scene.lsMenuUI.saliendo = true;
  };
  const base = function () { return g.get("Partida").getChild("Actual").getChild("EscenaBase").getAsString(); };
  const entrar = function (scene, n) { // si no existe la crea: el perfil nuevo lo pone la carga del Santuario
    const f = archivo(n), A = g.get("Partida").getChild("Actual");
    if (!partida(n).existe) { ST().clearJSONFile(f); ST().writeNumberInJSONFile(f, "Meta/Existe", 1); ST().writeStringInJSONFile(f, "Meta/Nombre", f); ST().writeNumberInJSONFile(f, "Meta/Fecha", Date.now()); }
    ST().writeNumberInJSONFile("ConfigGlobal", "Partida/Ultima", n);
    A.getChild("Archivo").setString(f); A.getChild("SlotActivo").setNumber(n);
    viajar(scene, base());
  };
  const borrar = function (scene, n) { ST().clearJSONFile(archivo(n)); };
  // ---------- Acciones y condiciones de los botones ----------
  const ACCIONES = {
    Reanudar: function (scene) { scene.getVariables().get("EstadosGame").getChild("Flujo").getChild("Solicitud").setString("Continuar"); },
    Continuar: function (scene) { entrar(scene, ultima()); },
    Viajar: function (scene, b) { viajar(scene, b.Destino === "@Base" ? base() : b.Destino); } // "Salir" cierra el juego
  };
  const COND = { HayPartida: function () { return ultima() > 0; } };
  const abre = function (S, menu) { S.menu = menu; S.sel = ""; S.popup = null; S.partidas = null; S.v++; S.entra = 0; };
  const pregunta = function (S, texto, si) { S.popup = { texto: texto, si: si, vuelve: S.sel }; S.sel = "no"; S.v++; };
  const cierraPopup = function (S) { S.sel = S.popup.vuelve; S.popup = null; S.v++; };
  // ---------- Contenido: devuelve { caja, titulo, items, textos, rects } en pixeles de pantalla ----------
  const construye = function (scene, S) {
    const C = DATA[S.ctx], W = game.getGameResolutionWidth(), H = game.getGameResolutionHeight(), P = { items: [], textos: [], rects: [] };
    const caja = function (w, h) { P.caja = { x: Math.max(20, Math.min(W - 20 - w, C.X - w / 2)), y: Math.max(20, (H - h) / 2), w: w, h: h }; return P.caja; };
    const item = function (id, x, y, w, h, t, act, mas) { P.items.push(Object.assign({ id: id, x: x, y: y, w: w, h: h, t: t, act: act }, mas)); };
    if (S.popup) {
      const b = caja(460, 190), w = 190; P.textos.push({ s: S.popup.texto, x: b.x + 24, y: b.y + 32, tam: 18, ancho: b.w - 48, c: E.TextoSel, al: "center" });
      item("no", b.x + 24, b.y + b.h - 66, w, E.Alto, TX("Botones", "No"), function () { cierraPopup(S); }, { al: "center" });
      item("si", b.x + b.w - 24 - w, b.y + b.h - 66, w, E.Alto, TX("Botones", "Si"), function () { const si = S.popup.si; cierraPopup(S); si(); }, { al: "center", peligro: true });
      return P;
    }
    const D = C.Menus[S.menu]; P.titulo = TX("Menu", D.Titulo || C.Titulo); P.grande = !D.Titulo && !!C.Titulo;
    const atras = function (b) { if (D.Volver) item("atras", b.x + 24, b.y + b.h - 24 - E.Alto, 170, E.Alto, TX("Botones", "Atras"), function () { abre(S, D.Volver); }, { al: "center" }); };
    if (D.Panel === "partidas") {
      if (!S.partidas) { S.partidas = []; for (let n = 1; n <= CFG.Partidas; n++) S.partidas.push(partida(n)); }
      const b = caja(620, 84 + S.partidas.length * 84 + E.Alto + 32);
      S.partidas.forEach(function (q, i) {
        const y = b.y + 76 + i * 84, f = q.info, fecha = f && f.Fecha > 0 ? new Date(f.Fecha).toLocaleDateString(game.lsIdioma ? game.lsIdioma.actual : undefined) : "";
        const sub = !q.existe ? TX("Menu", "PartidaVacia") : q.danada ? TX("Menu", "PartidaDanada") : f ? TX("Menu", "PartidaInfo").replace("{creditos}", f.Creditos).replace("{expediciones}", f.Expediciones).replace("{extracciones}", f.Extracciones) : TX("Menu", "PartidaNueva");
        item("partida" + q.n, b.x + 24, y, b.w - 48 - (q.existe ? 122 : 0), 72, TX("Menu", "Partida").replace("{n}", q.n), function () { entrar(scene, q.n); }, { sub: sub, der: fecha, apagado: !q.existe });
        if (q.existe) item("borrar" + q.n, b.x + b.w - 24 - 112, y, 112, 72, TX("Botones", "Borrar"), function () { pregunta(S, TX("Menu", "BorrarPartida").replace("{n}", q.n), function () { borrar(scene, q.n); S.partidas = null; S.sel = "partida" + q.n; S.v++; }); }, { al: "center", peligro: true });
      });
      atras(b);
    } else if (D.Panel === "opciones") {
      const O = op(), b = caja(700, 540), cats = O.categorias(); if (cats.indexOf(S.cat) < 0) S.cat = cats[0];
      const tw = (b.w - 48 - (cats.length - 1) * 6) / cats.length;
      cats.forEach(function (c, i) { item("cat" + c, b.x + 24 + i * (tw + 6), b.y + 72, tw, 34, TX("Opciones", "Cat" + c), function () { S.cat = c; S.v++; }, { al: "center", activo: c === S.cat }); });
      const ids = O.lista(S.cat), filas = 8, cols = Math.ceil(ids.length / filas), w = (b.w - 48 - (cols - 1) * 12) / cols;
      ids.forEach(function (id, i) {
        const d = O.def(id), x = b.x + 24 + Math.floor(i / filas) * (w + 12), y = b.y + 120 + (i % filas) * 38, tecla = d.Tipo === "tecla";
        const barra = d.Tipo === "barra" ? { x: x + w * 0.45, w: w * 0.55 - 76, f: O.frac(id) } : null;
        item(id, x, y, w, 34, TX("Opciones", id), barra ? null : tecla ? function () { S.espera = id; S.v++; } : function () { O.mover(scene, id, 1); S.v++; },
          { opcion: id, barra: barra, der: S.espera === id ? TX("Menu", "PulsaTecla") : O.texto(id), flechas: d.Tipo === "interruptor" || d.Tipo === "idioma", ayuda: TX("OpcionesAyuda", id), mover: tecla ? null : function (dir) { if (O.mover(scene, id, dir)) S.v++; } });
      });
      item("restablecer", b.x + b.w - 24 - 200, b.y + b.h - 24 - E.Alto, 200, E.Alto, TX("Botones", "Restablecer"), function () { O.restablecer(scene, S.cat); S.v++; }, { al: "center" });
      P.ayudaY = b.y + b.h - 24 - E.Alto - 34; atras(b);
    } else if (D.Panel === "texto") {
      const b = caja(560, 440), k = D.Contenido.split("."); P.textos.push({ s: TX(k[0], k[1]), x: b.x + 24, y: b.y + 84, tam: 18, ancho: b.w - 48, c: E.Texto, al: "center" }); atras(b);
    } else {
      const bs = D.Botones.filter(function (q) { return (!q.Escena || scene.getName().indexOf(q.Escena) === 0) && (!q.Si || COND[q.Si]()); }), alto = P.grande ? 116 : 76;
      const b = caja(E.Ancho, alto + bs.length * (E.Alto + E.Separacion) + 18);
      bs.forEach(function (q, i) {
        const hacer = function () { if (q.Menu) abre(S, q.Menu); else ACCIONES[q.Accion](scene, q); };
        item(q.Texto, b.x + 24, b.y + alto + i * (E.Alto + E.Separacion), b.w - 48, E.Alto, TX("Botones", q.Texto), q.Confirma ? function () { pregunta(S, TX("Menu", q.Confirma), hacer); } : hacer, { peligro: q.Peligro === 1 });
      });
    }
    return P;
  };
  // Boton mas cercano en una direccion (vale para listas, columnas y pestanas); arriba/abajo da la vuelta al llegar al final
  const vecino = function (P, a, dx, dy) {
    const cx = a.x + a.w / 2, cy = a.y + a.h / 2; let mejor = null, m = Infinity;
    [1, -1].some(function (vuelta) {
      P.items.forEach(function (b) {
        if (b === a) return;
        const ex = b.x + b.w / 2 - cx, ey = b.y + b.h / 2 - cy, av = dx ? ex * dx : ey * dy, solapa = dx ? Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) : Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
        if (vuelta > 0 ? av <= 1 || (dx && solapa <= 0) : dx || av >= -1) return;
        const c = av + (solapa > 0 ? 0 : -solapa * 3) + Math.abs(dx ? ey : ex) * 0.01; if (c < m) { m = c; mejor = b; }
      });
      return !!mejor;
    });
    return mejor;
  };
  const pulsa = function (scene, S, it) { if (!it || !it.act) return; suena(scene, "MenuAceptar"); it.act(); };
  const barra = function (scene, S, it, x) { const l = op().limites(op().def(it.opcion)); if (op().poner(scene, it.opcion, l[0] + (l[1] - l[0]) * Math.max(0, Math.min(1, (x - it.barra.x) / it.barra.w)))) S.v++; };
  const entrada = function (scene, S, P) {
    const x = I("MenuX"), y = I("MenuY"), pulsado = I("MenuPulsado") === 1, clic = I("MenuClick") === 1, buscar = function (id) { return P.items.find(function (q) { return q.id === id; }); };
    if (S.quieto) { S.quieto = pulsado; S.mx = x; S.my = y; return; } // lo que abrio el menu (Esc, saltar la intro, un disparo) no pulsa un boton
    if (S.espera) {
      const t = g.get("Input").getChild("TeclaNueva").getAsString();
      if (clic || t.length > 0 && t !== "0") { if (!clic) op().poner(scene, S.espera, t); S.espera = ""; S.v++; suena(scene, "MenuAceptar"); }
      return;
    }
    if (S.arrastra) { const it = buscar(S.arrastra); if (pulsado && it) barra(scene, S, it, x); else S.arrastra = ""; return; }
    if (x !== S.mx || y !== S.my || clic) {
      S.mx = x; S.my = y;
      const it = P.items.find(function (q) { return x >= q.x && x <= q.x + q.w && y >= q.y && y <= q.y + q.h; });
      if (it && it.id !== S.sel) { S.sel = it.id; suena(scene, "MenuMover"); }
      if (it && clic) { if (it.barra) { S.arrastra = it.id; barra(scene, S, it, x); } else pulsa(scene, S, it); return; }
    }
    if (I("Atras") === 1) {
      const D = DATA[S.ctx].Menus[S.menu];
      if (S.popup) cierraPopup(S); else if (D.Volver) abre(S, D.Volver); else if (S.ctx === "Pausa") ACCIONES.Reanudar(scene); else return;
      suena(scene, "MenuAceptar"); return;
    }
    const a = buscar(S.sel), h = I("MenuH"), v = I("MenuV"); if (!a) return;
    if (h && a.mover) { a.mover(h); suena(scene, "MenuMover"); return; }
    if (h || v) { const b = vecino(P, a, v ? 0 : h, v); if (b) { S.sel = b.id; suena(scene, "MenuMover"); } return; }
    if (I("MenuAceptar") === 1) pulsa(scene, S, a);
  };
  // ---------- Dibujo: un lienzo y textos reutilizados ----------
  const dibuja = function (scene, S, P) {
    const C = DATA[S.ctx], W = game.getGameResolutionWidth(), H = game.getGameResolutionHeight(), k = S.entra, b = P.caja; let n = 0;
    if (!S.lienzo) { S.lienzo = scene.createObject("UI_Inv_Dibujo"); S.lienzo.setLayer(C.Capa); S.lienzo.setZOrder(8000); }
    const L = S.lienzo; L.clear();
    const rect = function (x, y, w, h, c, o, bo) { L.setFillColor(c); L.setFillOpacity(o * k); L.setOutlineSize(bo ? 2 : 0); L.setOutlineColor(bo || c); L.setOutlineOpacity(255 * k); L.drawRectangle(x, y, x + w, y + h); };
    const texto = function (s, x, y, tam, c, ancho, al) { // al: "center" / "right" dentro de `ancho`; sin al y con ancho = se envuelve
      const t = S.txt[n] || (S.txt[n] = scene.createObject("UI_Inv_Texto")); n++;
      t.setLayer(C.Capa); t.setZOrder(8001); t.hide(false); t.setCharacterSize(tam); t.setColor(c); t.setOpacity(255 * k); t.setWrapping(!!ancho && al !== "right"); if (ancho) t.setWrappingWidth(ancho); t.setTextAlignment(al === "center" ? "center" : "left"); t.setText(s);
      t.setPosition(x + (al === "center" ? (ancho - t.getWidth()) / 2 : al === "right" ? ancho - t.getWidth() : 0), y); return t;
    };
    if (C.Velo > 0) rect(0, 0, W, H, "0;0;0", C.Velo, null);
    rect(b.x, b.y, b.w, b.h, E.Fondo, E.Opacidad, E.Borde); rect(b.x, b.y, b.w, 4, E.Acento, 255, null);
    if (P.titulo) { texto(P.titulo, b.x + 24, b.y + (P.grande ? 34 : 26), P.grande ? 44 : 24, P.grande ? E.Acento : E.TextoSel, b.w - 48, "center"); if (!P.grande) rect(b.x + 24, b.y + 60, b.w - 48, 1, E.Borde, 255, null); }
    P.textos.forEach(function (t) { texto(t.s, t.x, t.y, t.tam, t.c, t.ancho, t.al); });
    P.items.forEach(function (q) {
      const s = q.id === S.sel, a = s ? S.brillo : 0, ac = q.peligro ? E.Peligro : E.Acento, c = s ? E.TextoSel : q.apagado ? E.Apagado : E.Texto, d = q.al === "center" ? 0 : 8 * a;
      rect(q.x, q.y, q.w, q.h, q.activo ? E.BotonActivo : E.Boton, 235, s ? ac : E.Borde);
      if (s) { rect(q.x, q.y, q.w, q.h, ac, 60 * a, null); rect(q.x, q.y, 5, q.h, ac, 255, null); } else if (q.activo) rect(q.x, q.y + q.h - 3, q.w, 3, E.Acento, 255, null);
      const tam = q.opcion || q.activo !== undefined ? 15 : 18;
      if (q.sub) { texto(q.t, q.x + 18 + d, q.y + 13, 18, c); texto(q.sub, q.x + 18 + d, q.y + 42, 13, E.Apagado); if (q.der) texto(q.der, q.x + 12, q.y + 15, 13, E.Apagado, q.w - 28, "right"); return; }
      const ty = q.y + (q.h - tam) / 2 - 1; if (q.al) texto(q.t, q.x, ty, tam, c, q.w, "center"); else texto(q.t, q.x + 16 + d, ty, tam, c);
      if (q.barra) { const m = q.barra, my = q.y + q.h / 2; rect(m.x, my - 3, m.w, 6, E.Borde, 255, null); rect(m.x, my - 3, m.w * m.f, 6, E.Acento, 255, null); rect(m.x + m.w * m.f - 5, my - 10, 10, 20, s ? E.TextoSel : E.Texto, 255, null); }
      if (q.der) texto(q.flechas ? "< " + q.der + " >" : q.der, q.x + 12, ty, tam, s ? E.TextoSel : E.Acento, q.w - 24, "right");
    });
    const sel = P.items.find(function (q) { return q.id === S.sel; });
    if (P.ayudaY && sel && sel.ayuda) texto(sel.ayuda, b.x + 24, P.ayudaY, 13, E.Apagado, b.w - 48, "center");
    rect(b.x, b.y + b.h, b.w, 26, E.Fondo, E.Opacidad, null); texto(TX("Menu", "Ayuda"), b.x, b.y + b.h + 7, 12, E.Apagado, b.w, "center");
    for (let i = n; i < S.txt.length; i++) S.txt[i].hide(true);
  };
  game.lsMenu = {
    version: 1, partida: partida, ultima: ultima, entrar: entrar, borrar: borrar,
    paso: function (scene, ctx, activo) {
      const S = scene.lsMenuUI || (scene.lsMenuUI = { txt: [], v: 0, firma: "" }), ahora = performance.now(), dt = Math.min(0.1, (ahora - (S.t || ahora)) / 1000); S.t = ahora; // reloj real: en pausa el tiempo del juego esta parado
      if (!activo) {
        if (S.abierto) { S.abierto = false; S.firma = ""; if (S.lienzo) { S.lienzo.deleteFromScene(); S.lienzo = null; } S.txt.forEach(function (t) { t.deleteFromScene(); }); S.txt = []; }
        return;
      }
      if (!S.abierto) { Object.assign(S, { abierto: true, ctx: ctx, quieto: true, espera: "", arrastra: "", cat: "", saliendo: false, brillo: 0 }); abre(S, DATA[ctx].Inicio); }
      const nuevo = function () { const f = [S.menu, S.v, S.espera, !!S.popup, game.lsIdioma ? game.lsIdioma.actual : ""].join("|"); if (f !== S.pf) { S.pf = f; S.P = construye(scene, S); if (!S.P.items.some(function (q) { return q.id === S.sel; })) S.sel = S.P.items[0].id; } };
      nuevo();
      if (!S.saliendo && !scene.lsTransicion) { entrada(scene, S, S.P); nuevo(); }
      if (S.sel !== S.selAntes) { S.selAntes = S.sel; S.brillo = 0; }
      const firma = S.pf + "|" + S.sel;
      if (firma === S.firma && S.brillo >= 1 && S.entra >= 1) return; // nada ha cambiado: no se redibuja
      S.firma = firma; S.brillo = Math.min(1, S.brillo + dt / 0.12); S.entra = Math.min(1, S.entra + dt / 0.15);
      dibuja(scene, S, S.P);
    }
  };
})(runtimeScene);
