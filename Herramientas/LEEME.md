# Herramientas (Python 3, sin dependencias)

Trabajan sobre el JSON con GDevelop CERRADO (o recarga el proyecto despues). Escriben en otro archivo: revisa y luego reemplaza.

| Quiero | Comando (desde esta carpeta) |
|---|---|
| Enemigo nuevo (variante) | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre Skorn '{"Stats":{"Vida":40},"Config":{"Color":"255;200;0","Escala":1.1}}'` |
| Mapa nuevo | copia `niveles/nivel0.py` y cambia los datos, luego `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json mi_mapa.py`. Un mapa que ya existe NO se rehace (ADR-021): se edita en GDevelop. `--rehacer` lo fuerza y pierde los retoques a mano |
| Nivel backrooms nuevo, sin fin (`Docs/26` y `29`) | copia `niveles/nivel0.py`, cambia sus datos y `python nuevo_mapa.py ../Lost_Signal_Extraction.json salida.json niveles/mi_nivel.py` |
| Mapa desde una plantilla (`Docs/37` §7) | copia `niveles/comercio.py`, cambia plantilla, ID, NOMBRE y SEMILLA, y lo mismo. Las plantillas están en `niveles/plantillas.py` |
| Añadir o cambiar contenido sin instalar nada | doble clic en `editor.html` (Chrome o Edge) y abre el proyecto |
| Pasar todas las pruebas, o unas cuantas | `python3 val/todo.py` o `python3 val/todo.py datos sim` |
| Ver, medir y comparar planos (`Docs/39` §6) | `python3 planos.py Bunker --fotos=carpeta` (un mapa, una ficha o una plantilla; `--semillas=60` las compara) |
| Comprobar el generador | `python3 -I val/planos.py ../Lost_Signal_Extraction.json [semillas]` |
| Saber qué copiar para usar un sistema en otro juego | `python3 piezas.py` (todas) o `python3 piezas.py lsSonido` (ficha) |
| Comprobar que guardar y cargar no pierde nada | `node val/guardado.js salida.json [semillas]` |
| Medir el botín de cada nivel por todas sus fuentes | `node val/botin.js salida.json [expediciones] [mapa]` |
| Comprobar que lo explorado es lo pisado y se guarda | `node val/carto.js salida.json [semillas] [mapa]` |
| Comprobar jugar con un amigo (varias pantallas, red falsa) | `node val/red.js salida.json` |
| Comprobar el reparto con muchas semillas | `node val/reparto.js salida.json [semillas] [mapa] [primera]` |
| Comprobar que las herramientas de crear funcionan y no pisan nada | `python3 -I val/herramientas.py ../Lost_Signal_Extraction.json` (necesita Pillow; trabaja en una carpeta temporal) |
| Tema nuevo (tiles y luz) | `python nuevo_tema.py ../Lost_Signal_Extraction.json ../salida.json Nombre '{"Suelo":[120,60,50],"Muro":[160,80,70],"Zona1":[60,60,90],"Zona2":[90,90,60]}'` (necesita Pillow; las imagenes van a `assets/mundo/` junto a la salida) |
| Tipo de puerta nuevo (`Docs/27`) | `python nueva_puerta.py ../Lost_Signal_Extraction.json ../salida.json Cristal '{"Nombre":"Puerta de cristal","Vida":20}' '[120,190,200]'` (necesita Pillow; las imágenes van a `assets/mundo/puertas/` junto a la salida) |
| Robot enemigo nuevo | `python nuevo_enemigo.py ../Lost_Signal_Extraction.json salida.json Nombre RobotGuardia '{"Equipo":{"Arma1":"Arma_Rifle"},"IA":{"Tactica":{"Agresividad":0.8}}}'` |
| Comprobar mapas | `python val/mapa.py salida.json` |
| Comprobar enemigos (y por qué pasillos cabe cada uno) | `python val/enemigos.py salida.json` |
| Laboratorio sin motor: 15 salas de navegación (`val/laboratorio.py`) un combate con cada robot, las puertas, la alarma y las patrullas en los mapas de verdad (`--semilla=N` cambia el azar) | `node val/navegacion.js salida.json` |

Los guiones `fases/` ya aplicados se borraron en la fase 124: están en el historial de git.

Un mapa nuevo sale en la pestaña Sectores del selector (`CATEGORIA` para otra) y necesita cómo llegar: `DESDE_SANTUARIO=1` o un portal. El portal, ponlo en `ENLACES` del generador (crea el Portal en la otra escena).

## Objetos y armas (B4)
- `python3 Herramientas/iconos.py Lost_Signal_Extraction.json`: icono provisional para cada objeto que no tenga (necesita Pillow; escribe en el mismo archivo).
- `python3 Herramientas/nuevo_item.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json CintaDoble Cinta '{"Repara": 40, "Valor": 30}' --loot Contenedor_Basico=10`
- `python3 Herramientas/nuevo_arma.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Revolver Pistola '{"Arma": {"Dano": 35}, "Item": {"Valor": 90}}' --loot Contenedor_Armas=8`
- Copian un objeto/arma existente y cambian solo lo que pasas. No sobrescriben Ids existentes, rechazan claves que la base no tiene (erratas) y solo guardan si `val/datos.py` pasa. Cierra GDevelop antes.

## Probar con el motor real
- `node Herramientas/val/motor.js Lost_Signal_Extraction.json`: exporta el juego con el motor de GDevelop y lo juega al azar sin ventana; falla con cualquier error. Se prepara una vez (`npm i`, fuera del repositorio): cabecera del archivo.

## Arte y sonido provisionales
- `python3 Herramientas/arte_mundo.py Lost_Signal_Extraction.json`: salidas, generadores y máquinas de los módulos (necesita Pillow).
- `python3 Herramientas/arte_santuario.py Lost_Signal_Extraction.json`: tiles, adornos y vendedores del Santuario (necesita Pillow).
- `python3 Herramientas/sonidos.py Lost_Signal_Extraction.json`: disparos, impactos, acciones, salidas y resultados (necesita numpy). El definitivo se guarda encima con el mismo nombre en `assets/sonidos/`.
- `python3 Herramientas/arte_armas.py Lost_Signal_Extraction.json`: dibujo e icono provisionales de las armas y sus proyectiles (necesita Pillow). Cada arma es una lista de rectángulos en `ARMAS`.

- `python3 Herramientas/arte_lanzables.py Lost_Signal_Extraction.json`: granadas en el aire (necesita Pillow). La textura de la niebla sale de `arte_mundo.py` y la lluvia, de `sonidos.py`.
