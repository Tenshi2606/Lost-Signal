# Reparto de mapas por reglas (fase 164, ADR-098)

El **plano** (muros, puertas, zonas, rutas) lo dibujas tú o el generador, y no cambia. En cada expedición, `lsReparto` decide dentro de él dónde van las salidas, los puntos de interés, las cajas sueltas y los guardias. No sabe si el mapa es un pasillo, un bosque o una ciudad: solo mira por dónde se puede andar. Nada de esto se ha probado en GDevelop.

## 1. Dónde está cada cosa
| Parte | Sitio |
|---|---|
| Configuración del mapa | `DatosGame.Mapas.<Id>.Reparto` |
| Plantillas de salas y sectores | `VersionesSala` (salas que cambian, `Docs/29` §2) y `PuntosInteres.<Id>.Plano` |
| Reglas de generación | `lsReparto.elige`: una sola función para todo |
| Puntos de interés | `DatosGame.PuntosInteres` + `Reparto.Interes` → `lsReparto.interes` |
| Enemigos y encuentros | `Encuentros` + `Reparto.Enemigos` → `lsReparto.enemigos` |
| Salidas | `Reparto.Salidas` → `lsReparto.salidas` |
| Conexiones y navegación | `lsReparto.terreno`: qué casillas están libres y a cuántos pasos de una entrada |
| Validación | `lsReparto.validar` (en el juego, avisa en la consola) y `val/reparto.js` (muchas semillas) |
| El plano y su estilo | `Herramientas/backrooms.py` (`ESTILO`) |

## 2. Reglas de un mapa (`Reparto`)
El apartado que falta no se toca. Un mapa sin `Reparto` se queda como está en el editor.
- `Sectores [columnas, filas]`: todo se reparte primero en los sectores con menos cosas.
- `Salidas {Separacion, Entrada, Rutas, Tile, Interruptor {Min, Max}}`: píxeles entre salidas y hasta cualquier entrada o portal. `Rutas 2` = tiene que haber dos caminos distintos. El interruptor queda entre Min y Max de su salida. `Libres {Entrada, Separacion}` (fase 232) = lo lejos que quedan las que no piden nada de donde entras esa vez y de las que sí piden algo.
- `Pasos {Entrada, Salida, Separacion}` (fase 256, ADR-143): los `Portal` se colocan lo primero, así de lejos de donde entras, de las salidas y entre ellos. Con `Fija` = 1 en la instancia no se mueve.
- `Interes {Presupuesto, Separacion, Entrada, Lista [{Id, Peso}]}`: se eligen puntos hasta gastar el presupuesto; cada uno cuesta su `Importancia` y los importantes salen más lejos de las entradas.
- `Terminales {Cantidad, Separacion, Entrada}` (fase 181): como mucho uno por sector. Lo que dan y cuánto dura: `Config.Mapa.Terminal`.
- `Cajas {Separacion}`: las sueltas van a rincones.
- `Enemigos {Separacion, Entrada, Relleno, Encuentros [{Encuentro, Peso, Lejos}]}`: reparte los guardias, y cada sector vacío recibe un grupo con probabilidad `Relleno`. `Lejos` 0-1 = desde qué parte del camino puede salir ese grupo: lo duro, lejos.

En un mapa sin fin las distancias dan la vuelta al borde. Antes no se tenía en cuenta: Escalera y Montacargas estaban a 362 px, y Muelle y Conducto a 256.

Si algo no cabe, afloja la separación al 80, 60 y 40 %. Si ni así, se queda donde estaba en el editor.

**Un sitio, una cosa (fase 269, ADR-153).** Todo lo que se reparte marca su hueco en una ocupación común, en este orden: lo fijo, salidas y pasos, lugares, cajas y, al final, enemigos. Vale para todos los mapas; `reparto.js` falla si algo se pisa.

## 3. Lo puesto a mano manda
- `Fija = 1` en una salida, un interruptor o una caja: no se mueve (hoy, Ascensor viejo y Muelle).
- No se mueven los guardias con `Ruta` o con `Colocacion.Id`, ni nada que esté dentro de una zona de botín.
- Las zonas de botín cuentan como puntos de interés de su sector, y las emboscadas como enemigos del suyo.
- Las puertas con llave cuentan como cerradas: ninguna salida ni caja suelta queda detrás de una.

## 4. Puntos de interés
`DatosGame.PuntosInteres.<Id>` {Categoria, Importancia 1-3, Plano, Cajas, Suelto, Encuentro}. El `Plano` es de 5 x 5 como mucho, con las letras de `Config.Salas.Leyenda` y además `1`-`9` = caja, `E` = encuentro, `S` = un mueble de `Mueble` con la tabla `Suelto` (fase 224); una letra de `Muebles {letra: tipo}` = ese mueble con su propio botín (fase 233). Necesita un claro de 7 x 7 y sale centrado en él, girado o en espejo al azar (fase 205): no cuentes con qué lado mira a dónde.

| Id | Categoría | Importancia | Qué hay |
|---|---|---|---|
| `Botiquin` | Supervivencia | 1 | caja de enfermería |
| `Banco` | Material | 1 | caja de taller |
| `Alijo` | Botín | 2 | caja reforzada entre estanterías |
| `Municion` | Combate | 2 | munición y armas con un guardia |
| `Nido` | Enemigos | 2 | una caja rica con tres Skorn |
| `Puesto` | Enemigos | 3 | armas y caja reforzada con dos robots |
| `Fuga` | Peligro | 2 | aire tóxico; premio y material de taller |
| `Subestacion` | Peligro | 3 | descargas a ratos; premio y armas |
| `Comedor`, `Campamento` | Supervivencia | 1 | comida y curas; nevera y expendedora, o petates y troncos |
| `Despacho`, `Vertedero` | Material | 1 | papeles, o chatarra y barriles |
| `Tienda` | Material | 2 | congelador, caja registradora y carrito |

`Fuga` y `Subestacion` no salen hoy en ningún nivel (ADR-129).


**Peligro (fase 221, ADR-121):** con `Peligro` = un Id de `DatosGame.Peligros`, el punto queda dentro de una zona que hace daño (su plano y una casilla más). Su primera caja es el premio: tiene que valer más que una caja reforzada, y `Interes_<Id>` va en `Ajustes.Excepciones` de cada mapa que lo use. Zona suelta, sin punto de interés: una `ZonaTrigger` con la variable `Peligro`. Campos: cabecera de `lsPeligro`.

Aprovechan las cajas sueltas del mapa antes de crear otras: más puntos no son más cajas.

## 5. Semillas
- `ConfigGame.Debug.Semilla` = un número repite esa expedición; 0 = al azar. `ConfigGame.Debug.Mapa = 1` escribe en la consola la semilla y lo que ha salido. `val/datos.py` avisa si se queda puesta.
- **La semilla fija:** entrada, salas que cambian, salidas, puntos de interés, cajas, guardias y grupos, jefes y eventos.
- **No fija:** el contenido de las cajas, el botín suelto, el arma y el equipo de cada robot ni las patrullas.
- Quien necesite un azar que se repita usa `lsDatos.azar("texto")`.

## 6. Cada mapa, su carácter
| | Nivel 0 | Nivel 1 |
|---|---|---|
| Sectores | 4 x 3 | 5 x 3 |
| Puntos de interés | presupuesto 5; curación, material y alijos | presupuesto 7; puestos de robots y munición |
| Grupos de relleno | Skorn sobre todo (40 %) | robots sobre todo (45 %) |

Medido con `val/reparto.js` (modelo, no motor):

| 100 semillas (mínimo / mediana / máximo) | Nivel 0 | Nivel 1 |
|---|---|---|
| Salidas más juntas | 901 / 977 / 1136 px | 951 / 1042 / 1278 px |
| Enemigos al empezar, sin contar emboscadas ni patrullas | 7 / 11 / 17 (antes 7) | 11 / 15 / 21 (antes 8) |
| Sectores sin nadie | 0 / 2 / 4 de 12 (antes 7) | 0 / 2 / 5 de 15 |
| Enemigo más cercano al entrar | 449 / 577 / 862 px | 486 / 577 / 961 px |
| Calcularlo (en Node) | 65 ms | 91 ms |

La distancia de 317 y 385 px a una entrada que da la herramienta es de las dos salidas fijas. Hay más enemigos que antes: si es demasiado, baja `Relleno`.

## 7. Plantillas y generador (fase 210, ADR-113)
Para mapas con zonas distintas y varios planos: `Docs/39`. Sus plantillas (Bunker, Paramo, Base) están en el mismo archivo.

Un nivel nuevo es una plantilla y lo que cambie. Archivo de tres líneas en `Herramientas/niveles/`:

```python
from plantillas import nivel
globals().update(nivel("Piscinas", ID="Bano", NOMBRE="Los baños", SEMILLA=8, DESDE_SANTUARIO=1))
```
y `python3 Herramientas/nuevo_mapa.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Herramientas/niveles/bano.py`, con GDevelop cerrado. Crea escena, tema, ficha y plano del mapa. Otra `SEMILLA`, otro plano; `CELDAS`, el tamaño: salidas y casas se recolocan solas.

| Plantilla | Qué da | Datos que la hacen |
|---|---|---|
| Pasillos | corredores rectos con cuartos a los lados | `PASILLOS` |
| Oficinas | cuartos pequeños, mesas, vestíbulo en alto | `SALAS_CAMBIAN`, `TARIMAS` |
| Piscinas | salas alicatadas con agua | `PISCINAS`, `PALETA.Agua` |
| Comercio | galería, tiendas con estanterías llenas, planta alta | `GONDOLAS`, `TARIMAS`, `SUELTO` |
| Alcantarillas | túneles con canal | `ESTILO.Canal` |
| Bosque | árboles que se cruzan, rocas, sendas | `ESTILO.Atraviesa`, `SENDA` |
| Campo | llanura de día, casas unidas por caminos | `CASAS`, `SENDA`, `PALETA.Dia` |
| Carretera | carretera sin fin con casas a los lados | `AVENIDAS`, `CALZADA` |
| Ciudad | manzanas, dos avenidas y edificios de hasta tres plantas (fase 266) | `EDIFICIOS`, `TABIQUES`, `AVENIDAS`, `CALZADA`, `Reparto.PorZona` |

Cada dato se explica en la cabecera de `backrooms.py`; los colores y la luz, en `nuevo_tema.py`. Los niveles hechos a mano se siguen haciendo en GDevelop: todo lo de este apartado son tiles y datos normales. Un tile 15 en `Decoraciones` es un árbol que se cruza; en `Colisiones`, uno que no.

**Lo que no hace:** ríos, alturas de verdad (la tarima es un dibujo con pretil: nadie dispara desde arriba) ni varias zonas distintas en un mismo mapa. El plano se decide al crear el nivel; cada expedición solo reparte lo de dentro. Todo va sobre celdas de 8 tiles.

En la ciudad las calles son de 5 tiles, así que los puntos de interés (7 x 7) solo caben en las plazas o en una avenida (`AVENIDAS`, fase 187: dos filas de celdas sin muro entre ellas, 13 tiles). `LLAVES` cierra una zona de botín con una sola puerta y llave, y nada queda detrás. Ejemplo: `niveles/centro.py`.

## 8. Comprobar
`node Herramientas/val/reparto.js Lost_Signal_Extraction.json [semillas] [mapa] [primera semilla]`. Falla si algo queda en un muro o sin acceso, si las salidas se juntan, si la misma semilla da otro mapa, si algo cambia al volver por un portal o si un mapa sin `Reparto` se mueve.
