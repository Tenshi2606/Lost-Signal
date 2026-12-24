"""Que hay que llevarse para usar un sistema en otro juego (fase 201). Se calcula del proyecto: no hay tabla que mantener.
Uso: python3 Herramientas/piezas.py                 (resumen de todas las librerias)
     python3 Herramientas/piezas.py lsSonido [...]  (ficha de una o varias)
Obligatoria = la usa sin preguntar si existe; opcional = con guarda: sin ella solo se pierde esa parte."""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Lost_Signal_Extraction.json")
CREA = re.compile(r"(?:game|runtimeScene\.getGame\(\))\.(ls[A-Z]\w*) = ")


PIEZA = "// [pieza de "  # una libreria grande va en varios bloques seguidos (ADR-130): aqui cuenta entera


def entera(evs, i):
    """El bloque i con las piezas que le siguen."""
    c = "\n".join(evs[i]["inlineCode"])
    for s in evs[i + 1:]:
        if "inlineCode" not in s or not s["inlineCode"][0].startswith(PIEZA): break
        c += "\n" + "\n".join(s["inlineCode"])
    return c


def bloques(evs, ext):
    for i, e in enumerate(evs):
        if "inlineCode" in e and not e["inlineCode"][0].startswith(PIEZA): yield ext, entera(evs, i)
        yield from bloques(e.get("events", []), ext)


def limpio(c): return re.sub(r"(?m)(^|\s)//.*$", "", c)


def guardada(lib, c):
    """True si el bloque pregunta por la libreria antes de usarla (`game.lsX ? ...`, `if (!X) return`). shortcut: mira el bloque, no cada uso; al sacar una pieza, probarla."""
    if re.search(r"\? game\." + lib + r" : null", c): return True
    al = re.findall(r"\b(\w+) = [\w.()]*\." + lib + r"\b(?!\.)", c)
    nombres = [r"\." + lib] + [r"\b" + a for a in al]
    return any(re.search(r"!\s*[\w.()]*" + n + r"\b", c) or re.search(n + r"\b\s*(\?|&&|\))", c) for n in nombres)


def analiza(p):
    todos = [b for e in p["externalEvents"] for b in bloques(e["events"], e["name"])]
    globales = {v["name"] for v in p["variables"]}
    ficha = {}
    for ext, c0 in todos:
        c = limpio(c0)
        for lib in set(CREA.findall(c)):
            f = ficha.setdefault(lib, {"en": set(), "si": set(), "op": set(), "datos": set(), "var": set(), "obj": set(), "lineas": 0})
            f["en"].add(ext + " «" + c0.strip().split("\n")[0].lstrip("/ ")[:60] + "»"); f["lineas"] += c.count("\n") + 1
            f["datos"] |= set(re.findall(r"(?:lsDatos\.leer|\bleer|\bdatos)\(\"([\w.]+)", c)) | set(re.findall(r'"DatosGame"\)\.getChild\("(\w+)"', c))
            f["var"] |= {v for v in globales if v != "DatosGame" and re.search(r'get\("' + v + r'"\)', c)}
            f["obj"] |= set(re.findall(r'(?:getObjects|createObject)\("(\w+)"', c))
            for o in set(re.findall(r"(?:\bgame|\bgm|getGame\(\))\.(ls[A-Z]\w*)", c)) - {lib}: f.setdefault("usa", {}).setdefault(o, []).append(guardada(o, c))
    ficha.pop("lsGuardadoMal", None)  # es una marca, no una libreria
    for lib, f in ficha.items():
        for o, g in f.pop("usa", {}).items():
            if o in ficha: f["op" if all(g) else "si"].add(o)
    return ficha


def arrastra(ficha, lib, consigo=False):
    """Todas las obligatorias, tambien las de las obligatorias."""
    vistas, cola = set(), [lib]
    while cola:
        for o in ficha[cola.pop()]["si"] - vistas - (set() if consigo else {lib}): vistas.add(o); cola.append(o)
    return vistas


def ciclos(ficha): return sorted(k for k in ficha if k in arrastra(ficha, k, True))


if __name__ == "__main__":
    F = analiza(json.load(open(R, encoding="utf-8")))
    pide = sys.argv[1:]
    for x in pide:
        if x not in F: sys.exit("No existe " + x + ". Hay: " + ", ".join(sorted(F)))
    lista = lambda s: ", ".join(sorted(s)) or "nada"
    if not pide:
        for lib in sorted(F, key=lambda k: (len(arrastra(F, k)), k)): print(f"{lib:16} {F[lib]['lineas']:4} lineas   necesita: {lista(arrastra(F, lib))}")
    for lib in pide:
        f = F[lib]
        print(f"{lib}\n  Bloque: {lista(f['en'])}\n  Necesita: {lista(arrastra(F, lib))}\n  Opcional: {lista(f['op'])}\n  Datos (DatosGame): {lista(f['datos'])}\n  Variables globales: {lista(f['var'])}\n  Objetos: {lista(f['obj'])}")
