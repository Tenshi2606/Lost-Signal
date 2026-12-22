# Herramientas (Python 3, sin dependencias)

Trabajan sobre el JSON con GDevelop CERRADO (o recarga el proyecto despues). Escriben en otro archivo: revisa y luego reemplaza.

| Quiero | Comando (desde esta carpeta) |
|---|---|
| Enemigo nuevo (variante) | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre Skorn '{"Basico":{"Vida":40,"Color":"255;200;0","Escala":1.1}}'` |
| Mapa nuevo | copia `mina.py`, cambia ID/ESCENA/NOMBRE y los datos, luego `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json mi_mapa.py`. Un mapa que ya existe NO se rehace (ADR-021): se edita en GDevelop. `--rehacer` lo fuerza y pierde los retoques a mano |
| Vista previa de un mapa | `python mina.py ../Tilemap.png ../Tilemaps.png vista.png` (necesita Pillow) |
| Rehacer la escena de prueba de la IA | `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json prueba_ia.py --rehacer` |
| Sala de combate nueva en `Prueba_IA` | un bloque en `ARENAS` de `prueba_ia.py` y rehacer la escena con `fases/fase104_prueba_ia.py` |
| Robot enemigo nuevo | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre RobotGuardia '{"Equipo":{"Arma1":"Arma_Rifle"}}'` |
| Comprobar mapas | `python val/mapa.py salida.json` |
| Comprobar enemigos (y por qué pasillos cabe cada uno) | `python val/enemigos.py salida.json` |
| Laboratorio de navegación sin motor (15 salas de `Prueba_IA`) | `node val/navegacion.js salida.json` |

Un mapa nuevo necesita un portal para llegar: ponlo en `ENLACES` del generador (crea el Portal en la otra escena).

## Objetos y armas (B4)
- `python3 Herramientas/nuevo_item.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json CintaDoble Cinta '{"Repara": 40, "Valor": 30}' --loot Contenedor_Basico=10`
- `python3 Herramientas/nuevo_arma.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Revolver Pistola '{"Arma": {"Dano": 35}, "Item": {"Valor": 90}}' --loot Contenedor_Armas=8`
- Copian un objeto/arma existente y cambian solo lo que pasas. No sobrescriben Ids existentes, rechazan claves que la base no tiene (erratas) y solo guardan si `val/datos.py` pasa. Cierra GDevelop antes.
