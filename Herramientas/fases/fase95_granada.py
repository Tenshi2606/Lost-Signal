"""Fase 95 (Docs/19 §3): explosiones por datos (lsExplosivos) y granada de fragmentacion.
- lsExplosivos v1 en Sis_Armas (grupo nuevo «Sis_Armas_Explosivos»): lanzar / paso / explotar / EFECTOS. Dano a enemigos solo por lsEnemigos.danar; muros por lsEnemigos.despejado.
- DatosGame.Explosiones.Fragmentacion, Items.Granada (Tipo nuevo "arrojadizo"), Sonidos.Explosion, Config.Jugador.Acciones.Lanzar.
- Objetos globales Arrojadizo (granada en vuelo; placeholder projectil.png) y Explosion (animacion Generica con los fotogramas que se pasen).
- Uso rapido: E con la granada elegida la lanza hacia donde apuntas (supervivencia.js); Tipo arrojadizo en UsoRapido, tienda (Municion), almacen, peso y color.
- Se consigue: Armero (60 cr), Contenedor_Armas y Enemigo_Fuerte.
Uso: python3 Herramientas/fases/fase95_granada.py Lost_Signal_Extraction.json [fotograma1.png fotograma2.png ...]   (cerrar GDevelop antes; sin fotogramas usa el placeholder «Choque de bala»)"""
import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; FRAMES = sys.argv[2:]; p = cargar(ruta)
assert not any(o["name"] == "Explosion" for o in p["objects"]), "ya aplicada"
def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get("events", []))
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)

# ---------- objetos ----------
bala = next(o for o in p["objects"] if o["name"] == "Bala")
def sprite(nombre, anims):
    o = copy.deepcopy(bala); nuevos_uuid(o); o["name"] = nombre; o["variables"] = []; o["effects"] = []; o["behaviors"] = []
    base = bala["animations"][0]
    o["animations"] = []
    for an, imgs, tbf, loop in anims:
        a = copy.deepcopy(base); a["name"] = an; d = a["directions"][0]; d["timeBetweenFrames"] = tbf; d["looping"] = loop
        s0 = d["sprites"][0]; d["sprites"] = []
        for im in imgs:
            s = copy.deepcopy(s0); s["image"] = im; s["hasCustomCollisionMask"] = False; s["customCollisionMask"] = []
            s["originPoint"] = {"name": "origine", "x": 0, "y": 0}; s["centerPoint"] = {"automatic": True, "name": "centre", "x": 0, "y": 0}
            d["sprites"].append(s)
        o["animations"].append(a)
    p["objects"].append(o)
recursos = {r["name"] for r in p["resources"]["resources"]}
for f in FRAMES:
    if f not in recursos: p["resources"]["resources"].append({"file": f, "kind": "image", "metadata": "{\"extension\":\".png\"}", "name": f, "smoothed": False, "userAdded": True}); recursos.add(f)
frames = FRAMES or ["Choque de bala"]
TBF = 0.07
sprite("Arrojadizo", [("Granada", ["projectil.png"], 0.08, False)])
sprite("Explosion", [("Generica", frames, TBF, False)])
def carpeta(n, nombre):
    if n.get("folderName") == nombre: return n
    for c in n.get("children", []):
        if "folderName" in c:
            r = carpeta(c, nombre)
            if r: return r
armas = carpeta(p["objectsFolderStructure"], "2 Armas"); proy = carpeta(armas, "Proyectiles")
carpeta(proy, "Proyectil")["children"].append({"objectName": "Arrojadizo"})
carpeta(proy, "Efectos Visuales")["children"].append({"objectName": "Explosion"})

# ---------- libreria en Sis_Armas ----------
SA = ext("Sis_Armas")["events"]
plantilla = next(e for e in SA if e.get("type") == "BuiltinCommonInstructions::Group")
js = next(b for b in todos(SA) if "inlineCode" in b)
g = {k: v for k, v in plantilla.items() if k != "events"}; g["name"] = "Sis_Armas_Explosivos"
cj = {k: v for k, v in js.items() if k != "inlineCode"}; cj["inlineCode"] = open(os.path.join(os.path.dirname(__file__), "fase95_explosivos.js"), encoding="utf-8").read().rstrip("\n").split("\n"); cj["parameterObjects"] = ""
g["events"] = [{"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0},
                "comment": "Explosivos (fase 95, Docs/19): game.lsExplosivos. Granadas en vuelo, mecha, explosion (visual, sonido, temblor) y su efecto. Datos: DatosGame.Explosiones y Items Tipo arrojadizo."}, cj]
SA.append(g)

# ---------- supervivencia.js: E con un arrojadizo = lanzar ----------
b = [b for x in p["externalEvents"] for b in todos(x["events"]) if "inlineCode" in b and "// Supervivencia en expedicion" in b["inlineCode"][0]]; assert len(b) == 1; b = b[0]
t = "\n".join(b["inlineCode"])
for v, n in [
 ("    const d0 = trat(e0);\n",
  "    const a0 = L.def(e0.ItemId);\n"
  "    if (a0 && a0.Tipo === \"arrojadizo\") { // fase 95: se lanza hacia donde apuntas (lsExplosivos); Acciones.Lanzar decide si se puede\n"
  "      const X = game.lsExplosivos, M = game.lsMovimiento;\n"
  "      if (!X || (M && !M.puede(runtimeScene, \"Lanzar\"))) return;\n"
  "      if (X.lanzar(runtimeScene, e0.ItemId, player.getCenterXInScene(), player.getCenterYInScene(), inp.getChild(\"ApuntarX\").getAsNumber(), inp.getChild(\"ApuntarY\").getAsNumber())) L.quitar(mochila, function (x) { return x.uid === e0.uid; }, 1);\n"
  "      return;\n"
  "    }\n"
  "    const d0 = trat(e0);\n"),
 ("// 3) Tratamientos:", "// 3b) Arrojadizos (fase 95): Tipo \"arrojadizo\" en la ranura elegida = E lo lanza (lsExplosivos, Sis_Armas).\n// 3) Tratamientos:"),
]:
    assert t.count(v) == 1, v[:50]; t = t.replace(v, n)
b["inlineCode"] = t.split("\n")

# ---------- datos ----------
DG = gvar(p, "DatosGame"); C = child(DG, "Config")
setchild(DG, "Explosiones", {"Fragmentacion": {"Efecto": "Dano", "Radio": 110, "Dano": 90, "DanoMin": 20, "TipoDano": "Fuego", "Muros": 1, "Jugador": 0, "Temblor": 0.35, "Sonido": "Explosion",
                             "Visual": {"Objeto": "Explosion", "Animacion": "Generica", "Escala": 1, "Duracion": round(TBF * len(frames), 2)}}})
setchild(child(DG, "Items"), "Granada", {"Tipo": "arrojadizo", "Nombre": "Granada de fragmentacion", "Corto": "Granada", "Descripcion": "Uso rapido: E la lanza hacia donde apuntas. Explota a los 1,5 s; dana mucho en el centro y menos en el borde. Los muros la frenan y tapan la onda.",
  "Ancho": 1, "Alto": 1, "Apilable": 1, "MaxPila": 3, "Valor": 45, "Rareza": 1, "Peso": 0.4, "Icono": "", "ArmaId": "", "Calibre": "",
  "Explosion": "Fragmentacion", "Lanzar": {"Alcance": 260, "Velocidad": 420, "Mecha": 1.5, "Objeto": "Arrojadizo", "Animacion": "Granada", "Giro": 540}})
exp_snd = next(r["name"] for r in p["resources"]["resources"] if r["name"].endswith("Explosion 10.aac"))
setchild(child(DG, "Sonidos"), "Explosion", {"Recurso": exp_snd, "TonoMin": 0.9, "TonoMax": 1.1, "Volumen": 0.9})
acc = child(child(C, "Jugador"), "Acciones")
setchild(acc, "Lanzar", {"Entradas": [], "ImpedidaPor": ["Rodar", "Recargar", "Tratar", "Muerto"], "Cancela": []})
ur = child(C, "UsoRapido"); setchild(ur, "Tipos", to_py(child(ur, "Tipos")) + ["arrojadizo"])
mun = child(child(child(C, "Comercio"), "Categorias"), "Municion"); setchild(mun, "Tipos", to_py(child(mun, "Tipos")) + ["arrojadizo"])
setchild(child(child(C, "Almacen"), "Categorias"), "arrojadizo", "Municion")
setchild(child(child(C, "Peso"), "PorTipo"), "arrojadizo", 0.4)
ct = child(child(C, "Inventario"), "ColorTipo") if child(child(C, "Inventario"), "ColorTipo") else child(C, "ColorTipo")
setchild(ct, "arrojadizo", "110;60;40")
arm = child(child(DG, "Vendedores"), "Armero")
setchild(arm, "Compra", to_py(child(arm, "Compra")) + ["arrojadizo"])
setchild(arm, "Vende", to_py(child(arm, "Vende")) + [{"Cantidad": 1, "Coste": {}, "ItemId": "Granada", "Precio": 60}])
for tabla, peso in (("Contenedor_Armas", 10), ("Enemigo_Fuerte", 6)):
    T = child(child(DG, "TablasLoot"), tabla); setchild(T, "Entradas", to_py(child(T, "Entradas")) + [{"ItemId": "Granada", "Max": 1, "Min": 1, "Peso": peso}])
EN = child(child(child(DG, "Idiomas"), "Traducciones"), "en")
setchild(child(EN, "Items"), "Granada", {"Nombre": "Fragmentation grenade", "Corto": "Grenade", "Descripcion": "Quick use: E throws it where you aim. Explodes after 1.5 s; heavy damage in the centre, less at the edge. Walls stop it and block the blast."})
guardar_validado(p, ruta); print("fase 95 aplicada")
