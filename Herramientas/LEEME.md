# Herramientas (Python 3, sin dependencias)

Trabajan sobre el JSON con GDevelop CERRADO (o recarga el proyecto despues). Escriben en otro archivo: revisa y luego reemplaza.

| Quiero | Comando (desde esta carpeta) |
|---|---|
| Enemigo nuevo (variante) | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre Skorn '{"Basico":{"Vida":40,"Color":"255;200;0","Escala":1.1}}'` |
| Mapa nuevo | copia `mina.py`, cambia ID/ESCENA/NOMBRE y los datos, luego `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json mi_mapa.py`. Un mapa que ya existe NO se rehace (ADR-021): se edita en GDevelop. `--rehacer` lo fuerza y pierde los retoques a mano |
| Vista previa de un mapa | `python mina.py ../Tilemap.png ../Tilemaps.png vista.png` (necesita Pillow) |
| Comprobar mapas | `python val/mapa.py salida.json` |
| Comprobar enemigos | `python val/enemigos.py salida.json` |

Un mapa nuevo necesita un portal para llegar: ponlo en `ENLACES` del generador (crea el Portal en la otra escena).
