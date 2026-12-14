"""Fase 34 (B6): misiones minimas. DatosGame.Misiones.<Id> = { Nombre, Texto, Requiere[mejoras], Objetivos[{Tipo: Matar|Recoger|Explorar|Interactuar, ...}], Recompensa{Creditos, Items[]} }.
Las ofrece un vendedor con DatosGame.Vendedores.<Id>.Misiones [ids] (el Encargado, Santuario). Max 3 activas, independientes.
Progreso de la expedicion (Expedicion.Misiones) se consolida en Perfil.Misiones al extraer; morir o abandonar lo descarta.
Uso: python3 fase34_misiones.py Lost_Signal_Extraction.json"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, viejo, nuevo):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"]); assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")
def nuevo_js(ext, despues, codigo):
    ex = next(e for e in p["externalEvents"] if e["name"] == ext)
    ev = {**{k: v for k, v in ex["events"][despues].items() if k != "inlineCode"}, "inlineCode": codigo.split("\n")}
    assert ev["type"].endswith("JsCode")
    ex["events"].insert(despues + 1, ev); TODOS.append(ev)

LIB = r'''// Misiones (Sis_Objetos): DatosGame.Misiones.<Id> { Nombre, Texto, Requiere[mejoras], Objetivos[{Tipo, Cantidad, ...}], Recompensa{Creditos, Items[{ItemId, Cantidad}]} }.
// Objetivos: Matar {Enemigo, Mapa?}, Recoger {ItemId} (se entrega desde el alijo), Explorar {Mapa, Zona = IDZona de un ZonaTrigger, Nombre?}, Interactuar {Mapa, Id de caja, Nombre?} (Explorar/Interactuar = Cantidad 1).
// Las ofrece un vendedor: DatosGame.Vendedores.<Id>.Misiones [ids]. Estado: Perfil.Misiones { Activas{Id:{Progreso{indice:n}}}, Hechas{Id:1} }.
// El progreso de la expedicion vive en Expedicion.Misiones{Id:{indice:n}} y se consolida SOLO al extraer (consolidar); morir o abandonar lo descarta.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsMisiones && game.lsMisiones.version === 1) return;
  const G = function () { return game.getVariables(); };
  const D = function () { return G().get("DatosGame"); };
  const M = game.lsMisiones = {
    version: 1,
    def: function (id) { const m = D().getChild("Misiones"); return m.hasChild(id) ? m.getChild(id).toJSObject() : null; },
    perfil: function () { return G().get("Perfil").getChild("Misiones"); },
    enCurso: function () { const E = G().get("Expedicion"); return E.getChild("Estado").getAsString() === "EnCurso" ? E.getChild("Misiones") : null; },
    activas: function () { return Object.keys(M.perfil().getChild("Activas").toJSObject() || {}); },
    hecha: function (id) { return M.perfil().getChild("Hechas").hasChild(id); },
    max: function () { const c = D().getChild("Config"); return c.hasChild("Misiones") ? c.getChild("Misiones").getChild("MaxActivas").getAsNumber() : 3; },
    // Cuanto llevas de un objetivo (Recoger = lo que tienes en el alijo)
    cuanto: function (id, i) {
      const m = M.def(id), o = m && m.Objetivos[i]; if (!o) return 0;
      const tope = o.Cantidad || 1;
      if (o.Tipo === "Recoger") return Math.min(tope, game.lsInv.contar(G().get("Perfil").getChild("Alijo"), function (e) { return e.ItemId === o.ItemId; }));
      const a = M.perfil().getChild("Activas"), pp = a.hasChild(id) ? a.getChild(id).getChild("Progreso").toJSObject() || {} : {};
      const E = M.enCurso(), qq = E && E.hasChild(id) ? E.getChild(id).toJSObject() || {} : {};
      return Math.min(tope, (pp[i] || 0) + (qq[i] || 0));
    },
    completa: function (id) { const m = M.def(id); return !!m && m.Objetivos.every(function (o, i) { return M.cuanto(id, i) >= (o.Cantidad || 1); }); },
    // Un suceso de la expedicion: suma a los objetivos activos que coinciden (sin logica por mision: todo sale de los datos)
    evento: function (tipo, d) {
      const E = M.enCurso(); if (!E) return;
      M.activas().forEach(function (id) {
        const m = M.def(id); if (!m) return;
        m.Objetivos.forEach(function (o, i) {
          if (o.Tipo !== tipo || (o.Mapa && o.Mapa !== d.Mapa)) return;
          if (tipo === "Matar" && o.Enemigo && o.Enemigo !== d.Enemigo) return;
          if (tipo === "Explorar" && o.Zona !== d.Zona) return;
          if (tipo === "Interactuar" && o.Id !== d.Id) return;
          if (M.cuanto(id, i) >= (o.Cantidad || 1)) return;
          E.getChild(id).getChild(String(i)).add(1);
        });
      });
    },
    // Explorar: el jugador dentro de una ZonaTrigger pedida (solo mira zonas que algun objetivo pendiente necesita)
    tick: function (scene) {
      const E = M.enCurso(), player = scene.getObjects("Player")[0]; if (!E || !player) return;
      const mapa = G().get("Expedicion").getChild("MapaActual").getAsString(), zonas = [];
      M.activas().forEach(function (id) { (M.def(id) || { Objetivos: [] }).Objetivos.forEach(function (o, i) { if (o.Tipo === "Explorar" && o.Mapa === mapa && M.cuanto(id, i) < 1) zonas.push(o.Zona); }); });
      if (!zonas.length) return;
      const px = player.getCenterXInScene(), py = player.getCenterYInScene();
      scene.getObjects("ZonaTrigger").forEach(function (z) {
        const n = z.getVariables().get("IDZona").getAsNumber();
        if (zonas.indexOf(n) >= 0 && px >= z.getX() && px <= z.getX() + z.getWidth() && py >= z.getY() && py <= z.getY() + z.getHeight()) M.evento("Explorar", { Mapa: mapa, Zona: n });
      });
    },
    // Al extraer: el progreso de la expedicion pasa al Perfil
    consolidar: function () {
      const E = M.enCurso(); if (!E) return;
      const prog = E.toJSObject() || {}, a = M.perfil().getChild("Activas");
      Object.keys(prog).forEach(function (id) {
        const m = M.def(id); if (!m || !a.hasChild(id)) return;
        const dest = a.getChild(id).getChild("Progreso");
        Object.keys(prog[id]).forEach(function (i) {
          const o = m.Objetivos[i]; if (!o) return;
          dest.getChild(i).setNumber(Math.min(o.Cantidad || 1, (dest.hasChild(i) ? dest.getChild(i).getAsNumber() : 0) + prog[id][i]));
        });
      });
      E.fromJSObject({});
    },
    // Misiones de un vendedor que puedes aceptar ahora (libres y con sus mejoras)
    libres: function (npc) {
      const v = D().getChild("Vendedores");
      const ids = v.hasChild(npc) && v.getChild(npc).hasChild("Misiones") ? v.getChild(npc).getChild("Misiones").toJSObject() || [] : [];
      return ids.filter(function (id) { const m = M.def(id); return m && !M.hecha(id) && M.activas().indexOf(id) < 0 && (!game.lsProgreso || game.lsProgreso.cumple(m.Requiere)); });
    },
    aceptar: function (id) {
      if (!M.def(id) || M.hecha(id) || M.activas().indexOf(id) >= 0 || M.activas().length >= M.max()) return false;
      M.perfil().getChild("Activas").getChild(id).getChild("Progreso").fromJSObject({}); return true;
    },
    // Entrega: quita lo que hay que entregar del alijo, paga y deja la mision hecha (lo que no cabe va a Perfil.Excedente, nunca se pierde)
    entregar: function (id) {
      const m = M.def(id), L = game.lsInv, pf = G().get("Perfil"); if (!m || !M.completa(id)) return false;
      m.Objetivos.forEach(function (o) { if (o.Tipo === "Recoger") L.quitar(pf.getChild("Alijo"), function (e) { return e.ItemId === o.ItemId; }, o.Cantidad || 1); });
      const r = m.Recompensa || {};
      if (r.Creditos) pf.getChild("Creditos").add(r.Creditos);
      (r.Items || []).forEach(function (it) {
        const e = L.nueva(it.ItemId, it.Cantidad || 1); if (!e) return;
        const resto = L.meter(pf.getChild("Alijo"), e, "Alijo");
        if (resto > 0) { const ex = pf.getChild("Excedente"), l = ex.toJSObject() || []; l.push(Object.assign({}, e, { Cantidad: resto })); ex.fromJSObject(l); }
      });
      const a = M.perfil().getChild("Activas"), t = a.toJSObject() || {}; delete t[id]; a.fromJSObject(t);
      M.perfil().getChild("Hechas").getChild(id).setNumber(1); return true;
    },
    // Texto de un objetivo ("Matar Skorn 1/3")
    texto: function (id, i) {
      const o = M.def(id).Objetivos[i], T = D().getChild("Textos").getChild("Misiones"), L = game.lsInv;
      const x = o.Tipo === "Matar" ? (o.Enemigo || "?") : o.Tipo === "Recoger" ? L.nombre(o.ItemId) : (o.Nombre || String(o.Zona || o.Id));
      const n = o.Cantidad || 1;
      return T.getChild(o.Tipo).getAsString().replace("{x}", x) + (n > 1 ? " " + M.cuanto(id, i) + "/" + n : (M.cuanto(id, i) >= 1 ? " (hecho)" : ""));
    },
    npcDe: function (id) {
      const v = D().getChild("Vendedores").toJSObject() || {};
      const k = Object.keys(v).find(function (k) { return (v[k].Misiones || []).indexOf(id) >= 0; });
      return k ? v[k].Nombre : "";
    },
    // Una linea por mision activa para el HUD
    lineas: function () {
      const T = D().getChild("Textos").getChild("Misiones");
      return M.activas().filter(function (id) { return M.def(id); }).map(function (id) {
        const m = M.def(id);
        return m.Nombre + ": " + (M.completa(id) ? T.getChild("Completa").getAsString().replace("{npc}", M.npcDe(id)) : m.Objetivos.map(function (o, i) { return M.texto(id, i); }).join(", "));
      });
    },
    // F ante un vendedor con Misiones: entrega la primera completa, si no acepta la primera libre
    hablar: function (scene, npc) {
      const T = D().getChild("Textos").getChild("Misiones"), L = game.lsInv, t = function (k) { return T.getChild(k).getAsString(); };
      const v = D().getChild("Vendedores").getChild(npc).toJSObject(), suyas = v.Misiones || [];
      const lista = M.activas().filter(function (id) { return suyas.indexOf(id) >= 0 && M.completa(id); })[0];
      if (lista) { const m = M.def(lista); M.entregar(lista); L.aviso(scene, t("Entregada").replace("{nombre}", m.Nombre).replace("{creditos}", String((m.Recompensa || {}).Creditos || 0)), 5); return; }
      const libre = M.libres(npc)[0];
      if (libre) {
        const m = M.def(libre);
        if (!M.aceptar(libre)) { L.aviso(scene, t("Lleno"), 3); return; }
        L.aviso(scene, t("Aceptada").replace("{nombre}", m.Nombre).replace("{texto}", m.Texto || ""), 6); return;
      }
      L.aviso(scene, M.activas().some(function (id) { return suyas.indexOf(id) >= 0; }) ? t("EnCurso") : t("SinEncargos"), 3);
    }
  };
})(runtimeScene);'''
nuevo_js("Sis_Objetos", 4, LIB)

HUD = r'''// Misiones en el HUD (Sis_UI_HUD). Config: DatosGame.Config.Misiones { MaxActivas, X, Y, Tam, Linea }. Una linea de texto por mision activa, solo dentro de una expedicion.
(function (runtimeScene) {
  const game = runtimeScene.getGame(), g = game.getVariables(), M = game.lsMisiones;
  const H = runtimeScene.lsHudMisiones || (runtimeScene.lsHudMisiones = { t: [], n: 0, lineas: [] });
  const mostrar = !!M && !!runtimeScene.lsExpedicion && runtimeScene.hasLayer("Interfaz") && g.get("Expedicion").getChild("Estado").getAsString() === "EnCurso";
  if (!mostrar) { H.t.forEach(function (o) { o.hide(true); }); return; }
  if (H.n++ % 20 === 0) H.lineas = M.lineas(); // la lista cambia pocas veces: no se reconstruye cada fotograma
  const c = g.get("DatosGame").getChild("Config").getChild("Misiones").toJSObject();
  const ui = runtimeScene.getLayer("Interfaz"), X = ui.getCameraX() - game.getGameResolutionWidth() / 2 + c.X, Y = ui.getCameraY() - game.getGameResolutionHeight() / 2 + c.Y;
  H.t.forEach(function (o, i) { if (i >= H.lineas.length) o.hide(true); });
  H.lineas.forEach(function (s, i) {
    let o = H.t[i];
    if (!o) { o = H.t[i] = runtimeScene.createObject("UI_Inv_Texto"); if (!o) return; o.setLayer("Interfaz"); o.setZOrder(52); o.setCharacterSize(c.Tam); }
    o.hide(false);
    if (o.lsS !== s) { o.lsS = s; o.setText(s); }
    o.setPosition(X, Y + i * c.Linea);
  });
})(runtimeScene);'''
nuevo_js("Sis_UI_HUD", 10, HUD)

TICK = '''// Misiones (Sis_Expedicion): objetivos Explorar (el jugador dentro de una ZonaTrigger). Los demas objetivos los cuentan sus sistemas con lsMisiones.evento.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsMisiones && runtimeScene.lsExpedicion) game.lsMisiones.tick(runtimeScene);
})(runtimeScene);'''
nuevo_js("Sis_Expedicion", 7, TICK)

# ---------- parches ----------
OBJ = "// Sis_Objetos: libreria compartida"
parchea(OBJ, "game.lsInv.version === 10", "game.lsInv.version === 11")
parchea(OBJ, "    version: 10,\n", "    version: 11,\n")
parchea(OBJ, "Progreso: { Mejoras: {} },", "Progreso: { Mejoras: {} }, Misiones: { Activas: {}, Hechas: {} },")
parchea("// Sis_Expedicion (escena de mapa, cada fotograma)", "Mapas: {}, Rapido: { Sel: 0 },", "Mapas: {}, Misiones: {}, Rapido: { Sel: 0 },")
parchea("// Sis_Expedicion (escena de mapa, cada fotograma)", '      est.getChild("Extracciones").add(1);', '      est.getChild("Extracciones").add(1);\n      if (game.lsMisiones) game.lsMisiones.consolidar(); // el progreso de misiones solo se asegura al extraer')
parchea("// Estado de cada mapa durante la expedicion", '      if (!M.getChild("Muertos").hasChild(e.id)) LM.log("muerto registrado", e.id, e.n);',
 '      if (!M.getChild("Muertos").hasChild(e.id)) {\n        LM.log("muerto registrado", e.id, e.n);\n        if (game.lsMisiones) game.lsMisiones.evento("Matar", { Enemigo: e.n, Mapa: E.getChild("MapaActual").getAsString() });\n      }')
parchea("// Objetos del suelo (ItemRecolectable", "  const abrir = function (b) {\n", "  const abrir = function (b) {\n    if (game.lsMisiones) game.lsMisiones.evento(\"Interactuar\", { Mapa: g.get(\"Expedicion\").getChild(\"MapaActual\").getAsString(), Id: b.id });\n")
parchea("// Sis_Comercio (Santuario)", 'P.proponer("Comerciar", dmin, "[color=#ffdd00][b]［" + ETQ + "］[/b][/color] [color=#00ccff]" + TX.getChild("Comerciar").getAsString() + "[/color] " + v.Nombre);',
 'P.proponer("Comerciar", dmin, "[color=#ffdd00][b]［" + ETQ + "］[/b][/color] [color=#00ccff]" + TX.getChild(v.Misiones ? "Hablar" : "Comerciar").getAsString() + "[/color] " + v.Nombre);')
parchea("// Sis_Comercio (Santuario)", '  if (g.get("Input").getChild("Interactuar").getAsNumber() === 1 && g.get("Interaccion").getChild("Tipo").getAsString() === "Comerciar") {\n',
 '  if (g.get("Input").getChild("Interactuar").getAsNumber() === 1 && g.get("Interaccion").getChild("Tipo").getAsString() === "Comerciar" && v.Misiones) { // vendedor con encargos: habla en vez de abrir tienda\n'
 '    if (game.lsMisiones) game.lsMisiones.hablar(runtimeScene, id);\n    return;\n  }\n'
 '  if (g.get("Input").getChild("Interactuar").getAsNumber() === 1 && g.get("Interaccion").getChild("Tipo").getAsString() === "Comerciar") {\n')
parchea('let sobra = cargarCuadricula(perfil.getChild("Alijo")', '    if (version >= 2) {\n      let sobra = cargarCuadricula(perfil.getChild("Alijo")',
 '    // Misiones (B6): activas con su progreso (solo misiones que siguen en los datos) y hechas. Partidas viejas: sin misiones.\n'
 '    { const md = g.get("DatosGame").getChild("Misiones"), cm = c.Misiones || {}, act = {}, hec = {};\n'
 '      Object.keys(cm.Activas || {}).forEach(function (k) { if (!md.hasChild(k)) return; const pr = {}, src = (cm.Activas[k] && cm.Activas[k].Progreso) || {}; Object.keys(src).forEach(function (i) { pr[i] = num(src[i], 0); }); act[k] = { Progreso: pr }; });\n'
 '      Object.keys(cm.Hechas || {}).forEach(function (k) { if (cm.Hechas[k] === 1) hec[k] = 1; });\n'
 '      perfil.getChild("Misiones").getChild("Activas").fromJSObject(act); perfil.getChild("Misiones").getChild("Hechas").fromJSObject(hec); }\n'
 '    if (version >= 2) {\n      let sobra = cargarCuadricula(perfil.getChild("Alijo")')

# ---------- datos ----------
dg = gvar(p, "DatosGame"); assert not child(dg, "Misiones")
setchild(dg, "Misiones", {
 "Mis_Limpieza": {"Nombre": "Limpiar la Gasolinera", "Texto": "Hay Vastagos en el taller. Eliminalos.", "Requiere": [],
   "Objetivos": [{"Tipo": "Matar", "Enemigo": "Vastago", "Mapa": "Gasolinera", "Cantidad": 3}], "Recompensa": {"Creditos": 150, "Items": []}},
 "Mis_Chatarra": {"Nombre": "Material para el taller", "Texto": "Trae chatarra al alijo y entregala aqui.", "Requiere": [],
   "Objetivos": [{"Tipo": "Recoger", "ItemId": "Chatarra", "Cantidad": 10}], "Recompensa": {"Creditos": 120, "Items": [{"ItemId": "Cinta", "Cantidad": 2}]}},
 "Mis_Mina": {"Nombre": "Reconocer la Mina", "Texto": "Llega al ascensor y abre la caja rica de la Mina. Extrae para asegurarlo.", "Requiere": ["Mejora_AccesoMina"],
   "Objetivos": [{"Tipo": "Explorar", "Mapa": "Mina", "Zona": 2, "Nombre": "la zona del ascensor", "Cantidad": 1}, {"Tipo": "Interactuar", "Mapa": "Mina", "Id": "Mina_Caja9", "Nombre": "la caja rica", "Cantidad": 1}],
   "Recompensa": {"Creditos": 300, "Items": []}}})
vd = child(dg, "Vendedores"); assert not child(vd, "Encargado")
setchild(vd, "Encargado", {"Nombre": "Encargado", "Color": "240;200;120", "FactorCompra": 0, "Ancho": 1, "Alto": 1, "Compra": [], "Vende": [], "Misiones": ["Mis_Limpieza", "Mis_Chatarra", "Mis_Mina"]})
cfg = child(dg, "Config"); assert not child(cfg, "Misiones")
cfg["children"].append(V("Misiones", {"MaxActivas": 3, "X": 880, "Y": 16, "Tam": 12, "Linea": 16}))
tx = child(dg, "Textos"); assert not child(tx, "Misiones")
tx["children"].append(V("Misiones", {"Matar": "Matar {x}", "Recoger": "Entregar {x}", "Explorar": "Llegar a {x}", "Interactuar": "Abrir {x}",
  "Completa": "completa, entrega a {npc}", "Aceptada": "Encargo aceptado: {nombre}. {texto}", "Entregada": "Encargo cumplido: {nombre} (+{creditos} cr)",
  "Lleno": "Ya llevas el maximo de encargos", "EnCurso": "Sigue con tus encargos", "SinEncargos": "No hay encargos por ahora"}))
child(tx, "Comercio")["children"].append(V("Hablar", "Hablar con"))
pf = gvar(p, "Perfil"); assert not child(pf, "Misiones"); pf["children"].append(V("Misiones", {"Activas": {}, "Hechas": {}}))
hub = escena(p, "Base_Hub")
base = next(i for i in hub["instances"] if i["name"] == "Vendedor")
n = copy.deepcopy(base); nuevos_uuid(n); n["x"] = 512
n["initialVariables"] = [{**v, "value": "Encargado"} if v["name"] == "Id" else v for v in n["initialVariables"]]
hub["instances"].append(n)
guardar(p, ruta); print("fase 34 aplicada")
