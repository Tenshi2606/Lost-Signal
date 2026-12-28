# 41. Embestida, equipo rápido, tiempo del mapa, final y colinas (fases 293 a 297)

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

## 5. Equipar rápido: plantillas y aviso (ADR-178)

- **Tres plantillas** que monta el jugador (`Perfil.Plantillas`). Se guardan solas en la partida elegida, un segundo después de cada cambio, y la pantalla lo dice («Guardada»). Con un amigo, cada uno tiene las suyas: la red no toca el `Perfil`. Cada una tiene 14 huecos: las dos armas, cabeza, torso, brazos, piernas, mochila, tres módulos, munición (cargadores para cada arma), curar, tratar y granada.
- **Varios consumibles a la vez** (fase 298): en curar, tratar y granada eliges los objetos que quieras, cada uno con su cantidad (hasta 20, `Config.Preparacion.Tope`) con sus botones - y +. La pestaña lleva el nombre del arma y arriba sale lo que pesa todo.
- **La pantalla** enseña los huecos y, para el elegido, todo lo que existe para él: primero lo tuyo, luego lo que se vende con su precio y al final lo que no puedes conseguir ahora. «No tocar» deja el hueco como esté. «Guardar lo que llevo» rellena la plantilla con tu equipo de ahora y «Vaciar» la deja en blanco; las dos piden confirmar si había algo.
- **«Equipar»** pone lo que tengas de la plantilla y nada más; nunca gasta. Dice qué falta. Lo que te quita va al almacén (o a la mochila si no cabe). Si algo que falta lo da gratis el kit del Encargado, lo pide.
- **«Comprar N»** es aparte: compra lo que falta al vendedor más barato, con el total en el botón y segunda pulsación para confirmar.
- **Salir a un mapa:** si vas sin lo recomendado (arma, munición, una curación y armadura; `Config.Preparacion.Orden`), la primera pulsación avisa y el botón pasa a «Salir así» unos segundos; la segunda sale. Nunca lo impide. Con un amigo, aceptar la salida solo muestra el aviso.
- Código: qué hay en cada plantilla, pieza `Plantillas` de `lsInv`; ponerla, comprar y avisar, pieza `Preparar` de `lsComercio`; la pantalla, parte `Plantilla` del inventario.

## 5b. Ventanas del HUD (fase 298, ADR-179)

- **Misiones:** ventana semitransparente arriba a la izquierda con cada encargo y lo que falta. Se pliega con J (se cambia en Opciones), con el botón MIS en móvil o en Opciones > General; plegada queda solo la cabecera, y se recuerda.
- **Tiempo del mapa:** su propia ventana pequeña, arriba en el centro. En móvil, a la izquierda de la del arma.
- **Amigos:** debajo de las misiones, una fila por amigo con su figura, su vida y a cuántos pasos está, en qué mapa, si ha caído o si no llega su señal.
- Datos: `Config.Misiones.Ventana`, `Config.Tiempo.HUD`; colores, `Config.HUD`. Lo dibuja un solo bloque de `Sis_UI_HUD`.
- **Código de la partida:** botones «Copiar» y «Pegar». Si el sistema no da permiso, se escribe a mano como antes.

## 5c. Accesorios, nombres y comparar (fase 299, ADR-180)
- En un hueco de arma, debajo de su nombre hay una pestaña por ranura. «Como esté» = no se toca. El color de abajo dice si lo llevas, lo tienes suelto o falta.
- Nombre: botón del panel; vacío, se ve el de su arma.
- Comparar: en las opciones de cualquier arma, pieza, módulo o mochila. Empieza con lo que llevas en ese hueco y cambia al pulsar otro. Primero salen los números que cambian. Ancho y alto de fila: `Config.UI.Comparar`.
- Mantener el dedo: `Config.Tactil.Inventario.Quieto` px es lo que puede temblar sin contar como arrastrar (antes, 8; en un móvil casi nunca se cumplía).

## 6. Colinas del Páramo (ADR-177)

- Tres colinas en el sector Colina: `Meseta` y `Cresta` (dos alturas) y `Loma` (una). Sigue siendo la altura simulada de `Docs/40` §4: bordes y rampas, sin ventaja de tiro.
- Letra `;` = segunda altura (tile 85). `val/planos.py` falla si dos alturas se tocan sin borde o rampa.
- `Abierta: 1` en una estructura = terreno y no edificio: sin paredes, techo, lámpara ni zona de botín, y con sus cajas fijas arriba.
- Cada celda de 8 x 8 que cruza un borde necesita su propia rampa: si no, queda partida y el enemigo no encuentra ruta.

## 7. Sin comprobar

Nadie lo ha jugado a mano. El túnel y el tiempo común solo se han probado con un amigo simulado. Móvil real y FPS, sin medir. Los minutos de cada mapa y los números de la embestida son una primera propuesta.
