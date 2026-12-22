"""Fase 119 (ADR-054): menu principal, pausa y opciones nuevos, por datos.
- lsMenu (Sis_Menu_Comun): el mismo sistema de botones para el menu principal y el de pausa (raton, teclado, tactil). Menus.Data describe los menus; Menus.Config.Estilo, el aspecto.
- lsOpciones (Sis_Config_AudioVideo): opciones en DatosGame.Config.Opciones; carga, aplica y guarda todas igual. Nuevas: teclas, temblor, seguir al raton, numeros de daño y efecto de tele.
- Partidas: crear estaba roto (iba a una escena "Base" que ya no existe). Ahora crear, continuar y borrar salen de lsMenu, con los datos de cada partida a la vista.
- Fuera: botones, popups, sliders e interruptores viejos (objetos, disenos externos, grupos y extensiones sin uso).
Uso: python3 -I Herramientas/fases/fase119_menu.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, json, re
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
js = lambda n: open(os.path.join(AQUI, n), encoding="utf-8").read()
ext = lambda n: next(x for x in p["externalEvents"] if x["name"] == n)
VERDE = (60, 228, 70)

# ---------- Datos ----------
DG, CG, ME = gvar(p, "DatosGame"), gvar(p, "ConfigGame"), gvar(p, "Menus")
menus = to_py(ME)
boton = lambda t, **k: dict({"Texto": t}, **k)
menus["Data"] = {
    "Principal": {"Inicio": "MenuPrincipal", "Capa": "", "X": 930, "Velo": 0, "Titulo": "Titulo", "Menus": {
        "MenuPrincipal": {"Botones": [boton("Continuar", Accion="Continuar", Si="HayPartida"), boton("Jugar", Menu="Partidas"), boton("Opciones", Menu="Opciones"), boton("Extras", Menu="Extras"),
                                      boton("Salir", Accion="Viajar", Destino="Salir", Confirma="SalirJuego", Peligro=1)]},
        "Partidas": {"Titulo": "Partidas", "Panel": "partidas", "Volver": "MenuPrincipal"},
        "Opciones": {"Titulo": "Opciones", "Panel": "opciones", "Volver": "MenuPrincipal"},
        "Extras": {"Titulo": "Creditos", "Panel": "texto", "Contenido": "Creditos.Texto", "Volver": "MenuPrincipal"}}},
    "Pausa": {"Inicio": "MenuPausa", "Capa": "Pausa", "X": 640, "Velo": 150, "Titulo": "Pausa", "Menus": {
        "MenuPausa": {"Titulo": "Pausa", "Botones": [boton("Reanudar", Accion="Reanudar"), boton("Opciones", Menu="Opciones"),
                                 boton("VolverBase", Accion="Viajar", Destino="@Base", Confirma="VolverBase", Escena="Mapa_", Peligro=1), boton("VolverMenu", Accion="Viajar", Destino="Menu_Principal", Confirma="VolverMenu", Escena="Santuario"),
                                 boton("Salir", Accion="Viajar", Destino="Salir", Confirma="SalirJuego", Peligro=1)]},
        "Opciones": {"Titulo": "Opciones", "Panel": "opciones", "Volver": "MenuPausa"}}}}
menus["Config"] = {"Intro": menus["Config"]["Intro"], "Partidas": 3, "Estilo": {
    "Ancho": 380, "Alto": 44, "Separacion": 8, "Opacidad": 225, "Fondo": "8;12;14", "Boton": "20;28;32", "BotonActivo": "26;64;64", "Borde": "52;78;82", "Acento": "110;230;210", "Peligro": "240;95;80", "Texto": "196;214;214", "TextoSel": "255;255;255", "Apagado": "128;146;148"}}
menus["Estado"] = {"Intro": menus["Estado"]["Intro"]}
ME["children"] = V("Menus", menus)["children"]

setchild(CG, "Juego", {"NumerosDano": 1})
v = child(CG, "Video"); [setchild(v, k, 1) for k in ("EfectoTele", "SigueRaton")]; setchild(v, "Temblor", 100)
tecla = lambda orden, n, etq="": dict({"Cat": "Controles", "Orden": orden, "Tipo": "tecla", "Var": "Input." + n, "Guarda": "Controles/" + n}, **({"Etiqueta": etq} if etq else {}))
barra = lambda cat, orden, var, **k: dict({"Cat": cat, "Orden": orden, "Tipo": "barra", "Min": 0, "Max": 100, "Paso": 5, "Sufijo": "%", "Var": var}, **k)
si_no = lambda cat, orden, var, **k: dict({"Cat": cat, "Orden": orden, "Tipo": "interruptor", "Var": var}, **k)
setchild(child(DG, "Config"), "Opciones", {"Categorias": ["General", "Video", "Sonido", "Controles"], "Lista": {
    "Idioma": {"Cat": "General", "Orden": 1, "Tipo": "idioma", "Var": "Idioma", "Guarda": "Idioma/Indice", "Aplica": "Idioma"},
    "NumerosDano": si_no("General", 2, "Juego.NumerosDano"),
    "SigueRaton": si_no("General", 3, "Video.SigueRaton"),
    "Temblor": barra("General", 4, "Video.Temblor", Paso=10),
    "PantallaCompleta": si_no("Video", 1, "Video.PantallaCompleta", Aplica="Pantalla"),
    "EfectoTele": si_no("Video", 2, "Video.EfectoTele", Aplica="CRT"),
    "VolumenMaster": barra("Sonido", 1, "Audio.VolumenMaster", Aplica="Volumen"),
    "VolumenMusica": barra("Sonido", 2, "Audio.VolumenMusica", Aplica="Musica"),
    "VolumenSFX": barra("Sonido", 3, "Audio.VolumenSFX"),
    "Tactil": si_no("Controles", 1, "Input.Tactil", Guarda="Controles/Tactil"),
    "Arriba": tecla(2, "Arriba"), "Abajo": tecla(3, "Abajo"), "Izquierda": tecla(4, "Izquierda"), "Derecha": tecla(5, "Derecha"),
    "Correr": tecla(6, "Correr"), "Sigilo": tecla(7, "Sigilo"), "Rodar": tecla(8, "Rodar"),
    "Interactuar": tecla(9, "Interactuar", "EtiquetaInteractuar"), "Inventario": tecla(10, "Inventario"), "Recargar": tecla(11, "Recargar"),
    "Arma1": tecla(12, "Arma1"), "Arma2": tecla(13, "Arma2"), "Curar": tecla(14, "Curar", "EtiquetaCurar"), "Rapido": tecla(15, "Rapido", "EtiquetaRapido")}})
SON = child(DG, "Sonidos")
setchild(SON, "MenuMover", {"Recurso": "00e8210246bfe2ce240a8835cfdfba4f22289195460eec14a622ccdad1eb2343_Tall_Movement_07.wav", "TonoMax": 1.05, "TonoMin": 0.95, "Volumen": 0.6})
setchild(SON, "MenuAceptar", {"Recurso": "6a486d1d6c372652defc4ef15b822c1998c51d13bdad20a1ad803eb6d6ef44c1_WaterV1_Walk_01.wav", "TonoMax": 1, "TonoMin": 1, "Volumen": 1})

TEXTOS = {"es": {
    "Botones": {"Continuar": "Continuar", "Borrar": "Borrar", "Restablecer": "Restablecer", "Atras": "Atrás", "VolverBase": "Abandonar expedición", "VolverMenu": "Volver al menú"},
    "Menu": {"Titulo": "LOST SIGNAL", "Partidas": "Partidas", "Opciones": "Opciones", "Creditos": "Créditos", "Pausa": "Pausa", "Ayuda": "Flechas o ratón: elegir   Enter: aceptar   Esc: volver", "PulsaTecla": "Pulsa una tecla...",
             "Partida": "PARTIDA {n}", "PartidaVacia": "Vacía. Empezar una partida nueva", "PartidaNueva": "Recién creada", "PartidaDanada": "Datos dañados: se empezará de cero", "PartidaInfo": "Créditos {creditos}   Expediciones {expediciones}   Extracciones {extracciones}",
             "BorrarPartida": "¿Borrar la partida {n}? No se puede deshacer.", "SalirJuego": "¿Salir del juego?", "VolverBase": "¿Abandonar la expedición? Perderás lo que llevas.", "VolverMenu": "¿Volver al menú?"},
    "Opciones": {"CatGeneral": "General", "CatVideo": "Vídeo", "CatSonido": "Sonido", "CatControles": "Controles", "Idioma": "Idioma", "NumerosDano": "Números de daño", "SigueRaton": "Cámara sigue al ratón", "Temblor": "Temblor de cámara", "PantallaCompleta": "Pantalla completa", "EfectoTele": "Efecto de tele en menús",
                 "VolumenMaster": "General", "VolumenMusica": "Música", "VolumenSFX": "Efectos", "Tactil": "Controles táctiles", "Arriba": "Arriba", "Abajo": "Abajo", "Izquierda": "Izquierda", "Derecha": "Derecha", "Correr": "Correr", "Sigilo": "Sigilo", "Rodar": "Rodar", "Interactuar": "Interactuar", "Inventario": "Inventario",
                 "Recargar": "Recargar", "Arma1": "Arma 1", "Arma2": "Arma 2", "Curar": "Usar objeto rápido", "Rapido": "Cambiar objeto rápido"},
    "OpcionesAyuda": {"NumerosDano": "Muestra el daño que haces sobre cada enemigo.", "SigueRaton": "La cámara se adelanta un poco hacia donde apuntas.", "Temblor": "Sacudida al disparar, con explosiones y al recibir daño. 0 % = sin temblor.", "EfectoTele": "Curvatura y líneas de tele antigua en el menú principal y en la pausa.", "Tactil": "Joystick y botones en pantalla para jugar con los dedos."},
    "Creditos": {"Texto": to_py(child(DG, "Textos"))["Creditos"]["Texto"].replace("Diseno, programacion", "Diseño, programación").replace(",Reaper", ", Reaper")},
    "Teclas": {"Space": "ESPACIO", "LShift": "SHIFT IZQ", "RShift": "SHIFT DER", "LControl": "CTRL IZQ", "RControl": "CTRL DER", "LAlt": "ALT IZQ", "RAlt": "ALT DER", "Return": "ENTER", "Back": "RETROCESO", "Left": "FLECHA IZQ", "Right": "FLECHA DER", "Up": "FLECHA ARR", "Down": "FLECHA ABA"}},
 "en": {
    "Botones": {"Continuar": "Continue", "Borrar": "Delete", "Restablecer": "Reset", "VolverBase": "Abandon expedition", "VolverMenu": "Back to menu"},
    "Menu": {"Partidas": "Saves", "Opciones": "Options", "Creditos": "Credits", "Pausa": "Paused", "Ayuda": "Arrows or mouse: select   Enter: confirm   Esc: back", "PulsaTecla": "Press a key...",
             "Partida": "SAVE {n}", "PartidaVacia": "Empty. Start a new game", "PartidaNueva": "Just created", "PartidaDanada": "Damaged data: it will start over", "PartidaInfo": "Credits {creditos}   Expeditions {expediciones}   Extractions {extracciones}",
             "BorrarPartida": "Delete save {n}? This cannot be undone.", "SalirJuego": "Quit the game?", "VolverBase": "Abandon the expedition? You will lose what you carry.", "VolverMenu": "Back to the menu?"},
    "Opciones": {"CatVideo": "Video", "CatSonido": "Sound", "CatControles": "Controls", "Idioma": "Language", "NumerosDano": "Damage numbers", "SigueRaton": "Camera follows aim", "Temblor": "Camera shake", "PantallaCompleta": "Fullscreen", "EfectoTele": "TV effect in menus",
                 "VolumenMaster": "Master", "VolumenMusica": "Music", "VolumenSFX": "Effects", "Tactil": "Touch controls", "Arriba": "Up", "Abajo": "Down", "Izquierda": "Left", "Derecha": "Right", "Correr": "Sprint", "Sigilo": "Sneak", "Rodar": "Roll", "Interactuar": "Interact", "Inventario": "Inventory",
                 "Recargar": "Reload", "Arma1": "Weapon 1", "Arma2": "Weapon 2", "Curar": "Use quick item", "Rapido": "Next quick item"},
    "OpcionesAyuda": {"NumerosDano": "Shows the damage you deal over each enemy.", "SigueRaton": "The camera moves slightly towards where you aim.", "Temblor": "Shake when shooting, on explosions and when hit. 0 % = no shake.", "EfectoTele": "Old TV curvature and lines in the main menu and the pause menu.", "Tactil": "On-screen joystick and buttons to play with your fingers."},
    "Teclas": {"Space": "SPACE", "LShift": "L SHIFT", "RShift": "R SHIFT", "LControl": "L CTRL", "RControl": "R CTRL", "LAlt": "L ALT", "RAlt": "R ALT", "Back": "BACKSPACE", "Left": "LEFT ARROW", "Right": "RIGHT ARROW", "Up": "UP ARROW", "Down": "DOWN ARROW"}}}
for lang, raiz in (("es", child(DG, "Textos")), ("en", child(child(child(child(DG, "Idiomas"), "Traducciones"), "en"), "Textos"))):
    for r in ("Menu", "Opciones"): setchild(raiz, r, {})
    b = child(raiz, "Botones"); b["children"] = [c for c in b["children"] if not c["name"].startswith("SlotVacio") and c["name"] not in ("EmpezarAJugar", "Idioma", "General", "Sonido")]
    for r, d in TEXTOS[lang].items():
        if not child(raiz, r): setchild(raiz, r, {})
        for k, t in d.items(): setchild(child(raiz, r), k, t)
    # las ayudas del inventario nombraban Tab: ahora se puede cambiar, Esc no
    for r in ("Comercio", "Fabricar", "Inventario"):
        for c in (child(raiz, r) or {"children": []})["children"]:
            if c["type"] == "string": c["value"] = c["value"].replace("F/Tab/Esc", "Esc").replace("Tab/Esc", "Esc")

# ---------- Sis_Config_AudioVideo: opciones e idioma ----------
cfg = ext("Sis_Config_AudioVideo"); idioma = bloque_js(p, "// lsIdioma")
inicio = lambda *ev: dict(evento([instr("SceneJustBegins", "")], []), events=list(ev))
cfg["events"] = [grupo_nuevo("Opciones e idioma", [comentario("Al empezar cada escena: lsOpciones lee el archivo ConfigGlobal (una vez) y aplica las opciones; despues lsIdioma traduce los textos. Opciones nuevas: DatosGame.Config.Opciones."),
    inicio(evento_js(js("fase119_opciones.js")), idioma)], VERDE)]
cambia_js(p, "// lsIdioma", ("""          if (k === "Textos" && r.Botones) r.Botones.Idioma = ((r.Opciones && r.Opciones.Idioma) || "Idioma") + ": " + L.nombre(cod);
""", ""), ('(se guarda en ConfigGlobal "Idioma/Indice" con eventos)', '(se elige y se guarda en Opciones: lsOpciones)'),
    ("//   API: version, actual, codigos(), aplicar(cod) -> bool, siguiente() -> cod, nombre(cod).", "//   API: version, actual, codigos(), aplicar(cod) -> bool, nombre(cod)."),
    ("""        return true;
      },
      siguiente: function () { const c = L.codigos(), i = c.indexOf(L.actual); L.aplicar(c[(i + 1) % c.length]); return L.actual; }
""", """        return true;
      }
"""), ("version !== 1", "version !== 2"), ("version: 1,", "version: 2,"))

# ---------- Sis_Input: entrada de los menus ----------
inp = gvar(p, "Input")
for k in ("MenuX", "MenuY", "MenuPulsado", "MenuClick", "MenuH", "MenuV", "MenuAceptar"): setchild(inp, k, 0)
setchild(inp, "TeclaNueva", "")
g_in = ext("Sis_Input")["events"]; i = next(k for k, e in enumerate(g_in) if e.get("name") == "Durante una transicion no se mueve nada")
g_in.insert(i, grupo_nuevo("Entrada de los menus", [comentario("Entrada de los menus (lsMenu): Input.MenuX/MenuY (pantalla), MenuPulsado, MenuClick (solo al pulsar), MenuH/MenuV (-1, 0, 1; se repite si se mantiene), MenuAceptar y TeclaNueva (para cambiar un control)."),
    evento_js("""// Entrada de los menus (Sis_Input, fase 119): raton o dedo, flechas o las teclas de moverse, Enter/interactuar/rodar para aceptar
(function (runtimeScene) {
  const game = runtimeScene.getGame(), im = game.getInputManager(), K = gdjs.evtTools.input, inp = game.getVariables().get("Input");
  const S = runtimeScene.lsMenuIn || (runtimeScene.lsMenuIn = { raton: im.isMouseButtonPressed(0), dir: "", cuando: 0 }), ahora = performance.now();
  const pon = function (k, v) { inp.getChild(k).setNumber(v); }, tecla = function (n) { return K.isKeyPressed(runtimeScene, n); }, on = function (k) { return inp.getChild(k).getAsNumber() === 1; };
  const raton = im.isMouseButtonPressed(0); // un dedo cuenta como raton (el motor lo simula)
  pon("MenuX", im.getCursorX()); pon("MenuY", im.getCursorY()); pon("MenuPulsado", raton ? 1 : 0); pon("MenuClick", raton && !S.raton ? 1 : 0); S.raton = raton;
  const v = (on("Abajo") || tecla("Down") ? 1 : 0) - (on("Arriba") || tecla("Up") ? 1 : 0), h = (on("Derecha") || tecla("Right") ? 1 : 0) - (on("Izquierda") || tecla("Left") ? 1 : 0), dir = h + "," + v;
  const paso = dir !== S.dir || ahora >= S.cuando; // al pulsar y, si se mantiene, tras 0,35 s cada 0,09 s
  if (paso) S.cuando = ahora + (dir !== S.dir ? 350 : 90);
  S.dir = dir; pon("MenuH", paso ? h : 0); pon("MenuV", paso ? v : 0);
  pon("MenuAceptar", K.wasKeyJustPressed(runtimeScene, "Return") || on("Interactuar") || on("Rodar") ? 1 : 0);
  const n = K.lastPressedKey(runtimeScene); inp.getChild("TeclaNueva").setString(n && K.wasKeyJustPressed(runtimeScene, n) ? n : "");
})(runtimeScene);""")], VERDE))

# ---------- Sis_Menu_Comun, Sis_Menu_Principal, pausa ----------
ext("Sis_Menu_Comun")["events"] = [grupo_nuevo("lsMenu", [comentario("Libreria de menus, la misma para el menu principal y la pausa. Menus nuevos o botones: Menus.Data. Aspecto: Menus.Config.Estilo."), evento_js(js("fase119_menu.js"))], VERDE)]
enlace = lambda n: {"type": "BuiltinCommonInstructions::Link", "include": {"includeConfig": 0}, "target": n}
viejo = [e for e in ext("Sis_Menu_Principal")["events"] if e.get("name") == "Intro Menu Principal"]; assert len(viejo) == 1
ext("Sis_Menu_Principal")["events"] = viejo + [grupo_nuevo("Menu", [comentario("El menu aparece cuando termina la intro (Menus.Estado.Intro.Estado = 3). Botones: Menus.Data.Principal."), enlace("Sis_Menu_Comun"),
    evento_js("""// Menu principal (Sis_Menu_Principal, fase 119): lo lleva lsMenu
(function (runtimeScene) {
  const intro = runtimeScene.getGame().getVariables().get("Menus").getChild("Estado").getChild("Intro").getChild("Estado").getAsNumber();
  runtimeScene.getGame().lsMenu.paso(runtimeScene, "Principal", intro === 3);
})(runtimeScene);""")], VERDE)]

eg = ext("Sis_EstadosGame")["events"]
eg[:] = [e for e in eg if e.get("name") != "Menus"]
grupo(p, "Sis_EstadosGame", "2) Menu de pausa (en juego)")["events"] = [comentario("Menu de pausa: lsMenu, abierto mientras Flujo.Estado = \"Pausa\" (no con el inventario). Botones: Menus.Data.Pausa. Esc cierra desde lsMenu."), enlace("Sis_Menu_Comun"),
    evento_js("""// Menu de pausa (Sis_EstadosGame, fase 119): lo lleva lsMenu
(function (runtimeScene) {
  const flujo = runtimeScene.getVariables().get("EstadosGame").getChild("Flujo").getChild("Estado").getAsString();
  runtimeScene.getGame().lsMenu.paso(runtimeScene, "Pausa", flujo === "Pausa");
})(runtimeScene);""")]
# las opciones se cargan antes que el menu de pausa (antes: al final, dentro del HUD)
def quita_enlace(es, t):
    r = sum(1 for e in es if e.get("target") == t); es[:] = [e for e in es if e.get("target") != t]
    return r + sum(quita_enlace(e["events"], t) for e in es if e.get("events"))
assert quita_enlace(ext("Sis_UI_HUD")["events"], "Sis_Config_AudioVideo") == 1
hud = ext("Sis_UI_HUD"); hud["events"] = [e for e in hud["events"] if e.get("name") != "Config Audio y Video (modulo)" or e["events"]]
eg.insert(1, grupo_nuevo("Opciones e idioma", [enlace("Sis_Config_AudioVideo")], VERDE))
VIEJOS = {"CursorMouse", "PopupTexto", "PopupBotonTexto", "PausaBotonTexto", "PausaOverlay", "PopupPanel", "PausaBotonIniciador", "Slider_SFX", "Slider_Musica", "Slider_Master", "Texto_Master", "Texto_SFX", "Texto_Musica", "Toggle_Fullscreen", "Texto_Fullscreen", "Toggle_Tactil", "Texto_Tactil",
          "BotonIniciador", "BotonTexto", "BotonBorrarPartida", "TextoCreditos"}
GRUPOS = {"VideoButtons", "SonidoButtons", "BotonOpciones"}
flujo = grupo(p, "Sis_EstadosGame", "1) Flujo de partida (EstadosGame.Flujo)")["events"]
def limpia(es):
    for e in es:
        if "actions" in e: e["actions"] = [a for a in e["actions"] if not (a["parameters"] and (set(a["parameters"]) & (VIEJOS | GRUPOS) or a["parameters"][0].startswith("Menus.")))]
        if "conditions" in e: e["conditions"] = [c for c in e["conditions"] if not any("Menus.Estado.Popup" in x for x in c["parameters"])]
        limpia(e.get("events", []))
limpia(flujo)
esc = [e for e in flujo if any("Input.Atras" in x for c in e.get("conditions", []) for x in c["parameters"])]; assert len(esc) == 2
flujo.remove(next(e for e in esc if any(a["parameters"][-1] == '"Continuar"' for a in e["actions"]))) # cerrar con Esc: lsMenu (en un submenu vuelve atras)
salir = next(e for e in flujo if any("EstadosGame.Flujo.Solicitud" in c["parameters"] and '"Continuar"' in c["parameters"] for c in e.get("conditions", []))); salir["actions"] = [a for a in salir["actions"] if a["type"]["value"] != "PlaySound"] # el sonido ya lo da el boton
LAY = {"UI_Pausa", "UI_Opciones", "UI_Hub_SeleccionMapa", "UI_Menu_Slots", "UI_Menu_Audio", "UI_Menu_Pantalla", "UI_Menu_Popup"}
def sin_disenos(es):
    for e in es:
        if "actions" in e: e["actions"] = [a for a in e["actions"] if not (any(x.strip('"') in LAY for x in a["parameters"]) or a["parameters"][:1] and a["parameters"][0].startswith("Menus.Data."))]
        sin_disenos(e.get("events", []))
for x in p["externalEvents"] + p["layouts"]: sin_disenos(x["events"])
g_dis = next(e for e in escena(p, "Menu_Principal")["events"] if e.get("name", "").startswith("Diseno del menu")); g_dis["name"] = "Diseno del menu (transicion)"
cambia_js(p, "// Sis_Inventario", ("""  const menuMostrado = g.get("Menus").getChild("Estado").getChild("UI").getChild("MenuMostrado");
""", ""), ("""    menuMostrado.setString(""); // sin esto Sis_EstadosGame generaria los botones del menu de pausa
""", ""), ("""    menuMostrado.setString("MenuPausa");
""", ""))

# ---------- Efecto real de las opciones nuevas ----------
def todos(es):
    for e in es: yield e; yield from todos(e.get("events", []))
n = 0
for x in p["externalEvents"]:
    for e in todos(x["events"]):
        for a in e.get("actions", []):
            if a["type"]["value"] == "CameraShake::ShakeCamera": a["parameters"][1] = "(%s) * ConfigGame.Video.Temblor / 100" % a["parameters"][1]; n += 1
        if any(a["type"]["value"] == "Create" and "TextoDano" in a["parameters"] for a in e.get("actions", [])): e["conditions"].append(instr("NumberVariable", "ConfigGame.Juego.NumerosDano", "=", "1")); n += 10
assert n == 12, n
cambia_js(p, "// Camara (Sis_Camara", ("if (!S.datos && c.Adelanto > 0 && ", 'if (!S.datos && c.Adelanto > 0 && game.getVariables().get("ConfigGame").getChild("Video").getChild("SigueRaton").getAsNumber() === 1 && '))
# Fecha de cada partida en la lista
for e in todos(ext("Sis_Guardado")["events"]):
    k = next((k for k, a in enumerate(e.get("actions", [])) if a["type"]["value"] == "EcrireFichierTxt"), None)
    if k is not None: e["actions"].insert(k + 1, instr("EcrireFichierExp", "GlobalVariableString(Partida.Actual.Archivo)", '"Meta/Fecha"', 'Time("timestamp")')); n += 100
assert n == 112, n
part = child(gvar(p, "Partida"), "Actual"); part["children"] = [c for c in part["children"] if c["name"] != "SlotExiste"]

# ---------- Fuera lo viejo ----------
def fuera_carpeta(nodo, clave, nombres):
    nodo["children"] = [c for c in nodo["children"] if c.get(clave) not in nombres]
    for c in nodo["children"]:
        if "children" in c: fuera_carpeta(c, clave, nombres)
for amb in [p, escena(p, "Menu_Principal")]:
    amb["objects"] = [o for o in amb["objects"] if o["name"] not in VIEJOS]; fuera_carpeta(amb["objectsFolderStructure"], "objectName", VIEJOS)
for amb in [p] + p["layouts"]: amb["objectsGroups"] = [q for q in amb["objectsGroups"] if q["name"] not in GRUPOS]
p["externalLayouts"] = [l for l in p["externalLayouts"] if l["name"] not in LAY]; fuera_carpeta(p["externalLayoutsFolderStructure"], "itemName", LAY)
raiz = p["externalLayoutsFolderStructure"]; raiz["children"] = [c for c in raiz["children"] if c.get("children") or "itemName" in c]
EXT = {"PanelSpriteSlider", "SpriteToggleSwitch"}
p["eventsFunctionsExtensions"] = [x for x in p["eventsFunctionsExtensions"] if x["name"] not in EXT]; fuera_carpeta(p["eventsFunctionsExtensionsFolderStructure"], "itemName", EXT)
resto = json.dumps({k: v for k, v in p.items() if k != "resources"}, ensure_ascii=False)
malos = [(n, resto[max(0, m.start() - 150):m.end() + 60]) for n in sorted(VIEJOS | GRUPOS | LAY | EXT | {"MenuMostrado", "Menus.Estado.Popup", "Menus.Estado.Click"}) for m in re.finditer(r"\b%s\b" % re.escape(n), resto)]; assert not malos, "\n\n".join(map(str, malos))
# recursos que ya no usa nadie
quitar = [r for r in p["resources"]["resources"] if json.dumps(r["name"], ensure_ascii=False)[1:-1] not in resto]
for r in quitar: print("recurso sin uso:", r["file"])
p["resources"]["resources"] = [r for r in p["resources"]["resources"] if r not in quitar]
guardar(p, ruta)
