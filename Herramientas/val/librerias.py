"""Orden de inicializacion de las librerias game.ls* / runtimeScene.ls* (ADR-020).
Por cada escena expande los enlaces en orden y comprueba que todo bloque JS que usa una libreria antes de su
bloque creador la proteja (p. ej. `const L = game.lsInv; if (!L) return;`). Tambien exige `version` (no `v`).
Uso: python3 Herramientas/val/librerias.py Lost_Signal_Extraction.json   (sale con 1 si hay errores)"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import piezas
p = json.load(open(sys.argv[1], encoding="utf-8"))
EXT = {e["name"]: e for e in p["externalEvents"]}
def bloques(evs, vistos):
    for i, e in enumerate(evs):
        if e.get("type") == "BuiltinCommonInstructions::Link":
            t = e.get("target")
            if t in EXT and t not in vistos: yield from bloques(EXT[t]["events"], vistos | {t})
        if "inlineCode" in e and not e["inlineCode"][0].startswith(piezas.PIEZA): yield (piezas.entera(evs, i), "/".join(sorted(vistos)) or "escena")
        yield from bloques(e.get("events", []), vistos)
# Sintaxis de cada bloque JS (fase 86): un parentesis de menos solo se veia al ejecutar la simulacion. Necesita `node`; sin el, se omite.
import shutil, subprocess, tempfile
def _sintaxis():
    if not shutil.which("node"): return []
    mal, vistos = [], set()
    for ex in p["externalEvents"] + p["layouts"]:
        for c, _ in bloques(ex["events"], frozenset()):
            if c in vistos: continue
            vistos.add(c)
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f: f.write("(function (runtimeScene) {\n" + c + "\n});" if not c.lstrip().startswith("(function") and "(function (runtimeScene)" not in c else c)
            r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True); os.unlink(f.name)
            if r.returncode: mal.append("JS con error de sintaxis (" + ex["name"] + "): " + c.strip().split("\n")[0][:70] + " -> " + (r.stderr.strip().split("\n")[-1] if r.stderr else ""))
    return mal
CREA = re.compile(r"(game|runtimeScene)\.(ls[A-Z]\w*) = ")
errores, tabla, GAME = _sintaxis(), {}, set()
for esc in p["layouts"]:
    bl = list(bloques(esc["events"], frozenset()))
    def_idx = {}
    for i, (c, _) in enumerate(bl):
        for m in CREA.finditer(c):
            def_idx.setdefault(m.group(2), i)
            if m.group(1) == "game": GAME.add(m.group(2))
    for i, (c, origen) in enumerate(bl):
        for lib in set(re.findall(r"(?:game|getGame\(\))\.(ls[A-Z]\w*)", c)):
            d = def_idx.get(lib)
            if d is not None and i >= d: continue
            # usada antes de crearse (o nunca creada en esta escena): debe haber guarda en el bloque
            alias = re.findall(r"const (\w+) = (?:game|runtimeScene\.getGame\(\))\." + lib + r"\b", c) + re.findall(r"(\w+) = game\." + lib + r"\b", c)
            guard = any(re.search(r"!\s*" + re.escape(a) + r"\b", c) or re.search(r"\b" + re.escape(a) + r"\s*\?", c) or re.search(r"if \(\s*" + re.escape(a) + r"\s*\)", c) for a in alias) or re.search(r"\?\s*(game|runtimeScene\.getGame\(\))\." + lib, c) or re.search(r"(if \(!|&& |\? |\|\| !)\s*(game|runtimeScene\.getGame\(\))\." + lib, c) or re.search(r"\(\s*(game|runtimeScene\.getGame\(\))\." + lib + r"\s*&&", c) or re.search(lib + r"\s*\?", c)
            if not guard: errores.append(f"{esc['name']}: bloque {i} ({origen[:40]}) usa {lib} " + (f"antes de crearla (bloque {d})" if d is not None else "y la escena no la crea") + " sin guarda")
    for lib, d in def_idx.items(): tabla.setdefault(lib, set()).add(bl[d][1].split("/")[-1])
def propios(evs):
    for e in evs:
        if "inlineCode" in e: yield "\n".join(e["inlineCode"])
        yield from propios(e.get("events", []))
for e in EXT.values():
    for c in propios(e["events"]):
        # `game` sin declarar: el juego se corta al llegar a esa linea (fase 284). Lo demas sin declarar lo ve val/motor.js al jugar
        limpio = re.sub(r"(?m)//.*$", "", c)
        if re.search(r"(?<![\w.$])game\.", limpio) and not re.search(r"\bgame\s*=(?!=)|function\s*\w*\s*\([^)]*\bgame\b|\{[^{}]*\bgame\b[^{}]*\}\s*=", limpio): errores.append(f"{e['name']}: un bloque usa `game` sin declararlo ({c[:50]!r})")
        if re.search(r"\b(ls[A-Z]\w*)\.v !==", c): errores.append(f"{e['name']}: usa .v en vez de .version")
        # fase 90: la guarda de version (`game.lsX.version === N`) debe coincidir con el `version: N` del objeto; si no, se recrea la libreria cada fotograma y pierde su estado
        for lib, n in re.findall(r"game\.(ls[A-Z]\w*)\.version\s*(?:===|!==)\s*(\d+)", c):
            vs = set(re.findall(r"^\s*version:\s*(\d+),", c, re.M))
            if vs and n not in vs: errores.append(f"{e['name']}: {lib} comprueba la version {n} pero el objeto es {sorted(vs)}")
# ADR-130: una libreria que crece se parte en piezas. Un bloque pasado de TOPE = sacar una pieza (Docs/13), no subir el tope.
TOPE = 24000
def _piezas(evs, ext):
    nucleo = None
    for e in evs:
        if "inlineCode" in e:
            c = "\n".join(e["inlineCode"]); m = re.match(r"// \[pieza de (ls\w+)\] (\w+):", c)
            if len(c) > TOPE: errores.append(f"{ext}: el bloque «{e['inlineCode'][0][:60]}» tiene {len(c)} letras (tope {TOPE}): saca una pieza (Docs/13)")
            if not m:
                if not c.startswith(piezas.PIEZA): nucleo = c
                elif not nucleo: errores.append(f"{ext}: «{e['inlineCode'][0][:60]}» no va detras de su bloque")
            elif not nucleo or not re.search(r"game\." + m.group(1) + r" = |\b\w+\.piezas = \{\}", nucleo): errores.append(f"{ext}: la pieza {m.group(1)}.{m.group(2)} no va justo detras de su libreria")
            else:
                da = set(re.findall(r"(\w+):", (re.search(r"\.dentro = \{(.*?)\};", nucleo, re.S) or [0, ""])[1]))
                pide = set(re.findall(r"\w+", (re.search(r"const \{(.*?)\} = \w+\.dentro;", c) or [0, ""])[1]))
                if pide - da: errores.append(f"{ext}: la pieza {m.group(1)}.{m.group(2)} pide {sorted(pide - da)} y su libreria no lo da en `dentro`")
                if m.group(2) != "Paso" and f".piezas.{m.group(2)} = true" not in c: errores.append(f"{ext}: la pieza {m.group(1)}.{m.group(2)} no se apunta en `piezas`")
        _piezas(e.get("events", []), ext)
for e in EXT.values(): _piezas(e["events"], e["name"])
# fase 201: dos librerias que se necesitan a la vez ya no se pueden llevar por separado
for k in piezas.ciclos(piezas.analiza(p)): errores.append(f"{k}: se necesita a si misma a traves de otra libreria (python3 Herramientas/piezas.py {k}); ponle guarda a una de las dos")
print("Creadores:", {k: sorted(v) for k, v in sorted(tabla.items()) if k in GAME})
print("\n".join(errores) if errores else "SIN ERRORES")
sys.exit(1 if errores else 0)
