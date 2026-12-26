# 20 — IA de enemigos (P5): hallazgos, arquitectura y lo implementado

> Fase 108: donde este documento diga `Basico`, `Deteccion`, `Patrulla` o `Dano` directamente bajo `Enemigos.<X>`, hoy es `Stats/Config/Combate/IA` (`Docs/22` §2). `Prueba_IA` ya no existe.

Estado: **implementado en las fases 97 y 98 (22-dic-2026), ADR-038 aceptada. Sin probar en GDevelop** (tabla en `Docs/12`). §0 es lo que hay; §1–§8 son el análisis y la propuesta del 21-dic, tal como se aprobó. Etiquetas: **[H]** hecho comprobado (leído en el JSON o en el código fuente de GDevelop 5.6.289) · **[M]** medido sin motor (script sobre el JSON) · **[Hip]** hipótesis · **[NV]** no verificable sin ejecutar GDevelop.

## 0. Lo implementado

> Desde la fase 99 la navegación vive en `lsNav` y sigue el tamaño real de cada enemigo: `Docs/21` manda sobre lo que diga este documento de rutas, rejilla y destinos. `lsIA` es v2.

**Dónde:** librería `lsIA` v1 (Sis_Enemigos, bloque «IA de enemigos»; contrato en `Docs/13`). Un solo bucle para todos los enemigos: `paso → pensar → percibir → ESTADOS[estado] → ir`.

```
guardia ──te ve──▶ alerta ──Reaccion s──▶ persigue ◀──te ve── busca ──Olvido s──▶ vuelve ──▶ guardia
   └──oye / le avisan──▶ investiga ──no hay nadie, Olvido s────────────────────────▲
 (un golpe, o tenerte a menos de Config.IA.Reengancha fuera de guardia, pasa a persigue; Perder pasa a vuelve; Correa solo si no te ve y no está herido; fase 133, Docs/30 §4)
```

| Quiero… | Dónde |
|---|---|
| Enemigo que reacciona más tarde / rastrea más / llama a otros | `Enemigos.<X>.IA.Deteccion` `Reaccion` (s), `Busqueda` (px), `Avisa` (px, 0 = no) |
| Que varios que te buscan se separen más o menos (fase 183) | `Config.IA.Rincon` px |
| Torreta | `IA.Movimiento: "fijo"` |
| Patrulla por puntos | en el mapa, `PuntoPatrulla` con `Ruta` y `Orden`; en la instancia del enemigo, `Colocacion.Ruta` = ese nombre. Va en bucle y usa `Patrulla.Espera/Velocidad` |
| Robot más prudente o más agresivo | `Enemigos.<X>.IA.Tactica` (`Docs/22` §4) |
| Patrulla al azar | `Patrulla.Radio` (0 = quieto en su puesto) |
| Que algo haga ruido | `Explosiones.<Id>.Ruido`, o en JS `lsIA.ruido(scene, x, y, nivel)` |
| Que un objeto estorbe a los enemigos | darle el comportamiento «Obstáculo de pathfinding» en GDevelop. `lsIA` lo reconoce solo |
| Jefe o enemigo especial | entrada en `lsIA.PERFILES` con **solo** los estados que cambian, y `Perfil` en `Jefes.<Id>` o `Enemigos.<X>`. Hoy existen `comun` y `jefe` (patrones, fase 185) |
| Coste | `Config.IA`: `Tick`, `TickLejos`, `DistActiva` (px), `Umbral` (px que se mueve el objetivo antes de pedir otra ruta), `MaxRutasFrame` |

**Papel de cada tipo (fase 184).** Un enemigo nuevo tiene que caber en una fila distinta; todo son datos de `Enemigos.<X>`.

| Tipo | Se le reconoce porque | Cómo se responde |
|---|---|---|
| Skorn | va en grupo y te rodea (`Flanquea`); herido y solo, huye y vuelve con otro (`Miedo`) | un pasillo, o matar primero al de frente |
| Skorn cría | manada de cinco o seis, rápida y muy débil; la que se queda sola huye una vez (`Miedo.Vida` 1) | escopeta, granada o un pasillo |
| Acechador | no entra mientras le apuntas y ataca donde no miras (`Acecha`); llama a otros | mirarlo y matarlo antes de que se lance |
| Bruto | va recto, rompe puertas, embiste de lejos y golpea fuerte con mucho aviso | rodar en el golpe; que choque contra un muro (se aturde) |
| Vástago | casi no ve, oye bien, es lento y pega más que nadie | sigilo, o distancia |
| Guardia | aguanta su sitio, tiro a tiro, y se cubre pronto | rodearlo o acercarse mientras recarga |
| Asalto | se asoma, suelta una ráfaga y se tapa (`Tactica.Asoma`); te busca el lado, granadas si te escondes; llama a otros | no quedarse quieto |
| Escopeta | viene de frente en zigzag y casi no se cubre | mantenerlo lejos |
| Relámpago (`RobotVeloz`, fase 230) | amarillo, muy rápido y frágil; se impulsa de lado cada poco y dispara subfusil | esperar a que acabe el impulso; escopeta |
| Cazador (`RobotCazador`, fase 230) | morado, se impulsa hacia ti y remata con escopeta | rodar cuando salta y castigar la recarga |
| Francotirador (`RobotTirador`, fase 252) | verde; dispara de lejos con aviso, se aparta si te acercas y, al perderte, vigila el sitio en vez de buscarte | cambiar de rumbo cuando la línea engorda; llegar tapado |
| Robot élite (`RobotElite`, fase 255) | tu silueta en gris con bufanda roja; rueda, cambia de arma según la distancia, se tapa para curarse y pelea con todos; desde la fase 263 tiene tu vida, entra a saquear y te rastrea | no dejarle curarse; aprovechar cuando pelea con otros |
| Unidad pesada | lenta, solo lanzamisiles: marca en el suelo dónde va a caer; no se cubre hasta estar grave | salir del círculo, o un muro entre medias |
| Explorador | no ataca: avisa y huye | derribarlo antes del aviso |

**Navegación (causas de §2.2, corregidas):**
- `Contenedor` es obstáculo y la separación es solo contra `Colisiones`: la ruta ya no cruza cajas y nada pelea con ella.
- `smoothingMaxCellGap` 1 → **0**. El Pathfinding solo pisa celdas donde cabe el fotograma entero; en diagonal invade como mucho 8 px y la máscara deja 9-10 px a los lados, así que no llega a tocar el muro (cálculo, no medido en el motor). A cambio la ruta va en 8 direcciones; si se ve rígida, probar 0,5.
- La rejilla se alinea con la caja de cada enemigo (`setGridOffset`): cabe por un paso de 1 tile si su fotograma mide 32 px.
- Sin ruta: se para, reintenta cada `Repath × RepathFallo` y tras `MaxFallos` cambia de plan. Si no puede volver a su puesto, el sitio donde está pasa a serlo. **Nunca se teletransporta.**
- La patrulla y el rastreo solo eligen puntos donde cabe y con línea libre: esas rutas son cortas y no agotan el A\*.

**Diferencias con la propuesta:** `Busqueda` es un número (px) y el tiempo es `Olvido`, que ahora cuenta desde que llega al último sitio donde te vio; el ruido de una explosión va en `Explosiones.<Id>.Ruido`, no en `Config.Ruido`; las 6 fases se hicieron de una vez (petición del usuario).

**Cambia al jugar:** los enemigos dudan 0,1–0,4 s al verte; oírte ya no cuenta como combate hasta que te ven; el acechador avisa a los que están a 220 px; no pegan a través de paredes; una granada atrae a los que la oyen.

**Comprobado sin motor:** `sim.js` (transiciones, ataque, destinos, fallo de ruta, atasco, cupo, patrullas, ruidos, aviso, torreta, perfil, reciclado) y `val/mapa.py` (con las cajas como obstáculo, ningún enemigo, spawner ni jefe de Gasolinera y Mina queda aislado). **No comprobado:** nada en GDevelop; ni el temblor en esquinas ni el coste real.

**Fase 263 (ADR-148).** Pieza Incursion: el élite entra por otra entrada, va de caja en caja (`Tramo` px como mucho entre una y otra, `Registra` s en cada una) y cada `Pista.Cada` s le llega una zona donde podrías estar, con `Pista.Error` px de error. Todos se reponen con `Config.IA.Repone` cuando los dejas en paz. **Fase 265:** `ir` cruza escaleras; `c.tras` es la que te vio coger.

**Fase 268 (ADR-152).** Módulos por datos, sirven a cualquier enemigo:
- `IA.Energia` {Max, Regen, Retardo, Rodar (coste), Reserva (lo que guarda para rodar), Inmune, Correr {Velocidad, Gasto}, Agachado}: sin ella, rodar solo espera `Esquiva.Cada`.
- `IA.Cautela` {Distancia, Mira, Cada, Sigilo}: cruza rodando la esquina que tú vigilas, rueda antes de tu disparo si ya le estabas apuntando y llega agachado a menos de `Sigilo` px.
- `IA.Engano` {Chance, Cada, Distancia, Dura, Gesto, Vida, Perdona}: se agacha y se levanta para que te confíes; `Perdona` es cuántos disparos aguanta antes de ir a matar.
- `Esquiva.Siempre` y `.Cubre`: rueda siempre que puede y hacia algo que lo tape. `Incursion.Pista.Presas`: cuántas de sus pistas llevan a otros enemigos y no a ti.

**Fase 275 (ADR-157).** Pieza Explosivos: todos se apartan de una granada. `Config.IA.Granada` vale para todos; `Enemigos.<X>.IA.Granada` lo cambia campo a campo (el élite reconoce las suyas y no se mete en un callejón).

**Fase 281 (ADR-164).** Pieza Posicion: la distancia y la táctica salen del arma. `Config.IA.Posicion` = lista de perfiles {Nombre, Hasta (px de alcance útil), Distancia {Ataque, Suelo, Tope, Preferida, Minima}, Tactica, IA}. Un robot solo escribe lo que le hace distinto. `Tactica.Aborda` {Radio, Avance, Cada, Velocidad}: ir de cobertura en cobertura. `Tactica.Retrocede` {Desde, Velocidad, Salidas}: correr hacia atrás disparando sin meterse en un callejón.

## 1. Qué había (antes de la fase 97)

| Pieza | Dónde | Qué hace | Veredicto |
|---|---|---|---|
| IA común | JS «IA enemigos (deteccion y movimiento)» en Sis_Enemigos (ia_enemigos) | **Ya es una IA central** para los 5 tipos: percepción (cono, cerca, oído, línea sin muros), estados `guardia → persigue → busca → vuelve`, patrulla aleatoria por radio, correa, puestos alrededor del jugador, `moveTo` con temporizador, destino que cabe, atascado | **Reutilizar.** Se parte en módulos, no se reescribe |
| Datos | `DatosGame.Enemigos.<X>.{Basico, Deteccion, Patrulla, Dano, Disparo}`, `Config.IA`, `Config.Ruido`, `Jefes` | Todo por datos; 5 enemigos | Reutilizar; añadir pocos campos (§4) |
| `lsEnemigos` v8 | Sis_Enemigos | `preparar` (inicializa `IA.*`), `danar`, `despejado` (línea sin muros), `nombres` | Reutilizar tal cual |
| Ataque cuerpo a cuerpo | eventos «Sis_Enemigos_AtaqueMelee» (`HitboxEnemys`, temporizador `EstadoAtaque`) | Ataca si `Encombate = 1` y distancia ≤ `RangoAtaque` | Reutilizar; la decisión de atacar pasa a la IA (§3 F4) |
| Ataque a distancia | JS ataque_distancia | Dispara si `IA.Estado = persigue` y `SinVer = 0` | Reutilizar; igual |
| Estado de combate | `lsCombate` (lee `Estado.Encombate`) | | Sin cambios |
| Animación | `lsAnim.enemigo` (lee `getSpeed()` del Pathfinding y `EstadoAtaque`) | | Sin cambios |
| Persistencia | mapa_estado.js: `Vivos {X, Y, Vida, Tipo}`, `Muertos`. **El estado de IA no se guarda**: al volver, guardia (spawn_zona escribe `busca`) | | Sin cambios: la IA nueva tampoco guarda nada |
| Jefes | jefes.js: mismo objeto, fases que cambian velocidad/daño/cadencia | | Gancho de perfil especial (§3), sin IA de jefe ahora |

Consumidores de `IA.*` fuera de la IA [H]: ataque_distancia (`IA.Estado`, `IA.SinVer`), spawn_zona (escribe `busca`, `UltX/UltY`, `Mirada`), mapa_estado y jefes.js (`VidaVista`), `lsEnemigos.preparar` (inicializa todo). `Estado.Encombate` lo leen los eventos de melee y `lsCombate`. **Estos nombres se mantienen.**

## 2. Navegación: qué hace de verdad el Pathfinding 5.6.289

Fuente leída: `Extensions/PathfindingBehavior/pathfindingruntimebehavior.ts`, `PathTools.ts` y `pathfindingobstacleruntimebehavior.ts` en la etiqueta `v5.6.289` (la misma que `gdVersion`), y la página de la wiki.

- **Rejilla y A\*** [H]: `moveTo` redondea origen y destino a la rejilla (`cellWidth/Height`, aquí 16 px) y hace A\* con 8 vecinos (diagonal coste 1,414). Coste por celda = 1 sin obstáculo, −1 si toca un obstáculo `impassable`, o suma de `cost` si no lo es.
- **Qué cuenta como obstáculo** [H]: solo objetos con el comportamiento *Obstacle for pathfinding*. Para cada celda se prueba **la caja entera del objeto que se mueve** (`getWidth/getHeight` y el origen, + `extraBorder`) contra `getHitBoxesAround` del obstáculo. Un tilemap con ese comportamiento funciona: usa las máscaras de sus tiles. Hoy lo tiene **solo `Colisiones`** en los 3 mapas (impassable). La wiki confirma que hay que añadirlo a mano.
- **Caja del enemigo** [H]: la caja es el fotograma (32×32, origen 16,18 en Skorn), **no** su máscara de colisión (13×21). Con `Escala` 1,3 (SkornBruto) la caja crece a ~42×42.
- **Movimiento** [H]: cada fotograma, **antes de los eventos**, el comportamiento coloca al objeto con `setX/setY` sobre el segmento del camino (interpolación). **No hay colisión**: cualquier empuje externo se pisa en el siguiente fotograma.
- **Suavizado** [H]: con diagonales y `smoothingMaxCellGap = 1` se quitan puntos que se desvían ≤ 16 px de la línea (cuerda). **No comprueba obstáculos**: puede recortar esquinas hasta 16 px.
- **Si no hay ruta** [H]: `pathFound()` = false pero **el camino anterior sigue activo**: el enemigo sigue andando por la ruta vieja.
- **Mismo destino que origen** [H]: si origen y destino caen en la misma celda, el camino es una recta de dos puntos sin mirar obstáculos.
- **Coste** [H]: el A\* para tras `distancia_recta_en_celdas × 50` celdas y escribe `No path was found after covering N cells`. Cada celda nueva consulta el RBush de obstáculos y las cajas de tiles cercanas. Una búsqueda fallida es lo más caro que puede hacer el comportamiento.
- **Obstáculos que se mueven** [H]: el RBush se actualiza solo; un camino ya calculado **no** se recalcula si un obstáculo cambia.
- **Recalcular** [H, wiki]: `moveTo` cada fotograma es "muy exigente"; pedirlo una vez o con temporizador. La IA ya lo hace (`Config.IA.Repath` 0,5 s ± 20 %).

### 2.1 Causa del aviso `No path was found after covering 360.55 cells`
- 360,555 = 50 × 7,211 [H] → la distancia en línea recta era √52 ≈ 7,2 celdas ≈ **115 px**.
- Los dos mapas son **una sola región conectada** para la caja de 32×32 (Gasolinera 3436 celdas, Mina 8522; ningún enemigo ni spawner empieza fuera) [M]. `cabe()` ya descarta los destinos dentro de un muro.
- Por tanto la causa más probable [Hip] es **un destino cercano en línea recta pero detrás de una pared, con rodeo largo**: el límite (360 celdas) se agota antes de encontrar la vuelta. Encaja con la patrulla (punto al azar a 36–120 px de su puesto, solo se mira que el centro no sea muro) y con perseguir a un jugador al otro lado de una pared. En `persigue` el aviso puede salir dos veces por intento (`ir(tx)` y luego `ir(px, py)`).

### 2.2 Causa del tirón y el «teletransporte» en esquinas
1. **Pelea entre el Pathfinding y `SeparateFromObjects(Enemys, Solidos)`** [H]. `Solidos` incluye `Contenedor` (12 en cada mapa), que **no es obstáculo de pathfinding**. El A\* traza la ruta a través de la caja, el evento separa al enemigo y en el siguiente fotograma el comportamiento lo vuelve a poner sobre su línea. Resultado [Hip, muy probable]: temblor y saltos de varios px junto a cajas.
2. **Recorte de esquinas del suavizado** [H] + máscara pegada al borde inferior del fotograma (Skorn: máscara hasta y=32 de 32) → en esquinas la máscara toca el muro, se separa y vuelve: mismo efecto [Hip].
3. **Recalcular desde la celda redondeada** [Hip]: cada `moveTo` empieza en una celda que puede quedar detrás (hasta 8 px); en persecución se recalcula cada ~0,5 s → microparón/retroceso.
4. **Ruta vieja tras un fallo** [H]: sigue andando hacia un destino viejo mientras el estado ya cambió.
5. **Atascado** (`Config.IA.Atascado` 1,2 s) manda a un punto al azar a ±48 px: cambio brusco de rumbo [H].

Regla nueva (pedida): **nunca se teletransporta**. Sin ruta, el enemigo se para (ver F1) y cambia de plan.

### 2.3 Tamaños
Una sola rejilla de 16 px vale para todos [M]. Un enemigo con escala 1,3 pierde ~22 % de celdas libres en la Gasolinera (2672 frente a 3436): pasillos de 1 tile no le caben. Regla de diseño de mapas: pasillos de ≥ 2 tiles por donde pasen enemigos grandes. Celdas o `extraBorder` distintos por objeto solo si una prueba lo pide.

## 3. Arquitectura recomendada

**Una librería `lsIA`** (Sis_Enemigos, versión con `version`) que sustituye por dentro al bloque ia_enemigos. Mismo dominio, mismos datos y mismos nombres de variables. No es un framework: son funciones puras por responsabilidad y una tabla de comportamientos.

```
lsIA = {
  version,
  defs(scene)            // DatosGame.Enemigos + Config.IA convertidos UNA vez por escena (hoy: 4 conversiones completas por fotograma [H])
  paso(scene)            // el único bucle: reparte el trabajo (§5) y llama a lo de abajo
  percibir(e, c, ctx)    // vista (cono, cerca, línea sin muros), oído (cola de ruidos), daño → {ve, oye, x, y}
  decidir(e, c, p)       // máquina de estados: COMPORTAMIENTOS[estado](...) → estado y objetivo
  navegar(e, c, x, y)    // único que llama a moveTo: destino que cabe, umbral, temporizador, fallos
  ruido(scene, x, y, nivel, fuente)   // cola de ruidos de la escena: jugador, disparos, explosiones, avisos
  COMPORTAMIENTOS: { guardia, patrulla, alerta, investiga, persigue, busca, vuelve }
  PERFILES: { comun }    // gancho para jefes/especiales: un perfil puede sustituir decidir()
}
```

- **Estados** (se mantienen los 4 actuales y se añade lo que falta): `guardia` (quieto o patrulla) → `alerta` (reacción corta, mira hacia el estímulo) → `investiga` (va a un ruido) → `persigue` → `busca` (al perderte: última posición + 2-3 puntos cercanos durante `Busqueda.Tiempo`) → `vuelve` → `guardia`. `Estado.Encombate = 1` en `persigue` y `busca`, como hoy.
- **Capacidades por datos**, sin flags genéricos: lo que no tiene datos no se hace. Torreta = `TipoMovimiento: "fijo"` (no llama a `navegar`). Sin `Patrulla` = guardia fijo (ya existe: `Radio: 0`). Ataque = `TipoAtaque` (ya existe).
- **Combate**: la IA decide; los sistemas actuales ejecutan. `lsIA` escribe `IA.Ataca = 1` cuando ve al objetivo, está a rango y no hay muro. Los eventos de melee y ataque_distancia cambian **solo su condición de inicio** a `IA.Ataca = 1`. Daño, hitbox, proyectiles y cadencia no se tocan (ADR-028). Distancia de combate y retirada: lo que ya hace `TipoMovimiento: "rango"` (`RangoMinimo/Optimo`).
- **Jefes/especiales**: `DatosGame.Jefes.<Id>.Perfil` (opcional) elige una entrada de `lsIA.PERFILES`; reutiliza percibir/navegar. Ahora solo existe `comun` (sin IA de jefe).
- **Estado de ejecución**: lo que leen otros sigue en variables (`IA.Estado`, `IA.SinVer`, `IA.UltX/UltY`, `IA.Ataca`, `Estado.Encombate`) y se escribe **solo cuando cambia**. Lo interno de cada fotograma (temporizadores, último destino pedido, fallos) vive en un objeto JS en la instancia (`e.lsIA`), como ya hace `e.lsCdDisparo`. No se guarda (igual que hoy).

## 4. Datos (solo campos con consumidor)

`Vision` es sin arma: la suya la multiplica (`Armas.<X>.Vista`, ADR-136).

Se mantienen `Deteccion {Vision, Angulo, Cerca, Oido, Perder, Olvido, Correa}`, `Patrulla {Radio, Espera, Velocidad}`, `Basico.*`, `Config.IA.*`. Se añade:

| Campo | Dónde | Consumidor | Por qué |
|---|---|---|---|
| `Deteccion.Reaccion` (s) | Enemigos | estado `alerta` | tiempo antes de perseguir; 0 = como hoy |
| `Deteccion.Busqueda {Tiempo, Radio, Puntos}` | Enemigos | estado `busca` | buscar tras perderte; sin él = como hoy (`Olvido`) |
| `Deteccion.Avisa` (px) | Enemigos | `lsIA.ruido` | al verte, alerta a los cercanos; 0/sin campo = no |
| `TipoMovimiento: "fijo"` | `Basico` | `navegar` | torretas |
| `Patrulla.Ruta` / variable de instancia `Ruta` | Enemigos / instancia | estado `guardia` | patrulla por puntos (objeto marcador nuevo `PuntoPatrulla {Ruta, Orden}`, oculto como `EnemySpawner`) |
| `Perfil` | `Jefes.<Id>` | `lsIA.PERFILES` | jefes especiales (vacío = `comun`) |
| `Config.IA.{Tick, TickLejos, DistActiva, Umbral, MaxRutasFrame}` | Config | planificador §5 | reparto de trabajo |
| `Config.Ruido.Explosion` | Config | `lsExplosivos` → `lsIA.ruido` | que una explosión alerte |

Descartado por no tener consumidor todavía (se nombra para que no se olvide): agresividad, huir con poca vida, prioridad por enemigo, coordinación por grupos más allá de `Avisa` y los huecos alrededor del jugador que ya existen.

## 5. Rendimiento

Hoy [H, sin medir en motor]: todo cada fotograma; `DatosGame.Enemigos` se convierte a JS completo ~4 veces por fotograma (ia, ataque_distancia, lsCombate, `nombres()`); ~30 lecturas de variables por enemigo; una línea de vista por enemigo en rango; `moveTo` por enemigo cada ~0,5 s aunque el jugador no se mueva. Con 12-25 enemigos por mapa probablemente no se nota; con 50+ sí [Hip]. **Primero se mide (F0); no se optimiza a ciegas.**

| Técnica | Regla |
|---|---|
| Definiciones en caché | `defs(scene)` una vez por escena; `nombres()` y ataque_distancia la reutilizan |
| Reparto (tick) | percepción y decisión a `Tick` (p. ej. 0,1 s), escalonado por `IDPropio`. Persigue/ataque: cada tick. Lejos (> `DistActiva`) y en guardia: `TickLejos` (p. ej. 0,5 s) o nada. El movimiento del comportamiento sigue cada fotograma (barato) |
| `moveTo` solo si hace falta | al cambiar de estado, si el objetivo se movió > `Umbral` px desde el último pedido, o al acabar la ruta. Como mucho `MaxRutasFrame` por fotograma (cola) |
| Fallos | tras `pathFound() = false`: parar (`moveTo` a su propia posición = recta de 0 px [H]), contar el fallo y reintentar más tarde (`RepathFallo`, ya existe); tras N fallos, cambiar de plan (busca → vuelve). Nunca teletransportar |
| Búsquedas baratas | destinos de patrulla y búsqueda solo si hay línea libre desde el punto de partida con la caja del enemigo → la ruta es casi recta y el A\* no rodea. Perseguir sin verte = ir a la última posición vista, no al jugador a través de la pared |
| Línea de vista | solo si está en rango y dentro del cono; resultado reutilizado hasta el siguiente tick |
| Fuera de pantalla | sin coste de IA salvo en `persigue/busca/vuelve` |
| Asignaciones | sin `toJSObject` en el bucle; sin cierres ni arrays nuevos por enemigo y fotograma |

Medición (F0): con `ConfigGame.Debug.IA = 1`, cada 5 s en consola: ms de `lsIA.paso` (`performance.now`), `moveTo`/s, fallos/s, enemigos activos. Más el profiler de GDevelop (roadmap 1.2).

## 6. Fases (un PR cada una; no se empieza una sin probar la anterior en GDevelop)

| Fase | Qué | Tipo | Depende de |
|---|---|---|---|
| **F0 Medir** | Contadores y dibujo de depuración (`Debug.IA`: estado, ruta con `getNodeX/Y`, destino pedido, fallos). Sin cambiar la IA | herramienta | — |
| **F1 Corregir navegación** | `Contenedor` (y los sólidos de los mapas) con *Obstacle for pathfinding*; la separación de `Enemys` contra `Solidos` deja de pelear con el comportamiento (probar en el motor: solo si no sigue ruta, o solo contra `Colisiones`); parar al fallar la ruta; destinos de patrulla con línea libre; perseguir sin verte = última posición. Probar `smoothingMaxCellGap` 1 frente a 0,5 | corrección | F0 |
| **F2 `lsIA` (refactor puro)** | Partir ia_enemigos en `defs/percibir/decidir/navegar` + planificador (tick, umbral, cola). Mismos estados y mismo comportamiento; `sim.js` igual | refactor | F1 |
| **F3 Comportamientos** | `alerta`, `investiga`, `busca` con puntos, cola de ruidos (disparos, explosiones, `Avisa`), patrulla por ruta, `fijo` | funcionalidad | F2 |
| **F4 Combate** | `IA.Ataca` como única decisión de ataque (melee y distancia solo cambian su condición de inicio); gancho `PERFILES` para jefes (solo `comun`) | funcionalidad | F2 |
| **F5 Escena de prueba y aceptación** | escena `Prueba_IA` (no sale en `Salidas`) con los casos de §7 | prueba | F3, F4 |

Balance (velocidades, rangos, tiempos) va en una sesión aparte (CLAUDE.md §3.6).

## 7. Pruebas y criterios de aceptación

Sin motor (`sim.js`): transiciones de estado, reparto del tick, umbral y cola de `moveTo`, cola de ruidos, que un fallo de ruta para al enemigo. **No prueban que el Pathfinding funcione.**

En GDevelop (escena `Prueba_IA`, con `Debug.IA = 1`):

| Caso | Aceptación |
|---|---|
| Torreta (`fijo`) | no se mueve; gira, dispara con línea libre, no dispara a través de muros |
| Patrulla por ruta y por radio | recorre sus puntos sin `No path` en 5 min; no tiembla junto a cajas |
| Ruido (disparo, explosión lejos) | los que lo oyen van a mirar y vuelven tras `Busqueda.Tiempo` |
| Detectar y perseguir | `alerta` → `persigue`; huecos alrededor del jugador; sin amontonarse |
| Distancia | mantiene `RangoOptimo`, retrocede bajo `RangoMinimo` |
| Cuerpo a cuerpo | ataca solo con `IA.Ataca = 1` (no a través de muros) |
| 30 enemigos a la vez | 60 FPS en escritorio; `lsIA.paso` < 1 ms de media; ≤ `MaxRutasFrame` rutas por fotograma |
| Pasillo estrecho y esquinas | sin temblor ni saltos (vídeo o GIF); SkornBruto no intenta pasillos de 1 tile |
| Destino inalcanzable (jugador en zona cerrada) | se para y cambia de plan; como mucho 1 aviso `No path` por intento y reintento espaciado; nunca aparece al otro lado |
| Perder y recuperar | `busca` → vuelve a `persigue` al verte; `vuelve` si no |
| Persistencia | salir y volver al mapa: vivos en su sitio, en guardia (igual que hoy, `Docs/12` caso 9) |

## 8. Riesgos y decisiones abiertas

- **[Decide el usuario] Separación contra sólidos (F1):** (a) solo contra `Colisiones` y todos los sólidos de mapa como obstáculos (recomendado), o (b) mantener la separación pero desactivarla mientras sigue ruta. Se elige tras probar ambas en F1.
- **[Decide el usuario] Patrulla por puntos:** objeto marcador nuevo `PuntoPatrulla` (recomendado; se colocan en el editor) frente a lista de coordenadas en `DatosGame.Mapas` (no se ven en el editor).
- **[Decide el usuario] Escena de prueba** dentro del proyecto (recomendado, fuera de `Salidas`) o en un archivo aparte.
- Riesgo: obstáculos nuevos (cajas) pueden cerrar pasos estrechos → `val/mapa.py` o el script de regiones de este análisis debe comprobarlo.
- Riesgo: cambiar la condición de inicio del ataque (F4) cambia cuándo pega un enemigo; se prueba aparte del refactor.
- Riesgo: cambiar `smoothingMaxCellGap` a 0 hace caminos en zigzag (wiki: "seguir la rejilla exactamente").
- No verificado: coste real del A\* y de la IA (sin profiler); comportamiento de la caja de tiles parciales de `Colisiones`; si la caja ~42 px de SkornBruto pasa por todas las puertas de la Mina.
- Alternativa descartada por ahora: la extensión de navmesh (la wiki la cita). Añadiría una extensión (CLAUDE.md §3.5) sin pruebas de que la rejilla falle una vez corregido F1.
