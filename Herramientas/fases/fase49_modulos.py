"""Fase 49 (S4, ADR-032): modulos del Santuario con niveles. Sustituyen a las mejoras sueltas; lsProgreso queda como fachada.
DatosGame.Modulos.<Id> {Orden, Nombre, Descripcion, Niveles[{Coste{Creditos, ItemId:n}, Requiere[], Efectos{}, Sustituye[Mejora_*]}]}; Perfil.Santuario.Modulos.<Id>.Nivel (aditivo, Perfil.Version sigue en 3).
Efectos (lista cerrada): AlijoFilas, Descuento, ExtraccionRapida, AlmacenCupo{Cat:n}, Stat{Atributo:{Suma|Mult}}.
nivel = max(guardado, nivel que sustituye a una mejora antigua poseida) -> idempotente; Perfil.Progreso.Mejoras no se toca. Efectos solo desde modulos (nunca doble).
lsModulos v1 (Sis_Objetos, tras lsMisiones), lsProgreso v2 (fachada), lsInv v13 (cupo + bonus de modulos), lsStats v2 (proveedor lsModulos.stats).
El Ingeniero deja de vender Mejora_* (los Items se conservan) y abre el panel de modulos (Vendedores.Ingeniero.Modulos = 1).
NO incluye las instancias ModuloSlot (posicion en el mapa: hay que colocarlas en el editor) ni Estacion/MisionesMax (S5).
Uso: python3 Herramientas/fases/fase49_modulos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [(ex, b) for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, *pares):
    cand = [b for _, b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
D = gvar(p, "DatosGame")
assert child(D, "Modulos") is None, "ya aplicada"
# ---------- 1. datos ----------
def nv(cred, mat=None, efectos=None, sust=None, req=None):
    c = {"Creditos": cred}; c.update(mat or {})
    return {"Coste": c, "Requiere": req or [], "Efectos": efectos or {}, "Sustituye": sust or []}
MOD = {
  "Almacen": {"Orden": 1, "Nombre": "Almacen central", "Descripcion": "Mas filas en el alijo.",
    "Niveles": [nv(120, efectos={"AlijoFilas": 2}, sust=["Mejora_Alijo1"]), nv(250, {"Componentes": 3}, {"AlijoFilas": 1}, ["Mejora_Alijo2"])]},
  "Armeria": {"Orden": 2, "Nombre": "Armeria", "Descripcion": "Licencia del Armero y mas cupo de armas.",
    "Niveles": [nv(150, efectos={"AlmacenCupo": {"Armas": 5}}, sust=["Mejora_LicenciaArmero"]), nv(300, {"Componentes": 3}, {"AlmacenCupo": {"Armas": 5}})]},
  "DepMunicion": {"Orden": 3, "Nombre": "Deposito de municion", "Descripcion": "Mas cupo de municion en el alijo.",
    "Niveles": [nv(150, {"Componentes": 1}, {"AlmacenCupo": {"Municion": 5}}), nv(250, {"Componentes": 2}, {"AlmacenCupo": {"Municion": 5}})]},
  "DepMedico": {"Orden": 4, "Nombre": "Deposito medico", "Descripcion": "Mas cupo de medicina en el alijo.",
    "Niveles": [nv(150, {"Componentes": 1}, {"AlmacenCupo": {"Medicina": 5}}), nv(250, {"Componentes": 2}, {"AlmacenCupo": {"Medicina": 5}})]},
  "Reactor": {"Orden": 5, "Nombre": "Reactor", "Descripcion": "Mas energia para correr y recuperarla antes.",
    "Niveles": [nv(300, {"Componentes": 2}, {"Stat": {"EnergiaMax": {"Suma": 20}, "EnergiaRegen": {"Suma": 4}}}),
                nv(450, {"Componentes": 4}, {"Stat": {"EnergiaMax": {"Suma": 20}, "EnergiaRegen": {"Suma": 4}}}),
                nv(700, {"Componentes": 6}, {"Stat": {"EnergiaMax": {"Suma": 20}, "EnergiaRegen": {"Suma": 4}}})]},
  "Comunicaciones": {"Orden": 6, "Nombre": "Comunicaciones", "Descripcion": "Descuento, extraccion rapida y acceso a la Mina.",
    "Niveles": [nv(250, efectos={"Descuento": 0.1}, sust=["Mejora_Descuento"]), nv(200, {"Componentes": 2}, {"ExtraccionRapida": 0.25}, ["Mejora_Extractor"]),
                nv(200, {"Chatarra": 5}, sust=["Mejora_AccesoMina"])]},
}
D["children"].insert(next(n for n, c in enumerate(D["children"]) if c["name"] == "Mapas"), V("Modulos", MOD))
TXT = {"Maximo": "Nivel maximo", "Requiere": "Requiere", "Instalar": "Instalar", "Falta": "Falta dinero o material", "Bloqueada": "Bloqueado",
       "Instalado": "Modulo instalado: {nombre} {n}", "Nivel": "Nivel"}
TEN = {"Maximo": "Max level", "Requiere": "Requires", "Instalar": "Install", "Falta": "Not enough money or material", "Bloqueada": "Locked",
       "Instalado": "Module installed: {nombre} {n}", "Nivel": "Level"}
tx = child(D, "Textos"); setchild(tx, "Modulos", TXT)
EN = {"Almacen": ("Central storage", "More rows in the stash."), "Armeria": ("Armory", "Armorer licence and more weapon storage."),
      "DepMunicion": ("Ammo depot", "More ammo storage in the stash."), "DepMedico": ("Medical depot", "More medicine storage in the stash."),
      "Reactor": ("Reactor", "More energy to sprint and recover sooner."), "Comunicaciones": ("Communications", "Discount, faster extraction and access to the Mine.")}
idi = child(child(child(D, "Idiomas"), "Traducciones"), "en")
setchild(child(idi, "Textos"), "Modulos", TEN)
mods_en = {k: {"Nombre": v[0], "Descripcion": v[1]} for k, v in EN.items()}
setchild(idi, "Modulos", mods_en)
ing = child(child(D, "Vendedores"), "Ingeniero")
child(ing, "Vende")["children"] = []
ing["children"].append(V("Modulos", 1))
perfil = gvar(p, "Perfil")
perfil["children"].insert(next(n for n, c in enumerate(perfil["children"]) if c["name"] == "Progreso") + 1, V("Santuario", {"Modulos": {}}))
# ---------- 2. lsModulos v1 (Sis_Objetos, tras lsMisiones) ----------
LSMOD = r"""// Modulos del Santuario (Sis_Objetos, ADR-032): DatosGame.Modulos.<Id> { Orden, Nombre, Descripcion, Niveles[{ Coste{Creditos, ItemId:n}, Requiere[], Efectos{}, Sustituye[Mejora_*] }] }.
// Estado: Perfil.Santuario.Modulos.<Id>.Nivel. nivel = max(guardado, nivel que sustituye a una mejora antigua poseida) (idempotente; Perfil.Progreso.Mejoras no se toca).
// Efectos (lista cerrada): AlijoFilas, Descuento, ExtraccionRapida, AlmacenCupo{Cat:n}, Stat{Atributo:{Suma|Mult}}. Se suman los de los niveles 1..nivel. lsProgreso es la fachada de las mejoras antiguas.
(function (runtimeScene) {
  const game = runtimeScene.getGame();
  if (game.lsModulos && game.lsModulos.version === 1) return;
  const G = function () { return game.getVariables(); };
  const D = function () { return G().get("DatosGame"); };
  const Mo = game.lsModulos = {
    version: 1,
    // shortcut: estructura (niveles, efectos, costes) cacheada; los textos se leen frescos. Si se editan los datos en juego, recargar la escena.
    est: function () { return Mo._est || (Mo._est = D().getChild("Modulos").toJSObject() || {}); },
    def: function (id) { const m = D().getChild("Modulos"); return m.hasChild(id) ? m.getChild(id).toJSObject() : null; },
    ids: function () { const t = Mo.est(); return Object.keys(t).sort(function (a, b) { return (t[a].Orden || 0) - (t[b].Orden || 0); }); },
    max: function (id) { const d = Mo.est()[id]; return d ? d.Niveles.length : 0; },
    poseida: function (m) { const mj = G().get("Perfil").getChild("Progreso").getChild("Mejoras"); return mj.hasChild(m) && mj.getChild(m).getAsNumber() === 1; },
    nivel: function (id) {
      const d = Mo.est()[id]; if (!d) return 0;
      const ms = G().get("Perfil").getChild("Santuario").getChild("Modulos");
      let n = Math.min(d.Niveles.length, ms.hasChild(id) ? ms.getChild(id).getChild("Nivel").getAsNumber() : 0);
      d.Niveles.forEach(function (nv, i) { if ((nv.Sustituye || []).some(Mo.poseida)) n = Math.max(n, i + 1); });
      return n;
    },
    // "Id:n" = el modulo esta al menos en el nivel n
    tiene: function (ref) { const k = String(ref).split(":"); return k.length === 2 && Mo.nivel(k[0]) >= Number(k[1]); },
    // la mejora antigua cuenta como puesta si un nivel instalado la sustituye
    sustituida: function (mejora) { const t = Mo.est(); return Object.keys(t).some(function (id) { const n = Mo.nivel(id); return t[id].Niveles.some(function (nv, i) { return i < n && (nv.Sustituye || []).indexOf(mejora) >= 0; }); }); },
    efectos: function () { const t = Mo.est(), r = []; Object.keys(t).forEach(function (id) { const n = Mo.nivel(id); for (let i = 0; i < n; i++) r.push(t[id].Niveles[i].Efectos || {}); }); return r; },
    valor: function (clave) { return Mo.efectos().reduce(function (s, e) { return s + (typeof e[clave] === "number" ? e[clave] : 0); }, 0); },
    cupo: function (cat) { return Mo.efectos().reduce(function (s, e) { return s + (e.AlmacenCupo && typeof e.AlmacenCupo[cat] === "number" ? e.AlmacenCupo[cat] : 0); }, 0); },
    // Proveedor de lsStats: { Suma{atributo:n}, Mult{atributo:x} } (funcion pura de lectura)
    stats: function () {
      const r = { Suma: {}, Mult: {} };
      Mo.efectos().forEach(function (e) { Object.keys(e.Stat || {}).forEach(function (a) {
        if (typeof e.Stat[a].Suma === "number") r.Suma[a] = (r.Suma[a] || 0) + e.Stat[a].Suma;
        if (typeof e.Stat[a].Mult === "number") r.Mult[a] = (r.Mult[a] === undefined ? 1 : r.Mult[a]) * e.Stat[a].Mult;
      }); });
      return r;
    },
    pago: function (nv) { const c = Object.assign({}, nv.Coste || {}), cr = c.Creditos || 0; delete c.Creditos; return { Precio: cr, Coste: c }; },
    nombreReq: function (r) { const k = String(r).split(":"); const d = k.length === 2 && Mo.def(k[0]); return d ? d.Nombre + " " + k[1] : game.lsInv.nombre(r); },
    cumple: function (nv) { return !game.lsProgreso || game.lsProgreso.cumple(nv.Requiere); },
    // Instala el siguiente nivel (el cobro lo hace quien llama). false si es el maximo o faltan requisitos.
    comprar: function (id) {
      const d = Mo.est()[id], n = Mo.nivel(id); if (!d || n >= d.Niveles.length || !Mo.cumple(d.Niveles[n])) return false;
      G().get("Perfil").getChild("Santuario").getChild("Modulos").getChild(id).getChild("Nivel").setNumber(n + 1); return true;
    },
    // Lista para el panel de lista del inventario: { id, titulo, lineas[], boton, ok, hacer() -> aviso }
    filas: function () {
      const T = D().getChild("Textos").getChild("Modulos"), t = function (k) { return T.getChild(k).getAsString(); }, C = game.lsComercio;
      return Mo.ids().map(function (id) {
        const d = Mo.def(id), n = Mo.nivel(id), mx = d.Niveles.length;
        const f = { id: id, titulo: d.Nombre + "  " + t("Nivel") + " " + n + "/" + mx, lineas: [d.Descripcion || "", ""], boton: t("Maximo"), ok: false, hacer: null };
        if (n >= mx) return f;
        const nv = Mo.est()[id].Niveles[n], pago = Mo.pago(nv); // niveles de la estructura cacheada; de def() solo los textos
        if (!Mo.cumple(nv)) { f.boton = t("Bloqueada"); f.lineas[1] = t("Requiere") + " " + (nv.Requiere || []).map(Mo.nombreReq).join(", "); return f; }
        f.lineas[1] = C ? C.costeTexto(pago) : "";
        f.ok = !!C && C.puedePagar(pago); f.boton = f.ok ? t("Instalar") : t("Falta");
        if (f.ok) f.hacer = function () { return C.pagar(pago) && Mo.comprar(id) ? t("Instalado").replace("{nombre}", d.Nombre).replace("{n}", String(n + 1)) : t("Falta"); };
        return f;
      });
    }
  };
})(runtimeScene);"""
sis = next(ex for ex, b in TODOS if "// Misiones (Sis_Objetos)" in "\n".join(b["inlineCode"]))
def hallar(evs, marca):
    for e in evs:
        if "inlineCode" in e and marca in "\n".join(e["inlineCode"]): return evs, e
        r = hallar(e.get("events", []), marca)
        if r: return r
lista, mis = hallar(sis["events"], "// Misiones (Sis_Objetos)")
nuevo = dict(mis); nuevo["inlineCode"] = LSMOD.split("\n"); nuevo.pop("persistentUuid", None)
lista.insert(lista.index(mis) + 1, nuevo)
TODOS.append((sis, nuevo))
# ---------- 3. lsProgreso v2 (fachada) ----------
parchea("// Progresion (Sis_Objetos)",
  ("game.lsProgreso.version === 1", "game.lsProgreso.version === 2"), ("    version: 1,", "    version: 2,"),
  ("// Desbloqueos: DatosGame.Mapas", "// v2 (ADR-032): fachada de DatosGame.Modulos. Los efectos salen SOLO de los modulos; tiene() acepta una mejora antigua (poseida o sustituida por un modulo) o \"Modulo:Nivel\".\n// Desbloqueos: DatosGame.Mapas"),
  ("    tiene: function (id) { const m = P.mejoras(); return m.hasChild(id) && m.getChild(id).getAsNumber() === 1; },",
   "    tiene: function (id) {\n      const M = game.lsModulos; if (String(id).indexOf(\":\") > 0) return !!M && M.tiene(id);\n"
   "      const m = P.mejoras(); return (m.hasChild(id) && m.getChild(id).getAsNumber() === 1) || (!!M && M.sustituida(id));\n    },"),
  ("        .map(function (id) { const d = P.def(id); return d ? d.Nombre : id; });", "        .map(function (id) { const d = P.def(id); return d ? d.Nombre : game.lsModulos ? game.lsModulos.nombreReq(id) : id; });"),
  ("    valor: function (clave) {\n      const m = P.mejoras()", "    valor: function (clave) {\n      if (game.lsModulos) return game.lsModulos.valor(clave);\n      const m = P.mejoras()"))
# ---------- 4. lsInv v13: bonus de cupo de los modulos ----------
parchea("// Sis_Objetos", ("game.lsInv.version === 12", "game.lsInv.version === 13"), ("    version: 12,", "    version: 13,"),
  ("      const c = L.almacenCfg().Cupo, g = L.grid(\"Alijo\");\n      return cat === \"General\" ? Math.max(0, g.w * g.h - Object.keys(c).reduce(function (s, k) { return s + c[k]; }, 0)) : c[cat] || 0;",
   "      const c = L.almacenCfg().Cupo, g = L.grid(\"Alijo\"), b = function (k) { return (c[k] || 0) + (game.lsModulos ? game.lsModulos.cupo(k) : 0); }; // + bonus de modulos (ADR-032)\n"
   "      return cat === \"General\" ? Math.max(0, g.w * g.h - Object.keys(c).reduce(function (s, k) { return s + b(k); }, 0)) : b(cat);"),
  ("Migraciones: { CajasSantuario: 0 },", "Migraciones: { CajasSantuario: 0 }, Santuario: { Modulos: {} },"))
# ---------- 5. lsStats v2: capa de modulos ----------
parchea("// Estadisticas del jugador", ("game.lsStats.version !== 1", "game.lsStats.version !== 2"), ("    version: 1,", "    version: 2,"),
  ("    proveedores: [function (raiz) { return game.lsRobot && game.lsRobot.stats ? game.lsRobot.stats(raiz) : null; }],",
   "    proveedores: [function (raiz) { return game.lsRobot && game.lsRobot.stats ? game.lsRobot.stats(raiz) : null; },\n"
   "      function () { return game.lsModulos ? game.lsModulos.stats() : null; }], // Santuario (S4)"))
# ---------- 6. panel: el Ingeniero abre los modulos ----------
parchea("// Sis_Inventario (interfaz)", ("const MN = U.menu ? (U.menu.tipo === \"fabricar\" ? game.lsComercio : game.lsMisiones) : null;",
  "const MN = U.menu ? (U.menu.tipo === \"fabricar\" ? game.lsComercio : U.menu.tipo === \"modulos\" ? game.lsModulos : game.lsMisiones) : null;"),
  ("// Panel de lista (U.menu = { tipo: fabricar|misiones, id })", "// Panel de lista (U.menu = { tipo: fabricar|misiones|modulos, id })"))
parchea("// Sis_Comercio",
  ("TX.getChild(v.Misiones ? \"Hablar\" : \"Comerciar\")", "TX.getChild(v.Misiones || v.Modulos ? \"Hablar\" : \"Comerciar\")"),
  ("  if (g.get(\"Input\").getChild(\"Interactuar\").getAsNumber() === 1 && g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() === \"Comerciar\" && v.Misiones) {",
   "  if (g.get(\"Input\").getChild(\"Interactuar\").getAsNumber() === 1 && g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() === \"Comerciar\" && v.Modulos) { // Ingeniero: lista de modulos (ADR-032)\n"
   "    if (game.lsModulos) UI.pedir = { lista: null, tipo: \"\", titulo: v.Nombre, menu: { tipo: \"modulos\", id: id } };\n    return;\n  }\n"
   "  if (g.get(\"Input\").getChild(\"Interactuar\").getAsNumber() === 1 && g.get(\"Interaccion\").getChild(\"Tipo\").getAsString() === \"Comerciar\" && v.Misiones) {"))
# ---------- 7. carga: modulos del guardado (tolerante), antes del alijo porque sus filas dependen de ellos ----------
parchea("// Aplica Partida.Carga (ya clasificada)",
  ("perfil.getChild(\"Progreso\").getChild(\"Mejoras\").fromJSObject(m); }",
   "perfil.getChild(\"Progreso\").getChild(\"Mejoras\").fromJSObject(m); }\n"
   "    // Modulos del Santuario (S4): solo ids que siguen en los datos, nivel entero dentro del maximo. Partidas viejas: sin modulos.\n"
   "    { const sm = c.Santuario && c.Santuario.Modulos, o = {}, LM = game.lsModulos; if (LM && sm && typeof sm === \"object\") Object.keys(sm).forEach(function (k) { const n = Math.floor(Number(sm[k] && sm[k].Nivel) || 0); if (LM.max(k) > 0 && n > 0) o[k] = { Nivel: Math.min(n, LM.max(k)) }; }); perfil.getChild(\"Santuario\").getChild(\"Modulos\").fromJSObject(o); }"))
guardar_validado(p, ruta); open(ruta, "a").write("\n")
print("fase 49 aplicada")
