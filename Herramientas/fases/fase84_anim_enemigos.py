"""Fase 84: maquina de estados de animacion para enemigos y muerte del jugador (continua la fase 81).
- lsAnim v2: enemigo(escena, objeto, nombre) elige el estado (Muerte > Aparecer > Atacar > Herido > Caminar/Idle) y aplica su animacion por datos
  (DatosGame.Animaciones.<Objeto|Enemigo>.Estados.<Estado> {Anim, Alt}); escribe Estado.AnimAnterior con el codigo del estado (4 = Muerte, lo usa «Muerte Enemys»).
- Sis_Enemigos: un bloque JS sustituye a los 4 eventos con animaciones escritas a mano («Maquina estados centralizada») y al SetName "spawn" suelto.
  Herido (golpe recibido = baja la vida) solo se usa si su animacion esta dibujada: Estados.Herido.Anim + Duracion (s). Sin ella no cambia nada.
- Muerte del jugador (Sis_Jugador_Mapa): la animacion sale de Animaciones.Player.Estados.Muerte.Anim.
Uso: python3 Herramientas/fases/fase84_anim_enemigos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
def bloques(evs):
    for e in evs:
        if "inlineCode" in e: yield e
        yield from bloques(e.get("events", []))
TODOS = [b for ex in p["externalEvents"] for b in bloques(ex["events"])]
def parchea(marca, *pares):
    cand = [b for b in TODOS if marca in "\n".join(b["inlineCode"])]
    assert len(cand) == 1, (marca, len(cand))
    t = "\n".join(cand[0]["inlineCode"])
    for viejo, nuevo in pares:
        assert t.count(viejo) == 1, (marca, viejo[:70], t.count(viejo)); t = t.replace(viejo, nuevo)
    cand[0]["inlineCode"] = t.split("\n")
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def busca(evs, nombre):
    for e in evs:
        if e.get("name") == nombre: return e
        r = busca(e.get("events", []), nombre)
        if r: return r

ENEMIGO = r'''      // Enemigos (fase 84): el estado sale de las variables que ya existen y la animacion de los datos. Herido = bajo la vida (si su animacion esta dibujada).
      CODIGOS: { Idle: 0, Caminar: 1, Atacar: 2, Aparecer: 3, Muerte: 4, Herido: 5 },
      enemigo: function (scene, o, nombre) {
        const v = o.getVariables(), Es = v.get("Estado"), n = function (k) { return Es.getChild(k).getAsNumber(); }, A = game.lsAnim;
        const ahora = scene.getTimeManager().getTimeFromStart() / 1000, vida = v.get("Stats").getChild("VidaActual").getAsNumber();
        const dur = ((A.estados(nombre).Herido) || {}).Duracion || 0.25;
        if (o.lsAnimVida !== undefined && vida < o.lsAnimVida && vida > 0) o.lsHerido = ahora + dur;
        o.lsAnimVida = vida;
        let estado;
        if (n("Muriendo") === 1) estado = "Muerte";
        else if (n("SpawnAnimacion") === 1) estado = "Aparecer";
        else if (n("Inicializado") !== 1) return "";
        else if (n("EstadoAtaque") >= 1) estado = "Atacar";
        else if (o.lsHerido > ahora && A.resolver(nombre, "Herido")) estado = "Herido";
        else { const pf = o.getBehavior("Pathfinding"); estado = pf && pf.getSpeed() > 1 ? "Caminar" : "Idle"; }
        A.aplicar(o, nombre, estado); Es.getChild("AnimAnterior").setNumber(A.CODIGOS[estado]);
        return estado;
      },
'''
parchea("// Animaciones (Sis_Jugador_Control, fase 81)",
        ("game.lsAnim.version !== 1", "game.lsAnim.version !== 2"), ("      version: 1,", "      version: 2,"),
        ("      aplicar: function (o, objeto, estado) {", ENEMIGO + "      aplicar: function (o, objeto, estado) {"))

JS_ENEMIGOS = ['// Animacion de enemigos (Sis_Combate_Enemigos, fase 84): maquina de estados por datos. Cada fotograma game.lsAnim.enemigo elige el estado de cada enemigo',
  '// (Muerte > Aparecer > Atacar > Herido > Caminar/Idle) y aplica su animacion: DatosGame.Animaciones.<Objeto|Enemigo>.Estados.<Estado> {Anim, Alt}.',
  '// Escribe Estado.AnimAnterior con el codigo del estado (4 = Muerte: «Muerte Enemys» borra al enemigo cuando acaba esa animacion).',
  '(function (runtimeScene) {',
  '  const game = runtimeScene.getGame(), A = game.lsAnim, E = game.lsEnemigos;',
  '  if (!A || !A.enemigo || !E) return; // lsAnim lo crea Sis_Jugador (antes)',
  '  E.nombres().forEach(function (n) { runtimeScene.getObjects(n).forEach(function (o) { A.enemigo(runtimeScene, o, n); }); });',
  '})(runtimeScene);']
maq = busca(ext("Sis_Enemigos")["events"], "Maquina estados centralizada")
i = next(k for k, e in enumerate(maq["events"]) if e["type"].endswith("ForEach"))
maq["events"][i] = {"type": "BuiltinCommonInstructions::JsCode", "inlineCode": JS_ENEMIGOS, "parameterObjects": "", "useStrict": True, "eventsSheetExpanded": False}
maq["events"][i - 1]["comment"] = "Estado de animacion de cada enemigo (datos en DatosGame.Animaciones; ver el bloque JS)"
sp = busca(ext("Sis_Enemigos")["events"], "Sistema Spawn Animacion"); fe = next(e for e in sp["events"] if e["type"].endswith("ForEach"))
k = next(k for k, e in enumerate(fe["events"]) if any(a["type"]["value"].endswith("SetName") for a in e.get("actions", [])))
assert fe["events"][k - 1]["type"].endswith("Comment")
del fe["events"][k - 1:k + 1]   # el comentario y el SetName "spawn": ahora lo hace la maquina (estado Aparecer)

mu = busca(ext("Sis_Jugador_Mapa")["events"], "Muerte y cambio de escena"); n = 0
for e in mu["events"]:
    for a in e.get("actions", []):
        if a["type"]["value"].endswith("SetName") and a["parameters"] == ["Player", "Animation", "=", '"death"']:
            a["parameters"][3] = "GlobalVariableString(DatosGame.Animaciones.Player.Estados.Muerte.Anim)"; n += 1
assert n == 1

DG = gvar(p, "DatosGame"); H = child(child(child(child(child(DG, "Animaciones"), "Enemigo"), "Estados"), "Herido"), "Alt")
H["value"] = ""
hd = child(child(child(child(DG, "Animaciones"), "Enemigo"), "Estados"), "Herido"); setchild(hd, "Duracion", 0.25)
guardar_validado(p, ruta); print("fase 84 aplicada")
