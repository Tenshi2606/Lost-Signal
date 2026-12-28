# 41. Embestida, equipo rápido, tiempo del mapa, final y colinas (fases 293 a 296)

## 1. Embestida (ADR-173)

- **Jugador** (tecla V o su botón): golpe de empuje con el arma en la mano. El arma avanza y gira, y vuelve sola. Números en `Config.Jugador.Habilidades.Embestir`; dibujo en `Config.FeedbackArma.Embestir` {Avance px, Giro grados, Vuelve s}.
- **Enfriamiento:** una casilla pequeña junto a los accesos rápidos. Se rellena y cuenta los segundos.
- **Robot de élite:** `Enemigos.RobotElite.IA.Patrones`, tipo `Embestida`. Sirve para cualquier enemigo: es un dato. Con `Astuta` {Vida 0-1, Espalda grados} solo la usa si conviene: cerca, con el camino libre, con energía y sin estar débil (salvo que tú estés peor), y cuando recargas, te curas o le das la espalda, o cuando él recarga o te tiene encima. Avisa antes y, si choca con un muro, queda aturdido.
- **Arma más baja al agacharse:** `Config.FeedbackArma.Agachado` {Baja px, Tarda s}. Lo hace `lsArmas.sostener`, así que vale para ti, un amigo y los robots.

## 2. Tiempo del mapa (ADR-174)

- `Mapas.<Id>.Tiempo` en segundos; 0 o sin él, sin límite. Avisos, color y sitio del contador: `Config.Tiempo`.
- Lo lleva `lsTiempo`. Lo gastado queda en `Expedicion.Mapas.<Id>.Reloj`: salir por un portal y volver no lo pone a cero.
- Se para con la pausa y con las cinemáticas, no con el inventario.
- En el último minuto salen grietas en los bordes. Al llegar a cero mueres (causa «Tiempo») y pierdes el botín. Un amigo no te puede levantar de eso.

| Mapa | Minutos |
|---|---|
| Nivel 0, Bosque, Campo, Alcantarillas, Centro comercial | 15 |
| Nivel 1 | 18 |
| Búnker, Páramo | 20 |
| Ciudad, Base militar | 22 |

## 3. Túnel de espera (con amigos)

Al entrar a un mapa con amigos se ve un túnel sin fin hasta que todos han cargado; entonces empieza el tiempo para todos. Dura al menos `Config.Tiempo.Tunel.Minimo` y como mucho `Espera` segundos, por si alguien se corta. En solitario no sale. Es una cinemática más (`Cinematicas.Espera`, tipo `Tunel`).

## 4. Final al morir (ADR-175)

Mueres → `Config.Muerte.Final.Espera` s → el espacio se agrieta → los trozos caen → negro → pantalla de lo perdido. Lo dibuja `lsDimension.rompe` y `lsResumen` espera a que acabe. Si un amigo sigue en pie, primero ves su partida como hasta ahora. Tiempos y colores: `Config.Muerte.Final`.

## 5. Equipar rápido y equipo mínimo (ADR-176)

- **Mínimo para salir:** arma, munición, una curación y una pieza de armadura (`Config.Preparacion`). Si falta algo, el selector avisa y abre el panel.
- **Botón «Equipar rápido»** en el inventario, el selector de niveles y las tiendas. Se marca mientras te falte algo.
- Cada fila dice de dónde sale: lo que ya tienes (gratis), el kit del Encargado (gratis) o el vendedor más barato con su precio. «Equipar todo» enseña el total y pide una segunda pulsación antes de gastar.
- **Salida de emergencia:** si no lo tienes y tampoco lo puedes pagar, sale «Salir así». Sin esto, quedarse sin créditos dejaría la partida bloqueada.
- Con amigos, no se puede aceptar una salida sin el mínimo.
- Es la pieza `Preparar` de `lsComercio`; las filas pasan por el panel de lista de siempre.

## 6. Colinas del Páramo (ADR-177)

- Tres colinas en el sector Colina: `Meseta` y `Cresta` (dos alturas) y `Loma` (una). Sigue siendo la altura simulada de `Docs/40` §4: bordes y rampas, sin ventaja de tiro.
- Letra `;` = segunda altura (tile 85). `val/planos.py` falla si dos alturas se tocan sin borde o rampa.
- `Abierta: 1` en una estructura = terreno y no edificio: sin paredes, techo, lámpara ni zona de botín, y con sus cajas fijas arriba.
- Cada celda de 8 x 8 que cruza un borde necesita su propia rampa: si no, queda partida y el enemigo no encuentra ruta.

## 7. Sin comprobar

Nadie lo ha jugado a mano. El túnel y el tiempo común solo se han probado con un amigo simulado. Móvil real y FPS, sin medir. Los minutos de cada mapa y los números de la embestida son una primera propuesta.
