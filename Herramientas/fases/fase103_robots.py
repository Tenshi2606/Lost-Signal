"""Fase 103: enemigos equipados como el jugador (ADR-040).
- lsArmas (fase103_lsarmas.js): sostener y disparar un arma, comun a jugador y enemigos. Sustituye al bucle de proyectiles por eventos, al retroceso y al volteo del arma.
- lsRobot v8: modulosDe / armaduraDe / absorber / vestir / barra valen para cualquier equipo, no solo el del jugador. El HUD y Sis_Jugador_Mapa los usan.
- Enemigos.<X>.Equipo + Arma (fase103_armados.js, fase103_absorbe.js), Basico.TipoAtaque "arma", Basico.MiraDerecha, Basico.Animaciones; el cuerpo guarda lo que llevaba puesto, su color y su escala.
- Tres robots de prueba con el dibujo del jugador tenido: RobotGuardia, RobotAsalto, RobotEscopeta.
Uso: python3 -I Herramientas/fases/fase103_robots.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, json, copy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
EXT = {x["name"]: x for x in p["externalEvents"]}; DG = gvar(p, "DatosGame"); OBJ = {o["name"]: o for o in p["objects"]}
def lee(n): return open(os.path.join(AQUI, n), encoding="utf-8").read().rstrip("\n").split("\n")
def todos(es):  # (lista que lo contiene, evento)
    for e in list(es):
        yield es, e
        yield from todos(e.get("events", []))
def ev(ext, pred, n=1):
    r = [(l, e) for l, e in todos(EXT[ext]["events"]) if pred(e)]; assert len(r) == n, (ext, len(r)); return r if n > 1 else r[0]
def grupo(ext, nombre): return ev(ext, lambda e: e.get("name") == nombre)[1]
def js(ext, marca): return ev(ext, lambda e: (e.get("inlineCode") or [""])[0].startswith(marca))
def cambia(ext, marca, *pares):  # texto por texto dentro de un bloque JS
    e = js(ext, marca)[1]; c = "\n".join(e["inlineCode"])
    for a, b in pares: assert c.count(a) == 1, (marca, c.count(a), a[:80]); c = c.replace(a, b)
    e["inlineCode"] = c.split("\n")
def I(tipo, *par, no=False):
    t = {"value": tipo}
    if no: t["inverted"] = True
    return {"type": t, "parameters": list(par)}
def S(conds, acts, subs=None, foreach=None):
    e = {"type": "BuiltinCommonInstructions::" + ("ForEach" if foreach else "Standard"), "conditions": conds, "actions": acts}
    if foreach: e = {"type": e["type"], "object": foreach, "conditions": conds, "actions": acts}
    if subs: e["events"] = subs
    return e
def nota(t):
    c = copy.deepcopy(next(e for _, e in todos(EXT["Sis_Enemigos"]["events"]) if e["type"].endswith("Comment"))); c["comment"] = t; return c
MOLDE = js("Sis_Enemigos", "// Efectos de enemigos")[1]
def bloque(lineas): e = copy.deepcopy(MOLDE); e["inlineCode"] = lineas; e["parameterObjects"] = ""; return e
def texto(e): return json.dumps(e, ensure_ascii=False)
def quita_accion(ext, pred, n):
    k = 0
    for _, e in todos(EXT[ext]["events"]):
        if "actions" in e: a = [x for x in e["actions"] if not pred(x)]; k += len(e["actions"]) - len(a); e["actions"] = a
    assert k == n, (ext, k)

# ---------- 1. El arma del jugador pasa por lsArmas ----------
quita_accion("Sis_Armas", lambda a: a["type"]["value"].endswith("SetName") and a["parameters"][0] == "Arma", 3)
g = grupo("Sis_Armas", "Arma sigue jugador")
g["events"] = [nota("Arma en la mano: game.lsArmas (la usan tambien los enemigos con arma). Coloca, apunta, voltea, balancea en reposo y aplica el retroceso; tambien la pausa de impacto."), bloque(lee("fase103_lsarmas.js"))]
d = grupo("Sis_Armas", "Disparo Armas")["events"]
for e in [e for e in d if any(k in texto(e) for k in ("Crear proyectiles (loop)", "Finalizar disparo", "Reescalar Balas"))]: d.remove(e)
loop = next(e for e in d if '"CreateByName"' in texto(e)); i = d.index(loop); d.remove(loop)
for e in [e for e in d if "IndiceProyectil" in texto(e.get("conditions", [])) or "BuiltinCommonInstructions::Or" in texto(e)]: d.remove(e)
d[i:i] = [nota("Disparo pedido (Auto o Semiauto): lo hace lsArmas.disparoJugador con los datos del arma actual (Expedicion.ArmaActual.Stats)."),
          S([I("NumberVariable", "Mapa.Combate.Proyectil.DisparoActivo", "=", "1")], [I("SetNumberVariable", "Mapa.Combate.Proyectil.DisparoActivo", "=", "0")],
            [bloque(["// Disparo del jugador (Sis_Armas, fase 103)", "const W = runtimeScene.getGame().lsArmas; if (W) W.disparoJugador(runtimeScene);"])])]
quita_accion("Sis_Armas", lambda a: "IndiceProyectil" in texto(a), 2)
l, sens = ev("Sis_Armas", lambda e: e.get("name") == "Sensacion de disparo por arma")
sens["name"] = "Sis_Armas_Temblor"; sens["events"] = [nota("Temblor de camara pedido por un disparo, una explosion o la muerte de un enemigo (Player.Armas.Temblor, segundos).")] + [e for e in sens["events"] if e["type"].endswith("Standard")]
assert len(sens["events"]) == 2
quita_accion("Sis_Jugador", lambda a: a["type"]["value"].endswith("FlipY") and a["parameters"][0] == "Arma", 2)
grupo("Sis_Jugador", "Flipear Jugador y Arma")["name"] = "Voltear jugador"
quita_accion("Sis_Jugador_Mapa", lambda a: "AddObjectOpacityTween3" in a["type"]["value"] and a["parameters"][0] == "Arma", 1)
cambia("Sis_Expedicion", js("Sis_Expedicion", "//")[1]["inlineCode"][0] if False else next((e["inlineCode"][0] for _, e in todos(EXT["Sis_Expedicion"]["events"]) if any("lsFirmaArma" in x for x in e.get("inlineCode", [])))),
  ('  const armaObj = runtimeScene.getObjects("Arma")[0];\n  if (slots.getChild("NombreActual").getAsString() !== nombreArma) {\n    slots.getChild("NombreActual").setString(nombreArma);\n    if (armaObj && nombreArma) armaObj.setAnimationName(nombreArma);\n  }\n  if (armaObj) armaObj.hide(!nombreArma);\n',
   '  if (slots.getChild("NombreActual").getAsString() !== nombreArma) slots.getChild("NombreActual").setString(nombreArma); // el arma en pantalla la pone lsArmas.jugador\n'))
for cont in [DG, *[v for v in p["variables"] if v["name"] == "Mapa"]]:  # estado del bucle viejo
    def limpia(v):
        for c in v.get("children", []):
            if c.get("name") == "Proyectil" and child(c, "IndiceProyectil"): c["children"] = [x for x in c["children"] if x["name"] == "DisparoActivo"]
            limpia(c)
    limpia(cont)

# ---------- 2. Balas: de quien son ----------
B = OBJ["Bala"]["variables"]
B += [V("Enemigo", ""), V("Nueva", 0), V("VelocidadMax", 0), V("DistanciaMax", 0)]
gb = grupo("Sis_Enemigos", "Sis_Enemigos_BalasJugador"); gb["name"] = "Sis_Enemigos_Balas"; E = gb["events"]
gb["events"][0]["comment"] = "Todas las balas (las crea lsArmas.disparar): limites de vuelo, dano a enemigos o al jugador y choque con muros. Bala.Enemigo = \"\" si es del jugador; si no, el enemigo que disparo (no dana a otros enemigos)."
dano = next(e for e in E if e["type"].endswith("ForEach")); dano["conditions"].insert(0, I("StringObjectVariable", "Bala", "Enemigo", "=", '""'))
explota = next(copy.deepcopy(e) for e in E if e["type"].endswith("Standard") and "ExplosionPropia" in texto(e["conditions"]))
explota["conditions"] = [I("StringObjectVariable", "Bala", "ExplosionPropia", "!=", '""')]
E[1:1] = [nota("Bala recien creada: velocidad y alcance de su arma"),
  S([I("NumberObjectVariable", "Bala", "Nueva", "=", "1")], [], foreach="Bala"),
  nota("Bala de un enemigo contra el jugador: el dano entra en bruto, como cualquier golpe (Sis_Jugador_Mapa aplica armadura y estados)"),
  S([I("StringObjectVariable", "Bala", "Enemigo", "!=", '""'), I("CollisionNP", "Bala", "Player", "", "", ""), I("Health::Health::Health", "Player", "Health", ">", "0", "")],
    [I("SetNumberObjectVariable", "Player", "Dano.Pendiente", "+", "Bala.Variable(DanoPropio)"), I("SetStringObjectVariable", "Player", "Dano.Fuente", "=", "Bala.VariableString(Enemigo)")], [explota, S([], [I("Delete", "Bala", "")])], foreach="Bala")]
lim = [a for a in loop["actions"] if a["type"]["value"].split("::")[-1] in ("SetMaxSpeed", "SetMaxDistanceFromStart")]; assert len(lim) == 2
for a in lim: a["parameters"] = ["Bala.Variable(%s)" % ("VelocidadMax" if "SetMaxSpeed" in a["type"]["value"] else "DistanciaMax") if "Expedicion" in x else x for x in a["parameters"]]
E[2]["actions"] = lim + [I("SetNumberObjectVariable", "Bala", "Nueva", "=", "0")]
sano = next(e for e in grupo("Sis_Enemigos", "Sis_Enemigos_AtaqueMelee")["events"] if "Health::Health" in texto(e)); E[4]["conditions"][1:] = [copy.deepcopy(c) for c in sano["conditions"] if c["type"]["value"].startswith("Health::")]
cc = copy.deepcopy(next(c for c in sano["conditions"] if c["type"]["value"] == "CollisionNP")); cc["parameters"] = ["Bala" if x == "HitboxEnemys" else x for x in cc["parameters"]]; E[4]["conditions"].insert(1, cc)

# ---------- 3. lsRobot: el equipo de cualquiera ----------
cambia("Sis_Jugador", "// Integridad del robot",
  ("game.lsRobot.version !== 7", "game.lsRobot.version !== 8"), ("    version: 7,", "    version: 8,"),
  ("    modulos: function (raiz) {\n      const eq = raiz.getChild(\"Equipo\").toJSObject() || {}, H = L.huecos(), R = game.lsRobot;",
   "    modulos: function (raiz) { return game.lsRobot.modulosDe(raiz.getChild(\"Equipo\").toJSObject() || {}); },\n    // Lo mismo para cualquier equipo suelto {<Hueco>: instancia} (fase 103: enemigos equipados)\n    modulosDe: function (eq) {\n      const H = L.huecos(), R = game.lsRobot;"),
  ("""      const eq = raiz.getChild("Equipo"), H = L.huecos(), k = Object.keys(H).find(function (s) {
        if (H[s].Acepta !== "pieza" || !eq.hasChild(s)) return false;
        const e = eq.getChild(s).toJSObject(), d = e && e.ItemId ? L.def(e.ItemId) : null;
        return !!d && d.DurabilidadMax > 0;
      });
      if (!k) return null;
      const v = eq.getChild(k), e = v.toJSObject(), d = L.def(e.ItemId);
      const dur = e.Estado && typeof e.Estado.Durabilidad === "number" ? e.Estado.Durabilidad : d.DurabilidadMax;
      return { v: v, def: d, dur: dur, max: d.DurabilidadMax };
    },""",
   """      const eq = raiz.getChild("Equipo"), A = game.lsRobot.armaduraDe(eq.toJSObject() || {});
      if (A) A.v = eq.getChild(A.hueco);
      return A;
    },
    // Lo mismo para un equipo suelto: { hueco, def, dur, max } o null
    armaduraDe: function (eq) {
      const H = L.huecos();
      for (const k of Object.keys(H)) {
        const e = H[k].Acepta === "pieza" ? eq[k] : null, d = e && e.ItemId ? L.def(e.ItemId) : null;
        if (d && d.DurabilidadMax > 0) return { hueco: k, def: d, dur: e.Estado && typeof e.Estado.Durabilidad === "number" ? e.Estado.Durabilidad : d.DurabilidadMax, max: d.DurabilidadMax };
      }
      return null;
    },
    // Un golpe contra piezas (modulosDe) y chaleco (armaduraDe o null): { llega (dano que pasa), desgaste (durabilidad que pierde el chaleco: solo lo que absorbe el, fase 62) }
    absorber: function (m, A, dano) {
      const pa = A ? A.def.Proteccion * Math.max(0, A.dur) / A.max : 0, prot = Math.min(game.lsRobot.cfg().ProteccionMax, m.prot + pa);
      return { llega: dano * (1 - prot), desgaste: A && A.dur > 0 ? dano * Math.min(pa, prot) * A.def.Desgaste : 0 };
    },
    // Equipo suelto desde datos {<Hueco>: ItemId}: instancias nuevas, como las del jugador
    vestir: function (def, arma) {
      const eq = {}, q = Object.assign({}, def, arma ? { Arma1: arma } : {});
      Object.keys(q).forEach(function (k) {
        const i = q[k] ? L.nueva(q[k], 1) : null; if (!i) return;
        if (!L.encaja(L.def(q[k]), k)) { console.warn("[Equipo] " + q[k] + " no va en el hueco " + k); return; }
        eq[k] = i;
      });
      return eq;
    },
    // Barra de integridad (HUD del jugador y enemigos equipados). r = { Actual, Maxima, Base, Armadura 0-1 }, c = Config.HUDVida (o BarraEnemigo encima), a = opacidad 0-1
    barra: function (dib, x, y, r, c, a, destello) {
      const caja = function (x0, y0, w, h, color, op) { if (w <= 0) return; dib.setFillColor(color); dib.setFillOpacity(op * a); dib.drawRectangle(x0, y0, x0 + w, y0 + h); };
      const b = c.Borde, base = Math.max(1, r.Base), fMax = Math.min(1, r.Maxima / base);
      dib.setOutlineSize(0);
      caja(x - b, y - b, c.Ancho + 2 * b, c.Alto + 2 * b, c.Fondo, 220);
      caja(x + c.Ancho * fMax, y, c.Ancho * (1 - fMax), c.Alto, c.Perdida, 230);
      const col = (c.Colores.find(function (k) { return r.Actual / Math.max(1, r.Maxima) >= k.Min; }) || c.Colores[c.Colores.length - 1]).Color;
      caja(x, y, c.Ancho * Math.max(0, r.Actual / base), c.Alto, destello ? "255;255;255" : col, 240);
      if (r.Armadura > 0) caja(x, y + c.Alto + b + 1, c.Ancho * r.Armadura, c.AltoArmadura, c.Armadura, 230);
    },"""))
cambia("Sis_Jugador_Mapa", "// Supervivencia en expedicion",
  ("    const pa = arm ? arm.def.Proteccion * Math.max(0, arm.dur) / arm.max : 0, prot = Math.min(S.ProteccionMax, R.modulos(E).prot + pa);\n    const llega = dano * (1 - prot);\n    if (arm && arm.dur > 0) arm.v.getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(Math.max(0, arm.dur - dano * Math.min(pa, prot) * arm.def.Desgaste)); // solo lo que absorbe el chaleco (fase 62)\n",
   "    const ab = R.absorber(R.modulos(E), arm, dano), llega = ab.llega;\n    if (arm && arm.dur > 0) arm.v.getChild(\"Estado\").getChild(\"Durabilidad\").setNumber(Math.max(0, arm.dur - ab.desgaste));\n"))
cambia("Sis_UI_HUD", "// Barra de integridad en el HUD",
  ("""  const caja = function (x0, y0, w, h, color, op) { if (w <= 0) return; D.setFillColor(color); D.setFillOpacity(op * a); D.drawRectangle(x0, y0, x0 + w, y0 + h); };
  D.setOutlineSize(0);
  caja(x - 2, y - 2, c.Ancho + 4, c.Alto + 4, c.Fondo, 220);
  const fMax = Math.min(1, r.Maxima / base), f = Math.max(0, r.Actual / base);
  caja(x + c.Ancho * fMax, y, c.Ancho * (1 - fMax), c.Alto, c.Perdida, 230);
  const col = (c.Colores.find(function (k) { return r.Actual / Math.max(1, r.Maxima) >= k.Min; }) || c.Colores[c.Colores.length - 1]).Color;
  caja(x, y, c.Ancho * f, c.Alto, H.flash > t ? "255;255;255" : col, 240);
  const A = R.armadura(raiz);
  if (A) caja(x, y + c.Alto + 3, c.Ancho * A.dur / A.max, 3, c.Armadura, 230);
""", """  const A = R.armadura(raiz);
  R.barra(D, x, y, { Actual: r.Actual, Maxima: r.Maxima, Base: base, Armadura: A ? A.dur / A.max : 0 }, c, a, H.flash > t);
"""))

# ---------- 4. Enemigos equipados ----------
cambia("Sis_Enemigos", "// Sis_Enemigos: libreria",
  ("game.lsEnemigos.version === 9", "game.lsEnemigos.version === 10"), ("    version: 9,", "    version: 10,"),
  ("TipoAtaque melee|distancia, TablaLoot, Color y Escala opcionales)", "TipoAtaque melee|distancia|arma, TablaLoot; opcionales: Color, Escala, MiraDerecha 1 (el dibujo mira a la derecha), Animaciones (entrada de DatosGame.Animaciones))"),
  ("      const S = v.get(\"Stats\"), Es", "      // Equipo (fase 103): los mismos objetos que el jugador; dan integridad, proteccion y velocidad. Lo usan los bloques de enemigos equipados y su cuerpo\n      const R = game.lsRobot, viste = datos.getChild(nombre).hasChild(\"Equipo\") && R;\n      e.lsEquipo = viste ? R.vestir(datos.getChild(nombre).getChild(\"Equipo\").toJSObject(), v.get(\"Arma\").getAsString()) : null;\n      if (viste) { const m = R.modulosDe(e.lsEquipo), A = R.armaduraDe(e.lsEquipo); b.Vida += m.bonus; b.VelocidadBase *= m.vel * (A && A.def.Velocidad > 0 ? A.def.Velocidad : 1); }\n      const S = v.get(\"Stats\"), Es"),
  ("e.lsIA = null; e.lsCdDisparo = 0; // el motor recicla instancias borradas: fuera la memoria del enemigo anterior", "e.lsIA = e.lsArmado = null; e.lsCdDisparo = 0; e.lsMuerto = false; e.lsAnimActual = e.lsAnimVida = e.lsHerido = undefined; // el motor recicla instancias borradas: fuera la memoria del enemigo anterior"))
cambia("Sis_Enemigos", "// IA de enemigos",
  ("game.lsIA.version !== 2", "game.lsIA.version !== 3"), ("      version: 2,", "      version: 3,"),
  ("Basico.TipoAtaque: melee | distancia.", "Basico.TipoAtaque: melee | distancia | arma."),
  ("(puede atacar ya: lo usan el golpe y ataque_distancia)", "(puede atacar ya: lo usan el golpe, ataque_distancia y los enemigos con arma)"),
  ("c.e.flipX(Math.cos(m * RAD) > 0);", "c.e.flipX(Math.cos(m * RAD) > 0 !== (c.def.Basico.MiraDerecha === 1));"))
cambia("Sis_Jugador", "// Animaciones (Sis_Jugador_Control",
  ("game.lsAnim.version !== 2", "game.lsAnim.version !== 3"), ("      version: 2,", "      version: 3,"),
  ("Enemigos sin entrada propia usan Animaciones.Enemigo.", "Enemigos sin entrada propia usan la de Enemigos.<X>.Basico.Animaciones o Animaciones.Enemigo."),
  ("const A = D().getChild(\"Animaciones\"), n = A.hasChild(objeto) ? objeto : (D().getChild(\"Enemigos\").hasChild(objeto) && A.hasChild(\"Enemigo\") ? \"Enemigo\" : \"\");",
   "const A = D().getChild(\"Animaciones\"), EN = D().getChild(\"Enemigos\"), b = EN.hasChild(objeto) ? EN.getChild(objeto).getChild(\"Basico\") : null, c = b && b.hasChild(\"Animaciones\") ? b.getChild(\"Animaciones\").getAsString() : \"\";\n        const n = A.hasChild(objeto) ? objeto : c && A.hasChild(c) ? c : b && A.hasChild(\"Enemigo\") ? \"Enemigo\" : \"\";"))
cambia("Sis_Enemigos", "// Cuerpos: cada enemigo",
  ("        TablaLoot: b.TablaLoot, Nombre: restos + \" \" + (b.Nombre || nombre) };", "        TablaLoot: b.TablaLoot, Nombre: restos + \" \" + (b.Nombre || nombre), Color: b.Color || \"\", Escala: Math.abs(o.getScale()) };\n      const suelta = defs.getChild(nombre).hasChild(\"Arma\") ? defs.getChild(nombre).getChild(\"Arma\").getChild(\"Soltar\").getAsNumber() : 0;\n      if (o.lsEquipo && suelta > 0) c.Lleva = Object.keys(o.lsEquipo).map(function (k) { return o.lsEquipo[k]; }).filter(function () { return Math.random() < suelta; }); // lo que llevaba puesto, con su desgaste y su cargador"))
lm = next(e["inlineCode"][0] for _, e in todos(EXT["Sis_Expedicion"]["events"]) if any("crearCuerpo: function" in x for x in e.get("inlineCode", [])))
cambia("Sis_Expedicion", lm, ("game.lsMapa.version !== 4", "game.lsMapa.version !== 5"), ("      version: 4,", "      version: 5,"),
  ("{ Id, Anim, X, Y, Flip, TablaLoot, Nombre }", "{ Id, Anim, X, Y, Flip, TablaLoot, Nombre, Color, Escala, Lleva [objetos puestos] }"),
  ("        o.flipX(c.Flip === 1);", "        if (c.Escala > 0) o.setScale(c.Escala); if (c.Color) o.setColor(c.Color);\n        o.flipX(c.Flip === 1);"))
ct = next(e["inlineCode"][0] for _, e in todos(EXT["Sis_Contenedores"]["events"]) if any("L.tirar(b.def.TablaLoot)" in x for x in e.get("inlineCode", [])))
cambia("Sis_Contenedores", ct, ("      L.tirar(b.def.TablaLoot).forEach(function (e) { L.meter(lista, e, b.def); });",
  "      const cu = b.tipo === \"Cuerpo\" && enExp ? (game.lsMapa.estado().getChild(\"Cuerpos\").toJSObject() || []).find(function (c) { return c.Id === b.id; }) : null; // lo que llevaba puesto (fase 103)\n      ((cu && cu.Lleva) || []).concat(L.tirar(b.def.TablaLoot)).forEach(function (e) { L.meter(lista, e, b.def); });"))
D1 = grupo("Sis_Enemigos", "Sis_Enemigos_DanoRecibido")["events"]; D1.insert(next(i for i, e in enumerate(D1) if e is MOLDE) + 1, bloque(lee("fase103_absorbe.js")))
raiz = EXT["Sis_Enemigos"]["events"]; k = next(i for i, e in enumerate(raiz) if e.get("name") == "Sis_Enemigos_AtaqueDistancia")
ga = copy.deepcopy(raiz[k]); ga["name"] = "Sis_Enemigos_AtaqueArma"; ga["events"] = [nota("Enemigos equipados (Enemigos.<X>.Equipo y Arma): arma en la mano, disparo, recarga y barra. Mismas piezas que el jugador: lsArmas, lsRobot, lsInv."), bloque(lee("fase103_armados.js"))]; raiz.insert(k + 1, ga)

# ---------- 5. Datos y objetos ----------
C = child(DG, "Config")
for k, v in (("RetrocesoVuelve", 0.08), ("FlotaPx", 2), ("FlotaRitmo", 2.5), ("ColorEnemigo", "255;150;120")): setchild(child(C, "FeedbackArma"), k, v)
for k, v in (("Borde", 2), ("AltoArmadura", 3)): setchild(child(C, "HUDVida"), k, v)
setchild(C, "BarraEnemigo", {"Ancho": 30, "Alto": 3, "Borde": 1, "AltoArmadura": 1, "Sube": 8, "Letra": 7, "ColorTexto": "235;235;235", "ErrorDisparo": 12, "OirDisparo": 900})
AN = child(DG, "Animaciones"); setchild(AN, "Robot", {"Estados": {"Idle": {"Anim": "idle", "Alt": ""}, "Caminar": {"Anim": "walk", "Alt": "Idle"}, "Atacar": {"Anim": "", "Alt": "Idle"}, "Aparecer": {"Anim": "", "Alt": "Idle"}, "Herido": {"Anim": "", "Alt": "", "Duracion": 0.25}, "Muerte": {"Anim": "death", "Alt": "Idle"}}})
gr = next(g for g in p["objectsGroups"] if g["name"] == "Enemys")["objects"]
for x in gr: OBJ[x["name"]]["variables"].append(V("Arma", ""))
EN = child(DG, "Enemigos"); base = to_py(child(EN, "SkornTirador")); del base["Disparo"]
ROBOTS = {
 "RobotGuardia": {"Basico": {"Nombre": "Robot guardia", "Vida": 35, "VelocidadBase": 60, "Dano": 0.45, "RangoAtaque": 230, "RangoMinimo": 90, "RangoOptimo": 160, "CadenciaAtaque": 1.3, "Color": "150;210;255"},
   "Deteccion": {"Vision": 300, "Reaccion": 0.4}, "Equipo": {"Arma1": "Arma_Pistola", "Torso": "ChalecoLigero"}, "Arma": {"Rafaga": 1, "Punteria": 5, "Velocidad": 0.45, "Giro": 8, "Soltar": 1}},
 "RobotAsalto": {"Basico": {"Nombre": "Robot de asalto", "Vida": 45, "VelocidadBase": 70, "Dano": 0.4, "RangoAtaque": 290, "RangoMinimo": 120, "RangoOptimo": 200, "CadenciaAtaque": 1.6, "Color": "255;190;110", "TablaLoot": "Enemigo_Fuerte"},
   "Deteccion": {"Vision": 330, "Perder": 500, "Reaccion": 0.3, "Avisa": 220}, "Equipo": {"Arma1": "Arma_Rifle", "Cabeza": "BlindajePantalla", "Torso": "ChalecoEstandar"}, "Arma": {"Rafaga": 3, "Punteria": 6, "Velocidad": 0.5, "Giro": 9, "Soltar": 1}},
 "RobotEscopeta": {"Basico": {"Nombre": "Robot de choque", "Vida": 60, "VelocidadBase": 75, "Dano": 0.35, "RangoAtaque": 140, "RangoMinimo": 40, "RangoOptimo": 90, "CadenciaAtaque": 1.4, "Color": "255;130;130", "TablaLoot": "Enemigo_Fuerte"},
   "Deteccion": {"Vision": 260, "Reaccion": 0.35}, "Equipo": {"Arma1": "Arma_Escopeta", "Torso": "ChalecoPesado", "Brazos": "BrazosReforzados"}, "Arma": {"Rafaga": 1, "Punteria": 4, "Velocidad": 0.45, "Giro": 7, "Soltar": 1}}}
jug = {a["name"]: a for a in OBJ["Player"]["animations"]}; carpeta = carpeta_de(p["objectsFolderStructure"], "Skorn")["children"]
for n, d in ROBOTS.items():
    o = copy.deepcopy(OBJ["Skorn"]); o["name"] = n; o["animations"] = [copy.deepcopy(jug[a]) for a in ("idle", "walk", "run", "death")]; nuevos_uuid(o); p["objects"].append(o); gr.append({"name": n}); carpeta.append({"objectName": n})
    c = copy.deepcopy(jug["death"]); c["name"] = n; c["directions"][0]["sprites"] = c["directions"][0]["sprites"][-1:]; OBJ["Cuerpo"]["animations"].append(c)
    x = mezclar(base, d); x["Basico"].update({"TipoAtaque": "arma", "TipoMovimiento": "rango", "MiraDerecha": 1, "Animaciones": "Robot"}); x["Dano"]["DanoMin"] = 4
    x["Efectos"] = {"Particula": ""}; setchild(EN, n, x)
guardar(p, ruta)
print("fase 103: lsArmas, enemigos equipados y 3 robots de prueba")
