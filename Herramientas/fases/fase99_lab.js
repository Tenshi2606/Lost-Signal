// Laboratorio de navegacion (solo en la escena Prueba_IA; datos en sus variables Laboratorio, Carteles y Kit, que escribe Herramientas/prueba_ia.py).
// Al previsualizar, cada sala saca sus enemigos y les ordena ir de un punto a otro con la navegacion real (lsNav), sin sentidos. Mide el RECORRIDO, no solo la ruta:
//   ruta = el Pathfinding dio alguna | llega = estuvo en su destino | muro = px que los muros lo apartan de su ruta | caja = px metido en una caja
//   tirones = saltos o marcha atras sin ruta nueva | parado = mas rato seguido sin avanzar (s) | rutas = solicitudes | s = tiempo hasta llegar o rendirse
// OK = hace lo esperado, muro y caja <= 3 px, tirones solo al cambiar de ruta, y rutas sin exceso. Resultado sobre cada sala y tabla en la consola del depurador.
(function (runtimeScene) {
  const scene = runtimeScene, game = scene.getGame(), E = game.lsEnemigos, IA = game.lsIA, N = game.lsNav, dt = scene.getTimeManager().getElapsedTime() / 1000;
  if (!E || !IA || !N || dt <= 0 || scene.getVariables().get("EstadosGame").getChild("Pausa").getAsNumber() === 1) return;
  const LIMITE = 40, TOL = 3;
  let L = scene.lsLab;
  if (!L) {
    scene.getVariables().get("Carteles").toJSObject().forEach(function (c) { const t = scene.createObject("UI_Inv_Texto"); t.setLayer(""); t.setZOrder(60); t.setCharacterSize(10); t.setColor("255;230;120"); t.setText(c.Texto); t.setPosition(c.X, c.Y); });
    const X = game.getVariables().get("Expedicion"), I = game.lsInv, R = game.lsRobot, kit = scene.getVariables().get("Kit").toJSObject(); // equipo de prueba, solo si llegas sin arma
    if (I && R && !X.getChild("Equipo").getChild("Arma1").getChild("ItemId").getAsString()) {
      const eq = R.vestir(kit.Equipo); Object.keys(eq).forEach(function (k) { X.getChild("Equipo").getChild(k).fromJSObject(eq[k]); });
      kit.Mochila.forEach(function (o) { const d = I.def(o.ItemId); for (let n = o.Cantidad; d && n > 0; n -= I.maxPila(d)) I.meter(X.getChild("Mochila"), I.nueva(o.ItemId, Math.min(n, I.maxPila(d))), "Mochila"); });
    }
    IA.PERFILES.Laboratorio = { percibir: function (sc, c) { c.ve = false; c.herido = false; }, investiga: function (sc, c) {
      const a = c.e.lsLab; if (!a || a.fin) return IA.parar(sc, c);
      if (IA.ir(sc, c, a.dx, a.dy, 1)) { a.fin = true; a.llega = !c.nav.fallos; }
    } };
    const caja = function (sc, d) { const o = sc.createObject("Contenedor"); o.setScale(0.5); o.setPosition(d.X, d.Y); o.setZOrder(4); };
    L = scene.lsLab = { t: 0, caja: caja, fin: false, salas: scene.getVariables().get("Laboratorio").toJSObject().map(function (s) {
      const txt = scene.createObject("UI_Inv_Texto"); txt.setLayer(""); txt.setZOrder(60); txt.setCharacterSize(10); txt.setText(s.Nombre); txt.setPosition(s.X, s.Y);
      return { d: s, txt: txt, hecho: false, actores: s.Enemigos.map(function (q) {
        const e = scene.createObject(q.Tipo); e.setPosition(q.X, q.Y); e.setZOrder(6); E.preparar(scene, e, q.Tipo, false); if (q.Escala) e.setScale(q.Escala);
        e.getVariables().get("IA").getChild("Estado").setString("investiga");
        return e.lsLab = { e: e, tipo: q.Tipo, dx: q.DX, dy: q.DY, x: q.X, y: q.Y, vx: 0, vy: 0, rutas: 0, fin: false, llega: false, ruta: false, muro: 0, caja: 0, tirones: 0, quieto: 0, parado: 0, t: 0 };
      }) };
    }) };
    return;
  }
  if (L.fin) return;
  L.t += dt; let quedan = 0;
  L.salas.forEach(function (s) {
    if (s.hecho) return;
    const d = s.d;
    if (d.Cambia.T > 0 && L.t >= d.Cambia.T) { s.actores.forEach(function (a) { a.dx = d.Cambia.X; a.dy = d.Cambia.Y; }); d.Cambia.T = 0; }
    if (d.Caja.T > 0 && L.t >= d.Caja.T) { L.caja(scene, d.Caja); d.Caja.T = 0; }
    s.actores.forEach(function (a) {
      const e = a.e, c = e.lsIA; if (a.fin || !c) return;
      if (c.perfil !== IA.PERFILES.Laboratorio) { c.perfil = IA.PERFILES.Laboratorio; return; }
      const pf = c.nav.pf, x = e.getX(), y = e.getY(), vx = x - a.x, vy = y - a.y, m = Math.hypot(vx, vy), nueva = c.nav.rutas !== a.rutas;
      a.t = L.t; a.rutas = c.nav.rutas; a.ruta = a.ruta || pf.pathFound();
      if (m > 3 + pf.getMaxSpeed() * dt * 3 || (!nueva && !a.nueva && m > 0.3 && Math.hypot(a.vx, a.vy) > 0.3 && vx * a.vx + vy * a.vy < 0)) a.tirones++;
      a.quieto = m < 0.05 ? a.quieto + dt : 0; a.parado = Math.max(a.parado, a.quieto);
      a.x = x; a.y = y; a.vx = vx; a.vy = vy; a.nueva = nueva;
      if (!pf.destinationReached() && pf.getNodeCount() > 1) { // distancia a su tramo de ruta = lo que le ha empujado el muro
        const x0 = pf.getLastNodeX(), y0 = pf.getLastNodeY(), tx = pf.getNextNodeX() - x0, ty = pf.getNextNodeY() - y0, q = tx * tx + ty * ty, k = q ? Math.max(0, Math.min(1, ((x - x0) * tx + (y - y0) * ty) / q)) : 0;
        a.muro = Math.max(a.muro, Math.hypot(x - x0 - tx * k, y - y0 - ty * k));
      }
      const b = N.cuerpo(e);
      scene.getObjects("Contenedor").forEach(function (o) { const h = N.cuerpo(o), p = Math.min(b.max[0] - h.min[0], h.max[0] - b.min[0], b.max[1] - h.min[1], h.max[1] - b.min[1]); if (p > a.caja) a.caja = p; });
      if (L.t > LIMITE) a.fin = true;
    });
    if (!s.actores.every(function (a) { return a.fin; })) { quedan++; return; }
    s.hecho = true;
    const max = function (k) { return Math.max.apply(null, s.actores.map(function (a) { return a[k]; })); };
    const f = s.fila = { sala: d.Nombre, ruta: s.actores.every(function (a) { return a.ruta; }), llegan: s.actores.filter(function (a) { return a.llega; }).length + "/" + s.actores.length,
      muro: +max("muro").toFixed(1), caja: +max("caja").toFixed(1), tirones: max("tirones"), parado: +max("parado").toFixed(1), rutas: max("rutas"), s: +max("t").toFixed(1) };
    f.ok = s.actores.every(function (a) { return a.llega === (d.Llega === 1) && a.muro <= TOL && a.caja <= TOL && a.tirones < Math.max(1, a.rutas) && a.rutas <= 6; });
    s.txt.setColor(f.ok ? "120;255;120" : "255;90;90"); s.txt.setText((f.ok ? "OK " : "MAL ") + d.Nombre + "\nllegan " + f.llegan + ", " + f.s + " s, rutas " + f.rutas + ", muro " + f.muro + ", tirones " + f.tirones);
    s.actores.forEach(function (a) { a.e.deleteFromScene(); });
  });
  if (quedan) return;
  L.fin = true; L.filas = L.salas.map(function (s) { return s.fila; });
  const mal = L.filas.filter(function (f) { return !f.ok; }).length, m = N.medidas;
  console.table(L.filas); console.log("[Laboratorio] " + (L.filas.length - mal) + "/" + L.filas.length + " salas bien. Ruta: " + (m.ms / (m.rutas || 1)).toFixed(2) + " ms de media, max " + m.max.toFixed(2) + " (" + m.rutas + " pedidas, " + m.atascos + " atascos, " + m.cortes + " cortadas). Margenes " + (L.salas[0].actores[0].e.lsIA.nav.exacto ? "exactos" : "APROXIMADOS: esta version de GDevelop no tiene _searchContext (Docs/21)"));
})(runtimeScene);
