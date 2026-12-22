"""Crea un enemigo nuevo como variante de uno existente (mismo dibujo y comportamientos; stats por datos).
Uso:  python nuevo_enemigo.py proyecto.json salida.json Nombre Base '{"Stats": {"Vida": 40}, "Config": {"Color": "255;200;0", "Escala": 1.1}}'
- Copia el objeto Base -> Nombre (grupo Enemys, misma carpeta, animacion de Cuerpo).
- DatosGame.Enemigos.Nombre = datos de Base + lo que pases por categorias: Config, Stats, Equipo, Combate, IA, Loot, VFX (Docs/22 §2).
  Robot nuevo = Base RobotGuardia (o Asalto / Escopeta) cambiando Equipo (sus claves son los huecos que se ven al registrarlo; "" = vacio), IA.Tactica y Loot.
Despues: colocalo en un mapa (instancia con variable Colocacion {Mirada, Arma, Id, Ruta}) o ponlo como Tipo de un EnemySpawner.
Para otro dibujo: cambia las animaciones del objeto nuevo en GDevelop (idle, walk, attack, death, spawn)."""
import sys, os, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
src, dst, nombre, base = sys.argv[1:5]
extra = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
p = cargar(src)
G = {o["name"]: o for o in p["objects"]}
assert base in G, "no existe el objeto " + base
assert nombre not in G, "ya existe un objeto " + nombre
en = child(gvar(p, "DatosGame"), "Enemigos")
assert child(en, base), "sin datos en DatosGame.Enemigos." + base
o = copy.deepcopy(G[base]); o["name"] = nombre; nuevos_uuid(o); p["objects"].append(o)
next(g for g in p["objectsGroups"] if g["name"] == "Enemys")["objects"].append({"name": nombre})
(carpeta_de(p["objectsFolderStructure"], base) or p["objectsFolderStructure"])["children"].append({"objectName": nombre})
cu = G.get("Cuerpo")
if cu:
    an = next((a for a in cu["animations"] if a["name"] == base), None) or next(a for a in cu["animations"] if a["name"] == "Skorn")
    an = copy.deepcopy(an); an["name"] = nombre; cu["animations"].append(an)
datos = mezclar(to_py(child(en, base)), extra)
if "Nombre" not in extra.get("Config", {}) and datos["Config"]["Etiqueta"]: datos["Config"]["Nombre"] = nombre
setchild(en, nombre, datos)
guardar(p, dst)
print("Enemigo %s (de %s): %s" % (nombre, base, json.dumps({c: datos[c] for c in ("Config", "Stats")}, ensure_ascii=False)))
