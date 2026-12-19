"""Fase 48 (S3, ADR-031): almacen central con cupos por categoria + terminal = alijo + migracion segura de las cajas del Santuario.
Una sola lista (Perfil.Alijo); la categoria sale del Tipo del objeto (Config.Almacen.Categorias); cupo en celdas; General = lo que sobra.
lsInv v12 (categoria, cupo, usado, admite; meter con cupos solo en "Alijo"). Perfil.Migraciones.CajasSantuario (aditivo, Perfil.Version sigue en 3).
Las 2 cajas del Santuario pasan a Tipo "Almacen" (abren el alijo). Sus instancias NO se quitan aqui (S3b, tras probar con un guardado real).
Uso: python3 Herramientas/fases/fase48_almacen.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
D = gvar(p, "DatosGame"); cfg = child(D, "Config")
assert child(cfg, "Almacen") is None, "ya aplicada"
# ---------- 1. datos ----------
alm = {"Categorias": {"accesorio": "Armas", "arma": "Armas", "material": "Materiales", "municion": "Municion", "reparacion": "Medicina"},
       "Orden": ["Armas", "Municion", "Medicina", "Materiales", "General"],
       "Cupo": {"Armas": 30, "Municion": 15, "Medicina": 15, "Materiales": 25},  # celdas; General = el resto del alijo (ADR-031, D4)
       "MigrarCajas": ["Prueba_1", "Prueba_2"]}
cfg["children"].insert(next(n for n, c in enumerate(cfg["children"]) if c["name"] == "FeedbackArma"), V("Almacen", alm))
cont = child(D, "Contenedores")
cont["children"].insert(next(n for n, c in enumerate(cont["children"]) if c["name"] == "Caja"),
                        V("Almacen", {"Alto": 1, "Ancho": 1, "Almacen": 1, "Busqueda": 0, "Nombre": "Terminal de almacen", "TablaLoot": ""}))
TXT = {"CatArmas": "Armas", "CatMateriales": "Material", "CatMedicina": "Medicina", "CatMunicion": "Municion", "CatGeneral": "General", "CupoLleno": "Cupo de {cat} lleno ({n}/{max})"}
TEN = {"CatArmas": "Weapons", "CatMateriales": "Materials", "CatMedicina": "Medicine", "CatMunicion": "Ammo", "CatGeneral": "General", "CupoLleno": "{cat} storage full ({n}/{max})"}
inv = child(child(D, "Textos"), "Inventario"); [setchild(inv, k, v) for k, v in TXT.items()]
idi = child(child(child(D, "Idiomas"), "Traducciones"), "en"); inv_en = child(child(idi, "Textos"), "Inventario"); [setchild(inv_en, k, v) for k, v in TEN.items()]
setchild(child(idi, "Contenedores"), "Almacen", {"Nombre": "Storage terminal"})
perfil = gvar(p, "Perfil")
perfil["children"].insert(next(n for n, c in enumerate(perfil["children"]) if c["name"] == "Misiones"), V("Migraciones", {"CajasSantuario": 0}))
# las 2 cajas del Santuario abren el almacen (mismo Id: la migracion las lee por Id)
hub = escena(p, "Base_Hub"); n = 0
for i in hub["instances"]:
    if i["name"] == "Contenedor":
        t = next(v for v in i["initialVariables"] if v["name"] == "Tipo"); assert t["value"] == "Prueba"; t["value"] = "Almacen"; n += 1
assert n == 2
# ---------- 2. lsInv v12 ----------
parchea("// Sis_Objetos", ("game.lsInv.version === 11", "game.lsInv.version === 12"), ("    version: 11,", "    version: 12,"),
  ("      return { Nombre: c.Nombre, TablaLoot: c.TablaLoot, w: c.Ancho, h: c.Alto, Busqueda: c.Busqueda || 0 };",
   "      return { Nombre: c.Nombre, TablaLoot: c.TablaLoot, w: c.Ancho, h: c.Alto, Busqueda: c.Busqueda || 0, Almacen: c.Almacen === 1 };"),
  ("    // Mete una instancia en una cuadricula (array de variables): primero apila, luego busca hueco.\n    // Devuelve la cantidad que no cupo (0 = entro todo).\n    meter: function (arrVar, inst, tipo) {",
   "    // Almacen (ADR-031): categoria = Items.<Id>.Categoria o Config.Almacen.Categorias[Tipo] o \"General\". Cupo en celdas (Ancho x Alto de cada pila);\n"
   "    // General = lo que queda del alijo (con las filas de las mejoras). Solo cuenta en el \"Alijo\"; lo que ya excede un cupo se queda (solo se frenan entradas nuevas).\n"
   "    almacenCfg: function () { return G().get(\"DatosGame\").getChild(\"Config\").getChild(\"Almacen\").toJSObject(); },\n"
   "    categoria: function (itemId) { const d = L.def(itemId); return d ? d.Categoria || L.almacenCfg().Categorias[d.Tipo] || \"General\" : \"General\"; },\n"
   "    cupo: function (cat) {\n      const c = L.almacenCfg().Cupo, g = L.grid(\"Alijo\");\n"
   "      return cat === \"General\" ? Math.max(0, g.w * g.h - Object.keys(c).reduce(function (s, k) { return s + c[k]; }, 0)) : c[cat] || 0;\n    },\n"
   "    usado: function (lista, cat) { return lista.reduce(function (s, e) { const t = L.tam(e.ItemId); return L.categoria(e.ItemId) === cat ? s + t.w * t.h : s; }, 0); },\n"
   "    // true si cabe una pila nueva de ese objeto en el cupo de su categoria\n"
   "    admite: function (lista, itemId) { const c = L.categoria(itemId), t = L.tam(itemId); return L.usado(lista, c) + t.w * t.h <= L.cupo(c); },\n"
   "    // Mete una instancia en una cuadricula (array de variables): primero apila, luego busca hueco (en el Alijo, solo si hay cupo; sinCupo = migraciones y cargas).\n    // Devuelve la cantidad que no cupo (0 = entro todo).\n    meter: function (arrVar, inst, tipo, sinCupo) {"),
  ("        const p = L.hueco(lista, t.w, t.h, grid);\n        if (!p) break;", "        const p = L.hueco(lista, t.w, t.h, grid);\n        if (!p || (tipo === \"Alijo\" && !sinCupo && !L.admite(lista, inst.ItemId))) break;"),
  ("Mochila: [], Alijo: [], Contenedores: {},", "Mochila: [], Alijo: [], Contenedores: {}, Migraciones: { CajasSantuario: 0 },"))
# ---------- 3. interfaz: cupos al soltar, aviso y contadores ----------
parchea("// Sis_Inventario (interfaz)",
  ("  const tx = function (k) { return TX.getChild(k).getAsString(); };\n",
   "  const tx = function (k) { return TX.getChild(k).getAsString(); };\n"
   "  // Almacen (ADR-031): aviso si el cupo de la categoria impide meter el objeto en el alijo\n"
   "  const avisoCupo = function (lista, itemId) {\n    if (L.admite(lista, itemId)) return;\n    const c = L.categoria(itemId);\n"
   "    L.aviso(runtimeScene, tx(\"CupoLleno\").replace(\"{cat}\", tx(\"Cat\" + c)).replace(\"{n}\", L.usado(lista, c)).replace(\"{max}\", L.cupo(c)), 2);\n  };\n"),
  ("            if (!pos) return false;\n", "            if (!pos || (d.tipo === \"Alijo\" && !L.admite(lista, actual.ItemId))) return false;\n"),
  ("    return { x: p.x + cx * C, y: p.y + cy * C, w: t.w * C, h: t.h * C, ok: L.libre(lista, t.w, t.h, cx, cy, grid), hacer: function () {",
   "    const cupoOk = p.tipo !== \"Alijo\" || d.tipo === \"Alijo\" || L.admite(lista, d.e.ItemId), hay = L.libre(lista, t.w, t.h, cx, cy, grid);\n"
   "    return { x: p.x + cx * C, y: p.y + cy * C, w: t.w * C, h: t.h * C, ok: hay && cupoOk, cupoLleno: hay && !cupoOk, hacer: function () {"),
  ("    else if (!(dest.ok && dest.hacer())) devolver(d);", "    else if (!(dest.ok && dest.hacer())) { if (dest.cupoLleno) avisoCupo(panelBajo.v.toJSObject(), d.e.ItemId); devolver(d); }"),
  ("      if (resto > 0) { e.Cantidad = resto; devolver({ e: e, v: p.v, slot: !!p.slot }); }",
   "      if (resto > 0) { e.Cantidad = resto; if (hasta.tipo === \"Alijo\") avisoCupo(hasta.v.toJSObject(), e.ItemId); devolver({ e: e, v: p.v, slot: !!p.slot }); }"),
  ("      if (p.slot && !lista.length) texto(p.etiqueta, p.x + 4, p.y + 2, 12);",
   "      if (p.tipo === \"Alijo\" && !p.tienda) { const A = p.v.toJSObject(); texto(L.almacenCfg().Orden.map(function (c) { return tx(\"Cat\" + c) + \" \" + L.usado(A, c) + \"/\" + L.cupo(c); }).join(\"  \"), p.x, p.y - 13, 10); }\n"
   "      if (p.slot && !lista.length) texto(p.etiqueta, p.x + 4, p.y + 2, 12);"))
# ---------- 4. terminal: la caja del Santuario con Almacen abre el alijo ----------
parchea("// Sis_Contenedores (Santuario y mapas)",
  ("  const abrir = function (b) {\n", "  const abrir = function (b) {\n"
   "    if (b.def.Almacen && !enExp) { // terminal del Santuario: el mismo alijo que Tab (ADR-031)\n"
   "      (runtimeScene.lsInvUI || (runtimeScene.lsInvUI = {})).pedir = { lista: g.get(\"Perfil\").getChild(\"Alijo\"), tipo: \"Alijo\", titulo: g.get(\"DatosGame\").getChild(\"Textos\").getChild(\"Inventario\").getChild(\"Alijo\").getAsString() };\n      return;\n    }\n"))
# ---------- 5. carga: marca + migracion de las cajas (copia de seguridad, comprobacion, idempotente) ----------
parchea("// Aplica Partida.Carga (ya clasificada)",
  ("    sinSitio.forEach(function (e) { const r = L.meter(destVar, e, tipo);", "    sinSitio.forEach(function (e) { const r = L.meter(destVar, e, tipo, true);"),
  ("  if (sis.getChild(\"Aplicable\").getAsNumber() === 1) {\n", "  let migrado = false;\n  if (sis.getChild(\"Aplicable\").getAsNumber() === 1) {\n"),
  ("      // Creditos (fase 9):",
   "      // S3 (ADR-031): las cajas del Santuario pasan al alijo central. Se prueba sobre el alijo real con copia de seguridad y solo se confirma si el conteo por ItemId cuadra;\n"
   "      // entonces se vacian las cajas y se pone la marca (idempotente). Si algo falla queda todo como estaba y se reintenta al cargar. Sin cupos: nunca se rechaza nada.\n"
   "      if (version >= 3) {\n        const mig = perfil.getChild(\"Migraciones\").getChild(\"CajasSantuario\");\n"
   "        mig.setNumber(c.Migraciones && c.Migraciones.CajasSantuario === 1 ? 1 : 0);\n"
   "        if (mig.getAsNumber() !== 1) {\n"
   "          const pc = perfil.getChild(\"Contenedores\"), A = perfil.getChild(\"Alijo\"), X = perfil.getChild(\"Excedente\");\n"
   "          const ids = g.get(\"DatosGame\").getChild(\"Config\").getChild(\"Almacen\").getChild(\"MigrarCajas\").toJSObject().filter(function (id) { return pc.hasChild(id) && pc.getChild(id).hasChild(\"Contenido\"); });\n"
   "          const items = [].concat.apply([], ids.map(function (id) { const l = pc.getChild(id).getChild(\"Contenido\").toJSObject(); return Array.isArray(l) ? l : []; }));\n"
   "          const cuenta = function (ls) { const r = {}; ls.forEach(function (l) { l.forEach(function (e) { r[e.ItemId] = (r[e.ItemId] || 0) + e.Cantidad; }); }); return r; };\n"
   "          const igual = function (a, b) { const k = Object.keys(a); return k.length === Object.keys(b).length && k.every(function (i) { return a[i] === b[i]; }); };\n"
   "          const a0 = A.toJSObject(), x0 = X.toJSObject(), x1 = x0.slice(), antes = cuenta([a0, x0, items]);\n"
   "          items.forEach(function (e) { const r = L.meter(A, e, \"Alijo\", true); if (r > 0) x1.push(Object.assign({}, e, { Cantidad: r })); });\n"
   "          if (igual(antes, cuenta([A.toJSObject(), x1]))) {\n"
   "            X.fromJSObject(x1); ids.forEach(function (id) { pc.getChild(id).getChild(\"Contenido\").fromJSObject([]); });\n"
   "            mig.setNumber(1); migrado = true;\n"
   "            if (x1.length > x0.length) L.aviso(runtimeScene, g.get(\"DatosGame\").getChild(\"Textos\").getChild(\"Jugador\").getChild(\"Excedente\").getAsString(), 6);\n"
   "          } else { A.fromJSObject(a0); console.warn(\"[Almacen] migracion de las cajas incompleta: no se toca nada y se reintenta al cargar\"); }\n"
   "        }\n      }\n"
   "      // Creditos (fase 9):"),
  ("  let guardar = false;\n", "  let guardar = migrado;\n"))
guardar_validado(p, ruta); open(ruta, "a").write("\n")
print("fase 48 aplicada")
