"""Fase 45: menu principal ordenado + intro de logo (adaptada de Astraflare) que pasa a la sintonia CRT.
- Intro: LogoEstudio (16 fotogramas, assets/intro/) sobre fondo negro (FondoIntro) en la capa "Layer", espera
  Menus.Config.Intro.EsperaFinal, se funde y arranca la sintonia CRT. Solo la primera vez por sesion (Menus.Estado.Intro.LogoMostrado).
  Estados de Menus.Estado.Intro.Estado: 10 logo, 11 espera, 12 salida, 0 arranca CRT, 1 estatica, 2 sintonia, 3 menu.
- CRT limpio al terminar: valores finales en Menus.Config.Intro.CRT {Ruido, Curvatura, Velocidad, Contraste}.
- Sis_Menu_Comun ya no reinicia Intro.Estado/NoiseActual (pisaba el arranque: la intro quedaba parada hasta pulsar).
- Menu: Jugar / Opciones / Extras / Salir; Opciones: General / Sonido / Atras; Extras = creditos (TextoCreditos, DatosGame.Textos.Creditos.Texto).
- Slots: el texto "Vacio" se compara con DatosGame.Textos.Botones.SlotVacioN (antes literal en espanol: fallaba en ingles).
- Propiedades: nombre "Lost Signal", autor, sin splash/barra/marca de agua (como Astraflare).
Uso: python3 Herramientas/fases/fase45_menu_intro.py Lost_Signal_Extraction.json /ruta/extracto_astraflare.json"""
import sys, os, json, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta, ext_ruta = sys.argv[1], sys.argv[2]; p = cargar(ruta); X = json.load(open(ext_ruta, encoding="utf-8-sig"))
def ext(n): return next(x for x in p["externalEvents"] if x["name"] == n)
def A(t, *ps): return {"type": {"value": t}, "parameters": list(ps)}
def C(t, *ps): return {"type": {"value": t}, "parameters": list(ps)}
def STD(cs, acts, evs=None):
    e = {"type": "BuiltinCommonInstructions::Standard", "conditions": cs, "actions": acts}
    if evs: e["events"] = evs
    return e
def COM(t): return {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0}, "comment": t}
EST = "Menus.Estado.Intro.Estado"
def est(op, v): return C("NumberVariable", EST, op, str(v))
def setest(v): return A("SetNumberVariable", EST, "=", str(v))
CRT = lambda k: "GlobalVariable(Menus.Config.Intro.CRT.%s)" % k
def crt_final(): return [A("SetLayerEffectParameter", "", "", "\"CRT\"", "\"noise\"", CRT("Ruido")), A("SetLayerEffectParameter", "", "", "\"CRT\"", "\"animationSpeed\"", CRT("Velocidad")),
                         A("SetLayerEffectParameter", "", "", "\"CRT\"", "\"curvature\"", CRT("Curvatura")), A("SetLayerEffectParameter", "", "", "\"CRT\"", "\"lineContrast\"", CRT("Contraste"))]

# ---------- recursos (fotogramas renombrados a assets/intro/LogoEstudio_NN.png, en el orden de la animacion de Astraflare) ----------
logo = copy.deepcopy(next(o for o in X["intro"]["objetos"] if o["name"] == "LogoEstudio"))
fondo = copy.deepcopy(next(o for o in X["intro"]["objetos"] if o["name"] == "FondoIntro"))
sp = logo["animations"][0]["directions"][0]["sprites"]; assert len(sp) == 16
orden = sorted(s["image"] for s in sp); assert [s["image"] for s in sp] == orden, "orden de fotogramas"
nombres = {}
for i, s in enumerate(sp):
    n = "assets/intro/LogoEstudio_%02d.png" % (i + 1); assert os.path.exists(n), n
    nombres[s["image"]] = n; s["image"] = n
res = p["resources"]["resources"]; assert not any(r["name"].startswith("assets/intro/") for r in res)
res += [{"file": n, "kind": "image", "metadata": "", "name": n, "smoothed": False, "userAdded": False} for n in nombres.values()]
nuevos_uuid(logo); fondo["fillColor"] = {"r": 0, "g": 0, "b": 0}; nuevos_uuid(fondo)

# ---------- objetos de Menu_Principal ----------
mp = escena(p, "Menu_Principal")
bt = next(o for o in mp["objects"] if o["name"] == "BotonTexto")
cred = copy.deepcopy(bt); cred["name"] = "TextoCreditos"; cred["variables"] = []
for d in (cred, cred["content"]): d["textAlignment"] = "center"; d["characterSize"] = 22
cred["content"]["lineHeight"] = 30; nuevos_uuid(cred)
mp["objects"] += [logo, fondo, cred]
raiz = mp["objectsFolderStructure"]["children"][0]["children"]
raiz.append({"folderName": "Intro", "children": [{"objectName": "LogoEstudio"}, {"objectName": "FondoIntro"}]})
next(c for c in raiz if c.get("folderName") == "Texto")["children"].append({"objectName": "TextoCreditos"})
for e in mp["layers"][0]["effects"]:
    if e["name"] == "CRT": e["doubleParameters"].update({"noise": 0.08, "lineContrast": 0.15})

# ---------- variables ----------
mn = gvar(p, "Menus"); cfg = child(child(mn, "Config"), "Intro")
for k, v in {"Ancho": 1280, "Alto": 720, "EsperaFinal": 2, "Salida": 0.4, "CRT": {"Ruido": 0.08, "Curvatura": 1, "Velocidad": 1, "Contraste": 0.15}}.items(): cfg["children"].append(V(k, v))
child(child(child(mn, "Estado"), "Intro"), "Estado")  # existe
child(child(mn, "Estado"), "Intro")["children"].append(V("LogoMostrado", 0))
D = child(child(mn, "Data"), "Principal")
def menu(nombre, etq, acc, des, inicio=None):
    m = child(D, nombre)
    for k, v in (("Etiquetas", etq), ("Acciones", acc), ("Destinos", des)): setchild(m, k, v)
    child(m, "Cantidad")["value"] = len(etq)
    if inicio is not None: child(m, "Inicio")["value"] = inicio
menu("MenuPrincipal", ["EmpezarAJugar", "Opciones", "Extras", "Salir"], ["", "", "", "Salir"], ["MenuSelecPartida", "MenuOpciones", "Extras", ""])
menu("MenuOpciones", ["General", "Sonido", "Atras"], ["", "", ""], ["GeneralOpciones", "SonidoOpciones", "MenuPrincipal"])
menu("Extras", ["Atras"], [""], ["MenuPrincipal"], 300)
dg = gvar(p, "DatosGame"); tx = child(dg, "Textos")
TES = "LOST SIGNAL\n\nTENSHI2607\nDiseno, programacion y arte\n\nHecho con GDevelop\n\nGracias por jugar"
TEN = "LOST SIGNAL\n\nTENSHI2607\nDesign, programming and art\n\nMade with GDevelop\n\nThanks for playing"
tx["children"].append(V("Creditos", {"Texto": TES}))
en = child(child(child(dg, "Idiomas"), "Traducciones"), "en"); child(en, "Textos")["children"].append(V("Creditos", {"Texto": TEN}))

# ---------- eventos de la intro (Sis_Menu_Principal) ----------
sm = ext("Sis_Menu_Principal"); g = next(e for e in sm["events"] if e.get("name") == "Intro Menu Principal")
ev = g["events"]
ini = next(e for e in ev if [c["type"]["value"] for c in e.get("conditions", [])] == ["SceneJustBegins", "BuiltinCommonInstructions::Once"])
movidas = [a for a in ini["actions"] if a["type"]["value"] != "HideCursor"]
assert [a for a in movidas if a["parameters"][:1] == [EST]][0]["parameters"][2] == "1"
ini["actions"] = [a for a in ini["actions"] if a["type"]["value"] == "HideCursor"]
ini["events"] = [
  STD([C("NumberVariable", "Menus.Estado.Intro.LogoMostrado", "=", "0")], [
    A("SetNumberVariable", "Menus.Estado.Intro.LogoMostrado", "=", "1"), setest(10),
    A("Create", "", "FondoIntro", "0", "0", "\"Layer\""), A("SetZOrder", "FondoIntro", "=", "9000"),
    A("Create", "", "LogoEstudio", "0", "0", "\"Layer\""), A("SetZOrder", "LogoEstudio", "=", "9001"),
    A("SetX", "LogoEstudio", "=", "(GlobalVariable(Menus.Config.Intro.Ancho) - LogoEstudio.Width()) / 2"),
    A("SetY", "LogoEstudio", "=", "(GlobalVariable(Menus.Config.Intro.Alto) - LogoEstudio.Height()) / 2")]),
  {"type": "BuiltinCommonInstructions::Else", "conditions": [], "actions": [setest(0)]}]
k = ev.index(ini) + 1
ev[k:k] = [
  COM("Logo del estudio (como Astraflare): 10 anima, 11 espera, 12 se funde; luego 0 = arranca la sintonia CRT"),
  STD([est(">=", 10)], [A("PrimitiveDrawing::Rectangle", "FondoIntro", "0", "0", "GlobalVariable(Menus.Config.Intro.Ancho)", "GlobalVariable(Menus.Config.Intro.Alto)")]),
  STD([est("=", 10), C("AnimatableCapability::AnimatableBehavior::HasAnimationEnded", "LogoEstudio", "Animation")], [setest(11), A("ResetTimer", "", "\"LogoEspera\"")]),
  STD([est("=", 11), C("CompareTimer", "", "\"LogoEspera\"", ">=", "GlobalVariable(Menus.Config.Intro.EsperaFinal)")],
      [A("Tween::TweenBehavior::AddObjectOpacityTween3", "LogoEstudio", "Tween", "Opacity", "\"Salida\"", "0", "\"linear\"", "GlobalVariable(Menus.Config.Intro.Salida)", "no"), setest(12), A("ResetTimer", "", "\"LogoEspera\"")]),
  STD([est("=", 12), C("CompareTimer", "", "\"LogoEspera\"", ">=", "GlobalVariable(Menus.Config.Intro.Salida)")], [A("Delete", "LogoEstudio", ""), A("Delete", "FondoIntro", ""), setest(0)]),
  COM("Arranca la sintonia CRT (estatica -> sintoniza -> menu)"),
  STD([est("=", 0)], [a for a in movidas if a["parameters"][:1] != [EST]] + [setest(1)])]
# sintonia: el ruido baja hasta el valor final limpio
tw = next(a for e in ev for a in e.get("actions", []) if a["type"]["value"] == "Tween::TweenNumberEffectPropertyTween")
tw["parameters"][2] = CRT("Ruido")
umb = next(s for e in ev for s in e.get("events", []) for c in s.get("conditions", []) if c["parameters"][:1] == ["Menus.Estado.Intro.NoiseActual"] for s in [s])
c = next(c for c in umb["conditions"] if c["parameters"][:1] == ["Menus.Estado.Intro.NoiseActual"]); assert c["parameters"][2] == "0.3"; c["parameters"][2] = CRT("Ruido") + " + 0.1"
fin = next(e for e in ev if any(c["parameters"][:3] == [EST, "=", "3"] for c in e.get("conditions", [])) and any(a["type"]["value"] == "ShowCursor" for a in e.get("actions", [])))
fin["actions"] += crt_final()
salta = next(e for e in ev if any(c["parameters"][:3] == [EST, "!=", "3"] for c in e.get("conditions", [])))
salta["actions"] = [setest(3)] + crt_final() + [A("Delete", "LogoEstudio", ""), A("Delete", "FondoIntro", "")]

# ---------- creditos ----------
i = sm["events"].index(g) + 1
sm["events"].insert(i, {"colorB": 226, "colorG": 144, "colorR": 74, "creationTime": 0, "folded": True, "name": "Creditos (Extras)", "source": "", "type": "BuiltinCommonInstructions::Group", "parameters": [], "events": [
  COM("Extras = creditos: texto en DatosGame.Textos.Creditos.Texto (se traduce). Se crea al entrar y se borra al salir."),
  STD([C("StringVariable", "Menus.Estado.UI.MenuMostrado", "=", "\"Extras\""), est("=", 3), C("BuiltinCommonInstructions::Once")], [
    A("Create", "", "TextoCreditos", "0", "0", ""),
    A("TextContainerCapability::TextContainerBehavior::SetValue", "TextoCreditos", "Text", "=", "GlobalVariableString(DatosGame.Textos.Creditos.Texto)"),
    A("SetCenterX", "TextoCreditos", "=", "BotonIniciador.CenterX()"), A("SetY", "TextoCreditos", "=", "BotonIniciador.CenterY() - 150"),
    A("OpacityCapability::OpacityBehavior::SetValue", "TextoCreditos", "Opacity", "=", "0"),
    A("Tween::TweenBehavior::AddObjectOpacityTween3", "TextoCreditos", "Tween", "Opacity", "\"Creditos\"", "255", "\"linear\"", "0.4", "no")]),
  STD([C("StringVariable", "Menus.Estado.UI.MenuMostrado", "!=", "\"Extras\"")], [A("Delete", "TextoCreditos", "")])]})

# ---------- Sis_Menu_Comun: no reiniciar la intro ----------
co = ext("Sis_Menu_Comun"); n = 0
def w(evs):
    global n
    for e in evs:
        if any(c["type"]["value"] == "SceneJustBegins" for c in e.get("conditions", [])):
            a0 = len(e["actions"]); e["actions"] = [a for a in e["actions"] if a["parameters"][:1] not in ([EST], ["Menus.Estado.Intro.NoiseActual"])]; n += a0 - len(e["actions"])
        w(e.get("events", []))
w(co["events"]); assert n == 2, n

# ---------- slot "Vacio" traducible ----------
n = 0
def w2(evs):
    global n
    for e in evs:
        for c in e.get("conditions", []):
            if c["type"]["value"] == "TextContainerCapability::TextContainerBehavior::Value" and "Vac" in c["parameters"][3]:
                c["parameters"][3] = "DatosGame.Textos.Botones[\"SlotVacio\" + ToString(RecorrerArray + 1)]"; n += 1
        w2(e.get("events", []))
w2(sm["events"]); assert n == 1, n

# ---------- presentacion ----------
pr = p["properties"]; pr["name"] = "Lost Signal"; pr["author"] = "TENSHI2607"
pr["loadingScreen"].update({"showGDevelopSplash": False, "showProgressBar": False}); pr["watermark"]["showWatermark"] = False
guardar(p, ruta); print("ok")
