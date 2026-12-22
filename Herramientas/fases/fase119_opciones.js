// Opciones del juego (Sis_Config_AudioVideo, fase 119, ADR-054): libreria game.lsOpciones. Todo por datos: una opcion nueva es una entrada, sin tocar menus ni eventos.
//   DatosGame.Config.Opciones = { Categorias: [en orden], Lista.<Id> {Cat, Orden, Tipo, Var, Guarda, Aplica, ...} }
//     Tipo: "barra" {Min, Max, Paso, Sufijo} | "interruptor" (0/1) | "idioma" | "tecla" {Etiqueta = texto del HUD en ConfigGame.Input que la acompana}
//     Var = variable dentro de ConfigGame ("Audio.VolumenMaster"); el juego la lee como siempre. Guarda = clave en el archivo ConfigGlobal si no es la misma ruta.
//     Aplica = funcion de APLICA si ademas hay que hacer algo en el momento ("" = el juego ya la lee cada vez).
//     Nombre en Textos.Opciones.<Id> y ayuda en Textos.OpcionesAyuda.<Id>.
//   El valor de ConfigGame en el proyecto es el valor por defecto (se recuerda antes de leer el archivo).
//   API: cargar(scene), categorias(), lista(cat) -> ids, def(id), valor(id), texto(id), frac(id), poner(scene, id, valor), mover(scene, id, -1|1), restablecer(scene, cat).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (!game.lsOpciones || game.lsOpciones.version !== 1) {
    const ant = game.lsOpciones, g = game.getVariables(), CG = g.get("ConfigGame"), ARCHIVO = "ConfigGlobal";
    const datos = g.get("DatosGame").getChild("Config").getChild("Opciones").toJSObject();
    const TX = function (rama, k) { const v = g.get("DatosGame").getChild("Textos").getChild(rama); return v.hasChild(k) ? v.getChild(k).getAsString() : ""; };
    const variable = function (d) { return d.Var.split(".").reduce(function (v, k) { return v.getChild(k); }, CG); };
    const idiomas = function () { return Math.max(1, g.get("DatosGame").getChild("Idiomas").getChild("Orden").getChildrenCount()); };
    const clave = function (d) { return d.Guarda || d.Var.split(".").join("/"); };
    const APLICA = {
      Volumen: function (scene, v) { game.getSoundManager().setGlobalVolume(v); },
      Musica: function (scene, v) { const m = game.getSoundManager().getMusicOnChannel(1); if (m) m.setVolume(v / 100); }, // la musica de un mapa va en el canal 1
      Pantalla: function (scene, v) { const w = gdjs.evtTools.window; if (w.isFullScreen(scene) !== (v === 1)) w.setFullScreen(scene, v === 1, true); },
      Idioma: function (scene, v) { const L = game.lsIdioma, c = L ? L.codigos()[v] : ""; if (c && L.actual !== c) L.aplicar(c); },
      CRT: function (scene, v) { [["", "CRT"], ["Pausa", "CTR"]].forEach(function (e) { if (scene.hasLayer(e[0])) scene.getLayer(e[0]).enableEffect(e[1], v === 1); }); }
    };
    const O = {
      version: 1,
      defecto: ant ? ant.defecto : null, // valores del proyecto, tomados una vez antes de leer el archivo
      categorias: function () { return datos.Categorias; },
      def: function (id) { return datos.Lista[id]; },
      lista: function (cat) { return Object.keys(datos.Lista).filter(function (id) { return !cat || O.def(id).Cat === cat; }).sort(function (a, b) { return O.def(a).Orden - O.def(b).Orden; }); },
      valor: function (id) { const d = O.def(id), v = variable(d); return d.Tipo === "tecla" ? v.getAsString() : v.getAsNumber(); },
      limites: function (d) { return d.Tipo === "barra" ? [d.Min, d.Max, d.Paso] : [0, d.Tipo === "idioma" ? idiomas() - 1 : 1, 1]; },
      frac: function (id) { const l = O.limites(O.def(id)); return (O.valor(id) - l[0]) / ((l[1] - l[0]) || 1); },
      tecla: function (k) { return TX("Teclas", k) || k.replace(/^Num(?=\d$)/, "").toUpperCase(); },
      texto: function (id) {
        const d = O.def(id), v = O.valor(id);
        if (d.Tipo === "tecla") return O.tecla(v);
        if (d.Tipo === "idioma") return game.lsIdioma ? game.lsIdioma.nombre(game.lsIdioma.codigos()[v]) : "";
        return d.Tipo === "interruptor" ? TX("Botones", v === 1 ? "Si" : "No") : v + (d.Sufijo || "");
      },
      // Devuelve el valor corregido, o null si no vale (archivo viejo o tocado a mano)
      valida: function (d, v) {
        if (d.Tipo === "tecla") return typeof v === "string" && gdjs.evtTools.input.keysNameToCode[v] !== undefined && v !== "Escape" ? v : null;
        if (typeof v !== "number" || !isFinite(v)) return null;
        const l = O.limites(d); return Math.max(l[0], Math.min(l[1], Math.round(v / l[2]) * l[2]));
      },
      escribe: function (scene, id, v) {
        const d = O.def(id), ST = gdjs.evtTools.storage;
        if (d.Tipo === "tecla") { variable(d).setString(v); ST.writeStringInJSONFile(ARCHIVO, clave(d), v); if (d.Etiqueta) CG.getChild("Input").getChild(d.Etiqueta).setString(O.tecla(v)); }
        else { variable(d).setNumber(v); ST.writeNumberInJSONFile(ARCHIVO, clave(d), v); if (d.Aplica) APLICA[d.Aplica](scene, v); }
      },
      poner: function (scene, id, valor) {
        const d = O.def(id), v = O.valida(d, valor), antes = O.valor(id);
        if (v === null || v === antes) return false;
        if (d.Tipo === "tecla") O.lista().forEach(function (o) { if (o !== id && O.def(o).Tipo === "tecla" && O.valor(o) === v) O.escribe(scene, o, antes); }); // tecla ocupada: se intercambian, nunca hay dos acciones con la misma
        O.escribe(scene, id, v);
        return true;
      },
      mover: function (scene, id, dir) { // interruptor e idioma dan la vuelta; la barra se para en los extremos
        const d = O.def(id), l = O.limites(d); if (d.Tipo === "tecla") return false;
        let v = O.valor(id) + dir * l[2]; if (d.Tipo !== "barra") v = v > l[1] ? l[0] : v < l[0] ? l[1] : v;
        return O.poner(scene, id, v);
      },
      restablecer: function (scene, cat) { O.lista(cat).forEach(function (id) { O.escribe(scene, id, O.defecto[id]); }); },
      cargar: function (scene) {
        if (!O.defecto) {
          O.defecto = {}; O.lista().forEach(function (id) { O.defecto[id] = O.valor(id); });
          const ST = gdjs.evtTools.storage, tmp = g.get("Temporal").getChild("GuardarPartida"), N = tmp.getChild("TempCargaValor"), T = tmp.getChild("TempCargaTexto");
          O.lista().forEach(function (id) {
            const d = O.def(id), k = clave(d), tecla = d.Tipo === "tecla"; if (!ST.elementExistsInJSONFile(ARCHIVO, k)) return;
            if (tecla) ST.readStringFromJSONFile(ARCHIVO, k, scene, T); else ST.readNumberFromJSONFile(ARCHIVO, k, scene, N);
            const v = O.valida(d, tecla ? T.getAsString() : N.getAsNumber()); if (v === null) return;
            if (tecla) variable(d).setString(v); else variable(d).setNumber(v);
          });
        }
        O.lista().forEach(function (id) { const d = O.def(id); if (d.Etiqueta) CG.getChild("Input").getChild(d.Etiqueta).setString(O.tecla(O.valor(id))); if (d.Aplica) APLICA[d.Aplica](scene, O.valor(id)); });
      }
    };
    game.lsOpciones = O;
  }
  game.lsOpciones.cargar(runtimeScene); // al empezar cada escena: los efectos de capa son de la escena
})(runtimeScene);
