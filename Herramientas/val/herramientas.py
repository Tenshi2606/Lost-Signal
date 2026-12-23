"""Prueba las herramientas que crean contenido (nuevo_*.py, nueva_puerta.py) en una carpeta temporal: el proyecto no se toca.
Uso:  python3 -I Herramientas/val/herramientas.py Lost_Signal_Extraction.json   (~10 s, necesita Pillow)
1. Cada una crea algo encima de lo que dejo la anterior. 2. El resultado pasa los cuatro validadores.
3. Repetir la misma orden tiene que negarse sin escribir nada: ninguna pisa lo que ya existe."""
import sys, os, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
VAL = os.path.dirname(os.path.abspath(__file__)); HER = os.path.dirname(VAL); src = os.path.abspath(sys.argv[1])
ORDENES = [
    ("nuevo_item.py", "PruebaCinta", "Cinta", '{"Repara": 40}', "--loot", "Contenedor_Basico=10"),
    ("nuevo_arma.py", "PruebaRevolver", "Pistola", '{"Arma": {"Dano": 35}, "Item": {"Valor": 90}}', "--loot", "Contenedor_Armas=8"),
    ("nuevo_enemigo.py", "PruebaSkorn", "Skorn", '{"Stats": {"Vida": 40}, "Config": {"Escala": 1.1}}'),
    ("nuevo_enemigo.py", "PruebaRobot", "RobotGuardia", '{"Equipo": {"Arma1": "Arma_Rifle"}, "IA": {"Tactica": {"Agresividad": 0.8}}}'),
    ("nueva_puerta.py", "PruebaPuerta", '{"Nombre": "Puerta de prueba", "Vida": 20}', "[120,190,200]"),
    ("nuevo_tema.py", "PruebaTema", '{"Suelo":[120,60,50],"Muro":[160,80,70],"Zona1":[60,60,90],"Zona2":[90,90,60]}'),
    ("nuevo_mapa.py", "mapa_nuevo.py"),
    ("nuevo_mapa.py", "mapa_campo.py"),  # con PALETA (tema nuevo), CASAS y pestaña nueva
    ("nuevo_mapa.py", "mapa_pisa.py"),  # escena nueva con el ID de otro mapa: siempre se niega (EST-03)
]
def corre(guion, *args):
    r = subprocess.run([sys.executable, "-B", guion, *args], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode, (r.stdout + r.stderr).strip()[-4000:]
fallos = []
def mira(bien, que, sale=""):
    print(("ok     " if bien else "FALLO  ") + que)
    if not bien: fallos.append(que); print(sale)
with tempfile.TemporaryDirectory() as tmp:
    en = lambda n: os.path.join(tmp, n)
    shutil.copytree(os.path.join(os.path.dirname(src), "assets"), en("assets")); shutil.copy(src, en("p.json"))
    with open(os.path.join(HER, "niveles", "nivel0.py"), encoding="utf-8") as f: gen = f.read()
    for n, cambio in (("mapa_nuevo.py", 'ID="PruebaMapa", ESCENA="Mapa_Prueba"'), ("mapa_pisa.py", 'ID="Nivel0", ESCENA="Mapa_Pisa"')):
        nuevo = gen.replace('ID="Nivel0", ESCENA="Mapa_Nivel0"', cambio); assert nuevo != gen, "nivel0.py ha cambiado: no se encuentra su ID"
        with open(en(n), "w", encoding="utf-8") as f: f.write(nuevo)
    with open(os.path.join(HER, "niveles", "campo.py"), encoding="utf-8") as f: gen = f.read()
    nuevo = gen.replace('ID="Campo", ESCENA="Mapa_Campo"', 'ID="PruebaCampo", ESCENA="Mapa_PruebaCampo"').replace('TEMA="Campo"', 'TEMA="PruebaCampo"').replace('CATEGORIA="Pruebas"', 'CATEGORIA="PruebaPestana"'); assert nuevo.count("Prueba") >= 4, "campo.py ha cambiado"
    with open(en("mapa_campo.py"), "w", encoding="utf-8") as f: f.write(nuevo)
    def lanza(o, dst): return corre(os.path.join(HER, o[0]), en("p.json"), en(dst), *(en(a) if a.startswith("mapa_") else a for a in o[1:]))
    for o in ORDENES[:-1]:
        rc, sale = lanza(o, "sale.json"); bien = rc == 0 and os.path.exists(en("sale.json"))
        mira(bien, "%s crea %s" % o[:2], sale)
        if bien: os.replace(en("sale.json"), en("p.json"))
    with ThreadPoolExecutor(4) as ex:
        vs = ("datos", "mapa", "enemigos", "librerias")
        for v, (rc, sale) in zip(vs, ex.map(lambda v: corre("-I", os.path.join(VAL, v + ".py"), en("p.json")), vs)): mira(rc == 0, "lo creado pasa %s.py" % v, sale)
        for i, (o, (rc, sale)) in enumerate(zip(ORDENES, ex.map(lambda q: lanza(q[1], "repite%d.json" % q[0]), enumerate(ORDENES)))):
            mira(rc != 0 and not os.path.exists(en("repite%d.json" % i)), "%s no pisa %s" % o[:2], sale)
print("SIN ERRORES" if not fallos else "%d fallos" % len(fallos))
sys.exit(1 if fallos else 0)
