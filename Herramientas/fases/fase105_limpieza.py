"""Fase 105: orden y limpieza de restos (sin cambiar lo que hace el juego).
- Fuera: temporizadores que nadie lee (oleadas, ruletas, columnas, curacion vieja), objeto PlayerCentro (se movia y chocaba cada fotograma sin que nadie lo usara), DanoJugador,
  grupo de objetos Jugador, Knockback (0 en todas las armas y sin lector), variables de escena sin uso, comentarios vacios y condiciones repetidas.
- Nombres: UI_Muerte_Oleada/Puntos y sus textos eran del modo por oleadas; hoy muestran objetos y valor perdidos.
- Sis_Jugador, Sis_Jugador_Mapa y Sis_Armas: un solo nivel de grupos Sis_<Dominio>_<Subsistema>, en el mismo orden.
Uso: python3 -I Herramientas/fases/fase105_limpieza.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); HOJAS = p["externalEvents"] + p["layouts"]; EXT = {x["name"]: x for x in p["externalEvents"]}
def todos(es):
    for e in list(es): yield es, e; yield from todos(e.get("events", []))
def T(): return json.dumps([x["events"] for x in HOJAS], ensure_ascii=False)
def acciones(pred):
    n = 0
    for h in HOJAS:
        for _, e in todos(h["events"]):
            if "actions" in e: a = [x for x in e["actions"] if not pred(x)]; n += len(e["actions"]) - len(a); e["actions"] = a
    return n
# Temporizadores: se reinician o pausan pero ninguna condicion ni expresion los lee
t = T(); usados = set(re.findall(r'"value": "Compare(?:Object)?Timer"\}, "parameters": \["[^"]*", "\\"(\w+)\\""', t)) | set(re.findall(r'TimerElapsedTime\((?:\w+, )?\\"(\w+)\\"', t))
def nombre(a): return a["parameters"][1].strip('"') if a["type"]["value"] in ("ResetTimer", "PauseTimer", "UnPauseTimer", "ResetObjectTimer") else None
muertos = {nombre(a) for h in HOJAS for _, e in todos(h["events"]) for a in e.get("actions", []) if nombre(a) and nombre(a) not in usados and ("ls" + nombre(a)) not in t}
print("temporizadores sin lector:", sorted(muertos), acciones(lambda a: nombre(a) in muertos))
# PlayerCentro y DanoJugador
for l, e in todos(EXT["Sis_Jugador"]["events"]):
    if e.get("name") == "PlayerCentro": l.remove(e)
for n in ("PlayerCentro", "DanoJugador"):
    assert not re.search(r"(?<!\w)%s(?!\w)" % n, T()), n
    def saca(f): f["children"] = [c for c in f.get("children", []) if c.get("objectName") != n]; [saca(c) for c in f["children"] if "children" in c]
    for z in [p] + p["layouts"]:
        z["objects"] = [o for o in z["objects"] if o["name"] != n]; saca(z["objectsFolderStructure"])
        for g in z.get("objectsGroups", []): g["objects"] = [o for o in g["objects"] if o["name"] != n]
    for z in p["layouts"] + p["externalLayouts"]: z["instances"] = [i for i in z["instances"] if i["name"] != n]
def sin_vacias(f): f["children"] = [c for c in f["children"] if not ("children" in c and sin_vacias(c) == 0)]; return len(f["children"])
for l in p["layouts"]: sin_vacias(l["objectsFolderStructure"])
assert '"Jugador"' not in re.sub(r'\\"Jugador\\"|getChild\(\\"Jugador\\"\)', "", T()); p["objectsGroups"] = [g for g in p["objectsGroups"] if g["name"] != "Jugador"]
# Variables sin lector
def quita(vs, camino):
    v = next((x for x in vs if x["name"] == camino[0]), None)
    if not v: return
    if len(camino) == 1: vs.remove(v)
    else: quita(v.get("children", []), camino[1:])
assert "Knockback" not in T()
for a in child(gvar(p, "DatosGame"), "Armas")["children"]: quita(a["children"], ["Knockback"])
quita(p["variables"], ["Expedicion", "ArmaActual", "Stats", "Knockback"])
for l in p["layouts"]:
    for c in (["UI", "Inventario", "UI", "PromptOcupado"], ["UI", "Transiciones", "TransicionAltura"], ["UI", "Transiciones", "TransicionEntrada"], ["UI", "Transiciones", "TransicionLinea"]):
        assert c[-1] not in T(); quita(l["variables"], c)
# Nombres del modo por oleadas
s = json.dumps(p, ensure_ascii=False)
for a, b in (("UI_Muerte_Oleada", "UI_Muerte_Objetos"), ("UI_Muerte_Puntos", "UI_Muerte_Valor"), ("Textos.Muerte.Oleadas", "Textos.Muerte.Objetos"), ("Textos.Muerte.Puntos", "Textos.Muerte.Valor")):
    assert b not in s and a in s, a; s = s.replace(a, b)
p = json.loads(s); HOJAS = p["externalEvents"] + p["layouts"]; EXT = {x["name"]: x for x in p["externalEvents"]}
DG = gvar(p, "DatosGame")
for m in [child(child(DG, "Textos"), "Muerte")] + [child(child(i, "Textos"), "Muerte") for i in child(child(DG, "Idiomas"), "Traducciones")["children"] if child(i, "Textos") and child(child(i, "Textos"), "Muerte")]:
    for c in m["children"]: c["name"] = {"Oleadas": "Objetos", "Puntos": "Valor"}.get(c["name"], c["name"])
# Comentarios vacios o de algo que ya no existe, y condiciones repetidas en el mismo evento
for h in HOJAS:
    for l, e in todos(h["events"]):
        if e["type"].endswith("Comment") and (not e["comment"].strip() or e["comment"].strip() in ("Limpiar Particulas", "Efecto Perk Flag_DañoRecargar", "Iniciar recarga automática")): l.remove(e)
        elif "conditions" in e:
            vis = []
            for c in e["conditions"]:
                if c not in vis or c["type"]["value"] == "BuiltinCommonInstructions::Once": vis.append(c)
            e["conditions"] = vis
        if e["type"].endswith("Comment"): e["comment"] = e["comment"].replace("UIAbierta: 1 = UI de altar/NPC abierta", "UIAbierta: 1 = inventario o panel abierto")
# Un solo nivel de grupos: {externo: {grupo viejo: nombre nuevo}}; un grupo que solo envuelve a otros desaparece y sus comentarios pasan al primero
PLAN = {"Sis_Armas": {"Cambio de slots": "Sis_Armas_Cambio", "Arma sigue jugador": "Sis_Armas_EnMano", "Disparo Armas": "Sis_Armas_Disparo", "Recarga Armas": "Sis_Armas_Recarga"},
 "Sis_Jugador": {"Inicializacion del Jugador": "Sis_Jugador_Init", "Movimiento (direccion, velocidad, posicion)": "Sis_Jugador_Movimiento", "Polvo Caminar": "Sis_Jugador_Polvo", "Animaciones y sonido": "Sis_Jugador_Animacion",
   "Sprint del Jugador": "Sis_Jugador_Sprint", "Voltear jugador": "Sis_Jugador_Voltear", "Camara Jugador": "Sis_Jugador_Camara", "Colision Jugador y Luz": "Sis_Jugador_Colisiones", "Integridad": "Sis_Jugador_Integridad"},
 "Sis_Jugador_Mapa": {"Muerte y cambio de escena": "Sis_Jugador_Muerte", "Supervivencia": "Sis_Jugador_Supervivencia", "Ruido del jugador": "Sis_Jugador_Ruido"}}
def orden(es): return [json.dumps({k: v for k, v in e.items() if k != "events"}, ensure_ascii=False, sort_keys=True) for _, e in todos(es) if not e["type"].endswith("Group")]
for x, plan in PLAN.items():
    antes = orden(EXT[x]["events"]); salida = []; suelto = []
    def baja(es):
        for e in es:
            if not e["type"].endswith("Group"): (salida if not salida else suelto).append(e) if False else suelto.append(e); continue
            hijos = [h for h in e["events"] if not h["type"].endswith("Comment")]
            if e["name"] not in plan and hijos and all(h["type"].endswith("Group") for h in hijos): baja(e["events"]); continue
            e["name"] = plan.get(e["name"], e["name"]); e["events"][:0] = suelto; suelto.clear(); salida.append(e)
    baja(EXT[x]["events"]); assert not suelto; EXT[x]["events"] = salida
    assert orden(salida) == antes, x; print(x, [e["name"] for e in salida])
guardar(p, ruta)
print("fase 105: limpieza y orden")
