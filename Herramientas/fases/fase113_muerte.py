"""Fase 113 (ADR-047): muerte del jugador por fases, con datos y lista para revivir.
  EstadosGame.Muerte: 0 vivo · 1 caido (se puede revivir) · 2 muerto (Sis_Expedicion cierra la run) · 3 resumen · 4 saliendo.
  DatosGame.Config.Muerte {Caido s, Resumen s, Zoom, Revivir {Integridad 0-1, Inmune s}}. Caido 0 = como antes (muere al momento).
  Revivir: poner Player.Estado.Revivir = 1 (un objeto, un companero, un evento) mientras esta caido.
Uso: python3 -I Herramientas/fases/fase113_muerte.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta); DG = gvar(p, "DatosGame")
setchild(child(DG, "Config"), "Muerte", {"Caido": 0, "Resumen": 10, "Zoom": 10, "Revivir": {"Integridad": 0.4, "Inmune": 2}})
for l in p["layouts"]:  # Mundo.Muerte.TiempoStats pasa a Config.Muerte.Resumen
    l["variables"] = [v for v in l["variables"] if v["name"] != "Mundo"]
pl = next(o for o in p["objects"] if o["name"] == "Player"); setchild(next(v for v in pl["variables"] if v["name"] == "Estado"), "Revivir", 0)

G = grupo(p, "Sis_Jugador_Mapa", "Sis_Jugador_Muerte"); caer, mostrar, crt, salir, cierre = [e for e in G["events"] if e["type"].endswith("Standard")]
M = lambda op, v: instr("NumberVariable", "EstadosGame.Muerte", op, v)
pon = lambda v: instr("SetNumberVariable", "EstadosGame.Muerte", "=", v)
C = lambda k: "GlobalVariable(DatosGame.Config.Muerte.%s)" % k
una = instr("BuiltinCommonInstructions::Once"); reloj = instr("ResetTimer", "", '"Muerte"')
tipo = lambda e, t, lista="conditions": next(i for i in e[lista] if i["type"]["value"] == t)
cambia = lambda e, viejas, nuevas: e.__setitem__("conditions", nuevas + [i for i in e["conditions"] if i["parameters"][:1] != ["EstadosGame.Muerte"] and i["type"]["value"] not in viejas])

caer["actions"].append(reloj); tipo(caer, "Tween::TweenCameraZoom2", "actions")["parameters"][-1] = C("Zoom")
hud = json.loads(json.dumps(tipo(caer, "Tween::TweenBehavior::AddObjectOpacityTween3", "actions"))); hud["parameters"][4] = "255"
revivir = evento([M("=", "1"), instr("NumberObjectVariable", "Player", "Estado.Revivir", "=", "1")],
    [pon("0"), instr("SetNumberObjectVariable", "Player", "Estado.Actual", "=", "0"), instr("SetStringVariable", "EstadosGame.Flujo.Solicitud", "=", '"Revivir"'), hud])
tarde = evento([instr("NumberObjectVariable", "Player", "Estado.Revivir", "=", "1"), M(">", "1")], [instr("SetNumberObjectVariable", "Player", "Estado.Revivir", "=", "0")])
morir = evento([M("=", "1"), instr("CompareTimer", "", '"Muerte"', ">=", C("Caido"))], [pon("2")])
cambia(mostrar, (), [M("=", "2"), instr("StringVariable", "Expedicion.Estado", "=", '"Terminada"')])
mostrar["actions"] = [i for i in mostrar["actions"] if i["type"]["value"] not in ("SetNumberVariable", "ResetTimer")] + [pon("3"), reloj]
cambia(crt, ("CompareTimer", "BuiltinCommonInstructions::Once"), [M("=", "3"), instr("CompareTimer", "", '"Muerte"', ">=", C("Resumen"))]); crt["actions"].insert(0, pon("4"))
for i in crt["actions"]:
    if i["type"]["value"] == "SetLayerEffectParameter": i["parameters"][2] = '"CTR"'  # el efecto se llama CTR: con "CRT" no hacia nada
cambia(salir, (), [M("=", "4")])
F = lambda n, texto, *es: grupo_nuevo(n, [comentario(texto), *es])
G["events"] = [comentario("MUERTE DEL JUGADOR (fase 113). EstadosGame.Muerte = fase: 0 vivo, 1 caido, 2 muerto, 3 resumen, 4 saliendo. Tiempos y zoom en DatosGame.Config.Muerte. El resto del juego solo mira si es 0 o no; Sis_Expedicion cierra la run (pierdes el botin) desde la fase 2."),
    F("Muerte_1_Caer", "0 -> 1. Integridad a 0: animacion, sonido, HUD fuera y camara encima. Aun no se pierde nada.", caer),
    F("Muerte_2_Caido", "1 -> 0 si alguien pone Player.Estado.Revivir = 1 (supervivencia.js devuelve Config.Muerte.Revivir.Integridad de la maxima, quita los estados y da Inmune s). 1 -> 2 a los Config.Muerte.Caido s (0 = al momento).", revivir, morir, tarde),
    F("Muerte_3_Resumen", "2 -> 3. Con la expedicion ya cerrada y la animacion terminada, el resumen (Expedicion.Resultado).", mostrar),
    F("Muerte_4_Salir", "3 -> 4 a los Config.Muerte.Resumen s: apagon de TV y vuelta al Santuario.", crt, salir, cierre)]

J = grupo(p, "Sis_EstadosGame", "1) Flujo de partida (EstadosGame.Flujo)")["events"]
i = next(i for i, e in enumerate(J) if e.get("comment", "").startswith("Muerte (la secuencia"))
J[0]["comment"] = J[0]["comment"].replace('"Continuar" | "Muerte"', '"Continuar" | "Muerte" | "Revivir"')
J[i]["comment"] = "Muerte y vuelta a la vida (la secuencia vive en Sis_Jugador_Muerte: EstadosGame.Muerte 0-4)"
J.insert(i + 2, evento([instr("StringVariable", "EstadosGame.Flujo.Estado", "=", '"Muerte"'), instr("StringVariable", "EstadosGame.Flujo.Solicitud", "=", '"Revivir"')],
    [instr("SetStringVariable", "EstadosGame.Flujo.Estado", "=", '"Jugando"'), instr("SetStringVariable", "EstadosGame.Flujo.Solicitud", "=", '""')]))

cambia_js(p, "// Supervivencia en expedicion", ("// 3b) Arrojadizos", "// 1b) Revivir (fase 113): Player.Estado.Revivir = 1; los eventos de Muerte_2_Caido ya lo han puesto en pie (EstadosGame.Muerte 0) y aqui vuelve su integridad.\n// 3b) Arrojadizos"),
 ("  // ---------- Dano ----------\n", """  // ---------- Revivir ----------
  const RV = pv.get("Estado").getChild("Revivir");
  if (RV.getAsNumber() === 1 && est.getChild("Muerte").getAsNumber() === 0) {
    RV.setNumber(0);
    if (A.getAsNumber() <= 0) {
      const q = DG.getChild("Config").getChild("Muerte").getChild("Revivir").toJSObject();
      A.setNumber(Math.max(1, Math.round(R.maxima(E, ES.getAsNumber()) * q.Integridad))); EV.fromJSObject({});
      pv.get("Dano").getChild("Pendiente").setNumber(0); pv.get("Dano").getChild("Fuente").setString(""); runtimeScene.lsGracia = q.Inmune;
    }
  }

  // ---------- Dano ----------
"""))
cambia_js(p, "// Sis_Expedicion (escena de mapa", ('  const muerto = estados.getChild("Muerte").getAsNumber() >= 1;', '  const caido = estados.getChild("Muerte").getAsNumber() >= 1, muerto = estados.getChild("Muerte").getAsNumber() >= 2; // caido (1) aun se puede revivir: la run sigue abierta (fase 113)'),
 ("if (!enCurso || pausa || muerto) return;\n\n  // ---------- Extraccion", "if (!enCurso || pausa || caido) return;\n\n  // ---------- Extraccion"))
guardar(p, ruta); print("Fase 113: muerte por fases")
