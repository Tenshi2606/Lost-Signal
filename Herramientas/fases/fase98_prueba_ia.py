"""Fase 98: escena de prueba de la IA (Prueba_IA, generador Herramientas/prueba_ia.py) y torreta SkornTorreta (variante fija del tirador).
DatosGame.Mapas.PruebaIA no esta en Config.Expediciones.Salidas ni tiene portales: el jugador no llega a ella.
Uso: python3 -I Herramientas/fases/fase98_prueba_ia.py Lost_Signal_Extraction.json   (cerrar GDevelop antes)"""
import sys, os, json, subprocess
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, H)
from gd import *
ruta = sys.argv[1]
def corre(guion, *a): subprocess.run([sys.executable, "-I", os.path.join(H, guion), *a], check=True)
corre("nuevo_enemigo.py", ruta, ruta, "SkornTorreta", "SkornTirador", json.dumps({
    "Basico": {"Nombre": "Skorn torreta", "Color": "255;120;255", "TipoMovimiento": "fijo", "VelocidadBase": 0, "RangoMinimo": 0, "RangoAtaque": 280, "Vida": 30},
    "Deteccion": {"Vision": 300, "Angulo": 120, "Busqueda": 0}, "Patrulla": {"Radio": 0}, "Disparo": {"Alcance": 340}}))
corre("nuevo_mapa.py", ruta, ruta, os.path.join(H, "prueba_ia.py"), "Mapa_Gasolinera")
p = cargar(ruta); DG = gvar(p, "DatosGame")
setchild(child(child(child(DG, "Textos"), "Expediciones"), "Mapas"), "PruebaIA", {"Nombre": "Prueba de IA", "Descripcion": "Escena de desarrollo: no aparece en el juego."})
guardar(p, ruta)
corre("indice_mapas.py", ruta)
print("fase 98: Prueba_IA")
