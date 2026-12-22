"""Fase 111 (ADR-045): variables de los enemigos en estructuras por nombre (antes: 6 sueltas y Stats con de todo).
  Colocacion {Arma, Id, Mirada, Ruta} = lo unico que se edita en cada instancia del mapa.
  Stats {VidaActual, VidaMaxima, VelocidadActual} · Ataque {Tipo, Fase, Cadencia, Preparacion, Duracion, Dano, Rango, HitboxCreada}
  Dano {Pendiente, Tipo, Ultimo, Mostrar, Color} · Identificacion {IDPropio, IdMapa, Jefe} · Estado · IA
  Fuera (nadie las leia): Stats.RangoMinimo, Stats.RangoOptimo, Movimiento.TipoMovimiento.
Uso: python3 -I Herramientas/fases/fase111_variables_enemigos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, re
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
enemigos = {o["name"] for o in next(g for g in p["objectsGroups"] if g["name"] == "Enemys")["objects"]}
MUEVE = {"Stats.CadenciaAtaque": "Ataque.Cadencia", "Stats.TiempoPreparacion": "Ataque.Preparacion", "Stats.DuracionHitbox": "Ataque.Duracion", "Stats.DanoActual": "Ataque.Dano",
         "Stats.RangoAtaque": "Ataque.Rango", "Ataque.TipoAtaque": "Ataque.Tipo", "Estado.EstadoAtaque": "Ataque.Fase", "Estado.HitboxCreada": "Ataque.HitboxCreada",
         "Stats.UltimoDano": "Dano.Ultimo", "Stats.MostrarDano": "Dano.Mostrar", "Stats.ColorDano": "Dano.Color"}

# ---------- Variables del objeto (las mismas en los 7) e instancias ----------
COLOCACION = {"Arma": "", "Id": "", "Mirada": 0, "Ruta": ""}
for o in p["objects"]:
    if o["name"] not in enemigos: continue
    a = to_py({"type": "structure", "children": o["variables"]}); E = a["Estado"]
    o["variables"] = [V(k, v) for k, v in {
        "Colocacion": COLOCACION, "Identificacion": {"IDPropio": 0, "IdMapa": "", "Jefe": ""}, "Stats": {"VelocidadActual": 0, "VidaActual": 0, "VidaMaxima": 0},
        "Ataque": {"Cadencia": 0, "Dano": 0, "Duracion": 0, "Fase": 0, "HitboxCreada": 0, "Preparacion": 0, "Rango": 0, "Tipo": ""},
        "Dano": {"Color": "", "Mostrar": 0, "Pendiente": 0, "Tipo": "", "Ultimo": 0},
        "Estado": {k: v for k, v in E.items() if k not in ("EstadoAtaque", "HitboxCreada")}, "IA": a["IA"]}.items()]
for l in p["layouts"]:
    for i in l["instances"]:
        if i["name"] not in enemigos: continue
        v = {x["name"]: x["value"] for x in i["initialVariables"]}; assert set(v) <= {"MiradaInicial", "Id", "Ruta", "Arma"}, v
        # Una estructura retocada en la instancia sustituye entera a la del objeto: van siempre los cuatro campos.
        i["initialVariables"] = [V("Colocacion", {**COLOCACION, **{{"MiradaInicial": "Mirada"}.get(k, k): x for k, x in v.items()}})]

# ---------- Eventos ----------
def mueve(s):
    for a, b in MUEVE.items(): s = re.sub(r"(?<!Hitbox)(Enemys\.Variable(?:String)?\()" + re.escape(a) + r"\)", r"\g<1>" + b + ")", s)
    return s
def eventos(es):
    for e in es:
        if "comment" in e: e["comment"] = e["comment"].replace("Estado.EstadoAtaque", "Ataque.Fase")
        for lista in [e.get(k, []) for k in ("conditions", "whileConditions", "actions")]: instrucciones(lista)
        eventos(e.get("events", []))
def instrucciones(l):
    for i in l:
        q = i["parameters"]
        for n, s in enumerate(q): q[n] = MUEVE[s] if n and q[0] == "Enemys" and s in MUEVE else mueve(s)
        instrucciones(i.get("subInstructions", []))
for x in p["externalEvents"] + p["layouts"]: eventos(x["events"])

# ---------- JavaScript ----------
cambia_js(p, "// Animaciones (Sis_Jugador", ('n("EstadoAtaque") >= 1', 'v.get("Ataque").getChild("Fase").getAsNumber() >= 1'))
cambia_js(p, "// Jefes (Sis_Expedicion)", ('v = o.getVariables(), S = v.get("Stats");', 'v = o.getVariables(), S = v.get("Stats"), dano = v.get("Ataque").getChild("Dano");'),
 ('v.get("Id").setString(id); v.get("Jefe").setString(jid);', 'v.get("Identificacion").getChild("Jefe").setString(jid);'),
 ('S.getChild("DanoActual").setNumber(S.getChild("DanoActual").getAsNumber() * J.Dano);', "dano.setNumber(dano.getAsNumber() * J.Dano);"),
 ('const S = j.o.getVariables().get("Stats"), fases', 'const S = j.o.getVariables().get("Stats"), At = j.o.getVariables().get("Ataque"), fases'),
 ('S.getChild("DanoActual").setNumber(S.getChild("DanoActual").getAsNumber() * f.Dano)', 'At.getChild("Dano").setNumber(At.getChild("Dano").getAsNumber() * f.Dano)'),
 ('S.getChild("CadenciaAtaque").setNumber(S.getChild("CadenciaAtaque").getAsNumber() * f.Cadencia)', 'At.getChild("Cadencia").setNumber(At.getChild("Cadencia").getAsNumber() * f.Cadencia)'))
cambia_js(p, "// Estado de cada mapa", ("variable de instancia Id o <Objeto>_<x>_<y>", "variable de instancia Colocacion.Id o <Objeto>_<x>_<y>"),
 ('idDe: function (o) { const id = o.getVariables().get("Id")', 'idDe: function (o) { const id = o.getVariables().get("Colocacion").getChild("Id")'),
 ('o.getVariables().get("IdMapa").setString(id)', 'o.getVariables().get("Identificacion").getChild("IdMapa").setString(id)'))
cambia_js(p, "// Efectos de enemigos", ('v.get("Jefe")', 'v.get("Identificacion").getChild("Jefe")'))
cambia_js(p, "// Cuerpos: cada enemigo", ('o.getVariables().get("Jefe")', 'o.getVariables().get("Identificacion").getChild("Jefe")'), ("(variable Jefe = Id", "(Identificacion.Jefe = Id"))
cambia_js(p, "// IA de enemigos", ("Variable de instancia Ruta =", "Variable de instancia Colocacion.Ruta ="), ('ia = v.get("IA"), S = v.get("Stats"), J = K.D.Jefes[v.get("Jefe")', 'ia = v.get("IA"), S = v.get("Stats"), At = v.get("Ataque"), J = K.D.Jefes[v.get("Identificacion").getChild("Jefe")'),
 ('K.D.rutas[v.get("Ruta")', 'K.D.rutas[v.get("Colocacion").getChild("Ruta")'), ('S.getChild("RangoAtaque")', 'At.getChild("Rango")'), ('Es.getChild("EstadoAtaque")', 'At.getChild("Fase")'))
cambia_js(p, "// Enemigos equipados", ('S.getChild("DanoActual")', 'v.get("Ataque").getChild("Dano")'), ('S.getChild("CadenciaAtaque")', 'v.get("Ataque").getChild("Cadencia")'))
cambia_js(p, "// Diagnostico del mapa", ('get("IdMapa")', 'get("Identificacion").getChild("IdMapa")'))
cambia_js(p, "// Sis_Enemigos: libreria", ('v.get("Arma").getAsString()', 'Co.getChild("Arma").getAsString()'), ("dist = K.Distancia, v = e.getVariables();", 'dist = K.Distancia, v = e.getVariables(), Co = v.get("Colocacion");'),
 ('Id = v.get("Identificacion"), M = v.get("Movimiento");', 'Id = v.get("Identificacion"), At = v.get("Ataque"), Da = v.get("Dano");'),
 ('S.getChild("VelocidadActual").setNumber(vel); S.getChild("DanoActual").setNumber(K.Dano);', 'S.getChild("VelocidadActual").setNumber(vel);'),
 ("""      S.getChild("RangoAtaque").setNumber(dist.Ataque); S.getChild("RangoMinimo").setNumber(dist.Minima); S.getChild("RangoOptimo").setNumber(dist.Preferida);
      S.getChild("CadenciaAtaque").setNumber(K.Cadencia); S.getChild("TiempoPreparacion").setNumber(golpe.Preparacion || 0);
      S.getChild("DuracionHitbox").setNumber(golpe.Duracion || 0); S.getChild("UltimoDano").setNumber(0); S.getChild("MostrarDano").setNumber(0);
      ["Inicializado", "Encombate", "EstadoAtaque", "HitboxCreada", "Muriendo"]""", """      const ataque = { Dano: K.Dano, Rango: dist.Ataque, Cadencia: K.Cadencia, Preparacion: golpe.Preparacion || 0, Duracion: golpe.Duracion || 0, Fase: 0, HitboxCreada: 0 };
      Object.keys(ataque).forEach(function (k) { At.getChild(k).setNumber(ataque[k]); }); At.getChild("Tipo").setString(K.Tipo);
      ["Ultimo", "Mostrar"].forEach(function (k) { Da.getChild(k).setNumber(0); });
      ["Inicializado", "Encombate", "Muriendo"]"""),
 ("""      M.getChild("TipoMovimiento").setString(def.IA.Movimiento);
      v.get("Ataque").getChild("TipoAtaque").setString(K.Tipo);
""", ""), ("MiradaInicial (variable de instancia, grados:", "Colocacion.Mirada (variable de instancia, grados:"), ('v.get("MiradaInicial")', 'Co.getChild("Mirada")'))
viejo = re.compile(r"MiradaInicial|EstadoAtaque\b(?!\\?\")|DanoActual|CadenciaAtaque|TipoAtaque|Stats\.(?:Mostrar|Ultimo|Color)Dano|TipoMovimiento|RangoOptimo")
resto = [m for x in p["externalEvents"] + p["layouts"] for m in viejo.findall(json.dumps(x, ensure_ascii=False))]
assert not resto, resto
guardar(p, ruta); print("Fase 111: enemigos con Colocacion / Identificacion / Stats / Ataque / Dano / Estado / IA")
