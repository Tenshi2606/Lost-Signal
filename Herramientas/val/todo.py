"""Pasa las pruebas con una sola orden y enseña solo el detalle de lo que falla.
Uso: python3 Herramientas/val/todo.py              (todas menos motor.js; varios minutos)
     python3 Herramientas/val/todo.py datos sim    (solo esas; motor.js, el juego con el motor real, es `motor`)
Las rapidas van a la vez; las que ya reparten el trabajo por dentro, de una en una. Sale con 1 si algo falla."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, "..", "..", "Lost_Signal_Extraction.json")
AYUDAS = {"todo", "laboratorio", "junta"}  # no son pruebas; una prueba nueva en esta carpeta entra sola
HAY = {os.path.splitext(f)[0]: f for f in sorted(os.listdir(D)) if f.endswith((".py", ".js"))}
HAY = {k: f for k, f in HAY.items() if k not in AYUDAS}
pide = sys.argv[1:] or [k for k in HAY if k != "motor"]
if set(pide) - set(HAY): sys.exit("No existe: %s. Hay: %s" % (", ".join(set(pide) - set(HAY)), ", ".join(HAY)))
solas = [k for k in pide if "Promise.all([0" in open(os.path.join(D, HAY[k]), encoding="utf-8").read()]


def pasa(k):
    t = time.time(); f = os.path.join(D, HAY[k])
    r = subprocess.run(([sys.executable, "-I"] if f.endswith(".py") else ["node"]) + [f, P] + (["4"] if k == "director" else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    print("%s %-13s %4.0f s" % ("MAL " if r.returncode else "bien", k, time.time() - t), flush=True)
    return (k, r.stdout) if r.returncode else None


with ThreadPoolExecutor(os.cpu_count() or 2) as ex: malas = list(ex.map(pasa, [k for k in pide if k not in solas]))
malas = [x for x in malas + [pasa(k) for k in solas] if x]
for k, s in malas: print("\n===== %s\n%s" % (k, s[-4000:]))
print("\n%d MAL" % len(malas) if malas else "\nTODO BIEN"); sys.exit(bool(malas))
