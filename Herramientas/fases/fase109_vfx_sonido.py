"""Fase 109 (ADR-043, Docs/22 §4): efectos y sonidos centralizados.
- lsFx v1 (Sis_Objetos): todos los efectos por datos en DatosGame.VFX. Sustituye a Sis_Jugador_Polvo (eventos), Config.EfectosEnemigo, Enemigos.<X>.Efectos, el fogonazo y Explosiones.<Id>.Visual/Sonido/Temblor.
- lsSonido v2: distancia al jugador y sin repetir el mismo sonido a la vez. Tambien los disparos.
Uso: python3 -I Herramientas/fases/fase109_vfx_sonido.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame"); C = child(DG, "Config")
quita = lambda v, *ns: v.__setitem__("children", [c for c in v["children"] if c["name"] not in ns])

# ---------- Datos ----------
def fx(Objeto="", **k): return {"Objeto": Objeto, "Animacion": "", "Escala": 1, "Color": "", "ColorFin": "", "Cantidad": 0, "Flujo": 0, "Baja": 0, "Duracion": 0.5, "Z": 6, "Sonido": "", "Temblor": 0, **k}
CHISPA = {"Color": "255;225;130", "ColorFin": "255;110;30"}
setchild(DG, "VFX", {
    "Chispas": fx("SangreImpacto", Cantidad=6, **CHISPA),
    "Explosion": fx("Explosion", Animacion="Generica", Duracion=0.35, Sonido="Explosion", Temblor=0.35),
    "ExplosionPequena": fx("Explosion", Animacion="Generica", Escala=0.55, Duracion=0.35, Sonido="Explosion", Temblor=0.12),
    "Fogonazo": fx("Effect_Arma", Escala=0.5, Duracion=0),
    "ImpactoMetal": fx("SangreImpacto", Cantidad=8, Sonido="GolpeEnemigo", **CHISPA),
    "ImpactoMuro": fx("SangreImpacto", Cantidad=4, Color="190;180;165", ColorFin="90;85;80", Duracion=0.45),
    "MuerteJefe": fx("SangreImpacto", Cantidad=30, Temblor=0.4),
    "MuerteRobot": fx("Explosion", Animacion="Generica", Escala=0.4, Duracion=0.35, Sonido="RobotCae", Temblor=0.08),
    "PolvoPasos": fx("Polvo_Caminar", Flujo=10, Baja=12, Z=4),
    "Sangre": fx("SangreImpacto", Sonido="GolpeEnemigo"),
    "SangreMuerte": fx("SangreImpacto", Cantidad=16)})
setchild(C, "VFX", {"Max": 60, "Distancia": 800, "Disparo": "Fogonazo", "Muro": "ImpactoMuro",
    "Jugador": {"Pasos": "PolvoPasos", "Impacto": "Chispas", "Muerte": "MuerteRobot"}, "Enemigo": {"Pasos": "PolvoPasos", "Impacto": "Sangre", "Muerte": "SangreMuerte"}})
quita(C, "EfectosEnemigo"); quita(child(C, "BarraEnemigo"), "OirDisparo")
for e in child(DG, "Enemigos")["children"]:
    quita(e, "Efectos"); setchild(e, "VFX", {"Impacto": "ImpactoMetal", "Muerte": "MuerteRobot"} if child(child(e, "Combate"), "Tipo")["value"] == "arma" else {})
for j in child(DG, "Jefes")["children"]: setchild(j, "VFX", {"Muerte": "MuerteJefe"})
for x in child(DG, "Explosiones")["children"]: quita(x, "Visual", "Sonido", "Temblor"); setchild(x, "VFX", "ExplosionPequena" if x["name"] == "BalaExplosiva" else "Explosion")
S = child(DG, "Sonidos"); setchild(S, "RobotCae", {**to_py(child(S, "Explosion")), "Volumen": 0.4, "TonoMin": 1.3, "TonoMax": 1.5})
A = child(gvar(p, "ConfigGame"), "Audio"); setchild(A, "Alcance", 900); setchild(A, "Repetir", 0.05)
# Ambiente: chispas en la pared mas cercana a esos puntos (cables rotos); se mueven cambiando X, Y en los datos
def pared(escena, x, y):
    m = next(l for l in p["layouts"] if l["name"] == escena); i = next(i for i in m["instances"] if i["name"] == "Colisiones")
    t = json.loads(next(s for s in i["stringProperties"] if s["name"] == "tilemap")["value"]); r = t["layers"][0]["tiles"]
    s = [(i["x"] + c * 32 + 16, i["y"] + f * 32 + 34) for f in range(len(r) - 1) for c in range(len(r[f])) if r[f][c] != -1 and r[f + 1][c] == -1]
    return min(s, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
for mapa, escena, puntos in (("Mina", "Mapa_Mina", ((1184, 160), (1792, 400), (600, 900))), ("Gasolinera", "Mapa_Gasolinera", ((1312, 380), (700, 500)))):
    setchild(child(child(DG, "Mapas"), mapa), "Ambiente", [{"VFX": "Chispas", "X": x, "Y": y, "Cada": 4} for x, y in (pared(escena, *q) for q in puntos)])

# ---------- Sonido ----------
cambia_js(p, "// Sonidos por datos", ("game.lsSonido.version === 1", "game.lsSonido.version === 2"), ("    version: 1,", "    version: 2,"),
 ('// Uso desde JS: runtimeScene.getGame().lsSonido.tocar(runtimeScene, "Nombre"). Cambiar un sonido = cambiar su Recurso en los datos.', """// Uso desde JS: game.lsSonido.tocar(scene, "Nombre", x, y): con x, y suena segun la distancia al jugador (nada a Audio.Alcance px); sin ellos, a su volumen. Cambiar un sonido = cambiar su Recurso.
// suena(scene, s, x, y): lo mismo con los datos en la mano (disparos). ConfigGame.Audio.Repetir s: el mismo recurso no suena otra vez encima (varios impactos a la vez = uno), salvo que sea mas fuerte."""),
 ("tocar: function (scene, nombre) {", "tocar: function (scene, nombre, x, y) {"),
 ("""      const s = S.getChild(nombre).toJSObject();
      if (!s.Recurso) return;
      const tmin = s.TonoMin || 1, tmax = s.TonoMax || tmin;
      gdjs.evtTools.sound.playSound(scene, s.Recurso, false,
        g.get("ConfigGame").getChild("Audio").getChild("VolumenSFX").getAsNumber() * (s.Volumen === undefined ? 1 : s.Volumen), tmin + Math.random() * (tmax - tmin));
    }""", """      this.suena(scene, S.getChild(nombre).toJSObject(), x, y);
    },
    suena: function (scene, s, x, y) {
      if (!s.Recurso) return;
      const A = game.getVariables().get("ConfigGame").getChild("Audio"), pl = x === undefined ? null : scene.getObjects("Player")[0];
      const vol = (s.Volumen === undefined ? 1 : s.Volumen) * (pl ? 1 - Math.hypot(pl.getCenterXInScene() - x, pl.getCenterYInScene() - y) / A.getChild("Alcance").getAsNumber() : 1); if (!(vol > 0)) return;
      const U = scene.lsSonados || (scene.lsSonados = {}), ahora = scene.getTimeManager().getTimeFromStart() / 1000, u = U[s.Recurso];
      if (u && ahora - u.t < A.getChild("Repetir").getAsNumber() && u.vol >= vol) return;
      U[s.Recurso] = { t: ahora, vol: vol };
      const tmin = s.TonoMin || 1, tmax = s.TonoMax || tmin;
      gdjs.evtTools.sound.playSound(scene, s.Recurso, false, A.getChild("VolumenSFX").getAsNumber() * vol, tmin + Math.random() * (tmax - tmin));
    }"""))

# ---------- lsFx y quien la usa ----------
so = next(x for x in p["externalEvents"] if x["name"] == "Sis_Objetos")["events"]; i = so.index(grupo(p, "Sis_Objetos", "Sonidos por datos"))
nuevo = json.loads(json.dumps(so[i])); nuevo["name"] = "Efectos visuales"; nuevo["events"] = [comentario("Efectos visuales (particulas y sprites) de todo el juego: DatosGame.VFX + game.lsFx. Efecto nuevo = una entrada en los datos."), evento_js(open(os.path.join(AQUI, "fase109_lsfx.js"), encoding="utf-8").read())]
so.insert(i + 1, nuevo)
PO = grupo(p, "Sis_Jugador", "Sis_Jugador_Polvo")
PO["events"] = [comentario("Polvo al andar, correr y rodar (Config.VFX.Jugador.Pasos). Lo dibuja y lo apaga lsFx, igual que el de los enemigos."), evento_js("""// Polvo del jugador (Sis_Jugador, fase 109)
(function (runtimeScene) {
  const F = runtimeScene.getGame().lsFx, pl = runtimeScene.getObjects("Player")[0], est = runtimeScene.getVariables().get("EstadosGame"); if (!F || !pl) return;
  const v = pl.getVariables(), rueda = v.get("Rodar").getChild("Activo").getAsNumber() === 1;
  if (est.getChild("Muerte").getAsNumber() !== 0 || est.getChild("Pausa").getAsNumber() !== 0 || (!rueda && v.get("Movimiento").getChild("EstaMoviendose").getAsNumber() !== 1)) return;
  F.rastro(runtimeScene, pl, F.de(runtimeScene, "").Pasos, rueda || v.get("Sprint").getChild("Activo").getAsNumber() === 1 ? 3 : 1);
})(runtimeScene);""")]
bloque_js(p, "// Efectos de enemigos (Sis_Enemigos")["inlineCode"] = """// Efectos de enemigos (Sis_Enemigos, fases 102 y 109): cuando toca cada uno. Que se ve y suena = lsFx con Config.VFX.Enemigo, Enemigos.<X>.VFX y Jefes.<Id>.VFX {Pasos, Impacto, Muerte}. Va antes de aplicar el dano del fotograma.
(function (runtimeScene) {
  const game = runtimeScene.getGame(), F = game.lsFx, quieto = runtimeScene.getVariables().get("EstadosGame").getChild("Pausa").getAsNumber() === 1; if (!F) return;
  Object.keys(game.getVariables().get("DatosGame").getChild("Enemigos").getAllChildren()).forEach(function (nombre) {
    runtimeScene.getObjects(nombre).forEach(function (e) {
      const v = e.getVariables(), muriendo = v.get("Estado").getChild("Muriendo").getAsNumber() === 1, x = e.getCenterXInScene(), y = e.getCenterYInScene(), pf = e.getBehavior("Pathfinding");
      const f = F.de(runtimeScene, nombre, v.get("Jefe").getAsString());
      if (muriendo) { if (!e.lsMuerto) { e.lsMuerto = true; F.crear(runtimeScene, f.Muerte, x, y); } return; }
      if (v.get("Dano").getChild("Pendiente").getAsNumber() > 0) F.crear(runtimeScene, f.Impacto, x, y);
      if (f.Pasos && !quieto && pf && !pf.destinationReached() && pf.getSpeed() > 5) F.rastro(runtimeScene, e, f.Pasos, pf.getSpeed() / 100);
    });
  });
})(runtimeScene);""".split("\n")
cambia_js(p, "// Supervivencia en expedicion", ("    A.setNumber(Math.max(0, A.getAsNumber() - llega));", """    A.setNumber(Math.max(0, A.getAsNumber() - llega));
    if (game.lsFx) { const q = game.lsFx.de(runtimeScene, ""); game.lsFx.crear(runtimeScene, A.getAsNumber() > 0 ? q.Impacto : q.Muerte, player.getCenterXInScene(), player.getCenterYInScene()); }"""))
cambia_js(p, "// Armas en mano (Sis_Armas", (", desde [x, y] (centro del que dispara), volumen (0-1)}.", ", desde [x, y] (centro del que dispara)}."),
 ("Crea las balas y el fogonazo, suena y da el retroceso.", "Crea las balas y el fogonazo (lsFx), suena segun la distancia (lsSonido) y da el retroceso."),
 ("""        const e = scene.createObject("Effect_Arma"); if (e) { e.setPosition(x, y); e.setAngle(arma.getAngle()); e.setScale(ESCALA_BALA); }
        const vol = o.volumen === undefined ? 1 : o.volumen;
        if (f.Sonido && vol > 0) gdjs.evtTools.sound.playSound(scene, f.Sonido, false, game.getVariables().get("ConfigGame").getChild("Audio").getChild("VolumenSFX").getAsNumber() * f.Volumen * vol, f.TonoMin + Math.random() * Math.max(0, f.TonoMax - f.TonoMin));
""", """        efecto(scene, "Disparo", x, y, arma.getAngle());
        if (game.lsSonido) game.lsSonido.suena(scene, { Recurso: f.Sonido, Volumen: f.Volumen, TonoMin: f.TonoMin, TonoMax: f.TonoMax }, x, y);
"""),
 ("    const A = game.lsArmas = {", """    const efecto = function (scene, cual, x, y, ang) { if (game.lsFx) game.lsFx.crear(scene, D().getChild("Config").getChild("VFX").getChild(cual).getAsString(), x, y, ang); };
    const A = game.lsArmas = {"""),
 ('if (v.get("ExplosionPropia").getAsString()) X.proyectil(scene, b);', 'if (v.get("ExplosionPropia").getAsString()) X.proyectil(scene, b); else if (!dado) efecto(scene, "Muro", b.getX(), b.getY());'))
D_ = grupo(p, "Sis_Armas", "Sis_Armas_Disparo")["events"]; k = next(i for i, e in enumerate(D_) if "Effect_Arma" in json.dumps(e)); assert "comment" in D_[k - 1]; del D_[k - 1:k + 1] # el fogonazo lo borra lsFx
cambia_js(p, "// Explosivos (Sis_Armas", ("game.lsExplosivos.version !== 3", "game.lsExplosivos.version !== 4"), ("      version: 3,", "      version: 4,"),
 ("Temblor s, Sonido (DatosGame.Sonidos), Visual {Objeto, Animacion, Escala, Duracion s}}", "VFX (DatosGame.VFX: lo que se ve, suena y tiembla)}"),
 ("//   crea el visual (runtimeScene.lsExplosiones, se borra a los Visual.Duracion s), suena, tiembla y aplica su Efecto.", "//   crea su VFX (lsFx) y aplica su Efecto."),
 ("        const v = d.Visual || {};\n", ""), ("""        const vivas = scene.lsExplosiones || (scene.lsExplosiones = []);
        const o = v.Objeto && vivas.length < 16 ? scene.createObject(v.Objeto) : null; // tope de visuales vivos (como Astraflare); el dano se aplica igual
        if (o) {
          if (v.Animacion) o.setAnimationName(v.Animacion);
          if (v.Escala) o.setScale(v.Escala);
          o.setZOrder(6); o.setPosition(x - o.getWidth() / 2, y - o.getHeight() / 2);
          vivas.push({ o: o, t: v.Duracion || 0.5 });
        }
        const ahora = scene.getTimeManager().getTimeFromStart();
        if (d.Sonido && game.lsSonido && !(ahora - (scene.lsUltimaExplosion || -1e9) < 80)) { scene.lsUltimaExplosion = ahora; game.lsSonido.tocar(scene, d.Sonido); } // varias a la vez = un sonido
        const pl = scene.getObjects("Player")[0];
        if (pl && d.Temblor > 0) { const T = pl.getVariables().get("Armas").getChild("Temblor"); T.setNumber(Math.max(T.getAsNumber(), d.Temblor)); } // lo hace el evento de temblor de las armas
""", "        if (game.lsFx) game.lsFx.crear(scene, d.VFX, x, y);\n"),
 ("\n        scene.lsExplosiones = (scene.lsExplosiones || []).filter(function (v) { v.t -= dt; if (v.t > 0) return true; v.o.deleteFromScene(); return false; });", ""))
for l in p["layouts"]: l["instances"] = [i for i in l["instances"] if i["name"] != "Polvo_Caminar"] # lo crea lsFx
s = json.dumps(p["externalEvents"], ensure_ascii=False)
for viejo in ("EfectosEnemigo", "lsExplosiones", "OirDisparo", "volumen:", "Visual."): assert viejo not in s, viejo
guardar(p, ruta); print("fase 109 lista")
