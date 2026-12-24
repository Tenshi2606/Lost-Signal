# 23 — Cámara, cinemáticas, muerte, entradas y restos de robots (22-dic-2026, fases 111-115)

**Nada de esto está probado en GDevelop**: las pruebas automáticas corren el código real sobre dobles del motor. Tabla para probar: `Docs/12`.

## 1. Cámara (`Sis_Camara`, `lsCamara`, ADR-049)
Todo en `DatosGame.Config.Camara`:

| Campo | Qué hace | Hoy |
|---|---|---|
| `Objetivo` | objeto al que sigue | `Player` |
| `Zoom` | zoom normal | 2,5 |
| `Suavizado` | más = más pegada al jugador; 0 = pegada del todo | 12 |
| `Adelanto`, `AdelantoMax` | se adelanta hacia donde apuntas (0-1, tope en px) | 0,12 y 40 |
| `Limites` | 1 = no enseña fuera del mapa (tamaño del objeto `Suelos`) | 1 |
| `Capas.<Capa> {Sigue, Zoom}` | capas que acompañan a la cámara: 1 = como el mundo, 0,5 = fondo lejano, 0 = quieta | ninguna |
| `Escenas.<Escena>` | lo que cambie en esa escena | Santuario sin adelanto |
| `Focos.Inventario`, `Focos.Muerte` | cómo mira al abrir el inventario y al caer | `ZoomX` 1,4 y 4 |

**Foco** = la cámara deja al jugador. `lsCamara.foco(scene, id, datos)` con `datos {ZoomX o Zoom, Objeto e Id, o X e Y, Duracion}`; `null` la devuelve. Manda el último pedido. El temblor (`CameraShake`) se suma aparte.
Sustituye a la extensión `SmoothCamera`, al zoom de arranque de `Sis_Jugador`, al zoom propio del inventario y al tween de la muerte.

## 2. Cinemáticas (`Sis_Cinematicas`, `lsCine`, ADR-050)
```
DatosGame.Cinematicas.<Id>
  Bloquea 1   el jugador no controla ni recibe daño, tampoco 1 s después, y ningún enemigo va a por él
  Saltable s  hay que mantener F (o el dedo) esos segundos; 0 = no se salta. Esc no la corta (fase 242)
  UnaVez 1    una por expedición
  Barras px   barras de cine (0 = sin barras)
  Oculta []   capas que se esconden mientras dura (HUD = Interfaz, Controles)
  Pasos []    uno detrás de otro; con Junto = 1 el siguiente empieza a la vez
```
| Paso (`Tipo`) | Datos |
|---|---|
| `Camara` | los de un foco: `ZoomX`, `Objeto` + `Id`, o `X` + `Y`, y `Duracion` (0 = corte) |
| `Mover` | `Distancia` (hacia donde mira el punto de aparición) o `X` + `Y`. El jugador anda con su velocidad y sus animaciones |
| `Texto` | `Clave` de `Textos.Cinematicas` (`@Mapa` = nombre del mapa), `Pos` `centro` / `abajo`, `Duracion` |
| `Espera` | `Duracion` |
| `Sonido` / `VFX` | `Nombre` de `Sonidos` / `Id` de `VFX` (con `Objeto` o `X` + `Y`) |

Cómo se lanza: `Mapas.<Id>.Cinematica` (al entrar desde el selector) · variable `Cinematica` de una `ZonaTrigger` · en eventos, `Temporal.Cinematica.Pedir = "<Id>"` · en JS, `lsCine.jugar(scene, id)`. `Temporal.Cinematica.Activa` = 1 mientras dura.
La que hay: `Entrada` (2 s): plano cercano, el jugador entra andando, sale el nombre del mapa y la cámara se abre.
Se dibuja en la capa nueva `Cine` (entre `Interfaz` y `Pausa`).

## 3. Entradas al mapa (ADR-048)
Objeto invisible `PuntoAparicion`: colócalo en el mapa y gíralo hacia donde debe entrar el jugador (la flecha). Solo en el primer mapa de una expedición nueva se elige uno al azar; por un `Portal` se sale por su `Llegada`, como siempre. Hoy hay cuatro por mapa. `val/mapa.py` comprueba que el sitio está libre, que se llega y que hay 96 px libres delante.

## 4. Muerte (ADR-047)
`EstadosGame.Muerte` es la fase; el resto del juego solo mira si es 0.

| Fase | Grupo | Qué pasa |
|---|---|---|
| 0 → 1 caído | `Muerte_1_Caer` | animación, sonido, HUD fuera. Aún no se pierde nada |
| 1 → 0 o 2 | `Muerte_2_Caido` | `Player.Estado.Revivir = 1` lo levanta; a los `Config.Muerte.Caido` s (hoy 0) muere |
| 2 → 3 resultados | `Muerte_3_Resumen` | se cierra la expedición y `lsResumen` enseña los resultados (`Docs/34` §6) |
| 3 → 4 salir | `lsResumen.continuar` | al continuar, vuelta al Santuario |

Para revivir (objeto, compañero): subir `Config.Muerte.Caido` y poner `Player.Estado.Revivir = 1` a tiempo. `Config.Muerte.Revivir {Integridad, Inmune}` dice cómo se levanta. Hoy nada del juego lo pide.

## 5. Restos de un robot (ADR-046)
`lsEnemigos.botin` → `{Equipo, Lleva}`. El panel enseña una casilla por cada hueco de `Enemigos.<X>.Equipo`, en el mismo sitio que las del jugador, y debajo lo que llevaba encima. Lo que se rompió sale «DESTRUIDO»; cuánto sobrevive: `Loot.Arma` y `Loot.Piezas` (0-1). Los robots llevan un arma; los que tienen `Acc1-3` vacíos ya enseñan esas casillas.

## 6. Variables de un enemigo (ADR-045)
| Estructura | Qué lleva |
|---|---|
| `Colocacion {Arma, Id, Mirada, Ruta}` | **lo único que se toca en el mapa**, en cada instancia |
| `Identificacion {IDPropio, IdMapa, Jefe}` | quién es |
| `Stats {VidaActual, VidaMaxima, VelocidadActual}` | |
| `Ataque {Tipo, Fase, Cadencia, Preparacion, Duracion, Dano, Rango, HitboxCreada}` | golpe en curso |
| `Dano {Pendiente, Tipo, Ultimo, Mostrar, Color}` | daño que entra |
| `Estado`, `IA` | como antes |

GDevelop sustituye la estructura entera al cambiar un campo en una instancia: `Colocacion` lleva siempre sus cuatro campos (`val/mapa.py` lo comprueba).

## 7. Guiones
`fase111_variables_enemigos.py`, `fase112_restos_robot.py`, `fase113_muerte.py`, `fase114_aparicion.py`, `fase115_camara_cinematicas.py` (+ `fase115_camara.js`, `fase115_cine.js`).
