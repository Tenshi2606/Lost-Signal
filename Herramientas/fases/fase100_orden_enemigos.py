"""Fase 100: Sis_Enemigos ordenado en 11 grupos planos con el nombre de lo que hacen. El orden de ejecucion NO cambia.
Quitado: evento que escribia Mapa.Temp.UltimaPosX/Y (nadie lo leia) y sus variables, y el temporizador ActualizarPath (era de la IA vieja).
Uso: python3 -I Herramientas/fases/fase100_orden_enemigos.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, copy, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
hoja = next(x for x in p["externalEvents"] if x["name"] == "Sis_Enemigos")
def todos(evs):
    for e in evs: yield e; yield from todos(e.get("events", []))
def grupo(n): return next(e for e in todos(hoja["events"]) if e["type"].endswith("::Group") and e["name"] == n)
def tipo(e): return e["type"].split("::")[-1]
def cuerpo(n): return grupo(n)["events"]
antes = [json.dumps(e, sort_keys=True) for e in todos(hoja["events"]) if tipo(e) not in ("Group", "Comment")]
MOLDE = grupo("Combate"); comentario = next(e for e in hoja["events"] if tipo(e) == "Comment")
def nota(t): c = copy.deepcopy(comentario); c["comment"] = t; return c
def G(nombre, texto, *partes):
    g = copy.deepcopy({k: v for k, v in MOLDE.items() if k != "events"}); g["name"] = nombre; g["events"] = [nota(texto)] + [e for q in partes for e in q]; return g
def sin_primera_nota(evs): return evs[1:] if evs and tipo(evs[0]) == "Comment" else evs
def cab(e): return (e.get("inlineCode") or [""])[0]
ia = [e for e in cuerpo("IA enemigos (deteccion y movimiento)") if tipo(e) != "Comment"]
assert [cab(e).split(" (")[0] for e in ia] == ["// Navegacion de enemigos", "// IA de enemigos", "// Estado de combate", "// Ataque a distancia"], [cab(e) for e in ia]
aparicion = cuerpo("Aparicion de enemigos"); ini = next(e for e in aparicion if tipo(e) == "ForEach")
ini["actions"] = [a for a in ini["actions"] if "ActualizarPath" not in json.dumps(a)]
continuos = [e for e in cuerpo("Sistemas Continuos") if tipo(e) != "Comment"]; assert len(continuos) == 1 and "UltimaPosX" in json.dumps(continuos[0])
hoja["events"] = [
    nota("Sis_Enemigos: todo lo que hace un enemigo, en el orden en que ocurre cada fotograma. Vale para cualquier objeto del grupo Enemys con datos en DatosGame.Enemigos: un tipo nuevo no toca estos eventos (CLAUDE.md 2b). Una capacidad nueva (p. ej. usar un arma) = un grupo nuevo junto a los de ataque, que actua cuando IA.Ataca = 1."),
    G("Sis_Enemigos_DanoRecibido", "Dano a enemigos centralizado: toda fuente suma a Enemys.Dano.Pendiente y pone Dano.Tipo (color del numero). Aqui se aplica una vez por fotograma.", sin_primera_nota(cuerpo("Sis_Combate_AplicarDano"))),
    G("Sis_Enemigos_Aparecer", "Mientras dura la animacion de aparecer el enemigo no actua; al terminar queda libre.", sin_primera_nota(cuerpo("Sistema Spawn Animacion"))),
    G("Sis_Enemigos_AtaqueMelee", "Golpe cuerpo a cuerpo (Basico.TipoAtaque = melee). Estado.EstadoAtaque: 0 libre, 1 prepara, 2 golpea (HitboxEnemys), 3 espera su cadencia.", cuerpo("Sistema Melee Enemys")),
    G("Sis_Enemigos_Animacion", "Animacion segun el estado (datos en DatosGame.Animaciones).", sin_primera_nota(cuerpo("Maquina estados centralizada"))),
    G("Sis_Enemigos_Muerte", "Sin vida: Muriendo, suma la baja, deja su Cuerpo con botin y se borra al acabar la animacion.", cuerpo("Muerte Enemys")),
    G("Sis_Enemigos_Navegacion", "lsNav: obstaculos, rutas, movimiento y separacion segun el tamano de cada enemigo. Unico sitio que llama al Pathfinding.", ia[:1]),
    G("Sis_Enemigos_IA", "lsIA: percepcion y comportamiento (guardia, alerta, persigue, busca, investiga, vuelve). Despues, lsCombate: el jugador esta en combate?", ia[1:3]),
    G("Sis_Enemigos_AtaqueDistancia", "Disparo (Basico.TipoAtaque = distancia, bloque Disparo).", ia[3:]),
    G("Sis_Enemigos_Colisiones", "Lo que el muro empuja y el roce con el jugador. La separacion entre enemigos la hace lsNav al elegir destino.", cuerpo("Colision Enemys")),
    G("Sis_Enemigos_Preparar", "De donde salen: colocados a mano en el editor o por zona. lsEnemigos.preparar les pone los datos de su tipo.", sin_primera_nota(aparicion)),
    G("Sis_Enemigos_BalasJugador", "Balas del jugador contra enemigos y muros, e impactos.", cuerpo("Dano Armas General"), cuerpo("Limpieza de impactos"), cuerpo("Colision Balas")),
]
despues = [json.dumps(e, sort_keys=True) for e in todos(hoja["events"]) if tipo(e) not in ("Group", "Comment")]
quitado = [e for e in antes if e not in despues]
assert [e for e in antes if e in despues] == [e for e in despues if e in antes] and len(antes) - len(despues) == 1 and len(quitado) == 2, (len(antes), len(despues), len(quitado))  # mismo orden; fuera uno y retocado otro
def limpia(vs):
    for v in vs:
        if v.get("children"): v["children"] = [c for c in v["children"] if c.get("name") not in ("UltimaPosX", "UltimaPosY")]; limpia(v["children"])
limpia(p["variables"]); [limpia(l["variables"]) for l in p["layouts"]]
NOMBRES = {"Sis_Combate_AplicarDano": "Sis_Enemigos_DanoRecibido", "Sistema Spawn Animacion": "Sis_Enemigos_Aparecer", "Muerte Enemys": "Sis_Enemigos_Muerte", "Sistema Melee Enemys": "Sis_Enemigos_AtaqueMelee", "Sis_Combate_Enemigos": "Sis_Enemigos"}
def renombra(t):  # solo comentarios de los bloques JS
    for a, b in NOMBRES.items(): t = t.replace(a, b)
    return t
for x in p["externalEvents"]:
    for e in todos(x["events"]):
        if tipo(e) == "Comment": e["comment"] = renombra(e["comment"])
        elif e.get("inlineCode"): e["inlineCode"] = [l if "//" not in l else l[:l.index("//")] + renombra(l[l.index("//"):]) for l in e["inlineCode"]]
assert "UltimaPosX" not in json.dumps(p) and "ActualizarPath" not in json.dumps(p)
guardar(p, ruta)
print("fase 100: Sis_Enemigos en %d grupos, %d eventos sin contar notas" % (len(hoja["events"]) - 1, len(despues)))
