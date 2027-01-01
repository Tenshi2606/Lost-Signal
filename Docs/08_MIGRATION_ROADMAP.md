# 08 — Lista de tareas (estabilización)

Única lista de trabajo del proyecto desde el 23-dic-2026. Objetivo del usuario: corregir, pulir y dejar una base en la que añadir contenido sea configurar datos. **Nada de contenido nuevo por cantidad.** El plan anterior (fases 165-187), con lo ya hecho y sus criterios: `historico/08_PLAN_PULIDO_FASES_165_187.md`.

- **Prioridad:** P0 bugs y estabilidad · P1 sistemas principales · P2 sensación y presentación · P3 rendimiento · P4 organización y herramientas · P5 guías. (Los «P1.3» del plan anterior son otra numeración: aquí salen solo entre paréntesis.)
- **Estado:** ☐ pendiente · ◐ hecha y simulada, falta GDevelop · ☑ probada en GDevelop · ⏸ espera al usuario.
- **Tipo:** bug · límite de diseño · deuda · rendimiento · mejora. Un bug solo es «confirmado» si se ha reproducido o se ve en el código; si no, es hipótesis.
- **Pruebas:** V validadores · S simulación (`sim.js`, `navegacion.js`, `azar.js`…) · M en GDevelop.
- Una tarea por cambio. Si una tarea destapa otra mayor, se apunta aquí y no se amplía la primera. Una tarea nueva lleva los mismos campos.
- Se cierra cuando funciona, se integra, guarda bien, no va más lento, se ve y se oye, y no rompe lo que había.

## Orden recomendado
el plan de evolución EST-75 a 92 (25-dic), en ese orden; antes, lo que salga de EST-04 y EST-05 (jugando), y las pruebas de las fases 273 a 283 (`Docs/12`). Al final, EST-15. Lo marcado ⏸ depende de que el usuario juegue.

## P0 — Bugs y estabilidad

### ◐ EST-01 Los enemigos se mueven con el juego en pausa · bug confirmado (fase 188)
- **Problema:** en el menú de pausa algunos enemigos seguían andando, a saltos. Lo vio el usuario.
- **Evidencia y causa:** el menú de pausa solo paraba la capa base (`Sis_EstadosGame`, `ChangeLayerTimeScale`). `lsVision` pasa a la capa `Avisos` al enemigo que combate detrás de un muro (silueta), y ahí el Pathfinding seguía su ruta: usa el tiempo de la capa del objeto (leído en el código del motor 5.7.290). La IA sí estaba parada. El inventario no fallaba: para el tiempo de toda la escena.
- **Solución:** la pausa para y reanuda también `Avisos`. De paso, los ataques del jefe dejan de recargarse en pausa (`lsIA` contaba con el reloj de la escena).
- **Toca:** `Sis_EstadosGame`, `lsIA` v20, `val/datos.py`. **Riesgo:** bajo; lo que vive en `Avisos` (barras, lupas, números) también se para. **Dep:** ninguna.
- **Acepta:** en pausa nada del mundo se mueve y al volver sigue desde el mismo sitio. **Pruebas:** V (falla si la pausa olvida una capa) · M (`Docs/12` «Fase 188»).

### ◐ EST-02 Vender un arma pierde sus accesorios y sus balas · bug confirmado (fase 189)
- **Problema:** el vendedor paga solo el arma; lo montado y lo cargado desaparece sin avisar.
- **Evidencia y causa:** `lsComercio.precioVenta` cuenta `Items.<Id>.Valor` y `trato` no mira `Estado.Piezas` ni `Estado.Cargador`. Desarmar sí los devuelve (`lsComercio.desarmar`).
- **Solución:** el trato los devuelve a la mochila o, si no caben, al almacén, con el mismo código que `desarmar` (`lsComercio.vaciar`). Si no caben en ninguno, no hay trato.
- **Toca:** `lsComercio` v21. **Riesgo:** medio, mueve objetos del jugador: todo o nada, como hoy. **Dep:** ninguna.
- **Acepta:** tras vender, accesorios y balas están en tu inventario, sin duplicarse. **Pruebas:** S (caso nuevo, que falla con el proyecto anterior, y `azar.js`) · M (`Docs/12` «Fase 189»).

### ☑ EST-03 `nuevo_mapa.py` podía quedarse con el nivel de otra escena · bug confirmado (fase 189)
- **Problema:** con una escena nueva y un `ID` que ya existe, reescribe `DatosGame.Mapas.<ID>` y su cartografía: la escena vieja se queda sin datos. Solo se nota al pasar los validadores.
- **Evidencia y causa:** copia de `nivel0.py` cambiando solo `ESCENA`. La herramienta comprueba que la escena no exista, no que el `ID` sea de otra.
- **Solución:** se niega si `Mapas.<ID>.Escena` es de otra escena. No depende del motor: comprobado repitiendo el caso, con un `ID` nuevo y con `--rehacer`. **Toca:** `Herramientas/nuevo_mapa.py`. **Riesgo:** nulo para el juego. **Dep:** ninguna.
- **Acepta:** se niega con un mensaje claro y no escribe nada. **Pruebas:** repetir el caso.

### ⏸ EST-04 Recorrido corto en GDevelop (P0.2, P0.4) · riesgo
- **Problema:** casi todo lo hecho desde la fase 97 está simulado, no probado en el motor. El usuario ha dicho el 23-dic que lo que ha jugado va bien.
- **Solución:** los 25 pasos de `Docs/12`; cada fallo entra aquí como tarea propia.
- **Acepta:** cada paso con su resultado. **Pruebas:** M (usuario).

### ◐ EST-23 El guardado aceptaba datos estropeados y no notaba si fallaba · límite de diseño (fase 198)
- **Evidencia:** leído en el código: con dos objetos con el mismo identificador, pilas por encima del máximo o accesorios que ya no encajan, la carga los daba por buenos. Y si el almacenamiento del aparato está lleno o cerrado, el motor solo lo escribe en la consola: el jugador creía haber guardado.
- **Solución:** la carga arregla esos casos sin borrar nada (lo que no cabe va al almacén), avisa si la partida es de una versión más nueva o ilegible, y tras guardar se relee lo escrito y se avisa si no está. **Riesgo:** medio: toca la carga. **Pruebas:** S (`val/guardado.js`: 60 partidas al azar vuelven iguales enteras y 720 estropeadas no cortan) · M (`Docs/12` «Fases 198-201»).

## P1 — Sistemas principales

### ⏸ EST-05 Región de prueba de la ciudad (P5.3) · validación
- **Problema:** `Mapa_Centro` solo está simulado. **Solución:** los nueve pasos de `Docs/12` «Fase 187».
- **Acepta:** transiciones, persistencia, IA, interiores, rendimiento y mapa, los seis. **Pruebas:** M (usuario). La ciudad completa (P5.4-P5.6) queda aparcada hasta entonces.

### ⏸ EST-06 Vida del Capataz (P4.6) · decisión del usuario
- **Problema:** con `Jefes.SkornCapataz.Vida` = 3 (tres veces la de un Skorn) cae antes de enseñar sus fases. **Solución:** probar 6, 12 y 20 con equipo inicial, azul y morado.
- **Acepta:** la elige el usuario. **Pruebas:** M.

### ⏸ EST-07 Economía y cartografía en el Santuario (P2.5, C6) · balance
- **Problema:** precios de módulos y del acceso al Nivel 1 puestos sin medir. **Solución:** ajustar con cinco expediciones reales; después, el módulo de cartografía.
- **Acepta:** llegar al Nivel 1 pide varias expediciones buenas. **Dep:** EST-04. **Pruebas:** S (`botin.js`) · M.

### ◐ EST-08 Un arma tirada al suelo suelta sus accesorios aparte · límite de diseño (fase 215)
- **Solución:** el objeto del suelo guarda `Piezas`; se recoge igual que se tiró, también tras cruzar un portal. **Pruebas:** S · M.

### ◐ EST-17 El jugador coloca sus botones táctiles · mejora pedida (fase 191)
- **Solución:** Opciones > Controles > «Colocar botones táctiles»: arrastrar, tamaño y opacidad por botón o de todos, y restablecer. Librería `lsTactil` (ADR-108). **Riesgo:** medio, toca la entrada táctil: el reparto de fábrica es el mismo.
- **Acepta:** en un móvil se colocan, se guardan y responden donde se ven. **Pruebas:** S · M (`Docs/12` «Fases 191-197»).

### ◐ EST-18 Selector de expediciones con muchos niveles · mejora pedida (fase 192)
- **Solución:** pestañas por categoría en su orden (`Config.Expediciones.Categorias`), páginas de cinco con rueda, y orden fijo: abiertos, bloqueados, por portal y sin descubrir. **Riesgo:** bajo. **Pruebas:** S (40 mapas, 6 categorías) · M.

## P2 — Sensación y presentación

### ◐ EST-19 Granadas y clima · mejora pedida (fases 193 y 194)
- **Solución:** dibujo propio de cada granada en el aire, con luz que parpadea; lluvia, tormenta, niebla y ceniza por datos (ADR-107). Solo el Centro tiene clima. **Riesgo:** bajo. **Pruebas:** S · M.

### ◐ EST-09 Barra de vida pequeña en todos los enemigos · mejora pedida (fase 188)
- **Problema:** solo la tenían los enemigos con equipo. **Solución:** la misma barra para todos, más pequeña (20 × 2 px), solo si está alerta o herido y nada lo tapa. Un jefe con barra propia arriba no la repite.
- **Toca:** `Sis_Enemigos` (enemigos equipados), `lsVision` v2, `Config.BarraEnemigo`. **Riesgo:** bajo.
- **Acepta:** se lee de un vistazo y no estorba ni delata a quien está tras un muro. **Pruebas:** S · M («Fase 188»).

### ◐ EST-10 La duración de los resultados cuenta la pausa · bug confirmado, leve (fase 190)
- **Evidencia y causa:** `Sis_Expedicion` calculaba `Duracion` con `Date.now()`. `Expedicion.Tiempo` ya cuenta solo lo jugado.
- **Solución:** usa `Expedicion.Tiempo`; nada más dependía del reloj real y `Inicio.T` se ha quitado. **Riesgo:** bajo. **Acepta:** ni el menú de pausa ni el inventario suman. **Pruebas:** S · M (`Docs/12` «Fase 190»).

### ⏸ EST-11 Repaso de interfaz y de lo que se sienta mal (P3.4) · mejora
- **Solución:** solo lo que el usuario vea o sienta mal; cada cosa, su tarea. **Dep:** EST-04. **Pruebas:** M.

### ◐ EST-24 Cargar un arma arrastrando munición · mejora (fase 199)
- **Solución:** soltar balas sobre un arma (en las manos, mochila, almacén o caja) la carga hasta llenarla y lo que sobra vuelve. Desde la fase 202 tarda lo que la recarga de esa arma, con barra y sonido; las balas no se gastan hasta el final y cerrar o coger el arma o las balas lo corta. **Pruebas:** S · M.

### ◐ EST-25 Aspecto común del inventario · mejora (fase 200)
- **Solución:** cabeceras, paneles, botones y casillas salen de `Config.UI.Marco`, `Boton` y `Casilla`. Mismos sitios y mismas funciones. **Pruebas:** S (solapes, es/en) · M (verlo con el filtro de tele).

### ◐ EST-26 El resto de pantallas con el mismo aspecto · mejora pedida (fases 203 y 204)
- **Solución:** los colores de HUD, menús, mapa, uso rápido y resultados pasan a la paleta de `Config.UI`; solo datos, salvo tres colores que estaban escritos en el código. El uso rápido enseña el dibujo del objeto y los huecos vacíos del robot, una silueta. **Pruebas:** S · M (verlo con el filtro de tele).

### ◐ EST-29 Puntos de interés siempre iguales y descentrados · bug confirmado y mejora (fase 205)
- **Causa:** `lsReparto` pintaba el `Plano` desde una esquina de su hueco, pegado a la pared por dos lados. **Solución:** centrado, y sale girado o en espejo (8 formas) con la semilla. **Acepta:** siempre queda paso alrededor (`val/reparto.js`). **Pruebas:** S · M.

### ◐ EST-30 Bosques, campos y alcantarillas · mejora pedida (fase 206)
- **Solución:** opciones nuevas de `backrooms.py` y `nuevo_tema.py`; tres niveles de prueba en la pestaña Pruebas (`Mapa_Bosque`, `Mapa_Campo`, `Mapa_Alcantarillas`). Los mapas de antes salen idénticos. **Límites:** `Docs/37` §7. **Dep:** antes de publicar, decidir si se quedan. **Pruebas:** V · S · M (sobre todo FPS del bosque: unos 1700 árboles en el plano, dibujados solo cerca).

### ◐ EST-31 Disparar al tocar una interfaz · bug confirmado (fase 207)
- **Causa y solución:** ADR-110. **Acepta:** ningún clic en un panel, botón o tienda dispara, ni al cerrarlo sin soltar. **Pruebas:** S · M.

### ◐ EST-32 Inventario y cofres sin pausa · mejora pedida (fase 208)
- **Solución:** ADR-111. **Riesgo:** medio: abrir el inventario en combate ahora es peligroso; ver si se siente justo. **Pruebas:** S · M.

### ◐ EST-33 Agua, árboles que se cruzan y luz · mejora pedida (fase 209)
- **Solución:** ADR-112. **Pruebas:** S · M (sonido del agua, sombra de las rocas, lámparas que fallan).

### ◐ EST-34 Plantillas de nivel y generador · mejora pedida (fase 210)
- **Solución:** ADR-113 y `Docs/37` §7. Nivel de prueba nuevo: `Mapa_Comercio`. **Dep:** antes de publicar, decidir qué niveles de la pestaña Pruebas se quedan. **Pruebas:** V (una de cada plantilla) · S · M.

### ◐ EST-35 La fuga cerraba el saqueo y el mapa · bug confirmado (fase 211)
- **Solución:** ADR-114. **Pruebas:** S · M.

### ◐ EST-36 Tiles animados · mejora pedida (fase 212)
- **Solución:** ADR-115. **Riesgo:** medio, depende de una pieza interna del motor. **Pruebas:** S · M (que el agua se mueva y que los FPS no bajen).

### ◐ EST-37 Pisadas y explosiones · bug confirmado y mejora pedida (fases 213 y 215)
- **Causa:** el agua saturaba porque el paso del jugador pisaba el volumen propio del sonido; la explosión usaba un archivo tan flojo que casi no se oía. **Solución:** el volumen del modo y el del sonido se multiplican; sonidos nuevos por suelo; explosión, puerta rota y robot que cae con receta propia. **Pruebas:** S · M (de oído). Los disparos y los jefes suenan mucho más fuerte que lo demás: ajustar cuando el usuario los oiga.

### ◐ EST-38 Base para jugar con un amigo · mejora pedida (fase 214)
- **Solución:** ADR-116. **Dep:** antes de compartir enemigos o botín, EST-28. **Pruebas:** S · M con dos aparatos (`Docs/12`).

### ◐ EST-39 Los robots enemigos enseñaban tus piezas (cabeza de tele) · bug confirmado (fase 216)
- **Causa:** el cuerpo usaba los iconos del jugador y el Asalto llevaba tu pantalla blindada. **Solución:** `Jugador.Equipo.<Hueco>.Cuerpo` {Icono, Etiqueta} y `CascoSellado`. **Pruebas:** S · M.

### ◐ EST-40 Pisar agua sonaba a siseo · bug confirmado (fase 217)
- **Causa:** la receta era casi todo ruido y las burbujas, demasiado cortas. **Solución:** golpe grave y gotas que suben de tono (`Herramientas/sonidos.py`). **Pruebas:** S · M (de oído).

### ◐ EST-41 Enemigos compartidos, marca y salir juntos · mejora pedida (fase 218)
- **Solución:** ADR-117 y ADR-118. **Riesgo:** alto hasta probarlo en dos aparatos. **Pruebas:** S (`red.js`, `azar.js` con semilla par) · M.
- **Bugs que sacaron las pruebas al azar:** el mismo enemigo dos veces al cambiar de dueño o al saltar la misma emboscada en las dos pantallas.

### ◐ EST-42 Más comportamientos de enemigo por datos · mejora pedida (fase 219)
- **Solución:** ADR-119. De paso, un **bug confirmado:** herir a un jefe antes de su primer pensamiento cortaba el juego. **Pruebas:** S (`navegacion.js`) · M.

### ⏸ EST-43 Base que falta frente a Zero Sievert · propuesta, revisada por el usuario el 24-dic
- **Hecho:** zonas peligrosas y manada (EST-44 y 45). **Aparcado por el usuario:** reputación con bandos y clima que cambie la vista de los enemigos. **Fuera a propósito:** hambre, sed y árbol de habilidades.
- **Lo que yo pondría después, en este orden** (sin aprobar): 1) un motivo para bajar y un final de la alfa, con notas o grabaciones que se encuentran en los niveles: hoy no hay ningún objeto que cuente algo; 2) una primera expedición guiada: no hay tutorial; 3) que la señal, la que da nombre al juego, haga algo en los niveles; 4) un enemigo o jefe propio de cada tipo de nivel; 5) un estado aparte del sangrado y del tóxico.

### ◐ EST-44 Zonas peligrosas · mejora pedida (fase 221)
- **Solución:** ADR-121. Dos de muestra: `Fuga` (aire tóxico) y `Subestacion` (descargas). **Riesgo:** bajo. **Pruebas:** V · S (`sim.js`, `reparto.js`, `botin.js`) · M.

### ◐ EST-45 Manadas pequeñas · mejora pedida (fase 222)
- **Solución:** `SkornCria` (mismo dibujo, más pequeño) y los encuentros `Manada` (6) y `Ronda_Manada` (5) en seis mapas. No es código nuevo: `Miedo.Vida` = 1 significa «se asusta en cuanto se queda sola». **Riesgo:** en Campo y Bosque puede haber casi 30 enemigos repartidos; medir en EST-12. **Pruebas:** S (`navegacion.js`) · M.

### ◐ EST-46 Días de sol y luz distinta en cada expedición · mejora pedida (fase 223)
- **Solución:** ADR-122. **Pruebas:** V · S · M.

### ◐ EST-47 Multijugador como opción prealfa · decisión del usuario (fase 220)
- **Solución:** ADR-120. **Pruebas:** S (menús con y sin la opción) · M.

### ◐ EST-48 Muebles y botín en su sitio · mejora pedida (fase 224)
- **Solución:** ADR-123. Diez muebles. **Efecto medido:** abrir todo un mapa vale entre un 6 % y un 31 % más que antes (`botin.js`); si sobra, bajar `Reparto.Muebles.Cantidad`. **Pruebas:** V · S (`reparto.js`, `botin.js`) · M.

### ◐ EST-49 Recogida e inventario más listos, atajos y táctil · mejora pedida (fase 225)
- **Solución:** ADR-124. **Pruebas:** S (`sim.js`, `azar.js`) · M.

### ◐ EST-50 Kit inicial, pantalla de partida nueva e introducción · mejora pedida (fases 226 y 227)
- **Solución:** ADR-125. **Pendiente del usuario:** la historia de verdad. **Pruebas:** S (`sim.js`, `guardado.js`) · M.

### ◐ EST-51 Enemigos de zona repetidos con un amigo · fallo encontrado por `azar.js` (fase 226)
- **Causa:** si el amigo ya había traído un enemigo de una zona, al pisarla tú salía otro con el mismo Id. **Solución:** la zona se salta los que ya están. **Pruebas:** S (`sim.js`, semilla 6 del Nivel 1).

### ◐ EST-52 El kit gratis no llegaba · fallo confirmado (fase 228)
- **Causa:** exigía no tener ningún arma y haber extraído. **Solución:** ADR-126. **Pruebas:** S (`sim.js`, `guardado.js`) · M.

### ◐ EST-53 Robots que recargan, se asoman y se impulsan · mejora pedida (fases 229 y 230)
- **Solución:** ADR-127. **Pruebas:** S (`navegacion.js`: tiempo a cubierto, recargas al descubierto y saltos) · M: si se sienten justos solo se sabe jugando.

### ◐ EST-54 Pasos con forma, salidas y muebles · mejora pedida (fases 231 a 233)
- **Solución:** ADR-128 y ADR-129. **Pruebas:** V · S (`mapa.py`, `reparto.js`, `botin.js`) · M.

### ◐ EST-55 Dos montones con el mismo identificador · fallo encontrado por `azar.js` (fase 233)
- **Causa:** si solo cabía una parte de un montón, `lsInv.meter` dejaba el sobrante con el mismo `uid` que la parte guardada. **Solución:** el sobrante recibe uno nuevo. **Pruebas:** S (`sim.js`, semilla 231 del Nivel 0).

### ⏸ EST-56 Nivel especial de túneles de búnker · idea del usuario (24-dic)
- Ahí irían las zonas tóxicas y de descargas, hoy fuera de los mapas. Basta con poner `Fuga` y `Subestacion` en su `Reparto.Interes.Lista` y su línea en `Ajustes.Excepciones`. **Espera:** a que lo pida.

### ◐ EST-57 Los sistemas grandes, en piezas · deuda (fase 234)
- **Problema:** `lsIA` era un solo bloque de 57 mil letras; inventario, objetos, comercio, misiones y reparto iban detrás. Cada cambio obligaba a leerlo todo.
- **Solución:** ADR-130. Van en piezas `lsIA`, `lsInv`, `lsComercio`, `lsMisiones`, `lsReparto`, `lsRed`, `lsArmas`, `lsNivel`, `lsExtraccion`, el inventario y el saqueo. El código se ha movido, no reescrito.
- **Para que no vuelva:** `val/librerias.py` falla si un bloque pasa de 24 mil letras o si a una pieza le falta algo de su núcleo.
- **Acepta:** la misma partida al azar sale igual línea a línea antes y después. **Pruebas:** S (hecho, semillas 262 y 263) · M (jugar con normalidad, sin errores en la consola).
- **Queda:** `sim.js` y `datos.py` siguen siendo archivos grandes; son pruebas, no van en el juego.

### ◐ EST-58 Dos jefes a la vez con un amigo · fallo encontrado por `azar.js` (fase 235)
- **Causa:** `lsEspejos` creaba el jefe del otro jugador aunque aquí siguiera vivo uno distinto (por ejemplo, el de una misión tuya).
- **Solución:** espera a que el primero se retire. **Pruebas:** S (`red.js` y `azar.js`) · M con dos aparatos.

### ◐ EST-59 Levantar a un amigo caído · mejora del multijugador (fase 235)
- **Solución:** ADR-131. Punto 6 de `Docs/29` §3. Quedan cajas y botín compartidos, y viajar juntos por un portal.
- **Pruebas:** S (`red.js`, `azar.js`) · M con dos aparatos (`Docs/12` «Fases 234-235»).

### ◐ EST-60 Material en las tiendas, fabricar comprando y Nivel 1 abierto · pedido por el usuario (fase 236)
- **Solución:** ADR-132. **Pruebas:** S (`sim.js`, `botin.js`) · M (`Docs/12` «Fases 236-237»).
- **Queda:** precios míos, sin confirmar.

### ◐ EST-61 Santuario en un campo y vendedores con dibujo y animaciones · pedido por el usuario (fase 237)
- **Solución:** ADR-133. **Pruebas:** S (`sim.js`, `mapa.py` y camino a cada servicio) · M (`Docs/12` «Fases 236-237»).
- **Queda:** arte definitivo, encima de los PNG de `assets/mundo/santuario` y `assets/vendedores`.

### ◐ EST-62 Santuario como una sala, sin decorados de backrooms · pedido por el usuario (fase 238)
- **Solución:** ADR-133. **Pruebas:** S (`sim.js`, `mapa.py`, `datos.py`) · M (`Docs/12` «Fases 238-240»).

### ◐ EST-63 Con un amigo: cajas compartidas y levantarlo más fácil · pedido por el usuario (fase 239)
- **Solución:** ADR-134. **Pruebas:** S (`red.js`) · M con dos aparatos.

### ◐ EST-64 Comodidad: montar accesorios y reparar todo · pedido por el usuario (fase 240)
- **Solución:** clic derecho en un accesorio, «Montar en el arma»; fila «Reparar todo» en la mesa. 37 rótulos de eventos borrados.
- **Pruebas:** S (`sim.js`) · M (`Docs/12` «Fases 238-240»).
- **Queda (sin aprobar):** ver «Qué falta» abajo.

### ◐ EST-65 Nada atraviesa una pared · pedido por el usuario (fase 241)
- **Solución:** ADR-135. De paso, corregido un golpe cuerpo a cuerpo que creaba una zona de daño por fotograma y podía contar varias veces.
- **Pruebas:** S (`sim.js`, `navegacion.js`) · M (`Docs/12` «Fases 241-245»).

### ◐ EST-66 Pasos centrados, enfoque de salas y cinemáticas · pedido por el usuario (fases 241 y 242)
- **Solución:** los pasos tienen su propia luz centrada (`Portales.<Forma>.Luz`); pasos, salidas e interruptores estaban al 20 % de opacidad. Enfoque con aire para el HUD (`Interiores.<Id>.Aire` y `Sigue`).
- **Pruebas:** S (`sim.js`, `red.js`) y vista dibujada de los pasos · M.

### ◐ EST-67 Mapa con una marca, terminales útiles y mapa compartido · pedido por el usuario (fase 243)
- **Solución:** ADR-135. **Pruebas:** S (`carto.js`, `red.js`) · M; el mapa con dedos y joystick, en un aparato.

### ◐ EST-68 Dar objetos a un amigo · pedido por el usuario (fase 244)
- **Evidencia (leído):** cada juego escribe solo su propio perfil al acabar una expedición; el botín y el almacén ya eran de cada uno.
- **Solución:** ADR-135. **Pruebas:** S (`red.js`) · M con dos aparatos.

### ◐ EST-69 Saqueo y generación · pedido por el usuario (fase 245)
- **Solución:** destello del color de la calidad al descubrir; terminales de espaldas a una pared; parte de las puertas de madera empieza abierta según la semilla.
- **Pruebas:** S (`reparto.js`, `azar.js`) · M.

### ◐ EST-70 Equipar solo al comprar y al coger · pedido por el usuario (fase 246)
- **Evidencia (leído):** solo lo hacían el suelo y el doble clic; la compra y «Tomar» iban siempre a la mochila. **Solución:** ADR-136. **Pruebas:** S (`sim.js`) · M.

### ◐ EST-71 El mapa se descubre en cada expedición y salas más al azar · pedido por el usuario (fase 247)
- **Evidencia (leído):** lo explorado se guardaba en el perfil a propósito (ADR-104). Solo cambiaban 26 y 30 celdas, con seis versiones y siempre en la misma postura. La marca ya era de cada nivel; ahora hay una prueba.
- **Solución:** ADR-136. **Pruebas:** S (`carto.js`, `mapa.py`, `reparto.js`, `sim.js`) · M. Bosque, Campo, Alcantarillas, Comercio y Centro no tienen salas que cambien por dentro.

### ◐ EST-72 El arma decide la vista de un enemigo y miras en más armas · pedido por el usuario (fases 248 y 249)
- **Solución:** ADR-136. **Pruebas:** S (`sim.js`, `navegacion.js`) · M.

### ◐ EST-73 Francotiradores que aciertan · pedido por el usuario (fase 250)
- **Solución:** ADR-137. **Riesgo:** medio: puede ser demasiado; se baja con `Tirador.Predice` o subiendo `Fija`. **Pruebas:** S (`sim.js`) · M.

### ◐ EST-74 Con tres o más, un amigo con el juego congelado se quedaba quieto para siempre en las pantallas de los demás · bug (fase 250)
- **Evidencia:** reproducido en `red.js`: el anfitrión seguía reenviando su último estado. **Solución:** no reenvía a quien lleva `Config.Red.Olvida` s callado; al volver se le ve otra vez. **Pruebas:** S (`red.js`) · M (tres aparatos).

### ◐ EST-75 Láser y disparo del francotirador · pedido por el usuario (fase 251)
- **Problema:** la línea parece apuntar mal y tiros que parecen dar pasan al lado. **Evidencia y causa (leído):** ADR-138.
- **Solución:** ADR-138. **Afecta:** enemigos equipados (`Sis_Enemigos`), pieza Tirador de `lsIA`, `Armas.<X>.Tirador`, `Config.IA.Apunta`.
- **Riesgo:** acierta algo más que antes; se baja con `Tirador.Dispersion` o subiendo `Fija`. **Dep:** ninguna.
- **Acepta:** la bala a 2 px o menos de la línea; recto 7 de cada 10 o más; esquivando 1 de cada 10 o menos; 0,25 s de reacción; sin parpadeo. **Pruebas:** S (`sim.js`, `navegacion.js`, `red.js`, `azar.js`) · M pendiente (`Docs/12` «Fases 250-251»).

#### Plan de evolución (aprobado empezar el 25-dic; cada fila, un PR, y se detalla al empezarla)
| Tarea | Tipo | Solución | Dep. | Acepta |
|---|---|---|---|---|
| ◐ EST-76 Robot francotirador (fase 252) | IA | una variante que guarda distancia, retrocede con línea de visión si te acercas y busca otro sitio al perderte | 75 | retrocede, se recoloca y no dispara fuera de su distancia. **Hecho y simulado:** `navegacion.js` con 8 semillas |
| ◐ EST-77 Unidad pesada con lanzamisiles (fase 252) | IA | misil y explosión propios de robot, con aviso en el suelo; sin francotirador | 76 | nunca lleva francotirador; el impacto se avisa y se esquiva; un misil no quita más de media vida. **Hecho y simulado:** `sim.js` |
| ◐ EST-78 Retirada y curación de robots (fase 253) | IA | pieza de `lsIA`: malherido, se cubre y gasta un curativo suyo | 76 | se cubre, se cura y se le puede cortar. **Hecho y simulado:** `navegacion.js` (se tapa, se cura una vez, un golpe lo corta sin gastarlo) |
| ◐ EST-79 Elegir objetivo (fase 254) | IA | pieza de `lsIA`: puntúa lo que ve u oye; se activa por datos | 78 | ataca a quien le ataca, prioriza al jugador y los demás enemigos no cambian. **Hecho y simulado:** `navegacion.js` (a quién va, no salta de uno a otro, los demás igual) |
| ◐ EST-80 Robot élite: aspecto, equipo y bolsa (fase 255) | IA | enemigo con el equipo del jugador; aparición y recompensa por datos | 79 | sale con equipos distintos y suelta lo que lleva. **Hecho y simulado:** sale con siete equipos y suelta lo que lleva |
| ◐ EST-81 Robot élite: decisiones y equilibrio (fase 255) | IA | cambio de arma por distancia, esquiva, cobertura | 80 | gana a robots normales y pierde contra un jugador cuidadoso. **Hecho y simulado:** `sim.js` (cambio de arma) y duelos uno contra uno (ADR-142) |
| ◐ EST-82 Distancias de los pasos entre niveles (fase 256) | mapas | reglas de `lsReparto` con reintento y, si no, el sitio del editor. Medido: la subida del Nivel 1 está siempre a 324 px de una salida; la vuelta de la ciudad, a 223 px de la entrada | nada | muchas semillas sin pasos cerca de la entrada o de una salida, todos accesibles. **Hecho y simulado:** `reparto.js` comprueba distancias, que se llega, que no hay cajas encima y que al volver sigue en su sitio |
| ◐ EST-83 Animación de sigilo (fase 257) | presentación | dibujo provisional, también quieto | nada | se distingue andando y quieto, y en la pantalla del amigo. **Hecho y simulado:** `sim.js` |
| ◐ EST-84 Animación de curación (fase 257) | presentación | estado ligado a `Curacion.Usando` | nada | dura lo que el objeto y se corta con él. **Hecho y simulado:** `sim.js` (cada objeto la suya, se corta con él) |
| ◐ EST-85 Progreso por mapas (fase 258) | economía | los seis niveles están abiertos desde el principio: contar aquellos de los que ya has extraído (por decidir) | decisión del usuario | una partida nueva no da el mejor tope; las guardadas no pierden nada. **Hecho y simulado:** `sim.js` (abierto no cuenta, extraído sí) y `guardado.js` |
| ◐ EST-86 Comerciante de mercancía aleatoria (fase 258) | economía | en `lsComercio`; existencias en `Perfil`, renovadas al extraer; descuento del 5 al 20 % | 85 | solo cambia al extraer y `botin.js` no encuentra cómo ganar revendiendo. **Hecho y simulado:** `sim.js` (4.500 tandas: categorías, calidad, precio, agotar, renovar) y `guardado.js` |
| ☐ EST-87 Probar el multijugador con dos aparatos | multijugador | ⏸ la hace el usuario | nada | lista de lo que falla de verdad |
| ◐ EST-88 Espera en el Santuario (fase 259) | multijugador | quien vuelve no reentra en la misma expedición | 87 | nadie reentra y el compañero sigue. **Hecho y simulado:** `red.js` (no se repite, se avisa al acabar, cortar lo libera) |
| ◐ EST-89 Espectador (fase 259) | multijugador | la cámara sigue a un compañero; la pérdida se guarda al morir | 88 | mira, no participa y desconectarse no evita la pérdida. **Hecho y simulado:** `red.js` (le sigue, ve sus enemigos, su daño no llega) y `sim.js` (los resultados esperan) |
| ◐ EST-90 Recuperar el equipo inicial (fase 260) | multijugador | solo lo inicial que aún llevabas, con marca permanente de no vendible; ADR antes | 89 y decisión del usuario | cortes y reconexiones sin duplicar ni perder nada. **Hecho y simulado:** `red.js` (solo lo tuyo, una vez, nadie sale, se corta, en solitario), `sim.js` (la marca) y `guardado.js` |
| ◐ EST-91 Mejoras de sincronización (fase 261) | multijugador | una por PR según EST-87 | 87 | cada una con la suya. **Hecho y simulado:** `sim.js` y `red.js`: las balas de un amigo se ven y no hieren; la curación ya se ve (EST-84). Lo tirado al suelo se comparte desde EST-98 |
| ◐ EST-92 Limpieza y documentación del plan (fase 262) | organización | entre otras cosas, `Docs/29` §3 desfasado y «Permiso del Nivel 1» sin función | al final | cada retirada con la prueba de que nadie la usa. **Hecho y simulado:** `Docs/29` §3, `Docs/13` y `Docs/37` al día. No se retira nada: `Mejora_AccesoNivel1` la sigue dando Comunicaciones 3 y está en partidas guardadas |
| ◐ EST-93 Élite como otro jugador (fase 263) | enemigos | entra por otra entrada, saquea, te rastrea, se cubre y se cura; ADR-148 | nada | en los siete mapas aparece lejos y te encuentra. **Hecho y simulado:** `navegacion.js` y duelos (5 de 12) |
| ◐ EST-94 Enemigos que se reponen y se cubren (fase 263) | enemigos | `Config.IA.Repone`, `Tactica.Lateral` | nada | recuperan si les das espacio, sin pasar del 80 %. **Hecho y simulado:** `sim.js` |
| ◐ EST-95 Armas de robot menos rotas (fase 264) | economía | `Loot.Desgaste` y `ValorRoto`; ADR-149 | nada | `botin.js` no encuentra dinero fácil. **Hecho y simulado** |
| ◐ EST-96 Planos que salen (fase 264) | botín | `PlanoSobre`, tablas y sin repetir los sabidos | nada | salen en todos los mapas. **Hecho y simulado:** `botin.js` |
| ◐ EST-97 Edificios por pisos y ciudad grande (fases 265 y 266) | mapas | pieza Pisos, plantilla «Ciudad»; ADR-150 | nada | se sube, te siguen y vuelven. **Hecho y simulado:** `navegacion.js` (cada escalera), `mapa.py`, `reparto.js` |
| ◐ EST-98 Suelo compartido con un amigo (fase 267) | multijugador | pieza Suelo de `lsRed`; ADR-151 | EST-87 | lo coge uno y solo uno. **Hecho y simulado:** `red.js` |
| ◐ EST-99 Élite por módulos (fase 268) | enemigos | energía, cautela, engaño, hasta 3; ADR-152 | nada | rueda y se cubre como un jugador, pelean entre ellos. **Hecho y simulado:** `navegacion.js` y duelos |
| ◐ EST-100 Todo robot suelta lo suyo muy gastado y rueda igual (fase 268) | economía | `Loot`, `ValorRoto`; ADR-152 | nada | **Hecho y simulado:** `datos.py`, `botin.js` |
| ◐ EST-101 Nada encima de nada (fases 269 y 272) | mapas | ocupación común de `lsReparto`; ADR-153 | nada | cero solapes en los siete mapas y montar cuesta la mitad. **Hecho y simulado:** `reparto.js` |
| ◐ EST-102 Táctil sin toques cruzados (fase 270) | táctil | dedo con dueño, botones recolocados; ADR-154 | nada | **Hecho y simulado:** `sim.js`, `datos.py` |
| ◐ EST-103 Luz de cada jugador y menos datos (fase 271) | multijugador | ADR-155 | EST-87 | **Hecho y simulado:** `red.js` |
| ◐ EST-104 Levantar, ver el daño y volver a la partida (fase 274) | multijugador | causa: la opción de levantar nunca salía; ADR-156 | EST-87 | se levanta una vez y por uno; quien vuelve no se duplica. **Hecho y simulado:** `red.js`, `sim.js` |
| ◐ EST-105 Explosiones para todos y robots que huyen (fase 275) | combate, IA | ADR-157 | nada | hiere a cualquiera una vez; todos se apartan. **Hecho y simulado:** `sim.js`, `navegacion.js`, `red.js` |
| ◐ EST-106 Luz que se colaba por las paredes (fase 273) | luz | huecos en puntas y esquinas de las sombras, sombras sin mover en mapas sin fin y luz un fotograma tarde; `Docs/26` §3 | nada | en 72.000 rayos por nivel se cuelan 86, 79 y 41 (antes 5.294, 5.839 y 2.833). **Hecho y simulado:** `sim.js` |
| ◐ EST-107 Portales que se cruzan juntos y se cierran (fase 276) | expedición | `lsViaje`; ADR-158 | EST-87 | cuenta común, se corta, no se repite, se cierra para todos. **Hecho y simulado:** `red.js`, `sim.js` |
| ◐ EST-108 Accesos rápidos por categoría (fase 277) | jugador | pieza Accesos de `lsInv`; ADR-159 | nada | nunca gasta algo que no sirve. **Hecho y simulado:** `sim.js`, `azar.js` |
| ◐ EST-109 Embestida (fase 278) | jugador | `Config.Jugador.Habilidades`; ADR-160 | nada | un golpe por enemigo, sin cruzar paredes. **Hecho y simulado:** `sim.js` |
| ◐ EST-110 Mochilas con contenido y llavero (fase 279) | inventario | zonas de una sola lista; ADR-161 y 162 | nada | nada se pierde ni se duplica, tampoco en partidas viejas. **Hecho y simulado:** `sim.js`, `guardado.js`, `azar.js` |
| ◐ EST-111 «Tu expedición» y encargos por nivel (fase 280) | interfaz | `Misiones.<Id>.Mapa`; ADR-163 | nada | cada nivel enseña los suyos. **Hecho y simulado:** `sim.js`, `datos.py` |
| ◐ EST-112 Robots según su arma (fase 281) | IA | `Config.IA.Posicion`; ADR-164 | nada | corta se acerca tapado, larga guarda distancia. **Hecho y simulado:** `navegacion.js` |
| ◐ EST-113 Sonido de arma rota (fase 282) | sonido | ADR-165 | nada | suena una vez. **Hecho y simulado:** `sim.js` |
| ◐ EST-114 Interfaz táctil que se adapta (fase 283) | táctil | ADR-166 | nada | nada se pisa ni se sale en tres formas de pantalla. **Hecho y simulado:** `sim.js`, `datos.py` |
| ◐ EST-115 El juego se cortaba al acercarse a un vendedor, bug confirmado (fase 284) | interfaz | el aviso de interacción usaba `game` sin declararlo; ninguna prueba llevaba ese objeto. Prueba nueva con el motor real, `val/motor.js` | nada | jugar al azar en las ocho escenas, con ratón y con táctil, sin errores. **Hecho:** `motor.js` (reproduce el fallo con la versión anterior), `librerias.py`. De paso: arma y balas del HUD delante de su panel, el HUD no asoma bajo el inventario, títulos y peso dentro de su sitio |

#### Generador por sectores (27-dic, fases 285 a 289, `Docs/39`, PR #115)

| Tarea | Qué | Estado |
|---|---|---|
| ☑ EST-116 | F1: `planos.py`, ver, medir y comparar planos | **Hecho** |
| ☑ EST-117 | F2: sectores en `backrooms.py` (ADR-167) | **Hecho:** los mapas de antes salen idénticos |
| ☑ EST-118 | F3: formas, conexiones, cobertura y seis estructuras | **Hecho:** 40 semillas por plantilla |
| ◐ EST-119 | F4: reparto por papeles (ADR-168) | **Hecho y simulado:** `reparto.js` |
| ◐ EST-120 | F5: Búnker, Páramo y Base militar (pestaña Pruebas) | **Hecho;** corre en el motor sin ventana. **Falta que el usuario los juegue y los apruebe** (`Docs/12`) |
| ◐ EST-121 | F6: varios planos por mapa (ADR-169), el Búnker con tres | **Hecho;** falta con dos aparatos |
| ☐ EST-122 | Niveles 0 y 1 por sectores | **Bloqueada** hasta aprobar EST-120: tienen retoques a mano (`Docs/historico/38` §2) |
| ◐ EST-123 | Catálogo de estructuras, tiles y contenedores propios, alas y pasillos (ADR-170, `Docs/40`) | **Hecho;** arte provisional, falta jugarlo |
| ◐ EST-124 | Grupos de enemigos por sector (ADR-171) | **Hecho y simulado;** falta jugarlo |
| ◐ EST-125 | Altura simulada: pasarela y loma (ADR-172) | **Prototipo;** falta probar la persecución a mano |

#### Embestida, tiempo, final y equipo rápido (28-dic, fases 293 a 296, `Docs/41`)

| Tarea | Qué | Estado |
|---|---|---|
| ◐ EST-126 | Embestida con el arma, enfriamiento, élite que embiste, arma más baja al agacharse (ADR-173) | **Hecho;** falta jugarlo |
| ◐ EST-127 | Tiempo por mapa y túnel de espera con amigos (ADR-174 y 175) | **Hecho;** faltan los minutos definitivos y dos aparatos |
| ◐ EST-128 | Final al morir: el espacio se rompe (ADR-175) | **Hecho;** falta verlo a mano |
| ✓ EST-129 | Equipo mínimo y equipar rápido (ADR-176) | Sustituido por EST-131 |
| ◐ EST-130 | Colinas de dos alturas en el Páramo (ADR-177) | **Prototipo** para probar |
| ◐ EST-131 | Plantillas de equipar rápido y aviso al salir (ADR-178) | **Hecho (fase 297);** falta jugarlo a mano y un móvil real |
| ✓ EST-132 | Tildes de los textos antiguos y nombres cortos en inglés | **Hecho (fase 297)** |
| ◐ EST-133 | Plantillas: guardado al momento, varios consumibles con su cantidad, guardar lo que llevas y vaciar (ADR-179) | **Hecho (fase 298);** falta jugarlo a mano |
| ◐ EST-134 | Ventanas del HUD: misiones (se pliega), amigos y tiempo; copiar y pegar el código (ADR-179) | **Hecho (fase 298);** falta jugarlo a mano, un móvil real y dos aparatos |
| ◐ EST-135 | Plantillas con los accesorios del arma y nombre propio (ADR-180) | **Hecho (fase 299);** falta jugarlo a mano |
| ◐ EST-136 | Con un amigo, un solo reloj y las mismas salidas (ADR-181) | **Hecho (fase 299);** faltan dos aparatos |
| ◐ EST-137 | Comparar el objeto que elijas; en móvil, mantener abre las opciones aunque el dedo tiemble | **Hecho (fase 299);** falta un móvil real |
| ◐ EST-138 | Director de Expedición: ritmo y 20 acontecimientos por datos (ADR-182, `Docs/42`) | **Hecho (fase 300);** falta jugarlo a mano |
| ☐ EST-139 | Decidir la renovación de mapas con la clasificación de `Docs/42` §6 | Espera a que el usuario juegue y elija. No borrar nada antes |
| ◐ EST-140 | Que lo que decide el Director se vea también en la pantalla del amigo (ADR-184) | **Hecho (fase 301):** luces, sonidos, avisos, señales y cajas. Falta probarlo con dos aparatos |
| ◐ EST-141 | Selector con «Sectores» (vacía, para los mapas definitivos) y «Pruebas» (los diez de ahora); tiendas sin depender de qué mapas están abiertos (ADR-183) | **Hecho (fase 301);** falta verlo a mano |
| ◐ EST-142 | Pulido: idioma del aparato la primera vez, botones táctiles y avisos de fuga sin traducir, `lsMapaPanel` en piezas, documentos cerrados al histórico | **Hecho (fase 301)** |

#### Auditoría general (1-ene)

Medido en el motor real sin ventana: toda la lógica cuesta 2-5 ms por fotograma (hay 16), el inventario abierto incluido. No hay nada que optimizar ahí; falta la tarjeta gráfica y un móvil real (EST-12). Ningún recurso suelto, objeto sin uso ni bloque apagado. Descarga: 15 MB de sonidos sin comprimir de los 20 de recursos.

| Tarea | Qué | Estado |
|---|---|---|
| ✓ EST-143 | Limpieza: fondo del menú de 2,4 a 0,5 MB, logos sin pérdida, `10` al histórico, `09` al día, todas las pruebas con una orden (`val/todo.py`) y ADR-185 | **Hecho** |
| ◐ EST-144 | Editor de contenido: `Herramientas/editor.html`, una página que abre el proyecto y enseña objetos, armas, enemigos, botín, recetas, grupos y vendedores como tablas, con avisos (ADR-186) | **Hecho;** lo guardado pasa los validadores y corre en el motor. Falta usarlo en el PC del usuario |
| ☐ EST-145 | Antes de publicar: quitar la tecla T del Santuario (10 000 créditos **por fotograma**), nombre de paquete `com.example.gamename`, versión, iconos, `playableDevices` y sonidos comprimidos (bucles sin corte: probar de oído) | Antes de la alfa |
| ☐ EST-146 | Retirar los mapas de Pruebas que no sigan cuando haya definitivos: cada escena son unos 2 MB de código exportado | Espera a los mapas de Sectores |

#### Qué falta (propuesta, fase 240)
1. Medir en GDevelop (EST-12): sin eso no se optimiza más.
2. Primera expedición guiada y un motivo para volver (EST-43).
3. Misiones encadenadas por vendedor, con premio que abra cosas en su tienda.
4. Mejoras de la base que se noten en la sala (cambiar el dibujo ya existe; falta que den algo nuevo que hacer).
5. Lo tirado al suelo compartido y repartir por un solo juego, si el multijugador pasa de prueba.

## P3 — Rendimiento

### ⏸ EST-12 Medir en GDevelop (P0.3) · rendimiento
- **Problema:** no hay ninguna medida del motor. Candidatos, sin confirmar: los 13 `ForEach` de `Sis_Enemigos`, el filtro de tele y la luz.
- **Solución:** pasos 23 a 25 del recorrido corto. Nada se optimiza antes. **Acepta:** FPS y los tres costes mayores de cada escena. **Pruebas:** M (usuario).

### ◐ EST-20 Mapas grandes · rendimiento (fase 195)
- **Evidencia:** simulado con un mapa nueve veces mayor; cifras en ADR-109. **Solución:** luces y sombras solo cerca de la cámara y reparto en una pasada. **Riesgo:** medio: si algo se ve aparecer en el borde, subir `LEJOS` en `lsNivel`.
- **Acepta:** no se ve nacer ninguna luz ni sombra, y va igual o mejor. **Pruebas:** S (mismo mapa con la misma semilla) · M.

## P4 — Organización y herramientas

### ☑ EST-21 Limpieza de lo que no se usa · deuda (fase 196)
- **Solución:** fuera cuatro recursos con su archivo, una variable, un evento vacío y tres trozos de código muerto. `val/datos.py` avisa si un recurso deja de usarse. **Pruebas:** V · S.

### ◐ EST-22 Los ataques de jefe, aparte de la IA · deuda (fase 197)
- **Evidencia:** `lsIA` era el bloque mayor (607 líneas) y cada jefe nuevo lo haría crecer. **Solución:** `lsPatrones`, en el bloque siguiente; el código es el mismo. **Riesgo:** bajo. **Pruebas:** S (`navegacion.js`, jefe entero) · M (pelear con el Capataz).
- **Revisado y sin tocar:** `lsInv`, `lsMisiones`, `lsComercio`, `lsArmas`, `lsReparto` y `Sis_Contenedores` son grandes, pero crecen por datos. Se parten solo si un tipo nuevo obliga a escribir código en ellos (por ejemplo, un tipo de punto de interés en `lsReparto`).

### ☑ EST-27 Saber qué se puede llevar a otro juego · organización (fase 201)
- **Solución:** `Herramientas/piezas.py` lo calcula del proyecto (bloque, librerías obligatorias y opcionales, datos, variables y objetos). `val/librerias.py` falla si dos librerías se necesitan a la vez. **Resultado:** ninguna lo hace; 10 no necesitan nada y 21 más, solo una (casi siempre `lsDatos`). **Límite:** mira el texto, no lo ejecuta fuera del juego. **Pruebas:** V.

### ☐ EST-28 Separar en `Expedicion` lo del mundo y lo del jugador · deuda, antes de la red
- **Desde la fase 218** ya no lo piden los enemigos (ADR-117), solo compartir cajas y botín.
- **Evidencia:** `Docs/29` §3 punto 2. Hoy no molesta a un jugador; con red obliga a tocar guardado, resultados y todo lo que lee la run. **Solución:** solo si se decide hacer multijugador, y como primer paso. **Riesgo:** alto.

### ☑ EST-13 Probar las herramientas de contenido con un comando · deuda (fase 190)
- **Evidencia:** el 23-dic `nuevo_item`, `nuevo_arma`, `nuevo_enemigo` (Skorn y robot), `nueva_puerta`, `nuevo_tema` y `nuevo_mapa` pasaron en una copia los cuatro validadores. Se comprobó a mano: nada avisa si un cambio de datos rompe una de ellas.
- **Solución:** `val/herramientas.py` crea uno de cada en una carpeta temporal, pasa los cuatro validadores y comprueba que repetir la orden se niega. Tarda unos 10 s. **Riesgo:** nulo para el juego. **Pruebas:** con dos herramientas rotas a propósito, falla y las nombra.

### ☐ EST-14 Limpieza de ramas en GitHub · organización, necesita permiso
- **Evidencia:** 62 ramas ya están enteras en `main`. Otras 13 tienen un commit que no está tal cual: 11 parecen fases que entraron por otra vía (sin comprobar una a una) y dos guardan commits propios del usuario (`j0-correcciones`, `project-thread-ebctr1`), que no se tocan. **Riesgo:** borrar no se deshace fácil: solo con su permiso.

## P5 — Guías

### ☐ EST-15 Guía central de contenido · documentación
- **Evidencia:** `GUIA_CONTENIDO.md` ya dice dónde va cada cosa, y `13` los contratos y el orden de arranque. Falta el paso a paso de cada tipo de contenido, cómo probarlo y los errores comunes.
- **Solución:** completar `GUIA_CONTENIDO.md`, sin documento nuevo. **Dep:** P0 cerrado y EST-13. **Acepta:** una sesión nueva añade un arma, un enemigo, un patrón de jefe y un mapa siguiéndola, sin leer código.

### ☐ EST-16 Adelgazar `Docs/12` · documentación
- **Evidencia:** más de 1190 líneas con el detalle de cada fase; solo el recorrido corto es imprescindible. **Solución:** al pasar EST-04, archivar en `historico/` lo que ya se haya visto. **Dep:** EST-04.

## Revisado y sin tarea
- Variables repetidas en los nueve enemigos: GDevelop lo exige; `val/enemigos.py` avisa si difieren.
- Abrir una caja o el mapa (M) no para el juego: es una decisión (ADR-037 y ADR-104), no el fallo de EST-01.
- Cerrar el juego a mitad de una expedición pierde lo llevado: regla de riesgo del juego.

## Decisiones aprobadas que siguen valiendo (usuario, 23-dic-2026)
(Lo cartografiado se conservaba al morir hasta la fase 247, ADR-136); (el mapa abierto se cerraba al moverse hasta la fase 243, ADR-135); excepciones de rareza de ADR-099 con la recompensa dorada de `Mis_Capataz`; la Unidad pesada deja su arma inservible; las tiendas venden hasta el tope del nivel más alto abierto. **Fuera:** minimapa permanente, aviso de sector en el HUD, más armas o jefes, otro generador de mapas y cambiar la navegación.
