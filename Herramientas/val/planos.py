"""Prueba del generador de niveles (Docs/39): python3 -I Herramientas/val/planos.py Lost_Signal_Extraction.json [semillas=20]   (~15 s)
- Piezas de niveles/estructuras.py: medidas, letras, sitio libre para las puertas, todo comunicado.
- Las fichas de mapas que nadie ha retocado siguen dando los mismos muros que su escena: ampliar el generador no cambia los mapas de antes.
- Las plantillas con SECTORES valen con cualquier semilla y la misma semilla da el mismo plano. Sin motor: que se juegue bien se mira a mano (Docs/12)."""
import sys, os
sys.dont_write_bytecode = True; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [A, os.path.join(A, "niveles")]
from estructuras import *
from gd import cargar, gvar, to_py
from sectores import PAPELES
import planos, plantillas
IGUALES = ["Centro", "Bosque", "Campo", "Alcantarillas", "Comercio", "Bunker", "Paramo", "Base"]  # quitar de aqui el que se retoque a mano en GDevelop
def piezas(D):
    mal = ["Riesgo de %s: %s en sectores.py y otro en DatosGame.Papeles" % (k, v) for k, v in PAPELES.items() if D["Papeles"].get(k, {}).get("Riesgo") != v]
    for n, f in RELLENOS.items():
        if len(f) != 7 or {len(l) for l in f} != {7}: mal.append("%s no mide 7 x 7" % n)
        if set("".join(f)) - {".", *LETRAS}: mal.append("%s usa letras que no existen" % n)
    for n, e in ESTRUCTURAS.items():
        f = e["Plano"]; H, W = len(f), len(f[0])
        if (H + 1) % 8 or (W + 1) % 8 or {len(l) for l in f} != {W}: mal.append("%s no mide 8n - 1 tiles" % n); continue
        if set("".join(f)) - {".", "C", "L", *LETRAS, *PROPS}: mal.append("%s usa letras que no existen" % n)
        if "".join(f).count("C") < len(e["Cajas"]): mal.append("%s tiene mas cajas que sitios C" % n)
        if e["Categoria"] not in FAMILIAS or set(e["Papeles"]) - set(PAPELES): mal.append("%s: categoria o papeles que no existen" % n)
        if {q for l in e.get("Cambia", {}).values() for q in l} - {".", *LETRAS, *PROPS}: mal.append("%s: Cambia usa letras que no existen" % n)
        cajas = [t for q in e["Cajas"] for t in (q if isinstance(q, list) else [q])]
        if e["Zona"] not in D["ZonasBotin"]: mal.append("%s: no existe la zona %s" % (n, e["Zona"]))
        mal += ["%s: no existe %s" % (n, t) for t in e.get("Tropa", []) if t not in D["Enemigos"]] + ["%s: no existe la caja %s" % (n, t) for t in cajas if t not in D["Contenedores"]]
        tapa = [(x, y) for c in range(0, W, 8) for k in (2, 3) for x, y in ((c + k, 0), (c + k, 1), (c + k, H - 1), (c + k, H - 2)) if f[y][x] in CHOCA] + [(x, y) for c in range(0, H, 8) for k in (2, 3) for x, y in ((0, c + k), (1, c + k), (W - 1, c + k), (W - 2, c + k)) if f[y][x] in CHOCA]
        if tapa: mal.append("%s tapa el sitio de una puerta en %s" % (n, tapa[:4]))
        L = {(x, y) for y in range(H) for x in range(W) if f[y][x] not in CHOCA}; v = [next(iter(L))]; L -= set(v)
        for x, y in v:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in L: L.remove(q); v.append(q)
        if L: mal.append("%s tiene sitios sin salida: %s" % (n, sorted(L)[:4]))
        v = [(x, y) for y in range(H) for x in range(W) if (x in (0, W - 1) or y in (0, H - 1)) and f[y][x] not in CHOCA]; vis = set(v)  # desde fuera y sin pasar por una subida
        for x, y in v:
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < W and 0 <= b < H and (a, b) not in vis and f[b][a] not in CHOCA and f[b][a] not in UNE: vis.add((a, b)); v.append((a, b))
        if any(f[y][x] in NIVELES and f[b][a] in NIVELES and NIVELES[f[y][x]] != NIVELES[f[b][a]] for y in range(H) for x in range(W) for a, b in ((x + 1, y), (x, y + 1)) if a < W and b < H): mal.append("%s: dos alturas se tocan sin subida ni borde" % n)
        if any(f[y][x] in ELEVADO for x, y in vis): mal.append("%s: a lo elevado se llega sin subir por una rampa o escalera" % n)
    return mal
def ficha(n):
    p = cargar(sys.argv[1]); D = to_py(gvar(p, "DatosGame")); e = planos.de_escena(p, D, n); import importlib; m = importlib.import_module(n.lower())
    return ["la ficha %s ya no da los muros de su escena" % n] if e["col"] != m.col or (e["W"], e["H"]) != (m.W, m.H) else []
def semilla(a):
    n, s = a
    try:
        m = plantillas.nivel(n, ID="X", NOMBRE="x", SEMILLA=s); m["comprobar"]()
        if s == 1 and plantillas.nivel(n, ID="X", NOMBRE="x", SEMILLA=s)["col"] != m["col"]: return ["%s: la misma semilla da dos planos" % n]
    except (AssertionError, SystemExit) as e: return ["%s semilla %d: %s" % (n, s, e)]
    return []
if __name__ == "__main__":
    from multiprocessing import Pool
    D = to_py(gvar(cargar(sys.argv[1]), "DatosGame")); N = int(sys.argv[2]) if len(sys.argv) > 2 else 20; con = [n for n, q in plantillas.PLANTILLAS.items() if q.get("SECTORES")]
    with Pool() as p: r = p.map_async(ficha, IGUALES, 1); q = p.map_async(semilla, [(n, s) for n in con for s in range(1, N + 1)]); mal = piezas(D) + sum(r.get(), []) + sum(q.get(), [])
    [print("  FALLA", m) for m in mal]; print("PLANOS (%d piezas, %d mapas de antes, %s x %d semillas): %s" % (len(RELLENOS) + len(ESTRUCTURAS), len(IGUALES), "+".join(con), N, "%d FALLOS" % len(mal) if mal else "PASA")); sys.exit(bool(mal))
