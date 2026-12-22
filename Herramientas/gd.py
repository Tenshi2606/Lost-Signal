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
    """Como ve el Pathfinding a un enemigo (misma cuenta que lsNav.huella): (izquierda, arriba, derecha, abajo, rejilla x, rejilla y, ancho, alto, corto).
    `corto` = px que la caja se queda corta respecto a la mascara (lo que podria montarse en una caja); None si ningun margen vale para sus 4 lados."""
    import os, struct, math
    o = next(x for x in p["objects"] if x["name"] == nombre); s = o["animations"][0]["directions"][0]["sprites"][0]
    f = next(x["file"] for x in p["resources"]["resources"] if x["name"] == s["image"])
    with open(os.path.join(os.path.dirname(os.path.abspath(ruta)), f), "rb") as h: w, hh = struct.unpack(">II", h.read(24)[16:])
    ox, oy = s["originPoint"]["x"], s["originPoint"]["y"]; m = s["customCollisionMask"][0] if s["hasCustomCollisionMask"] else [{"x": 0, "y": 0}, {"x": w, "y": hh}]
    x0, x1 = min(q["x"] for q in m), max(q["x"] for q in m); y0, y1 = min(q["y"] for q in m), max(q["y"] for q in m)
    cx, cy, mx, my = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * escala, (y1 - y0) / 2 * escala
    lados = [(cx * escala, mx), ((w - cx) * escala, mx), (cy * escala, my), ((hh - cy) * escala, my)]
    k = [math.ceil((b - 0.01) / C) * C for _, b in lados]; alto = min(q - a for q, (a, _) in zip(k, lados)); bajo = max(q - C - a for q, (a, _) in zip(k, lados))
    eb = max(alto - 0.5, bajo + 0.5)
    return (ox * escala + eb, oy * escala + eb, (w - ox) * escala + eb, (hh - oy) * escala + eb, ((ox - cx) * escala) % C, ((oy - cy) * escala) % C, 2 * mx, 2 * my,
            None if bajo >= alto else max(0, max(b - a - eb for a, b in lados)))
