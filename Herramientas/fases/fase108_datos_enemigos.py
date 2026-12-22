"""Fase 108 (ADR-041, Docs/22 §2): los datos de cada enemigo por categorias (Config, Stats, Equipo, Combate, IA, Loot) en vez de Basico; Arma2; botin por enemigo; sin nombres encima.
Convierte TODOS los enemigos del proyecto (tambien los que hayas anadido) y a la vez todos los que leen esos datos. No toca nada guardado en la partida.
Uso: python3 -I Herramientas/fases/fase108_datos_enemigos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame")
HUECOS = ("Arma1", "Arma2", "Cabeza", "Torso", "Brazos", "Piernas")
def convierte(v):
    b = v["Basico"]; arma = b["TipoAtaque"] == "arma"; a = v.get("Arma", {})
    n = {"Config": {"Nombre": b["Nombre"], "Etiqueta": 1, "Animaciones": b.get("Animaciones", ""), "Color": b.get("Color", ""), "Escala": b.get("Escala", 1), "MiraDerecha": b.get("MiraDerecha", 0)},
         "Stats": {"Vida": b["Vida"], "Velocidad": b["VelocidadBase"]},
         "Combate": {"Tipo": b["TipoAtaque"], "Dano": b["Dano"], "Cadencia": b["CadenciaAtaque"], "Distancia": {"Ataque": b["RangoAtaque"], "Minima": b["RangoMinimo"], "Preferida": b["RangoOptimo"]}, "Efectos": v["Dano"]},
         "IA": {"Movimiento": b["TipoMovimiento"], "Perfil": v.get("Perfil", ""), "Deteccion": v["Deteccion"], "Patrulla": v["Patrulla"]},
         "Loot": {"Tabla": b["TablaLoot"], "Objetos": []}}
    if arma: n["Combate"]["Arma"] = {"Rafaga": a["Rafaga"], "Cadencia": 1, "Recarga": 1, "Dispersion": a["Punteria"], "VelocidadBala": a["Velocidad"], "Giro": a["Giro"]}
    else: n["Combate"]["Golpe"] = {"Preparacion": b["TiempoPreparacion"], "Duracion": b["DuracionHitbox"]}
    if v.get("Equipo"):
        n["Equipo"] = {**{h: "" for h in HUECOS}, **v["Equipo"]}
        n["Loot"].update({"Arma": 0.2, "Piezas": 0.25, "Municion": {"Chance": 0.8, "Min": 5, "Max": 12}})
    if v.get("Efectos"): n["Efectos"] = v["Efectos"] # pasa a VFX en la fase 109
    return n
EN = child(DG, "Enemigos"); nuevos = {c["name"]: convierte(to_py(c)) for c in EN["children"]}
# Robots: nombre generico y sin etiqueta en el juego, botin propio
ROBOTS = {"RobotGuardia": {"Loot": {"Tabla": "Robot_Comun", "Municion": {"Min": 6, "Max": 14}}},
          "RobotAsalto": {"Equipo": {"Arma2": "Arma_Pistola"}, "Loot": {"Tabla": "Robot_Fuerte", "Arma": 0.15, "Municion": {"Min": 10, "Max": 24}}},
          "RobotEscopeta": {"Loot": {"Tabla": "Robot_Fuerte", "Arma": 0.15, "Piezas": 0.2, "Municion": {"Min": 3, "Max": 8}, "Objetos": [{"ItemId": "Granada", "Chance": 0.1, "Min": 1, "Max": 1}]}}}
for k, x in ROBOTS.items(): nuevos[k] = mezclar(nuevos[k], {"Config": {"Nombre": "Robot", "Etiqueta": 0}, **x})
setchild(DG, "Enemigos", nuevos)
E_ = lambda i, w, a=1, b=1: {"ItemId": i, "Peso": w, "Min": a, "Max": b}
TL = child(DG, "TablasLoot")
setchild(TL, "Robot_Comun", {"Tiradas": 1, "Entradas": [E_("", 40, 0, 0), E_("Chatarra", 30, 1, 3), E_("Componentes", 20, 1, 2), E_("Bateria", 5), E_("PlacaBlindaje", 5)]})
setchild(TL, "Robot_Fuerte", {"Tiradas": 1, "Entradas": [E_("", 25, 0, 0), E_("Chatarra", 20, 2, 4), E_("Componentes", 30, 1, 3), E_("Bateria", 10), E_("PlacaBlindaje", 8), E_("DiscoDatos", 4), E_("ActuadoresPrecision", 3)]})
B = child(child(DG, "Config"), "BarraEnemigo"); B["children"] = [c for c in B["children"] if c["name"] not in ("ColorTexto", "Letra", "ErrorDisparo")]
setchild(child(child(DG, "Config"), "IA"), "ErrorDisparo", 12)
S = child(DG, "Sonidos"); REC = {r["name"] for r in p["resources"]["resources"]}
def rec(t): return next(r for r in REC if r.endswith(t))
setchild(S, "Recarga", {"Recurso": rec("_Reload.aac"), "Volumen": 0.7, "TonoMin": 0.9, "TonoMax": 1.05})
setchild(S, "RecargaFin", {"Recurso": rec("_MetalV2_Run_03.wav"), "Volumen": 0.7, "TonoMin": 0.95, "TonoMax": 1.1})
setchild(S, "CambioArma", {"Recurso": rec("545701_Run_03.wav"), "Volumen": 0.6, "TonoMin": 0.9, "TonoMax": 1.1})

# ---------- Lectores ----------
LIB = "// Sis_Enemigos: libreria"
cambia_js(p, LIB, ("game.lsEnemigos.version === 10", "game.lsEnemigos.version === 11"), ("    version: 10,", "    version: 11,"),
 ("""// en DatosGame.Enemigos.<Objeto>.Basico (Vida, VelocidadBase, Dano, Rangos, TipoMovimiento, TipoAtaque melee|distancia|arma, TablaLoot; opcionales: Color, Escala, MiraDerecha 1 (el dibujo mira a la derecha), Animaciones (entrada de DatosGame.Animaciones))
// y .Deteccion (cono de vision, oido, distancia para perderte; la usa lsIA).""", """// en DatosGame.Enemigos.<Objeto>, por categorias (Docs/22 §2): Config (nombre, aspecto), Stats (vida, velocidad), Equipo (huecos del jugador), Combate, IA, Loot y VFX."""),
 ("""      const b = datos.getChild(nombre).getChild("Basico").toJSObject();
      const v = e.getVariables();""", """      const def = datos.getChild(nombre).toJSObject(), C = def.Config, K = def.Combate, golpe = K.Golpe || {}, dist = K.Distancia, v = e.getVariables();
      let vida = def.Stats.Vida, vel = def.Stats.Velocidad;"""),
 ("""const R = game.lsRobot, viste = datos.getChild(nombre).hasChild("Equipo") && R;
      e.lsEquipo = viste ? R.vestir(datos.getChild(nombre).getChild("Equipo").toJSObject(), v""", """const R = game.lsRobot, viste = def.Equipo && R;
      e.lsEquipo = viste ? R.vestir(def.Equipo, v"""),
 ("b.Vida += m.bonus; b.VelocidadBase *= m.vel", "vida += m.bonus; vel *= m.vel"),
 ('setNumber(b.Vida)', 'setNumber(vida)', 3), ('S.getChild("VelocidadActual").setNumber(b.VelocidadBase); S.getChild("DanoActual").setNumber(b.Dano)', 'S.getChild("VelocidadActual").setNumber(vel); S.getChild("DanoActual").setNumber(K.Dano)'),
 ("setNumber(b.RangoAtaque)", "setNumber(dist.Ataque)"), ("setNumber(b.RangoMinimo)", "setNumber(dist.Minima)"), ("setNumber(b.RangoOptimo)", "setNumber(dist.Preferida)"),
 ("setNumber(b.CadenciaAtaque)", "setNumber(K.Cadencia)"), ("setNumber(b.TiempoPreparacion)", "setNumber(golpe.Preparacion || 0)"), ("setNumber(b.DuracionHitbox)", "setNumber(golpe.Duracion || 0)"),
 ("setString(b.TipoMovimiento)", "setString(def.IA.Movimiento)"), ("setString(b.TipoAtaque)", "setString(K.Tipo)"),
 ("if (b.Color) e.setColor(b.Color); // variante del mismo dibujo (p. ej. SkornTirador)", "if (C.Color) e.setColor(C.Color); // variante del mismo dibujo"), ("if (b.Escala) e.setScale(b.Escala)", "if (C.Escala) e.setScale(C.Escala)"), ("pf.setMaxSpeed(b.VelocidadBase)", "pf.setMaxSpeed(vel)"),
 ("e.lsIA = e.lsArmado = null; e.lsCdDisparo = 0;", "e.lsIA = e.lsArmado = null;"),
 ("    // Objetos enemigo = claves", """    // Lo que deja al morir ademas de su Tabla: Loot {Arma y Piezas 0-1 (cada cosa puesta, con su desgaste; el arma sale descargada), Municion {Chance, Min, Max} (del calibre de cada arma que lleva), Objetos [{ItemId, Chance, Min, Max}]}
    botin: function (e, nombre) {
      const L = game.lsInv, DGm = game.getVariables().get("DatosGame"), l = DGm.getChild("Enemigos").getChild(nombre).getChild("Loot").toJSObject() || {}, eq = e.lsEquipo || {}, out = [];
      const pon = function (id, r) { const a = r.Min || 1, i = Math.random() < r.Chance ? L.nueva(id, a + Math.floor(Math.random() * (Math.max(a, r.Max || a) - a + 1))) : null; if (i) out.push(i); };
      Object.keys(eq).forEach(function (h) {
        const i = eq[h], arma = L.armaId(i);
        if (Math.random() < ((arma ? l.Arma : l.Piezas) || 0)) { if (arma) i.Estado.Cargador = 0; out.push(i); }
        if (!arma || !l.Municion) return;
        const cal = DGm.getChild("Armas").getChild(arma).getChild("Calibre").getAsString(), m = Object.keys(DGm.getChild("Items").getAllChildren()).find(function (k) { const d = L.def(k); return d.Tipo === "municion" && d.Calibre === cal; });
        if (m) pon(m, l.Municion);
      });
      (l.Objetos || []).forEach(function (o) { pon(o.ItemId, o); });
      return out;
    },
    // Objetos enemigo = claves"""))
cambia_js(p, "// Cuerpos: cada enemigo", ("// DatosGame.Enemigos.<Obj>.Basico.TablaLoot. Dura", "// su Loot (DatosGame.Enemigos.<Obj>.Loot: Tabla + lsEnemigos.botin). Dura"),
 ("""      const b = (jid && J.hasChild(jid) ? J.getChild(jid) : defs.getChild(nombre).getChild("Basico")).toJSObject();""", """      const def = defs.getChild(nombre).toJSObject(), b = jid && J.hasChild(jid) ? J.getChild(jid).toJSObject() : { TablaLoot: def.Loot.Tabla, Nombre: def.Config.Etiqueta === 0 ? "" : def.Config.Nombre || nombre, Color: def.Config.Color };"""),
 ('Nombre: restos + " " + (b.Nombre || nombre)', 'Nombre: b.Nombre ? restos + " " + b.Nombre : restos'),
 ("""      const suelta = defs.getChild(nombre).hasChild("Arma") ? defs.getChild(nombre).getChild("Arma").getChild("Soltar").getAsNumber() : 0;
      if (o.lsEquipo && suelta > 0) c.Lleva = Object.keys(o.lsEquipo).map(function (k) { return o.lsEquipo[k]; }).filter(function () { return Math.random() < suelta; }); // lo que llevaba puesto, con su desgaste y su cargador""",
  """      const EL = game.lsEnemigos; if (EL) c.Lleva = EL.botin(o, nombre); // armas, piezas, municion y objetos de su Loot"""))
cambia_js(p, "// IA de enemigos (Sis_Enemigos", ("game.lsIA.version !== 3", "game.lsIA.version !== 4"), ("      version: 3,", "      version: 4,"),
 ("//   Basico.TipoMovimiento: melee (se acerca) | rango (guarda distancia RangoMinimo-RangoOptimo) | fijo (torreta: no anda). Basico.TipoAtaque: melee | distancia | arma.",
  "//   IA.Movimiento: melee (se acerca) | rango (guarda distancia: Combate.Distancia) | fijo (torreta: no anda). Combate.Tipo: melee | arma. Todo lo que sigue esta en Enemigos.<X>.IA:"),
 ("entrada de PERFILES que cambia", "Perfil: entrada de PERFILES que cambia"), ("Perfil (opcional, en Enemigos.<X> o Jefes.<Id>)", "(opcional, en Enemigos.<X>.IA o Jefes.<Id>)"),
 ("(puede atacar ya: lo usan el golpe, ataque_distancia y los enemigos con arma)", "(puede atacar ya: lo usan el golpe y los enemigos con arma)"),
 ("|| def.Perfil || \"comun\"", "|| def.IA.Perfil || \"comun\""), ('def.Basico.TipoMovimiento === "fijo"', 'def.IA.Movimiento === "fijo"'),
 ("c.def.Deteccion", "c.def.IA.Deteccion", 3), ("c.def.Patrulla", "c.def.IA.Patrulla", 3), ("c.def.Basico.MiraDerecha", "c.def.Config.MiraDerecha"),
 ("const S = c.def.Basico, a0", "const S = c.def.Combate.Distancia, a0"), ('S.TipoMovimiento === "rango"', 'c.def.IA.Movimiento === "rango"'), ("S.RangoMinimo", "S.Minima"), ("S.RangoOptimo", "S.Preferida", 3),
 ("(lo usa la escena Prueba_IA)", "(lo usa val/laboratorio.js)"))
cambia_js(p, "// Animaciones (Sis_Jugador_Control", ("game.lsAnim.version !== 3", "game.lsAnim.version !== 4"), ("      version: 3,", "      version: 4,"), ("Enemigos.<X>.Basico.Animaciones", "Enemigos.<X>.Config.Animaciones"), ('getChild("Basico")', 'getChild("Config")'))
cambia_js(p, "// Supervivencia en expedicion", ('EN.getChild(f).hasChild("Dano") ? EN.getChild(f).getChild("Dano").toJSObject()', 'EN.getChild(f).getChild("Combate").hasChild("Efectos") ? EN.getChild(f).getChild("Combate").getChild("Efectos").toJSObject()'))
cambia_js(p, "// Spawn por zona", ('getChild("Basico").getChild("TipoMovimiento")', 'getChild("IA").getChild("Movimiento")'))
cambia_js(p, "// Centro de expediciones", ("lista(f.Enemigos, function (k, n) { return (((EN[k] || {}).Basico || {}).Nombre || k) + \" x\" + n; })",
  "lista(Object.keys(f.Enemigos || {}).reduce(function (s, k) { const q = ((EN[k] || {}).Config || {}).Nombre || k; s[q] = (s[q] || 0) + f.Enemigos[k]; return s; }, {}), function (k, n) { return k + \" x\" + n; })"))
bloque_js(p, "// Enemigos equipados (Sis_Enemigos")["inlineCode"] = open(os.path.join(AQUI, "fase108_armados.js"), encoding="utf-8").read().rstrip("\n").split("\n")
cambia_js(p, next(e["inlineCode"][0] for e in grupo(p, "Sis_Expedicion", "Jefes")["events"] if "inlineCode" in e), ("su Basico", "los Stats y el Combate de su enemigo"))
def comentarios(es):
    for e in es:
        if "comment" in e: e["comment"] = e["comment"].replace("Basico.TipoAtaque = melee", "Combate.Tipo = melee").replace("(Enemigos.<X>.Equipo y Arma): arma en la mano, disparo, recarga y barra", "(Enemigos.<X>.Equipo y Combate.Arma): arma en la mano, disparo, recarga y barra")
        comentarios(e.get("events", []))
for x in p["externalEvents"]: comentarios(x["events"])
s = json.dumps([x["events"] for x in p["externalEvents"]], ensure_ascii=False)
for viejo in ('"Basico"', ".Basico", "su Basico"): assert viejo not in s.replace("\\", ""), viejo
guardar(p, ruta); print("fase 108 lista:", len(nuevos), "enemigos")
