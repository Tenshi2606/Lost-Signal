"""Utilidades comunes de Herramientas/ (leer/escribir el JSON del proyecto GDevelop sin abrir el editor)."""
import json, uuid, copy, sys
U = lambda: str(uuid.uuid4())
def cargar(ruta): return json.load(open(ruta, encoding="utf-8"))
def guardar(p, ruta): json.dump(p, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
def V(name, val):
    if isinstance(val, bool): d = {"type": "boolean", "value": val}
    elif isinstance(val, (int, float)): d = {"type": "number", "value": val}
    elif isinstance(val, str): d = {"type": "string", "value": val}
    elif isinstance(val, dict): d = {"type": "structure", "folded": True, "children": [V(k, v) for k, v in val.items()]}
    elif isinstance(val, list): d = {"type": "array", "folded": True, "children": [V(None, v) for v in val]}
    else: raise TypeError(val)
    if name is not None: d = {"name": name, **d}
    d["persistentUuid"] = U()
    return d
def to_py(v):
    t = v.get("type")
    if t == "structure": return {c["name"]: to_py(c) for c in v.get("children", [])}
    if t == "array": return [to_py(c) for c in v.get("children", [])]
    return v.get("value")
def child(v, name): return next((c for c in v["children"] if c["name"] == name), None)
def setchild(v, name, val):
    v["children"] = [c for c in v["children"] if c["name"] != name] + [V(name, val)]
def gvar(p, name): return next(v for v in p["variables"] if v["name"] == name)
def escena(p, n): return next((l for l in p["layouts"] if l["name"] == n), None)
def planos_de(D, mid): m = D["Mapas"][mid]; return [m["Escena"]] + sorted(e for e in m.get("Planos") or {} if e != m["Escena"])  # las escenas de un mapa: la suya y las de sus otros planos (ADR-169)
def mapa_de(D, esc): return next((k for k, m in D["Mapas"].items() if m.get("Escena") == esc or esc in (m.get("Planos") or {})), None)
def nuevos_uuid(x):
    if isinstance(x, dict):
        if "persistentUuid" in x: x["persistentUuid"] = U()
        for v in x.values(): nuevos_uuid(v)
    elif isinstance(x, list):
        for v in x: nuevos_uuid(v)
def mezclar(a, b):
    """Copia de a con b encima (recursivo en diccionarios)."""
    r = copy.deepcopy(a)
    for k, v in b.items(): r[k] = mezclar(r[k], v) if isinstance(v, dict) and isinstance(r.get(k), dict) else v
    return r
def carpeta_de(node, nombre, clave="objectName"):
    for ch in node.get("children", []):
        if ch.get(clave) == nombre: return node
        r = carpeta_de(ch, nombre, clave)
        if r: return r
def guardar_validado(p, dst):
    """Guarda solo si val/datos.py no da errores (se escribe a un temporal y se renombra: el destino nunca queda a medias)."""
    import os, sys, subprocess
    tmp = dst + ".tmp"; guardar(p, tmp)
    r = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "val", "datos.py"), tmp])
    if r.returncode: os.remove(tmp); sys.exit("No se guarda: corrige los errores de arriba.")
    os.replace(tmp, dst)
def sobrescribe(base, extra, donde):
    """Base + extra; una clave de primer nivel que la base no tiene es casi siempre una errata: se rechaza."""
    malas = [k for k in extra if k not in base]
    if malas: sys.exit("%s: claves que la base no tiene (¿errata?): %s. Si son nuevas, añadelas a mano en GDevelop." % (donde, ", ".join(malas)))
    return mezclar(base, extra)
def anadir_loot(p, item, opciones):
    """--loot Tabla=Peso (repetible): mete el objeto en esas tablas de botin con Min/Max 1."""
    tl = child(gvar(p, "DatosGame"), "TablasLoot")
    for o in opciones:
        tabla, _, peso = o.partition("=")
        t = child(tl, tabla)
        if not t: sys.exit("No existe la tabla de botin %s. Hay: %s" % (tabla, ", ".join(c["name"] for c in tl["children"])))
        child(t, "Entradas")["children"].append(V(None, {"ItemId": item, "Min": 1, "Max": 1, "Peso": float(peso) if peso and not peso.isdigit() else int(peso or 10)}))
def args_loot():
    """Separa los --loot Tabla=Peso del resto de argumentos."""
    a, loot, i = sys.argv[1:], [], 0
    while i < len(a):
        if a[i] == "--loot": loot.append(a[i + 1]); del a[i:i + 2]
        else: i += 1
    return a, loot
def huella(p, ruta, nombre, escala=1, C=16):
    """Como ve el Pathfinding a un enemigo (misma cuenta que lsNav.huella): (izquierda, arriba, derecha, abajo, rejilla x, rejilla y, ancho, alto)."""
    import os, struct
    o = next(x for x in p["objects"] if x["name"] == nombre); s = o["animations"][0]["directions"][0]["sprites"][0]
    f = next(x["file"] for x in p["resources"]["resources"] if x["name"] == s["image"])
    with open(os.path.join(os.path.dirname(os.path.abspath(ruta)), f), "rb") as h: w, hh = struct.unpack(">II", h.read(24)[16:])
    ox, oy = s["originPoint"]["x"], s["originPoint"]["y"]; m = s["customCollisionMask"][0] if s["hasCustomCollisionMask"] else [{"x": 0, "y": 0}, {"x": w, "y": hh}]
    x0, x1 = min(q["x"] for q in m), max(q["x"] for q in m); y0, y1 = min(q["y"] for q in m), max(q["y"] for q in m)
    cx, cy, mx, my = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * escala, (y1 - y0) / 2 * escala
    return ((ox - x0) * escala - 0.5, (oy - y0) * escala - 0.5, (x1 - ox) * escala + 0.5, (y1 - oy) * escala + 0.5, ((ox - cx) * escala) % C, ((oy - cy) * escala) % C, 2 * mx, 2 * my)
def bloque_js(p, marca):
    """El unico evento JavaScript del proyecto cuya primera linea contiene `marca`."""
    r = []
    def w(es):
        for e in es:
            if e.get("inlineCode") and marca in e["inlineCode"][0]: r.append(e)
            w(e.get("events", []))
    for x in p["externalEvents"] + p["layouts"]: w(x["events"])
    assert len(r) == 1, "%d bloques con %r" % (len(r), marca)
    return r[0]
def cambia_js(p, marca, *cambios):
    """Sustituye texto en ese bloque; cada (viejo, nuevo) debe aparecer una vez (o las que diga el tercer valor)."""
    e = bloque_js(p, marca); s = "\n".join(e["inlineCode"])
    for viejo, nuevo, *n in cambios:
        assert s.count(viejo) == (n[0] if n else 1), "%s: %d veces: %s" % (marca, s.count(viejo), viejo)
        s = s.replace(viejo, nuevo)
    e["inlineCode"] = s.split("\n")
def grupo(p, externo, nombre): return next(e for e in next(x for x in p["externalEvents"] if x["name"] == externo)["events"] if e.get("name") == nombre)
def evento_js(codigo, objetos=""):
    return {"type": "BuiltinCommonInstructions::JsCode", "inlineCode": codigo.rstrip("\n").split("\n"), "parameterObjects": objetos, "useStrict": True, "eventsSheetExpanded": False}
def comentario(texto):
    return {"type": "BuiltinCommonInstructions::Comment", "color": {"b": 109, "g": 230, "r": 255, "textB": 0, "textG": 0, "textR": 0}, "comment": texto}
def instr(tipo, *params): return {"type": {"value": tipo}, "parameters": list(params)}
def evento(condiciones, acciones): return {"type": "BuiltinCommonInstructions::Standard", "conditions": condiciones, "actions": acciones}
def grupo_nuevo(nombre, eventos, color=(60, 228, 70)):
    return {"colorB": color[2], "colorG": color[1], "colorR": color[0], "creationTime": 0, "folded": True, "name": nombre, "source": "", "type": "BuiltinCommonInstructions::Group", "events": eventos, "parameters": []}
