# 29 — Mapas sin fin, salas que cambian y base para varios jugadores (fases 132 y 136, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-067 a 069); pruebas en `12`. **Nada probado en GDevelop**: solo simulación.

## 1. Mapas sin fin (`lsBucle`, `Sis_Nivel`)
El plano se cierra sobre sí mismo: quien sale por la derecha entra por la izquierda, y lo mismo arriba y abajo. No hay muro exterior ni cambio de escena, y al jugador nunca se le mueve: es el mundo el que se recoloca a su alrededor, siempre lejos de la pantalla. Andando siempre en la misma dirección, el Nivel 0 se repite cada unos 3600 px, y el Nivel 1 cada 3840.

- **Encenderlo:** `DatosGame.Mapas.<Id>.Bucle = 1`. Los niveles de `Herramientas/backrooms.py` ya salen así.
- **A mano en GDevelop:** el borde derecho tiene que casar con el izquierdo y el de abajo con el de arriba. `val/mapa.py` avisa si no se puede llegar a algún sitio. No poner nada partido por el borde: una caja va entera a un lado.
- **Se queda como estaba:** cajas abiertas, puertas, cuerpos y enemigos. Es el mismo sitio, no una copia.
- **Enemigos:** persiguen y patrullan por el borde como por cualquier pasillo.

Para programar: las coordenadas crecen sin límite. Un punto fijo del mapa se lee con `lsBucle.cerca(scene, x, y, rx, ry)` (su copia más cercana a `rx, ry`). Si guardas posiciones de un objeto, ponle `obj.lsMover(dx, dy)`.

## 2. Salas que cambian (fase 136, ADR-073)
**Esqueleto fijo y salas con versiones** (aprobado por el usuario). Lo que orienta no cambia nunca: entradas, salidas, portales, zonas de botín y pasos entre celdas. Lo de dentro de 44 celdas del Nivel 0 y 51 del Nivel 1 se elige al empezar cada expedición: columnas, cubículos, bloques, barricada, jardín con árboles, libre u oscura, girada o en espejo (ADR-136).

- **Semilla:** `Expedicion.Semilla` sale al azar al empezar. Misma semilla = mismas salas, así que al ir y volver por un portal todo sigue igual, y en red todos verían lo mismo.
- **Versión nueva:** `DatosGame.VersionesSala.<Grupo>.<Version>` {Peso, Luz (0 = quita sus lámparas), Plano}. El `Plano` son 7 filas de 7 letras: `.` libre, `C` columna, `M` murete, `B` bloque, `A` árbol, `L` lámpara. Las letras están en `Config.Salas.Leyenda` {Letra: {Colisiones y/o Decoraciones: tile}}; se pueden añadir más.
- **Sala nueva:** una `ZonaTrigger` que tape justo el suelo de la sala (en múltiplos de 32), con `Sala` = grupo. El `Plano` mide lo mismo que la zona. En el generador, `SALAS_CAMBIAN: (cuántas, grupo)`.
- **Comprobado por `val/mapa.py`:** cada versión en cada sala deja libres sus pasos, no encierra suelo y no tapa cajas, enemigos, entradas ni rutas. Truco: deja libres el centro, las esquinas y los bordes.
- En el editor se ve lo que hay pintado en el nivel; la versión se escribe encima al jugar.

**Sin hacer:** que una sala cambie *durante* la partida, al dar la vuelta al mapa. Habría que rehacer sus sombras y no tocar salas con enemigos, cuerpos u objetos dentro.

**Otras formas, y por qué no**
| Forma | Problema |
|---|---|
| Varias escenas enteras por nivel (versión A, B, C) | Hay que dibujar y mantener cada nivel tres veces; dentro de una partida no cambia nada. |
| Todo al azar en cada partida | No se puede retocar a mano en GDevelop, y cuesta más que el nivel tenga sentido y equilibrio. |
| Trozos infinitos generados al andar | No hay sitio al que volver: se pierden la extracción, los portales y lo que dejaste atrás. |

## 3. Multijugador: qué está listo y qué falta
**Prealfa y apagado de serie (fase 220, ADR-120):** se enciende en Opciones > General. No condiciona lo nuevo; se pulirá al final.

**Hoy (fases 214 a 276):** el anfitrión activa en el menú de pausa y da un código; el amigo entra desde el menú principal. Hasta cuatro.
| Qué | Cómo |
|---|---|
| Salir | si todos aceptan (ADR-118); quien ha vuelto antes espera (ADR-146) |
| Compartido | reparto del mapa, enemigos (los lleva uno), ruidos, puertas, cajas y restos, marca, salidas y sectores del mapa (ADR-116, 117, 134 y 135) |
| De cada uno | mochila, equipo, misiones, lo explorado y su partida guardada |
| Caer y morir | te levantan (ADR-131); muerto, miras a tu amigo (ADR-146); si él extrae, recuperas lo que trajiste (ADR-147) |
| Dar un objeto | menú del objeto (ADR-135) |
| Se ve del otro | robot, arma, balas, curarse, sigilo y marca de color |
| Cambiar de nivel | juntos, con cuenta, y el portal se cierra (ADR-158) |
| Si se corta | se vuelve a llamar solo durante dos minutos y sigues siendo el mismo; si cerraste el juego, el Santuario pregunta al cargar. El anfitrión no puede volver (ADR-156) |
| Explosiones | hieren también al amigo (ADR-157) |
| Falta | probarlo con dos aparatos (EST-87) |

**Arreglado en la fase 132**
| Fallaba porque | Ahora |
|---|---|
| Todos los enemigos miraban al primer `Player` | Cada uno elige al jugador vivo más cercano; los que llevan arma apuntan a su objetivo |
| Las patrullas nacían lejos de un solo jugador, podían salir delante de otro | Lejos de todos |
| Zonas de emboscada y puertas solo miraban a uno | Las dispara cualquiera; una puerta no se cierra sobre nadie |
| Los golpes cuerpo a cuerpo salían hacia `Player` | Salen hacia donde mira el enemigo |

**Regla:** `Player` es siempre el de esta pantalla. Los demás son otro objeto, `JugadorRemoto`, con sus mismas variables. Todo lo local (cámara, HUD, inventario, cinemáticas) sigue valiendo sin tocarlo.

**Lista de partida (fase 132).** Hechos: 1 y 3 para los enemigos, 2 para las cajas, 4, 5, 6, 7 y 9. El 8 lo cubre `lsViaje` (ADR-158).
1. **Quién manda:** un jugador (el anfitrión) decide enemigos, patrullas, botín y puertas; los demás lo reciben. Hoy cada pantalla tiraría sus propios dados.
2. **Separar `Expedicion`:** mezcla lo del mundo (`Mapas`) con lo personal (`Mochila`, `Equipo`, `Robot`, `Botin`). Lo primero lo llevaría el anfitrión; lo segundo, cada uno.
3. **Daño:** cada pantalla resuelve lo que recibe su propio jugador. Falta avisar del daño hecho a un enemigo.
4. **Pausa:** desde la fase 208 el inventario, los cofres y las tiendas no paran nada. Quedan el menú de pausa, los resultados, las transiciones y el parón de impacto de un golpe (`PausaImpacto`): en red, solo visuales.
5. **Mapa sin fin:** las posiciones se envían dentro de una vuelta y cada pantalla las coloca con `lsBucle.cerca`. Dos jugadores lejos el uno del otro ven cada uno su copia; un enemigo que persigue a ambos lo resuelve el anfitrión.
6. **Muerte:** `Config.Muerte.Caido` ya deja a un jugador en el suelo esperando ayuda; falta la acción de levantarlo.
7. **Azar:** el reparto del mapa sale de la semilla (dos pantallas con la misma ven lo mismo). Enemigos, patrullas y botín de cajas usan además `Math.random`: por eso tiene que mandar el anfitrión, no basta con compartir la semilla.
8. **Cambiar de mapa:** un portal cambia la escena de quien lo cruza. Lo sencillo es que viajen todos juntos.
9. **Guardado:** cada uno el suyo en su aparato. Lo que se extrae se apunta en el `Perfil` propio; el anfitrión nunca lo escribe por otro.

**Para jugar con un amigo que abre su partida** (mirado en la documentación de GDevelop el 23-dic-2026; nada probado)
| Opción | A favor | En contra |
|---|---|---|
| Extensión P2P, con un código | sin cuenta; mandas tú qué se envía, y eso hace falta por los mapas sin fin | cada uno ve la IP del otro; hace falta un servidor pequeño para encontrarse; la sincronización se escribe entera |
| Multijugador de GDevelop (salas) | hasta 8 jugadores, sala hecha, cambia de anfitrión si se va | pide cuenta de GDevelop; sincroniza posiciones y variables por su cuenta, y eso choca con `lsBucle` y con `Expedicion`: habría que apagarlo casi todo |
| Compartir pantalla (Steam Remote Play o parecido) | nada que programar en red | una sola cámara y un inventario a pantalla completa: no encaja |

**Recomendado:** P2P con código, dos a cuatro jugadores que se conocen, y el anfitrión decide todo. Hecho en las fases 214 y 218. Un sitio donde puede fallar: en un mapa sin fin, dos jugadores muy lejos el uno del otro ven cada uno su copia de un enemigo.

## 4. Rendimiento
Los datos de diseño se copiaban enteros cada vez que alguien los leía: unas 74 copias por fotograma (30 KB). `lsDatos` los lee una vez y los comparte: quedan unas 20 (6,5 KB). Medido sin motor, con el juego en marcha en el simulador; los FPS de verdad hay que mirarlos en GDevelop.
