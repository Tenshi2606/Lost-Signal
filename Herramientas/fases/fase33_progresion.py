"""Fase 33 (B5): progresion minima. Mejoras permanentes = objetos Tipo "mejora" que vende el Ingeniero (Santuario).
Efectos: AlijoFilas, Descuento, ExtraccionRapida; DatosGame.Mapas.<Id>.Requiere (desbloqueo de mapa) y Vende[].Requiere (desbloqueo de venta).
Guardado: Perfil.Progreso.Mejoras { ItemId: 1 } (aditivo, Perfil.Version sigue en 3). Uso: python3 fase33_progresion.py Lost_Signal_Extraction.json"""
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

# ---------- 1. libreria lsProgreso (Sis_Objetos, despues de lsSonido) ----------
LIB = r'''// Progresion (Sis_Objetos): mejoras permanentes. Una mejora es un objeto DatosGame.Items.<Id> con Tipo "mejora" y Efecto { AlijoFilas, Descuento, ExtraccionRapida };
// se compra a un vendedor y se guarda en Perfil.Progreso.Mejoras { ItemId: 1 }. Topes: DatosGame.Config.Progreso.
// Desbloqueos: DatosGame.Mapas.<Id>.Requiere [ItemId] (portales) y DatosGame.Vendedores.<Id>.Vende[].Requiere [ItemId] (mercancia).
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsProgreso && game.lsProgreso.version === 1) return;
  const G = function () { return game.getVariables(); };
  const P = game.lsProgreso = {
    version: 1,
    mejoras: function () { return G().get("Perfil").getChild("Progreso").getChild("Mejoras"); },
    def: function (id) { const i = G().get("DatosGame").getChild("Items"); return i.hasChild(id) ? i.getChild(id).toJSObject() : null; },
    esMejora: function (id) { const d = P.def(id); return !!d && d.Tipo === "mejora"; },
    tiene: function (id) { const m = P.mejoras(); return m.hasChild(id) && m.getChild(id).getAsNumber() === 1; },
    cumple: function (req) { return (Array.isArray(req) ? req : []).every(function (id) { return P.tiene(id); }); },
    // Nombres de las mejoras que faltan para entrar a un mapa ([] = abierto)
    faltan: function (mapaId) {
      const ms = G().get("DatosGame").getChild("Mapas");
      if (!ms.hasChild(mapaId) || !ms.getChild(mapaId).hasChild("Requiere")) return [];
      return (ms.getChild(mapaId).getChild("Requiere").toJSObject() || []).filter(function (id) { return !P.tiene(id); })
        .map(function (id) { const d = P.def(id); return d ? d.Nombre : id; });
    },
    valor: function (clave) {
      const m = P.mejoras().toJSObject() || {};
      return Object.keys(m).reduce(function (s, id) {
        const d = m[id] === 1 && P.def(id);
        return s + (d && d.Tipo === "mejora" && d.Efecto && typeof d.Efecto[clave] === "number" ? d.Efecto[clave] : 0);
      }, 0);
    },
    tope: function (clave, defecto) { const c = G().get("DatosGame").getChild("Config").getChild("Progreso"); return c.hasChild(clave) ? c.getChild(clave).getAsNumber() : defecto; },
    filasAlijo: function () { return Math.min(P.tope("AlijoFilasMax", 3), P.valor("AlijoFilas")); },
    descuento: function () { return Math.min(P.tope("DescuentoMax", 0.5), P.valor("Descuento")); },
    extraccionRapida: function () { return Math.min(P.tope("ExtraccionMax", 0.5), P.valor("ExtraccionRapida")); },
    precio: function (n) { return n > 0 ? Math.max(1, Math.round(n * (1 - P.descuento()))) : 0; },
    // Instala la mejora (el cobro lo hace quien llama). false si no existe o ya la tienes.
    comprar: function (id) {
      if (!P.esMejora(id) || P.tiene(id)) return false;
      P.mejoras().getChild(id).setNumber(1); return true;
    }
  };
})(runtimeScene);'''
ex = next(e for e in p["externalEvents"] if e["name"] == "Sis_Objetos")
nuevo = {**{k: v for k, v in ex["events"][3].items() if k != "inlineCode"}, "inlineCode": LIB.split("\n")}
assert not any("lsProgreso" in "\n".join(e.get("inlineCode", [])) for e in ex["events"])
ex["events"].insert(4, nuevo); TODOS.append(nuevo)

# ---------- 2. lsInv (v10): filas extra del alijo y Perfil por defecto ----------
OBJ = "// Sis_Objetos: libreria compartida"
parchea(OBJ, "game.lsInv.version === 9", "game.lsInv.version === 10")
parchea(OBJ, "    version: 9,\n", "    version: 10,\n")
parchea(OBJ, '.getChild("Inventario").getChild(tipo);\n      return { w: c.getChild("Ancho").getAsNumber(), h: c.getChild("Alto").getAsNumber() };',
 '.getChild("Inventario").getChild(tipo);\n      const extra = tipo === "Alijo" && game.lsProgreso ? game.lsProgreso.filasAlijo() : 0; // mejoras de alijo\n'
 '      return { w: c.getChild("Ancho").getAsNumber(), h: c.getChild("Alto").getAsNumber() + extra };')
parchea(OBJ, 'Excedente: [], Rapido: ["", "", ""],', 'Excedente: [], Rapido: ["", "", ""], Progreso: { Mejoras: {} },')

# ---------- 3. lsComercio (v2): descuento y mercancia con Requiere / mejora ya comprada ----------
COM = "// Sis_Comercio (Santuario)"
parchea(COM, "game.lsComercio.version !== 1", "game.lsComercio.version !== 2")
parchea(COM, "      version: 1,\n", "      version: 2,\n")
parchea(COM, "        (v.Vende || []).forEach(function (o) {\n          const e = L.nueva(o.ItemId, o.Cantidad || 1);\n          if (!e) return;",
 "        const PG = game.lsProgreso;\n"
 "        (v.Vende || []).forEach(function (o) {\n"
 "          const mejora = PG && PG.esMejora(o.ItemId);\n"
 "          if (PG && (!PG.cumple(o.Requiere) || (mejora && PG.tiene(o.ItemId)))) return; // desbloqueo de venta / mejora ya instalada\n"
 "          const e = L.nueva(o.ItemId, o.Cantidad || 1);\n          if (!e) return;")
parchea(COM, "e.Tienda = { Precio: o.Precio, Coste: o.Coste || {} };", "e.Tienda = { Precio: PG && !mejora ? PG.precio(o.Precio) : o.Precio, Coste: o.Coste || {} };")

# ---------- 4. Inventario: comprar una mejora la instala (no va a la mochila) ----------
parchea("const comprar = function (e, hacer)", '    if (!CO.puedePagar(t)) { L.aviso(runtimeScene, tc("NoDinero"), 2); return; }\n    if (hacer(e)) CO.pagar(t);',
 '    if (!CO.puedePagar(t)) { L.aviso(runtimeScene, tc("NoDinero"), 2); return; }\n'
 '    if (game.lsProgreso && game.lsProgreso.esMejora(e.ItemId)) { // mejora permanente: se instala y sale del stock\n'
 '      if (game.lsProgreso.comprar(e.ItemId)) { CO.pagar(t); U.otro.fromJSObject(CO.stock(U.tienda)); U.sucio = true; L.aviso(runtimeScene, tc("Mejora").replace("{nombre}", L.nombre(e.ItemId)), 3); }\n'
 '      return;\n    }\n'
 '    if (hacer(e)) CO.pagar(t);')

# ---------- 5. Portales: mapa cerrado sin sus mejoras ----------
parchea("[Portal] Destino desconocido",
 '  const nombre = v.get("Nombre").getAsString() || mapas.getChild(destino).getChild("Config").getChild("Nombre").getAsString();\n',
 '  const nombre = v.get("Nombre").getAsString() || mapas.getChild(destino).getChild("Config").getChild("Nombre").getAsString();\n'
 '  const faltan = game.lsProgreso ? game.lsProgreso.faltan(destino) : [];\n'
 '  if (faltan.length) { // mapa sin desbloquear (DatosGame.Mapas.<Id>.Requiere)\n'
 '    P.proponer("Viajar", dmin, "[color=#ff6666]" + g.get("DatosGame").getChild("Textos").getChild("Expedicion").getChild("MapaBloqueado").getAsString().replace("{mejora}", faltan.join(", ")) + "[/color] " + nombre);\n'
 '    return;\n  }\n')

# ---------- 6. Extraccion rapida ----------
parchea('const total = pv.get("Tiempo")', '  const total = pv.get("Tiempo").getAsNumber() > 0 ? pv.get("Tiempo").getAsNumber() : g.get("Mapa").getChild("Extraccion").getChild("Tiempo").getAsNumber();',
 '  const base = pv.get("Tiempo").getAsNumber() > 0 ? pv.get("Tiempo").getAsNumber() : g.get("Mapa").getChild("Extraccion").getChild("Tiempo").getAsNumber();\n'
 '  const total = base * (1 - (game.lsProgreso ? game.lsProgreso.extraccionRapida() : 0)); // mejora Extractor')

# ---------- 7. Carga: Progreso antes que el alijo (sus filas extra dependen de las mejoras) ----------
parchea('let sobra = cargarCuadricula(perfil.getChild("Alijo")', '    if (version >= 2) {\n      let sobra = cargarCuadricula(perfil.getChild("Alijo")',
 '    // Progresion (B5): antes que el alijo, porque sus filas extra dependen de las mejoras. Partidas viejas: sin mejoras.\n'
 '    { const m = {}, pm = c.Progreso && c.Progreso.Mejoras; if (pm && typeof pm === "object") Object.keys(pm).forEach(function (k) { if (pm[k] === 1) m[k] = 1; }); perfil.getChild("Progreso").getChild("Mejoras").fromJSObject(m); }\n'
 '    if (version >= 2) {\n      let sobra = cargarCuadricula(perfil.getChild("Alijo")')

# ---------- 8. Datos ----------
dg = gvar(p, "DatosGame"); it = child(dg, "Items")
def mejora(id, nombre, corto, desc, efecto):
    assert not child(it, id)
    d = to_py(child(it, "Componentes")); d.update({"Tipo": "mejora", "Nombre": nombre, "Corto": corto, "Descripcion": desc, "Ancho": 2, "Alto": 1, "MaxPila": 1, "Apilable": 0, "Valor": 0, "Rareza": 2, "Efecto": efecto})
    setchild(it, id, d)
mejora("Mejora_Alijo1", "Alijo ampliado I", "Alijo I", "+2 filas en el alijo del Santuario.", {"AlijoFilas": 2})
mejora("Mejora_Alijo2", "Alijo ampliado II", "Alijo II", "+1 fila en el alijo (maximo +3 en total).", {"AlijoFilas": 1})
mejora("Mejora_Descuento", "Contrato de proveedores", "Contrato", "-10% en los precios de todos los vendedores.", {"Descuento": 0.1})
mejora("Mejora_Extractor", "Baliza de extraccion", "Baliza", "-25% del tiempo de extraccion en todos los mapas.", {"ExtraccionRapida": 0.25})
mejora("Mejora_AccesoMina", "Permiso de la Mina", "Mina", "Abre el paso a la Mina desde la Gasolinera.", {})
mejora("Mejora_LicenciaArmero", "Licencia del Armero", "Licencia", "El Armero empieza a vender la SB24.", {})
vd = child(dg, "Vendedores"); assert not child(vd, "Ingeniero")
setchild(vd, "Ingeniero", {"Nombre": "Ingeniero", "Color": "150;220;160", "FactorCompra": 0, "Ancho": 4, "Alto": 3, "Compra": [], "Vende": [
    {"ItemId": "Mejora_Alijo1", "Cantidad": 1, "Precio": 120, "Coste": {}},
    {"ItemId": "Mejora_Alijo2", "Cantidad": 1, "Precio": 250, "Coste": {"Componentes": 3}, "Requiere": ["Mejora_Alijo1"]},
    {"ItemId": "Mejora_Descuento", "Cantidad": 1, "Precio": 250, "Coste": {}},
    {"ItemId": "Mejora_Extractor", "Cantidad": 1, "Precio": 200, "Coste": {"Componentes": 2}},
    {"ItemId": "Mejora_AccesoMina", "Cantidad": 1, "Precio": 200, "Coste": {"Chatarra": 5}},
    {"ItemId": "Mejora_LicenciaArmero", "Cantidad": 1, "Precio": 150, "Coste": {}}]})
arm = child(child(vd, "Armero"), "Vende")
sb = next(c for c in arm["children"] if to_py(c)["ItemId"] == "Arma_SB24")
assert not child(sb, "Requiere"); sb["children"].append(V("Requiere", ["Mejora_LicenciaArmero"]))
mina = child(child(dg, "Mapas"), "Mina"); assert not child(mina, "Requiere"); mina["children"].append(V("Requiere", ["Mejora_AccesoMina"]))
cfg = child(dg, "Config"); assert not child(cfg, "Progreso")
cfg["children"].append(V("Progreso", {"AlijoFilasMax": 3, "DescuentoMax": 0.5, "ExtraccionMax": 0.5}))
child(child(cfg, "Inventario"), "ColorTipo")["children"].append(V("mejora", "70;110;120"))
tx = child(dg, "Textos")
child(tx, "Comercio")["children"].append(V("Mejora", "Mejora instalada: {nombre}"))
child(tx, "Expedicion")["children"].append(V("MapaBloqueado", "Cerrado. Falta: {mejora}"))
pf = gvar(p, "Perfil"); assert not child(pf, "Progreso"); pf["children"].append(V("Progreso", {"Mejoras": {}}))

# ---------- 9. Ingeniero en el Santuario (copia de la instancia del Chatarrero) ----------
hub = escena(p, "Base_Hub")
base = next(i for i in hub["instances"] if i["name"] == "Vendedor")
n = copy.deepcopy(base); nuevos_uuid(n); n["x"] = 672
n["initialVariables"] = [{**v, "value": "Ingeniero"} if v["name"] == "Id" else v for v in n["initialVariables"]]
hub["instances"].append(n)
guardar(p, ruta); print("fase 33 aplicada")
