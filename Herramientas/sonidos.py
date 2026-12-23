"""Sonidos provisionales hechos por codigo (fases 151 y 153, Docs/34). Cada sonido es una receta de capas en RECETAS: cambiarlo o anadir uno no toca eventos ni JavaScript.
Uso:  python3 Herramientas/sonidos.py proyecto.json [--rehacer [Nombre...]]      (necesita numpy; cierra GDevelop antes)
- Crea assets/sonidos/<nombre>.wav, su recurso y DatosGame.Sonidos.<Nombre>. Solo lo que falta; con --rehacer, tambien los que nombres (o todos).
- Sonido definitivo: pon tu archivo con el mismo nombre encima, o cambia DatosGame.Sonidos.<Nombre>.Recurso, y no uses --rehacer despues.
Capas (tiempos en s, frecuencias en Hz):
  R(t, dur, vol, lp, lp2, hp)     ruido con filtro que va de lp a lp2: golpes, disparos, aire
  T(t, dur, vol, f, f2, onda)     tono que baja o sube de f a f2: "seno", "cuadrada", "sierra"
  M(t, dur, vol, f...)            metal: varios tonos secos a la vez
receta = {"capas": [...], "eco": (dur, vol, lp), "fuerza": saturacion, "vol": Volumen, "tono": (min, max), "grupo": "Juego"}"""
import sys, os, re, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
import numpy as np
F = 32000
def R(t, dur, vol, lp=8000, lp2=None, hp=0): return ("r", t, dur, vol, lp, lp2 or lp, hp)
def T(t, dur, vol, f, f2=None, onda="seno"): return ("t", t, dur, vol, f, f2 or f, onda)
def M(t, dur, vol, *f): return ("m", t, dur, vol, f)
def disparo(cuerpo, chasquido, grave, cola, brillo=7000, dur=.16):
    """Un disparo: chasquido, cuerpo de ruido que se apaga, golpe grave y cola."""
    return [R(0, .012, chasquido, 14000, hp=2500), R(0, dur, cuerpo, brillo, 500), T(0, dur * .8, grave * .5, 230, 62), R(.03, cola, .22, 1800, 250)]
def dis(vol, *a, eco=(.35, .25, 2600), fuerza=2.2, extra=(), **k): return {"capas": disparo(*a, **k) + list(extra), "eco": eco, "fuerza": fuerza, "vol": vol, "tono": (.96, 1.04)}
RECETAS = {
 # ---------- Un disparo por arma (Armas.<X>.Feedback.Sonido) ----------
 "Disparo_Pistola": dis(.75, .8, .7, .7, .22),
 "Disparo_Revolver": dis(.9, 1, .8, 1.1, .4, 5200, .24, eco=(.55, .35, 2200), extra=[M(.0, .05, .2, 2100, 3300)]),
 "Disparo_SB24": dis(.6, .7, .8, .45, .12, 8500, .09, eco=(.2, .15, 3000)),
 "Disparo_SK9": dis(.7, .75, .5, .8, .2, 4200, .15, extra=[M(.02, .06, .15, 1500, 2300)]),
 "Disparo_SKD9": dis(1, 1.1, 1, 1.2, .8, 9500, .3, eco=(1.1, .5, 2000), fuerza=3),
 "Disparo_Rifle": dis(.75, .9, .9, .7, .25, 9000, .13, eco=(.4, .28, 3000), fuerza=2.8),
 "Disparo_Carabina": dis(.8, .95, .95, .85, .35, 7800, .17, eco=(.55, .32, 2800), fuerza=2.6),
 "Disparo_Escopeta": dis(1, 1.2, .6, 1.4, .6, 4500, .32, eco=(.6, .4, 1500), fuerza=3.2, extra=[M(.34, .05, .16, 900, 1450), M(.45, .05, .2, 1200, 1900)]),
 "Disparo_EscopetaAuto": dis(.9, 1.1, .6, 1.1, .4, 4800, .22, eco=(.4, .3, 1700), fuerza=3),
 "Disparo_Lanzamisiles": {"capas": [T(0, .22, 1.2, 120, 38), R(0, .7, .8, 900, 4200), R(.05, .8, .35, 6000, 900, 1200)], "eco": (.5, .3, 1500), "fuerza": 2, "vol": .95, "tono": (.95, 1.03)},
 "Disparo_Rata": dis(.7, .85, .8, .55, .18, 8200, .12, eco=(.28, .22, 2800)),
 "Disparo_Zumbador": dis(.6, .7, .9, .35, .1, 9500, .07, eco=(.16, .14, 3200)),
 "Disparo_Recortada": dis(1, 1.4, .8, 1.6, .7, 4000, .38, eco=(.7, .45, 1400), fuerza=3.6),
 "Disparo_Aguila": dis(.95, 1.1, 1, 1.3, .5, 5600, .26, eco=(.7, .4, 2000), fuerza=2.8),
 "Disparo_Avispa": dis(.6, .75, .6, .5, .14, 6800, .09, eco=(.2, .16, 2800), extra=[M(.02, .04, .1, 1700, 2600)]),
 "Disparo_Vibora": dis(.55, .65, .7, .4, .08, 9000, .055, eco=(.14, .14, 3200)),
 "Disparo_Colmena": dis(.58, .7, .7, .4, .1, 7800, .07, eco=(.16, .16, 3000), extra=[M(.01, .03, .08, 2600, 3900)]),
 "Disparo_VK47": dis(.85, 1, .9, 1.05, .35, 6400, .17, eco=(.55, .34, 2300), fuerza=3, extra=[M(.03, .05, .12, 760, 1210)]),
 "Disparo_Clarin": dis(.72, .85, 1, .6, .2, 9800, .1, eco=(.3, .24, 3200), fuerza=2.8),
 "Disparo_Lince": dis(.74, .9, .85, .75, .25, 8400, .13, eco=(.42, .28, 2900), fuerza=2.6),
 "Disparo_Cicatriz": dis(.88, 1.05, 1, 1.1, .4, 7000, .18, eco=(.6, .36, 2400), fuerza=3.2),
 "Disparo_Martillo": dis(.85, 1.05, .8, 1.15, .28, 6000, .13, eco=(.4, .3, 2200), fuerza=3.2, extra=[M(.02, .05, .14, 620, 980)]),
 "Disparo_Halcon": dis(1, 1.1, 1.2, 1.2, .9, 10000, .3, eco=(1.3, .5, 2100), fuerza=3, extra=[M(.55, .04, .14, 1500, 2300), M(.72, .05, .16, 1200, 1900)]),
 "Disparo_Behemot": dis(1, 1.4, 1, 1.8, 1, 7000, .45, eco=(1.5, .6, 1500), fuerza=4),
 "Disparo_PulsoP1": {"capas": [T(0, .16, .8, 1500, 260, "cuadrada"), R(0, .03, .5, 9000, 2500), T(0, .08, .5, 200, 80)], "eco": (.25, .2, 4000), "vol": .55, "tono": (.94, 1.06)},
 "Disparo_Prisma": {"capas": [T(0, .1, .7, 2400, 900, "sierra"), T(0, .12, .4, 1210, 600), R(0, .02, .4, 12000, hp=3000)], "eco": (.16, .16, 5000), "vol": .45, "tono": (.96, 1.05)},
 "Disparo_Arco": {"capas": [R(0, .02, 1.2, 13000, hp=2500), R(.01, .3, .8, 9000, 1800, 900), T(0, .3, .6, 95, 60, "sierra"), R(.08, .02, .9, 12000, hp=2500), R(.17, .02, .7, 12000, hp=2500)], "eco": (.4, .3, 3500), "fuerza": 2, "vol": .75, "tono": (.92, 1.08)},
 "Disparo_Nova": {"capas": [T(0, .4, .9, 90, 420, "sierra"), T(0, .3, 1, 160, 45), R(0, .35, .5, 1200, 5000)], "eco": (.6, .35, 2200), "fuerza": 1.8, "vol": .8, "tono": (.95, 1.04)},
 "Disparo_MandoCero": {"capas": [T(0, .05, .5, 1750, 1750, "cuadrada"), T(.06, .05, .5, 1320, 1320, "cuadrada"), R(.1, .25, .6, 7000, 1500, 800)], "eco": (.2, .15, 4000), "vol": .5, "tono": (.98, 1.02)},
 "Disparo_Desgarrador": {"capas": [T(0, .2, .9, 420, 70, "sierra"), T(0, .22, .6, 433, 52, "sierra"), R(0, .15, .8, 5000, 700), M(0, .18, .4, 311, 467, 741)], "eco": (.5, .35, 1800), "fuerza": 2.6, "vol": .8, "tono": (.9, 1.06)},
 # ---------- Golpes e impactos ----------
 "DanoJugador": {"capas": [T(0, .15, .55, 190, 60), R(0, .06, .9, 5200, 900), M(.004, .24, .6, 415, 690, 1130), R(.02, .13, .35, 7500, 3000, 2600)], "eco": (.18, .18, 2400), "fuerza": 1.8, "vol": .85, "tono": (.94, 1.06)},
 "ImpactoCarne": {"capas": [R(0, .07, 1, 1500, 300), T(0, .09, .4, 230, 80), R(.015, .06, .5, 3800, 1200, 700)], "fuerza": 1.6, "vol": .7, "tono": (.9, 1.12)},
 "ImpactoMetal": {"capas": [R(0, .012, .9, 12000, hp=2500), M(0, .2, .6, 1730, 2610, 4120), M(.0, .07, .5, 780, 1190), T(0, .05, .5, 260, 110)], "eco": (.15, .12, 5000), "fuerza": 1.3, "vol": .6, "tono": (.9, 1.12)},
 "ImpactoMuro": {"capas": [R(0, .03, 1, 6500, 1200), T(0, .04, .5, 300, 120), R(.03, .05, .35, 4200, 1800, 900), R(.075, .04, .2, 5200, 2500, 1200), R(.11, .03, .12, 5200, 2500, 1500)], "eco": (.12, .12, 3000), "fuerza": 1.5, "vol": .42, "tono": (.88, 1.15)},
 # ---------- Recarga: una pareja por familia (Config.Familias.<F>.SonidoRecarga y SonidoRecargaFin). La ligera empieza con Recarga ----------
 "RecargaFin": {"capas": [R(0, .012, .7, 11000, hp=2500), M(0, .05, .8, 1900, 2850), R(.07, .015, .9, 12000, hp=2500), M(.07, .1, 1, 2300, 3450, 4700)], "eco": (.12, .12, 5000), "vol": .6},
 "Recarga_Automatica": {"capas": [M(0, .05, .8, 980, 1560), R(0, .03, .6, 6500, 1500), R(.1, .16, .4, 3800, 1300, 700), T(.24, .07, .7, 190, 85), M(.24, .08, .7, 760, 1240), R(.24, .03, .6, 5200, 1200)], "eco": (.12, .12, 2800), "vol": .6},
 "RecargaFin_Automatica": {"capas": [R(0, .06, .6, 5200, 2200, 1100), M(0, .05, .7, 1300, 2050), M(.1, .09, 1.1, 1650, 2480, 3700), T(.1, .06, .7, 240, 95), R(.1, .02, 1, 11000, hp=2000)], "eco": (.16, .16, 3600), "fuerza": 1.8, "vol": .7},
 "Recarga_Pesada": {"capas": [M(0, .09, .9, 430, 690, 1130), T(0, .1, .8, 130, 60), R(.12, .22, .5, 2400, 700, 300), T(.36, .1, 1, 110, 50), M(.36, .1, .7, 380, 610)], "eco": (.2, .2, 1700), "fuerza": 1.8, "vol": .75},
 "RecargaFin_Pesada": {"capas": [R(0, .1, .8, 3200, 1100, 500), M(0, .08, .8, 720, 1150), T(.16, .11, 1.1, 150, 52), M(.16, .16, 1.1, 880, 1390, 2100), R(.16, .03, 1, 9000, 1800)], "eco": (.28, .25, 2200), "fuerza": 2.2, "vol": .85},
 "Recarga_Energia": {"capas": [T(0, .28, .6, 760, 140, "sierra"), R(0, .2, .35, 5000, 700), M(.26, .05, .5, 1200, 1900)], "eco": (.2, .2, 3500), "vol": .45},
 "RecargaFin_Energia": {"capas": [T(0, .22, .5, 260, 1040, "sierra"), T(.2, .16, .6, 1320), T(.2, .12, .3, 2640), R(.2, .02, .4, 12000, hp=3000)], "eco": (.25, .2, 5000), "vol": .5},
 # ---------- Acciones ----------
 "Denegado": {"capas": [T(0, .08, .7, 196, 185, "cuadrada"), T(.1, .13, .7, 147, 139, "cuadrada")], "fuerza": 1, "vol": .32, "grupo": "Interfaz"},
 "LlaveAbre": {"capas": [M(0, .03, .7, 2400, 3600), M(.09, .03, .6, 2100, 3100), T(.2, .1, .8, 120, 70), M(.2, .14, .8, 540, 880, 1460), R(.2, .05, .6, 3500, 800), T(.34, .1, .25, 880), T(.42, .16, .3, 1318)], "eco": (.25, .2, 3000), "vol": .7},
 "RecogerRaro": {"capas": [R(0, .03, .4, 5000, 1500, 700), T(.03, .1, .4, 784), T(.09, .12, .4, 988), T(.15, .24, .45, 1480)], "eco": (.35, .25, 5000), "vol": .5, "grupo": "Interfaz"},
 "Fabricar": {"capas": [M(0, .09, .8, 620, 990, 1700), R(0, .03, .6, 4000, 900), M(.17, .09, .8, 660, 1050, 1800), R(.17, .03, .6, 4000, 900), R(.34, .22, .4, 5200, 1500, 900), M(.36, .28, .5, 1240, 1870)], "eco": (.25, .2, 3500), "vol": .65},
 "Aprender": {"capas": [R(0, .12, .25, 6000, 2500, 1500), T(.08, .1, .35, 523), T(.16, .1, .35, 659), T(.24, .1, .35, 784), T(.32, .35, .4, 1046)], "eco": (.45, .3, 5000), "vol": .5, "grupo": "Interfaz"},
 "Construir": {"capas": [T(0, .5, .7, 60, 95, "sierra"), M(.05, .1, .7, 430, 710, 1200), M(.25, .1, .7, 470, 760, 1300), R(.45, .25, .5, 900, 5000), T(.62, .35, .8, 90, 45), M(.62, .5, .6, 392, 588, 784), T(.7, .5, .3, 784), T(.78, .55, .3, 1175)], "eco": (.6, .35, 3000), "fuerza": 1.6, "vol": .8},
 "Curar": {"capas": [R(0, .25, .35, 3500, 900, 500), T(.05, .2, .35, 392, 523), T(.22, .3, .35, 659, 784)], "eco": (.3, .2, 4000), "vol": .5},
 "CajaAbrir": {"capas": [M(0, .05, .6, 880, 1390), R(.03, .16, .5, 1800, 600), T(.03, .12, .4, 140, 90)], "eco": (.15, .15, 2500), "vol": .45},
 # ---------- Salidas ----------
 "GeneradorEncender": {"capas": [M(0, .06, .9, 700, 1150), T(.08, 1.1, .6, 38, 92, "sierra"), R(.08, 1.1, .4, 300, 1600), M(.95, .2, .4, 1100, 1650)], "eco": (.4, .25, 1800), "fuerza": 1.6, "vol": .75},
 "SalidaLlamar": {"capas": [M(0, .04, .8, 1500, 2300), T(.07, .1, .5, 660), T(.19, .1, .5, 660), T(.31, .22, .55, 990)], "eco": (.4, .25, 3500), "vol": .6},
 "SalidaSirena": {"capas": [T(0, .75, .6, 420, 640, "sierra"), T(.75, .75, .6, 640, 420, "sierra"), T(0, 1.5, .3, 210, 212, "cuadrada")], "eco": (.7, .4, 2200), "fuerza": 1.4, "vol": .6, "tono": (1, 1)},
 "SalidaMotor": {"capas": [T(0, .5, .5, 70, 64, "sierra"), R(0, .5, .35, 700, 500), M(.3, .05, .3, 900, 1400)], "eco": (.3, .2, 1500), "vol": .45},
 "SalidaAbierta": {"capas": [R(0, .35, .6, 900, 3800), T(0, .3, .6, 55, 110), M(.3, .3, .7, 440, 660, 880), T(.42, .15, .4, 880), T(.54, .4, .4, 1320)], "eco": (.6, .3, 3500), "vol": .75},
 "EnlaceTono": {"capas": [T(0, .09, .6, 520), T(0, .05, .25, 1040), R(0, .012, .25, 7000)], "eco": (.18, .18, 3800), "vol": .4, "tono": (1, 1)},
 "EnlaceCorte": {"capas": [R(0, .16, .7, 6500, 600), T(0, .22, .6, 420, 90, "sierra")], "eco": (.25, .2, 2000), "fuerza": 1.6, "vol": .55},
 "Refuerzo": {"capas": [T(0, .5, .7, 95, 60, "sierra"), R(.02, .45, .5, 900, 260), M(.12, .2, .4, 310, 470), T(.5, .45, .5, 70, 48, "sierra")], "eco": (.9, .45, 1300), "fuerza": 1.8, "vol": 1},
 "Extraido": {"capas": [R(0, .5, .4, 800, 5500), T(.0, .16, .4, 392), T(.12, .16, .4, 523), T(.24, .16, .4, 659), T(.36, .7, .5, 784), T(.36, .7, .3, 1046), T(.36, .5, .5, 98, 98)], "eco": (.8, .35, 4500), "vol": .75},
 # ---------- Final de partida ----------
 "CuentaPaso": {"capas": [T(0, .03, .6, 1200), R(0, .01, .4, 9000)], "vol": .25, "grupo": "Interfaz", "tono": (.95, 1.1)},
 "CuentaFin": {"capas": [T(0, .1, .4, 784), T(.07, .3, .45, 1175), M(.07, .3, .2, 2350, 3520)], "eco": (.35, .25, 5000), "vol": .5, "grupo": "Interfaz"},
 "Perdida": {"capas": [T(0, .5, .6, 180, 60, "sierra"), R(0, .4, .4, 2600, 300), T(.05, .7, .5, 92, 55)], "eco": (.7, .35, 1200), "fuerza": 1.4, "vol": .6},
}
def paso_bajo(x, a, b):  # un polo doble con corte que se mueve de a a b
    c = 1 - np.exp(-2 * np.pi * np.geomspace(a, b, len(x)) / F); y = np.empty_like(x)
    for _ in range(2):
        s = 0.0
        for i in range(len(x)): s += c[i] * (x[i] - s); y[i] = s
        x = y.copy()
    return y
def capa(c, rnd):
    k, t, dur, vol = c[:4]; n = int(dur * F); q = np.arange(n) / F; env = np.exp(-4.6 * q / dur) * np.minimum(1, q / .001)
    if k == "r":
        x = rnd.standard_normal(n); lp, lp2, hp = c[4:]; x = paso_bajo(x, lp, lp2)
        if hp: x -= paso_bajo(x, hp, hp)
        x /= 2.6 * np.sqrt((x[:max(8, n // 4)] ** 2).mean()) + 1e-9  # al empezar esta lo fuerte
    elif k == "t":
        f, f2, onda = c[4:]; ph = np.cumsum(np.geomspace(f, f2, n)) / F * 2 * np.pi
        x = np.sin(ph) if onda == "seno" else sum(np.sin(ph * h) / h for h in (range(1, 9) if onda == "sierra" else range(1, 9, 2))) * .7; env = np.exp(-3 * q / dur) * np.minimum(1, q / .003) * np.minimum(1, (dur - q) / .01)
    else: x = sum(np.sin(2 * np.pi * f * (1 + .003 * i) * q) * np.exp(-i * 9 * q) / (i + 1) for i, f in enumerate(c[4]))
    return int(t * F), x * env * vol
def sonido(nombre, r):
    rnd = np.random.default_rng(sum(map(ord, nombre))); cs = [capa(c, rnd) for c in r["capas"]]; eco = r.get("eco"); n = max(a + len(x) for a, x in cs) + (int(eco[0] * F) if eco else 0); s = np.zeros(n)
    for a, x in cs: s[a:a + len(x)] += x
    if eco:
        m = int(eco[0] * F); ir = paso_bajo(rnd.standard_normal(m), eco[2], eco[2] * .4) * np.exp(-5 * np.arange(m) / m); ir /= np.sqrt((ir ** 2).sum()) + 1e-9; N = n + m
        s += eco[1] * np.fft.irfft(np.fft.rfft(s, N) * np.fft.rfft(ir, N), N)[:n]
    k = r.get("fuerza", 1.2); s = np.tanh(s * k); s *= .92 / np.abs(s).max(); f = int(.01 * F); s[-f:] *= np.linspace(1, 0, f)
    return (s * 32767).astype("<i2")
def archivo(n): return re.sub(r"(?<=[a-z])(?=[A-Z])", "_", n).lower() + ".wav"
def todo(p, ruta, rehacer=()):
    dg = gvar(p, "DatosGame"); S = child(dg, "Sonidos"); rs = p["resources"]["resources"]
    for n, r in RECETAS.items():
        a = archivo(n); real = os.path.join(os.path.dirname(os.path.abspath(ruta)), "assets", "sonidos", a)
        if n in rehacer or not os.path.exists(real):
            with wave.open(real, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes(sonido(n, r).tobytes())
        if not any(x["name"] == a for x in rs): rs.append({"file": "assets/sonidos/" + a, "kind": "audio", "metadata": "", "name": a, "preloadAsMusic": False, "preloadAsSound": False, "preloadInCache": False, "userAdded": True})
        v = child(S, n); d = {"Bucle": 0, "Grupo": r.get("grupo", "Juego"), "Recurso": a, "TonoMax": r.get("tono", (.97, 1.03))[1], "TonoMin": r.get("tono", (.97, 1.03))[0], "Unico": 0, "Volumen": r["vol"]}
        if v is None or n in rehacer: setchild(S, n, d)
if __name__ == "__main__":
    a = sys.argv[1:]; ruta = a[0]; p = cargar(ruta); otra = a[a.index("--rehacer") + 1:] or list(RECETAS) if "--rehacer" in a else (); todo(p, ruta, otra); guardar_validado(p, ruta); print(len(RECETAS), "sonidos puestos")
