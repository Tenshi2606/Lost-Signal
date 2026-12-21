"""Fase 96: limpieza del combate y proyectiles con explosion por datos.
Quita el resto de los perks (ninguna ruta viva lo activaba) y deja el hueco que ocupaba como dato:
- Fuera: grupo «Sis_Armas_Efectos» (Explosivos/Sangrado/Veneno/Electrico), el sangrado bajo un `Or()` vacio de «Dano Armas General»,
  el evento de cooldowns, el objeto ZonaExplosion (y sus imagenes si ya nadie las usa), la animacion vacia BalaExplosiva,
  Player.Stats.RadioExplosion, Bala.DanoAreaPropio, Armas.*.DanoArea/TipoEfecto, y en los 5 enemigos Sangrado.*, Ataque.Cooldown*,
  Stats.Puntos/MostrarPuntos, Knockback.KnockbackDirX/Y, Estado.FueraDeCamara, Movimiento.PosicionAnterior*, Identificacion.NombreEnemigo/TipoEnemigo
  (variables que solo se escribian).
- Nuevo: `DatosGame.Proyectiles.<Id>.Explosion` (id de `Explosiones`) -> `Stats.ExplosionProyectil` -> `Bala.ExplosionPropia`;
  la bala explota donde choca (enemigo tras su penetracion, o muro) con `lsExplosivos.proyectil` (v2). lsInv v25.
- `Explosiones.BalaExplosiva` y `Proyectiles.BalaExplosiva` (Animacion Bala, Explosion BalaExplosiva): ningun arma la usa hasta que se ponga como TipoProyectil.
Uso: python3 -I Herramientas/fases/fase96_combate_limpieza.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def grupo(evs, n):
    for e in evs:
        if e.get("name") == n and e["type"].endswith("Group"): return e
        r = grupo(e.get("events", []), n)
        if r: return r
def quita_grupo(evs, n):
    for i, e in enumerate(evs):
        if e.get("name") == n and e["type"].endswith("Group"): del evs[i]; return True
        if quita_grupo(e.get("events", []), n): return True
    return False
def params(x): return json.dumps(x["parameters"], ensure_ascii=False)

# ---------- recursos referenciados antes ----------
def textos(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k != "resources": yield from textos(v)
    elif isinstance(x, list):
        for v in x: yield from textos(v)
def usados(): return set(textos({k: v for k, v in p.items() if k != "resources"}))
antes = usados()

# ---------- Sis_Armas ----------
A = ext("Sis_Armas")["events"]
efectos = grupo(A, "Sis_Armas_Efectos")
assert [e.get("name") for e in efectos["events"]] == ["Efectos y Estados Alterados"], "Sis_Armas_Efectos trae algo mas"
assert quita_grupo(A, "Sis_Armas_Efectos")
disp = grupo(A, "Disparo Armas")
crea = next(e for e in disp["events"] if any("DanoAreaPropio" in params(a) for a in e.get("actions", [])))
acts = crea["actions"]
i_area = next(i for i, a in enumerate(acts) if "DanoAreaPropio" in params(a)); del acts[i_area]
i_ef = next(i for i, a in enumerate(acts) if "Expedicion.ArmaActual.Stats.TipoEfecto" in params(a))
acts[i_ef]["parameters"] = ["Bala", "ExplosionPropia", "=", "GlobalVariableString(Expedicion.ArmaActual.Stats.ExplosionProyectil)"]

# ---------- Sis_Enemigos ----------
E = ext("Sis_Enemigos")["events"]
cont = grupo(E, "Sistemas Continuos")
n0 = len(cont["events"]); cont["events"] = [e for e in cont["events"] if not any("CooldownExplosion" in params(a) or "CooldownSangre" in params(a) for a in e.get("actions", []))]
assert len(cont["events"]) == n0 - 1
gen = grupo(E, "Dano Armas General")
fe = next(e for e in gen["events"] if e["type"].endswith("ForEach") and "Bala" in params(e["conditions"][-1]))
k = next(i for i, e in enumerate(fe["events"]) if any(c["type"]["value"].endswith("Or") for c in e.get("conditions", [])) and "SangradoActivo" in json.dumps(e.get("events", []), ensure_ascii=False))
assert fe["events"][k - 1]["type"].endswith("Comment")
del fe["events"][k - 1:k + 1]  # comentario + evento bajo el Or vacio
JS_PROY = ["// Bala con explosion (lsExplosivos.proyectil): explota donde choca, una sola vez, y el evento siguiente la borra",
           "const X = runtimeScene.getGame().lsExplosivos; if (X && X.proyectil) objects.forEach(function (b) { X.proyectil(runtimeScene, b); });"]
def js_proyectil(): return {"type": "BuiltinCommonInstructions::JsCode", "inlineCode": list(JS_PROY), "parameterObjects": "Bala", "useStrict": True, "eventsSheetExpanded": False}
def cond_expl(): return {"type": {"inverted": False, "value": "StringObjectVariable"}, "parameters": ["Bala", "ExplosionPropia", "!=", "\"\""]}
def com(t): return {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0}, "comment": t, "comment2": ""}
# tras el dano a cada enemigo (que cuenta EnemigosAtravesados) y antes de borrar la bala por penetracion
pen = next(i for i, e in enumerate(fe["events"]) if any("PenetracionB" in params(c) for c in e.get("conditions", [])))
cpen = copy.deepcopy(fe["events"][pen]["conditions"][0])
ev = {"type": "BuiltinCommonInstructions::Standard", "conditions": [cpen, cond_expl()], "actions": [], "events": [js_proyectil()]}
assert "EnemigosAtravesados" in params(cpen)
assert fe["events"][pen - 1]["type"].endswith("Comment")  # el comentario «Eliminar bala por penetracion» queda pegado a su evento
fe["events"][pen - 1:pen - 1] = [com("Bala explosiva (Proyectiles.<Id>.Explosion): explota al cumplirse su penetracion"), ev]
cb = grupo(E, "Colision Balas")
ccol = copy.deepcopy(cb["events"][0]["conditions"][0]); assert "Solidos" in params(ccol)
cb["events"][0:0] = [com("Bala explosiva contra un muro"), {"type": "BuiltinCommonInstructions::Standard", "conditions": [ccol, cond_expl()], "actions": [], "events": [js_proyectil()]}]

# ---------- lsExplosivos v2 ----------
def todos_(evs):
    for e in evs:
        yield e
        yield from todos_(e.get("events", []))
exj = next(e for e in todos_(A) if e.get("inlineCode") and e["inlineCode"][0].startswith("// Explosivos (Sis_Armas"))
code = "\n".join(exj["inlineCode"])
code = code.replace("game.lsExplosivos.version !== 1", "game.lsExplosivos.version !== 2").replace("version: 1,", "version: 2,")
PROY = '''      // Proyectil con explosion (Proyectiles.<Id>.Explosion -> Bala.ExplosionPropia). Una sola vez por bala; si llega algo dentro del muro, retrocede por donde vino (hasta 24 px)
      proyectil: function (scene, b) {
        const v = b.getVariables().get("ExplosionPropia"), id = v.getAsString(); if (!id) return 0;
        v.setString("");
        const muros = scene.getObjects("Colisiones"), a = b.getAngle() * Math.PI / 180;
        let x = b.getCenterXInScene(), y = b.getCenterYInScene();
        for (let k = 0; k < 6 && muros.some(function (m) { return m.isCollidingWithPoint(x, y); }); k++) { x -= Math.cos(a) * 4; y -= Math.sin(a) * 4; }
        return this.explotar(scene, x, y, id);
      },
'''
assert "      explotar: function" in code
code = code.replace("      explotar: function", PROY + "      explotar: function", 1)
code = code.replace("// Ciclo: lanzar()", "//   Proyectiles.<Id>.Explosion = id de Explosiones: la bala explota donde choca (proyectil(), llamado desde Sis_Enemigos).\n// Ciclo: lanzar()", 1)
exj["inlineCode"] = code.split("\n")

# ---------- lsInv v25 (Sis_Objetos) ----------
objs = ext("Sis_Objetos")
def sust(evs, a, b):
    n = 0
    for e in todos_(evs):
        if e.get("inlineCode"):
            t = "\n".join(e["inlineCode"])
            if a in t: e["inlineCode"] = t.replace(a, b).split("\n"); n += 1
    return n
assert sust(objs["events"], 'if (pr.Efecto && (!s.TipoEfecto || s.TipoEfecto === "Ninguno")) s.TipoEfecto = pr.Efecto;', 's.ExplosionProyectil = pr.Explosion || ""; // Explosiones.<Id>: la bala explota al chocar') == 1
assert sust(objs["events"], "game.lsInv.version === 24", "game.lsInv.version === 25") == 1
assert sust(objs["events"], "version: 24,", "version: 25,") == 1

# ---------- objetos: ZonaExplosion, variables ----------
p["objects"] = [o for o in p["objects"] if o["name"] != "ZonaExplosion"]
def quita_carpeta_obj(f, n):
    f["children"] = [c for c in f.get("children", []) if c.get("objectName") != n]
    for c in f["children"]:
        if "folderName" in c: quita_carpeta_obj(c, n)
quita_carpeta_obj(p["objectsFolderStructure"], "ZonaExplosion")
def quita_var(vs, ruta_):
    cab, *resto = ruta_.split(".")
    for i, v in enumerate(vs):
        if v["name"] == cab:
            if not resto: del vs[i]
            else: quita_var(v["children"], ".".join(resto))
            return
    sys.exit("variable no encontrada: " + ruta_)
bala = next(o for o in p["objects"] if o["name"] == "Bala")
quita_var(bala["variables"], "DanoAreaPropio")
ref = next(v for v in bala["variables"] if v["name"] == "EfectoPropio")
nv = copy.deepcopy(ref); nv["name"] = "ExplosionPropia"; nv["value"] = ""; nv.pop("persistentUuid", None); nuevos_uuid(nv)
bala["variables"].append(nv)
pl = next(o for o in p["objects"] if o["name"] == "Player"); quita_var(pl["variables"], "Stats.RadioExplosion")
for n in ("Skorn", "Vastago", "SkornTirador", "SkornBruto", "SkornAcechador"):
    o = next(o for o in p["objects"] if o["name"] == n)
    for r in ("Sangrado", "Ataque.CooldownExplosion", "Ataque.CooldownSangre", "Stats.Puntos", "Stats.MostrarPuntos", "Knockback.KnockbackDirX", "Knockback.KnockbackDirY",
              "Estado.FueraDeCamara", "Movimiento.PosicionAnteriorX", "Movimiento.PosicionAnteriorY", "Identificacion.NombreEnemigo", "Identificacion.TipoEnemigo"):
        quita_var(o["variables"], r)
# la accion que escribia MostrarPuntos al dañar
na = 0
for e in todos_(grupo(E, "Sis_Combate_AplicarDano")["events"]):
    if "actions" in e:
        n_ = len(e["actions"]); e["actions"] = [a for a in e["actions"] if "Stats.MostrarPuntos" not in params(a)]; na += n_ - len(e["actions"])
assert na == 1, na
# JS de lsEnemigos.preparar: dejar de escribir lo quitado
n = sust(E, '["Inicializado", "Encombate", "EstadoAtaque", "HitboxCreada", "Muriendo", "FueraDeCamara"]', '["Inicializado", "Encombate", "EstadoAtaque", "HitboxCreada", "Muriendo"]')
n += sust(E, '      Id.getChild("NombreEnemigo").setString(nombre);\n      Id.getChild("TipoEnemigo").setString("Basico");\n', "")
n += sust(E, '      M.getChild("PosicionAnteriorX").setNumber(e.getX()); M.getChild("PosicionAnteriorY").setNumber(e.getY());\n', "")
n += sust(E, '["KnockbackActivo", "KnockbackDirX", "KnockbackDirY"]', '["KnockbackActivo"]')
assert n == 4, n
# MostrarPuntos tambien se ponia a 0 en preparar? (comprobado por el validador de referencias al final)

# ---------- datos ----------
DG = gvar(p, "DatosGame"); AR = child(DG, "Armas")
for a in AR["children"]:
    quita_var(a["children"], "DanoArea"); quita_var(a["children"], "TipoEfecto")
PR = child(DG, "Proyectiles"); be = child(PR, "BalaExplosiva")
setchild(be, "Animacion", "Bala"); setchild(be, "Explosion", "BalaExplosiva")
be["children"] = [c for c in be["children"] if c["name"] != "Efecto"]
fr = to_py(child(child(DG, "Explosiones"), "Fragmentacion"))
sm = copy.deepcopy(fr); sm.update({"Radio": 60, "Dano": 35, "DanoMin": 10, "Temblor": 0.12}); sm["Visual"]["Escala"] = 0.55
setchild(child(DG, "Explosiones"), "BalaExplosiva", sm)
quita_var(child(PR, "Bala")["children"], "Efecto")
# animacion vacia BalaExplosiva del objeto Bala
bala["animations"] = [a for a in bala["animations"] if not (a["name"] == "BalaExplosiva" and not any(d["sprites"] for d in a["directions"]))]

# plantilla de Expedicion.ArmaActual.Stats: TipoEfecto pasa a ExplosionProyectil, DanoArea fuera
st = child(child(gvar(p, "Expedicion"), "ArmaActual"), "Stats")
te = child(st, "TipoEfecto"); te["name"] = "ExplosionProyectil"; te["value"] = ""
quita_var(st["children"], "DanoArea")

# ---------- restos de otros sistemas ----------
# selector de mapas antiguo (desactivado en la fase 52; lo sustituye lsExpediciones): evento, grupo y sus 8 objetos de interfaz del Santuario
sa = next(l for l in p["layouts"] if l["name"] == "Santuario")
old = [e for e in sa["events"] if e.get("disabled")]
assert len(old) == 1 and old[0].get("name") == "Selector Mapas System"
tx = next(e for e in sa["events"] if e.get("name") == "Textos estaticos del Hub"); assert all(o in json.dumps(tx, ensure_ascii=False) for o in ("UI_BotonAnterior", "UI_BotonJugar")) and "UI_Prompt" not in json.dumps(tx)
sa["events"] = [e for e in sa["events"] if not e.get("disabled") and e.get("name") != "Textos estaticos del Hub"]  # ese grupo solo rotulaba los botones del selector
SEL = [o["name"] for o in next(g for g in sa["objectsGroups"] if g["name"] == "Selector_mapa")["objects"]]
sa["objectsGroups"] = [g for g in sa["objectsGroups"] if g["name"] != "Selector_mapa"]
resto = "\n".join(textos({"e": [x["events"] for x in p["externalEvents"]] + [l["events"] for l in p["layouts"]], "v": p["variables"], "g": p["objectsGroups"]}))
import re
for n_ in SEL:
    assert not re.search(r"(?<![\w])%s(?![\w])" % n_, resto), n_ + " sigue en uso"
    assert not any(i["name"] == n_ for i in sa["instances"]), n_ + " tiene instancias"
sa["objects"] = [o for o in sa["objects"] if o["name"] not in SEL]
for n_ in SEL: quita_carpeta_obj(sa["objectsFolderStructure"], n_)
# grupo vacio de Sis_Menu_Principal
mp = ext("Sis_Menu_Principal")["events"]
def quita_vacio(evs, n):
    for i, e in enumerate(evs):
        if e.get("name") == n and e["type"].endswith("Group") and not e.get("events"): del evs[i]; return True
        if quita_vacio(e.get("events", []), n): return True
    return False
assert quita_vacio(mp, "Acciones")

# ---------- recursos que se quedaron sin uso ----------
des = antes - usados()
rs = p["resources"]["resources"]; quitados = [r for r in rs if r["name"] in des]
p["resources"]["resources"] = [r for r in rs if r["name"] not in des]
for r in quitados:
    f = os.path.join(os.path.dirname(os.path.abspath(ruta)), r["file"])
    print("recurso sin uso:", r["name"], "->", r["file"], "(existe)" if os.path.exists(f) else "")
    if os.path.exists(f) and not any(x["file"] == r["file"] for x in p["resources"]["resources"]): os.remove(f)
guardar_validado(p, ruta); print("fase 96 aplicada")
