# 26 — Niveles por tiles en 2D: luz, orden Z, zonas de botín y HUD (fases 126-129, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-060 a 062); pruebas en `12`. **Nada probado en GDevelop**: solo simulación y dibujos simulados. Los muros 3D de la fase 126 se quitaron en la 129 a petición del usuario.

## 1. Los tiles
Un tema (el aspecto de un nivel) = **una imagen de 8 × 8 tiles de 32 px**, siempre en el mismo orden (0-31 fijos, 32-63 animados). Cambiar de tema es cambiar la imagen.

| Capa | Tiles | Cuáles |
|---|---|---|
| Suelos (Z 0) | 0-7 | 0-3 normal, 4-5 zona de botín 1, 6-7 zona de botín 2 |
| Decoraciones (Z 1) | 16-31 | 16-17 lámpara, 18 luz de emergencia, 19 luz de salida, 20-27 detalles, 28 sombra al pie del muro, 29-31 libres |
| Colisiones (Z 3) | 8-15 | 8 muro visto desde arriba, 9 cara del muro, 10-11 cara con detalle, 12 columna, 13 murete, 14 bloque, 15 árbol (maceta y tronco). Lo alto de 12 y 15 lo pone `lsVision` (`Docs/30` §1) |
| Animados | 32-63 | tiras de 8 fotogramas, un tile por fotograma: 32 agua quieta, 40 agua a la derecha, 48 agua hacia abajo (en Suelos), 56 hierba o gotera (en Decoraciones). En el mapa se pone siempre el primero de la tira |

La altura se lee porque el tile de más abajo de cada muro es su **cara** (9-11) y lleva sombra debajo (28). No hay transparencias ni nada que cambie en marcha. La imagen (`assets/mundo/Nivel_<Tema>_Tiles.png`) es **provisional**: se pinta encima con el mismo tamaño.

## 2. Por qué parpadeaban los tiles, y el arreglo
**Comprobado en el código de GDevelop 5.7.290 y reproducido con su versión de Pixi (7.4.2)**
- El dibujante de tilemaps de Pixi no elige cómo mezclar colores: hereda el modo de lo último que se dibujó. Las luces **suman** color; el tilemap que tocaba dibujar después salía sumado también: blanquecino, y a ratos sí y a ratos no según el orden. Por eso solo pasaba con luces y solo en los tilemaps.
- `lsNivel` lo corrige al arrancar con una línea (`plugins.tilemap.start`). El objeto 3D escondido que se usaba como truco ya no hace falta.
- Es una función interna del motor: si al actualizar GDevelop el suelo vuelve a verse blanquecino, mirar ahí. Interruptor: `Temas.<T>.Ambiente` = "" quita las luces.
- Un tween de opacidad en un tilemap lo reconstruye entero en cada fotograma: no usarlos (ya no queda ninguno).

## 3. Luz (`lsNivel`, evento externo `Sis_Nivel`)
Al empezar la escena lee `Colisiones` y pone tiras finas invisibles (`SombraMuro`) por el borde de los muros: la luz **no los atraviesa**, pero ilumina su cara. Son unas 300 por nivel y no se mueven: el motor solo recalcula las luces que cambian (la del jugador, o las que toca una puerta).

| Quiero | Dónde |
|---|---|
| Luz general | `DatosGame.Temas.<Tema>.Ambiente` ("r;g;b"; "" = sin luces) |
| Luz de una lámpara del nivel | `Temas.<Tema>.Luces [{Tile, Radio, Color}]`: una por cada tile de lámpara |
| Luz suelta | objeto `LuzNivel` en la capa `Lighting`, con sus variables `Radio` y `Color` (así está hecho el Santuario) |
| Luz del jugador | `Temas.<Tema>.LuzJugador {Radio, Color}` (Radio 0 = no) |
| Cono de visión | `Temas.<Tema>.Cono {Radio, Color}` (Radio 0 = no; `Docs/28` §1) |
| Que un tile de colisión no dé sombra | `Temas.<Tema>.SinSombra [tiles]` (muretes, plantas) |
| Qué tema usa una escena | el que se llame como la escena (`Temas.Santuario`) o `Mapas.<Id>.Tema` |

`Ambiente` + lámpara no debería pasar de 255 por canal: si se pasa, el color se quema.

**Capas** de toda escena jugable, de abajo arriba: base (el mundo), `Lighting`, `Avisos` (barras de vida, lupas, números de daño: siguen a la cámara pero no se oscurecen) y las de interfaz.

**Orden Z** en la base (lo comprueba `val/datos.py`): 0 suelo, 1 decoración, 2 salidas, 3 muros, 4 pasos entre mapas, puertas, cajas, cuerpos, objetos e instalaciones, 5 jugador, balas y vendedores, 6 enemigos; el arma, uno más que quien la lleva.

## 4. Niveles backrooms
| Nivel | Tamaño | Qué tiene |
|---|---|---|
| Nivel 0 (oficinas amarillas, peligro 1) | 112 × 72 tiles, sin fin | sale en la tele; 46 puertas, 18 cajas, 5 entradas, 2 salidas |
| Centro (ciudad, peligro 3; región de prueba en gris, fase 187) | 80 × 64 tiles, sin fin | portal desde el Nivel 1; una avenida de 13 tiles, 2 edificios (uno con llave), 1 salida |
| Nivel 1 (almacén de hormigón, peligro 2) | 120 × 80 tiles, sin fin | se sale directo desde el Santuario o se baja desde el 0 (ADR-132); 66 puertas, 18 cajas, robots |

Desde la fase 132 no tienen borde: por donde sales, entras por el otro lado (`Docs/29` §1). El generador ya no pone muro exterior.

Nivel nuevo:
1. Copiar `Herramientas/niveles/nivel0.py` y cambiar los datos: semilla, tamaño, salas grandes, huecos, luz, puertas, zonas, enemigos, portales, salidas. (también rutas y patrullas, `Docs/28` §4). Cada uno se explica al principio de `backrooms.py`.
2. `python3 Herramientas/nuevo_mapa.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Herramientas/niveles/mi_nivel.py` (GDevelop cerrado). Deja hecho el mapa, los textos, el sonido y la ficha.
3. `python3 -I Herramientas/val/mapa.py Lost_Signal_Extraction.json`.
4. Retocarlo a mano en GDevelop y, si se mueve algo, repetir `indice_mapas.py` (rehace también el plano del mapa, y conserva los Ids de lo que no ha cambiado). También se puede dibujar un nivel entero a mano: las sombras salen de los tiles.

El portal del nivel anterior se añade a mano o con `ENLACES`. Tema nuevo: `Herramientas/nuevo_tema.py`.

## 5. Cajas
El objeto `Contenedor` tiene una animación por tipo (`Caja`, `CajaArmas`, `CajaRica`, `Almacen`) con dos fotogramas: cerrada y abierta. Son provisionales (`assets/mundo/cajas/`). Tipo nuevo = entrada en `DatosGame.Contenedores` + animación con su nombre.

## 6. Zonas con botín propio (fase 127)
Una `ZonaTrigger` con la variable `Botin` = Id de `DatosGame.ZonasBotin`. Las cajas que estén dentro usan la tabla de la zona: `ZonasBotin.<Id>.Tablas {<Tipo de caja>: <TablaLoot>}`; un tipo que no esté ahí conserva su tabla. Al entrar sale el nombre (`Textos.Zonas.<Id>`) y el suelo es distinto.

| Zona | Dónde | Qué da |
|---|---|---|
| Cocina | Nivel 0 | latas, cinta, kits, celdas |
| Vestuario | Centro | cinta, munición, chalecos y mochilas pequeñas |
| Oficinas | Nivel 0 | Discos de datos, fragmentos de orbe |
| Taller | Nivel 1 | Chatarra, componentes, baterías, piezas |
| Armería | Nivel 1 | Munición, granadas; sus cajas de armas, armas |

## 7. HUD (fase 128)
- Abajo a la izquierda, un solo bloque: ruido, vida (con el número dentro) y estamina. El número salía media línea más arriba porque el texto estaba centrado sobre su propia Y: `Texto_Vida` tiene que seguir con alineación vertical **arriba** (fase 129).
- Abajo a la derecha, el arma: nombre, balas en grande, reserva y una barra del cargador que se pone roja al 25 %. Sin arma no sale. Con botones táctiles pasa arriba.
- Abajo en el centro, los accesos rápidos (ADR-159). Arriba a la izquierda, las misiones.
- Todo en `DatosGame.Config.HUD`, `HUDVida`, `HUDEnergia`, `Accesos.HUD`, `Misiones` y `Ruido.Medidor`.

## 8. Límites conocidos
- En el editor los niveles se ven a plena luz: la luz sale al previsualizar.
- Los enemigos no proyectan sombra.

## 9. Límites con muchos mapas (revisión de la fase 137, ADR-075)
Prueba: 7 mapas más creados con `nuevo_mapa.py` (9 en total, uno de 240×192). Se crean sin tocar código y pasan los validadores y `sim.js`. Límites, por importancia:
1. **Todos los mapas son igual de difíciles y dan lo mismo.** `Mapas.<Id>.Peligro` es solo un texto: la vida y el daño de los enemigos y el botín de las cajas (`Contenedores.<Tipo>.TablaLoot`) son iguales en todos. Hoy solo se cambia por zona (`ZonasBotin`), con jefes o con otros enemigos. Sin resolver.
2. **Lo común se copia en cada escena** (capas, variables, tilemaps y sus tiles sólidos). Añadir una capa obliga a tocar todas. No se puede evitar en GDevelop, pero `val/datos.py` ya avisa si un mapa se queda atrás, y también si le falta tema, sonido o entrada en `Mapas`.
3. **Tiles por tema.** Los 32 fijos ya están llenos (29 pretil, 30 escalera, 31 camino); sólidos, 8-15 y 29: un mueble sólido nuevo pide ampliar el atlas, y ese rango está escrito en `nuevo_tema.py`, `nuevo_mapa.py`, `datos.py` y `tilesWithHitBox`.
4. **Tamaño de un mapa sin fin.** Se guardan 9 copias de los muros: 112×72 son unos 72.000 tiles; 240×192, unos 415.000. Mejor no pasar de unos 150×150 hasta medirlo en el motor.
   **Mapas grandes (fase 195, ADR-109):** luces y sombras solo existen cerca de la cámara, así que ya no pesan. Lo que queda son los tiles: para un mapa enorme usa `Bucle` = 0 (sin copias) y cierra el borde con muro, o reparte la zona en varias escenas unidas por portales. Menos piezas sueltas y más tiles: un mueble pintado en el tilemap no cuesta nada. Los enemigos lejanos ya piensan menos (`Config.IA.TickLejos`).
5. **Un solo archivo de proyecto.** Cada mapa suma entre 0,2 y 0,7 MB: dos ramas que lo editen a la vez chocan.
6. **`nuevo_mapa.py --rehacer` borra los retoques hechos a mano** en ese mapa.
7. Un portal puede volver a un mapa distinto del que saliste y ningún validador lo dice (puede ser a propósito). Las salas interiores solo pueden ser rectángulos.

## 10. Clima (fase 194, `lsClima`, ADR-107)
`Mapas.<Id>.Climas` da la lista con pesos; con la misma semilla sale el mismo. Va por encima de los techos y debajo del HUD, y la luz del nivel lo oscurece. En un interior se desvanece. En Opciones > Vídeo se apaga lo que se ve, no lo que suena. En un generador: `CLIMAS = [{"Clima": "Lluvia", "Peso": 1}]`.

**La luz de hoy (fase 223, ADR-122):** `Climas.<Id>.Luz` {`Ambiente` "r;g;b" en vez de la del tema, o `Brillo` que la multiplica; `Apagadas` 0-1, lámparas sin luz; `Falla` 0-1, las que parpadean}. Un clima puede ser solo luz.

| Clima | Dónde | Qué se ve |
|---|---|---|
| `Soleado` | Campo, Bosque | luz plena, sombras de nubes y motas en el aire |
| `Atardecer` | Campo, Bosque | luz naranja |
| `Encendido` | Nivel 0, Nivel 1, Centro comercial | todas las lámparas y más claridad |
| `Averia` | los de dentro | más de la mitad de las lámparas fallan |
| `Apagon` | los de dentro | tres de cada cuatro apagadas: manda tu linterna |
