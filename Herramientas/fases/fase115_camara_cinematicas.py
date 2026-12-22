"""Fase 115 (ADR-049 camara, ADR-050 cinematicas).
- Sis_Camara (lsCamara): unica duena de la camara. Sustituye al comportamiento y extension SmoothCamera, al zoom suelto de Sis_Jugador, al del inventario y al tween de la muerte.
- Sis_Cinematicas (lsCine): gestor por datos (DatosGame.Cinematicas). Primera: Entrada (al llegar a un mapa desde el selector).
- Capa nueva Cine (Santuario y mapas), objetos UI_Cine_Barras / UI_Cine_Texto, variable Cinematica en ZonaTrigger.
Uso: python3 -I Herramientas/fases/fase115_camara_cinematicas.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); js = lambda n: evento_js(open(os.path.join(AQUI, n), encoding="utf-8").read())
D = gvar(p, "DatosGame"); K = child(D, "Config"); T = child(D, "Textos")
def quita(v, *ns):
    for n in ns: assert child(v, n); v["children"] = [c for c in v["children"] if c["name"] != n]
# ---- Datos
setchild(K, "Camara", {"Objetivo": "Player", "Zoom": 2.5, "Suavizado": 12, "Adelanto": 0.12, "AdelantoMax": 40, "Limites": 1, "Capas": {},
    "Escenas": {"Santuario": {"Adelanto": 0}}, "Focos": {"Inventario": {"ZoomX": 1.4, "Duracion": 0.25}, "Muerte": {"ZoomX": 4, "Duracion": 1}}})
quita(gvar(p, "ConfigGame"), "Camara"); quita(child(K, "Muerte"), "Zoom"); quita(child(K, "Inventario"), "ZoomFoco")
setchild(D, "Cinematicas", {"Entrada": {"Bloquea": 1, "Saltable": 1, "UnaVez": 0, "Barras": 60, "Oculta": ["Interfaz", "Controles"], "Pasos": [
    {"Tipo": "Camara", "ZoomX": 1.5, "Duracion": 0},
    {"Tipo": "Mover", "Distancia": 88, "Junto": 1},
    {"Tipo": "Texto", "Clave": "@Mapa", "Pos": "abajo", "Duracion": 2, "Junto": 1},
    {"Tipo": "Camara", "ZoomX": 1, "Duracion": 1.8}]}})
for m in child(D, "Mapas")["children"]: setchild(m, "Cinematica", "Entrada")
setchild(T, "Cinematicas", {"Saltar": "{tecla}: saltar"})
setchild(child(child(child(child(D, "Idiomas"), "Traducciones"), "en"), "Textos"), "Cinematicas", {"Saltar": "{tecla}: skip"})
setchild(gvar(p, "Temporal"), "Cinematica", {"Pedir": "", "Activa": 0})
# ---- Objetos y capa
for nuevo, base in (("UI_Cine_Barras", "Transition_Cortina"), ("UI_Cine_Texto", "UI_Inv_Texto")):
    o = copy.deepcopy(next(x for x in p["objects"] if x["name"] == base)); nuevos_uuid(o); o["name"] = nuevo; o["behaviors"] = []; p["objects"].append(o)
carpeta_de(p["objectsFolderStructure"], "Transicion", "folderName")["children"].append({"folderName": "Cinematicas", "children": [{"objectName": "UI_Cine_Barras"}, {"objectName": "UI_Cine_Texto"}]})
next(o for o in p["objects"] if o["name"] == "ZonaTrigger")["variables"].append(V("Cinematica", ""))
for l in p["layouts"]:
    ls = l["layers"]; i = next((i for i, y in enumerate(ls) if y["name"] == "Pausa"), None)
    if i is not None: ls.insert(i, {**copy.deepcopy(next(y for y in ls if y["name"] == "Interfaz")), "name": "Cine"})
# ---- Fuera la camara vieja
for l in p["layouts"]: l["behaviorsSharedData"] = [b for b in l["behaviorsSharedData"] if b["type"] != "SmoothCamera::SmoothCamera"]
o = next(o for o in p["objects"] if o["name"] == "Player"); o["behaviors"] = [b for b in o["behaviors"] if b["name"] != "SmoothCamera"]
p["eventsFunctionsExtensions"] = [e for e in p["eventsFunctionsExtensions"] if e["name"] != "SmoothCamera"]
q = carpeta_de(p["eventsFunctionsExtensionsFolderStructure"], "SmoothCamera", "itemName"); q["children"] = [c for c in q["children"] if c.get("itemName") != "SmoothCamera"]
ext = lambda n: next(e for e in p["externalEvents"] if e["name"] == n)
ev = ext("Sis_Jugador")["events"]; ev.remove(grupo(p, "Sis_Jugador", "Sis_Jugador_Camara"))
n = 0
def sin_tween(es):
    global n
    for e in es:
        k = len(e.get("actions", [])); e["actions"] = [a for a in e["actions"] if a["type"]["value"] != "Tween::TweenCameraZoom2"] if "actions" in e else None
        if e["actions"] is None: del e["actions"]
        else: n += k - len(e["actions"])
        sin_tween(e.get("events", []))
sin_tween(ext("Sis_Jugador_Mapa")["events"]); assert n == 1
for g_ in grupo(p, "Sis_Jugador_Mapa", "Sis_Jugador_Muerte")["events"]:
    for c in [g_] + g_.get("events", []):
        if "comment" in c: c["comment"] = c["comment"].replace("Tiempos y zoom en DatosGame.Config.Muerte.", "Tiempos en DatosGame.Config.Muerte; camara en Config.Camara.Focos.Muerte (Sis_Camara).").replace("HUD fuera y camara encima", "HUD fuera (la camara se acerca sola, Sis_Camara)")
cambia_js(p, "Sis_Inventario", (", zoomBase: 0", ""), ("""  // Enfoque de camara (por fotograma: no depende de la escala de tiempo, que esta a 0 con el inventario abierto)
  if (U.zoomBase > 0) {
    const objetivo = U.abierto ? U.zoomBase * cfg.getChild("ZoomFoco").getAsNumber() : U.zoomBase;
    const z = camara.getCameraZoom() + (objetivo - camara.getCameraZoom()) * 0.2;
    if (!U.abierto && Math.abs(z - objetivo) < 0.005) { camara.setCameraZoom(objetivo); U.zoomBase = 0; } else camara.setCameraZoom(z);
  }

""", ""), ("    if (!U.zoomBase) U.zoomBase = camara.getCameraZoom();\n", ""), ("  const camara = runtimeScene.getLayer(\"\");\n", ""))
cambia_js(p, "// Spawn por zona", ("// Salen alerta (IA busca hacia donde entraste).", "// Cinematica (opcional) = Id de DatosGame.Cinematicas: sale al entrar en la zona, con o sin enemigos.\n// Salen alerta (IA busca hacia donde entraste)."),
 ("""    if ((n <= 0 && !enc) || v""", """    const cine = v.get("Cinematica").getAsString();
    if ((n <= 0 && !enc && !cine) || v"""),
 ("""    v.get("Disparada").setNumber(1);
""", """    v.get("Disparada").setNumber(1);
    if (cine) runtimeScene.getGame().getVariables().get("Temporal").getChild("Cinematica").getChild("Pedir").setString(cine);
    if (n <= 0 && !enc) return;
"""))
# ---- Sistemas nuevos
def externo(nombre, eventos):
    p["externalEvents"].append({"associatedLayout": "Mapa_Gasolinera", "name": nombre, "events": eventos})
    next(c for c in p["externalEventsFolderStructure"]["children"] if c["folderName"] == "3 Gameplay comun")["children"].append({"itemName": nombre})
externo("Sis_Camara", [
    grupo_nuevo("Sis_Camara_Libreria", [comentario("SIS_CAMARA (fase 115): lsCamara es la unica duena de la camara. Todo se ajusta en DatosGame.Config.Camara (zoom, suavizado, adelanto, limites, capas y lo que cambie en cada escena)."), js("fase115_camara.js")]),
    grupo_nuevo("Sis_Camara_Focos", [comentario("Que hace que la camara mire de otra manera: una linea por situacion, con sus datos en Config.Camara.Focos. Las cinematicas ponen el suyo."), evento_js("""// Focos fijos de la camara (Sis_Camara, fase 115): inventario abierto y muerte
(function (runtimeScene) {
  const C = runtimeScene.getGame().lsCamara, F = C.estado(runtimeScene).cfg.Focos, U = runtimeScene.lsInvUI, est = runtimeScene.getVariables().get("EstadosGame");
  C.foco(runtimeScene, "Inventario", U && U.abierto && !U.saqueo ? F.Inventario : null);
  C.foco(runtimeScene, "Muerte", est.getChild("Muerte").getAsNumber() > 0 ? F.Muerte : null);
})(runtimeScene);""")]),
    grupo_nuevo("Sis_Camara_Mover", [comentario("Coloca la camara y las capas que la acompanan, una vez por fotograma."), evento_js("""// Paso de la camara (Sis_Camara, fase 115)
runtimeScene.getGame().lsCamara.paso(runtimeScene);""")])])
externo("Sis_Cinematicas", [
    grupo_nuevo("Sis_Cinematicas_Gestor", [comentario("SIS_CINEMATICAS (fase 115): lsCine reproduce DatosGame.Cinematicas.<Id>. Para lanzar una desde eventos: Temporal.Cinematica.Pedir = \"<Id>\". Mientras dura, Temporal.Cinematica.Activa = 1."), js("fase115_cine.js")]),
    grupo_nuevo("Sis_Cinematicas_Pasos", [comentario("Avanza la cinematica en curso, un paso por fotograma. El control del jugador se lo quita Sis_Input (grupo «Durante una cinematica»)."), evento_js("""// Paso de las cinematicas (Sis_Cinematicas, fase 115)
runtimeScene.getGame().lsCine.paso(runtimeScene);""")])])
ie = ext("Sis_Input")["events"]; ie.insert(ie.index(grupo(p, "Sis_Input", "Acciones del jugador")), grupo_nuevo("Durante una cinematica", [
    comentario("Durante una cinematica el jugador no controla: anda solo si la cinematica lo pide (lsCine.entrada). Antes de las reglas de accion, para que valgan tambien."),
    evento_js("""// Cinematica en curso (Sis_Input, fase 115): lsCine vive en Sis_Cinematicas
(function (runtimeScene) { const C = runtimeScene.getGame().lsCine; if (C) C.entrada(runtimeScene); })(runtimeScene);""")]))
n = 0
def enlaza(es):
    global n
    for i, e in enumerate(es):
        if e.get("target") == "Sis_Jugador": es[i + 1:i + 1] = [{**copy.deepcopy(e), "target": t} for t in ("Sis_Camara", "Sis_Cinematicas")]; n += 1; return
        enlaza(e.get("events", []))
enlaza(escena(p, "Santuario")["events"]); enlaza(ext("Escena_Mapa")["events"]); assert n == 2
s = json.dumps(p, ensure_ascii=False)
for viejo in ("SmoothCamera", "Zoomuerte", "ZoomFoco", "ConfigGame.Camara", "zoomBase"): assert viejo not in s, viejo
guardar(p, ruta); print("Fase 115: camara y cinematicas")
