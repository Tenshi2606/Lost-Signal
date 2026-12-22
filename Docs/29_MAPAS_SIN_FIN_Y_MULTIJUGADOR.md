# 29 — Mapas sin fin, salas que cambian y base para varios jugadores (fase 132, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-067 a 069); pruebas en `12`. **Nada probado en GDevelop**: solo simulación.

## 1. Mapas sin fin (`lsBucle`, `Sis_Nivel`)
El plano se cierra sobre sí mismo: quien sale por la derecha entra por la izquierda, y lo mismo arriba y abajo. No hay muro exterior ni cambio de escena, y al jugador nunca se le mueve: es el mundo el que se recoloca a su alrededor, siempre lejos de la pantalla. Andando siempre en la misma dirección, el Nivel 0 se repite cada unos 3600 px, y el Nivel 1 cada 3840.

- **Encenderlo:** `DatosGame.Mapas.<Id>.Bucle = 1`. Los niveles de `Herramientas/backrooms.py` ya salen así.
- **A mano en GDevelop:** el borde derecho tiene que casar con el izquierdo y el de abajo con el de arriba. `val/mapa.py` avisa si no se puede llegar a algún sitio. No poner nada partido por el borde: una caja va entera a un lado.
- **Se queda como estaba:** cajas abiertas, puertas, cuerpos y enemigos. Es el mismo sitio, no una copia.
- **Enemigos:** persiguen y patrullan por el borde como por cualquier pasillo.

Para programar: las coordenadas crecen sin límite. Un punto fijo del mapa se lee con `lsBucle.cerca(scene, x, y, rx, ry)` (su copia más cercana a `rx, ry`). Si guardas posiciones de un objeto, ponle `obj.lsMover(dx, dy)`.

## 2. Salas que cambian: se puede, y esta es la mejor forma (propuesta, sin hacer)
**Esqueleto fijo y salas con versiones.** Lo que orienta al jugador no cambia nunca (entradas, salidas, portales, zonas de botín y los pasos entre celdas). Lo de dentro de algunas salas tiene 3 o 4 versiones: otras columnas, otros muebles, otra luz, un muro de más, una puerta que ya no está.

1. **Al empezar la expedición**, un número (semilla) elige la versión de cada sala. Cada partida es distinta y, con la misma semilla, igual: sirve para guardar, para repetir un fallo y para que en red todos vean lo mismo.
2. **Durante la partida**, cuando una sala queda a media vuelta (en el mismo momento en que `lsBucle` la recoloca), puede pasar a otra versión. Sales, das la vuelta, y el sitio de antes ya no es igual. Con un porcentaje bajo y solo a partir de cierto tiempo, para que dé miedo y no confusión.

**Qué haría falta**
- Datos: `DatosGame.Mapas.<Id>.Salas` (dónde está cada una y qué versiones admite) y `DatosGame.VersionesSala.<Id>` (sus tiles, cajas y luces). Una versión nueva sería un dato, como todo lo demás.
- Los huecos de paso de una sala son los mismos en todas sus versiones: así nadie se queda encerrado y las rutas de las patrullas siguen valiendo. El validador probaría cada versión.
- Al cambiar: escribir los tiles (GDevelop deja cambiar tiles en marcha; comprobado en su código, 5.7.290), rehacer las sombras de esa sala y avisar a la navegación. No cambia una sala con un enemigo, un cuerpo u objetos del suelo dentro, ni una con una caja ya abierta.

**Otras formas, y por qué no**
| Forma | Problema |
|---|---|
| Varias escenas enteras por nivel (versión A, B, C) | Hay que dibujar y mantener cada nivel tres veces; dentro de una partida no cambia nada. |
| Todo al azar en cada partida | No se puede retocar a mano en GDevelop, y cuesta más que el nivel tenga sentido y equilibrio. |
| Trozos infinitos generados al andar | No hay sitio al que volver: se pierden la extracción, los portales y lo que dejaste atrás. |

Orden sugerido: primero la elección al empezar (lo más barato, y ya se nota en cada partida); después, el cambio al dar la vuelta.

## 3. Multijugador: qué está listo y qué falta
No hay red. Esto es lo que se ha mirado para que añadirla no obligue a rehacer el juego.

**Arreglado en la fase 132**
| Fallaba porque | Ahora |
|---|---|
| Todos los enemigos miraban al primer `Player` | Cada uno elige al jugador vivo más cercano; los que llevan arma apuntan a su objetivo |
| Las patrullas nacían lejos de un solo jugador, podían salir delante de otro | Lejos de todos |
| Zonas de emboscada y puertas solo miraban a uno | Las dispara cualquiera; una puerta no se cierra sobre nadie |
| Los golpes cuerpo a cuerpo salían hacia `Player` | Salen hacia donde mira el enemigo |

**Regla:** `Player` es siempre el de esta pantalla. Los demás serán otro objeto, `JugadorRemoto`, con sus mismas variables. Todo lo local (cámara, HUD, inventario, cinemáticas) sigue valiendo sin tocarlo.

**Falta, y es trabajo de cuando haya red**
1. **Quién manda:** un jugador (el anfitrión) decide enemigos, patrullas, botín y puertas; los demás lo reciben. Hoy cada pantalla tiraría sus propios dados.
2. **Separar `Expedicion`:** mezcla lo del mundo (`Mapas`) con lo personal (`Mochila`, `Equipo`, `Robot`, `Botin`). Lo primero lo llevaría el anfitrión; lo segundo, cada uno.
3. **Daño:** cada pantalla resuelve lo que recibe su propio jugador. Falta avisar del daño hecho a un enemigo.
4. **Pausa:** menú, cinemáticas y pausa paran el mundo entero; en red no pueden.
5. **Mapa sin fin:** las posiciones se envían dentro de una vuelta y cada pantalla las coloca con `lsBucle.cerca`. Dos jugadores lejos el uno del otro ven cada uno su copia; un enemigo que persigue a ambos lo resuelve el anfitrión.
6. **Muerte:** `Config.Muerte.Caido` ya deja a un jugador en el suelo esperando ayuda; falta la acción de levantarlo.

## 4. Rendimiento
Los datos de diseño se copiaban enteros cada vez que alguien los leía: unas 74 copias por fotograma (30 KB). `lsDatos` los lee una vez y los comparte: quedan unas 20 (6,5 KB). Medido sin motor, con el juego en marcha en el simulador; los FPS de verdad hay que mirarlos en GDevelop.
