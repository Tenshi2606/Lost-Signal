"""Validador cruzado de DatosGame (roadmap 3.1): ids rotos entre objetos, armas, municion, accesorios, piezas, loot,
contenedores, vendedores, enemigos, jefes, mapas, estados, transiciones, sonidos, iconos y huecos de equipo.
Uso: python3 -I Herramientas/val/datos.py Lost_Signal_Extraction.json   (sale con 1 si hay errores; los avisos no fallan)"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gd
p = json.load(open(sys.argv[1], encoding="utf-8"))
def py(v):
    t = v.get("type")
    if t == "structure": return {c["name"]: py(c) for c in v.get("children", [])}
    if t == "array": return [py(c) for c in v.get("children", [])]
    return v.get("value")
G_ = {v["name"]: py(v) for v in p["variables"]}
D = G_["DatosGame"]
errores, avisos = [], []
def err(m): errores.append(m)
I, A, EN, J = D["Items"], D["Armas"], D["Enemigos"], D["Jugador"]
TL, EST, CONT, RAN = D["TablasLoot"], D.get("Estados", {}), D["Contenedores"], D.get("Ranuras", {})
TIPOS = {"arma", "municion", "accesorio", "reparacion", "pieza", "complemento", "mochila", "material", "valor", "llave", "mejora", "moneda", "arrojadizo", "plano"}
EFECTOS = {"AlijoFilas", "Descuento", "ExtraccionRapida"}  # Efecto de las mejoras (lsProgreso)
MODS = D.get("Modulos", {})  # modulos del Santuario (ADR-032, lsModulos)
def reqok(r):  # un Requiere es una mejora antigua, un plano, "Modulo:Nivel" o una mision entregada
    if r in D.get("Misiones", {}): return True
    k = str(r).split(":")
    if len(k) == 2: return k[0] in MODS and k[1].isdigit() and 1 <= int(k[1]) <= len(MODS[k[0]].get("Niveles", []))
    return I.get(r, {}).get("Tipo") in ("mejora", "plano")
escenas = {l["name"] for l in p["layouts"]}
objetos = {o["name"] for o in p["objects"]} | {o["name"] for l in p["layouts"] for o in l["objects"]}
recursos = {r["name"] for r in p["resources"]["resources"]}
icono = next((o for o in p["objects"] if o["name"] == "UI_Inv_Icono"), None)
anim_icono = {a["name"] for a in (icono or {}).get("animations", [])}
calibres = {a.get("Calibre") for a in A.values() if a.get("Calibre")}
ALM = D.get("Config", {}).get("Almacen", {})  # almacen con cupos por categoria (ADR-031)
ORD = ALM.get("Orden", [])
if not ORD or ORD[0] != "General" or len(set(ORD)) != len(ORD): err("Config.Almacen.Orden: debe empezar por General (la que siempre abre) y no repetir")
for t, c in ALM.get("Categorias", {}).items():
    if c not in ORD or c == "General": err(f"Config.Almacen.Categorias.{t}: categoria '{c}' no esta en Orden (o es General)")
SECC = ALM.get("Secciones", {})  # secciones del alijo, cada una con su cuadricula (ADR-036); General = Config.Inventario.Alijo
for c in ORD:
    if c == "General": continue
    s_ = SECC.get(c)
    if not isinstance(s_, dict) or not all(isinstance(s_.get(k), int) and s_[k] > 0 for k in ("Ancho", "Alto")): err(f"Config.Almacen.Secciones.{c}: faltan Ancho/Alto (enteros > 0)")
for c in SECC:
    if c not in ORD or c == "General": err(f"Config.Almacen.Secciones.{c}: no es una categoria de Orden (General usa Config.Inventario.Alijo)")
for k, d in I.items():
    if d.get("Categoria") and d["Categoria"] not in ORD: err(f"Items.{k}: Categoria '{d['Categoria']}' no esta en Config.Almacen.Orden")
for c in ORD:
    if ("Cat" + c) not in D["Textos"]["Inventario"]: err(f"Textos.Inventario.Cat{c}: falta")
for c, r in (ALM.get("Desbloqueo") or {}).items():  # pestanas del almacen (solo vista): categoria -> "Modulo:Nivel"
    if c not in ORD or c == "General": err(f"Config.Almacen.Desbloqueo.{c}: no es una categoria de Orden (General siempre abierta)")
    if not reqok(r): err(f"Config.Almacen.Desbloqueo.{c}: '{r}' no es una mejora ni Modulo:Nivel valido")
_ppp = D.get("Config", {}).get("Reparacion", {}).get("CreditosPorPunto")
if not isinstance(_ppp, (int, float)) or _ppp <= 0: err("Config.Reparacion.CreditosPorPunto: falta o no es un numero > 0")
for k, m in D.get("Mesas", {}).items():
    for r in m.get("Requiere") or []:
        if not reqok(r): err(f"Mesas.{k}: Requiere '{r}' no es una mejora ni Modulo:Nivel valido")
    for c, cd in (m.get("Categorias") or {}).items():
        for r in cd.get("Requiere") or []:
            if not reqok(r): err(f"Mesas.{k}.Categorias.{c}: Requiere '{r}' no es una mejora ni Modulo:Nivel valido")
        if c not in ((D.get("Textos", {}).get("Fabricar") or {}).get("Categorias") or {}): err(f"Mesas.{k}.Categorias.{c}: falta Textos.Fabricar.Categorias.{c}")
for id_ in ALM.get("MigrarCajas", []):
    if not isinstance(id_, str) or not id_: err("Config.Almacen.MigrarCajas: ids de caja (texto)")
if not D["Contenedores"].get("Almacen", {}).get("Almacen"): err("Contenedores.Almacen: falta el tipo terminal (Almacen = 1)")
BASE = D.get("Config", {}).get("Jugador", {}).get("Base", {})  # lsStats (ADR-030): atributos base del jugador
for k in ("VelocidadAndar", "FactorCorrer", "FactorAgachado", "EnergiaMax", "EnergiaDrenaje", "EnergiaRegen", "EnergiaRegenRetardo", "EnergiaUmbral"):
    if not isinstance(BASE.get(k), (int, float)) or BASE[k] <= 0: err(f"Config.Jugador.Base.{k}: falta o no es un numero > 0")
RO = D.get("Config", {}).get("Jugador", {}).get("Rodar", {})  # rodar (ADR-035): a 20 FPS el paso es Velocidad/20 y debe ser < 32 px (grosor de muro)
for k in ("Velocidad", "Duracion", "Coste", "Recuperacion"):
    if not isinstance(RO.get(k), (int, float)) or RO[k] < 0: err(f"Config.Jugador.Rodar.{k}: falta o es negativo")
if isinstance(RO.get("Velocidad"), (int, float)) and not 0 < RO["Velocidad"] <= 600: err("Config.Jugador.Rodar.Velocidad debe estar entre 1 y 600 (si no atraviesa muros a 20 FPS)")
if RO.get("Inmune") not in (0, 1): err("Config.Jugador.Rodar.Inmune debe ser 0 o 1")
UIc = D.get("Config", {}).get("UI", {})  # panel de lista comun (S7): tema y proveedores de filas
for k in ("Ancho", "Alto", "Separacion", "Opacidad"):
    if not isinstance(UIc.get("Lista", {}).get(k), (int, float)) or UIc["Lista"][k] <= 0: err(f"Config.UI.Lista.{k}: falta o no es > 0")
for k in ("Fondo", "Borde", "FondoFila", "BordeFila"):
    if len(str(UIc.get("Lista", {}).get(k, "")).split(";")) != 3: err(f"Config.UI.Lista.{k}: debe ser 'r;g;b'")
for b_, ks_ in {"Casilla": ("Fondo", "Linea", "Encaja", "Objeto", "Nombre"), "Marco": ("Fondo", "Borde", "Cabecera", "Titulo"), "Boton": ("Fondo", "Borde", "Activo", "Bloqueado", "Marca")}.items():  # aspecto comun (fase 200)
    for k in ks_:
        if not re.fullmatch(r"\d+;\d+;\d+", str(UIc.get(b_, {}).get(k, ""))): err(f"Config.UI.{b_}.{k}: debe ser 'r;g;b'")
for k, pn in (UIc.get("Paneles") or {}).items():
    ps_ = pn.get("Pestanas") or [pn]
    for x in ps_:
        if not re.fullmatch(r"ls[A-Z]\w+", str(x.get("Lib", ""))) or not (x.get("Filas") or x.get("Propio")): err(f"Config.UI.Paneles.{k}: Lib (lsXxx) y Filas (o Propio = la parte que lo dibuja) obligatorios")
    for c_, v_ in [("Vacio", pn.get("Vacio")), ("Ayuda", pn.get("Ayuda"))] + [("Pestanas.Texto", x.get("Texto")) for x in ps_ if x is not pn]:
        a_, _, b_ = str(v_).partition(".")
        if not D.get("Textos", {}).get(a_, {}).get(b_): err(f"Config.UI.Paneles.{k}: {c_} '{v_}' no esta en DatosGame.Textos")
CBT = D.get("Config", {}).get("Combate", {})
for k in ("TiempoSalida", "DistMax", "CosteCorrer", "CosteCorrerFuera"):
    if not isinstance(CBT.get(k), (int, float)) or CBT[k] < 0: err(f"Config.Combate.{k}: falta o es negativo")
if not D.get("Config", {}).get("Tactil", {}).get("Botones", {}).get("Rodar"): err("Config.Tactil.Botones.Rodar falta")
for k, q in D["Config"]["Jugador"]["Habilidades"].items():  # habilidades de movimiento (ADR-160)
    w = f"Config.Jugador.Habilidades.{k}"
    if not 0 < q["Velocidad"] <= 600: err(f"{w}.Velocidad {q['Velocidad']}: a 20 FPS atravesaria un muro (max 600)")
    if q["Distancia"] > RO["Velocidad"] * RO["Duracion"] * 0.7: err(f"{w}.Distancia {q['Distancia']}: casi como rodar")
    if k not in D["Config"]["Jugador"]["Acciones"] or k not in D["Animaciones"]["Player"]["Estados"] or k not in D["Config"]["Tactil"]["Botones"] or k not in D["Config"]["Opciones"]["Lista"]: err(f"{w}: falta su regla en Acciones, su estado en Animaciones.Player, su boton tactil o su tecla")
    for t in ("Sonido", "SonidoGolpe"):
        if q[t] not in D["Sonidos"]: err(f"{w}.{t}: '{q[t]}' no existe")
    for t in ("Efecto", "EfectoGolpe"):
        if q[t] not in D["VFX"]: err(f"{w}.{t}: '{q[t]}' no existe")
_te = D["Config"]["Tactil"].get("Editor") or {}
if not (0 < _te.get("TamMin", 0) <= 100 <= _te.get("TamMax", 0) and 0 < _te.get("OpacidadMin", 0) <= 100 <= _te.get("OpacidadMax", 0) and _te.get("Paso", 0) > 0 and _te.get("Rejilla", 0) > 0): err("Config.Tactil.Editor {TamMin, TamMax, OpacidadMin, OpacidadMax, Paso, Rejilla}: el 100 % tiene que caber entre minimo y maximo")
_tb = list(D["Config"]["Tactil"].get("Botones", {}).items())
for _i, (_n, _b) in enumerate(_tb): # todos con todos, tambien los de panel abierto: al cerrarlo, el dedo queda sobre lo que hubiera debajo
    if _b["R"] < 30 or not (_b["R"] <= _b["X"] <= 1280 - _b["R"] and _b["R"] <= _b["Y"] <= 720 - _b["R"]): err(f"Config.Tactil.Botones.{_n}: R de 30 o mas y entero dentro de la pantalla")
    for _m, _c in _tb[_i + 1:]:
        if ((_b["X"] - _c["X"]) ** 2 + (_b["Y"] - _c["Y"]) ** 2) ** .5 < _b["R"] + _c["R"] + 8: err(f"Config.Tactil.Botones: {_n} y {_m} se tocan (deja 8 px)")
_ti = D["Config"]["Tactil"].get("Inventario") or {} # ADR-166
if D["Config"]["Tactil"].get("Pantalla") not in ("", "scaleOuter"): err("Config.Tactil.Pantalla: \"\" o \"scaleOuter\" (los otros modos pueden dejar cosas fuera)")
if not (_ti.get("Celda", 0) >= D["Config"]["Inventario"]["Celda"] and _ti.get("Margen", 0) >= 84 and 34 <= _ti.get("Boton", 0) <= 36 and _ti.get("Holgura", -1) >= 0 and _ti.get("Alza", -1) >= 0): err("Config.Tactil.Inventario {Celda (tope), Margen de 84 o mas, Boton 34-36, Holgura, Alza}")
for _n, _b in D["Config"]["Tactil"].get("Botones", {}).items():
    if _n in ("Joystick", "*"): err(f"Config.Tactil.Botones.{_n}: nombre reservado")
for k, d in I.items():
    t = d.get("Tipo")
    if t not in TIPOS: err(f"Items.{k}: Tipo desconocido '{t}'")
    for c in ("Nombre", "Ancho", "Alto", "MaxPila", "Valor"):
        if c not in d: err(f"Items.{k}: falta {c}")
    if str(d.get("Rareza")) not in D["Rarezas"]: err(f"Items.{k}: Rareza {d.get('Rareza')} no esta en DatosGame.Rarezas")
    if d.get("Ancho", 1) < 1 or d.get("Alto", 1) < 1 or d.get("MaxPila", 1) < 1: err(f"Items.{k}: Ancho/Alto/MaxPila < 1")
    if d.get("Icono") and d["Icono"] not in anim_icono: err(f"Items.{k}: Icono '{d['Icono']}' no es animacion de UI_Inv_Icono")
    if d.get("Icono") and d["Icono"] not in {a["name"] for a in next(x for x in p["objects"] if x["name"] == "ItemRecolectable")["animations"]}: err(f"Items.{k}: Icono '{d['Icono']}' no es animacion de ItemRecolectable (suelo)")
    if t == "arma" and d.get("ArmaId") not in A: err(f"Items.{k}: ArmaId '{d.get('ArmaId')}' no esta en Armas")
    if t == "municion" and d.get("Calibre") not in calibres: avisos.append(f"Items.{k}: ningun arma usa el calibre '{d.get('Calibre')}'")
    if t == "accesorio":
        if d.get("Ranura") not in RAN: err(f"Items.{k}: Ranura '{d.get('Ranura')}' no esta en DatosGame.Ranuras")
        for a in d.get("Armas") or []:
            if a not in A: err(f"Items.{k}: Armas incluye '{a}' inexistente")
    if t == "mejora":
        for ef, n in (d.get("Efecto") or {}).items():
            if ef not in EFECTOS: err(f"Items.{k}: Efecto '{ef}' desconocido (lsProgreso: {sorted(EFECTOS)})")
            elif not isinstance(n, (int, float)) or n <= 0: err(f"Items.{k}: Efecto.{ef} debe ser > 0")
    if t == "pieza" and d.get("Parte") not in J["Partes"]: err(f"Items.{k}: Parte '{d.get('Parte')}' no esta en Jugador.Partes")
    if t == "mochila" and not (d.get("CapAncho", 0) > 0 and d.get("CapAlto", 0) > 0): err(f"Items.{k}: mochila sin CapAncho/CapAlto")
    if t == "reparacion":
        for e in d.get("Quita") or []:
            if e not in EST: err(f"Items.{k}: Quita '{e}' no esta en Estados")
    for e in ((d.get("Mod") or {}).get("Resist") or {}): 
        if e not in EST: err(f"Items.{k}: Mod.Resist '{e}' no esta en Estados")
for n, te in [(f"Armas.{k}", a.get("Telescopica")) for k, a in A.items()] + [(f"Items.{k}", d.get("Telescopica")) for k, d in I.items()]:
    if te is not None and not (isinstance(te, dict) and all(isinstance(te.get(c), (int, float)) and te[c] > 0 for c in ("Radio", "Oscuro", "Apuntado", "Adelanto", "AdelantoMax")) and te["Oscuro"] <= 1 and te["Apuntado"] < 1): err(f"{n}.Telescopica: Radio, Oscuro (0-1), Apuntado (<1), Adelanto y AdelantoMax > 0")
for k, a in A.items():
    ti = a.get("Tirador")
    if ti is not None and not (0 < ti.get("Predice", 0) <= 1 and ti.get("Fija", 0) >= 0.2 and ti.get("VelocidadBala", 1) > 0): err(f"Armas.{k}.Tirador: Predice (0-1], Fija >= 0.2 (el hueco para esquivar) y VelocidadBala > 0")
    if not a.get("Vista", 1) > 0: err(f"Armas.{k}.Vista: tiene que ser > 0 (1 = la de siempre)")
    if a.get("Calibre") and not any(d.get("Tipo") == "municion" and d.get("Calibre") == a["Calibre"] for d in I.values()): err(f"Armas.{k}: no hay municion de calibre {a['Calibre']}")
    for r in a.get("Ranuras") or []:
        if r not in RAN: err(f"Armas.{k}: ranura '{r}' no esta en Ranuras")
    if not any(d.get("ArmaId") == k for d in I.values()): avisos.append(f"Armas.{k}: ningun objeto la usa (no se puede conseguir)")
    if a.get("TipoProyectil") not in D.get("Proyectiles", {}): err(f"Armas.{k}: TipoProyectil '{a.get('TipoProyectil')}' no esta en Proyectiles")
OBJS = {o["name"] for o in p["objects"]}
def anims(obj): o = next((x for x in p["objects"] if x["name"] == obj), None); return None if o is None else [an["name"] for an in o.get("animations", [])]
# Camara y cinematicas (fase 115, lsCamara / lsCine): escenas, capas, objetos, textos, sonidos y efectos que nombran existen
_ESC = {l["name"]: {y["name"] for y in l["layers"]} for l in p["layouts"]}; _JUEGO = {k: c for k, c in _ESC.items() if "Interfaz" in c}  # Santuario y mapas
def capaok(n, q):
    for k, c in _JUEGO.items():
        if n not in c: err(f"{q}: la capa '{n}' no existe en {k}")
def focook(x, q):
    if x.get("Zoom", 1) <= 0 or x.get("ZoomX", 1) <= 0 or x.get("Duracion", 0) < 0: err(f"{q}: Zoom y ZoomX > 0, Duracion >= 0")
    if x.get("Objeto") and x["Objeto"] not in OBJS: err(f"{q}: el objeto '{x['Objeto']}' no existe")
    if ("X" in x) != ("Y" in x): err(f"{q}: X e Y van juntas")
_CAM = D["Config"].get("Camara", {})
for q, c in [("Config.Camara", _CAM)] + [(f"Config.Camara.Escenas.{k}", {**_CAM, **v}) for k, v in _CAM.get("Escenas", {}).items()]:
    if not (c.get("Zoom", 0) > 0 and c.get("Suavizado", 0) >= 0 and 0 <= c.get("Adelanto", 0) < 1): err(f"{q}: Zoom > 0, Suavizado >= 0 y Adelanto entre 0 y 1")
    if c.get("Objetivo") not in OBJS: err(f"{q}: Objetivo '{c.get('Objetivo')}' no existe")
    for n, y in c.get("Capas", {}).items():
        capaok(n, f"{q}.Capas")
        if not all(isinstance(y.get(z), (int, float)) for z in ("Sigue", "Zoom")): err(f"{q}.Capas.{n}: faltan Sigue y Zoom")
for k in _CAM.get("Escenas", {}):
    if k not in _ESC: err(f"Config.Camara.Escenas: la escena '{k}' no existe")
for k in ("Inventario", "Muerte"): focook(_CAM.get("Focos", {}).get(k) or err(f"Config.Camara.Focos.{k} falta") or {}, f"Config.Camara.Focos.{k}")
_CIN = D.get("Cinematicas", {})
for k, c in _CIN.items():
    if not c.get("Pasos"): err(f"Cinematicas.{k}: sin Pasos")
    if not (isinstance(c.get("Barras"), (int, float)) and isinstance(c.get("Oculta"), list)): err(f"Cinematicas.{k}: faltan Barras (0 = sin barras) y Oculta ([] = nada)")
    for n in c.get("Oculta") or []: capaok(n, f"Cinematicas.{k}.Oculta")
    for n, x in enumerate(c.get("Pasos") or []):
        q, t = f"Cinematicas.{k}.Pasos[{n}]", x.get("Tipo"); focook(x, q)
        if t not in ("Camara", "Mover", "Espera", "Texto", "Sonido", "VFX", "Tunel"): err(f"{q}: Tipo '{t}' no esta en TIPOS de lsCine")
        if t in ("Espera", "Texto") and not x.get("Duracion", 0) > 0: err(f"{q}: Duracion > 0")
        if t == "Mover" and "X" not in x and not x.get("Distancia", 0) > 0: err(f"{q}: Mover necesita Distancia o X e Y")
        if t == "Texto" and x.get("Clave") != "@Mapa" and x.get("Clave") not in D["Textos"].get("Cinematicas", {}): err(f"{q}: Clave '{x.get('Clave')}' no esta en Textos.Cinematicas")
        if t == "Sonido" and x.get("Nombre") not in D.get("Sonidos", {}): err(f"{q}: Sonido '{x.get('Nombre')}' no existe")
        if t == "VFX" and x.get("Id") not in D.get("VFX", {}): err(f"{q}: VFX '{x.get('Id')}' no existe")
for k, x in D["Mapas"].items():
    if x.get("Cinematica") and x["Cinematica"] not in _CIN: err(f"Mapas.{k}.Cinematica: '{x['Cinematica']}' no existe")
for l in p["layouts"]:
    for i in l["instances"]:
        for v in i.get("initialVariables", []) if i["name"] == "ZonaTrigger" else []:
            if v["name"] == "Cinematica" and v.get("value") and v["value"] not in _CIN: err(f"{l['name']}: ZonaTrigger con Cinematica '{v['value']}' inexistente")
# Explosiones y arrojadizos (fase 95, lsExplosivos): Efecto programado en lsExplosivos.EFECTOS, radio/dano coherentes
EFX = {"Dano"}
for k, x in D.get("Explosiones", {}).items():
    if x.get("Efecto", "Dano") not in EFX: err(f"Explosiones.{k}: Efecto '{x.get('Efecto')}' sin programar en lsExplosivos.EFECTOS ({sorted(EFX)})")
    if not (x.get("Radio", 0) > 0 and x.get("Dano", 0) >= x.get("DanoMin", 0) >= 0): err(f"Explosiones.{k}: Radio > 0 y Dano >= DanoMin >= 0")
# Sonido (ADR-055, lsSonido): grupos, fondo de cada escena, y todo el que nombra un sonido (datos, eventos o JS) nombra uno que hay
SON, CS, AUD = D.get("Sonidos", {}), D["Config"].get("Sonido", {}), G_["ConfigGame"]["Audio"]
def suena(donde, n):
    if n and n not in SON: err(f"{donde}: el sonido '{n}' no esta en DatosGame.Sonidos")
for k, v in CS.get("Grupos", {}).items():
    if v not in AUD: err(f"Config.Sonido.Grupos.{k}: ConfigGame.Audio.{v} no existe")
for k, s in SON.items():
    if s.get("Recurso") not in recursos: err(f"Sonidos.{k}: Recurso '{s.get('Recurso')}' no es un recurso del proyecto")
    if s.get("Grupo") not in CS.get("Grupos", {}): err(f"Sonidos.{k}: Grupo '{s.get('Grupo')}' no esta en Config.Sonido.Grupos")
    if not 0 < s.get("Volumen", 1) <= 1: err(f"Sonidos.{k}: Volumen entre 0 y 1")
for k, e in CS.get("Escenas", {}).items():
    if k not in escenas: err(f"Config.Sonido.Escenas.{k}: no existe esa escena")
    for c in ("Musica", "Ambiente"):
        suena(f"Config.Sonido.Escenas.{k}.{c}", e.get(c))
        if e.get(c) in SON and not SON[e[c]].get("Bucle"): err(f"Config.Sonido.Escenas.{k}.{c}: '{e[c]}' necesita Bucle = 1")
for k, s in SON.items():
    for v in s.get("Variantes", []):
        if v not in recursos: err(f"Sonidos.{k}.Variantes: '{v}' no es un recurso del proyecto (Herramientas/sonidos.py --variantes)")
    if s.get("Prioridad", 1) not in (0, 1, 2): err(f"Sonidos.{k}: Prioridad 0, 1 o 2")
for c in ("Combate", "Extraccion"):
    suena(f"Config.Sonido.Tension.{c}", CS["Tension"].get(c))
    if CS["Tension"].get(c) in SON and not SON[CS["Tension"][c]].get("Bucle"): err(f"Config.Sonido.Tension.{c}: necesita Bucle = 1")
VOC = D["Config"]["Voces"]
_ME = D["Config"]["Marcas"]["Enemigo"]
if not D["Config"]["IA"].get("Rincon", 0) > 0: err("Config.IA.Rincon > 0 (px entre lo que miran dos que te buscan)")
if not (D["Config"]["IA"].get("AvisoTarda", -1) >= 0 and _ME["Radio"] > 0 and _ME["Dura"] >= 0 and _ME["Cada"] > 0): err("Config.IA.AvisoTarda >= 0 y Config.Marcas.Enemigo {Radio > 0, Dura >= 0 (0 = sin marca), Cada > 0}")
for k, v in VOC.items():
    if k == "Calla": continue
    for c in ("Pasos", "Duda", "Alerta", "Prepara", "Muerte"): suena(f"Config.Voces.{k}.{c}", v.get(c))
    if v.get("Pasos") and not v.get("Paso", 0) > 0 or not v.get("Tono", 0) > 0: err(f"Config.Voces.{k}: Paso y Tono mayores que 0")
for k, e in D["Enemigos"].items():
    if e["Config"].get("Voz") not in VOC: err(f"Enemigos.{k}.Config.Voz: '{e['Config'].get('Voz')}' no esta en Config.Voces")
suena("Config.FeedbackArma.Sonido", D["Config"]["FeedbackArma"].get("Sonido"))
for k, x in D["Armas"].items(): suena(f"Armas.{k}.Feedback.Sonido", x.get("Feedback", {}).get("Sonido"))
for k, x in D["Items"].items(): suena(f"Items.{k}.Sonido", x.get("Sonido"))
for k in ("Normal", "Raro"): suena(f"Config.Saqueo.Sonido.{k}", D["Config"]["Saqueo"]["Sonido"].get(k))
for k, s in EST.items(): suena(f"Estados.{k}.Sonido", s.get("Sonido"))
_ev = json.dumps([p["externalEvents"], [l["events"] for l in p["layouts"]]], ensure_ascii=False)
for n in re.findall(r'"Temporal\.Sonido\.(?:Tocar|Parar)", "\\"(\w+)\\""', _ev) + re.findall(r'(?:lsSonido\.tocar|suena|sonido)\((?:\w+, )?\\"(\w+)', _ev): suena("Eventos", n)
if re.search(r'"value": "(?:PlaySound|PlayMusic)', _ev): err("Un evento usa PlaySound/PlayMusic: anade el sonido a DatosGame.Sonidos y su nombre a Temporal.Sonido.Tocar")
# Transiciones (ADR-056)
for k, t in D.get("Transiciones", {}).items():
    if t.get("Estilo") not in ("barras", "fundido", "cortina", "glitch", "tele"): err(f"Transiciones.{k}: Estilo '{t.get('Estilo')}' desconocido")
    for c in ("SonidoSalida", "SonidoMientras", "SonidoEntrada"): suena(f"Transiciones.{k}.{c}", t.get(c))
    if t.get("SonidoMientras") in SON and not SON[t["SonidoMientras"]].get("Bucle"): err(f"Transiciones.{k}.SonidoMientras: necesita Bucle = 1")
_ct = G_["ConfigGame"]["Transicion"]
for q, v in [("ConfigGame.Transicion.PorDefecto", _ct["PorDefecto"]), ("Menus.Config.Intro.Transicion", G_["Menus"]["Config"]["Intro"]["Transicion"])] + [("ConfigGame.Transicion.PorDestino." + k, v) for k, v in _ct["PorDestino"].items()]:
    if v not in D.get("Transiciones", {}): err(f"{q}: la transicion '{v}' no existe")
for l in p["layouts"]:
    _fx = {y["name"]: [e["name"] for e in y["effects"]] for y in l["layers"]}  # los nombres que enciende y apaga lsOpciones (opcion Efecto de tele)
    if "CRT" not in _fx[""] or ("Pausa" in _fx and "CTR" not in _fx["Pausa"]): err(f"{l['name']}: el filtro de tele va en la capa base (CRT) y en Pausa (CTR): el motor solo lo dibuja donde la capa tiene contenido")
    if l["layers"][-1]["name"] != "Transicion": err(f"{l['name']}: la capa mas alta debe ser Transicion (con el efecto CRT Estatica)")
    if l.get("stopSoundsOnStartup"): err(f"{l['name']}: quitar «parar musica y sonidos al empezar la escena» (lo hace lsSonido)")
# Archivos de recursos (solo si el JSON esta en la carpeta del proyecto)
_dir = os.path.dirname(os.path.abspath(sys.argv[1]))
if os.path.isdir(os.path.join(_dir, "assets")):
    for r in p["resources"]["resources"]:
        if not os.path.exists(os.path.join(_dir, r["file"])): err(f"Recurso {r['name']}: falta el archivo {r['file']}")
# Efectos (fase 109, lsFx): objeto, animacion y sonido existen; todo el que nombra un efecto nombra uno que hay
VF = D.get("VFX", {})
for k, x in VF.items():
    if x.get("Objeto") and (anims(x["Objeto"]) is None or (x.get("Animacion") and x["Animacion"] not in anims(x["Objeto"]))): err(f"VFX.{k}: {x['Objeto']}/{x.get('Animacion')} no existe")
    if x.get("Sonido") and x["Sonido"] not in D.get("Sonidos", {}): err(f"VFX.{k}: Sonido '{x['Sonido']}' no esta en Sonidos")
_cv = D["Config"]["VFX"]
_usan = [("Config.VFX.Muro", _cv["Muro"])] + [(f"{q}.{c}", x[c]) for q, x in [(f"Config.Familias.{k}", x) for k, x in D["Config"]["Familias"].items()] + [(f"Armas.{k}.Feedback", x.get("Feedback") or {}) for k, x in D["Armas"].items()] for c in ("Fogonazo", "Casquillo") if c in x] + [(f"Config.VFX.{b}.{c}", v) for b in ("Jugador", "Enemigo") for c, v in _cv[b].items()]
_usan += [(f"{r}.{k}.VFX.{c}", v) for r in ("Enemigos", "Jefes") for k, x in D[r].items() for c, v in (x.get("VFX") or {}).items()]
_usan += [(f"Explosiones.{k}.VFX", x.get("VFX")) for k, x in D.get("Explosiones", {}).items()] + [(f"Mapas.{k}.Ambiente", a.get("VFX")) for k, x in D["Mapas"].items() for a in x.get("Ambiente") or []]
for q, v in _usan:
    if v and v not in VF: err(f"{q}: '{v}' no esta en VFX")
for k, it in I.items():
    if it.get("Tipo") != "arrojadizo": continue
    if it.get("Explosion") not in D.get("Explosiones", {}): err(f"Items.{k}: Explosion '{it.get('Explosion')}' no esta en Explosiones")
    L_ = it.get("Lanzar") or {}
    if not all(L_.get(c, 0) > 0 for c in ("Alcance", "Velocidad", "Mecha")): err(f"Items.{k}: Lanzar necesita Alcance, Velocidad y Mecha > 0")
    if anims(L_.get("Objeto", "Arrojadizo")) is None or (L_.get("Animacion") and L_["Animacion"] not in anims(L_.get("Objeto", "Arrojadizo"))): err(f"Items.{k}: Lanzar.Objeto/Animacion no existe")
for k, pr in D.get("Proyectiles", {}).items():
    if pr.get("Objeto") not in OBJS: err(f"Proyectiles.{k}: Objeto '{pr.get('Objeto')}' no existe")
    o = next((x for x in p["objects"] if x["name"] == pr.get("Objeto")), None)
    if o and pr.get("Animacion") not in [an["name"] for an in o.get("animations", [])]: err(f"Proyectiles.{k}: el objeto {pr['Objeto']} no tiene la animacion '{pr.get('Animacion')}'")
    if not 0 < pr.get("Velocidad", 0) <= 1000: err(f"Proyectiles.{k}: Velocidad entre 1 y 1000 (StartingSpeed del comportamiento)")
    if pr.get("Explosion") and pr["Explosion"] not in D.get("Explosiones", {}): err(f"Proyectiles.{k}: Explosion '{pr['Explosion']}' no esta en Explosiones")
    suena(f"Armas.{k}.Feedback.Sonido", (a.get("Feedback") or {}).get("Sonido"))
for k, t in TL.items():
    for e in t.get("Entradas", []):
        if e.get("ItemId") == "": continue  # entrada "nada" (con su Peso)
        if e.get("ItemId") not in I: err(f"TablasLoot.{k}: ItemId '{e.get('ItemId')}' inexistente")
        if e.get("Min", 1) > e.get("Max", 1) or e.get("Peso", 1) <= 0: err(f"TablasLoot.{k}: {e.get('ItemId')} Min>Max o Peso<=0")
usadas = set()
def tabla(origen, n):
    usadas.add(n)
    if n and n not in TL: err(f"{origen}: TablaLoot '{n}' no esta en TablasLoot")
for k, c in CONT.items(): tabla(f"Contenedores.{k}", c.get("TablaLoot"))
# Niveles por tiles (ADR-062, lsNivel): tiles y luces de cada tema, tema de cada mapa y zonas de botin
TEM, ZB = D.get("Temas", {}), D.get("ZonasBotin", {}); LAY = {l["name"]: l for l in p["layouts"]}
for k, t in TEM.items():
    if t.get("Tiles", "") and t["Tiles"] not in recursos: err(f"Temas.{k}: Tiles '{t['Tiles']}' no es un recurso")
    if t.get("Ambiente") and not re.fullmatch(r"\d+;\d+;\d+", t["Ambiente"]): err(f"Temas.{k}: Ambiente = \"r;g;b\" o \"\" (sin luces)")
    if not isinstance(t.get("SinSombra"), list) or any("Radio" not in t.get(c, {}) for c in ("LuzJugador", "Cono")): err(f"Temas.{k}: falta SinSombra (lista), LuzJugador.Radio o Cono.Radio")
    for x in t.get("Luces") or []:
        if not (x.get("Radio", 0) > 0 and x.get("Tile", -1) >= 0): err(f"Temas.{k}.Luces, tile {x.get('Tile')}: Tile y Radio > 0")
    for x in t.get("Pisos") or []:
        if x.get("Paso") not in D["Sonidos"] or x.get("Efecto", "") not in {"", *D["VFX"]}: err(f"Temas.{k}.Pisos {x.get('Tiles')}: Paso es un sonido de Sonidos y Efecto, uno de VFX")
    if any(q % 8 for q in t.get("Animados", {}).get("Tiles", [])): err(f"Temas.{k}.Animados: cada tile es el primero de su fila (multiplo de 8)")
    for x in t.get("Altos") or []:  # lo que sobresale de un tile solido (lsVision, Docs/30)
        if x.get("Animacion") not in {a["name"] for o in p["objects"] if o["name"] == "Alto" for a in o["animations"]} or not (8 <= x.get("Tile", -1) <= 15 and 0 <= x.get("Opacidad", -1) <= 255 and x.get("Base", -1) >= 0): err(f"Temas.{k}.Altos, tile {x.get('Tile')}: Animacion del objeto Alto, Tile solido 8-15, Base >= 0 y Opacidad 0-255")
# Salas que cambian (Docs/29): cada version es un rectangulo de letras de la leyenda con el suelo libre unido
LEY = D["Config"].get("Salas", {}).get("Leyenda", {})
for g, vs in D.get("VersionesSala", {}).items():
    for k, x in vs.items():
        w, f = f"VersionesSala.{g}.{k}", x.get("Plano") or [""]
        if not (x.get("Peso", 0) > 0 and x.get("Luz") in (0, 1)) or len({len(q) for q in f}) != 1 or not f[0]: err(f"{w}: Peso > 0, Luz 0/1 y Plano con filas iguales"); continue
        if x.get("Gira", 0) not in (0, 1) or (x.get("Gira") and len(f) != len(f[0])): err(f"{w}: Gira 0/1, y solo con un Plano cuadrado")
        if set("".join(f)) - set(LEY) - {"."}: err(f"{w}: letras que no estan en Config.Salas.Leyenda: {sorted(set(''.join(f)) - set(LEY) - {'.'})}")
    if len({(len(x["Plano"]), len(x["Plano"][0])) for x in vs.values()}) != 1: err(f"VersionesSala.{g}: todas sus versiones miden lo mismo")
# Reparto de mapas (ADR-098, Docs/37): puntos de interes y reglas de cada mapa
def _llega(f):  # casillas del Plano a las que se llega desde fuera (alrededor siempre queda un borde libre)
    F, C = len(f) + 2, len(f[0]) + 2; g = ["." * C] + ["." + q + "." for q in f] + ["." * C]; v, pila = {(0, 0)}, [(0, 0)]
    while pila:
        a, b = pila.pop()
        for z in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if 0 <= z[0] < F and 0 <= z[1] < C and z not in v:
                v.add(z)
                if g[z[0]][z[1]] not in SOLIDO: pila.append(z)
    return {(a - 1, b - 1) for a, b in v}
SOLIDO = {l for l, x in LEY.items() if "Colisiones" in x} | set("S123456789") | {l for x in D["PuntosInteres"].values() for l in x.get("Muebles") or {}}
for k, x in D.get("PuntosInteres", {}).items():
    w, f, l = f"PuntosInteres.{k}", x.get("Plano") or [""], "".join(x.get("Plano") or []); n = "".join(str(i + 1) for i in range(len(x.get("Cajas") or []))); mb = x.get("Muebles") or {}; ml = "".join(mb)
    if x.get("Importancia") not in (1, 2, 3) or not x.get("Categoria"): err(f"{w}: Categoria e Importancia 1-3")
    if len({len(q) for q in f}) != 1 or not 1 <= len(f) <= 5 or not 1 <= len(f[0]) <= 5: err(f"{w}: Plano de filas iguales, como mucho 5 x 5"); continue
    if set(l) - set(LEY) - set(".ES" + n + ml): err(f"{w}: letras del Plano sin significado: {sorted(set(l) - set(LEY) - set('.ES' + n + ml))}")
    if set(ml) & (set(LEY) | set(".ES123456789")) or set(ml) - set(l) or any(len(a) != 1 or "Sitio" not in D["Contenedores"].get(b, {}) for a, b in mb.items()): err(f"{w}: Muebles {{letra libre que salga en el Plano: tipo de Contenedores con Sitio}}")
    if any(l.count(c) != 1 for c in n): err(f"{w}: cada caja sale una vez en el Plano")
    if ("E" in l) != bool(x.get("Encuentro")) or ("S" in l) != bool(x.get("Suelto")) or l.count("E") > 1: err(f"{w}: E en el Plano si y solo si hay Encuentro (una), S si y solo si hay Suelto")
    if x.get("Suelto") and "Sitio" not in D["Contenedores"].get(x.get("Mueble"), {}): err(f"{w}: con Suelto hace falta Mueble, un tipo de Contenedores con Sitio")
    if x.get("Encuentro") and x["Encuentro"] not in D["Encuentros"]: err(f"{w}: Encuentro '{x['Encuentro']}' inexistente")
    for t in [x.get("Suelto")] + [c.get("Tabla") for c in x.get("Cajas") or []]:
        if t and t not in D["TablasLoot"]: err(f"{w}: TablaLoot '{t}' inexistente")
    for c in x.get("Cajas") or []:
        if c.get("Tipo") not in D["Contenedores"]: err(f"{w}: contenedor '{c.get('Tipo')}' inexistente")
    if [1 for a, q in enumerate(f) for b, c in enumerate(q) if c in ".ES" + n + ml and (a, b) not in _llega(f)]: err(f"{w}: hay casillas del Plano a las que no se llega")
    if x.get("Peligro") and (x["Peligro"] not in D["Peligros"] or not x.get("Cajas")): err(f"{w}: Peligro '{x['Peligro']}' inexistente, o sin una caja de premio")
# Zonas peligrosas (fase 221)
for k, x in D["Peligros"].items():
    w = f"Peligros.{k}"
    if not re.fullmatch(r"\d+;\d+;\d+", x.get("Color", "")): err(f"{w}: Color 'r;g;b'")
    if x.get("Estado") and x["Estado"] not in EST: err(f"{w}: Estado '{x['Estado']}' inexistente")
    if not x.get("Estado") and not x.get("Golpe", 0) > 0: err(f"{w}: sin Estado ni Golpe no hace nada")
    if x.get("Golpe", 0) > 0 and (not x.get("Cada", 0) > 0 or not D["Textos"]["Resumen"]["Causas"].get(k)): err(f"{w}: un Golpe necesita Cada > 0 y su Textos.Resumen.Causas")
    if x.get("Descanso", 0) > 0 and not (x.get("Activo", 0) > 0 and 0 < x.get("Aviso", 0) <= x["Descanso"]): err(f"{w}: con Descanso, Activo > 0 y Aviso entre 0 y Descanso")
    if x.get("Sonido") and x["Sonido"] not in D["Sonidos"]: err(f"{w}: Sonido '{x['Sonido']}' inexistente")
    if k not in D["Textos"]["Zonas"]: err(f"{w}: sin nombre en Textos.Zonas")
for _i in D["PuntosInteres"]:
    if _i not in D["Textos"]["Mapa"]["Interes"]: err(f"PuntosInteres.{_i}: sin nombre en Textos.Mapa.Interes (sale en el mapa)")
if set(LEY) & set("ES123456789"): err("Config.Salas.Leyenda: E, S y 1-9 son de los Planos de PuntosInteres")
_TE = D["Config"]["Mapa"]["Terminal"]
_M = D["Config"]["Mapa"]
if not (_M["Marcas"] >= 1 and 0 < _M["Andando"] <= 1 and {"Margen", "Tam", "Texto", "Cerca"} <= set(_M["Guia"]) and all(q["X"] >= 0 and q["X"] + q["Ancho"] <= 1280 and q["Y"] + q["Alto"] <= 720 for q in (_M["Panel"], _M["PanelTactil"]))): err("Config.Mapa: Marcas >= 1, Andando 0-1, Guia {Margen, Tam, Texto, Cerca} y paneles dentro de la pantalla")
if not D["Config"]["Red"]["Regalo"]["Rango"] > 0: err("Config.Red.Regalo: Rango > 0 (px)")
for _k, _p in D["Puertas"].items():
    if not 0 <= _p.get("Abierta", 0) <= 1 or (_p.get("Abierta") and _p["Cierra"]): err(f"Puertas.{_k}.Abierta: 0-1, y solo en una que no se cierre sola")
if not (_TE["Ruido"] >= 0 and _TE["Sonido"] in D["Sonidos"] and _TE["Luz"]["Radio"] > 0): err("Config.Mapa.Terminal: Ruido >= 0 (px), Sonido de DatosGame.Sonidos y Luz {Radio, Color}")
for k, m in D["Mapas"].items():
    r = m.get("Reparto")
    if not r: continue
    w = f"Mapas.{k}.Reparto"; q = lambda a, *c: all(isinstance((r.get(a) or {}).get(x), (int, float)) and r[a][x] >= 0 for x in c)
    if set(r) - {"Sectores", "Salidas", "Pasos", "Terminales", "Interes", "Cajas", "Muebles", "Enemigos", "PorZona"} or not 0 < r.get("PorZona", 1) <= 1 or len(r.get("Sectores") or []) != 2 or min(r["Sectores"]) < 1: err(f"{w}: Sectores [columnas, filas] y solo Salidas, Pasos, Terminales, Interes, Cajas, Muebles, Enemigos y PorZona (0-1]"); continue
    if "Salidas" in r and (not q("Salidas", "Separacion", "Entrada") or r["Salidas"].get("Rutas") not in (1, 2) or not 0 <= (r["Salidas"].get("Interruptor") or {}).get("Min", -1) < r["Salidas"]["Interruptor"].get("Max", 0)): err(f"{w}.Salidas: Separacion, Entrada, Rutas 1-2 e Interruptor (Min < Max)")
    if "Terminales" in r and (not q("Terminales", "Cantidad", "Separacion", "Entrada") or k not in D["Cartografia"]): err(f"{w}.Terminales: Cantidad, Separacion y Entrada, y el mapa con plano (Herramientas/cartografia.py)")
    if "Muebles" in r and not q("Muebles", "Cantidad", "Separacion"): err(f"{w}.Muebles: Cantidad, Separacion y Lista")
    if "Cajas" in r and not q("Cajas", "Separacion"): err(f"{w}.Cajas: Separacion")
    if "Interes" in r and (not q("Interes", "Presupuesto", "Separacion", "Entrada") or any(z.get("Id") not in D.get("PuntosInteres", {}) or not z.get("Peso", 0) > 0 for z in r["Interes"].get("Lista") or [{}])): err(f"{w}.Interes: Presupuesto, Separacion, Entrada y Lista de PuntosInteres con Peso > 0")
    if "Enemigos" in r and (not q("Enemigos", "Separacion", "Entrada", "Relleno") or r["Enemigos"]["Relleno"] > 1 or any(z.get("Encuentro") not in D["Encuentros"] or not z.get("Peso", 0) > 0 or not 0 <= z.get("Lejos", 0) <= 1 for z in r["Enemigos"].get("Encuentros") or [{}])): err(f"{w}.Enemigos: Separacion, Entrada, Relleno 0-1 y Encuentros que existan, con Peso > 0 y Lejos 0-1")
    if "Salidas" in r and not any(d["Tipo"] == "Libre" for d in (m.get("Ficha") or {}).get("Extracciones") or []): avisos.append(f"{w}: el mapa no tiene ninguna salida Libre")
# Sectores con papel y varios planos por mapa (ADR-168 y 169, Docs/39)
_PES = ("Enemigos", "Cajas", "Buenas", "Muebles", "Terminales", "Salidas", "Piden", "Pasos", "Eventos")
for k, x in D["Papeles"].items():
    if set(x) - {"Riesgo", "Interes", "Lugares", "Segura", *_PES} or x.get("Segura", 1) not in (0, 1) or x.get("Riesgo") not in (1, 2, 3) or any(not isinstance(x.get(c), (int, float)) or x[c] < 0 for c in _PES) or len(x.get("Interes") or []) != 3 or min(x["Interes"]) < 0: err(f"Papeles.{k}: Riesgo 1-3, {', '.join(_PES)} de 0 en adelante e Interes con tres numeros")
    if set(x.get("Lugares") or {}) - {q["Categoria"] for q in D["PuntosInteres"].values()}: err(f"Papeles.{k}.Lugares: una categoria que no tiene ningun punto de interes")
    if x.get("Riesgo") == 3 and (x.get("Salidas") or x.get("Pasos")): err(f"Papeles.{k}: en alto riesgo no van salidas libres ni pasos entre mapas")
for k, m in D["Mapas"].items():
    pl = m.get("Planos") or {}
    for e, q in pl.items():
        w = f"Mapas.{k}.Planos.{e}"; s = q.get("Sectores") or []
        if e not in escenas: err(f"{w}: no existe esa escena")
        if not q: continue
        if len({x["Id"] for x in s}) != len(s) or any(not x["Papeles"] or set(x["Papeles"]) - set(D["Papeles"]) for x in s): err(f"{w}: Sectores con Id unico y Papeles de DatosGame.Papeles")
        if set(q["Celdas"]) - {" "} != {chr(65 + i) for i in range(len(s))}: err(f"{w}.Celdas: una letra por sector (A = el primero) y todas usadas")
        if not any(set(x["Papeles"]) & {"Entrada"} for x in s) or not any(all(D["Papeles"][z]["Salidas"] > 0 for z in x["Papeles"]) for x in s): err(f"{w}: hace falta un sector de Entrada y otro donde siempre quepa una salida libre")
    if pl and m["Escena"] not in pl: err(f"Mapas.{k}.Planos: falta el de su Escena")
    if len(pl) > 1 and (m.get("Jefes") or m.get("Ambiente")): err(f"Mapas.{k}: con varios planos no valen Jefes ni Ambiente en un punto fijo (X, Y); un jefe, por Eventos")
    if len(pl) > 1 and any((e.get("Donde") or {}).get("X") is not None for z in D["Misiones"].values() for e in z.get("Eventos") or [] if e.get("Mapa", k) == k): err(f"Mapas.{k}: tiene varios planos y una mision usa Donde X, Y")
for k, x in D.get("PuntosInteres", {}).items():  # los peligrosos esperan a su nivel (ADR-129)
    if not x.get("Peligro") and not any(z.get("Id") == k for m in D["Mapas"].values() for z in ((m.get("Reparto") or {}).get("Interes") or {}).get("Lista") or []): avisos.append(f"PuntosInteres.{k}: ningun mapa lo tiene en su lista")
if G_["ConfigGame"]["Debug"].get("Semilla") or G_["ConfigGame"]["Debug"].get("Evento"): avisos.append("ConfigGame.Debug: Semilla o Evento puestos; antes de publicar, 0 y vacio")
_VS = D["Config"].get("Vision", {})
if not (_VS.get("Rapidez", 0) > 0 and 0 <= _VS.get("Opacidad", -1) <= 255 and _VS.get("CercaTecho", -1) >= 0 and _VS.get("Silueta", {}).get("Alcance", -1) >= 0 and _VS["Silueta"].get("Cada", 0) > 0): err("Config.Vision: Rapidez > 0, Opacidad 0-255, CercaTecho >= 0, Silueta.Alcance >= 0 y Silueta.Cada > 0")
# Punteria (ADR-071) y granadas de enemigos (ADR-070)
_PU = D["Config"].get("Punteria", {})
if any(not isinstance(_PU.get(c), (int, float)) for c in ("Agrupa", "Apuntado", "Calor", "CalorBaja", "CalorMax", "Moverse", "Perdigones", "Soltar", "Tiempo", "Velocidad")) or min(_PU["Tiempo"], _PU["Soltar"], _PU["Velocidad"]) <= 0: err("Config.Punteria: falta un numero, o Tiempo, Soltar o Velocidad no son > 0")
for k, e in EN.items():
    g = (e.get("Combate") or {}).get("Granada")
    if g and (I.get(g.get("ItemId"), {}).get("Tipo") != "arrojadizo" or g.get("Explosion") not in D["Explosiones"] or min(g.get("Cantidad", 0), g.get("Cada", 0), g.get("Oculto", 0)) <= 0): err(f"Enemigos.{k}.Combate.Granada: ItemId arrojadizo, Explosion de Explosiones, Cantidad, Cada y Oculto > 0")
# Capas de las escenas jugables: base, Lighting (oscurece solo el mundo) y Avisos (barras y lupas, sin oscurecer). Cada tipo de cosa va siempre en su orden Z
for _l in p["layouts"]:  # fase 241: un paso o una salida copiados de otra instancia heredaban su tamano y su transparencia
    for _i in _l["instances"]:
        if _i["name"] in ("Portal", "PuntoExtraccion", "Interruptor") and (_i.get("opacity", 255) != 255 or _i["name"] == "Portal" and _i["customSize"]): err(f"{_l['name']}: {_i['name']} en ({_i['x']}, {_i['y']}) va estirado o transparente")
for _k, _q in D["Portales"].items():  # forma de un paso entre mapas (fase 231)
    if _k not in {a["name"] for o in p["objects"] if o["name"] == "Portal" for a in o["animations"]}: err(f"Portales.{_k}: el objeto Portal no tiene esa animacion (Herramientas/arte_mundo.py)")
    if not (_q.get("Luz") or {}).get("Radio") or not re.fullmatch(r"\d+;\d+;\d+", _q["Luz"].get("Color", "")): err(f"Portales.{_k}: Luz lleva Radio y Color (r;g;b)")
    if not D["Textos"]["Portales"].get(_k) or _q["Sonido"] not in D["Sonidos"] or _q["Transicion"] not in D["Transiciones"]: err(f"Portales.{_k}: falta su texto en Textos.Portales, su Sonido o su Transicion")
ORDENZ = {"Suelos": 0, "Decoraciones": 1, "PuntoExtraccion": 2, "Colisiones": 3, "Portal": 4, "Contenedor": 4, "Puerta": 4}
for l in p["layouts"]:
    if l["name"].startswith("Menu_"): continue
    if [x["name"] for x in l["layers"]][1:3] != ["Lighting", "Avisos"] or not l["layers"][1]["isLightingLayer"]: err(f"{l['name']}: encima de la capa base van Lighting (de iluminacion) y Avisos, en ese orden")
    for i in l["instances"]:
        if i["name"] in ORDENZ and i["zOrder"] != ORDENZ[i["name"]]: err(f"{l['name']}: {i['name']} ({i['x']:.0f}, {i['y']:.0f}) con orden Z {i['zOrder']}; debe ser {ORDENZ[i['name']]}")
        if i["name"] == "LuzNivel" and i["layer"] != "Lighting": err(f"{l['name']}: LuzNivel fuera de la capa Lighting")
# Menu de pausa: para y reanuda las dos capas con mundo. Un enemigo con silueta esta en Avisos: si esa capa sigue, anda en pausa (fase 188)
def _esc(evs):
    for e in evs:
        yield [q["parameters"][1:] for q in e.get("actions", []) if q["type"]["value"] == "ChangeLayerTimeScale"]; yield from _esc(e.get("events", []))
_pau = sorted(q for l in _esc(next(x["events"] for x in p["externalEvents"] if x["name"] == "Sis_EstadosGame")) for q in l)
if _pau != sorted([c, v] for c in ("", '"Avisos"') for v in ("0", "1")): err("Sis_EstadosGame: la pausa debe parar (0) y reanudar (1) la capa base y Avisos")
# Puertas (ADR-063, lsPuertas): datos, animaciones y que hace cada enemigo
PU = D.get("Puertas", {}); _ap = {a["name"]: a for o in p["objects"] if o["name"] == "Puerta" for a in o["animations"]}
for k, d in PU.items():
    if not d.get("Nombre") or d.get("Robots") not in (0, 1) or not d.get("Duracion", 0) > 0 or min(d.get("Vida", -1), d.get("Cierra", -1)) < 0: err(f"Puertas.{k}: Nombre, Robots 0/1, Duracion > 0, Vida y Cierra >= 0")
    for c in ("Abrir", "Cerrar", "Golpe", "Romper"): suena(f"Puertas.{k}.Sonidos.{c}", d.get("Sonidos", {}).get(c))
    for v in ("_H", "_V"):
        a = _ap.pop(k + v, None)
        if not a or len(a["directions"][0]["sprites"]) < 3: err(f"Puertas.{k}: al objeto Puerta le falta la animacion {k + v} (cerrada, ..., abierta, rota)")
for a in _ap: err(f"Objeto Puerta: la animacion {a} no es <Tipo>_H ni <Tipo>_V de DatosGame.Puertas")
for k, e in EN.items():
    if e["IA"].get("Puertas") not in ("", "abre", "rompe"): err(f"Enemigos.{k}.IA.Puertas: \"abre\", \"rompe\" o \"\"")
for o in p["objects"]:
    if o["name"] != "Contenedor": continue
    for k in CONT:
        if k in ("Cuerpo", "Prueba"): continue
        a = next((a for a in o["animations"] if a["name"] == k), None)
        if not a or len(a["directions"][0]["sprites"]) != 2: err(f"Contenedores.{k}: al objeto Contenedor le falta la animacion {k} con 2 fotogramas (cerrada y abierta)")
for k, z in ZB.items():
    if not D["Textos"].get("Zonas", {}).get(k): err(f"Textos.Zonas.{k}: falta")
    for c, n in (z.get("Tablas") or {}).items():
        tabla(f"ZonasBotin.{k}", n)
        if c not in CONT: err(f"ZonasBotin.{k}: '{c}' no es un tipo de Contenedores")
for k, c in CONT.items():  # muebles (fase 224)
    if c.get("Sitio") not in (None, "Suelo", "Muro", "Pared") or c.get("Tiradas", 1) < 1: err(f"Contenedores.{k}: Sitio Suelo, Muro o Pared, y Tiradas de 1 en adelante")
    if "Sitio" in c and c["Ancho"] * c["Alto"] < c["Tiradas"] * 2: avisos.append(f"Contenedores.{k}: pequeño para {c['Tiradas']} tiradas")
for _w, _m in [(f"ZonasBotin.{k}", z.get("Muebles")) for k, z in ZB.items()] + [(f"Mapas.{k}.Reparto", (m.get("Reparto") or {}).get("Muebles")) for k, m in D["Mapas"].items()]:
    if _m and (not _m.get("Cantidad", 0) > 0 or any("Sitio" not in CONT.get(q.get("Tipo"), {}) or not q.get("Peso", 0) > 0 for q in _m.get("Lista") or [{}])): err(f"{_w}.Muebles: Cantidad > 0 y Lista [{{Tipo de Contenedores con Sitio, Peso > 0}}]")
for _w, _s in [(f"ZonasBotin.{k}", z.get("Suelto")) for k, z in ZB.items()] + [(f"Mapas.{k}", m.get("Suelto")) for k, m in D["Mapas"].items()]:  # botin suelto (fase 144)
    if not _s: continue
    tabla(_w + ".Suelto", _s.get("Tabla"))
    if not 0 <= _s.get("Min", -1) <= _s.get("Max", -1): err(f"{_w}.Suelto: Min <= Max")
_MU = {k for t in TEM.values() for k in t.get("Sitios", {})} | {"Suelo"}  # sitios donde puede salir un objeto (fase 149)
for k, t in TEM.items():
    if set(t.get("Sitios", {})) != _MU - {"Suelo"} or not all(t["Sitios"].values()): err(f"Temas.{k}: Sitios tiene que tener los mismos muebles que los demas temas, con algun tile")
for _w, _s in [(f"Config.Sitios.{k}", v) for k, v in D["Config"]["Sitios"].items()] + [(f"Items.{k}.Sitio", d["Sitio"]) for k, d in D["Items"].items() if "Sitio" in d]:
    if not _s or set(_s) - _MU: err(f"{_w}: usa {sorted(_MU)}")
for t in sorted({d["Tipo"] for d in D["Items"].values()} - set(D["Config"]["Sitios"])): err(f"Config.Sitios: falta el tipo '{t}'")
for k, m in D["Mapas"].items():
    if not m.get("Tema"): continue
    if m["Tema"] not in TEM: err(f"Mapas.{k}: Tema '{m['Tema']}' no esta en Temas"); continue
    for l, o in ((LAY[e], o) for e in gd.planos_de(D, k) if e in LAY for o in LAY[e]["objects"]):
        if o["type"] == "TileMap::SimpleTileMap" and o["content"]["atlasImage"] != TEM[m["Tema"]].get("Tiles"): err(f"{l['name']}: {o['name']} no usa la imagen de su tema")
for l in p["layouts"]:
    for i in l["instances"]:
        for v in i.get("initialVariables", []) if i["name"] == "ZonaTrigger" else []:
            if v["name"] == "Botin" and v.get("value") and v["value"] not in ZB: err(f"{l['name']}: ZonaTrigger con Botin '{v['value']}' que no esta en ZonasBotin")
            if v["name"] == "Interior" and v.get("value") and v["value"] not in D.get("Interiores", {}): err(f"{l['name']}: ZonaTrigger con Interior '{v['value']}' que no esta en Interiores")
            if v["name"] == "Peligro" and v.get("value") and v["value"] not in D["Peligros"]: err(f"{l['name']}: ZonaTrigger con Peligro '{v['value']}' que no esta en Peligros")
            if v["name"] == "Sala" and v.get("value") and v["value"] not in D.get("VersionesSala", {}): err(f"{l['name']}: ZonaTrigger con Sala '{v['value']}' que no esta en VersionesSala")
            if v["name"] == "Nombre" and v.get("value") and v["value"] not in D["Textos"]["Zonas"]: err(f"{l['name']}: ZonaTrigger con Nombre '{v['value']}' que no esta en Textos.Zonas")
# Recursos que nadie usa (fase 196)
_sin = json.dumps({k: v for k, v in p.items() if k != "resources"}, ensure_ascii=False)
for r in p["resources"]["resources"]:
    if json.dumps(r["name"], ensure_ascii=False)[1:-1] not in _sin: avisos.append(f"recurso sin uso: {r['name']}")
# Clima (fase 194)
for k, x in D.get("Climas", {}).items():
    g = x.get("Gotas")
    z = x.get("Luz")
    if not g and not x.get("Niebla") and not z: err(f"Climas.{k}: sin Gotas, Niebla ni Luz")
    if z and (("Ambiente" in z and not re.fullmatch(r"\d+;\d+;\d+", z["Ambiente"])) or not 0 < z.get("Brillo", 1) <= 4 or not 0 <= z.get("Apagadas", 0) <= 1 or not 0 <= z.get("Falla", 0) <= 1): err(f"Climas.{k}.Luz: Ambiente 'r;g;b', Brillo 0-4, Apagadas y Falla 0-1")
    if g and not (0 < g.get("Cantidad", 0) <= 400 and g.get("Cae", 0) > 0 and g.get("Altura", 0) > 0 and "Lado" in g and g.get("Largo", 0) > 0 and g.get("Grosor", 0) > 0 and 0 <= g.get("Opacidad", -1) <= 255 and g.get("Salpica", -1) >= 0): err(f"Climas.{k}.Gotas: Cantidad 1-400, Cae, Altura, Largo y Grosor > 0, Lado, Opacidad 0-255 y Salpica >= 0")
    for q in ([g] if g else []) + (x.get("Niebla") or []):
        if not re.fullmatch(r"\d+;\d+;\d+", q.get("Color", "")): err(f"Climas.{k}: Color 'r;g;b'")
    if any(not (0 <= q.get("Opacidad", -1) <= 255 and "X" in q and "Y" in q) for q in x.get("Niebla") or []): err(f"Climas.{k}.Niebla: Opacidad 0-255, X e Y")
    for s in ("Sonido", "SonidoDentro"):
        if x.get(s) and not (D["Sonidos"].get(x[s]) or {}).get("Bucle"): err(f"Climas.{k}.{s}: '{x[s]}' no es un bucle de Sonidos")
for k, m in D["Mapas"].items():
    for q in m.get("Climas") or []:
        if (q.get("Clima") and q["Clima"] not in D["Climas"]) or not q.get("Peso", 0) > 0: err(f"Mapas.{k}.Climas: '{q.get('Clima')}' no existe o sin Peso")
# Fases 263-267 (ADR-148 a 151): quien entra a saquear, reponerse, armas gastadas y pisos
_num = lambda o, *c: all(isinstance((o or {}).get(k), (int, float)) and o[k] >= 0 for k in c)
for k, m in D["Mapas"].items():
    q = m.get("Incursor")
    if q is None: continue
    if q.get("Encuentro") not in D["Encuentros"]: err(f"Mapas.{k}.Incursor: Encuentro '{q.get('Encuentro')}' no esta en Encuentros")
    if not (_num(q, "Chance", "Distancia") and q["Chance"] <= 1 and _num(q.get("Tarda"), "Min", "Max") and q["Tarda"]["Min"] <= q["Tarda"]["Max"]): err(f"Mapas.{k}.Incursor: Chance 0-1, Tarda {{Min, Max}} s y Distancia px")
    if not (1 <= q.get("Max", 1) <= 3 and 0 <= q.get("Otro", 0) <= 1): err(f"Mapas.{k}.Incursor: Max 1-3 (cuantos pueden entrar) y Otro 0-1 (probabilidad de cada uno despues del primero)")
_q = D["Config"]["IA"].get("Repone")
if not (_num(_q, "Tras", "Ritmo", "Tope") and _q["Ritmo"] > 0 and _q["Tope"] <= 1): err("Config.IA.Repone: Tras s, Ritmo (parte de la vida por segundo) > 0 y Tope 0-1")
for k, e in D["Enemigos"].items():
    q = (e.get("IA") or {}).get("Incursion"); z = (e.get("Loot") or {}).get("Desgaste")
    if q is not None and not (_num(q, "Tramo", "Rastro", "Registra", "Velocidad", "Carga", "Viaje") and _num(q.get("Pista"), "Cada", "Error") and 0 <= q["Pista"].get("Presas", 0) <= 1 and q["Velocidad"] > 0 and q["Viaje"] > 0): err(f"Enemigos.{k}.IA.Incursion: Tramo, Rastro, Pista {{Cada, Error}}, Registra, Velocidad, Carga y Viaje")
    if z is not None and not (isinstance(z, list) and len(z) == 2 and 0 <= z[0] <= z[1] <= 1): err(f"Enemigos.{k}.Loot.Desgaste: [min, max] entre 0 y 1")
if not 0 < D["Config"]["Reparacion"].get("ValorRoto", 0) <= 1 or not isinstance(D["Config"]["Progreso"].get("PlanoSobre"), (int, float)): err("Config.Reparacion.ValorRoto (0-1] y Config.Progreso.PlanoSobre (colores por encima del tope)")
_q = D["Config"]["Red"].get("Suelo")
if not (_num(_q, "Cada", "Recientes", "Turnos", "Tope") and 1 <= _q["Turnos"] <= 12): err("Config.Red.Suelo: Cada, Recientes, Turnos 1-12 y Tope")
# Interiores (ADR-065) y mensajes (ADR-064)
for k, x in D.get("Interiores", {}).items():
    if not re.fullmatch(r"(\d+;\d+;\d+)?", x.get("Techo", "falta")): err(f"Interiores.{k}: Techo = \"r;g;b\" o \"\" (sin techo)")
    if not (0 <= x.get("Oscurece", -1) <= 1 and x.get("Margen", -1) >= 0 and x.get("Aire", -1) >= 0 and 0 <= x.get("Sigue", -1) <= 1 and x.get("Duracion", 0) > 0 and 0 < x.get("ZoomMin", 0) <= x.get("ZoomMax", 0)): err(f"Interiores.{k}: Oscurece y Sigue 0-1, Margen y Aire >= 0, Duracion > 0 y 0 < ZoomMin <= ZoomMax")
for k in ("Zona", "Aviso"):
    if k not in D["Config"].get("Mensajes", {}): err(f"Config.Mensajes.{k}: falta")
for k, x in D["Config"].get("Mensajes", {}).items():
    if not all(isinstance(x.get(c), (int, float)) for c in ("X", "Y", "Ancho", "Tam", "Mayusculas", "Separa", "Entra", "Dura", "Sale", "Baja", "Fondo", "Z")) or min(x["Entra"], x["Sale"], x["Tam"], x["Ancho"]) <= 0 or not re.fullmatch(r"\d+;\d+;\d+", x.get("Color", "")): err(f"Config.Mensajes.{k}: falta un numero, Entra/Sale/Tam/Ancho > 0 o Color no es \"r;g;b\"")
# HUD (Config.HUD): textos y bloques dentro de la pantalla
_H = D["Config"].get("HUD", {})
for e in _H.get("Etiquetas", []):
    if not D["Textos"]["HUD"].get(e.get("Clave")): err(f"Config.HUD.Etiquetas: falta Textos.HUD.{e.get('Clave')}")
for q, b in [("Paneles", x) for x in _H.get("Paneles", [])] + [("Arma", _H.get("Arma", {}))]:
    if not (0 <= b.get("X", -1) and 0 <= b.get("Y", -1) and b["X"] + b["Ancho"] <= 1280 and b["Y"] + b["Alto"] <= 720): err(f"Config.HUD.{q}: se sale de la pantalla")
# Posicion segun el arma (lsIA pieza Posicion, ADR-164): perfiles de corto a largo, completos y que valgan para todas las armas; con lo que cambie cada ficha, las distancias siguen en orden
_PO = D["Config"]["IA"].get("Posicion") or []; _cp = lambda q: isinstance(q, (int, float))
if [q.get("Hasta") for q in _PO] != sorted(q.get("Hasta", 0) for q in _PO) or not _PO: err("Config.IA.Posicion: de menor a mayor Hasta")
for q in _PO:
    for f in ("Ataque", "Suelo", "Tope", "Preferida", "Minima"):
        if not _cp((q.get("Distancia") or {}).get(f)): err(f"Config.IA.Posicion.{q.get('Nombre')}: falta Distancia.{f}")
    for f in ("Agresividad", "BuscaCobertura", "Exposicion", "Recuperacion"):
        if not _cp((q.get("Tactica") or {}).get(f)): err(f"Config.IA.Posicion.{q.get('Nombre')}: falta Tactica.{f}")
for k, w in A.items():
    if _PO and w["DistanciaMax"] / (2 if w.get("Proyectiles", 1) > 1 else 1) > _PO[-1]["Hasta"]: err(f"Armas.{k}: ningun perfil de Config.IA.Posicion llega a su alcance")
for k, e in EN.items():
    if e["Combate"].get("Tipo") != "arma": continue
    for q in _PO:
        _d = {**q["Distancia"], **(e["Combate"].get("Distancia") or {})}
        if not 0 < _d["Minima"] < _d["Preferida"] <= 1 or not 0 < _d["Ataque"] <= 1 or _d["Suelo"] > _d["Tope"]: err(f"Enemigos.{k}: con el perfil {q['Nombre']}, Minima < Preferida <= 1 (partes de Ataque), Ataque <= 1 y Suelo <= Tope")
for k, e in EN.items():
    if k not in objetos: err(f"Enemigos.{k}: no existe el objeto {k}")
    for h, i in (e.get("Equipo") or {}).items():  # mismos huecos y objetos que el jugador
        if i == "": continue  # hueco vacio
        q = J["Equipo"].get(h); d = I.get(i)
        if not q: err(f"Enemigos.{k}: Equipo.{h} no es un hueco de Jugador.Equipo")
        elif not d: err(f"Enemigos.{k}: Equipo.{h} '{i}' no esta en Items")
        elif d.get("Tipo") != q.get("Acepta") or (d.get("Tipo") == "pieza" and d.get("Parte") != q.get("Parte")): err(f"Enemigos.{k}: Equipo.{h} no acepta {i}")
    K = e.get("Combate") or {}; lo = e.get("Loot") or {}
    if K.get("Tipo") == "arma":
        w = A.get((I.get((e.get("Equipo") or {}).get("Arma1")) or {}).get("ArmaId"))
        if not w: err(f"Enemigos.{k}: Combate.Tipo arma sin Equipo.Arma1")
        elif not any(d.get("Tipo") == "municion" and d.get("Calibre") == w.get("Calibre") for d in I.values()): err(f"Enemigos.{k}: ningun objeto de municion para el calibre de su arma")
    AR, AL = K.get("Arma") or {}, e["IA"].get("Alarma")
    for z in AR.get("Azar") or []:  # su arma sale al azar de aqui: las mismas reglas que Equipo.Arma1
        w = A.get((I.get(z.get("ItemId")) or {}).get("ArmaId"))
        if not w or not z.get("Peso", 0) > 0: err(f"Enemigos.{k}: Combate.Arma.Azar '{z.get('ItemId')}' no es un arma o no tiene Peso > 0")
    if not 0 <= AR.get("Aviso", 0) < K["Cadencia"]: err(f"Enemigos.{k}: Combate.Arma.Aviso entre 0 y Combate.Cadencia (apunta dentro de la pausa entre rafagas)")
    if AR.get("Proyectil") and AR["Proyectil"] not in D["Proyectiles"]: err(f"Enemigos.{k}: Combate.Arma.Proyectil '{AR['Proyectil']}' no esta en Proyectiles")
    if AL and not (AL.get("Alcance", 0) > 0 and AL.get("Cada", 0) > 0 and AL.get("VFX") in VF): err(f"Enemigos.{k}: IA.Alarma necesita Alcance y Cada > 0 y un VFX que exista")
    tabla(f"Enemigos.{k}", lo.get("Tabla"))
    for r in (lo.get("Objetos") or []) + ([lo["Municion"]] if lo.get("Municion") else []):
        if "ItemId" in r and r["ItemId"] not in I: err(f"Enemigos.{k}: Loot.Objetos '{r['ItemId']}' no esta en Items")
        if not 0 <= r.get("Chance", -1) <= 1 or not 1 <= r.get("Min", 0) <= r.get("Max", 0): err(f"Enemigos.{k}: Loot con Chance fuera de 0-1 o Min > Max: {r}")
    for s in ((K.get("Efectos") or {}).get("Estados") or []):
        if s.get("Id") not in EST: err(f"Enemigos.{k}: Combate.Efectos.Estados '{s.get('Id')}' no esta en Estados")
for k, e in D.get("Encuentros", {}).items():
    if not e.get("Tipos"): err(f"Encuentros.{k}: sin Tipos")
    for t in e.get("Tipos") or []:
        if t.get("Tipo") not in EN: err(f"Encuentros.{k}: Tipo '{t.get('Tipo')}' no esta en Enemigos")
        if not (t.get("Peso") or 0) > 0: err(f"Encuentros.{k}: Peso de '{t.get('Tipo')}' debe ser > 0")
for l in p["layouts"]:
    for i in l["instances"]:
        if i["name"] != "ZonaTrigger": continue
        enc = next((v.get("value") for v in i.get("initialVariables", []) if v["name"] == "Encuentro"), "")
        if enc and enc not in D.get("Encuentros", {}): err(f"{l['name']}: ZonaTrigger con Encuentro '{enc}' inexistente")
for k, j in D.get("Jefes", {}).items():
    if j.get("Objeto") not in EN: err(f"Jefes.{k}: Objeto '{j.get('Objeto')}' no esta en Enemigos")
    tabla(f"Jefes.{k}", j.get("TablaLoot"))
    if bool(j.get("Patrones")) != (j.get("Perfil") == "jefe"): err(f"Jefes.{k}: Patrones y Perfil 'jefe' van juntos")
for k, j in [(f"Jefes.{k}", j) for k, j in D.get("Jefes", {}).items()] + [(f"Enemigos.{k}.IA", e["IA"]) for k, e in EN.items()]:
    if j.get("Miedo") and not (0 < j["Miedo"].get("Vida", 0) <= 1 and all(j["Miedo"].get(c, 0) > 0 for c in ("Aliados", "Tiempo", "Velocidad"))): err(f"{k}.Miedo: Vida mayor que 0 y hasta 1, y Aliados, Tiempo y Velocidad mayores que 0")
    for d in [d for l in [j] + (j.get("Fases") or []) for d in l.get("Patrones") or []]:  # P4.4, ADR-101
        t = d.get("Tipo"); quien = f"{k}: patron {t}"; ch = d.get("Choque") or {}
        pide = {"Embestida": ("Largo", "Velocidad", "Ancho", "Dano", "Choque"), "Area": ("Explosion",), "Refuerzos": ("Encuentro",)}.get(t)
        if pide is None: err(f"{quien}: tipo desconocido"); continue
        falta = [c for c in ("Aviso", "Fija", "Min", "Max", "Cada", "Cansado", "Sonido") + pide if c not in d]
        if falta: err(f"{quien}: falta {falta}"); continue
        if d["Aviso"] < (0.3 if d.get("Astuta") else 0.8) or (d.get("Repite") and (d.get("AvisoRepite") or 0) < 0.5) or not 0 <= d["Fija"] < min(d["Aviso"], d.get("AvisoRepite") or 9): err(f"{quien}: aviso demasiado corto (0.8 s; 0.3 s la astuta, que es un empujon; 0.5 s la repetida) o Fija mayor que el")
        if d["Cansado"] <= 0 and not ch.get("Aturde"): err(f"{quien}: sin hueco para responder")
        for e in (d.get("Explosion"), ch.get("Explosion")):
            if e and (e not in D["Explosiones"] or D["Explosiones"][e].get("Propios") != 0): err(f"{quien}: Explosion '{e}' no existe o hiere a los suyos (Propios 0: es un golpe con el cuerpo)")
        if t == "Area" and (D["Explosiones"].get(d["Explosion"]) or {}).get("Radio", 999) > 140 * (d["Aviso"] - 0.25): err(f"{quien}: andando no da tiempo a salir del circulo")
        if t == "Refuerzos" and d["Encuentro"] not in D["Encuentros"]: err(f"{quien}: Encuentro '{d['Encuentro']}' no existe")
        for q in (d["Sonido"], ch.get("Sonido") or d["Sonido"]):
            if q not in D["Sonidos"]: err(f"{quien}: Sonido '{q}' no existe")
for k, m in D["Mapas"].items():
    if m.get("Escena") not in escenas: err(f"Mapas.{k}: Escena '{m.get('Escena')}' no existe")
    aj = m.get("Ajustes") or {}  # P2.4: mas duro sin enemigos esponja
    if set(aj) - {"RarezaMax", "Vida", "Dano", "Excepciones"} or not 1 <= aj.get("Vida", 1) <= 1.25 or not 1 <= aj.get("Dano", 1) <= 1.5: err(f"Mapas.{k}.Ajustes: Vida 1-1.25, Dano 1-1.5, RarezaMax y Excepciones; tiene {sorted(aj)}")
    if not isinstance(m.get("Peligro"), (int, float)) or not 1 <= m["Peligro"] <= 3: err(f"Mapas.{k}: Peligro debe ser 1-3")
    if not isinstance(m.get("Imagen", ""), str): err(f"Mapas.{k}: Imagen debe ser texto (animacion de UI_Inv_Icono o vacio)")
    for c in ("Nombre", "Descripcion"):
        if not D.get("Textos", {}).get("Expediciones", {}).get("Mapas", {}).get(k, {}).get(c): err(f"Textos.Expediciones.Mapas.{k}.{c} vacio")
    if m.get("Fija") not in (0, 1): err(f"Mapas.{k}: Fija debe ser 0 o 1 (1 = al descubrirlo se queda en el selector)")
    for _i, _t in (("es", D["Textos"]), ("en", D["Idiomas"]["Traducciones"]["en"]["Textos"])):
        if m.get("Categoria") not in D["Config"]["Expediciones"].get("Categorias", []): err(f"Mapas.{k}: Categoria '{m.get('Categoria')}' no esta en Config.Expediciones.Categorias (el orden de las pestañas)")
        if not m.get("Categoria") or not _t["Expediciones"].get("Categorias", {}).get(m["Categoria"]): err(f"Mapas.{k}: Categoria '{m.get('Categoria')}' sin nombre en Textos.Expediciones.Categorias ({_i})")
    if m.get("Transicion") and m["Transicion"] not in D.get("Transiciones", {}): err(f"Mapas.{k}: Transicion '{m['Transicion']}' no existe")
    for r in m.get("Requiere") or []:
        if not reqok(r): err(f"Mapas.{k}: Requiere '{r}' no es una mejora")
    pa = m.get("Patrullas") or {}
    if pa and not (0 <= pa.get("Inicio", -1) <= pa.get("Max", -1) and pa.get("Cada", 0) > 0 and pa.get("Distancia", 0) > 0 and pa.get("Grupos")): err(f"Mapas.{k}.Patrullas: Inicio <= Max, Cada y Distancia > 0, y algun grupo")
    for q in pa.get("Grupos") or []:
        if q.get("Encuentro") not in D["Encuentros"] or not q.get("Peso", 0) > 0 or not isinstance(q.get("Rutas"), list): err(f"Mapas.{k}.Patrullas: grupo sin Encuentro que exista, Peso > 0 o Rutas (lista): {q}")
    for j in m.get("Jefes") or []:
        if j.get("Jefe") not in D.get("Jefes", {}): err(f"Mapas.{k}: Jefe '{j.get('Jefe')}' no existe")
# Varios mapas (ADR-075): GDevelop copia capas, variables y tilemaps en cada escena, asi que todas deben ir iguales; y cada mapa, con su tema y su sonido
def _limpia(v): return {k: _limpia(x) for k, x in v.items() if k != "persistentUuid"} if isinstance(v, dict) else [_limpia(x) for x in v] if isinstance(v, list) else v
_mapas = [l for l in p["layouts"] if any(i["name"] == "PuntoExtraccion" for i in l["instances"])]
for l in _mapas:
    n, base = l["name"], _mapas[0]
    if not gd.mapa_de(D, n): err(f"{n}: ninguna entrada de DatosGame.Mapas la usa")
    if n not in CS.get("Escenas", {}): err(f"{n}: falta Config.Sonido.Escenas.{n} (musica y ambiente)")
    for c in ("events", "layers", "variables"):
        if _limpia(l[c]) != _limpia(base[c]): err(f"{n}: {c} distinto de {base['name']} (lo comun a los mapas se cambia en todas las escenas)")
    if [o["name"] for o in l["objects"]] != [o["name"] for o in base["objects"]]: err(f"{n}: objetos de escena distintos de {base['name']}")
    for o, b in zip(l["objects"], base["objects"]):
        solidos = lambda q: {t for t in q.get("content", {}).get("tilesWithHitBox", "").split(",") if t and int(t) < 64}  # 64 en adelante: el catalogo, solo en los mapas que lo usan
        if solidos(o) != solidos(b): err(f"{n}: {o['name']} no tiene los mismos tiles solidos que {base['name']}")
for k, g in D.get("Grupos", {}).items():  # ADR-171
    if g.get("Encuentro") not in D["Encuentros"] or not set(g.get("Papeles", [])) <= set(D["Papeles"]) or g.get("Sitio") not in ("Libre", "Caja", "Buena", "Terminal") or g.get("Conducta") not in ("Guardia", "Ronda", "Emboscada") or not 0 <= g.get("Chance", -1) <= 1:
        err(f"Grupos.{k}: Encuentro que exista, Papeles de DatosGame.Papeles, Sitio Libre/Caja/Buena/Terminal, Conducta Guardia/Ronda/Emboscada y Chance de 0 a 1")
for k, m in D["Mapas"].items():
    for q in ((m.get("Reparto") or {}).get("Enemigos") or {}).get("Grupos", []):
        if q not in D.get("Grupos", {}): err(f"Mapas.{k}.Reparto.Enemigos.Grupos: '{q}' no esta en DatosGame.Grupos")
for k, m in D["Mapas"].items():
    if m.get("Tema") not in D["Temas"]: err(f"Mapas.{k}: Tema '{m.get('Tema')}' no esta en DatosGame.Temas")
    if k not in D["Idiomas"]["Traducciones"]["en"].get("Textos", {}).get("Expediciones", {}).get("Mapas", {}): avisos.append(f"Mapas.{k}: sin nombre en ingles (saldra en espanol)")
for k, v in D.get("Vendedores", {}).items():
    for t in v.get("Compra") or []:
        if t not in TIPOS: err(f"Vendedores.{k}: Compra tipo '{t}' desconocido")
    for e in v.get("Vende") or []:
        if e.get("ItemId") not in I: err(f"Vendedores.{k}: vende '{e.get('ItemId')}' inexistente")
        for r in e.get("Requiere") or []:
            if not reqok(r): err(f"Vendedores.{k}: Requiere '{r}' no es una mejora")
        for m in (e.get("Coste") or {}):
            if m not in I: err(f"Vendedores.{k}: Coste '{m}' inexistente")
# Dialogo de NPC (fase 64): opciones del catalogo Config.NPC.Opciones, con texto, panel existente y requisitos validos
_OP = (D.get("Config", {}).get("NPC") or {}).get("Opciones") or {}; _TN = D.get("Textos", {}).get("NPC") or {}
for k, op in _OP.items():
    if op.get("Accion") not in ("tienda", "panel", "hablar", "salir"): err(f"Config.NPC.Opciones.{k}: Accion '{op.get('Accion')}' desconocida")
    if op.get("Accion") == "panel" and op.get("Panel") not in (UIc.get("Paneles") or {}): err(f"Config.NPC.Opciones.{k}: Panel '{op.get('Panel')}' no esta en Config.UI.Paneles")
    if k not in (_TN.get("Opciones") or {}): err(f"Textos.NPC.Opciones.{k}: falta")
for k, v in D.get("Vendedores", {}).items():
    for o in (v.get("Dialogo") or {}).get("Opciones") or []:
        oid = o if isinstance(o, str) else o.get("Id")
        if oid not in _OP: err(f"Vendedores.{k}.Dialogo: opcion '{oid}' no esta en Config.NPC.Opciones")
        for r in ([] if isinstance(o, str) else o.get("Requiere") or []):
            if not reqok(r): err(f"Vendedores.{k}.Dialogo: Requiere '{r}' no valido")
# Expediciones (fase 60): el Santuario sale a Config.Expediciones.Salidas; el resto se alcanza por Ficha.Portales
_MP = D.get("Mapas", {}); _sal = (D.get("Config", {}).get("Expediciones") or {}).get("Salidas") or []
if not _sal: err("Config.Expediciones.Salidas: vacio (el Santuario no puede salir a ningun mapa)")
for _s in _sal:
    if _s not in _MP: err(f"Config.Expediciones.Salidas: '{_s}' no esta en Mapas")
_vis, _cola = set(_s for _s in _sal if _s in _MP), [_s for _s in _sal if _s in _MP]
while _cola:
    for _pt in ((_MP[_cola.pop()].get("Ficha") or {}).get("Portales") or []):
        if _pt.get("Destino") in _MP and _pt["Destino"] not in _vis: _vis.add(_pt["Destino"]); _cola.append(_pt["Destino"])
for _k in _MP:
    if _k not in _vis and not any(_k in (_m.get("Desbloquea") or []) + ((_m.get("Recompensa") or {}).get("Mapas") or []) for _m in D.get("Misiones", {}).values()): avisos.append(f"Mapas.{_k}: no se llega desde el Santuario (ni Salidas, ni portales, ni Misiones.Desbloquea)")
for k in [k for k, d in I.items() if d["Tipo"] == "plano"]:  # planos (fase 150)
    if not any(k in (r.get("Requiere") or []) for r in D["Recetas"].values()): err(f"Items.{k}: es un plano y ninguna receta lo pide en Requiere")
    if not any(e.get("ItemId") == k for t in TL.values() for e in t["Entradas"]): avisos.append(f"Items.{k}: el plano no sale en ninguna tabla de botin")
# Recetas (lsComercio v3): resultado y materiales existen, el banco es un vendedor, Requiere = mejoras
for k, r in D.get("Recetas", {}).items():
    if r.get("Resultado") not in I: err(f"Recetas.{k}: Resultado '{r.get('Resultado')}' inexistente")
    if r.get("Banco") not in D.get("Mesas", {}): err(f"Recetas.{k}: Banco '{r.get('Banco')}' no esta en Mesas")
    _cm = (D.get("Mesas", {}).get(r.get("Banco")) or {}).get("Categorias")
    if _cm and r.get("Categoria") not in _cm: err(f"Recetas.{k}: Categoria '{r.get('Categoria')}' no es una categoria de Mesas.{r.get('Banco')}")
    for m in (r.get("Coste") or {}):
        if m != "Creditos" and m not in I: err(f"Recetas.{k}: Coste '{m}' inexistente")
    for q in r.get("Requiere") or []:
        if not reqok(q): err(f"Recetas.{k}: Requiere '{q}' no es una mejora")
# Mesas de trabajo: cada instancia de MesaTrabajo tiene un Id de DatosGame.Mesas
for l in p["layouts"]:
    for i in l["instances"]:
        if i["name"] == "MesaTrabajo":
            mid = next((v.get("value") for v in i.get("initialVariables", []) if v["name"] == "Id"), "")
            if mid not in D.get("Mesas", {}): err(f"{l['name']}: MesaTrabajo con Id '{mid}' que no esta en Mesas")
# Misiones (lsMisiones): ids de objetivos y recompensas; zonas y cajas existen en la escena del mapa; cada mision la ofrece un vendedor
def inst(mapa, nombre, var):
    if mapa not in D["Mapas"]: return set()
    q = [{next((v.get("value") for v in i.get("initialVariables", []) if v["name"] == var), None) for l in p["layouts"] if l["name"] == esc for i in l["instances"] if i["name"] == nombre} for esc in gd.planos_de(D, mapa)]; return set.intersection(*q)  # en todos sus planos
TIP = D["Config"]["Misiones"].get("Tipos") or {}  # <Tipo>: [filtros que admite]
DE = {"Mapa": D["Mapas"], "Enemigo": EN, "Jefe": D.get("Jefes", {}), "Arma": D["Armas"], "ItemId": I, "Npc": D.get("Vendedores", {}), "Receta": D.get("Recetas", {})}  # de donde sale cada filtro
ACC = {"Npc": ["Npc", "Texto"], "Encuentro": [], "Item": ["ItemId"], "Botin": ["Tabla"], "Pelea": ["Bandos"], "Mensaje": ["Texto"], "Descubrir": ["Mapas"], "Cinematica": ["Cinematica"]}  # lo que pide cada Accion (lsMisiones, ACCIONES)
lst = lambda v: v if isinstance(v, list) else [v]
for t in TIP:
    for _i, _t in (("es", D["Textos"]), ("en", D["Idiomas"]["Traducciones"]["en"]["Textos"])):
        if not _t["Misiones"].get(t): err(f"Config.Misiones.Tipos.{t}: falta Textos.Misiones.{t} ({_i})")
ofrecidas = {mid: v for v in D.get("Vendedores", {}).values() for mid in v.get("Misiones") or []}
for vk, v in D.get("Vendedores", {}).items():
    for mid in v.get("Misiones") or []:
        if mid not in D.get("Misiones", {}): err(f"Vendedores.{vk}: Misiones incluye '{mid}' inexistente")
def acciones(ac, de, OB):  # las de una mision (Eventos) y las de un evento de mapa (Acciones)
    for i, e in enumerate(ac or []):
        w, d = f"{de}[{i}]", e.get("Donde") or {}
        if e.get("Accion") not in ACC: err(f"{w}: Accion '{e.get('Accion')}' desconocida {sorted(ACC)}"); continue
        for c in ACC[e["Accion"]]:
            if not e.get(c): err(f"{w}: {e['Accion']} necesita {c}")
        if e["Accion"] == "Encuentro" and not (e.get("Encuentro") in D.get("Encuentros", {}) or e.get("Jefe") in D.get("Jefes", {})): err(f"{w}: necesita Encuentro o Jefe que exista")
        for c in ("Mapa", "Npc", "ItemId"):
            if e.get(c) and e[c] not in DE[c]: err(f"{w}: {c} '{e[c]}' inexistente")
        for r in e.get("Mapas") or []:
            if r not in D["Mapas"]: err(f"{w}: Mapas '{r}' inexistente")
        if e.get("Cinematica") and e["Cinematica"] not in D.get("Cinematicas", {}): err(f"{w}: Cinematica '{e['Cinematica']}' inexistente")
        if "Objetivo" in e and not 0 <= e["Objetivo"] < len(OB): err(f"{w}: Objetivo {e['Objetivo']} fuera de la lista")
        if ("Zona" in d or d.get("Botin")) and not e.get("Mapa"): err(f"{w}: una zona necesita Mapa")
        elif "Zona" in d and d["Zona"] not in inst(e["Mapa"], "ZonaTrigger", "IDZona"): err(f"{w}: la zona {d['Zona']} no existe en {e['Mapa']}")
        elif d.get("Botin") and d["Botin"] not in inst(e["Mapa"], "ZonaTrigger", "Botin"): err(f"{w}: la zona de botin {d['Botin']} no existe en {e['Mapa']}")
        if e.get("Tabla") and e["Tabla"] not in D["TablasLoot"]: err(f"{w}: Tabla '{e['Tabla']}' inexistente")
        if e["Accion"] == "Pelea":
            if len({b.get("Bando") for b in e["Bandos"]}) < 2: err(f"{w}: una pelea necesita dos bandos distintos")
            for b in e["Bandos"]:
                if b.get("Bando") not in D["Bandos"] or not b["Bando"].isalpha(): err(f"{w}: Bando '{b.get('Bando')}' no esta en DatosGame.Bandos (solo letras: va en el Id)")
                for t in (D["Encuentros"].get(b.get("Encuentro")) or {"Tipos": [{}]})["Tipos"]:
                    if (EN.get(t.get("Tipo")) or {"Combate": {}})["Combate"].get("Tipo") != "arma": err(f"{w}: {b.get('Encuentro')}: en una pelea solo valen enemigos con arma ({t.get('Tipo')})")
for k, m in D.get("Misiones", {}).items():
    if k not in ofrecidas: avisos.append(f"Misiones.{k}: ningun vendedor la ofrece")
    if not m.get("Objetivos"): err(f"Misiones.{k}: sin Objetivos")
    # Mapa = pestana del tablon (ADR-163): un nivel que exista, o "" si vale en cualquiera; si todo lo que pide pasa en un solo nivel, tiene que ser ese
    _mz = {q["Mapa"] for q in m.get("Objetivos") or [] if isinstance(q.get("Mapa"), str) and q["Mapa"]}
    if "Mapa" not in m: err(f"Misiones.{k}: falta Mapa (Id de Mapas, o \"\" si vale en cualquiera)")
    elif m["Mapa"] and m["Mapa"] not in D["Mapas"]: err(f"Misiones.{k}: Mapa '{m['Mapa']}' no esta en Mapas")
    elif len(_mz) == 1 and len([q for q in m["Objetivos"] if q.get("Mapa")]) == len(m["Objetivos"]) and m["Mapa"] not in _mz: err(f"Misiones.{k}: Mapa '{m['Mapa']}' pero todo pasa en {_mz}")
    for r in m.get("Desbloquea") or []:
        if r not in D["Mapas"]: err(f"Misiones.{k}: Desbloquea '{r}' no esta en Mapas")
    for r in m.get("Requiere") or []:
        if not reqok(r): err(f"Misiones.{k}: Requiere '{r}' no es una mejora, Modulo:Nivel ni otra mision")
    OB = m.get("Objetivos") or []
    for r in (m.get("Recompensa") or {}).get("Mapas") or []:
        if r not in D["Mapas"]: err(f"Misiones.{k}: Recompensa.Mapas '{r}' no esta en Mapas")
    for i, o in enumerate(OB):
        t, w = o.get("Tipo"), f"Misiones.{k}.Objetivos[{i}]"
        if t not in TIP: err(f"{w}: Tipo '{t}' desconocido {sorted(TIP)} (nuevo = Config.Misiones.Tipos + alguien que llame a lsMisiones.evento)"); continue
        if not (o.get("Cantidad") or 0) >= 1: err(f"{w}: Cantidad debe ser >= 1")
        if t in ("Explorar", "Interactuar", "Hablar") and o.get("Cantidad") != 1: err(f"{w}: {t} es de una sola vez (Cantidad 1)")
        for c, v in o.items():
            if c in ("Tipo", "Cantidad", "Nombre", "Texto"): continue
            if c not in TIP[t]: err(f"{w}: '{c}' no es un filtro de {t} {TIP[t]}")
            for x in lst(v):
                if c in DE and x not in DE[c]: err(f"{w}: {c} '{x}' inexistente")
        if t == "Recoger" and not o.get("ItemId"): err(f"{w}: falta ItemId")
        if t == "Hablar" and not o.get("Npc"): err(f"{w}: falta Npc")
        if t == "Hablar" and o.get("Mapa") and not any(e.get("Accion") == "Npc" and e.get("Npc") == o["Npc"] and e.get("Mapa") == o["Mapa"] for e in m.get("Eventos") or []): err(f"{w}: nadie pone a {o['Npc']} en {o['Mapa']} (falta un evento Npc)")
        if t in ("Explorar", "Interactuar") and o.get("Mapa") not in D["Mapas"]: err(f"{w}: necesita Mapa")
        elif t == "Explorar" and o.get("Zona") not in inst(o["Mapa"], "ZonaTrigger", "IDZona"): err(f"{w}: la zona {o.get('Zona')} no existe en {o['Mapa']}")
        elif t == "Interactuar" and o.get("Id") not in inst(o["Mapa"], "Contenedor", "Id"): err(f"{w}: la caja '{o.get('Id')}' no existe en {o['Mapa']}")
    acciones(m.get("Eventos"), f"Misiones.{k}.Eventos", OB)
    for it in (m.get("Recompensa") or {}).get("Items") or []:
        if it.get("ItemId") not in I: err(f"Misiones.{k}: recompensa '{it.get('ItemId')}' inexistente")
# Eventos del mapa (fase 160)
for k, e in D["Eventos"].items():
    if not e.get("Texto") or not e.get("Acciones"): err(f"Eventos.{k}: sin Texto o sin Acciones")
    if not 0 <= e["Desde"]["Min"] <= e["Desde"]["Max"]: err(f"Eventos.{k}: Desde necesita 0 <= Min <= Max")
    acciones(e.get("Acciones"), f"Eventos.{k}.Acciones", [])
    if not any(q.get("Evento") == k for m in D["Mapas"].values() for q in (m.get("Eventos") or {}).get("Lista") or []): avisos.append(f"Eventos.{k}: ningun mapa lo tiene en su lista")
for k, m in D["Mapas"].items():
    v = m.get("Eventos")
    if not v: continue
    if not 0 <= v["Min"] <= v["Max"]: err(f"Mapas.{k}.Eventos: necesita 0 <= Min <= Max")
    for q in v["Lista"]:
        if q.get("Evento") not in D["Eventos"] or not (q.get("Peso") or 0) > 0: err(f"Mapas.{k}.Eventos: '{q.get('Evento')}' inexistente o sin Peso")
# Armas y accesorios (fase 141): cualquier stat de Config.ArmaBase o del arma se puede tocar por datos
_AB = D["Config"].get("ArmaBase") or {}; _AAR = {a["name"] for a in next(o for o in p["objects"] if o["name"] == "Arma")["animations"]}
_NUM = {c for a in A.values() for c, v in a.items() if isinstance(v, (int, float))} | set(_AB); _TXT = {"TipoDisparo": {"Auto", "Semiautomatico"}, "TipoProyectil": set(D["Proyectiles"])}
for k, a in A.items():
    if (a.get("Dibujo") or k) not in _AAR: err(f"Armas.{k}: Dibujo '{a.get('Dibujo') or k}' no es animacion del objeto Arma")
    for c, v in _TXT.items():
        if a.get(c) not in v: err(f"Armas.{k}: {c} '{a.get(c)}' desconocido {sorted(v)}")
    for r in a.get("Ranuras") or []:
        if r not in RAN: err(f"Armas.{k}: Ranura '{r}' no esta en DatosGame.Ranuras")
for k, d in I.items():
    if d.get("Tipo") != "accesorio": continue
    for q in ("Mult", "Suma"):
        for c in d.get(q) or {}:
            if c not in _NUM | {"VelocidadProyectil", "EscalaProyectil"}: err(f"Items.{k}: {q}.{c} no es un numero de las armas (Config.ArmaBase)")
    for c, v in (d.get("Pon") or {}).items():
        if c in _TXT and v not in _TXT[c]: err(f"Items.{k}: Pon.{c} '{v}' desconocido {sorted(_TXT[c])}")
        elif c not in _TXT and c not in _NUM: err(f"Items.{k}: Pon.{c} no es un campo de las armas")
# Empuje (P1.3): negativo atraeria al enemigo; Peso 0 = no lo mueve nada
for n, v in [(f"Armas.{k}.Empuje", a.get("Empuje")) for k, a in A.items()] + [(f"Explosiones.{k}.Empuje", x.get("Empuje")) for k, x in D["Explosiones"].items()] + [(f"Enemigos.{k}.Stats.Peso", e["Stats"].get("Peso")) for k, e in D["Enemigos"].items()] + [(f"Jefes.{k}.Peso", j.get("Peso")) for k, j in D["Jefes"].items()]:
    if v is not None and not (isinstance(v, (int, float)) and v >= 0): err(f"{n}: tiene que ser un numero >= 0")
if not all((D["Config"]["Empuje"].get(k) or 0) > 0 for k in ("Max", "Freno", "Cada")) or not 0 < (D["Config"]["FeedbackArma"].get("PausaTope") or 0) <= 1: err("Config.Empuje necesita Max, Freno y Cada > 0; Config.FeedbackArma.PausaTope, entre 0 y 1")
# Familias (P1.4): cada arma en una; su Feedback solo cambia campos que la familia tiene (lo demas es una errata)
_FM = D["Config"]["Familias"]
for k, a in A.items():
    if a.get("Familia") not in _FM: err(f"Armas.{k}: Familia '{a.get('Familia')}' no esta en Config.Familias {sorted(_FM)}"); continue
    for c in set(a.get("Feedback") or {}) - set(_FM[a["Familia"]]) - set(D["Config"]["FeedbackArma"]): err(f"Armas.{k}.Feedback.{c}: no lo lee nadie")
for f, d in [("FeedbackArma", D["Config"]["FeedbackArma"])] + list(_FM.items()):
    for c in ("SonidoRecarga", "SonidoRecargaFin"):
        if c in d and d[c] not in D["Sonidos"] or f == "FeedbackArma" and c not in d: err(f"Config.{f}.{c}: '{d.get(c)}' no esta en DatosGame.Sonidos")
_cal = [d.get("Calibre") for d in I.values() if d.get("Tipo") == "municion"]
for c in set(_cal):
    if _cal.count(c) > 1: err(f"Items: {_cal.count(c)} municiones de calibre {c} (una por calibre: el cargador no recuerda cual era)")
_kc = D["Config"]["KitBasico"].get("Condiciones") or {}
if _kc.get("Renueva") not in ("", None, "Expediciones", "Extracciones", "Muertes", "Abandonos"): err(f"Config.KitBasico.Condiciones.Renueva: '{_kc.get('Renueva')}' no es un contador de Perfil.Estadisticas")
for k, h in J["Equipo"].items():
    if h.get("Acepta") not in TIPOS: err(f"Jugador.Equipo.{k}: Acepta '{h.get('Acepta')}' desconocido")
    if h.get("Parte") and h["Parte"] not in J["Partes"]: err(f"Jugador.Equipo.{k}: Parte '{h['Parte']}' no esta en Partes")
pos = [(h["Pos"]["Col"], h["Pos"]["Fila"]) for h in J["Equipo"].values() if h.get("Pos")]
if len(pos) != len(set(pos)): err("Jugador.Equipo: dos huecos en la misma Pos")
_AC = D["Config"]["Accesos"]
for k, q in _AC["Lista"].items():  # accesos rapidos (ADR-159): cada categoria tiene regla, algo que usar, boton, tecla y textos
    w = f"Config.Accesos.Lista.{k}"
    if q["Tipo"] not in TIPOS: err(f"{w}: Tipo '{q['Tipo']}' desconocido")
    if q["Elige"] not in ("Vida", "Estados", "Ultima"): err(f"{w}: Elige '{q['Elige']}' sin regla (ELIGE, pieza Accesos de lsInv)")
    if not any(i["Tipo"] == q["Tipo"] and (not q["Campos"] or any(i.get(c) for c in q["Campos"])) for i in D["Items"].values()): err(f"{w}: ningun objeto vale")
    if (D["Config"]["Tactil"]["Botones"].get(k) or {}).get("Accion") != k + "Mantener": err(f"{w}: falta su boton tactil con Accion {k}Mantener")
    if k not in D["Config"]["Opciones"]["Lista"] or k not in D["Textos"]["Jugador"]["Accesos"]: err(f"{w}: falta su tecla en Opciones o su texto")
kb = D["Config"]["KitBasico"]; _TK = D["Textos"]["Kit"]
if kb.get("Defecto") not in kb["Kits"] or not 1 <= len(kb["Kits"]) <= 4: err("Config.KitBasico: Defecto es uno de Kits, y en la pantalla caben cuatro")
for _k, _q in [*kb["Kits"].items(), ("", {"Objetos": kb["Reposicion"]})]:  # kits de partida nueva (fase 226) y lo que el Encargado repone aunque no este en ellos (fase 228)
    w = f"Config.KitBasico.Kits.{_k}" if _k else "Config.KitBasico.Reposicion"
    if _k and not _TK["Nombres"].get(_k) or _k and not _TK["Estilo"].get(_k): err(f"{w}: falta su texto en Textos.Kit.Nombres o Estilo")
    if sum(I.get(o.get("ItemId"), {}).get("Tipo") == "arma" for o in _q["Objetos"]) != (1 if _k else 0): err(f"{w}: un arma, y solo una")
    for o in _q["Objetos"]:
        d = I.get(o.get("ItemId")); h = J["Equipo"].get(o.get("Hueco")) if o.get("Hueco") else None
        if not d: err(f"{w}: '{o.get('ItemId')}' inexistente")
        elif o.get("Hueco") and (not h or h["Acepta"] != d["Tipo"] or h.get("Parte") and h["Parte"] != d.get("Parte")): err(f"{w}: {o['ItemId']} no va en el hueco '{o['Hueco']}'")
_in = D["Config"]["Introduccion"]
if not _in["Fundido"] > 0 or any(not D["Textos"]["Introduccion"].get(q["Texto"]) or q["Segundos"] <= 2 * _in["Fundido"] or not q["Tam"] > 0 for q in _in["Pasos"]): err("Config.Introduccion.Pasos: Texto de Textos.Introduccion, Segundos mayor que dos Fundido y Tam")
if _in.get("Sonido") and _in["Sonido"] not in D["Sonidos"]: err(f"Config.Introduccion.Sonido: '{_in['Sonido']}' no existe")
IDI = D.get("Idiomas") or {}
for cod in IDI.get("Orden", []):
    if cod not in (IDI.get("Lista") or {}): err(f"Idiomas.Orden: '{cod}' no esta en Lista")
def capa(base, ov, ruta):  # una traduccion solo puede tapar textos que existen en la base
    for k, v in (enumerate(ov) if isinstance(ov, list) else ov.items()):
        b = base[k] if isinstance(base, list) and isinstance(k, int) and k < len(base) else base.get(k) if isinstance(base, dict) else None
        if isinstance(v, (dict, list)): capa(b, v, f"{ruta}.{k}") if isinstance(b, (dict, list)) else err(f"{ruta}.{k}: no existe en DatosGame")
        elif not isinstance(b, str): err(f"{ruta}.{k}: no es un texto de DatosGame")
for cod, tr in (IDI.get("Traducciones") or {}).items():
    if cod not in (IDI.get("Lista") or {}): err(f"Idiomas.Traducciones.{cod}: no esta en Lista")
    capa(D, tr, f"Idiomas.Traducciones.{cod}")
EFMOD = {"Desarme", "AlijoFilas", "Descuento", "ExtraccionRapida", "AlmacenCupo", "Stat", "Integridad", "CajaFuerte", "Llavero"}
SUST = {}
for k, m in MODS.items():
    if not m.get("Nombre") or not m.get("Niveles"): err(f"Modulos.{k}: faltan Nombre o Niveles")
    for n, nv in enumerate(m.get("Niveles", []), 1):
        w = f"Modulos.{k}.N{n}"
        for it, c in (nv.get("Coste") or {}).items():
            if it != "Creditos" and it not in I: err(f"{w}: Coste '{it}' inexistente")
            if not isinstance(c, (int, float)) or c < 0: err(f"{w}: Coste.{it} debe ser un numero >= 0")
        for r in nv.get("Requiere") or []:
            if not reqok(r): err(f"{w}: Requiere '{r}' no es una mejora ni Modulo:Nivel valido")
        for s_ in nv.get("Sustituye") or []:
            if I.get(s_, {}).get("Tipo") != "mejora": err(f"{w}: Sustituye '{s_}' no es una mejora")
            elif s_ in SUST: err(f"{w}: la mejora '{s_}' ya la sustituye {SUST[s_]}")
            SUST[s_] = w
        for e, val in (nv.get("Efectos") or {}).items():
            if e not in EFMOD: err(f"{w}: efecto '{e}' desconocido ({sorted(EFMOD)})")
            if e == "AlmacenCupo":
                for c in val:
                    if c not in SECC: err(f"{w}: AlmacenCupo.{c} no es una seccion con cuadricula propia")
            if e == "Stat":
                for a, o in val.items():
                    if a not in BASE: err(f"{w}: Stat.{a} no esta en Config.Jugador.Base")
                    if not set(o) <= {"Suma", "Mult"}: err(f"{w}: Stat.{a} solo admite Suma y Mult")
for k, r_ in D["Rarezas"].items(): # calidades (fase 158): todo lo que se pinta de un objeto sale de aqui
    if not r_.get("Nombre") or len(str(r_.get("Color", "")).split(";")) != 3 or set(r_.get("Rayo") or {}) != {"Alto", "Ancho", "Luz"}: err(f"Rarezas.{k}: necesita Nombre, Color r;g;b y Rayo {{Alto, Ancho, Luz}}")
SQ = D.get("Config", {}).get("Saqueo", {}) # fase 70: busqueda objeto a objeto
for g_ in ("Recogida", "Revelar"):
    c_ = SQ.get(g_) or {}
    for k in ("Base", "PorCelda", "PorRareza", "Min", "Max"):
        if not isinstance(c_.get(k), (int, float)) or c_[k] < 0: err(f"Config.Saqueo.{g_}.{k}: falta o es negativo")
    if isinstance(c_.get("Min"), (int, float)) and isinstance(c_.get("Max"), (int, float)) and c_["Max"] and c_["Min"] > c_["Max"]: err(f"Config.Saqueo.{g_}: Min mayor que Max")
if not isinstance(SQ.get("CierreDistancia"), (int, float)) or SQ["CierreDistancia"] <= 0: err("Config.Saqueo.CierreDistancia: falta o no es un numero > 0")
for c_, f_ in ((SQ.get("Revelar") or {}).get("Categoria") or {}).items():
    if c_ not in ORD: err(f"Config.Saqueo.Revelar.Categoria.{c_}: no esta en Config.Almacen.Orden")
    if not isinstance(f_, (int, float)) or f_ <= 0: err(f"Config.Saqueo.Revelar.Categoria.{c_}: multiplicador > 0")
for k, d in I.items():
    if "TiempoBusqueda" in d and (not isinstance(d["TiempoBusqueda"], (int, float)) or d["TiempoBusqueda"] < 0): err(f"Items.{k}.TiempoBusqueda: numero >= 0")
if "AyudaSaqueo" not in D["Textos"]["Inventario"]: err("Textos.Inventario.AyudaSaqueo: falta")
PS = D.get("Config", {}).get("Peso", {}) # fase 73: peso y carga
for k, v in (PS.get("PorTipo") or {}).items():
    if not isinstance(v, (int, float)) or v < 0: err(f"Config.Peso.PorTipo.{k}: numero >= 0")
for k, d in I.items():
    if d.get("Tipo") not in (PS.get("PorTipo") or {}): err(f"Items.{k}: Tipo '{d.get('Tipo')}' sin Config.Peso.PorTipo")
    if "Peso" in d and (not isinstance(d["Peso"], (int, float)) or d["Peso"] < 0): err(f"Items.{k}.Peso: numero >= 0")
    if "CargaMax" in (d.get("Mod") or {}) and not isinstance(d["Mod"]["CargaMax"], (int, float)): err(f"Items.{k}.Mod.CargaMax: numero")
_cv = PS.get("Curva") or []
if not _cv: err("Config.Peso.Curva: falta")
for i_, c_ in enumerate(_cv):
    if not isinstance(c_.get("Carga"), (int, float)) or not isinstance(c_.get("Mult"), (int, float)) or not 0 < c_["Mult"] <= 1: err(f"Config.Peso.Curva[{i_}]: Carga numero y Mult en (0, 1]")
    if i_ and (c_.get("Carga", 0) <= _cv[i_ - 1].get("Carga", 0) or c_.get("Mult", 1) > _cv[i_ - 1].get("Mult", 1)): err(f"Config.Peso.Curva[{i_}]: Carga creciente y Mult que no sube")
if _cv and _cv[-1].get("Mult", 0) < 0.25: err("Config.Peso.Curva: el ultimo Mult (minimo) no baja de 0,25: nunca inmoviliza")
if not isinstance(D.get("Config", {}).get("Jugador", {}).get("Base", {}).get("CargaMax"), (int, float)): err("Config.Jugador.Base.CargaMax: falta")
for k, v in D.get("Vendedores", {}).items():
    if v.get("Azar"):  # mercancia al azar (ADR-145)
        _z = v["Azar"]; _venta = max(q.get("FactorCompra", 0) for q in D["Vendedores"].values())
        if not all(c.get("Peso", 0) > 0 and 1 <= c.get("Min", 0) <= c.get("Max", 0) and c.get("Tipos") and all(t in TIPOS for t in c["Tipos"]) for c in _z.get("Categorias") or [{}]) or len(_z["Categorias"]) * _z.get("MaxCategoria", 0) < _z.get("Articulos", 1e9): err(f"Vendedores.{k}.Azar: Categorias {{Cat, Tipos, Peso, Min, Max}} suficientes para Articulos")
        if not 0 <= _z["Descuento"]["Min"] <= _z["Descuento"]["Max"] < 1 or not 0 <= _z["Especial"] <= 1 or _z["Suelo"] <= _venta: err(f"Vendedores.{k}.Azar: Descuento 0-1, Especial 0-1 y Suelo por encima de lo que pagan los demas ({_venta})")
        for _f in _z.get("Fuera") or []:
            if _f not in I: err(f"Vendedores.{k}.Azar.Fuera: '{_f}' no existe")
    if v.get("Modulos") and not MODS: err(f"Vendedores.{k}: Modulos = 1 pero no hay DatosGame.Modulos")
for k, d in I.items():
    if d.get("Tipo") == "mejora" and k not in SUST and MODS: avisos.append(f"Items.{k}: mejora sin modulo que la sustituya")
usadas |= {t for x in D["PuntosInteres"].values() for t in [x.get("Suelto")] + [c.get("Tabla") for c in x["Cajas"]]}
# Director de Expedicion (ADR-182, Docs/42)
_CD, _CATS, _PERF = D["Config"]["Director"], {"Enemigos", "Ambiente", "Descubrimiento", "Especial"}, {"Cerrado", "Abierto", "Hibrido"}
_CAMPOS = {"Luz": {"Modo", "Radio"}, "Sonido": {"Sonido", "Cada"}, "Visual": {"VFX", "Cada"}, "Ruido": {"Alcance"}, "Puerta": set(), "Ronda": {"Puntos", "Radio"}, "Grupo": set(), "Caja": {"Tipo", "Tabla"}, "Mapa": {"Dura"}}
if any(not isinstance(_CD.get(c), (int, float)) or _CD[c] <= 0 for c in ("Paso", "Evalua", "Decide", "Inicio", "Fin", "Max", "Aviso", "Salida", "LejosSalida", "Entre", "Monotonia", "Repite", "Misma", "Nuevo", "Premios")) or not 0 < _CD["Espera"]["Min"] <= _CD["Espera"]["Max"]: err("Config.Director: falta un numero > 0, o Espera Min > Max")
for k, m in _CD["Momentos"].items():
    if set(m) != _CATS | {"Nada"} or min(m.values()) < 0 or m["Nada"] <= 0: err(f"Config.Director.Momentos.{k}: un peso por categoria y Nada > 0 (siempre puede no pasar nada)")
for k, q in D["Acontecimientos"].items():
    w, z = f"Acontecimientos.{k}", q.get("Donde", {}); _al = {e.get("Al", "Empieza") for e in q["Efectos"]}
    if q.get("Categoria") not in _CATS or not q.get("Peso", 0) > 0 or not q.get("Veces", 0) >= 1 or not q.get("Dura", 0) > 0 or q.get("Espera", -1) < 0: err(f"{w}: Categoria conocida, Peso, Veces y Dura > 0 y Espera >= 0")
    if q["Veces"] > 1 and q["Espera"] < 60: err(f"{w}: si se repite, Espera de 60 s o mas")
    if set(z.get("Perfiles", ["?"])) - _PERF or set(z.get("Papeles", ["?"])) - set(D["Papeles"]) or z.get("Sector") not in ("", "Nuevo", "Otro") or not 0 <= z.get("Min", -1) < z.get("Max", 0): err(f"{w}.Donde: Perfiles, Papeles, Sector (Nuevo, Otro o vacio) y Min < Max")
    if z.get("Sitio") not in {"Libre", "Rincon", "Luz", "Puerta", "Terminal", "Caja", "Buena", "Lugar"}: err(f"{w}.Donde: Sitio '{z.get('Sitio')}' no esta en SITIOS")
    if set(q.get("Cuando", {})) - {"Desde", "Hasta", "TensionMin", "TensionMax", "ExploradoMin", "ExploradoMax", "VidaMax", "Salida"} or set(q.get("Fin", [])) - {"Llegas", "Limpio", "Abierta"} or set(q.get("Cancela", [])) - {"Combate", "Salida", "Lejos"}: err(f"{w}: Cuando, Fin o Cancela con algo que no existe")
    if _al - {"Empieza", "Cerca", "Fin"} or ("Cerca" in _al) != (q.get("Cerca", 0) > 0): err(f"{w}: un efecto con Al = Cerca y la distancia Cerca van juntos")
    if not any(e["Efecto"] != "Mapa" for e in q["Efectos"]) and z.get("Sitio") not in ("Buena", "Caja", "Terminal"): err(f"{w}: una marca en el mapa donde no hay nada")
    for e in q["Efectos"]:
        n = e.get("Efecto")
        if n not in _CAMPOS or _CAMPOS[n] - set(e): err(f"{w}: Efecto '{n}' desconocido o le falta {sorted(_CAMPOS.get(n, set()) - set(e))}"); continue
        if n == "Luz" and e["Modo"] not in ("Apaga", "Falla"): err(f"{w}: Luz.Modo Apaga o Falla")
        if n == "Sonido" and (e["Sonido"] not in D["Sonidos"] or not 0 < e["Cada"]["Min"] <= e["Cada"]["Max"]): err(f"{w}: Sonido '{e['Sonido']}' no existe, o Cada mal")
        if n == "Visual" and (e["VFX"] not in D["VFX"] or e["Cada"] < 0.25): err(f"{w}: VFX '{e['VFX']}' no existe, o Cada menor de 0,25 s")
        if n == "Caja" and (e["Tipo"] not in D["Contenedores"] or e["Tabla"] not in TL or not q.get("Premio")): err(f"{w}: Caja con Tipo y Tabla que existan, y Premio = 1")
        if n == "Caja": usadas.add(e["Tabla"])
        if n == "Grupo":
            _gs = [b.get("Encuentro") for b in e.get("Bandos") or [e]]
            if set(_gs) - set(D["Encuentros"]): err(f"{w}: Encuentro que no existe: {_gs}")
            elif sum(D["Encuentros"][g]["Cantidad"] for g in _gs) > _CD["Enemigos"]["Margen"]: err(f"{w}: mas enemigos que Config.Director.Enemigos.Margen: no saldria nunca")
            if e.get("Al") != "Cerca" or q["Cerca"] < 700: err(f"{w}: un Grupo, solo Al = Cerca y a 700 px o mas (lejos no se simula y delante de ti no aparece)")
            if z["Min"] <= q["Cerca"]: err(f"{w}: Donde.Min debe pasar de Cerca, o apareceria al momento")
            if e.get("Viene") and not q.get("Forzoso"): err(f"{w}: un Grupo que viene a por ti necesita Forzoso = 1")
if set(D["Textos"]["Director"]) - set(D["Acontecimientos"]) - {"Marca"}: err("Textos.Director: un texto de un acontecimiento que no existe (sin texto = no se avisa)")
for k, m in D["Mapas"].items():
    q = m.get("Director")
    if q is None: avisos.append(f"Mapas.{k}: sin Director"); continue
    if q.get("Perfil") not in _PERF or not q.get("Tope", 0) >= 1 or set(q.get("Sin", [])) - set(D["Acontecimientos"]): err(f"Mapas.{k}.Director: Perfil Cerrado/Abierto/Hibrido, Tope >= 1 y Sin con acontecimientos que existan")
for k in TL:
    if k not in usadas: avisos.append(f"TablasLoot.{k}: ninguna fuente la usa")
for k, d in I.items():
    fuentes = any(e.get("ItemId") == k for t in TL.values() for e in t.get("Entradas", [])) or any(e.get("ItemId") == k for v in D.get("Vendedores", {}).values() for e in v.get("Vende") or []) or any(r.get('Resultado') == k for r in D.get('Recetas', {}).values()) or k in kb.values()
    if not fuentes and not any(e.get("ItemId") == k for m in D.get("Misiones", {}).values() for e in (m.get("Eventos") or []) + ((m.get("Recompensa") or {}).get("Items") or [])) and not (d.get("Tipo") == "mejora" and MODS): avisos.append(f"Items.{k}: no sale en loot ni tiendas (no se puede conseguir)")
# Equipo con efecto propio (fase 163, ADR-097): atributos, sensores, rescate, abrir sin llave y conjuntos de enemigos
_BA = D["Config"]["Jugador"]["Base"]; _SE = D["Config"]["Sensores"]
for k, t in _SE["Tipos"].items():
    if t["Forma"] not in ("circulo", "cuadro", "rombo"): err(f"Config.Sensores.Tipos.{k}.Forma: circulo, cuadro o rombo")
    for o in t["Objetos"]:
        if o != "*Enemigos" and not any(x["name"] == o for x in p["objects"]): err(f"Config.Sensores.Tipos.{k}: no existe el objeto {o}")
    for i in t["Items"]:
        if i not in TIPOS: err(f"Config.Sensores.Tipos.{k}.Items: tipo '{i}' desconocido")
for k, d in D["Items"].items():
    for a, o in ((d.get("Mod") or {}).get("Stat") or {}).items():
        if a not in _BA or not set(o) or set(o) - {"Suma", "Mult"}: err(f"Items.{k}.Mod.Stat.{a}: un atributo de Config.Jugador.Base con Suma y/o Mult")
    q = [c for c in ("Sensor", "Rescate", "AbreLlaves") if c in d]
    if q and d["Tipo"] not in ("pieza", "complemento", "mochila"): err(f"Items.{k}: {q} solo vale en algo que se lleva puesto")
    if "Sensor" in d:
        z = d["Sensor"]
        if z.get("Senal", 0) < 0 or z.get("Senal") and z["Busca"] != ["Salidas"]: err(f"Items.{k}.Sensor.Senal: segundos, y solo para un aparato que busque nada mas que Salidas (el mapa nunca ensena cajas ni enemigos)")
        if not (z.get("Cada", 0) > 0 and 0 < z.get("Muestra", 0) <= z["Cada"]): err(f"Items.{k}.Sensor: Cada > 0 y Muestra entre 0 y Cada")
        for b in z["Busca"]:
            if b not in _SE["Tipos"]: err(f"Items.{k}.Sensor.Busca: '{b}' no esta en Config.Sensores.Tipos")
    if "Rescate" in d and not (d.get("DurabilidadMax", 0) > 0 and 0 < d["Rescate"]["Umbral"] < 1): err(f"Items.{k}.Rescate: necesita DurabilidadMax (al usarse queda a 0) y Umbral entre 0 y 1")
    for i in (d.get("AbreLlaves") or {}).get("Coste", {}):
        if i not in D["Items"]: err(f"Items.{k}.AbreLlaves.Coste: no existe {i}")
for k, c in D["Conjuntos"].items():
    for h, i in c.items():
        d = D["Items"].get(i)
        if not d: err(f"Conjuntos.{k}.{h}: no existe {i}")
        elif d["Tipo"] == "pieza" and d.get("Parte") != h: err(f"Conjuntos.{k}.{h}: {i} va en {d.get('Parte')}")
for k, e in D["Enemigos"].items():
    for q in e.get("Conjuntos") or []:
        if q["Conjunto"] and q["Conjunto"] not in D["Conjuntos"]: err(f"Enemigos.{k}.Conjuntos: no existe {q['Conjunto']}")

# Maquinas de los modulos (fase 154): cada modulo tiene la suya colocada en el Santuario, un dibujo por nivel (en la maquina y en la ficha) y texto para sus atributos
_an = {o["name"]: {a["name"] for a in o.get("animations", [])} for o in p["objects"]}
_pu = [next((v["value"] for v in i["initialVariables"] if v["name"] == "Modulo"), "") for i in next(l for l in p["layouts"] if l["name"] == "Santuario")["instances"] if i["name"] == "Instalacion"]
if "Base" not in _an["Instalacion"]: err("Instalacion: falta la animacion Base (modulo sin construir)")
for x in _pu:
    if x not in MODS: err(f"Santuario: maquina (Instalacion) con Modulo '{x}' que no existe")
for mk, m in MODS.items():
    if _pu.count(mk) != 1: err(f"Modulos.{mk}: {_pu.count(mk)} maquinas en el Santuario; coloca una Instalacion con Modulo = {mk}")
    for n in range(1, len(m.get("Niveles") or []) + 1):
        for o_, a_ in (("Instalacion", f"{mk}{n}"), ("UI_Inv_Icono", f"Maquina_{mk}{n}")):
            if a_ not in _an[o_]: err(f"Modulos.{mk}: falta la animacion {a_} en {o_} (Herramientas/arte_mundo.py)")
    for k in m.get("Notas") or {}:
        if k not in {f"N{n + 1}" for n in range(len(m["Niveles"]))}: err(f"Modulos.{mk}.Notas.{k}: no es un nivel")
for a_ in BASE:
    if a_ not in D["Textos"]["Modulos"]["Atributos"]: err(f"Textos.Modulos.Atributos.{a_}: falta")
CF = D["Config"]["CajaFuerte"]
if sum((nv.get("Efectos") or {}).get("CajaFuerte", 0) for m in MODS.values() for nv in m["Niveles"]) > len(CF["Tamanos"]): err("Config.CajaFuerte.Tamanos: faltan tamanos para los niveles que la dan")
for t_ in CF["NoAcepta"]:
    if t_ not in {d.get("Tipo") for d in I.values()}: err(f"Config.CajaFuerte.NoAcepta: ningun objeto es de tipo '{t_}'")

# Llavero y mochilas (ADR-161 y 162): los niveles del modulo tienen su tamano; una mochila solo admite otras con menos casillas que ella (sin ciclos y sin ganar sitio)
LV = D["Config"]["Llavero"]["Tamanos"]
if sum((nv.get("Efectos") or {}).get("Llavero", 0) for m in MODS.values() for nv in m["Niveles"]) != len(LV): err("Config.Llavero.Tamanos: uno por nivel que da llavero")
if any(b_["w"] * b_["h"] <= a_["w"] * a_["h"] for a_, b_ in zip(LV, LV[1:])) or any(t_["w"] > 4 or t_["h"] > 2 for t_ in LV): err("Config.Llavero.Tamanos: cada nivel, mas grande que el anterior; como mucho 4x2 (lo que cabe en el panel)")
for k, d in I.items():
    if d["Tipo"] == "llave" and (d["Ancho"], d["Alto"], d["MaxPila"]) != (1, 1, 1): err(f"Items.{k}: una llave ocupa una casilla y no se apila")
    if d["Tipo"] != "mochila": continue
    if d["CapAncho"] > 8 or d["CapAlto"] > 6: err(f"Items.{k}: como mucho 8x6 casillas (lo que cabe en el panel)")
    for g_ in d.get("Guarda", []):
        o_ = I.get(g_, {})
        if o_.get("Tipo") != "mochila" or o_["CapAncho"] * o_["CapAlto"] >= d["CapAncho"] * d["CapAlto"]: err(f"Items.{k}.Guarda: '{g_}' tiene que ser una mochila mas pequena")
if not all(isinstance(D["Config"]["Mochilas"].get(c_), (int, float)) and D["Config"]["Mochilas"][c_] >= 0 for c_ in ("Profundidad", "Llenas")): err("Config.Mochilas: faltan Profundidad y Llenas")

# Desarmar (fase 159): cada calidad da material que existe; el modulo nunca devuelve mas de lo que vale el objeto (fabricar y desarmar no da dinero)
DS = D["Config"]["Desarme"]
for r_ in D["Rarezas"]:
    l_ = DS["Materiales"].get(r_) or []
    if not l_ or abs(sum(q["Parte"] for q in l_) - 1) > 1e-6: err(f"Config.Desarme.Materiales.{r_}: falta o sus Partes no suman 1")
    for q in l_:
        if I.get(q["ItemId"], {}).get("Tipo") != "material" or not I[q["ItemId"]]["Valor"] > 0: err(f"Config.Desarme.Materiales.{r_}: '{q['ItemId']}' no es un material con Valor")
if sum((nv.get("Efectos") or {}).get("Desarme", 0) for m in MODS.values() for nv in m["Niveles"]) > 1 + 1e-9: err("Modulos: el efecto Desarme suma mas de 1 (se ganaria dinero fabricando y desarmando)")
for t_ in DS["Tipos"]:
    if t_ not in TIPOS: err(f"Config.Desarme.Tipos: '{t_}' desconocido")
for mk, m in MODS.items():
    if m.get("Panel") and m["Panel"] not in D["Config"]["UI"]["Paneles"]: err(f"Modulos.{mk}.Panel: '{m['Panel']}' no esta en Config.UI.Paneles")

# Final de partida (fase 155): cada resultado con color, bloques, textos e historia
RZ, TZ = D["Config"]["Resumen"], D["Textos"]["Resumen"]
_cl = {"salida", "mapa", "tiempo", "causa", "mejor", "mejorValor", "moneda", "n", "v", "nCaja", "vCaja", "fragmentos", "bajas", "jefes", "misiones", "listas", "record"}
for t_ in ("Extraido", "Muerto", "Abandonado"):
    if t_ not in RZ["Colores"] or t_ not in TZ or t_ not in TZ["Total"] or t_ not in TZ["Mejor"]: err(f"Final de partida {t_}: falta su color o alguno de sus textos")
    for b_ in RZ["Bloques"].get(t_) or [None]:
        if b_ not in ("botin", "caja", "equipo") or b_ not in TZ["Bloques"][t_]: err(f"Config.Resumen.Bloques.{t_}: '{b_}' no existe o no tiene texto")
    for fr in TZ["Historia"].get(t_) or []:
        for o_ in fr:
            for k in re.findall(r"\{(\w+)\}", o_):
                if k not in _cl: err(f"Textos.Resumen.Historia.{t_}: clave {{{k}}} desconocida ({sorted(_cl)})")
for k in RZ["Datos"]:
    if k not in TZ["Datos"]: err(f"Textos.Resumen.Datos.{k}: falta")
for k, v in RZ["Sonido"].items(): suena(f"Config.Resumen.Sonido.{k}", v)

# Maquina de estados de animacion (fase 81)
_ANI = D.get("Animaciones") or {}
_OB = {o["name"]: {a["name"] for a in o.get("animations", [])} for o in p["objects"]}
for _n, _a in _ANI.items():
    _obs = [k for k, e in EN.items() if ((e.get("Config") or {}).get("Animaciones") or "Enemigo") == _n and (k == _n or k not in _ANI)] or [_n]  # un objeto, o un juego comun a varios enemigos (Config.Animaciones)
    _st = _a.get("Estados") or {}
    for _e, _d in _st.items():
        if _d.get("Alt") and _d["Alt"] not in _st: err(f"Animaciones.{_n}.{_e}: Alt '{_d['Alt']}' no es un estado")
        _s, _i = _e, 0
        while _s and _i < 9: _s = (_st.get(_s) or {}).get("Alt"); _i += 1
        if _s: err(f"Animaciones.{_n}.{_e}: ciclo de Alt")
        for _o in _obs:
            if _d.get("Anim") and _d["Anim"] not in _OB.get(_o, set()): err(f"Animaciones.{_n}.{_e}: '{_d['Anim']}' no es animacion de {_o}")
for _n in ("Player", "Enemigo"):  # el flujo de muerte espera la animacion: Muerte.Anim no puede estar vacia (fase 84)
    if not (((_ANI.get(_n) or {}).get("Estados") or {}).get("Muerte") or {}).get("Anim"): err(f"Animaciones.{_n}.Estados.Muerte.Anim vacia: la muerte necesita su animacion")
for _e, _d in ((_ANI.get("Enemigo") or {}).get("Estados") or {}).items():
    if "Duracion" in _d and not isinstance(_d["Duracion"], (int, float)): err(f"Animaciones.Enemigo.{_e}.Duracion no es un numero")
# Carpetas de objetos (fase 85): cada objeto en una carpeta, una sola vez, y nada suelto en la raiz (global y por escena)
def _enCarpetas(n, acc, raiz=True):
    for c in n.get("children", []):
        if "folderName" in c: _enCarpetas(c, acc, False)
        else: acc.append((c["objectName"], raiz))
    return acc
for _donde, _lista, _est in [("global", p["objects"], p["objectsFolderStructure"])] + [(l["name"], l["objects"], l["objectsFolderStructure"]) for l in p["layouts"]]:
    _a = _enCarpetas(_est, []); _n = [x[0] for x in _a]
    for _o in _lista:
        if _n.count(_o["name"]) != 1: err(f"Carpetas de objetos ({_donde}): {_o['name']} sale {_n.count(_o['name'])} veces (debe ser 1)")
    for _x, _r in _a:
        if _r: err(f"Carpetas de objetos ({_donde}): {_x} suelto en la raiz, ponlo en una carpeta")
# Categorias de tienda (fase 86): cada objeto a la venta cae en una categoria con nombre (Textos.Comercio.Cat<Cat>, es y en); Vendedores.<Id>.Categorias solo ordena
_KC = (D.get("Config") or {}).get("Comercio") or {}; _TC = (D.get("Textos") or {}).get("Comercio") or {}; _TE = ((((D.get("Idiomas") or {}).get("Traducciones") or {}).get("en") or {}).get("Textos") or {}).get("Comercio") or {}
_cats = set((_KC.get("Categorias") or {}).keys()) | {_KC.get("Otros", "Otros")}
for _c in _cats:
    for _t, _n in (("es", _TC), ("en", _TE)):
        if "Cat" + _c not in _n: err(f"Textos.Comercio.Cat{_c} falta ({_t})")
_tipoCat = {}
for _c, _d in (_KC.get("Categorias") or {}).items():
    for _t in _d.get("Tipos", []):
        if _t in _tipoCat: err(f"Config.Comercio: el tipo '{_t}' esta en {_tipoCat[_t]} y en {_c}")
        _tipoCat[_t] = _c
for _v, _d in (D.get("Vendedores") or {}).items():
    for _c in _d.get("Categorias") or []:
        if _c not in _cats: err(f"Vendedores.{_v}.Categorias: '{_c}' no es una categoria de Config.Comercio")
    for _o in _d.get("Vende") or []:
        if _tipoCat.get((D["Items"].get(_o["ItemId"]) or {}).get("Tipo")) is None: avisos.append(f"Vendedores.{_v}: {_o['ItemId']} cae en la categoria '{_KC.get('Otros')}' (anade su Tipo a Config.Comercio.Categorias)")
# Menus y opciones (fase 119, ADR-054): destinos, textos es/en, acciones y condiciones que existen en lsMenu, variables de ConfigGame
_TEN = (((D.get("Idiomas") or {}).get("Traducciones") or {}).get("en") or {}).get("Textos") or {}
_ME = py(next(v for v in p["variables"] if v["name"] == "Menus")); _CG = py(next(v for v in p["variables"] if v["name"] == "ConfigGame"))
_js = next("\n".join(e["inlineCode"]) for x in p["externalEvents"] if x["name"] == "Sis_Menu_Comun" for g_ in x["events"] for e in g_.get("events", []) if e.get("inlineCode"))
_jo = next("\n".join(e["inlineCode"]) for x in p["externalEvents"] if x["name"] == "Sis_Config_AudioVideo" for g_ in x["events"] for q in g_.get("events", []) for e in q.get("events", []) if e.get("inlineCode"))
def _txt(rama, k, q):
    if not (D["Textos"].get(rama) or {}).get(k): err(f"{q}: falta Textos.{rama}.{k}")
_escenas = {l["name"] for l in p["layouts"]}; _todo_js = json.dumps([x["events"] for x in p["externalEvents"]], ensure_ascii=False)
for _c, _m in _ME["Data"].items():
    if _m["Inicio"] not in _m["Menus"]: err(f"Menus.Data.{_c}.Inicio: '{_m['Inicio']}' no existe")
    if _m.get("Titulo"): _txt("Menu", _m["Titulo"], f"Menus.Data.{_c}")
    for _k, _d in _m["Menus"].items():
        q = f"Menus.Data.{_c}.{_k}"
        if _d.get("Titulo"): _txt("Menu", _d["Titulo"], q)
        if _d.get("Volver") and _d["Volver"] not in _m["Menus"]: err(f"{q}: Volver '{_d['Volver']}' no existe")
        if _d.get("Panel", "") not in ("", "partidas", "opciones", "texto", "libre"): err(f"{q}: Panel '{_d['Panel']}' no existe")
        if _d.get("Panel") == "libre" and f"game.{_d.get('Lib')} = {{" not in _todo_js: err(f"{q}: ninguna libreria {_d.get('Lib')}")
        if _d.get("Panel") == "opciones" and any(b.get("Cat") not in D["Config"]["Opciones"]["Categorias"] for b in _d.get("Botones") or []): err(f"{q}: un boton sin Cat valida")
        if not _d.get("Panel") and not _d.get("Botones"): err(f"{q}: sin Botones ni Panel")
        for _b in _d.get("Botones") or []:
            _txt("Botones", _b["Texto"], q)
            if _b.get("Confirma"): _txt("Menu", _b["Confirma"], q)
            if bool(_b.get("Menu")) == bool(_b.get("Accion")): err(f"{q}.{_b['Texto']}: necesita Menu o Accion (uno de los dos)")
            if _b.get("Menu") and _b["Menu"] not in _m["Menus"]: err(f"{q}.{_b['Texto']}: el menu '{_b['Menu']}' no existe")
            if _b.get("Accion") and f"    {_b['Accion']}: function" not in _js: err(f"{q}.{_b['Texto']}: la accion '{_b['Accion']}' no esta en ACCIONES de lsMenu")
            if _b.get("Si") and f"{_b['Si']}: function" not in _js: err(f"{q}.{_b['Texto']}: la condicion '{_b['Si']}' no esta en COND de lsMenu")
            if _b.get("Accion") == "Viajar" and _b.get("Destino") not in _escenas | {"@Base", "Salir"}: err(f"{q}.{_b['Texto']}: la escena '{_b.get('Destino')}' no existe")
_OP = D["Config"]["Opciones"]
for _c in _OP["Categorias"]: _txt("Opciones", "Cat" + _c, "Config.Opciones.Categorias")
for _k, _d in _OP["Lista"].items():
    q = f"Config.Opciones.{_k}"; _txt("Opciones", _k, q); _v = _CG
    for _x in _d["Var"].split("."): _v = _v.get(_x) if isinstance(_v, dict) else None
    if _v is None: err(f"{q}: ConfigGame.{_d['Var']} no existe")
    if _d["Cat"] not in _OP["Categorias"]: err(f"{q}: Cat '{_d['Cat']}' no esta en Categorias")
    if _d["Tipo"] not in ("barra", "interruptor", "idioma", "tecla", "lista"): err(f"{q}: Tipo '{_d['Tipo']}' no existe")
    if _d["Tipo"] == "barra" and not (_d["Min"] < _d["Max"] and _d["Paso"] > 0): err(f"{q}: Min, Max y Paso no valen")
    if _d.get("Aplica") and f"      {_d['Aplica']}: function" not in _jo: err(f"{q}: Aplica '{_d['Aplica']}' no esta en APLICA de lsOpciones")
    for _x in _d.get("Valores", []): _x in D["Textos"]["Listas"].get(_k, {}) or err(f"{q}: falta Textos.Listas.{_k}.{_x}")
    if _d.get("Etiqueta") and _d["Etiqueta"] not in _CG["Input"]: err(f"{q}: ConfigGame.Input.{_d['Etiqueta']} no existe")
_tk = [(_CG["Input"][k.split(".")[1]], k) for k in (d["Var"] for d in _OP["Lista"].values() if d["Tipo"] == "tecla")]
for _x, _k in _tk:
    if sum(1 for a in _tk if a[0] == _x) > 1: err(f"Config.Opciones: la tecla '{_x}' esta en dos acciones ({_k})")
for _x in _OP["Lista"]["PunteroColor"]["Valores"]:
    if _x not in D["Config"]["Puntero"]["Colores"]: err(f"Config.Puntero.Colores.{_x}: falta (Opciones PunteroColor)")
for _r in ("Menu", "Opciones", "OpcionesAyuda", "Botones"):
    for _k in _TEN.get(_r) or {}:
        if _k not in D["Textos"].get(_r, {}): err(f"Traducciones.en.Textos.{_r}.{_k}: no existe en la base")
print("\n".join("AVISO " + a for a in avisos))
print("\n".join(errores) if errores else "SIN ERRORES (%d avisos)" % len(avisos))
sys.exit(1 if errores else 0)
