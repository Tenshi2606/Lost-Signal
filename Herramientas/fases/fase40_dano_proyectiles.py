"""Fase 40: dano a enemigos centralizado + proyectiles por datos.
Dano: toda fuente suma a Enemys.Dano.Pendiente y pone Dano.Tipo (Normal, Critico, Fuego, Sangrado...). Un solo grupo
  (Sis_Combate_AplicarDano, al principio de Sis_Combate_Enemigos, antes de "Muerte Enemys") lo aplica: vida, numero flotante, color, flash y sangre.
  Desde JS: game.lsEnemigos.danar(enemigo, cantidad, tipo). Igual que el jugador (Player.Dano.Pendiente -> supervivencia.js).
Proyectiles: DatosGame.Proyectiles.<Id> {Objeto, Animacion, Velocidad (<= 1000), Escala, Efecto}; Armas.<X>.TipoProyectil = Id.
  lsInv.statsArma copia sus campos a Stats (ObjetoProyectil, AnimProyectil, VelocidadProyectil, EscalaProyectil): los accesorios pueden modificarlos.
Uso: python3 fase40_dano_proyectiles.py Lost_Signal_Extraction.json"""
import sys, os, copy, uuid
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
def busca(evs, nombre):
    for e in evs:
        if e.get("name") == nombre: return e
        r = busca(e.get("events", []), nombre)
        if r: return r
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def A(tipo, *ps): return {"type": {"value": tipo}, "parameters": list(ps)}
def C(tipo, *ps, inv=False): return {"type": {"value": tipo, **({"inverted": True} if inv else {})}, "parameters": list(ps)}
def es(a, tipo, var=None): return a["type"]["value"] == tipo and (var is None or (len(a["parameters"]) > 1 and a["parameters"][1] == var))
QUITAR = [("Flash::FlashEffect::Flash", None), ("Create", None), ("SetNumberObjectVariable", "Stats.VidaActual"), ("SetNumberObjectVariable", "Stats.UltimoDano"),
          ("SetNumberObjectVariable", "Stats.MostrarDano"), ("SetNumberObjectVariable", "Stats.MostrarPuntos"), ("SetStringObjectVariable", "Stats.ColorDano")]
def centraliza(ev, cantidad, tipo):
    """Quita del evento lo que ahora hace el grupo central y pone Dano.Pendiente/Tipo."""
    antes = len(ev["actions"])
    ev["actions"] = [a for a in ev["actions"] if not any(es(a, t, v) and (t != "Create" or a["parameters"][1] == "SangreImpacto") for t, v in QUITAR)]
    assert antes - len(ev["actions"]) == 7, (antes, len(ev["actions"]))
    ev["actions"][:0] = [A("SetNumberObjectVariable", "Enemys", "Dano.Pendiente", "+", cantidad), A("SetStringObjectVariable", "Enemys", "Dano.Tipo", "=", tipo)]

# ---------- 1. Variable Dano en cada enemigo (misma forma que Player.Dano) ----------
ENE = next(g for g in p["objectsGroups"] if g["name"] == "Enemys")["objects"]
for n in [o["name"] for o in ENE]:
    o = next(x for x in p["objects"] if x["name"] == n); assert not any(v["name"] == "Dano" for v in o["variables"]), n
    o["variables"].append({"name": "Dano", "type": "structure", "folded": True, "persistentUuid": str(uuid.uuid4()), "children": [
        {"name": "Pendiente", "type": "number", "value": 0, "persistentUuid": str(uuid.uuid4())},
        {"name": "Tipo", "type": "string", "value": "", "persistentUuid": str(uuid.uuid4())}]})

# ---------- 2. Fuentes: bala, explosion, sangrado ----------
se = ext("Sis_Enemigos")
bala = busca(se["events"], "Dano Armas General")["events"][1]; assert bala["type"].endswith("ForEach")
centraliza(bala, "Bala.Variable(DanoPropio)", '"Normal"')
crit = next(s for s in bala["events"] if s["type"].endswith("Standard") and any(c["parameters"][:2] == ["Bala", "EfectoPropio"] for c in s.get("conditions", [])))
assert crit["actions"][0]["parameters"][1] == "Stats.ColorDano"; crit["actions"][0]["parameters"][1] = "Dano.Tipo"
sa = ext("Sis_Armas")
zona = busca(sa["events"], "Explosivos")["events"][3]; assert zona["type"].endswith("ForEach") and zona.get("object") == "ZonaExplosion"
for ev, tipo in ((zona["events"][1], '"Fuego"'), (zona["events"][3], '"Sangrado"')): centraliza(ev, "ZonaExplosion.Variable(DanoZona)", tipo)
sang = busca(sa["events"], "Sangrado")["events"][1]["events"][1]
antes = len(sang["actions"])
sang["actions"] = [a for a in sang["actions"] if not any(es(a, t, v) for t, v in QUITAR if t != "Create")]
assert antes - len(sang["actions"]) == 6
sang["actions"][:0] = [A("SetNumberObjectVariable", "Enemys", "Dano.Pendiente", "+", "Enemys.Sangrado.SangradoDano"), A("SetStringObjectVariable", "Enemys", "Dano.Tipo", "=", '"Sangrado"')]

# ---------- 3. Grupo central (antes de la muerte) ----------
sce = busca(se["events"], "Sis_Combate_Enemigos")
grupo = {"colorB": 226, "colorG": 144, "colorR": 74, "creationTime": 0, "folded": True, "name": "Sis_Combate_AplicarDano", "source": "", "type": "BuiltinCommonInstructions::Group", "parameters": [], "events": [
    {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0},
     "comment": "Dano a enemigos centralizado: toda fuente suma a Enemys.Dano.Pendiente y pone Dano.Tipo (color del numero). Aqui se aplica una vez por fotograma. Desde JS: game.lsEnemigos.danar(obj, n, tipo)."},
    {"type": "BuiltinCommonInstructions::ForEach", "object": "Enemys", "conditions": [
        C("NumberObjectVariable", "Enemys", "Dano.Pendiente", ">", "0"), C("NumberObjectVariable", "Enemys", "Estado.Muriendo", "=", "0")],
     "actions": [A("Flash::FlashEffect::Flash", "Enemys", "FlashEffect", "0.08", '"Effect"', ""), A("Create", "", "SangreImpacto", "Enemys.X()", "Enemys.Y()", ""),
                 A("SetNumberObjectVariable", "Enemys", "Stats.VidaActual", "-", "Enemys.Variable(Dano.Pendiente)"),
                 A("SetNumberObjectVariable", "Enemys", "Stats.UltimoDano", "=", "Enemys.Variable(Dano.Pendiente)"),
                 A("SetNumberObjectVariable", "Enemys", "Stats.MostrarDano", "=", "1"), A("SetNumberObjectVariable", "Enemys", "Stats.MostrarPuntos", "=", "1"),
                 A("SetStringObjectVariable", "Enemys", "Stats.ColorDano", "=", "Enemys.VariableString(Dano.Tipo)"),
                 A("SetNumberObjectVariable", "Enemys", "Dano.Pendiente", "=", "0")], "events": []},
    {"type": "BuiltinCommonInstructions::Standard", "conditions": [C("NumberObjectVariable", "Enemys", "Estado.Muriendo", "=", "1"), C("NumberObjectVariable", "Enemys", "Dano.Pendiente", ">", "0")],
     "actions": [A("SetNumberObjectVariable", "Enemys", "Dano.Pendiente", "=", "0")], "events": []}]}
sce["events"].insert(0, grupo)

# ---------- 4. lsEnemigos v7: danar() ----------
LE = "// Sis_Enemigos: libreria runtimeScene.getGame().lsEnemigos."
parchea(LE, "game.lsEnemigos.version === 6", "game.lsEnemigos.version === 7")
parchea(LE, "    version: 6,\n", "    version: 7,\n"
 "    // Dano centralizado: suma a Dano.Pendiente; lo aplica el grupo Sis_Combate_AplicarDano (vida, numero, color, flash).\n"
 "    danar: function (e, n, tipo) {\n"
 "      const v = e && e.getVariables(); if (!v || !(n > 0) || v.get(\"Estado\").getChild(\"Muriendo\").getAsNumber() === 1) return false;\n"
 "      v.get(\"Dano\").getChild(\"Pendiente\").add(n); v.get(\"Dano\").getChild(\"Tipo\").setString(tipo || \"Normal\"); return true;\n"
 "    },\n")

# ---------- 5. Proyectiles por datos ----------
dg = gvar(p, "DatosGame"); assert not child(dg, "Proyectiles")
dg["children"].append(V("Proyectiles", {
    "Bala": {"Objeto": "Bala", "Animacion": "Bala", "Velocidad": 1000, "Escala": 1, "Efecto": ""},
    "BalaExplosiva": {"Objeto": "Bala", "Animacion": "BalaExplosiva", "Velocidad": 650, "Escala": 1.2, "Efecto": "Explosion"}}))
OBJ = "// Stats del arma = DatosGame.Armas.<ArmaId> con los accesorios puestos"
parchea(OBJ, "      const s = armas.getChild(id).toJSObject(), piezas = (inst.Estado && inst.Estado.Piezas) || {};\n",
 "      const s = armas.getChild(id).toJSObject(), piezas = (inst.Estado && inst.Estado.Piezas) || {};\n"
 "      // Proyectil por datos (DatosGame.Proyectiles.<TipoProyectil>) antes de los accesorios: asi pueden modificarlo\n"
 "      const PR = G().get(\"DatosGame\").getChild(\"Proyectiles\"), pr = PR.hasChild(s.TipoProyectil) ? PR.getChild(s.TipoProyectil).toJSObject() : {};\n"
 "      s.ObjetoProyectil = pr.Objeto || \"Bala\"; s.AnimProyectil = pr.Animacion || s.TipoProyectil || \"Bala\";\n"
 "      s.VelocidadProyectil = pr.Velocidad || 1000; s.EscalaProyectil = pr.Escala || 1;\n"
 "      if (pr.Efecto && (!s.TipoEfecto || s.TipoEfecto === \"Ninguno\")) s.TipoEfecto = pr.Efecto;\n")
parchea(OBJ, "      s.Spread = Math.max(0, s.Spread || 0);\n",
 "      s.Spread = Math.max(0, s.Spread || 0);\n"
 "      s.VelocidadProyectil = Math.min(1000, Math.max(50, s.VelocidadProyectil)); // shortcut: StartingSpeed del comportamiento = 1000 (solo se puede bajar con MaxSpeed)\n")
dis = busca(sa["events"], "Disparo Armas")["events"]
crea = next(e for e in dis if any(a["type"]["value"] == "CreateByName" for a in e.get("actions", [])))
for a in crea["actions"]:
    t, ps = a["type"]["value"], a["parameters"]
    if t == "CreateByName": assert ps[2] == "GlobalVariableString(Expedicion.ArmaActual.Stats.TipoProyectil)"; ps[2] = "GlobalVariableString(Expedicion.ArmaActual.Stats.ObjetoProyectil)"
    if t == "AnimatableCapability::AnimatableBehavior::SetName" and ps[0] == "Bala": ps[3] = "GlobalVariableString(Expedicion.ArmaActual.Stats.AnimProyectil)"
    if t == "AdvancedProjectile::AdvancedProjectile::SetMaxSpeed": assert ps[3] == "1000"; ps[3] = "GlobalVariable(Expedicion.ArmaActual.Stats.VelocidadProyectil)"
i = next(k for k, a in enumerate(crea["actions"]) if a["type"]["value"] == "AdvancedProjectile::AdvancedProjectile::SetMaxSpeed")
crea["actions"].insert(i, A("ScalableCapability::ScalableBehavior::SetValue", "Bala", "Scale", "=", "GlobalVariable(Expedicion.ArmaActual.Stats.EscalaProyectil)"))
guardar(p, ruta); print("fase 40 aplicada")
