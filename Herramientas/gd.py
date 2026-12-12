"""Utilidades comunes de Herramientas/ (leer/escribir el JSON del proyecto GDevelop sin abrir el editor)."""
import json, uuid, copy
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
