// Cinematicas (Sis_Cinematicas, fase 115, ADR-050): libreria game.lsCine, gestor por datos. Una cinematica nueva = una entrada en DatosGame.Cinematicas; no se tocan eventos ni JS.
//   DatosGame.Cinematicas.<Id> {Bloquea 1 = el jugador no controla ni recibe dano, Saltable 1 = Interactuar / Atras (o tocar) la termina, UnaVez 1 = una por expedicion, Barras px (0 = sin barras de cine),
//     Oculta [capas que se esconden mientras dura], Pasos [...]}. Los pasos van uno detras de otro; con Junto = 1 el siguiente empieza a la vez.
//   Pasos (Tipo):
//     Camara {los datos de lsCamara.foco: ZoomX, Objeto, Id, X, Y, Duracion}      Espera {Duracion}
//     Mover  {Distancia px hacia donde mira el PuntoAparicion, o X e Y}: anda solo, con su velocidad y sus animaciones
//     Texto  {Clave de Textos.Cinematicas ("@Mapa" = nombre del mapa), Pos "centro" / "abajo", Duracion}
//     Sonido {Nombre de DatosGame.Sonidos}      VFX {Id de DatosGame.VFX, y Objeto u X e Y}
//     Tipo nuevo = una funcion en TIPOS (devuelve true cuando ha terminado).
//   Cuando sale: Mapas.<Id>.Cinematica al entrar desde el selector · variable Cinematica de una ZonaTrigger · desde eventos, Temporal.Cinematica.Pedir = "<Id>" · en JS, lsCine.jugar(scene, id).
//   Temporal.Cinematica.Activa = 1 mientras dura. Si el jugador cae, se corta.
(function (runtimeScene) {
  const game = runtimeScene.getGame(), g = game.getVariables();
  if (game.lsCine && game.lsCine.version === 1) return;
  const DG = function (n) { return g.get("DatosGame").getChild(n); };
  const V = function () { return g.get("Temporal").getChild("Cinematica"); };
  const jugador = function (scene) { return scene.getObjects("Player")[0]; };
  const TIPOS = {
    Camara: function (scene, S, a) { game.lsCamara.foco(scene, "Cinematica", a.p); const nuevo = !a.ini; a.ini = true; return !nuevo && a.t >= (a.p.Duracion || 0); }, // un corte dura un fotograma: la camara lo aplica despues
    Espera: function (scene, S, a) { return a.t >= a.p.Duracion; },
    Mover: function (scene, S, a) {
      const pl = jugador(scene), E = scene.lsEntrada, x = pl.getCenterXInScene(), y = pl.getCenterYInScene();
      if (!a.ini) {
        const an = E && E.angulo !== null ? E.angulo * Math.PI / 180 : null;
        if (a.p.X === undefined && an === null) return true; // sin punto de aparicion no se sabe hacia donde
        a.ini = a.p.X !== undefined ? { x: a.p.X, y: a.p.Y } : { x: x + Math.cos(an) * a.p.Distancia, y: y + Math.sin(an) * a.p.Distancia };
        a.max = Math.hypot(a.ini.x - x, a.ini.y - y) / 60 + 0.5; // si algo le tapa el paso, no se queda ahi para siempre
      }
      const dx = a.ini.x - x, dy = a.ini.y - y, n = Math.hypot(dx, dy);
      if (n < 6 || a.t >= a.max) return true;
      S.mover = { x: Math.abs(dx / n) > 0.38 ? Math.sign(dx) : 0, y: Math.abs(dy / n) > 0.38 ? Math.sign(dy) : 0 };
      return false;
    },
    Texto: function (scene, S, a) {
      const c = a.p.Clave, D = a.p.Duracion;
      if (a.t >= D) return true;
      S.texto = { txt: (c === "@Mapa" ? DG("Textos").getChild("Expediciones").getChild("Mapas").getChild(g.get("Expedicion").getChild("MapaActual").getAsString()).getChild("Nombre") : DG("Textos").getChild("Cinematicas").getChild(c)).getAsString(), pos: a.p.Pos, op: Math.min(1, a.t / 0.3, (D - a.t) / 0.3) };
      return false;
    },
    Sonido: function (scene, S, a) { if (game.lsSonido) game.lsSonido.tocar(scene, a.p.Nombre); return true; },
    VFX: function (scene, S, a) {
      const o = (a.p.Objeto && game.lsCamara.instancia(scene, a.p.Objeto)) || jugador(scene);
      if (game.lsFx) game.lsFx.crear(scene, a.p.Id, a.p.X !== undefined ? a.p.X : o.getCenterXInScene(), a.p.Y !== undefined ? a.p.Y : o.getCenterYInScene(), 0);
      return true;
    }
  };
  const capas = function (scene, S, ver) { S.def.Oculta.forEach(function (n) { if (scene.hasLayer(n)) scene.getLayer(n).show(ver); }); };
  // Barras y textos, en la capa Cine. Las barras entran y salen solas.
  const dibuja = function (scene, S) {
    const D = scene.lsCineD || (scene.lsCineD = { k: 0, alto: 0, t: {} });
    if (S) D.alto = S.def.Barras;
    D.k = Math.max(0, Math.min(1, D.k + (S ? 1 : -1) * game.lsCamara.dt(scene) / 0.35));
    if (D.k > 0 && !D.b) { D.b = scene.createObject("UI_Cine_Barras"); D.b.setLayer("Cine"); D.b.setZOrder(0); }
    const W = game.getGameResolutionWidth(), H = game.getGameResolutionHeight(), h = D.alto * D.k;
    if (D.b) { D.b.hide(D.k === 0); D.b.clear(); if (h > 0) { D.b.drawRectangle(0, 0, W, h); D.b.drawRectangle(0, H - h, W, H); } }
    const pon = function (id, txt, y, tam, op) {
      let o = D.t[id]; if (!txt) { if (o) o.hide(true); return; }
      if (!o) { o = D.t[id] = scene.createObject("UI_Cine_Texto"); o.setLayer("Cine"); o.setZOrder(1); }
      o.hide(false); o.setCharacterSize(tam); o.setText(txt); o.setOpacity(255 * op); o.setPosition((W - o.getWidth()) / 2, y - o.getHeight() / 2);
    };
    const x = S && S.texto;
    pon("texto", x ? x.txt : "", x && x.pos === "centro" ? H / 2 : H - Math.max(D.alto, 60) - 30, 28, x ? x.op : 0);
    pon("saltar", S && S.def.Saltable ? DG("Textos").getChild("Cinematicas").getChild("Saltar").getAsString().replace("{tecla}", g.get("ConfigGame").getChild("Input").getChild("EtiquetaInteractuar").getAsString()) : "", H - Math.max(D.alto, 30) / 2, 14, 0.6);
  };
  game.lsCine = {
    version: 1,
    activa: function (scene) { return !!scene.lsCineE; },
    jugar: function (scene, id) {
      const C = DG("Cinematicas"), vistas = g.get("Expedicion").getChild("Cinematicas");
      if (!C.hasChild(id)) { console.warn("[Cinematicas] no existe DatosGame.Cinematicas." + id); return false; }
      const def = C.getChild(id).toJSObject();
      if (scene.lsCineE || (def.UnaVez && vistas.hasChild(id))) return false;
      if (scene.lsExpedicion) vistas.getChild(id).setNumber(1);
      const S = scene.lsCineE = { id: id, def: def, i: 0, activos: [], mover: null, texto: null };
      capas(scene, S, false); V().getChild("Activa").setNumber(1);
      return true;
    },
    terminar: function (scene) {
      const S = scene.lsCineE; if (!S) return;
      capas(scene, S, true); game.lsCamara.foco(scene, "Cinematica", null);
      scene.lsCineE = null; V().getChild("Activa").setNumber(0);
    },
    // Desde Sis_Input, con las teclas ya leidas: aqui el jugador pierde el control y anda solo
    entrada: function (scene) {
      const S = scene.lsCineE, pl = jugador(scene); if (!S || !pl || scene.lsTransicion || scene.getVariables().get("EstadosGame").getChild("Pausa").getAsNumber() === 1) return;
      const I = g.get("Input"), pulsa = function (n) { return I.getChild(n).getAsNumber() === 1; };
      const salta = S.def.Saltable && (pulsa("Interactuar") || pulsa("Atras") || (g.get("ConfigGame").getChild("Input").getChild("Tactil").getAsNumber() === 1 && pulsa("Click")));
      if (S.def.Bloquea) {
        const T = I.getAllChildren(); Object.keys(T).forEach(function (n) { if (n.indexOf("Apuntar") !== 0) T[n].setNumber(0); });
        pl.getVariables().get("Dano").getChild("Pendiente").setNumber(0);
      }
      if (salta) { this.terminar(scene); return; }
      const m = S.mover; if (!m) return;
      I.getChild("Derecha").setNumber(m.x > 0 ? 1 : 0); I.getChild("Izquierda").setNumber(m.x < 0 ? 1 : 0); I.getChild("Abajo").setNumber(m.y > 0 ? 1 : 0); I.getChild("Arriba").setNumber(m.y < 0 ? 1 : 0);
      I.getChild("ApuntarX").setNumber(pl.getCenterXInScene() + m.x * 200); I.getChild("ApuntarY").setNumber(pl.getCenterYInScene() + m.y * 200); // mira hacia donde anda
    },
    paso: function (scene) {
      const v = V(), est = scene.getVariables().get("EstadosGame");
      if (!scene.lsCineListo) { // primer fotograma de la escena
        scene.lsCineListo = true; v.getChild("Activa").setNumber(0); v.getChild("Pedir").setString("");
        const id = scene.lsEntrada ? DG("Mapas").getChild(g.get("Expedicion").getChild("MapaActual").getAsString()).getChild("Cinematica") : null; // lsEntrada: solo al llegar desde el selector (lsMapa.aparecer)
        if (id && id.getAsString()) this.jugar(scene, id.getAsString());
      }
      const pide = v.getChild("Pedir").getAsString();
      if (pide) { v.getChild("Pedir").setString(""); this.jugar(scene, pide); }
      let S = scene.lsCineE;
      if (S && est.getChild("Muerte").getAsNumber() !== 0) { this.terminar(scene); S = null; }
      if (S && est.getChild("Pausa").getAsNumber() !== 1 && !(scene.lsTransicion && S.i > 0)) { // en una transicion solo se coloca el primer paso; el resto espera a que se abra
        const dt = scene.getTimeManager().getElapsedTime() / 1000;
        const corre = function (a) { const fin = TIPOS[a.p.Tipo] ? TIPOS[a.p.Tipo](scene, S, a) : (console.warn("[Cinematicas] tipo de paso desconocido: " + a.p.Tipo), true); a.t += dt; return fin; };
        S.mover = null; S.texto = null;
        S.activos = S.activos.filter(function (a) { return !corre(a); });
        while (S.i < S.def.Pasos.length && !S.activos.some(function (a) { return !a.p.Junto; })) { const a = { p: S.def.Pasos[S.i++], t: 0 }; if (!corre(a)) S.activos.push(a); }
        if (!S.activos.length) { this.terminar(scene); S = null; }
      }
      dibuja(scene, S);
    }
  };
})(runtimeScene);
