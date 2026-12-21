"""Fase 92 (J1 de Docs/18): reglas de accion del jugador.
- DatosGame.Config.Jugador.Acciones.<Id> {Entradas, ImpedidaPor, Cancela} para Rodar, Disparar, Recargar, Tratar y Dano.
- lsMovimiento v4: activas/accion/puede/cancela (estado = variables que ya existen; dos activas incompatibles = "Conflicto" con aviso en consola).
  entrada() apaga las entradas de lo que no puede empezar y cancela lo que choca; la recarga automatica pasa por ahi (se borra su evento de Sis_Armas).
- La llamada a entrada() pasa al final de Sis_Input (grupo nuevo «Acciones del jugador»): antes iba antes del tactil y el boton Rodar tactil nunca llegaba.
- supervivencia.js: el dano corta lo de Acciones.Dano.Cancela (hoy Tratar, como antes); el corte por disparar sale de la tabla.
- Sis_Inventario: soltar un tratamiento sobre el robot respeta puede("Tratar") (texto Jugador.Ocupado).
Uso: python3 Herramientas/fases/fase92_j1_acciones.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def bloque(marca):
    c = [b for x in p["externalEvents"] for b in todos(x["events"]) if "inlineCode" in b and marca in "\n".join(b["inlineCode"])]; assert len(c) == 1, (marca, len(c)); return c[0]
def edita(marca, pares):
    b = bloque(marca); t = "\n".join(b["inlineCode"])
    for v, n in pares: assert t.count(v) == 1, (v[:70], t.count(v)); t = t.replace(v, n)
    b["inlineCode"] = t.split("\n")

# 1) lsMovimiento v4
mov = bloque("// Movimiento (Sis_Jugador_Control"); assert "version: 3," in "\n".join(mov["inlineCode"]), "ya aplicada"
mov["inlineCode"] = open(os.path.join(os.path.dirname(__file__), "fase92_lsmovimiento.js"), encoding="utf-8").read().rstrip("\n").split("\n")

# 2) Sis_Input: la llamada a entrada() al final
SI = ext("Sis_Input")["events"]
js = bloque("// Rodar (ADR-035): despues de leer las teclas")
SI[0]["events"].remove(js)
js["inlineCode"] = ["// Reglas de accion y rodar (lsMovimiento.entrada, ADR-035 y fase 92): al final de Sis_Input (tras teclas, tactil y transicion) y antes de que nadie lea Input.*; lsMovimiento vive en Sis_Jugador.",
                    "(function (runtimeScene) { const M = runtimeScene.getGame().lsMovimiento; if (M) M.entrada(runtimeScene); })(runtimeScene);"]
grupo = {k: v for k, v in SI[2].items() if k != "events"}; grupo["name"] = "Acciones del jugador"
grupo["events"] = [{"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0},
                    "comment": "Acciones del jugador (fase 92): rodar y reglas de DatosGame.Config.Jugador.Acciones (lsMovimiento.entrada). Va la ultima: ve tambien lo que ponen el tactil y la transicion."}, js]
SI.append(grupo)

# 3) Sis_Armas: la recarga automatica pasa a lsMovimiento.entrada (Input.Recargar)
auto = [(par, e) for par in todos(ext("Sis_Armas")["events"]) for e in par.get("events", []) if e.get("conditions") and e["conditions"][0]["parameters"] == ["Expedicion.ArmaActual.Cargador", "=", "0"] and any(c["parameters"][1:2] == ["Armas.Recarga.Recargando"] for c in e["conditions"])]
assert len(auto) == 1; auto[0][0]["events"].remove(auto[0][1])

# 4) supervivencia.js
edita("// Supervivencia en expedicion", [
 ("    if (usando.getAsNumber() === 1) { parar(); L.aviso(runtimeScene, tx(\"Interrumpido\"), 1.5); }",
  "    const M = game.lsMovimiento, cort = M ? M.cancela(runtimeScene, \"Dano\") : (usando.getAsNumber() === 1 ? (parar(), [\"Tratar\"]) : []); // Config.Jugador.Acciones.Dano.Cancela\n    if (cort.indexOf(\"Tratar\") >= 0) L.aviso(runtimeScene, tx(\"Interrumpido\"), 1.5);"),
 (" || pv.get(\"Sprint\").getChild(\"Activo\").getAsNumber() === 1 || inp.getChild(\"Disparo\").getAsNumber() === 1) { parar(); return; }",
  " || pv.get(\"Sprint\").getChild(\"Activo\").getAsNumber() === 1) { parar(); return; } // disparar lo corta por Acciones.Disparar.Cancela (lsMovimiento.entrada)"),
 ("Correr, disparar o recibir dano lo corta y el objeto NO se gasta.", "Correr, disparar o recibir dano lo corta (estos dos por Config.Jugador.Acciones) y el objeto NO se gasta."),
])
# 5) Sis_Inventario: soltar sobre el robot
edita("const reparar = function (d) {", [
 ("    if (aviso) { L.aviso(runtimeScene, TJ.getChild(aviso).getAsString(), 2); return; }\n    const Cu = player",
  "    else if (game.lsMovimiento && !game.lsMovimiento.puede(runtimeScene, \"Tratar\")) aviso = \"Ocupado\"; // Config.Jugador.Acciones.Tratar.ImpedidaPor\n    if (aviso) { L.aviso(runtimeScene, TJ.getChild(aviso).getAsString(), 2); return; }\n    const Cu = player"),
])

# 6) datos
DG = gvar(p, "DatosGame"); J = child(child(DG, "Config"), "Jugador")
setchild(J, "Acciones", {
 "Rodar": {"Entradas": ["Rodar"], "ImpedidaPor": ["Tratar", "Muerto"], "Cancela": ["Recargar"]},
 "Disparar": {"Entradas": ["Disparo", "DisparoSoltar"], "ImpedidaPor": ["Rodar", "Recargar", "Muerto"], "Cancela": ["Tratar"]},
 "Recargar": {"Entradas": ["Recargar"], "ImpedidaPor": ["Rodar", "Tratar", "Muerto"], "Cancela": []},
 "Tratar": {"Entradas": ["Curar"], "ImpedidaPor": ["Rodar", "Recargar", "Muerto"], "Cancela": []},
 "Dano": {"Entradas": [], "ImpedidaPor": [], "Cancela": ["Tratar"]}})
TX = child(DG, "Textos"); EN = child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos")
setchild(child(TX, "Jugador"), "Ocupado", "Ahora no puedes (rodando o recargando)")
setchild(child(EN, "Jugador"), "Ocupado", "Not now (rolling or reloading)")
guardar_validado(p, ruta); print("fase 92 aplicada")
