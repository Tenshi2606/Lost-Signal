# Herramientas (Python 3, sin dependencias)

Trabajan sobre el JSON con GDevelop CERRADO (o recarga el proyecto despues). Escriben en otro archivo: revisa y luego reemplaza.

| Quiero | Comando (desde esta carpeta) |
|---|---|
| Enemigo nuevo (variante) | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre Skorn '{"Stats":{"Vida":40},"Config":{"Color":"255;200;0","Escala":1.1}}'` |
| Mapa nuevo | copia `mina.py`, cambia ID/ESCENA/NOMBRE y los datos, luego `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json mi_mapa.py`. Un mapa que ya existe NO se rehace (ADR-021): se edita en GDevelop. `--rehacer` lo fuerza y pierde los retoques a mano |
| Nivel backrooms nuevo (`Docs/26`) | copia `niveles/nivel0.py`, cambia sus datos y `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json niveles/mi_nivel.py Mapa_Gasolinera` |
| Tema nuevo (tiles y muros 3D) | `python nuevo_tema.py ../Lost_Signal_Extraction.json ../salida.json Nombre '{"Suelo":[120,60,50],"Muro":[160,80,70],"Zona1":[60,60,90],"Zona2":[90,90,60]}'` (necesita Pillow; las imagenes van a `assets/mundo/` junto a la salida) |
| Vista previa de un mapa | `python mina.py ../assets/mundo/Tilemap.png ../assets/mundo/Tilemaps.png vista.png` (necesita Pillow) |
| Robot enemigo nuevo | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre RobotGuardia '{"Equipo":{"Arma1":"Arma_Rifle"},"IA":{"Tactica":{"Agresividad":0.8}}}'` |
| Comprobar mapas | `python val/mapa.py salida.json` |
| Comprobar enemigos (y por qué pasillos cabe cada uno) | `python val/enemigos.py salida.json` |
| Laboratorio sin motor: 15 salas de navegación (`val/laboratorio.py`) y un combate con cada robot | `node val/navegacion.js salida.json` |

Los guiones `fases/` ya aplicados se borraron en la fase 124: están en el historial de git. `plantilla_en.json` es la plantilla para traducir.

Un mapa nuevo necesita un portal para llegar: ponlo en `ENLACES` del generador (crea el Portal en la otra escena).

## Objetos y armas (B4)
- `python3 Herramientas/nuevo_item.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json CintaDoble Cinta '{"Repara": 40, "Valor": 30}' --loot Contenedor_Basico=10`
- `python3 Herramientas/nuevo_arma.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Revolver Pistola '{"Arma": {"Dano": 35}, "Item": {"Valor": 90}}' --loot Contenedor_Armas=8`
- Copian un objeto/arma existente y cambian solo lo que pasas. No sobrescriben Ids existentes, rechazan claves que la base no tiene (erratas) y solo guardan si `val/datos.py` pasa. Cierra GDevelop antes.
