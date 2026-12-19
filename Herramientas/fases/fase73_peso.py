"""Fase 73 (bloque B de la consolidacion, ADR-037/Docs/17): peso y carga. El peso solo PENALIZA (la cuadricula sigue siendo el limite duro) y nunca inmoviliza.
- Datos: Config.Peso {PorTipo{Tipo: kg}, Curva[{Carga (fraccion de CargaMax), Mult}]} (por debajo del primer punto = x1; entre puntos interpola; pasado el ultimo = su Mult, el minimo);
  Config.Jugador.Base.CargaMax (30); Items.<Id>.Peso (> 0 manda sobre PorTipo; 0 = el de su tipo); Items.<Id>.Mod.CargaMax (mochilas, piezas, complementos); Efectos.Stat de modulos (ya existente).
- lsInv v20: pesoDe(e) (x Cantidad + accesorios montados) y peso(raiz) (mochila + equipo; el alijo no pesa).
- lsStats v4: carga(raiz) = {peso, max, pct, mult}; el multiplicador se aplica UNA vez en la capa temporal: VelocidadAndar x mult, EnergiaDrenaje / mult.
- lsMovimiento v3: el coste de rodar (el de combate) / mult. lsRobot v6: Mod.CargaMax (Carga) de piezas, complementos y mochila.
- Inventario: barra y "Carga x / y kg" bajo la mochila; la ficha de un objeto muestra su peso.
Uso: python3 Herramientas/fases/fase73_peso.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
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
    assert len(cand) == 1, (marca, len(cand)); b = cand[0]; t = "\n".join(b["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:80], t.count(viejo)); t = t.replace(viejo, nuevo)
    b["inlineCode"] = t.split("\n")

# ---------- datos ----------
DG = gvar(p, "DatosGame"); CF = child(DG, "Config"); assert child(CF, "Peso") is None, "ya aplicada"
CF["children"].append(V("Peso", {
    "PorTipo": {"arma": 3, "municion": 0.02, "material": 0.15, "reparacion": 0.4, "pieza": 3, "complemento": 0.5, "accesorio": 0.3, "valor": 0.2, "llave": 0.1, "mochila": 1, "mejora": 0},
    "Curva": [{"Carga": 0.75, "Mult": 1}, {"Carga": 1, "Mult": 0.85}, {"Carga": 1.5, "Mult": 0.6}, {"Carga": 2, "Mult": 0.5}]}))
child(child(CF, "Jugador"), "Base")["children"].append(V("CargaMax", 30))
IT = child(DG, "Items")
def item(i): return child(IT, i)
def pon(i, k, v):
    n = item(i); c = child(n, k)
    if c is None: n["children"].append(V(k, v))
    else: c["value"] = v
for i, kg in (("ChalecoLigero", 3), ("ChalecoEstandar", 5), ("ChalecoPesado", 9), ("PlacaTitanio", 6), ("ChasisReforzado", 6), ("Arma_Pistola", 1)): pon(i, "Peso", kg)
def mod_carga(i, n):
    it = item(i); m = child(it, "Mod")
    if m is None: it["children"].append(V("Mod", {"CargaMax": n}))
    else: m["children"].append(V("CargaMax", n))
for i, n in (("MochilaMediana", 5), ("MochilaGrande", 10), ("ServosCarga", 10)): mod_carga(i, n)
TX = child(DG, "Textos"); TXE = child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Inventario")
TI = child(TX, "Inventario"); TI["children"] += [V("Carga", "Carga"), V("Peso", "Peso")]; TXE["children"] += [V("Carga", "Load"), V("Peso", "Weight")]
child(child(TX, "Jugador"), "Mod")["children"].append(V("Carga", "Carga max."))
TEJ = child(child(child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"), "Jugador"), "Mod")
if TEJ is not None: TEJ["children"].append(V("Carga", "Max load"))

# ---------- lsInv v20: peso ----------
parchea("if (game.lsInv && game.lsInv.version === 19) return;",
  ("version === 19) return;", "version === 20) return;"), ("    version: 19,", "    version: 20,"),
  ('    vacio: function () { return { uid: "", ItemId: "", Cantidad: 0, X: 0, Y: 0, Estado: { Cargador: 0 } }; },',
   '''    vacio: function () { return { uid: "", ItemId: "", Cantidad: 0, X: 0, Y: 0, Estado: { Cargador: 0 } }; },
    // Peso en kg (fase 73): Items.<Id>.Peso (> 0) o Config.Peso.PorTipo[Tipo]; x Cantidad; mas los accesorios montados en un arma. Sin cargador (shortcut: la municion cargada no pesa)
    pesoDe: function (e) {
      const d = e && e.ItemId ? L.def(e.ItemId) : null; if (!d) return 0;
      const T = G().get("DatosGame").getChild("Config").getChild("Peso").getChild("PorTipo");
      let w = (d.Peso > 0 ? d.Peso : (T.hasChild(d.Tipo) ? T.getChild(d.Tipo).getAsNumber() : 0)) * Math.max(1, e.Cantidad || 1);
      const P = e.Estado && e.Estado.Piezas; if (P) Object.keys(P).forEach(function (k) { if (P[k] && P[k].ItemId) w += L.pesoDe(P[k]); });
      return w;
    },
    // kg que lleva el jugador: mochila + todo lo equipado (el alijo no pesa). raiz = Perfil o Expedicion
    peso: function (raiz) {
      let w = 0; (raiz.getChild("Mochila").toJSObject() || []).forEach(function (e) { w += L.pesoDe(e); });
      const eq = raiz.getChild("Equipo").toJSObject() || {}; Object.keys(eq).forEach(function (k) { w += L.pesoDe(eq[k]); });
      return w;
    },'''))

# ---------- lsRobot v6: Mod.CargaMax ----------
parchea("    mod: function (d) {",
  ("if (!game.lsRobot || game.lsRobot.version !== 5)", "if (!game.lsRobot || game.lsRobot.version !== 6)"), ("    version: 5,", "    version: 6,"),
  ("Velocidad: m.Velocidad > 0 ? m.Velocidad : 1, Resist: m.Resist || {}, Arma: m.Arma || {} };", "Velocidad: m.Velocidad > 0 ? m.Velocidad : 1, Resist: m.Resist || {}, Arma: m.Arma || {}, Carga: m.CargaMax || 0 };"),
  ("const r = { bonus: 0, prot: 0, vel: 1, resist: {}, arma: { Mult: {}, Suma: {} } };", "const r = { bonus: 0, prot: 0, vel: 1, carga: 0, resist: {}, arma: { Mult: {}, Suma: {} } };"),
  ('if (H[k].Acepta !== "pieza" && H[k].Acepta !== "complemento") return;', 'if (H[k].Acepta !== "pieza" && H[k].Acepta !== "complemento" && H[k].Acepta !== "mochila") return;'),
  ("r.bonus += m.Integridad; r.prot += m.Proteccion; r.vel *= m.Velocidad;", "r.bonus += m.Integridad; r.prot += m.Proteccion; r.vel *= m.Velocidad; r.carga += m.Carga;"),
  ("return { Suma: {}, Mult: { VelocidadAndar:", "return { Suma: { CargaMax: game.lsRobot.modulos(raiz).carga }, Mult: { VelocidadAndar:"),
  ('if (!d || (d.Tipo !== "pieza" && d.Tipo !== "complemento")) return [];', 'if (!d || (d.Tipo !== "pieza" && d.Tipo !== "complemento" && d.Tipo !== "mochila")) return [];'),
  ("if (m.Velocidad !== 1) l.push(", 'if (m.Carga) l.push(T.Carga + " +" + m.Carga + " kg");\n      if (m.Velocidad !== 1) l.push('))

# ---------- lsStats v4: carga ----------
parchea("proveedores: [function (raiz)",
  ("if (!game.lsStats || game.lsStats.version !== 3)", "if (!game.lsStats || game.lsStats.version !== 4)"), ("    version: 3,", "    version: 4,"),
  ("    contexto: null, // { pv, enExp }", "    contexto: null, // { pv, enExp, carga }"),
  ("        if (c.enExp) { const ef =", """        if (c.carga && c.carga.mult < 1) { // peso (fase 73): una sola vez; mas pesado = mas lento y gasta mas energia
          r.Mult.VelocidadAndar = (r.Mult.VelocidadAndar === undefined ? 1 : r.Mult.VelocidadAndar) * c.carga.mult;
          r.Mult.EnergiaDrenaje = (r.Mult.EnergiaDrenaje === undefined ? 1 : r.Mult.EnergiaDrenaje) / c.carga.mult;
        }
        if (c.enExp) { const ef ="""),
  ("    // Suma y Mult de todas las capas: { Suma{}, Mult{} }", """    // Carga (fase 73): { peso, max, pct, mult }. mult sale de Config.Peso.Curva [{Carga, Mult}] (fraccion de CargaMax): x1 bajo el primer punto, interpola entre puntos y se queda en el ultimo (minimo). Nunca < 0,1: no inmoviliza.
    carga: function (raiz) {
      const w = game.lsInv ? game.lsInv.peso(raiz) : 0, max = this.valor("CargaMax", raiz), pct = max > 0 ? w / max : (w > 0 ? Infinity : 0);
      const C = g.get("DatosGame").getChild("Config").getChild("Peso").getChild("Curva").toJSObject() || [];
      let m = 1;
      for (let i = 0; i < C.length; i++) {
        if (pct >= C[i].Carga) m = C[i].Mult;
        else { if (i > 0) m = C[i - 1].Mult + (C[i].Mult - C[i - 1].Mult) * (pct - C[i - 1].Carga) / (C[i].Carga - C[i - 1].Carga); break; }
      }
      return { peso: w, max: max, pct: pct, mult: Math.max(0.1, m) };
    },
    // Suma y Mult de todas las capas: { Suma{}, Mult{} }"""),
  ("S.contexto = { pv: pv, enExp: !!runtimeScene.lsExpedicion }; const v = S.todos(raiz);", "S.contexto = { pv: pv, enExp: !!runtimeScene.lsExpedicion, carga: null }; S.contexto.carga = S.carga(raiz); const v = S.todos(raiz);"))

# ---------- lsMovimiento v3: rodar cuesta mas con peso ----------
parchea("coste: function (scene, c)",
  ("game.lsMovimiento.version !== 2", "game.lsMovimiento.version !== 3"), ("      version: 2,", "      version: 3,"),
  ("      coste: function (scene, c) { return scene.lsExpedicion && g().get(\"Expedicion\").getChild(\"Combate\").getChild(\"Activo\").getAsNumber() === 1 ? c.Coste : (c.CosteFuera || 0); },",
   "      // x 1 / mult de carga (peso, fase 73; lsStats.contexto.carga)\n      coste: function (scene, c) { const S = game.lsStats, k = S ? (S.contexto && S.contexto.carga ? 1 / S.contexto.carga.mult : 1) : 1; return k * (scene.lsExpedicion && g().get(\"Expedicion\").getChild(\"Combate\").getChild(\"Activo\").getAsNumber() === 1 ? c.Coste : (c.CosteFuera || 0)); },"))

# ---------- inventario: barra + texto bajo la mochila, peso en la ficha ----------
parchea("const mochilaP = {",
  ('      if (p.titulo) texto(p.titulo + (p.slot ? "" :',
   '''      if (p === mochilaP && game.lsStats && game.lsStats.carga) { // carga (fase 73): barra y kg bajo la mochila; verde < 75 %, ambar < 100 %, rojo desde el 100 %
      const K = game.lsStats.carga(raiz), cl = K.pct >= 1 ? "220;70;60" : K.pct >= 0.75 ? "230;180;60" : "90;190;110", by = p.y + p.h * C + 8;
      rect(p.x, by, p.w * C, 4, "34;34;40", 255, null); rect(p.x, by, p.w * C * Math.min(1, K.pct), 4, cl, 255, null);
      texto(tx("Carga") + " " + (Math.round(K.peso * 10) / 10) + " / " + Math.round(K.max) + " kg", p.x, by + 6, 13);
    }
      if (p.titulo) texto(p.titulo + (p.slot ? "" :'''),
  ('+ "\\n" + def.Ancho + "x" + def.Alto + "   " + tx("Valor") + " " + def.Valor * e.Cantidad', '+ "\\n" + def.Ancho + "x" + def.Alto + "   " + tx("Peso") + " " + (Math.round(L.pesoDe(e) * 100) / 100) + " kg   " + tx("Valor") + " " + def.Valor * e.Cantidad'))
guardar(p, ruta)
