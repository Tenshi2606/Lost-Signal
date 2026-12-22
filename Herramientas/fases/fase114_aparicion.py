"""Fase 114 (ADR-048): entradas al azar desde el selector de mapas.
- Objeto PuntoAparicion (invisible en juego): su ANGULO es hacia donde entra el jugador (la flecha). Anadir uno = colocarlo en el mapa; sin tocar eventos.
- lsMapa v6: solo en el primer mapa de una expedicion nueva elige uno al azar; por un Portal se sale por su Llegada, como siempre. Sin puntos: donde esta el Player en el editor.
Uso: python3 -I Herramientas/fases/fase114_aparicion.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); PNG = "assets/PuntoAparicion.png"
R = p["resources"]["resources"]; R.append({**next(r for r in R if r["name"] == "assets/PuntoPatrulla.png"), "file": PNG, "name": PNG})
o = copy.deepcopy(next(x for x in p["objects"] if x["name"] == "PuntoPatrulla")); nuevos_uuid(o); o["name"] = "PuntoAparicion"; o["variables"] = []
o["animations"][0]["directions"][0]["sprites"][0]["image"] = PNG; p["objects"].append(o)
carpeta_de(p["objectsFolderStructure"], "Portal")["children"].append({"objectName": "PuntoAparicion"})
for esc, puntos in (("Mapa_Gasolinera", ((3, 4, 0), (3, 16, 270), (18, 26, 270), (25, 26, 180))), ("Mapa_Mina", ((3, 3, 90), (16, 4, 180), (3, 19, 0), (28, 41, 0)))):  # (tile x, tile y, angulo)
    m = escena(p, esc); b = next(i for i in m["instances"] if i["name"] == "EnemySpawner")
    for x, y, ang in puntos: m["instances"].append({**copy.deepcopy(b), "name": "PuntoAparicion", "persistentUuid": U(), "x": x * 32 + 16, "y": y * 32 + 16, "angle": ang, "customSize": False, "initialVariables": []})
cambia_js(p, "// Estado de cada mapa", ("version !== 5", "version !== 6"), ("      version: 5,", "      version: 6,"),
 ("// - Llegada por Portal:", "// - Entrada desde el selector (fase 114): en el primer mapa de una expedicion nueva, un PuntoAparicion al azar (su angulo = hacia donde entra). Queda en runtimeScene.lsEntrada {x, y, angulo} para la cinematica de entrada.\n// - Llegada por Portal:"),
 ("      // Sigue a un enemigo con Id estable", """      // Coloca al jugador en un PuntoAparicion al azar; sin puntos se queda donde esta el Player en el editor
      aparecer: function (scene, player) {
        const l = scene.getObjects("PuntoAparicion"), q = l.length ? l[Math.floor(Math.random() * l.length)] : null;
        if (q) player.setPosition(q.getX(), q.getY());
        return (scene.lsEntrada = { x: player.getX(), y: player.getY(), angulo: q ? q.getAngle() : null });
      },
      // Sigue a un enemigo con Id estable"""),
 ("""    const llegada = E.getChild("Llegada").getAsString();
    if (llegada) {
""", """    const llegada = E.getChild("Llegada").getAsString();
    runtimeScene.getObjects("PuntoAparicion").forEach(function (o) { o.hide(true); });
    if (!llegada && !runtimeScene.lsVisitaPrevia && E.getChild("MapaActual").getAsString() === E.getChild("MapaId").getAsString() && runtimeScene.getObjects("Player").length) LM.aparecer(runtimeScene, runtimeScene.getObjects("Player")[0]);
    if (llegada) {
"""))
guardar(p, ruta); print("Fase 114: puntos de aparicion")
