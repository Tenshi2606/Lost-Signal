# 21 — Navegación de enemigos: regresión de los pasillos, `lsNav` y laboratorio

Fases 99 y 100 (22-dic-2026), ADR-039. Etiquetas: **[H]** leído en el código de GDevelop 5.6.289 (el Pathfinding es idéntico en 5.7.290, la versión con la que se abre ahora el proyecto) o en el JSON · **[M]** medido con un modelo propio, sin motor · **[NV]** no verificable sin GDevelop. **Nada de esto está probado en GDevelop: la corrección no está cerrada hasta pasar `Docs/12`.**

## 0. Fase 101: la causa que faltaba (22-dic)
Tras probar en GDevelop, los Skorn seguían sin pasar. **En el motor, `getAABB()` de un objeto sin girar devuelve el fotograma entero, no la máscara** (`runtimeobject.ts`, `updateAABB`) [H]. `lsNav` medía con él, así que la huella era la del dibujo. El modelo y `sim.js` hacían que `getAABB` devolviera la máscara, y por eso daban 15/15: el resultado anterior no valía. Ahora `lsNav.cuerpo` usa `getHitBoxes()` y el modelo imita al motor (con el código anterior da 11/15; con el nuevo, 15/15).

## 1. Cómo trabaja el Pathfinding [H]
- Busca con A\* en celdas (16 px). En cada celda comprueba si cabe la **caja entera del fotograma** (32×32 × escala), no la máscara de colisión ni solo el centro. A esa caja le suma `extraBorder`, un único número igual para los 4 lados, que puede ser negativo.
- **Tilemap:** es un solo obstáculo, pero la prueba solo mira los tiles que toca la caja: exacto. **Objeto suelto** (`Contenedor`): bloquea toda celda en la que la caja del enemigo se solape con la caja de la caja. Las dos pruebas son del mismo tamaño; lo que cambia es que una caja no está alineada a los tiles.
- `gridOffset` decide dónde caen las celdas. Con un cuerpo de casi un tile, un pasillo de un tile solo existe si alguna celda cae justo centrada.
- El suavizado no mira obstáculos (por eso está a 0). La separación de los eventos mueve al objeto después de que la ruta lo coloque.
- Si no hay ruta, el objeto **sigue la anterior** hasta el final.

## 2. Causa de la regresión
| # | Causa | Afecta a |
|---|---|---|
| 1 | La caja (fotograma) es mucho mayor que el cuerpo: 42 px frente a 17×27 en el bruto. Un hueco por el que cabe se da por cerrado. [H] | Bruto, Capataz, Alfa |
| 2 | La fase 97 alineaba la rejilla una vez, al aparecer. El dibujo del Vástago no está centrado: al girar, su caja se mueve 10 px y la rejilla queda mal. [H] | Vástago |
| 3 | La alineación era al píxel, sin holgura. Con escalas no enteras, un redondeo de 10⁻¹⁴ px mete la caja en el muro: falla el 7–15 % de las rutas por un pasillo de un tile. [M] | Acechador |
| 4 | Destino pegado a la pared (jugador arrimado a un lado del pasillo): se retrocedía en línea hacia el enemigo sin salir de la pared. Y el hueco alrededor del jugador podía caer al otro lado del muro. [H] | Todos |
| 5 | Una caja (16 px) dentro de un pasillo de un tile deja 20 px. Antes la atravesaban; desde la fase 97 es sólida y ahí **no cabe** un Skorn (21 px de alto). Es lo correcto: hay que rodear. No hay ninguna caja así en Gasolinera ni en la Mina; sí en el cuarto CERRADO de `Prueba_IA`, puesta a propósito. [M] | Todos |

La misma prueba (15 salas, §5) con la IA de la fase 97: 8 de 15 bien; Vástago, bruto y parte del grupo no pasaban [M].

## 3. Solución: la huella sale del cuerpo real
`lsNav.huella` lee la máscara de colisión × escala × giro y ajusta el comportamiento **de esa instancia**:
- rejilla con el **centro de la máscara en el centro del tile** (vale para cualquier ancho y deja holgura a los dos lados);
- los **4 márgenes del cuerpo**, medidos desde el origen del objeto, con medio píxel de holgura por los redondeos.

Un enemigo nuevo no configura nada. `val/enemigos.py` imprime por dónde cabe cada uno.
El motor solo comprueba los extremos de cada paso. Si un paso diagonal roza una esquina (muro o caja) más de 1 px, `lsNav.corta` pide la misma ruta en ángulo recto.

### Función interna: qué se usa y qué pasa si desaparece
El Pathfinding solo ofrece un margen, igual para los 4 lados; con dibujos de cuerpo descentrado eso dejaba pisar cajas hasta 12 px. El usuario eligió (22-dic) dar los 4 exactos con `pf._searchContext.setObjectSize`, que es interno de GDevelop [H: igual en 5.6.289 y 5.7.290]. Se sustituye por instancia; no se toca el motor ni otros objetos.
- **Si no existe**, `lsNav.aproxima` usa solo funciones públicas: vale contra muros y puede pisar algo una caja.
- **Al actualizar GDevelop:** previsualizar `Prueba_IA`. El resumen de la consola dice «Margenes exactos» o «APROXIMADOS». Si dice exactos pero alguna sala falla, revisar `setObjectSize` (izquierda, arriba, derecha, abajo).
- **Límite que queda:** el motor busca cajas hasta 32 px del origen del objeto. Un cuerpo que pase de ahí podría pisarlas; `val/enemigos.py` avisa (hoy ninguno).

Descartado: redibujar los fotogramas (arte por cada enemigo) y un A\* propio (duplica el motor).

## 4. Responsabilidades
| Parte | Dónde | Qué hace |
|---|---|---|
| Obstáculos | `lsNav.huella/choca/celda/destino/corta` | Sólido = todo objeto con «Obstáculo de pathfinding». Dónde cabe este cuerpo |
| Navegación | `lsNav.ir/falla/parar/olvidar` | Pedir, reutilizar, renovar y cancelar rutas. Único sitio con `moveTo` |
| Movimiento | el comportamiento Pathfinding; `lsNav.avanza` lo vigila | Atascos (3 seguidos = imposible) y rutas cortadas por algo que aparece |
| Separación | `lsNav.ocupada/freno` | Nadie elige un sitio ya reservado; el de detrás afloja (`Config.IA.FrenoCola`). No empuja nunca; de frente se cruzan, así que no hay bloqueo mutuo |
| Percepción | `lsIA.percibir/oir/ruido` | Ver, oír, avisos |
| Comportamiento | `lsIA.ESTADOS/PERFILES` | A dónde ir |

| Caso | Respuesta |
|---|---|
| Destino dentro de algo sólido u ocupado | La celda libre más cercana (hasta 3), del mismo lado del muro |
| Sin ruta | Para y cancela la vieja; reintenta a los `Repath × RepathFallo` s; a los `MaxFallos` cambia de plan |
| El objetivo se mueve menos de `Umbral` | Reutiliza la ruta |
| Aparece una caja en los dos pasos siguientes | Frena antes de entrar y pide otra |
| No avanza `Atascado` s | Otra ruta; a la tercera lo da por imposible |
| Sin cupo en el fotograma | Lo pide en el siguiente |

## 5. Laboratorio (`Prueba_IA`)
Previsualizar la escena: 15 salas (debajo de la zona antigua) se prueban solas. Resultado encima de cada sala y tabla en la consola: ruta, llegan, muro (px que lo aparta de su ruta), caja (px dentro de una caja), tirones, parado, rutas pedidas y segundos. Sala nueva = un dibujo en `SALAS` de `Herramientas/prueba_ia.py`.
`node Herramientas/val/navegacion.js` corre el mismo código sobre un modelo propio del motor (escrito a partir de su código; no es el motor).

Resultado del modelo [M]: 15 de 15 a 60, 30 y 20 fps, y también con `--publica` (como si faltara la función interna). 1 ruta por enemigo, 2 si cambia el destino o se corta. El coste real se mide en GDevelop [NV].

## 6. Eventos (fase 100)
`Sis_Enemigos` pasa de grupos anidados a 11 planos `Sis_Enemigos_<Qué hace>`, **en el mismo orden de ejecución** (el guion lo comprueba): DanoRecibido, Aparecer, AtaqueMelee, Animacion, Muerte, Navegacion, IA, AtaqueDistancia, Colisiones, Preparar, BalasJugador. Fuera: el evento `Mapa.Temp.UltimaPosX/Y` y el temporizador `ActualizarPath` (nadie los leía). Los demás externos no se han tocado.

## 7. Robots armados (siguiente paso, sin implementar)
Nada de lo de arriba depende de que el enemigo sea un Skorn: vale cualquier objeto del grupo `Enemys` con datos. Para robots como el jugador, reutilizando lo que hay:

| Hace falta | Ya existe | Falta |
|---|---|---|
| Moverse y pensar | `lsNav`, `lsIA`, `PERFILES` | Estados propios: cubrirse, recargar |
| Usar armas del jugador | `DatosGame.Armas`, `lsInv.statsArma`, `IA.Ataca` | `Basico.TipoAtaque: "arma"` + `Arma: <Id>`; un grupo `Sis_Enemigos_AtaqueArma` que lea esos datos. El disparo del jugador está atado a `Player` y `ArmaActual`: hay que separar «quién dispara» |
| Soltar botín | `TablaLoot`, objeto `Cuerpo` | Que el cuerpo lleve además el arma y las piezas que usaba |
| Integridad, piezas y barra | `lsRobot.modulos` y la barra del HUD, solo para el jugador | Admitir otro dueño |
