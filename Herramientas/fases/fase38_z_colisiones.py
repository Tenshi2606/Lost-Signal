"""Fase 38: Colisiones con z-order propio (2) en Mapa_Gasolinera y Mapa_Mina.
Hallazgo del usuario (14-dic): el parpadeo desaparece con z mayor que el jugador o sin luz, y solo pasa en la capa Colisiones.
En esos mapas Colisiones (z 4) compartia z con Polvo_Caminar (z 4): con empate el orden de dibujo no esta definido y, con la capa de luces, alterna.
2 es libre en esos mapas y sigue por debajo del jugador (5) y de los enemigos (6). Hipotesis: no verificable fuera del motor.
Uso: python3 fase38_z_colisiones.py Lost_Signal_Extraction.json"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gd import *
ruta = sys.argv[1]; p = cargar(ruta)
for n in ("Mapa_Gasolinera", "Mapa_Mina"):
    l = escena(p, n); usados = {i["zOrder"] for i in l["instances"] if i["name"] != "Colisiones"}
    assert 2 not in usados, (n, usados)
    c = [i for i in l["instances"] if i["name"] == "Colisiones"]; assert len(c) == 1 and c[0]["zOrder"] == 4
    c[0]["zOrder"] = 2
guardar(p, ruta); print("fase 38 aplicada")
