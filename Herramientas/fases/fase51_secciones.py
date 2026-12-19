"""Fase 51 (S3c, ADR-036): el alijo son secciones, cada una con su cuadricula (Armas, Municion, Medicina, Materiales, General).
- Una sola lista Perfil.Alijo (formato intacto); cada objeto lleva Seccion (sin ella = General) y X,Y relativos a la cuadricula de su seccion. Aditivo (Perfil.Version sigue en 3).
- Config.Almacen.Secciones.<Cat> {Ancho, Alto} (todo por datos); General = Config.Inventario.Alijo + filas de mejoras. Se quita Config.Almacen.Cupo.
- Una seccion se abre con su modulo (Config.Almacen.Desbloqueo; sin entrada = abierta, p. ej. Materiales). Lo de una seccion cerrada va a General y se queda alli.
- Migracion segura (Perfil.Migraciones.AlijoSecciones): lo que esta en General y pertenece a una seccion abierta se recoloca en ella; conteo por ItemId antes = despues; lo que no cabe va a Excedente.
- Interfaz: pestanas = secciones (General primero y abierta por defecto), cada una con su cuadricula; soltar solo admite objetos de la seccion.
lsInv v15 (gridAlijo, seccion, sec; cupo/usado/admite por seccion; meter elige la seccion).
Uso: python3 Herramientas/fases/fase51_secciones.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
        assert t.count(viejo) == 1, (marca, viejo[:80], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
D = gvar(p, "DatosGame"); alm = child(child(D, "Config"), "Almacen")
assert child(alm, "Secciones") is None, "ya aplicada"
# ---------- 1. datos ----------
alm["children"] = [c for c in alm["children"] if c["name"] not in ("Cupo", "Orden")]
setchild(alm, "Orden", ["General", "Armas", "Municion", "Medicina", "Materiales"])
setchild(alm, "Secciones", {"Armas": {"Ancho": 8, "Alto": 5}, "Municion": {"Ancho": 6, "Alto": 4}, "Medicina": {"Ancho": 6, "Alto": 4}, "Materiales": {"Ancho": 8, "Alto": 5}})
inv = child(child(D, "Textos"), "Inventario"); setchild(inv, "VaEn", "Va en la seccion {cat}")
idi = child(child(child(D, "Idiomas"), "Traducciones"), "en"); setchild(child(child(idi, "Textos"), "Inventario"), "VaEn", "Goes in the {cat} section")
mg = child(gvar(p, "Perfil"), "Migraciones"); setchild(mg, "AlijoSecciones", 0)
# ---------- 2. lsInv v15 ----------
parchea("// Sis_Objetos", ("game.lsInv.version === 14", "game.lsInv.version === 15"), ("    version: 14,", "    version: 15,"),
  ("    cupo: function (cat) {\n      const c = L.almacenCfg().Cupo, g = L.grid(\"Alijo\"), b = function (k) { return (c[k] || 0) + (game.lsModulos ? game.lsModulos.cupo(k) : 0); }; // + bonus de modulos (ADR-032)\n"
   "      return cat === \"General\" ? Math.max(0, g.w * g.h - Object.keys(c).reduce(function (s, k) { return s + b(k); }, 0)) : b(cat);\n    },\n",
   "    // ADR-036: el alijo son secciones, cada una con su cuadricula (Config.Almacen.Secciones; General = Config.Inventario.Alijo + filas de mejoras).\n"
   "    // AlmacenCupo de un modulo = celdas extra de esa seccion -> filas.\n"
   "    gridAlijo: function (sec) {\n      const S = L.almacenCfg().Secciones || {}; if (sec === \"General\" || !S[sec]) return L.grid(\"Alijo\");\n"
   "      return { w: S[sec].Ancho, h: S[sec].Alto + (game.lsModulos ? Math.ceil(game.lsModulos.cupo(sec) / S[sec].Ancho) : 0) };\n    },\n"
   "    // Seccion donde entra un objeto nuevo: la de su categoria si esta abierta; si no, General. Lo ya guardado conserva su Seccion (sin ella = General).\n"
   "    seccion: function (itemId) { const c = L.categoria(itemId); return c !== \"General\" && (L.almacenCfg().Secciones || {})[c] && L.catAbierta(c) ? c : \"General\"; },\n"
   "    sec: function (e) { return e.Seccion || \"General\"; },\n"
   "    cupo: function (sec) { const g = L.gridAlijo(sec); return g.w * g.h; },\n"),
  ("    usado: function (lista, cat) { return lista.reduce(function (s, e) { const t = L.tam(e.ItemId); return L.categoria(e.ItemId) === cat ? s + t.w * t.h : s; }, 0); },",
   "    usado: function (lista, sec) { return lista.reduce(function (s, e) { const t = L.tam(e.ItemId); return L.sec(e) === sec ? s + t.w * t.h : s; }, 0); },"),
  ("    admite: function (lista, itemId) { const c = L.categoria(itemId), t = L.tam(itemId); return L.usado(lista, c) + t.w * t.h <= L.cupo(c); },",
   "    admite: function (lista, itemId) { const c = L.seccion(itemId), t = L.tam(itemId); return L.usado(lista, c) + t.w * t.h <= L.cupo(c); },"),
  ("      const lista = arr(arrVar), grid = L.grid(tipo), t = L.tam(inst.ItemId), max = L.maxPila(d);",
   "      const S = tipo === \"Alijo\" ? L.seccion(inst.ItemId) : \"\", lista = arr(arrVar), grid = S ? L.gridAlijo(S) : L.grid(tipo), t = L.tam(inst.ItemId), max = L.maxPila(d);"),
  ("        const p = L.hueco(lista, t.w, t.h, grid);\n", "        const p = L.hueco(S ? lista.filter(function (e) { return L.sec(e) === S; }) : lista, t.w, t.h, grid);\n"),
  ("        lista.push({ uid: uid || L.uid(), ItemId: inst.ItemId, Cantidad: n, X: p.x, Y: p.y, Estado: JSON.parse(JSON.stringify(inst.Estado || { Cargador: 0 })) });",
   "        const o = { uid: uid || L.uid(), ItemId: inst.ItemId, Cantidad: n, X: p.x, Y: p.y, Estado: JSON.parse(JSON.stringify(inst.Estado || { Cargador: 0 })) };\n        if (S) o.Seccion = S;\n        lista.push(o);"),
  ("Migraciones: { CajasSantuario: 0 },", "Migraciones: { CajasSantuario: 0, AlijoSecciones: 0 },"))
# ---------- 3. carga: Seccion tolerante + migracion ----------
parchea("// Aplica Partida.Carga (ya clasificada)",
  ("    (Array.isArray(origen) ? origen : []).map(renombra).filter(valida).map(limpia).forEach(function (e) {\n      const t = L.tam(e.ItemId);\n      if (conPosicion && L.libre(colocados, t.w, t.h, e.X, e.Y, grid)) colocados.push(e); else sinSitio.push(e);",
   "    const SEC = L.almacenCfg().Secciones || {};\n"
   "    (Array.isArray(origen) ? origen : []).map(renombra).filter(valida).map(function (o) {\n"
   "      const e = limpia(o); if (tipo === \"Alijo\") e.Seccion = typeof o.Seccion === \"string\" && SEC[o.Seccion] ? o.Seccion : \"General\"; return e; // Seccion: solo las que siguen en los datos; sin ella = General\n"
   "    }).forEach(function (e) {\n      const t = L.tam(e.ItemId), S = e.Seccion, g = S ? L.gridAlijo(S) : grid;\n"
   "      if (conPosicion && L.libre(S ? colocados.filter(function (c) { return L.sec(c) === S; }) : colocados, t.w, t.h, e.X, e.Y, g)) colocados.push(e); else sinSitio.push(e);"),
  ("      // Creditos (fase 9):",
   "      // S3c (ADR-036): el alijo pasa a secciones. Lo que esta en General y pertenece a una seccion abierta se recoloca en ella (lo demas no se mueve). Se comprueba por conteo de ItemId\n"
   "      // antes/despues; si no cuadra no se toca nada y se reintenta al cargar. Lo que no cabe va a Excedente (nunca se pierde). Idempotente por la marca.\n"
   "      if (version >= 3) {\n        const mk = perfil.getChild(\"Migraciones\").getChild(\"AlijoSecciones\");\n"
   "        mk.setNumber(c.Migraciones && c.Migraciones.AlijoSecciones === 1 ? 1 : 0);\n"
   "        if (mk.getAsNumber() !== 1) {\n"
   "          const A = perfil.getChild(\"Alijo\"), X = perfil.getChild(\"Excedente\");\n"
   "          const cuenta = function (ls) { const r = {}; ls.forEach(function (l) { l.forEach(function (e) { r[e.ItemId] = (r[e.ItemId] || 0) + e.Cantidad; }); }); return r; };\n"
   "          const igual = function (a, b) { const k = Object.keys(a); return k.length === Object.keys(b).length && k.every(function (i) { return a[i] === b[i]; }); };\n"
   "          const a0 = A.toJSObject(), x0 = X.toJSObject(), x1 = x0.slice(), antes = cuenta([a0, x0]);\n"
   "          const mueve = a0.filter(function (e) { return L.sec(e) === \"General\" && L.seccion(e.ItemId) !== \"General\"; });\n"
   "          A.fromJSObject(a0.filter(function (e) { return mueve.indexOf(e) < 0; }));\n"
   "          mueve.forEach(function (e) { const r = L.meter(A, e, \"Alijo\", true); if (r > 0) x1.push(Object.assign({}, e, { Cantidad: r })); });\n"
   "          if (igual(antes, cuenta([A.toJSObject(), x1]))) {\n"
   "            X.fromJSObject(x1); mk.setNumber(1); migrado = true;\n"
   "            if (x1.length > x0.length) L.aviso(runtimeScene, g.get(\"DatosGame\").getChild(\"Textos\").getChild(\"Jugador\").getChild(\"Excedente\").getAsString(), 6);\n"
   "          } else { A.fromJSObject(a0); console.warn(\"[Almacen] migracion a secciones incompleta: no se toca nada y se reintenta al cargar\"); }\n"
   "        }\n      }\n"
   "      // Creditos (fase 9):"))
# ---------- 4. interfaz ----------
parchea("// Sis_Inventario (interfaz)",
  ("pag: 0, cat: \"\", botones: [],", "pag: 0, cat: \"General\", botones: [],"),
  ("    const c = L.categoria(itemId);\n", "    const c = L.seccion(itemId);\n"),
  ("    const go = L.grid(U.otroTipo);\n    otroP = { x: ox + W - 40 - go.w * C, y: oy + 70, w: go.w, h: go.h, v: U.otro, tipo: U.otroTipo, titulo: U.otroTitulo, tienda: U.tienda };",
   "    const sec = U.otroTipo === \"Alijo\" && !U.tienda ? (U.cat || \"General\") : \"\", go = sec ? L.gridAlijo(sec) : L.grid(U.otroTipo); // alijo: la cuadricula de la seccion elegida\n"
   "    otroP = { x: ox + W - 40 - go.w * C, y: oy + 70, w: go.w, h: go.h, v: U.otro, tipo: U.otroTipo, titulo: U.otroTitulo, tienda: U.tienda, sec: sec };"),
  ("    return (Array.isArray(lista) ? lista : []).map(function (e) { const t = L.tam(e.ItemId); return { e: e, x: p.x + e.X * C,",
   "    return (Array.isArray(lista) ? lista : []).filter(function (e) { return !p.sec || L.sec(e) === p.sec; }).map(function (e) { const t = L.tam(e.ItemId); return { e: e, x: p.x + e.X * C,"),
  ("            const lista = d.v.toJSObject(), tt = L.tam(actual.ItemId), grid = p.hueco === \"Mochila\" && d.tipo === \"Mochila\" ? L.gridMochila(def) : L.grid(d.tipo);\n"
   "            const pos = L.libre(lista, tt.w, tt.h, d.e.X, d.e.Y, grid) ? { x: d.e.X, y: d.e.Y } : L.hueco(lista, tt.w, tt.h, grid);\n",
   "            const lista = d.v.toJSObject(), tt = L.tam(actual.ItemId), S = d.tipo === \"Alijo\" ? L.seccion(actual.ItemId) : \"\";\n"
   "            const grid = p.hueco === \"Mochila\" && d.tipo === \"Mochila\" ? L.gridMochila(def) : S ? L.gridAlijo(S) : L.grid(d.tipo), mismos = S ? lista.filter(function (e) { return L.sec(e) === S; }) : lista;\n"
   "            const pos = (!S || L.sec(d.e) === S) && L.libre(mismos, tt.w, tt.h, d.e.X, d.e.Y, grid) ? { x: d.e.X, y: d.e.Y } : L.hueco(mismos, tt.w, tt.h, grid);\n"
   "            if (S) actual.Seccion = S;\n"),
  ("    const lista = p.v.toJSObject(), grid = L.grid(p.tipo);\n",
   "    const lista = p.v.toJSObject(), grid = p.sec ? L.gridAlijo(p.sec) : L.grid(p.tipo), propia = p.sec ? lista.filter(function (e) { return L.sec(e) === p.sec; }) : lista;\n"),
  ("    const cupoOk = p.tipo !== \"Alijo\" || d.tipo === \"Alijo\" || L.admite(lista, d.e.ItemId), hay = L.libre(lista, t.w, t.h, cx, cy, grid);\n"
   "    return { x: p.x + cx * C, y: p.y + cy * C, w: t.w * C, h: t.h * C, ok: hay && cupoOk, cupoLleno: hay && !cupoOk, hacer: function () {\n"
   "      d.e.X = cx; d.e.Y = cy; lista.push(d.e); p.v.fromJSObject(lista); return true;\n",
   "    const secOk = !p.sec || (d.tipo === \"Alijo\" ? L.sec(d.e) : L.seccion(d.e.ItemId)) === p.sec; // solo entran objetos de la seccion que se ve\n"
   "    const cupoOk = p.tipo !== \"Alijo\" || d.tipo === \"Alijo\" || L.admite(lista, d.e.ItemId), hay = secOk && L.libre(propia, t.w, t.h, cx, cy, grid);\n"
   "    return { x: p.x + cx * C, y: p.y + cy * C, w: t.w * C, h: t.h * C, ok: hay && cupoOk, cupoLleno: hay && !cupoOk, secMal: !secOk, hacer: function () {\n"
   "      d.e.X = cx; d.e.Y = cy; if (p.sec) d.e.Seccion = p.sec; else delete d.e.Seccion; lista.push(d.e); p.v.fromJSObject(lista); return true;\n"),
  ("        p.v.fromJSObject(d.e);\n        return true;\n      };\n      return r;", "        delete d.e.Seccion; p.v.fromJSObject(d.e); // un hueco de equipo no es del alijo\n        return true;\n      };\n      return r;"),
  ("const resto = hasta.slot ? (hasta.v.fromJSObject(e), 0) : L.meter(hasta.v, e, hasta.tipo);", "const resto = hasta.slot ? (delete e.Seccion, hasta.v.fromJSObject(e), 0) : L.meter(hasta.v, e, hasta.tipo);"),
  ("if (dest.cupoLleno) avisoCupo(panelBajo.v.toJSObject(), d.e.ItemId);",
   "if (dest.cupoLleno) avisoCupo(panelBajo.v.toJSObject(), d.e.ItemId); else if (dest.secMal) L.aviso(runtimeScene, tx(\"VaEn\").replace(\"{cat}\", tx(\"Cat\" + L.seccion(d.e.ItemId))), 2);"),
  # pestanas = secciones, alineadas a la derecha (el panel cambia de ancho con la seccion)
  ("    const cats = [\"\"].concat(L.almacenCfg().Orden), w = Math.floor(pAl.w * C / cats.length);\n"
   "    cats.forEach(function (c, i) { U.pest.push({ x: pAl.x + i * w, y: pAl.y - 15, w: w - 2, h: 14, cat: c, ok: c === \"\" || L.catAbierta(c) }); });\n",
   "    const cats = L.almacenCfg().Orden, w = 74;\n"
   "    cats.forEach(function (c, i) { U.pest.push({ x: ox + W - 40 - (cats.length - i) * w, y: pAl.y - 15, w: w - 2, h: 14, cat: c, ok: L.catAbierta(c) }); });\n"),
  ("U.cat && p.tipo === \"Alijo\" && !p.tienda && L.categoria(r.e.ItemId) !== U.cat ? 50 : 190", "190"),
  ("texto(k.cat === \"\" ? tx(\"Todo\") : tx(\"Cat\" + k.cat) + \" \" + L.usado(A, k.cat) + \"/\" + L.cupo(k.cat), k.x + 3, k.y + 1, 10);",
   "texto(tx(\"Cat\" + k.cat) + \" \" + L.usado(A, k.cat) + \"/\" + L.cupo(k.cat), k.x + 3, k.y + 1, 10);"),
  ("      lista.filter(function (r) { return !U.cat || p.tipo !== \"Alijo\" || p.tienda || L.categoria(r.e.ItemId) === U.cat; }).forEach(dibujarItem);", "      lista.forEach(dibujarItem);"))
guardar_validado(p, ruta); open(ruta, "a").write("\n")
print("fase 51 aplicada")
