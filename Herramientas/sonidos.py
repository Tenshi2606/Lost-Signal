"""Sonidos provisionales hechos por codigo (fases 151 y 153, Docs/34). Cada sonido es una receta de capas en RECETAS: cambiarlo o anadir uno no toca eventos ni JavaScript.
Uso:  python3 Herramientas/sonidos.py proyecto.json [--rehacer [Nombre...]]      (necesita numpy; cierra GDevelop antes)
- Crea assets/sonidos/<nombre>.wav, su recurso y DatosGame.Sonidos.<Nombre>. Solo lo que falta; con --rehacer, tambien los que nombres (o todos).
- Sonido definitivo: pon tu archivo con el mismo nombre encima, o cambia DatosGame.Sonidos.<Nombre>.Recurso, y no uses --rehacer despues.
- Versiones de un sonido (fase 178):  python3 Herramientas/sonidos.py proyecto.json --variantes 2 Nombre...   Hace <archivo>_v2.wav, _v3.wav... a partir de su Recurso, sea cual sea
  (otro color, tono y caida, misma fuerza), y las pone en DatosGame.Sonidos.<Nombre>.Variantes. Repitelo si cambias el sonido por el definitivo, o pon ahi tus archivos.
- BUCLES: ambientes y tension; se repiten sin corte. dur entera y cada tono, latido o golpe cabe un numero entero de veces.
Capas (tiempos en s, frecuencias en Hz):
  R(t, dur, vol, lp, lp2, hp)     ruido con filtro que va de lp a lp2: golpes, disparos, aire
  T(t, dur, vol, f, f2, onda)     tono que baja o sube de f a f2: "seno", "cuadrada", "sierra"
  M(t, dur, vol, f...)            metal: varios tonos secos a la vez
  S(t, dur, vol, lo, hi)          roce: ruido entre lo y hi que entra y sale suave, sin golpe (hierba, tela, agua que se aparta)
  B(t, dur, vol, lo, hi, n)       n burbujas sueltas: cada una, un tono corto que sube, empezando entre lo y hi
receta = {"capas": [...], "eco": (dur, vol, lp), "fuerza": saturacion, "vol": Volumen, "tono": (min, max), "grupo": "Juego", "versiones": n (n archivos de la misma receta con otro azar: pisadas), "mas": {otros campos de DatosGame.Sonidos}}"""
import sys, os, re, wave, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gd import *
import numpy as np
F = 32000
def R(t, dur, vol, lp=8000, lp2=None, hp=0): return ("r", t, dur, vol, lp, lp2 or lp, hp)
def T(t, dur, vol, f, f2=None, onda="seno"): return ("t", t, dur, vol, f, f2 or f, onda)
def M(t, dur, vol, *f): return ("m", t, dur, vol, f)
def S(t, dur, vol, lo, hi): return ("s", t, dur, vol, lo, hi)
def B(t, dur, vol, lo, hi, n): return ("b", t, dur, vol, lo, hi, n)
def pisada(*capas, vol=.22, **k): return {"capas": list(capas), "fuerza": .5, "vol": vol, "tono": (.94, 1.06), "versiones": 4, **k}  # fuerza .5 = sin saturar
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
 "CambioArma": {"capas": [S(0, .12, .5, 300, 1500), M(.07, .05, .5, 880, 1410, 2240), R(.07, .02, .5, 5000, 1500, 700), T(.07, .05, .4, 210, 110)], "eco": (.1, .08, 2500), "fuerza": .7, "vol": .3},
 "Explosion": {"capas": [R(0, .02, 1, 9000, hp=1500), T(0, .5, 1.2, 95, 30), R(0, .5, .9, 2600, 160), R(.06, 1, .4, 900, 120), R(.35, .05, .15, 4200, 1800, 900), R(.52, .04, .12, 4800, 2000, 1000), R(.71, .04, .08, 4200, 1800, 900)], "eco": (.9, .35, 1000), "fuerza": 1.3, "vol": .75, "tono": (.94, 1.05), "versiones": 3},
 "PuertaRota": {"capas": [T(0, .14, 1, 130, 52), M(0, .3, .6, 310, 515, 870), R(0, .09, .7, 3000, 500), M(.16, .2, .35, 420, 690, 1180), R(.2, .05, .3, 4000, 1200, 600), R(.31, .04, .2, 4500, 1600, 800)], "eco": (.4, .25, 1600), "fuerza": 1, "vol": .55, "tono": (.95, 1.05)},
 "ArmaRota": {"capas": [R(0, .02, 1.1, 12000, hp=1800), M(0, .1, 1, 1480, 2190, 3310), T(0, .12, 1, 210, 58), M(.09, .3, .8, 540, 812, 1370), T(.12, .34, .5, 620, 95, "sierra"), M(.36, .05, .5, 2600, 3900), R(.36, .02, .4, 9000, hp=2500), M(.47, .05, .35, 2250, 3400), M(.55, .04, .22, 2700, 4100)], "eco": (.3, .22, 3200), "fuerza": 1.6, "vol": .8, "tono": (.97, 1.03), "mas": {"Prioridad": 2}},
 "RobotCae": {"capas": [T(0, .12, .9, 120, 55), M(0, .16, .5, 390, 640, 1050), R(0, .05, .5, 2600, 600), M(.11, .12, .3, 520, 850, 1420), R(.12, .04, .3, 3200, 900)], "eco": (.25, .15, 1800), "fuerza": .9, "vol": .4, "tono": (.93, 1.06)},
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
 # ---------- Voces de los enemigos (Config.Voces.<Voz>): pasos, te ha notado, prepara el golpe, muere ----------
 # ---------- Pisadas del jugador (Temas.<T>.Pisos[].Paso; Pasos = el suelo que no dice nada): talon y luego punta, graves y cortas ----------
 "Pasos": pisada(T(0, .06, .5, 180, 90), R(0, .04, .75, 1700, 500), S(.03, .08, .4, 350, 1500), T(.075, .045, .25, 230, 130), R(.075, .03, .35, 1900, 700), eco=(.12, .1, 1200)),
 "PasosMoqueta": pisada(T(0, .08, .5, 130, 75), S(0, .1, .8, 180, 800), S(.07, .09, .4, 220, 1000)),
 "PasosTierra": pisada(T(0, .06, .5, 120, 66), S(0, .12, .6, 180, 1100), S(.03, .1, .35, 900, 2600), S(.1, .11, .3, 700, 2200)),
 "PasosMadera": pisada(T(0, .1, .9, 175, 118), T(0, .06, .35, 340, 262), R(0, .03, .4, 1300, 450), T(.085, .07, .35, 210, 150), eco=(.1, .12, 900)),
 "PasosAgua": pisada(R(0, .05, .55, 2600, 700, 250), B(.012, .13, 1.1, 210, 420, 3), B(.01, .26, .8, 480, 1500, 34), B(.05, .34, .7, 1400, 4200, 40), S(0, .16, .13, 900, 3400), eco=(.16, .08, 1800)),
 "Skorn_Paso": {"capas": [R(0, .05, 1, 900, 250), R(.02, .05, .4, 2600, 900, 500), T(0, .05, .35, 150, 70)], "fuerza": 1.4, "vol": .25, "tono": (.92, 1.08), "mas": {"Alcance": 520, "Prioridad": 0}},
 "Skorn_Alerta": {"capas": [T(0, .4, .7, 170, 430, "sierra"), T(.01, .39, .6, 181, 458, "sierra"), R(0, .4, .5, 1500, 4200, 700), T(.3, .22, .5, 430, 210, "sierra")], "eco": (.3, .25, 2200), "fuerza": 2, "vol": .6, "tono": (.94, 1.06), "mas": {"Prioridad": 2}},
 "Skorn_Prepara": {"capas": [T(0, .3, .8, 85, 165, "sierra"), T(0, .3, .5, 91, 172, "sierra"), R(0, .3, .5, 800, 2600, 400)], "fuerza": 1.8, "vol": .55, "tono": (.95, 1.05), "mas": {"Prioridad": 2}},
 "Skorn_Muerte": {"capas": [T(0, .5, .8, 390, 70, "sierra"), T(0, .5, .5, 402, 64, "sierra"), R(.02, .45, .6, 3200, 350, 200), R(.42, .12, .6, 700, 200)], "eco": (.3, .25, 1800), "fuerza": 1.8, "vol": .6, "tono": (.94, 1.05)},
 "Robot_Paso": {"capas": [M(0, .06, .6, 610, 970, 1540), T(0, .05, .7, 170, 80), R(0, .02, .5, 5000, 1200), T(.05, .06, .12, 900, 1250, "cuadrada")], "eco": (.1, .1, 2800), "fuerza": 1.3, "vol": .25, "tono": (.95, 1.05), "mas": {"Alcance": 520, "Prioridad": 0}},
 "Jefe_Embestida": {"capas": [T(0, .8, .8, 60, 210, "sierra"), T(0, .8, .5, 64, 222, "sierra"), R(0, .8, .5, 500, 3000, 200), R(.2, .06, .6, 900, 250), R(.5, .06, .7, 900, 250)], "eco": (.4, .3, 1600), "fuerza": 2, "vol": .8, "tono": (.97, 1.03), "mas": {"Prioridad": 2}},
 "Jefe_Area": {"capas": [T(0, 1, .7, 240, 52, "sierra"), T(0, 1, .6, 120, 40), R(0, 1, .3, 400, 1600)], "eco": (.4, .3, 1200), "fuerza": 1.8, "vol": .8, "tono": (.98, 1.02), "mas": {"Prioridad": 2}},
 "Jefe_Golpe": {"capas": [R(0, .5, 1, 1600, 120), T(0, .55, 1.4, 90, 30), R(.05, .4, .4, 4000, 700, 500)], "eco": (.9, .45, 1100), "fuerza": 2.6, "vol": .9, "tono": (.96, 1.04), "mas": {"Prioridad": 2}},
 "Jefe_Choque": {"capas": [R(0, .3, 1, 2600, 200), T(0, .35, 1.2, 130, 42), M(.02, .3, .3, 260, 410, 690), T(.35, .6, .4, 300, 140, "sierra")], "eco": (.6, .4, 1500), "fuerza": 2.2, "vol": .85, "tono": (.97, 1.03), "mas": {"Prioridad": 2}},
 "Jefe_Cambio": {"capas": [T(0, 1.1, .9, 90, 260, "sierra"), T(.02, 1.1, .7, 96, 280, "sierra"), R(0, 1.2, .5, 900, 3800, 300), T(.8, .5, .6, 260, 80, "sierra")], "eco": (.9, .45, 1600), "fuerza": 2.2, "vol": .9, "tono": (.98, 1.02), "mas": {"Prioridad": 2}},
 "Skorn_Duda": {"capas": [T(0, .14, .5, 190, 250, "sierra"), R(0, .16, .35, 1800, 900, 500)], "eco": (.2, .2, 2000), "fuerza": 1.6, "vol": .4, "tono": (.94, 1.06), "mas": {"Prioridad": 1}},
 "Robot_Duda": {"capas": [T(0, .06, .5, 520, onda="cuadrada"), T(.1, .09, .5, 620, onda="cuadrada")], "eco": (.2, .2, 3000), "vol": .32, "tono": (.98, 1.02), "mas": {"Prioridad": 1}},
 "Pesada_Duda": {"capas": [T(0, .22, .8, 82, 104, "sierra"), M(.02, .06, .2, 380, 610)], "eco": (.4, .3, 1400), "fuerza": 1.8, "vol": .55, "tono": (.98, 1.02), "mas": {"Prioridad": 1}},
 "Enemigo_Dash": {"capas": [R(0, .03, .5, 2600, 700), R(0, .2, .55, 900, 5200, 400), T(0, .16, .3, 220, 640, "sierra"), M(.17, .04, .25, 700, 1250)], "eco": (.12, .12, 3000), "vol": .4, "tono": (.92, 1.08), "mas": {"Prioridad": 1}},
 "Portal_Escalera": {"capas": [x for i in range(5) for x in (R(i * .2, .07, .75 - i * .09, 900, 220), T(i * .2, .08, .5 - i * .06, 120, 70), S(i * .2 + .02, .06, .2, 800, 2600))], "eco": (.7, .4, 1400), "vol": .55, "tono": (.97, 1.03)},
 "Portal_Ventana": {"capas": [S(0, .32, .5, 500, 2400), R(.3, .05, .7, 1800, 400), M(.31, .12, .25, 1450, 2350, 3100), R(.62, .08, .7, 700, 180), T(.62, .1, .5, 110, 60)], "eco": (.45, .28, 2400), "vol": .55, "tono": (.97, 1.03)},
 "Portal_Tunel": {"capas": [M(0, .16, .35, 210, 333, 520), S(.1, .9, .45, 160, 900), T(.05, 1.1, .4, 58, 44), R(.45, .06, .4, 700, 200), R(.8, .06, .3, 700, 200)], "eco": (1.0, .5, 900), "vol": .6, "tono": (.97, 1.03)},
 "Robot_Prepara": {"capas": [M(0, .04, .4, 1900, 2700), T(.03, .22, .4, 480, 980, "sierra"), R(0, .03, .3, 6000)], "eco": (.15, .15, 3500), "vol": .4, "tono": (.97, 1.03), "mas": {"Prioridad": 2}},
 "Pesada_Prepara": {"capas": [M(0, .08, .5, 700, 1150), T(.05, .6, .6, 90, 330, "sierra"), R(.05, .6, .25, 600, 2600)], "eco": (.4, .3, 1800), "fuerza": 1.8, "vol": .6, "tono": (.98, 1.02), "mas": {"Prioridad": 2}},
 "Robot_Alerta": {"capas": [T(0, .07, .5, 740, onda="cuadrada"), T(.09, .07, .5, 740, onda="cuadrada"), T(.18, .2, .6, 1110, 1130, "cuadrada"), R(0, .02, .3, 8000)], "eco": (.25, .2, 3500), "vol": .45, "tono": (.98, 1.02), "mas": {"Prioridad": 2}},
 "Robot_Muerte": {"capas": [T(0, .7, .6, 760, 48, "cuadrada"), T(.1, .6, .4, 380, 40, "sierra"), R(.05, .05, .7, 11000, hp=2500), R(.22, .04, .6, 11000, hp=2500), M(.4, .25, .5, 330, 520, 840)], "eco": (.3, .25, 2500), "fuerza": 1.5, "vol": .5, "tono": (.95, 1.05)},
 "Pesada_Paso": {"capas": [T(0, .22, 1.2, 74, 36), M(.01, .16, .5, 210, 335, 520), R(0, .07, .7, 1800, 300), T(.16, .14, .12, 320, 210, "sierra")], "eco": (.3, .3, 1200), "fuerza": 2, "vol": .5, "tono": (.96, 1.03), "mas": {"Alcance": 750, "Prioridad": 0}},
 "Pesada_Alerta": {"capas": [T(0, .32, .8, 98, onda="sierra"), T(0, .32, .5, 147, onda="sierra"), T(.4, .5, .9, 98, 92, "sierra"), T(.4, .5, .5, 147, 138, "sierra"), M(0, .1, .3, 420, 650)], "eco": (.7, .4, 1500), "fuerza": 2, "vol": .75, "tono": (.98, 1.02), "mas": {"Prioridad": 2}},
 "Pesada_Muerte": {"capas": [T(0, 1.1, .9, 210, 30, "sierra"), R(.05, .8, .5, 4000, 250), M(.5, .4, .7, 180, 290, 455), T(.75, .3, 1.1, 80, 30)], "eco": (.8, .4, 1400), "fuerza": 2, "vol": .8, "tono": (.97, 1.03)},
 # ---------- Final de partida ----------
 "CuentaPaso": {"capas": [T(0, .03, .6, 1200), R(0, .01, .4, 9000)], "vol": .25, "grupo": "Interfaz", "tono": (.95, 1.1)},
 "CuentaFin": {"capas": [T(0, .1, .4, 784), T(.07, .3, .45, 1175), M(.07, .3, .2, 2350, 3520)], "eco": (.35, .25, 5000), "vol": .5, "grupo": "Interfaz"},
 "Grieta": {"capas": [R(0, .02, .9, 12000, hp=2500), M(.01, .22, .5, 1900, 2870, 4150), R(.06, .02, .7, 12000, hp=2500), M(.07, .16, .35, 2450, 3600), R(.14, .015, .6, 12000, hp=3000), T(0, .7, .8, 74, 38), S(.1, .6, .3, 90, 400)], "eco": (.9, .45, 2600), "fuerza": 1.6, "vol": .6, "tono": (.94, 1.05), "mas": {"Prioridad": 2}},
 "Colapso": {"capas": [T(0, 2.4, 1.2, 70, 24), R(0, 2.2, .8, 300, 2400), T(.1, 1.9, .5, 210, 40, "sierra")] + [x for i in range(14) for x in (R(i * .11, .02, .7 - i * .03, 12000, hp=2500), M(i * .11 + .01, .14, .35 - i * .015, 1500 + (i * 737) % 1900, 2600 + (i * 911) % 2300))], "eco": (1.3, .55, 1800), "fuerza": 1.9, "vol": .85, "mas": {"Prioridad": 2}},
 "Perdida": {"capas": [T(0, .5, .6, 180, 60, "sierra"), R(0, .4, .4, 2600, 300), T(.05, .7, .5, 92, 55)], "eco": (.7, .35, 1200), "fuerza": 1.4, "vol": .6},
}
# Bucles: (dur, capas, volumen, tono del ruido...). ("n", desde Hz, hasta Hz, vol, vaivenes por vuelta, profundidad) ruido; ("t", Hz, vol, vaivenes, profundidad, onda) tono; ("g", [tiempos], receta de capas, vol) golpes con su eco dando la vuelta
def cada(paso, dur, salta=()): return [i * paso for i in range(int(round(dur / paso))) if i not in salta]
BUCLES = {
 "AmbienteHormigon": {"dur": 9, "vol": .32, "capas": [("n", 30, 110, .3, 1, .4), ("n", 160, 420, .28, 2, .6), ("n", 900, 2600, .07, 3, .7), ("t", 50, .06, 0, 0, "seno"), ("t", 150, .03, 1, .5, "seno"),
   ("g", [1.35, 4.8, 5.15], [T(0, .05, .5, 1500, 980), T(.012, .09, .3, 2300, 1500)], .45), ("g", [7.1], [T(0, .9, 1, 62, 34), M(.02, .7, .25, 143, 226, 351)], .5)], "eco": (1.6, .7, 1600)},
 "AmbienteSantuario": {"dur": 12, "vol": .3, "capas": [("n", 40, 140, .2, 1, .3), ("n", 300, 900, .05, 2, .6), ("t", 50, .05, 0, 0, "seno"), ("t", 100, .025, 1, .4, "seno"),
   ("g", [2.4, 2.55], [T(0, .05, .5, 1400, 1800)], .06), ("g", [8.1], [T(0, .12, .5, 900, 700)], .05)], "eco": (.6, .3, 2500)},
 "AmbienteAlcantarilla": {"dur": 9, "vol": .34, "capas": [("n", 40, 130, .22, 1, .4), ("n", 220, 700, .34, 2, .25), ("n", 700, 1500, .13, 4, .4), ("t", 50, .03, 0, 0, "seno"),
   ("g", [.7, 2.3, 3.05, 4.9, 6.2, 7.65, 8.3], [B(0, .16, .7, 380, 820, 3)], .35), ("g", [1.6, 5.6], [T(0, .06, .5, 900, 1300)], .3)], "eco": (1.4, .55, 1500)},
 "Lluvia": {"dur": 6, "vol": .34, "capas": [("n", 500, 9000, .5, 2, .15), ("n", 120, 500, .16, 1, .3), ("g", [i * .13 + (i * 37 % 11) * .009 for i in range(45)], [T(0, .02, .16, 2600, 1500), R(0, .012, .14, 9000, hp=2500)], .5)], "eco": (.4, .15, 5000)},
 "LluviaDentro": {"dur": 6, "vol": .26, "capas": [("n", 60, 420, .5, 2, .2), ("n", 420, 900, .1, 1, .3), ("g", [i * .29 + (i * 37 % 11) * .013 for i in range(20)], [T(0, .05, .3, 420, 260)], .4)], "eco": (.8, .4, 900)},
 "TensionCombate": {"dur": 4, "vol": .4, "capas": [("t", 110, .16, 8, .8, "sierra"), ("t", 116.5, .1, 4, .9, "sierra"), ("n", 200, 700, .16, 8, .8), ("g", cada(.5, 4), [T(0, .2, 1, 92, 42), R(0, .03, .3, 2400, 600)], .8), ("g", cada(1, 4) + [3.75], [M(0, .06, .5, 1240, 1870), R(0, .03, .5, 9000, hp=3000)], .3)], "eco": (.5, .25, 1800)},
 "TensionExtraccion": {"dur": 4, "vol": .4, "capas": [("t", 147, .14, 8, .7, "sierra"), ("t", 220, .09, 16, 1, "cuadrada"), ("t", 233, .07, 8, 1, "cuadrada"), ("n", 1200, 3600, .09, 4, .9), ("g", cada(.25, 4), [T(0, .1, .8, 110, 55)], .5), ("g", cada(.5, 4), [T(0, .05, .5, 880, onda="cuadrada")], .1), ("g", [0, 2], [T(0, .5, 1, 70, 34), R(0, .3, .4, 900, 200)], .9)], "eco": (.6, .3, 2200)},
}
def bucle(nombre, r):
    n = int(r["dur"] * F); q = np.arange(n) / F; rnd = np.random.default_rng(sum(map(ord, nombre))); s = np.zeros(n)
    vai = lambda k, p, fase=0.0: 1 - p * (.5 + .5 * np.cos(2 * np.pi * k * q / r["dur"] + fase)) if k else 1
    for c in r["capas"]:
        if c[0] == "n":
            fr = np.fft.rfftfreq(n, 1 / F); m = (fr >= c[1]) & (fr <= c[2]); x = np.fft.irfft(m * np.exp(2j * np.pi * rnd.random(len(fr))) / np.sqrt(np.maximum(fr, 20)), n); s += c[3] * x / np.sqrt((x ** 2).mean()) * .35 * vai(c[4], c[5], rnd.random() * 6)
        elif c[0] == "t":
            assert abs(c[1] * r["dur"] % 1) < 1e-9, (nombre, c[1]); ph = 2 * np.pi * c[1] * q
            s += c[2] * vai(c[3], c[4]) * (np.sin(ph) if c[5] == "seno" else sum(np.sin(ph * h) / h for h in range(1, 8, 1 if c[5] == "sierra" else 2)) * .7)
        else:
            for t in c[1]:
                for d in c[2]: a, x = capa(d, rnd); np.add.at(s, (int(t * F) + a + np.arange(len(x))) % n, x * c[3])
    m = int(r["eco"][0] * F); ir = paso_bajo(rnd.standard_normal(m), r["eco"][2], r["eco"][2] * .4) * np.exp(-5 * np.arange(m) / m); ir /= np.sqrt((ir ** 2).sum()); vuelta = np.zeros(n); np.add.at(vuelta, np.arange(m) % n, ir)
    s += r["eco"][1] * np.fft.irfft(np.fft.rfft(s) * np.fft.rfft(vuelta), n); s = np.tanh(s * 1.2); return (s * (.8 / np.abs(s).max()) * 32767).astype("<i2")  # el eco tambien da la vuelta: no hay corte
def leer(real): # cualquier formato, en mono
    w = subprocess.run(["ffmpeg", "-v", "error", "-i", real, "-ac", "1", "-ar", str(F), "-f", "s16le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(w, "<i2") / 32768
def variante(x, semilla):
    """El mismo sonido, no calcado: otro color (unos dB por banda), hasta un 6 % de tono y otra caida. Conserva la fuerza media."""
    rnd = np.random.default_rng(semilla); k = 1 + rnd.choice([-1, 1]) * rnd.uniform(.025, .06); y = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x); n = len(y)
    fr = np.fft.rfftfreq(n, 1 / F); g = np.interp(np.log2(np.maximum(fr, 40)), np.log2([60, 180, 500, 1300, 3200, 8000]), rnd.uniform(-5, 5, 6)); y = np.fft.irfft(np.fft.rfft(y) * 10 ** (g / 20), n)
    y *= np.exp(-rnd.uniform(0, 1.2) * np.arange(n) / n); y *= np.sqrt((x ** 2).mean() / ((y ** 2).mean() + 1e-12)); y *= min(1, .95 / np.abs(y).max()); m = min(n, int(.008 * F)); y[-m:] *= np.linspace(1, 0, m); return (y * 32767).astype("<i2")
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
    elif k == "s":
        lo, hi = c[4:]; x = rnd.standard_normal(n); x = paso_bajo(x, hi, hi); x -= paso_bajo(x, lo, lo); x /= 3 * x.std() + 1e-9; env = np.sin(np.pi * (q / dur) ** .6) ** 1.5
    elif k == "b":
        lo, hi, m = c[4:]; x = np.zeros(n); env = 1
        for a in np.sort(rnd.random(m)) * .7 * dur:
            f = np.exp(rnd.uniform(np.log(lo), np.log(hi))); i = int(a * F); d = np.clip(24 / f, .007, .08); u = np.arange(min(n - i, int(d * F))) / F  # como en el agua: la grande es grave y dura, la pequena un chasquido agudo
            x[i:i + len(u)] += rnd.uniform(.25, 1) * (1 - .7 * a / dur) * np.sqrt(lo / f) * np.sin(2 * np.pi * f * (u + .3 * u * u / d)) * np.exp(-4.5 * u / d) * np.minimum(1, u / min(.003, .1 * d))
    else: x = sum(np.sin(2 * np.pi * f * (1 + .003 * i) * q) * np.exp(-i * 9 * q) / (i + 1) for i, f in enumerate(c[4]))
    return int(t * F), x * env * vol
def sonido(nombre, r, version=1):
    rnd = np.random.default_rng(sum(map(ord, nombre)) + 7919 * (version - 1)); cs = [capa(c, rnd) for c in r["capas"]]; eco = r.get("eco"); n = max(a + len(x) for a, x in cs) + (int(eco[0] * F) if eco else 0); s = np.zeros(n)
    for a, x in cs: s[a:a + len(x)] += x
    if eco:
        m = int(eco[0] * F); ir = paso_bajo(rnd.standard_normal(m), eco[2], eco[2] * .4) * np.exp(-5 * np.arange(m) / m); ir /= np.sqrt((ir ** 2).sum()) + 1e-9; N = n + m
        s += eco[1] * np.fft.irfft(np.fft.rfft(s, N) * np.fft.rfft(ir, N), N)[:n]
    k = r.get("fuerza", 1.2); s = np.tanh(s * k); s *= .92 / np.abs(s).max(); f = int(.01 * F); s[-f:] *= np.linspace(1, 0, f)
    return (s * 32767).astype("<i2")
def archivo(n): return re.sub(r"(?<=[a-z])(?=[A-Z])", "_", n).lower() + ".wav"
def pon(p, ruta, a, datos):  # escribe assets/sonidos/<a> (datos = funcion que lo hace; None = ya esta) y su recurso
    rs = p["resources"]["resources"]
    if datos:
        with wave.open(os.path.join(os.path.dirname(os.path.abspath(ruta)), "assets", "sonidos", a), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes(datos().tobytes())
    if not any(x["name"] == a for x in rs): rs.append({"file": "assets/sonidos/" + a, "kind": "audio", "metadata": "", "name": a, "preloadAsMusic": False, "preloadAsSound": False, "preloadInCache": False, "userAdded": True})
def todo(p, ruta, rehacer=()):
    S = child(gvar(p, "DatosGame"), "Sonidos")
    for n, r in {**RECETAS, **BUCLES}.items():
        a = archivo(n); hay = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(ruta)), "assets", "sonidos", a)); b = n in BUCLES
        pon(p, ruta, a, None if hay and n not in rehacer else (lambda: bucle(n, r)) if b else (lambda: sonido(n, r)))
        tono = (1, 1) if b else r.get("tono", (.97, 1.03)); d = {"Bucle": int(b), "Grupo": "Ambiente" if b else r.get("grupo", "Juego"), "Recurso": a, "TonoMax": tono[1], "TonoMin": tono[0], "Unico": 0, "Volumen": r["vol"], **r.get("mas", {})}
        if child(S, n) is None or n in rehacer:
            for i in range(2, r.get("versiones", 1) + 1): b = a.replace(".wav", "_v%d.wav" % i); pon(p, ruta, b, lambda: sonido(n, r, i)); d.setdefault("Variantes", []).append(b)
            setchild(S, n, d)
def variantes(p, ruta, cuantas, nombres):
    S = child(gvar(p, "DatosGame"), "Sonidos"); files = {x["name"]: x["file"] for x in p["resources"]["resources"]}; raiz = os.path.dirname(os.path.abspath(ruta))
    for n in nombres:
        v = child(S, n); rec = to_py(v)["Recurso"]; x = leer(os.path.join(raiz, files[rec])); base = re.sub(r"\W+", "_", os.path.splitext(rec)[0]).strip("_").lower(); L = []
        for i in range(2, cuantas + 2): a = "%s_v%d.wav" % (base, i); pon(p, ruta, a, lambda: variante(x, sum(map(ord, rec)) * 31 + i)); L.append(a)
        setchild(v, "Variantes", L)
if __name__ == "__main__":
    a = sys.argv[1:]; ruta = a[0]; p = cargar(ruta)
    if "--variantes" in a: i = a.index("--variantes"); variantes(p, ruta, int(a[i + 1]), a[i + 2:])
    else: todo(p, ruta, (a[a.index("--rehacer") + 1:] or [*RECETAS, *BUCLES]) if "--rehacer" in a else ())
    guardar_validado(p, ruta); print(len(child(gvar(p, "DatosGame"), "Sonidos")["children"]), "sonidos")
