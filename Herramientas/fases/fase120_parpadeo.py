"""Fase 120: el menu parpadeaba y la ficha de comparar cortaba el juego (fallos de las fases 118 y 119, vistos en GDevelop).
- lsMenu v2: el motor borra los dibujos (Shape Painter con «Limpiar entre fotogramas») antes de cada fotograma y el menu solo se dibujaba al cambiar algo. Ahora las formas se dibujan siempre y solo los textos esperan a un cambio. Pasar de un menu a otro ya no funde el panel entero.
- Ficha de comparar: las filas sin borde pasaban un color null, y setOutlineColor falla con null.
- Intro: el tween del ruido se relanzaba en cada fotograma y, al saltarla, seguia moviendo la nieve encima del menu. Se lanza una vez y se quita al terminar; fuera NoiseActual y los ajustes repetidos.
Uso: python3 -I Herramientas/fases/fase120_parpadeo.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)

# ---------- lsMenu ----------
cambia_js(p, "// Menus (Sis_Menu_Comun",
    ("Raton, teclado y tactil; dibuja solo cuando algo cambia.", "Raton, teclado y tactil."),
    ("game.lsMenu.version === 1", "game.lsMenu.version === 2"), ("version: 1, partida", "version: 2, partida"),
    ("S.partidas = null; S.v++; S.entra = 0; };", "S.partidas = null; S.v++; };"),
    ("saliendo: false, brillo: 0 });", "saliendo: false, brillo: 0, entra: 0 });"),
    ("  // ---------- Dibujo: un lienzo y textos reutilizados ----------\n  const dibuja = function (scene, S, P) {",
     "  // ---------- Dibujo: un lienzo y textos reutilizados. El motor borra el lienzo antes de cada fotograma: las formas se dibujan siempre; los textos, solo si `cambia` ----------\n  const dibuja = function (scene, S, P, cambia) {"),
    ("const L = S.lienzo; L.clear();", "const L = S.lienzo;"),
    ("sin al y con ancho = se envuelve\n", "sin al y con ancho = se envuelve\n      if (!cambia) return;\n"),
    (" / 2 : al === \"right\" ? ancho - t.getWidth() : 0), y); return t;", " / 2 : al === \"right\" ? ancho - t.getWidth() : 0), y);"),
    ("    for (let i = n; i < S.txt.length; i++) S.txt[i].hide(true);", "    if (cambia) for (let i = n; i < S.txt.length; i++) S.txt[i].hide(true);"),
    ("""      const firma = S.pf + "|" + S.sel;
      if (firma === S.firma && S.brillo >= 1 && S.entra >= 1) return; // nada ha cambiado: no se redibuja
      S.firma = firma; S.brillo""", """      const firma = S.pf + "|" + S.sel, cambia = firma !== S.firma || S.brillo < 1 || S.entra < 1;
      S.firma = firma; S.brillo"""),
    ("rect(b.x, b.y + b.h, b.w, 26, E.Fondo", "rect(b.x, b.y + b.h, b.w, b.w < 460 ? 40 : 26, E.Fondo"), # en los paneles estrechos la ayuda ocupa dos lineas
    ("dibuja(scene, S, S.P);", "dibuja(scene, S, S.P, cambia);"))

# ---------- Ficha de comparar ----------
cambia_js(p, "// Sis_Inventario (interfaz)", ("T.setOutlineColor(b); T.setOutlineSize(b ? 1 : 0);", "T.setOutlineColor(b || f); T.setOutlineSize(b ? 1 : 0);"))

# ---------- Intro ----------
ev = grupo(p, "Sis_Menu_Principal", "Intro Menu Principal")["events"]
E = "Menus.Estado.Intro.Estado"
def con(valor): return next(e for e in ev if any(c["parameters"][:3] == [E, "=", valor] for c in e.get("conditions", [])))
quita = lambda e, f: e.__setitem__("actions", [a for a in e["actions"] if not f(a)])
fase0, fase1, fase2, fase3 = con("0"), con("1"), con("2"), con("3")
quita(fase0, lambda a: a["parameters"][0] == "Menus.Estado.Intro.NoiseActual")
tween = next(a for a in fase2["actions"] if a["type"]["value"] == "Tween::TweenNumberEffectPropertyTween")
fase1["actions"].append(tween)                                    # una vez, al empezar a sintonizar
fase2["conditions"].append(copy.deepcopy(fase1["conditions"][1])) # TimerIntro >= Duracion
fase2["actions"] = [instr("SetNumberVariable", E, "=", "3")]; fase2["events"] = []
fase3["actions"].insert(0, instr("Tween::RemoveSceneTween", "", tween["parameters"][1]))
salta = next(e for e in ev if any(c["type"]["value"] == "BuiltinCommonInstructions::Or" for c in e.get("conditions", [])))
quita(salta, lambda a: a["type"]["value"] == "SetLayerEffectParameter") # los pone la fase 3
i = ev.index(salta); saltar = ev[i - 1:i + 1]; del ev[i - 1:i + 1]      # con su comentario, delante de la fase 3: el menu sale ya sin nieve
j = ev.index(fase3) - 1; ev[j:j] = saltar
intro = child(child(gvar(p, "Menus"), "Estado"), "Intro"); intro["children"] = [c for c in intro["children"] if c["name"] != "NoiseActual"]
guardar(p, ruta)
