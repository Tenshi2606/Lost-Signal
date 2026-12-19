"""Fase 58 (B1): una sola estacion de trabajo (fabricar + reparar) en el almacen del Santuario.
- DatosGame.Mesas: queda solo `Taller` ("Mesa de trabajo") con Categorias.<Cat> {Orden, Requiere[], Reparar}: Medicina, Armas, Armaduras,
  Consumibles, Reparacion. Lo que antes pedia la mesa entera (Taller:1) lo pide ahora cada categoria. Fuera Mesas.Fabricador (y su instancia).
- Recetas.<Id>.Categoria (y Banco = Taller). Textos.Fabricar.Categorias.<Cat> + NadaCat (+ ingles).
- lsComercio v6: filasMesa de una mesa con Categorias devuelve filas con `cat`/`catNombre` (categoria bloqueada = una fila con el motivo, `catBloq`).
- Sis_Inventario: el panel de lista pinta pestanas cuando las filas traen `cat` (generico: cualquier proveedor puede usarlo). El clic cambia la
  lista en el mismo fotograma (misma leccion que la fase 56).
- Base_Hub: una sola MesaTrabajo (Id Taller) en la sala del almacen (tile 17,13).
Uso: python3 Herramientas/fases/fase58_estacion.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
DG = gvar(p, "DatosGame")
mesas = child(DG, "Mesas"); assert child(mesas, "Fabricador") is not None, "ya aplicada"
mesas["children"] = [V("Taller", {"Nombre": "Mesa de trabajo", "Categorias": {
    "Medicina": {"Orden": 1}, "Armas": {"Orden": 2, "Requiere": ["Taller:1"]}, "Armaduras": {"Orden": 3, "Requiere": ["Taller:1"]},
    "Consumibles": {"Orden": 4}, "Reparacion": {"Orden": 5, "Requiere": ["Taller:1"], "Reparar": 1}}})]
CAT = {"Rec_Bateria": "Consumibles", "Rec_ChalecoLigero": "Armaduras", "Rec_Cinta": "Medicina", "Rec_FiltroSellante": "Medicina", "Rec_KitReparacion": "Medicina", "Rec_Municion9mm": "Armas"}
for r in child(DG, "Recetas")["children"]:
    setchild(r, "Banco", "Taller"); r["children"].append(V("Categoria", CAT[r["name"]]))
def textos(fab, cats, nada):
    fab["children"].append(V("Categorias", cats)); fab["children"].append(V("NadaCat", nada))
textos(child(child(DG, "Textos"), "Fabricar"), {"Medicina": "Medicina", "Armas": "Armas", "Armaduras": "Armaduras", "Consumibles": "Consumibles", "Reparacion": "Reparación"}, "Nada en esta categoría")
EN = child(child(child(DG, "Idiomas"), "Traducciones"), "en")
child(EN, "Mesas")["children"] = [V("Taller", {"Nombre": "Workbench"})]
textos(child(child(EN, "Textos"), "Fabricar"), {"Medicina": "Medicine", "Armas": "Weapons", "Armaduras": "Armor", "Consumibles": "Consumables", "Reparacion": "Repair"}, "Nothing here yet")
# ---- lsComercio v6
parchea("game.lsComercio = {",
  ("if (!game.lsComercio || game.lsComercio.version !== 5) {", "if (!game.lsComercio || game.lsComercio.version !== 6) {"),
  ("      version: 5,", "      version: 6,"),
  ("        const md = C.mesa(mesaId); // estacion sin su modulo: una sola fila bloqueada con el motivo\n        if (md && game.lsProgreso && !game.lsProgreso.cumple(md.Requiere)) return [{ id: \"bloq\", titulo: md.Nombre, lineas: [t(\"Requiere\") + \" \" + (md.Requiere || []).map(function (r) { return game.lsModulos ? game.lsModulos.nombreReq(r) : r; }).join(\", \"), \"\"], boton: t(\"Bloqueada\"), ok: false, hacer: null }];",
   "        const md = C.mesa(mesaId), req = function (rs) { return t(\"Requiere\") + \" \" + (rs || []).map(function (r) { return game.lsModulos ? game.lsModulos.nombreReq(r) : r; }).join(\", \"); };\n        if (md && game.lsProgreso && !game.lsProgreso.cumple(md.Requiere)) return [{ id: \"bloq\", titulo: md.Nombre, lineas: [req(md.Requiere), \"\"], boton: t(\"Bloqueada\"), ok: false, hacer: null }]; // estacion sin su modulo: una fila con el motivo"),
  ("        return md && md.Reparar ? filas.concat(C.filasReparacion()) : filas;\n",
   "        if (!md || !md.Categorias) return md && md.Reparar ? filas.concat(C.filasReparacion()) : filas;\n"
   "        // Estacion por categorias (fase 58): Mesas.<Id>.Categorias.<Cat> {Orden, Requiere[], Reparar}. Cada fila lleva cat/catNombre (pestanas del panel);\n"
   "        // categoria bloqueada = una fila con el motivo (catBloq); categoria vacia = una fila informativa.\n"
   "        const TC = T.getChild(\"Categorias\"), out = [];\n"
   "        Object.keys(md.Categorias).sort(function (a, b) { return (md.Categorias[a].Orden || 0) - (md.Categorias[b].Orden || 0); }).forEach(function (c) {\n"
   "          const k = md.Categorias[c], nom = TC.hasChild(c) ? TC.getChild(c).getAsString() : c, marca = function (f) { f.cat = c; f.catNombre = nom; out.push(f); };\n"
   "          if (PG && !PG.cumple(k.Requiere)) return marca({ id: \"bloq\" + c, titulo: nom, lineas: [req(k.Requiere), \"\"], boton: t(\"Bloqueada\"), ok: false, hacer: null, catBloq: true });\n"
   "          const fs = filas.filter(function (f) { return C.receta(f.id).Categoria === c; }).concat(k.Reparar ? C.filasReparacion() : []);\n"
   "          (fs.length ? fs : [{ id: \"nada\" + c, titulo: t(\"NadaCat\"), lineas: [\"\", \"\"], boton: \"-\", ok: false, hacer: null }]).forEach(marca);\n"
   "        });\n"
   "        return out;\n"))
# ---- Sis_Inventario: pestanas del panel de lista
parchea("U.pest = [];",
  ("  if (filas) U.pag = Math.max(0, Math.min(U.pag || 0, Math.ceil(filas.length / LP.n) - 1));\n  const visibles = filas ? filas.slice(U.pag * LP.n, U.pag * LP.n + LP.n) : [];",
   "  // Pestanas del panel de lista: si las filas traen `cat`, una por categoria (en el orden de las filas); la elegida va en U.menu.cat\n"
   "  const catsL = []; (filas || []).forEach(function (f) { if (f.cat && catsL.indexOf(f.cat) < 0) catsL.push(f.cat); });\n"
   "  LP.y0 = LP.y;\n"
   "  if (catsL.length) { if (catsL.indexOf(U.menu.cat) < 0) U.menu.cat = catsL[0]; LP.y += 34; LP.n = Math.max(1, Math.floor((H - 104 - 150) / (LP.h + LP.gap))); }\n"
   "  const enCat = function () { return catsL.length ? filas.filter(function (f) { return f.cat === U.menu.cat; }) : filas; };\n"
   "  let lista = filas ? enCat() : null;\n"
   "  if (lista) U.pag = Math.max(0, Math.min(U.pag || 0, Math.ceil(lista.length / LP.n) - 1));\n"
   "  let visibles = lista ? lista.slice(U.pag * LP.n, U.pag * LP.n + LP.n) : [];"),
  ("  // Panel de lista: botones de cada fila y paginas\n  U.botones = [];",
   "  // Panel de lista: pestanas (el clic cambia la lista ya, antes de dibujar), botones de cada fila y paginas\n"
   "  U.pestL = catsL.map(function (c, i) { const w = (LP.w + 4) / catsL.length, f = filas.find(function (x) { return x.cat === c; }); return { x: LP.x + i * w, y: LP.y0, w: w - 4, h: 28, cat: c, nombre: f.catNombre || c, ok: !f.catBloq }; });\n"
   "  const tL = pulsa && !U.drag ? U.pestL.find(function (k) { return dentro(k, k.w, k.h); }) : null;\n"
   "  if (tL && tL.cat !== U.menu.cat) { U.menu.cat = tL.cat; U.pag = 0; lista = enCat(); visibles = lista.slice(0, LP.n); U.sucio = true; }\n"
   "  U.botones = [];"),
  ("U.botones.push({ x: LP.x + LP.w - 110, y: LP.y - 40,", "U.botones.push({ x: LP.x + LP.w - 110, y: LP.y0 - 40,"),
  ("    if ((U.pag + 1) * LP.n < filas.length) U.botones.push({ x: LP.x + LP.w - 54, y: LP.y - 40,", "    if ((U.pag + 1) * LP.n < lista.length) U.botones.push({ x: LP.x + LP.w - 54, y: LP.y0 - 40,"),
  ("  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat ? \"70;120;190\" : k.ok ? \"50;50;60\" : \"36;36;40\", 255, \"90;90;100\"); });",
   "  U.pest.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.cat ? \"70;120;190\" : k.ok ? \"50;50;60\" : \"36;36;40\", 255, \"90;90;100\"); });\n"
   "  U.pestL.forEach(function (k) { rect(k.x, k.y, k.w, k.h, k.cat === U.menu.cat ? \"70;120;190\" : k.ok ? \"50;50;60\" : \"36;36;40\", 255, \"90;90;100\"); });"),
  ("      texto(U.otroTitulo || \"\", LP.x, LP.y - 34, 16);\n      if (!filas.length) {",
   "      texto(U.otroTitulo || \"\", LP.x, LP.y0 - 34, 16);\n"
   "      U.pestL.forEach(function (k) { const t = texto(k.nombre, 0, 0, 13); t.setPosition(k.x + (k.w - t.getWidth()) / 2, k.y + (k.h - t.getHeight()) / 2); });\n"
   "      if (!lista.length) {"))
# ---- Base_Hub: una sola mesa, en el almacen
L = escena(p, "Base_Hub")
idv = lambda i: next((v.get("value") for v in i.get("initialVariables", []) if v["name"] == "Id"), None)
fab = [i for i in L["instances"] if i["name"] == "MesaTrabajo" and idv(i) == "Fabricador"]; assert len(fab) == 1
L["instances"].remove(fab[0])
tal = next(i for i in L["instances"] if i["name"] == "MesaTrabajo" and idv(i) == "Taller"); tal["x"], tal["y"] = 17 * 32, 13 * 32
guardar_validado(p, ruta)
