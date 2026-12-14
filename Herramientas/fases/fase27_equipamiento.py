"""Fase 27 (bloque 2): modelo de equipo. Brazos + 3 complementos + mochila con posicion en datos, modificadores genericos
(lsRobot v2), statsArma con mods (lsInv v9), carga segura de la mochila. Uso: python3 fase27_equipamiento.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *

ruta = sys.argv[1]
p = cargar(ruta)
DG = gvar(p, "DatosGame")

# ---------- JS embebido ----------
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, viejo, nuevo, veces=1):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    assert t.count(viejo) == veces, (marca, viejo[:60], t.count(viejo))
    cand[0]["inlineCode"] = t.replace(viejo, nuevo).split("\n")

# ---------- Datos ----------
J = child(DG, "Jugador")
partes = child(J, "Partes"); equipo = child(J, "Equipo")
if not child(partes, "Brazos"):
    partes["children"].append(V("Brazos", {"Nombre": "BRAZOS", "Corto": "Brazos"}))
def hueco(nombre, acepta, parte, col, fila, etiqueta):
    d = {"Acepta": acepta, "Alto": 2, "Ancho": 2, "Parte": parte, "Pos": {"Col": col, "Fila": fila}, "Etiqueta": etiqueta}
    equipo["children"] = [c for c in equipo["children"] if c["name"] != nombre] + [V(nombre, d)]
for k, (acepta, parte, col, fila, et) in {
    "Cabeza": ("pieza", "Cabeza", 1, 0, "TV"), "Brazos": ("pieza", "Brazos", 0, 1, "Brazos"), "Torso": ("pieza", "Torso", 1, 1, "Torso"),
    "Piernas": ("pieza", "Piernas", 1, 2, "Piernas"), "Mochila": ("mochila", "", 2, 1, "Mochila"), "Armadura": ("armadura", "", 2, 0, "Armadura"),
    "Acc1": ("complemento", "", 0, 3, "Compl. 1"), "Acc2": ("complemento", "", 1, 3, "Compl. 2"), "Acc3": ("complemento", "", 2, 3, "Compl. 3")}.items():
    hueco(k, acepta, parte, col, fila, et)

items = child(DG, "Items")
def item(id, d):
    base = {"Alto": 2, "Ancho": 2, "Apilable": 0, "ArmaId": "", "Calibre": "", "Icono": "", "MaxPila": 1, "Peso": 0}
    items["children"] = [c for c in items["children"] if c["name"] != id] + [V(id, {**base, **d})]
item("BrazosReforzados", {"Nombre": "Brazos reforzados", "Corto": "Brazos+", "Tipo": "pieza", "Parte": "Brazos", "Rareza": 1, "Valor": 45,
     "Descripcion": "Pieza interna de brazos: +15 de integridad y 5% menos dano.", "Mod": {"Integridad": 15, "Proteccion": 0.05}})
item("ActuadoresPrecision", {"Nombre": "Actuadores de precision", "Corto": "Actuad.", "Tipo": "pieza", "Parte": "Brazos", "Rareza": 2, "Valor": 90,
     "Descripcion": "Pieza interna de brazos: menos dispersion y recarga mas rapida en todas las armas.", "Mod": {"Arma": {"Mult": {"Spread": 0.7, "TiempoRecarga": 0.9}}}})
item("FiltroSellante", {"Nombre": "Filtro sellante", "Corto": "Filtro", "Tipo": "complemento", "Ancho": 1, "Alto": 1, "Rareza": 1, "Valor": 40,
     "Descripcion": "Complemento: resiste fugas (50% leves, 25% graves).", "Mod": {"Resist": {"SangradoLeve": 0.5, "SangradoGrave": 0.25}}})
item("NucleoLigero", {"Nombre": "Nucleo ligero", "Corto": "Nucleo", "Tipo": "complemento", "Ancho": 1, "Alto": 1, "Rareza": 2, "Valor": 75,
     "Descripcion": "Complemento: +5% de velocidad.", "Mod": {"Velocidad": 1.05}})
item("DisipadorImpacto", {"Nombre": "Disipador de impacto", "Corto": "Disip.", "Tipo": "complemento", "Ancho": 1, "Alto": 2, "Rareza": 2, "Valor": 85,
     "Descripcion": "Complemento: +10 de integridad y 5% menos dano.", "Mod": {"Integridad": 10, "Proteccion": 0.05}})

cfgI = child(child(child(DG, "Config"), "Inventario"), "ColorTipo")
if not child(cfgI, "complemento"): cfgI["children"].append(V("complemento", "120;96;70"))

mec = child(child(DG, "Vendedores"), "Mecanico")
setchild(mec, "Alto", 8)  # caben las piezas nuevas
compra = child(mec, "Compra")
if "complemento" not in [c["value"] for c in compra["children"]]: compra["children"].append(V(None, "complemento"))
vende = child(mec, "Vende")
for it, pr, co in [("BrazosReforzados", 50, {"Chatarra": 4, "Componentes": 1}), ("ActuadoresPrecision", 110, {"Componentes": 5}),
                   ("FiltroSellante", 45, {"Componentes": 2}), ("NucleoLigero", 90, {"Componentes": 4}), ("DisipadorImpacto", 100, {"Chatarra": 4, "Componentes": 4})]:
    if it not in [to_py(c)["ItemId"] for c in vende["children"]]:
        vende["children"].append(V(None, {"ItemId": it, "Cantidad": 1, "Precio": pr, "Coste": co}))

TJ = child(child(DG, "Textos"), "Jugador")
if not child(TJ, "Mod"):
    TJ["children"].append(V("Mod", {"Integridad": "Integridad", "Proteccion": "Proteccion", "Velocidad": "Velocidad", "Resiste": "Resiste", "Arma": "Arma", "Equipado": "Equipado", "Igual": "igual"}))
if not child(TJ, "Excedente"):
    TJ["children"].append(V("Excedente", "Hay objetos que no caben: quedan en el excedente del perfil"))

perfil = gvar(p, "Perfil")
if not child(perfil, "Excedente"): perfil["children"].append(V("Excedente", []))

# ---------- lsInv v8 -> v9 ----------
OBJ = "if (game.lsInv && game.lsInv.version === 8) return;"
parchea(OBJ, OBJ, "if (game.lsInv && game.lsInv.version === 9) return;")
parchea("if (game.lsInv && game.lsInv.version === 9) return;", "    version: 8,", "    version: 9,")
parchea("if (game.lsInv && game.lsInv.version === 9) return;",
 "    statsArma: function (inst) {",
 "    // mods (opcional, de lsRobot.modulos().arma): { Mult: {Stat: x}, Suma: {Stat: +} } de las piezas del robot (brazos), encima de los accesorios.\n    statsArma: function (inst, mods) {")
parchea("if (game.lsInv && game.lsInv.version === 9) return;",
 "      s.Spread = Math.max(0, s.Spread || 0);",
 "      if (mods) {\n        Object.keys(mods.Mult || {}).forEach(function (k) { if (typeof s[k] === \"number\") s[k] *= mods.Mult[k]; });\n        Object.keys(mods.Suma || {}).forEach(function (k) { if (typeof s[k] === \"number\") s[k] += mods.Suma[k]; });\n      }\n      s.Spread = Math.max(0, s.Spread || 0);")
parchea("if (game.lsInv && game.lsInv.version === 9) return;", "ExpedicionEnCurso: \"\", Estadisticas:", "ExpedicionEnCurso: \"\", Excedente: [], Estadisticas:")

# ---------- lsRobot v2 (salud.js) ----------
SJ = "// Integridad del robot (Santuario y mapas"
parchea(SJ, "game.lsRobot.v !== 1", "game.lsRobot.v !== 2")
parchea(SJ, "    v: 1,", "    v: 2,")
t = "\n".join([b for b in TODOS if SJ in "\n".join(b["inlineCode"])][0]["inlineCode"])
i0 = t.index("    // Piezas internas equipadas"); i1 = t.index("    // Integridad maxima con un dano")
nuevo = '''    // Modificadores de un objeto de equipo (Tipo "pieza" o "complemento"): DatosGame.Items.<Id>.Mod =
    //   { Integridad (+), Proteccion (+, 0-1), Velocidad (x), Resist { Estado: 0-1 }, Arma { Mult { Stat: x }, Suma { Stat: + } } }.
    // Las piezas viejas (BonusMaxima, Armadura) siguen valiendo. Reservados sin efecto: Peso, Requisitos, Efectos.
    mod: function (d) {
      const m = (d && d.Mod) || {}, vieja = d && d.Tipo === "pieza";
      return { Integridad: (m.Integridad || 0) + (vieja ? d.BonusMaxima || 0 : 0), Proteccion: (m.Proteccion || 0) + (vieja ? d.Armadura || 0 : 0),
        Velocidad: m.Velocidad > 0 ? m.Velocidad : 1, Resist: m.Resist || {}, Arma: m.Arma || {} };
    },
    // Suma de todo lo equipado en huecos "pieza" y "complemento": { bonus, prot, vel, resist { Estado: 0-0.9 }, arma { Mult, Suma } }
    modulos: function (raiz) {
      const eq = raiz.getChild("Equipo").toJSObject() || {}, H = L.huecos(), R = game.lsRobot;
      const r = { bonus: 0, prot: 0, vel: 1, resist: {}, arma: { Mult: {}, Suma: {} } };
      Object.keys(H).forEach(function (k) {
        if (H[k].Acepta !== "pieza" && H[k].Acepta !== "complemento") return;
        const d = eq[k] && eq[k].ItemId ? L.def(eq[k].ItemId) : null;
        if (!d || d.Tipo !== H[k].Acepta) return;
        const m = R.mod(d);
        r.bonus += m.Integridad; r.prot += m.Proteccion; r.vel *= m.Velocidad;
        Object.keys(m.Resist).forEach(function (id) { r.resist[id] = 1 - (1 - (r.resist[id] || 0)) * (1 - m.Resist[id]); });
        Object.keys(m.Arma.Mult || {}).forEach(function (s) { r.arma.Mult[s] = (r.arma.Mult[s] || 1) * m.Arma.Mult[s]; });
        Object.keys(m.Arma.Suma || {}).forEach(function (s) { r.arma.Suma[s] = (r.arma.Suma[s] || 0) + m.Arma.Suma[s]; });
      });
      r.vel = Math.min(1.5, Math.max(0.5, r.vel));
      Object.keys(r.resist).forEach(function (id) { r.resist[id] = Math.min(0.9, r.resist[id]); });
      return r;
    },
    // Lineas de texto con lo que da un objeto (para la ficha del inventario)
    resumen: function (d) {
      if (!d || (d.Tipo !== "pieza" && d.Tipo !== "complemento")) return [];
      const T = g.get("DatosGame").getChild("Textos").getChild("Jugador").getChild("Mod").toJSObject(), EST = g.get("DatosGame").getChild("Estados").toJSObject();
      const m = game.lsRobot.mod(d), l = [], n = function (x) { return Math.round(x * 100) / 100; };
      if (m.Integridad) l.push(T.Integridad + " " + (m.Integridad > 0 ? "+" : "") + m.Integridad);
      if (m.Proteccion) l.push(T.Proteccion + " " + (m.Proteccion > 0 ? "+" : "") + Math.round(m.Proteccion * 100) + "%");
      if (m.Velocidad !== 1) l.push(T.Velocidad + " x" + n(m.Velocidad));
      Object.keys(m.Resist).forEach(function (id) { l.push(T.Resiste + " " + (EST[id] ? EST[id].Nombre : id) + " " + Math.round(m.Resist[id] * 100) + "%"); });
      Object.keys(m.Arma.Mult || {}).forEach(function (s) { l.push(T.Arma + " " + s + " x" + n(m.Arma.Mult[s])); });
      Object.keys(m.Arma.Suma || {}).forEach(function (s) { l.push(T.Arma + " " + s + " " + (m.Arma.Suma[s] > 0 ? "+" : "") + n(m.Arma.Suma[s])); });
      return l;
    },
    // Compara una instancia 'e' con lo que hay equipado en el primer hueco compatible (otro objeto): "Equipado: X (Integridad +5 ...)" o ""
    comparar: function (e, raiz) {
      const d = e && L.def(e.ItemId);
      if (!d || (d.Tipo !== "pieza" && d.Tipo !== "complemento")) return "";
      const eq = raiz.getChild("Equipo").toJSObject() || {}, H = L.huecos(), R = game.lsRobot;
      const k = Object.keys(H).find(function (s) { return L.encaja(d, s) && eq[s] && eq[s].ItemId && eq[s].uid !== e.uid; });
      if (!k) return "";
      const o = L.def(eq[k].ItemId), a = R.mod(d), b = R.mod(o), T = g.get("DatosGame").getChild("Textos").getChild("Jugador").getChild("Mod").toJSObject(), l = [];
      const sg = function (x) { return (x > 0 ? "+" : "") + x; };
      if (a.Integridad !== b.Integridad) l.push(T.Integridad + " " + sg(a.Integridad - b.Integridad));
      if (Math.abs(a.Proteccion - b.Proteccion) > 1e-9) l.push(T.Proteccion + " " + sg(Math.round((a.Proteccion - b.Proteccion) * 100)) + "%");
      if (a.Velocidad !== b.Velocidad) l.push(T.Velocidad + " " + sg(Math.round((a.Velocidad / b.Velocidad - 1) * 100)) + "%");
      return T.Equipado + ": " + o.Nombre + " (" + (l.length ? l.join("  ") : T.Igual) + ")";
    },
'''
t = t[:i0] + nuevo + t[i1:]
[b for b in TODOS if SJ in "\n".join(b["inlineCode"])][0]["inlineCode"] = t.split("\n")
# velocidad (complementos / piezas)
parchea(SJ, "const mult = (A && A.def.Velocidad > 0 ? A.def.Velocidad : 1) *", "const mult = (A && A.def.Velocidad > 0 ? A.def.Velocidad : 1) * R.modulos(raiz).vel *")

# ---------- resistencia a estados (supervivencia.js) ----------
SUP = "// Supervivencia en expedicion"
parchea(SUP, "(cg.Estados || []).forEach(function (s) { if (Math.random() < s.Chance) aplicar(s.Id); });",
        "const rs = R.modulos(E).resist; (cg.Estados || []).forEach(function (s) { if (Math.random() < s.Chance * (1 - (rs[s.Id] || 0))) aplicar(s.Id); });")

# ---------- stats de arma con las piezas del robot (expedicion.js) ----------
EXP = "// Sis_Expedicion (escena de mapa, cada fotograma)"
parchea(EXP, 'const firmaArma = uidActual + "|" + (inst ? JSON.stringify(inst.getChild("Estado").getChild("Piezas").toJSObject()) : "");',
        'const modsArma = game.lsRobot ? game.lsRobot.modulos(E).arma : null;\n  const firmaArma = uidActual + "|" + (inst ? JSON.stringify(inst.getChild("Estado").getChild("Piezas").toJSObject()) : "") + "|" + JSON.stringify(modsArma);')
parchea(EXP, "const st = L.statsArma(inst ? inst.toJSObject() : null);", "const st = L.statsArma(inst ? inst.toJSObject() : null, modsArma);")

# ---------- carga: lo que no cabe no se pierde ----------
CAR = "// Aplica Partida.Carga"
parchea(CAR, "    sinSitio.forEach(function (e) { L.meter(destVar, e, tipo); });\n  };",
 "    const sobra = [];\n    sinSitio.forEach(function (e) { const r = L.meter(destVar, e, tipo); if (r > 0) sobra.push(Object.assign({}, e, { Cantidad: r })); });\n    return sobra;\n  };")
parchea(CAR, '      cargarCuadricula(perfil.getChild("Alijo"), c.Alijo, "Alijo", version >= 3);',
        '      let sobra = cargarCuadricula(perfil.getChild("Alijo"), c.Alijo, "Alijo", version >= 3);')
parchea(CAR, '      if (version >= 3) cargarCuadricula(perfil.getChild("Mochila"), c.Mochila, "Mochila", true);',
 '''      if (version >= 3) sobra = sobra.concat(cargarCuadricula(perfil.getChild("Mochila"), c.Mochila, "Mochila", true));
      // Politica de seguridad: nada se borra. Lo que no cabe en la mochila (p. ej. mochila mas pequena) pasa al alijo; si el alijo tampoco puede, queda en Perfil.Excedente (se guarda y se reintenta al cargar).
      const previo = (Array.isArray(c.Excedente) ? c.Excedente : []).map(renombra).filter(valida).map(limpia);
      const resto = [];
      sobra.concat(previo).forEach(function (e) { const r = L.meter(perfil.getChild("Alijo"), e, "Alijo"); if (r > 0) resto.push(Object.assign({}, e, { Cantidad: r })); });
      perfil.getChild("Excedente").fromJSObject(resto);
      if (resto.length) L.aviso(runtimeScene, g.get("DatosGame").getChild("Textos").getChild("Jugador").getChild("Excedente").getAsString(), 6);''')

# ---------- Inventario: posicion de huecos por datos, ficha con modificadores y comparacion ----------
INV = "// Sis_Inventario (interfaz)"
parchea(INV, '    else if (h.Acepta === "mochila") paneles.push(',
 '    else if (h.Pos) paneles.push({ slot: true, hueco: k, x: xPartes + h.Pos.Col * (2 * C + 14), y: fila(h.Pos.Fila), w: h.Ancho, h: h.Alto, v: v, titulo: "", etiqueta: h.Etiqueta || (J.Partes[h.Parte] || {}).Corto || k });\n    else if (h.Acepta === "mochila") paneles.push(')
parchea(INV, "const robot = RO ? { x: xPartes + 2 * C + 12, y: fila(0) + 30, w: 5 * C, h: C,", "const robot = RO ? { x: xPartes, y: fila(4) + 20, w: 3 * (2 * C + 14) - 14, h: C,")
parchea(INV, 'texto(TJ.getChild("Estado").getAsString(), xPartes, fila(0) - 28, 16);', 'texto(TJ.getChild("Estado").getAsString(), xPartes, b.y - 44, 16);')
parchea(INV, "const st = L.armaId(e) ? L.statsArma(e) : null;", "const st = L.armaId(e) ? L.statsArma(e, RO ? RO.modulos(raiz).arma : null) : null;\n    const modTxt = RO ? RO.resumen(def).join(\"  \") : \"\", cmpTxt = RO ? RO.comparar(e, raiz) : \"\";")
parchea(INV, '(def.Descripcion || "") + stTxt + "\\n" +', '(def.Descripcion || "") + (modTxt ? "\\n" + modTxt : "") + (cmpTxt ? "\\n" + cmpTxt : "") + stTxt + "\\n" +')

guardar(p, ruta)
print("fase 27 (bloque 2) aplicada")
