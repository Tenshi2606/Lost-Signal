"""Fase 97: IA de enemigos centralizada (ADR-038, Docs/20): el bloque «IA de enemigos» pasa a ser la libreria lsIA (fase97_lsia.js).
- Navegacion: Contenedor es obstaculo del Pathfinding; los enemigos solo se separan de Colisiones (antes de Solidos: peleaban con su propia ruta).
- Datos: Config.IA (Tick, TickLejos, DistActiva, Umbral, MaxRutasFrame, MaxFallos, ViajeMax), Enemigos.<X>.Deteccion (Reaccion, Busqueda, Avisa),
  Explosiones.<Id>.Ruido, ConfigGame.Debug.IA.
- Objetos: PuntoPatrulla {Ruta, Orden}; enemigos: variable Ruta e IA.Ataca; fuera IA.Espera/PatX/PatY/Patrullando/Quieto/Repath y Knockback (solo los usaba la IA vieja).
- El golpe empieza cuando la IA lo decide (IA.Ataca = 1: te ve de verdad y estas a su alcance); ataque_distancia igual.
- lsEnemigos v9, lsExplosivos v3 (las explosiones hacen ruido), spawn por zona: sin Tipo ni Encuentro no sale un enemigo fijo.
Uso: python3 -I Herramientas/fases/fase97_lsia.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def todos(evs):
    for e in evs: yield e; yield from todos(e.get("events", []))
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)["events"]
def js(externo, cabecera): return next(e for e in todos(ext(externo)) if (e.get("inlineCode") or [""])[0].startswith(cabecera))
def cambia(ev, *pares):
    s = "\n".join(ev["inlineCode"])
    for a, b in pares:
        assert s.count(a) == 1, (s.count(a), a)
        s = s.replace(a, b)
    ev["inlineCode"] = s.split("\n")
G = {o["name"]: o for o in p["objects"]}
# Sin recorte de esquinas: el Pathfinding solo pisa celdas donde cabe el fotograma entero (32x32) y en diagonal sobra 8 px como mucho; la mascara deja 9-10 px a los lados,
# asi que no puede tocar el muro y SeparateFromObjects no tiene nada que corregir. Con 1 (valor viejo) el suavizado se desviaba hasta 16 px y si lo tocaba.
SUAVE = 0
DG = gvar(p, "DatosGame"); enemigos = child(DG, "Enemigos")

# ---------- libreria ----------
js("Sis_Enemigos", "// IA de enemigos")["inlineCode"] = open(os.path.join(AQUI, "fase97_lsia.js"), encoding="utf-8").read().rstrip("\n").split("\n")

# ---------- datos ----------
ia = child(child(DG, "Config"), "IA")
for k, v in {"Tick": 0.1, "TickLejos": 0.5, "DistActiva": 900, "Umbral": 24, "MaxRutasFrame": 4, "MaxFallos": 3, "ViajeMax": 25}.items(): setchild(ia, k, v)
DET = {"Skorn": (0.25, 90, 0), "SkornTirador": (0.25, 90, 0), "SkornAcechador": (0.1, 140, 220), "SkornBruto": (0.4, 60, 0), "Vastago": (0.4, 50, 0)}
assert set(DET) == {c["name"] for c in enemigos["children"]}, "enemigo nuevo: dale Reaccion, Busqueda y Avisa"
for n, vs in DET.items():
    for k, v in zip(("Reaccion", "Busqueda", "Avisa"), vs): setchild(child(child(enemigos, n), "Deteccion"), k, v)
for n, r in {"Fragmentacion": 100, "BalaExplosiva": 80}.items(): setchild(child(child(DG, "Explosiones"), n), "Ruido", r)
setchild(child(gvar(p, "ConfigGame"), "Debug"), "IA", 0)

# ---------- objetos ----------
for n in DET:
    vs = G[n]["variables"]
    vs[:] = [v for v in vs if v["name"] != "Knockback"] + [V("Ruta", "")]
    v = next(v for v in vs if v["name"] == "IA")
    v["children"] = [c for c in v["children"] if c["name"] not in ("Espera", "PatX", "PatY", "Patrullando", "Quieto", "Repath")]
    setchild(v, "Ataca", 0)
    next(b for b in G[n]["behaviors"] if b["name"] == "Pathfinding")["smoothingMaxCellGap"] = SUAVE
G["Contenedor"]["behaviors"].append({"name": "PathfindingObstacle", "type": "PathfindingBehavior::PathfindingObstacleBehavior", "cost": 2, "impassable": True})
PNG = "assets/PuntoPatrulla.png"
p["resources"]["resources"].append({"file": PNG, "kind": "image", "metadata": "", "name": PNG, "smoothed": False, "userAdded": True})
o = copy.deepcopy(G["EnemySpawner"]); nuevos_uuid(o); o["name"] = "PuntoPatrulla"; o["variables"] = [V("Ruta", ""), V("Orden", 0)]
s = o["animations"][0]["directions"][0]["sprites"][0]
s.update({"image": PNG, "hasCustomCollisionMask": False, "customCollisionMask": []}); s["originPoint"].update({"x": 16, "y": 16}); s["centerPoint"].update({"automatic": True, "x": 0, "y": 0})
p["objects"].append(o)
carpeta_de(p["objectsFolderStructure"], "EnemySpawner")["children"].append({"objectName": "PuntoPatrulla"})

# ---------- eventos ----------
def eventos_con(txt, tipo): return [e for e in todos(ext("Sis_Enemigos")) if any(c["type"]["value"] == tipo and txt in json.dumps(c["parameters"]) for c in e.get("conditions", []))]
(golpe,) = eventos_con("Stats.RangoAtaque", "Distance")
c = next(c for c in golpe["conditions"] if c["type"]["value"] == "Distance")
c["type"]["value"] = "NumberObjectVariable"; c["parameters"] = ["Enemys", "IA.Ataca", "=", "1"]
(sep,) = [e for e in eventos_con('"Solidos"', "CollisionNP") if e["actions"] and e["actions"][0]["type"]["value"] == "SeparateFromObjects"]
sep["conditions"][0]["parameters"][1] = sep["actions"][0]["parameters"][1] = "Colisiones"

# ---------- librerias vecinas ----------
cambia(js("Sis_Enemigos", "// Sis_Enemigos: libreria"),
    ("game.lsEnemigos.version === 8", "game.lsEnemigos.version === 9"), ("version: 8,", "version: 9,"),
    ("la usa ia_enemigos", "la usa lsIA"), ("IA (Sis_Enemigos, ia_enemigos)", "IA (Sis_Enemigos, lsIA)"),
    ('getChild("Enemigos").toJSObject() || {})', 'getChild("Enemigos").getAllChildren())'),
    (', K = v.get("Knockback");', ";"),
    ('      ["KnockbackActivo"].forEach(function (k) { K.getChild(k).setNumber(0); });\n', ""),
    ('      ia.getChild("Espera").setNumber(Math.random() * 2); // no salen todos a la vez a patrullar\n', ""),
    ('["SinVer", "Repath", "Quieto", "UltX", "UltY", "PatX", "PatY", "Patrullando"].forEach(function (k) { ia.getChild(k).setNumber(0); });',
     '["SinVer", "UltX", "UltY", "Ataca"].forEach(function (k) { ia.getChild(k).setNumber(0); });\n      e.lsIA = null; e.lsCdDisparo = 0; // el motor recicla instancias borradas: fuera la memoria del enemigo anterior'))
cambia(js("Sis_Enemigos", "// Ataque a distancia"),
    ("cuando te ven (IA persigue y SinVer = 0) y estan a RangoAtaque o menos, cada", "cuando la IA lo decide (IA.Ataca = 1: te ve y estas a RangoAtaque o menos), cada"),
    ("  if (!E || !player) return;", "  if (!E || !game.lsIA || !player) return;"),
    ('  const datos = g.get("DatosGame").getChild("Enemigos").toJSObject();\n', "  const D = game.lsIA.defs(runtimeScene), datos = D.Enemigos;\n"),
    ("  E.nombres().forEach(", "  D.nombres.forEach("),
    ('ia.getChild("Estado").getAsString() !== "persigue" || ia.getChild("SinVer").getAsNumber() > 0 || e.lsCdDisparo > 0', 'ia.getChild("Ataca").getAsNumber() !== 1 || e.lsCdDisparo > 0'),
    ("  const g = game.getVariables();\n", ""),
    (", d = Math.hypot(px - ex, py - ey);\n      if (d > S.getChild(\"RangoAtaque\").getAsNumber() || d < 1) return;", ";"))
cambia(js("Sis_Enemigos", "// Spawn por zona"),
    ("const tipos = E.nombres();", 'const ene = runtimeScene.getGame().getVariables().get("DatosGame").getChild("Enemigos"), tipos = E.nombres().filter(function (t) { return ene.getChild(t).getChild("Basico").getChild("TipoMovimiento").getAsString() !== "fijo"; }); // una torreta se coloca a proposito'))
ex = next(e for e in todos(ext("Sis_Armas")) if (e.get("inlineCode") or [""])[0].startswith("// Explosivos (Sis_Armas"))
cambia(ex, ("game.lsExplosivos.version !== 2", "game.lsExplosivos.version !== 3"), ("version: 2,", "version: 3,"),
    ("        const v = d.Visual || {};\n", "        const v = d.Visual || {};\n        if (d.Ruido > 0 && game.lsIA) game.lsIA.ruido(scene, x, y, d.Ruido); // los enemigos van a mirar (nivel como Config.Ruido)\n"))
i = next(i for i, l in enumerate(ex["inlineCode"]) if l.startswith("//   DatosGame.Explosiones.<Id> {Efecto"))
ex["inlineCode"].insert(i + 1, "//   Ruido (0-100: lo que oyen los enemigos, como Config.Ruido),")
cambia(js("Sis_Jugador_Mapa", "// Ruido del jugador"), ("(ia_enemigos.js)", "(lsIA, Sis_Enemigos)"))
guardar_validado(p, ruta)
print("fase 97: lsIA v1")
