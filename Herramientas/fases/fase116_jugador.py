"""Fase 116 (ADR-051): el jugador y su arma se crean siempre por codigo.
- Ninguna escena lleva instancias de Player ni de Arma: el bloque «Jugador creado por codigo» (Sis_Objetos) crea al Player en el primer PuntoAparicion; lsArmas v3 crea su arma.
- El Santuario tiene su PuntoAparicion (832, 1152), que tambien es la vuelta si la posicion guardada cae en un muro.
Uso: python3 -I Herramientas/fases/fase116_jugador.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
punto = next(i for i in escena(p, "Mapa_Mina")["instances"] if i["name"] == "PuntoAparicion"); san = escena(p, "Santuario")
pl = next(i for i in san["instances"] if i["name"] == "Player")
san["instances"].append({**copy.deepcopy(punto), "persistentUuid": U(), "x": pl["x"], "y": pl["y"], "angle": 270})
for m in p["layouts"]: m["instances"] = [i for i in m["instances"] if i["name"] not in ("Player", "Arma")]
def recorre(es):
    for e in es:
        for a in e.get("actions", []):
            if a["type"]["value"] in ("SetX", "SetY") and a["parameters"][0] == "Player" and a["parameters"][2] in ("832", "1152"): a["parameters"][2] = "PuntoAparicion.%s()" % a["type"]["value"][-1]; cambios.append(1)
        recorre(e.get("events", []))
cambios = []; recorre(san["events"]); assert len(cambios) == 4, cambios
next(x for x in p["externalEvents"] if x["name"] == "Sis_Objetos")["events"].append(grupo_nuevo("Jugador creado por codigo", [
    comentario("Las escenas no llevan Player: se crea aqui, antes que todos los sistemas, en el primer PuntoAparicion. El arma la crea lsArmas (Sis_Armas)."), evento_js("""\
// Jugador creado por codigo (Sis_Objetos, fase 116, ADR-051): si la escena no tiene Player, lo crea en su primer PuntoAparicion.
// Despues lo recolocan lsMapa (punto al azar o portal de llegada) y el Santuario (posicion guardada).
(function (runtimeScene) {
  if (runtimeScene.getObjects("Player").length) return;
  const p = runtimeScene.createObject("Player"), l = runtimeScene.getObjects("PuntoAparicion"), cam = runtimeScene.getLayer("");
  l.forEach(function (o) { o.hide(true); });
  if (!l.length) console.error("[Jugador] " + runtimeScene.getName() + " no tiene ningun PuntoAparicion: aparece en el centro de la camara");
  p.setPosition(l.length ? l[0].getX() : cam.getCameraX(), l.length ? l[0].getY() : cam.getCameraY()); p.setZOrder(5);
})(runtimeScene);""")]))
cambia_js(p, "// Armas en mano", ("version !== 2", "version !== 3"), ("      version: 2,", "      version: 3,"),
 ("objeto Arma para un enemigo (la del jugador es la instancia puesta en el mapa: delJugador).", "objeto Arma para un enemigo. delJugador(scene) = la del jugador (sin lsDueno); si no existe, la crea."),
 ("""      delJugador: function (scene) { return scene.getObjects("Arma").find(function (a) { return !a.lsDueno; }) || null; },
""", """      delJugador: function (scene) {
        const pl = scene.getObjects("Player")[0]; if (!pl) return null;
        const a = scene.getObjects("Arma").find(function (x) { return !x.lsDueno; }) || A.crear(scene, pl);
        if (a) a.lsDueno = null; return a;
      },
"""))
cambia_js(p, "// Estado de cada mapa", ("version !== 6", "version !== 7"), ("      version: 6,", "      version: 7,"),
 ("sin puntos se queda donde esta el Player en el editor", "sin puntos se queda donde se creo"),
 ("""    runtimeScene.getObjects("PuntoAparicion").forEach(function (o) { o.hide(true); });
""", ""))
guardar(p, ruta); print("Fase 116: jugador y arma creados por codigo")
