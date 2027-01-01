# 10 — Base de extracción (`Lost_Signal_Extraction.json`)

> Diario de cambios fase a fase hasta la 96; desde la 97, cada tema tiene su documento (`Docs/README.md`).

Archivo de trabajo desde el 11-dic-2026. `Lost_Signal.json` queda congelado como referencia (hash en `09`).
- Fase 1 (`transform.py`, project-files `lost-signal-extraction/`): fuera Señal, perks, NPC, oleadas, puntos, compra en pared, tragaperras, altares, tránsito y debug.
- Fase 2 (`fase2.py`, project-files `lost-signal-inventario/`): fuera el Látigo; inventario por cuadrícula; base de datos de objetos. Copia previa en `Backups/Lost_Signal_Extraction_antes_inventario.json`.
- Fase 3 (`fase3.py`, project-files `lost-signal-objetos/`): sistema de objetos en 3 eventos externos (carpeta `5 Objetos`), tipos de contenedor, cajas de prueba en el Santuario, clic derecho, y arreglo de la carga (`CargaHecha` no se ponía a 1: no se guardaba nada y el inventario no abría en el Santuario). Copia previa en `Backups/Lost_Signal_Extraction_antes_objetos.json`.

## Eventos externos (carpetas)

| Carpeta | Externos |
|---|---|
| 1 Nucleo | Sis_Input, Sis_Escena_Transicion, Sis_Config_AudioVideo, Sis_Guardado_Carga, Sis_Guardado |
| 2 Menus | Sis_Menu_Principal, Sis_Menu_Comun |
| 3 Gameplay comun | Sis_EstadosGame, Sis_Jugador, Sis_UI_HUD, Sis_Mundo_Comun |
| 4 Combate | Sis_Armas, Sis_Enemigos |
| 5 Objetos | **Sis_Objetos** (librería `lsInv`: base de datos, cuadrículas, botín; va justo después de Sis_Input), **Sis_Contenedores** (contenedores y objetos del suelo), **Sis_Inventario** (interfaz y avisos) |
| 6 Expedicion | Sis_Expedicion (inicio, arma equipada, extracción, cierre) |

Regla: un sistema nuevo = un externo `Sis_<Dominio>` en su carpeta; la lógica compartida va en una librería JS como `lsInv` y los datos en `DatosGame`.

## Loop

1. **Santuario (`Santuario`)**: Tab abre el inventario: EQUIPO (Arma1, Arma2), MOCHILA (8×6) y ALIJO (10×12). Se prepara la mochila arrastrando objetos. Si no tienes ningún arma, pídele el kit al Encargado (`DatosGame.Config.KitBasico`, fase 75).
2. **Entrar al mapa**: el equipo y la mochila salen del Perfil y pasan a `Expedicion` (se arriesgan). Se guarda.
3. **En el mapa**: F en un contenedor lo registra (abre el inventario con su cuadrícula; el botín se tira la primera vez y queda en `Contenedor.Contenido`). F en un objeto del suelo lo mete en la mochila si cabe. Arrastrar fuera de los paneles = tirarlo al suelo. Recargar gasta munición de la mochila. `Sis_Director` sube la dificultad con el tiempo.
4. **Fin**: *Extraído* (5 s en `PuntoExtraccion`): equipo y mochila vuelven al Perfil. *Muerto*, *Abandonado* o *juego cerrado a mitad*: se pierde todo lo que llevabas.

## Inventario (Sis_Inventario)

- Tab abre/cierra, Esc cierra. Abierto: escala de tiempo de la escena a 0, `EstadosGame.Pausa = 1`, `UIAbierta = 1` y zoom de cámara ×`ZoomFoco` sobre el jugador.
- Ratón: arrastrar y soltar; clic derecho = mover rápido (mochila ↔ panel derecho; un arma va a un hueco libre). Celda verde/roja = cabe/no cabe. Soltar sobre una pila igual = apilar. Soltar un arma sobre un hueco ocupado = intercambio.
- Dibujo: `UI_Inv_Dibujo` (rectángulos), `UI_Inv_Icono` (una animación por `Icono`), `UI_Inv_Texto` (nombres, cantidades, ficha). Capa `Interfaz`.
- No hay todavía: rotar objetos, dividir pilas, mover rápido con clic derecho, contenedores dentro de la mochila.

## Modelo de datos

| Capa | Variable | Contenido |
|---|---|---|
| Base de datos (solo lectura) | `DatosGame.Items.<ItemId>` | `Nombre`, `Corto`, `Descripcion`, `Tipo` (arma/municion/llave/material/valor), `Rareza`, `Ancho`, `Alto`, `Apilable`, `MaxPila`, `Valor`, `Icono`, `ArmaId` o `Calibre` |
| | `DatosGame.Armas` | stats de arma + `Calibre` (sin Látigo) |
| | `DatosGame.TablasLoot` | `{Tiradas, Entradas:[{ItemId, Peso, Min, Max}]}`; `ItemId` vacío = sin premio |
| | `DatosGame.Contenedores.<Tipo>` | `Nombre`, `TablaLoot`, `Ancho`, `Alto` (tipos: Caja, CajaArmas, Prueba) |
| | `DatosGame.Config.Inventario` | `Celda`, `ZoomFoco`, tamaños `Mochila/Alijo`, `ColorTipo`, `ColorRareza` |
| Persistente | `Perfil` (v3) | `Posicion`, `Equipo.Arma1/Arma2`, `Mochila[]`, `Alijo[]`, `Contenedores.<Id>{Tipo, Contenido[]}` (cajas del Santuario), `ExpedicionEnCurso`, `Estadisticas` |
| Run | `Expedicion` | `Estado`, `Equipo`, `Mochila[]`, `ArmaActual{Uid,Cargador,Reserva,Consumir}`, `Director`, `Stats`, `Resultado` |

Instancia: `{uid, ItemId, Cantidad, X, Y, Estado:{Cargador}}` (X/Y = celda superior izquierda). Solo `game.lsInv` crea o coloca instancias (`meter` apila y busca hueco; devuelve lo que no cupo).
Guardado: `Partida.Sistema.VersionActual = 3`. Solo se escribe el `Perfil` (lo del Santuario); la expedición nunca se guarda. `Contenedores` es opcional en v3 (fase 4): un v3 anterior carga sin él; una caja de un tipo que ya no existe se descarta. Un guardado v2 recoloca equipo y alijo en la cuadrícula del alijo (lo que no cabe se pierde); v1 solo conserva la posición.

## Cómo añadir contenido

- **Objeto**: entrada en `DatosGame.Items` (tamaño en `Ancho`/`Alto`). Con imagen: añade una animación con ese nombre a `UI_Inv_Icono` y ponla en `Icono`; sin imagen se muestra `Corto` sobre el color del tipo. Para que aparezca, añádelo a una `TablasLoot`.
- **Arma**: `DatosGame.Armas.<Id>` con `Calibre`, animación `<Id>` en `Arma` y en `UI_Inv_Icono`, item `Arma_<Id>` con `ArmaId`, y su munición.
- **Contenedor**: instancia de `Contenedor` con variable `Tipo`. Tipo nuevo = entrada en `DatosGame.Contenedores` + su tabla en `TablasLoot`. En el Santuario hay 2 cajas `Prueba` (tabla `Prueba`: todos los objetos) (`Id` Prueba_1/Prueba_2) para probar. En el Santuario el contenido de una caja se guarda en `Perfil.Contenedores[Id]` (botín solo la primera vez; `Id` vacío = `Tipo_x_y`); en un mapa vive en la instancia y se pierde al salir.
- **Mapa**: copiar `DatosGame.Mapas.CentroComercial`, escena con `Sis_Expedicion`, `Sis_Inventario`, `Sis_Mapa` y al menos un `PuntoExtraccion`. Comprobar con `python3 -I val/mapa.py Lost_Signal_Extraction.json` (todo sobre suelo libre, IDs de spawner únicos, cajas con Tipo válido).
- **Enemigo a mano**: arrastra un `Vastago`/`Skorn` al mapa. Al empezar se prepara como guardia (`Estado.Colocado = 1`, stats de `DatosGame.Enemigos`, sin escalar): no cuenta en la población del director, no hace despawn y no persigue desde más de ~600 px. Enemigo nuevo = objeto en el grupo `Enemys` + entrada `DatosGame.Enemigos.<Objeto>.Basico` (+ `Mapa.Spawn.TiposEnemigos` si el director debe spawnearlo).
- **Punto de extracción**: instancia de `PuntoExtraccion` con `Nombre` (sale en el aviso) y `Tiempo` en segundos (0 = `Mapa.Extraccion.Tiempo`).
- **Zona de spawn**: `ZonaTrigger` con `IDZona` + `EnemySpawner` con `ZonaPertenece` igual y `IDSpawner` único.

## Pendiente / conocido

- Arte provisional: contenedores con el sprite de la pared de armas, objetos del suelo con el de la llave, munición y materiales sin icono.
- Mapa de pruebas (fase 5): salas D (inicio), E, pasillo, A ("Salida norte" 10 s) y B ("Azotea" 5 s, caja de armas y 3 guardias). Puertas y llaves eliminadas.
- Validado con scripts y con una simulación de la lógica (sin motor). Falta probar en GDevelop.

## Fase 6 (11-dic-2026): Gasolinera, enemigos y curación

- `Sis_Mapa` ya no existe: `Sis_Jugador_Mapa` (muerte + curación, carpeta 3), `Sis_Armas` y `Sis_Enemigos` (carpeta 4 Combate). La escena enlaza los tres donde estaba `Sis_Mapa`.
- **Sin director ni spawn continuo.** Enemigos: colocados a mano (se preparan al empezar) o por zona: `ZonaTrigger` (`IDZona`, `Cantidad`, `Disparada`) saca `Cantidad` enemigos UNA vez al entrar, en los `EnemySpawner` con `ZonaPertenece` = `IDZona` (`Tipo` = objeto enemigo, vacío = al azar). Sin despawn.
- **Enemigos independientes:** toda su config en `DatosGame.Enemigos.<Objeto>.Basico` (`lsEnemigos.preparar`). Enemigo nuevo = objeto en el grupo `Enemys` + esa entrada.
- **Curación solo con objetos:** regeneración del comportamiento Health a 0. Tecla `Q` (`ConfigGame.Input.Curar`) usa el objeto `Tipo: "curacion"` que menos cura de la mochila (`Cura`, `TiempoUso`); correr o disparar cancela. Objetos: `Venda` (25 / 2 s), `Botiquin` (70 / 5 s).
- **Mapa Gasolinera** (escena `Mapa_CentroComercial`, nombre visible "Gasolinera"): 40×30 tiles generados por `gasolinera.py` (project-files `lost-signal-gasolinera/`). Carretera, explanada con 4 surtidores bajo marquesina (`Traspasables`), tienda con almacén y aseo, taller (zona de spawn, 3 enemigos), callejón. Extracciones: Carretera 10 s, Callejón 6 s. `Obstacle_Pathfading` eliminado (el tilemap `Colisiones` ya es obstáculo).
- Limpieza: vars `Player.Base`, `Stats.RoboVida`, `Vida.RegeneracionPorSegundo`, `Expedicion.Director`, `Mapa.Director/Spawn`, `Mundo.Zonas`, `Temporal.IDSpawnerElegido`; timers SpawnOleada/SpawnBurst; arreglado el detector de atasco (guardaba X en X).

## Fase 7 (12-dic-2026): enemigos por detección, robot por partes

- IA en un solo JS (`ia_enemigos.js`, Sis_Enemigos): `DatosGame.Enemigos.<Obj>.Deteccion` (Vision, Angulo, Oido, Perder, Olvido, Correa). Muros de `Colisiones` tapan la vista. Estados `IA.Estado`: guardia → persigue → busca → vuelve. `MiradaInicial` por instancia. `ConfigGame.Debug.ConosEnemigos = 1` dibuja los conos. Pathfinding celda 8.
- Objetos de robot: Cinta, KitReparacion, PantallaRepuesto, PlacaBlindaje, Bateria (Tipo `reparacion`). Venda/Botiquin se convierten al cargar.
- Mapa Gasolinera 52×30: almacén y patio al este, 10 guardias, 2 zonas de spawn.

## Fase 8 (12-dic-2026): salud y equipo modulares, piernas, piezas internas, táctil

- `DatosGame.Jugador.Partes`: Cabeza 30 (vital), Torso 60 (vital, <50 % = mitad de regen de stamina), Piernas 40 (no vital, <50 % = 65 % de velocidad). Peso = probabilidad de recibir el golpe.
- `DatosGame.Jugador.Equipo`: huecos Arma1, Arma2 y uno por parte para piezas internas (Tipo `pieza`: `Parte`, `BonusMaxima`, `Armadura` 0-1). Piezas: BlindajePantalla, ChasisReforzado, PlacaTitanio, ServosCarga.
- `salud.js` (Sis_Jugador, grupo "Salud modular") calcula `Player.Partes`, `Vida.Actual/Maxima/Resumen` y efectos; dos eventos copian a Health (SetMaxHealth / SetHealth). `reparacion.js` (Sis_Jugador_Mapa) reparte el daño (con armadura) y repara.
- Inventario: panel ESTADO con hueco de pieza + barra por parte (también en el Santuario). Arrastrar pieza al hueco = equipar; objeto de reparación a la barra = reparar al cerrar.
- Apuntado unificado `Input.ApuntarX/Y` (arma y flip ya no leen el cursor). Controles táctiles (`controles_tactiles.js`, al final de Sis_Input, capa `Controles`): joystick izquierdo + botones de `DatosGame.Config.Tactil.Botones`, auto-apuntado al enemigo más cercano. Interruptor `Toggle_Tactil` en Opciones (pausa y menú principal), guardado en `ConfigGlobal` `Controles/Tactil` → `ConfigGame.Input.Tactil`.
- Guardado: `Perfil.Equipo` tiene todos los huecos; `carga_aplicar` carga solo lo que encaja en su hueco (guardados viejos sin huecos nuevos cargan bien). `VersionActual` sigue en 3 (cambio compatible).

## Fase 9 (12-dic-2026): cierre del bucle en la base

Bucle (idea de ZERO Sievert): salir del Santuario → expedición → extraer con botín → **vender o convertir botín** en la base → mejor equipo → expedición más dura.

- **Creditos**: `Perfil.Creditos` (se guarda). Iniciales en `DatosGame.Economia.CreditosIniciales` (150); moneda `cr`.
- **Vendedores** (`DatosGame.Vendedores`): Chatarrero (compra casi todo a 0,4), Armero (armas y munición a 0,6), Mecánico (piezas, reparación y material a 0,6; vende piezas que cuestan créditos **y** Chatarra/Componentes = usar el botín).
- **Tienda**: acércate a un vendedor (objeto `Vendedor`, variable `Id`) y pulsa Interactuar. Se abre el inventario con su panel a la derecha. Arrastrar a su panel = vender; desde su panel = comprar. Clic derecho = rápido. Solo mochila y equipo (el alijo se pasa antes a la mochila con Tab).
- **Santuario** rehecho con los tiles existentes (`santuario.py`, vista en `Docs/historico/santuario_vista.png`): almacén al oeste (cajas `Prueba_1`/`Prueba_2`), mercado al este (3 puestos), plaza, salida al sur con la TV de mapas. El jugador aparece siempre en la salida (se quitó cargar la posición).
- **Enemigos**: patrullan en guardia (`DatosGame.Enemigos.<X>.Patrulla`: Radio, Espera, Velocidad); los de zona salen alerta hacia donde entraste; correr multiplica el oído (`Deteccion.FactorCorrer`); disparar alerta a los que estén a menos de `Config.IA.RuidoDisparo` (`Mapa.Combate.Ruido`, lo pone Sis_Armas).
- **Plantilla de enemigo**: `Skorn`. Se borraron variables sin uso (`Stats.PuntosDano`, `Knockback.FuerzaResidual`, `Modificadores`). `val/enemigos.py` comprueba que cada enemigo tiene las mismas variables, Pathfinding, animaciones y datos.
- **Renombres**: `Mapa_CentroComercial` → `Mapa_Gasolinera`; `TextoDaño`, `DañoJugador`, animación `Daño`, temporizador `AnimDaño`, recurso `DañoHitbox` → con `n`. Ningún PNG tocado ni borrado.
- Archivos: project-files `lost-signal-base-comercio/` (fase9.py, santuario.py, js/, val/). Copia previa: `Backups/Lost_Signal_Extraction_antes_comercio.json`.

## Fases 11-16 (12-dic-2026): cimientos (ADR-016)
- 11: expedición multi-mapa, `Portal`, `Expedicion.Mapas`, mapa `Mapa_Mina` (36x24, `mina.py`), Ids en cajas y enemigos.
- 12: búsqueda con lupa y cuenta atrás. 13: cuerpos con botín. 14: ruido, paso lento (Ctrl), medidor RUIDO.
- 15: 6 accesorios (Silenciador, Compensador, MiraHolo, CargadorAmpliado, CargadorRapido, CulataTactica); Armero los vende; `Contenedor_Armas` los suelta.
- 16: jefes `VastagoAlfa` (Mina, 50 %) y `SkornCapataz` (Gasolinera, 30 %) con fases; `CajaRica` en su zona.
- Scripts: project-files `lost-signal-cimientos/` (`fase11.py`, `fase12.py`, `fase15.py`, `fase16.py`, `val/`).
- Fase 17 (arreglos): Sigilo en `c`; `lsMapa` v3 (`seguir`, `Vivos`); el pedido de abrir inventario se reintenta 30 fotogramas; `ConfigGame.Debug.Cajas`. Script `fase17.py`.
- Fase 18 (sistemas): `Escena_Mapa` (mapas = 1 enlace), Id en cajas de la Gasolinera, parpadeo de tilemaps arreglado (Trigger Once), enemigos borrados solo con su animación death, sonidos vacíos quitados, Pathfinding celda 16 y sin obstáculo en enemigos, tweens v3, cadenas vacías, `SkornTirador` + `ProyectilEnemigo`. Script `fase18.py` en project-files `lost-signal-sistemas/`.
- Fases 19-24 (contenido y sensación): Mina 64x44 (6 cámaras, 2 extracciones, 2 zonas, 12 cajas, 13 guardias); `SkornBruto`/`SkornAcechador` (`Basico.Escala`, lsEnemigos v6); fuga del jugador (`Jugador.Sangrado`); `Herramientas/` (nuevo_enemigo, nuevo_mapa); mochilas (hueco `Mochila`, base 4x3, lsInv v8); transiciones por datos (a la medida de la cámara, en la capa más alta, tiempo parado al cruzar); feedback por arma; silueta de partes en el HUD; `ConfigGame.Debug.Mapa`; `DatosGame.Sonidos`. Scripts en project-files `lost-signal-contenido/scripts/`.
- Fase 25 (supervivencia): integridad única (`DatosGame.Supervivencia`, `Expedicion.Robot`, dura toda la expedición y se repara en el Santuario), daño estructural por enemigo (`Enemigos.<X>.Dano`), estados por datos (`DatosGame.Estados`: SangradoLeve/Grave), armaduras `Chaleco*` (hueco Armadura, desgaste), tratamientos (Cinta = sellador, KitReparacion, Kit avanzado, Kit estructural); sin muerte por cabeza; fuera silueta, cara `TV_Vida` y texto por partes; barra `hud_vida.js`; recoger con clic/toque + contorno amarillo. Script `fase25.py` en project-files `lost-signal-supervivencia/`.

## Fase 26 (14-dic-2026): enemigos muertos que reaparecían, advertencias de ruta, log del mapa
- **Causa de la reaparición [H, leído en el código del motor y reproducido en `sim.js`]:** `mapa_estado.js` borraba a los muertos con `getObjects(n).forEach(... o.deleteFromScene())`. En el motor `getObjects` devuelve la **lista viva** y `deleteFromScene` saca el objeto de ella al instante (`RuntimeInstanceContainer.markObjectForDeletion`), así que `forEach` se salta al elemento siguiente a cada borrado: ese vecino (muerto o vivo) no se borraba ni se seguía. Resultado: enemigos muertos de vuelta (sin `IdMapa`, así que si morían otra vez no se anotaban en `Muertos`) junto a sus cuerpos, que sí se restauran desde `Cuerpos`. Mismo fallo con los objetos de suelo del editor (se duplicaban al volver). Arreglo: recorrer una copia (`.slice()`). El simulador ya no filtraba `dead`: ahora imita la lista viva del motor y por eso antes no lo veía.
- **Política vigente (sin cambios):** colocados y jefes: `Muertos` (por Id: variable `Id` o `<Objeto>_<x>_<y>` de su posición en el editor) y `Vivos` (posición y vida). Enemigos de zona: no se guardan vivos al salir y la zona no se repite; sus cuerpos sí.
- **Advertencias "No path was found after covering N cells" [H]:** las escribe el A* del Pathfinding del motor cuando se agota (N = 50 × distancia en celdas al destino; 100 = destino a 2 celdas). El A* mueve la **caja del fotograma** (32×32) por la rejilla de 16 px; un destino pegado a un muro hace chocar la caja. Calculado sobre el mapa: 8,1 % (Gasolinera) y 3,7 % (Mina) de las celdas que el jugador pisa son inalcanzables para un enemigo. Eran destinos legítimos (huecos alrededor del jugador, última posición vista, puesto, patrulla), no un fallo de mapa ni causa de la reaparición. Ahora `ia_enemigos` hace la misma prueba que el motor (`cabe`/`destinoLibre`): si el destino no cabe retrocede hacia el enemigo (pasos de 8 px, máx. 64) y si no hay sitio no pide ruta y espera `Config.IA.RepathFallo` (3) × `Repath`. Dos spawners de la Gasolinera (`Patio_A`, `Patio_B`) y una caja en cada mapa están dentro de celdas bloqueadas: revisar en el editor [NV].
- **`[Mapa] … visitado=1[object Object]`:** solo formato; el depurador concatena el segundo argumento de `console.log`. Ahora el diagnóstico escribe una única cadena JSON. `visitado=1` en la primera visita es correcto (se escribe al entrar y el diagnóstico va después).
- `Herramientas/val/sim.js` entra en el repo (antes solo en la carpeta compartida) con pruebas nuevas de estas dos correcciones. Regla nueva en `CLAUDE.md`: nunca borrar recorriendo `getObjects()` directamente.



## Fase 27 (14-dic-2026): modelo de equipo

- **Huecos** (`DatosGame.Jugador.Equipo`): Arma1, Arma2, Cabeza, Brazos, Torso, Piernas (`pieza`), Mochila, Armadura (heredado), Acc1-3 (`complemento`). Cada uno lleva `Pos {Col, Fila}` y `Etiqueta` (el inventario los coloca por datos; sin `Pos` usa la disposición vieja). Mochila queda a la derecha del Torso.
- **Modificadores** (`Items.<Id>.Mod`): Integridad, Proteccion, Velocidad, Resist, Arma. `lsRobot.modulos` (v2) los suma: integridad máxima y protección (salud.js / supervivencia.js), velocidad (salud.js), resistencia a estados (chance x (1-resist), supervivencia.js) y stats de arma (`lsInv.statsArma(inst, mods)` v9, usado en expedicion.js; la firma de caché incluye los mods). Se acumulan: Integridad/Proteccion suman, Velocidad y Resist se multiplican; topes Vel 0.5-1.5, Resist 0.9, `Supervivencia.ProteccionMax`.
- **Mochila y capacidad**: sin mochila `Config.Inventario.Mochila` (4x3); con una, `CapAncho/CapAlto` del objeto (un solo origen). El inventario ya impide quitarla o cambiarla por una menor si lo que llevas no cabe. Al cargar una partida (o si se cambia la base) lo que no cabe pasa al Alijo y, si tampoco, a `Perfil.Excedente` (se guarda y se reintenta al cargar). Nada se borra.
- **Ficha**: el tooltip muestra los modificadores y "Equipado: X (diferencias)".
- Perfil sigue en v3 (campos nuevos aditivos: `Excedente`, huecos nuevos). Partidas viejas: los huecos nuevos salen vacíos.
- Pruebas: `val/sim.js` (bloque "fase 27"). No probado en GDevelop.


## Fase 28 (14-dic-2026): uso rápido (3 ranuras, Q)

- **Datos**: `DatosGame.Config.UsoRapido` {Huecos 3, Tipos ["reparacion"], posición/colores del HUD}; textos en `Textos.Jugador.Rapido`; teclas `ConfigGame.Input.Rapido` = q (ciclar) y `Curar` = e (usar); botón táctil `Rapido` (Q) y `Reparar` (ITEM) en `Config.Tactil.Botones`.
- **Estado**: `Perfil.Rapido` = 3 ItemId (guardado, se sanea al cargar: objeto inexistente, incompatible o repetido pasa a ""); `Expedicion.Rapido.Sel` = ranura elegida. La cantidad se cuenta en la mochila real (`lsInv.rapidoCantidad`): no hay copias ni propiedad duplicada. Partidas viejas: ranuras vacías.
- **Uso** (supervivencia.js): Q cicla 1→2→3→1 (solo en juego, no en pausa); E empieza el tratamiento del objeto de la ranura elegida. Ranura vacía, sin existencias o sin efecto (p. ej. integridad llena) = aviso y no pasa nada; el objeto se gasta solo al terminar (cortarlo no lo gasta, como antes). Se quitó la auto-elección de la "mejor" reparación.
- **Interfaz**: inventario con 3 ranuras abajo a la izquierda (arrastrar un consumible lo enlaza y el objeto vuelve a su sitio; clic derecho vacía; no se arrastra desde la ranura). HUD: 3 casillas con nombre, cantidad y marco amarillo en la elegida, con las teclas marcadas (`hud_rapido`, Sis_UI_HUD).
- **Preparado**: un tipo nuevo (granada…) = añadirlo a `Tipos` + su efecto en supervivencia.js; los botones táctiles ya son datos.
- Pruebas: `val/sim.js` (bloque "fase 28" y supervivencia). No probado en GDevelop.


## Fase 29 (14-dic-2026): enemigos de zona y retirada del hueco Armadura

- **Persistencia** (qué existía): cajas, suelo, cuerpos, zonas disparadas, muertos y vivos colocados/jefes (posición y vida). **Añadido**: los enemigos de zona reciben Id estable `Zona<IDZona>_<n>` (zona.js → `lsMapa.seguir`); si siguen vivos al salir, `Vivos` guarda X, Y, Vida y `Tipo` y se recrean al volver; los muertos entran en `Muertos`. **No se conserva**: estado de IA (vuelven en guardia), cooldowns, animación. No hay simulación fuera de pantalla.
- **Armadura**: sus tres funciones (protección × durabilidad, desgaste, velocidad) ya las lee `lsRobot.armadura`, que ahora busca la pieza equipada con `DurabilidadMax` (hoy en Torso). Los chalecos son `Tipo "pieza"`, `Parte "Torso"`: sustituyen al chasis (elección, no suma). Sin hueco visible. Migración en `carga_aplicar` (ver CLAUDE.md fase 29). Durabilidad no se guarda (igual que antes: `limpia` no conserva `Estado.Durabilidad`).
- Pruebas en `val/sim.js`; guía para el motor: `Docs/12_PRUEBAS_GDEVELOP.md`.


## Fase 30 (14-dic-2026): diagnóstico de persistencia

- Causa de lo visto en la prueba del usuario (hecho comprobado en su PC): GDevelop abría `Lost_Signal_Extraction.json` de `main` (sha `1ee10ea1…`, fase 25), sin las fases 26-29; ahí sigue el fallo de la lista viva (fase 26) que revive enemigos.
- Añadido: `lsMapa` v4 con `log` (`[Persist]`, solo con `ConfigGame.Debug.Mapa = 1`) en seguir/omitir/muerte/zona/volcar; `volcar` registra en `Muertos` a los que mueren en el mismo fotograma del portal.


## Fase 33 (14-dic-2026, B5): progresión mínima

- `lsProgreso` v1 (Sis_Objetos, 3er bloque). Mejoras = Items `Tipo "mejora"` con `Efecto`; vendedor **Ingeniero** (Santuario, instancia nueva en x=672). Guardado en `Perfil.Progreso.Mejoras` (aditivo; el cargador lo lee antes del alijo porque `lsInv.grid("Alijo")` suma las filas de las mejoras; `lsInv` v10).
- `lsComercio` v2: `stock` aplica el descuento, oculta mercancía con `Requiere` sin cumplir y mejoras ya compradas. `Sis_Inventario.comprar`: una mejora se instala (no pasa por la mochila) y se refresca el stock.
- Portales: `DatosGame.Mapas.<Id>.Requiere`; la Mina requiere `Mejora_AccesoMina` (cambia el juego actual: la Mina queda cerrada hasta comprarlo). Extracción: tiempo × (1 − `extraccionRapida`).
- Validador: `val/datos.py` conoce el Tipo `mejora` y sus `Efecto`, y comprueba `Requiere` de mapas y ventas. Script `Herramientas/fases/fase33_progresion.py`.


## Fase 34 (14-dic-2026, B6): misiones mínimas

- `lsMisiones` v1 (Sis_Objetos, 4.º bloque; `lsInv` v11 por `Perfil.Misiones` en `perfilDefecto`). Datos: `DatosGame.Misiones`, `Vendedores.Encargado.Misiones`, `Config.Misiones`, `Textos.Misiones`. Estado: `Perfil.Misiones {Activas{Id:{Progreso{i:n}}}, Hechas}` (aditivo, `Perfil.Version` sigue en 3; el cargador descarta activas cuya misión ya no existe) y `Expedicion.Misiones` (solo la run).
- Ganchos (sin lógica por misión): Matar en `lsMapa` (muerte registrada), Interactuar en `abrir` de Sis_Contenedores, Explorar en un bloque nuevo de Sis_Expedicion (`lsMisiones.tick`), consolidar en `terminar("Extraido")`, F en Sis_Comercio (vendedor con `Misiones`), línea de HUD en Sis_UI_HUD.
- Validador: `val/datos.py` comprueba misiones (tipos, enemigos, ítems, mapas, zonas y cajas existentes en la escena, recompensas, `Requiere` = mejoras). Script `Herramientas/fases/fase34_misiones.py`.
- La simulación tiene una intermitencia previa (~1 de 30 ejecuciones, también en main): `andando no te oye` en la prueba de ruido.

## Fase 35 (14-dic-2026): HUD ordenado
- Solo posiciones, sin JS ni eventos. Abajo-izquierda: texto de vida, barra de vida 260x20 (`Config.HUDVida` X36 Y668), armadura fina debajo y stamina (`UI_BarraStamina` en el layout `UI_HUD`, x36 y698, 140 ancho). Abajo-centro: uso rápido (`Config.UsoRapido` X554 Y630). Arriba-izquierda: medidor de ruido (`Config.Ruido.Medidor` X24 Y36). Arriba-derecha: misiones. Abajo-derecha: arma.
- Script `Herramientas/fases/fase35_hud.py`. Sin probar en el motor: solo se ve en GDevelop (`Docs/12`).

## Fase 36 (14-dic-2026, B7): fabricación mínima
- `DatosGame.Recetas.<Id>` (Resultado, Cantidad, Coste con `Creditos` opcional, Banco, Requiere) y vendedor `Fabricador` (Banco de trabajo, instancia en el Santuario x448). `lsComercio` v3: `stock` añade a su `Vende` las recetas de ese banco; comprar = fabricar (mismo pago, mismo inventario, sin tiempos). Reparación aparte (no hay durabilidad de armas).
- Recetas: Cinta x2, Batería, Kit de reparación, Munición 9mm x15, Chaleco ligero, Filtro sellante.
- Validador: `val/datos.py` comprueba resultado, materiales, banco y Requiere. Sim: fabricar, falta de materiales y de créditos. Script `Herramientas/fases/fase36_fabricacion.py`.

## Fase 37 (14-dic-2026): parpadeo de tiles
- `Sis_Mundo_Comun/Sis_Mundo_Transparencias`: el fundido de `Traspasables` (100) y `Decoraciones` (50) restauraba la opacidad en cuanto la colisión se perdía un fotograma; en el borde de un tile se relanzaba el tween sin parar. Ahora un temporizador (`TranspParedes`/`TranspDeco`) se reinicia mientras hay colisión y se restaura a 255 tras 0,25 s sin ella. Script `Herramientas/fases/fase37_transparencias.py`. Análisis y matriz: `Docs/historico/15_MATRIZ_INTEGRACION.md`.

## Fase 38 (14-dic-2026): z-order propio para Colisiones
- El usuario vio que el parpadeo solo ocurre en la capa `Colisiones`, y desaparece con z mayor que el jugador o sin luces. En Gasolinera y Mina `Colisiones` (z 4) empataba con `Polvo_Caminar` (z 4); ahora z 2 (libre, bajo el jugador z 5). Hipótesis: empate de z + capa de luces. Script `fase38_z_colisiones.py`. Sin probar en el motor.

## Fase 39 (14-dic-2026): eventos externos en grupos
- Cada "comentario + eventos sueltos" de primer nivel de los externos (salvo `Escena_Mapa`) quedó dentro de un grupo plegado con el nombre del comentario: 28 grupos nuevos. Solo envuelve: mismo orden y mismo contenido (comprobado comparando la lista de eventos hoja antes/después). Script `fase39_orden_eventos.py`. Convención: un externo = grupos con nombre; un evento suelto sin grupo es la excepción.

## Fase 40 (15-dic-2026): daño a enemigos centralizado y proyectiles por datos (ADR-028)
- Fuentes cambiadas: bala (`Sis_Combate_DanoArmas`), zona de explosión y sangrado (`Sis_Armas_Efectos`): ya no tocan `Stats.VidaActual`; suman a `Dano.Pendiente`. Grupo nuevo `Sis_Combate_AplicarDano`. Variable `Dano {Pendiente, Tipo}` en los 5 enemigos. `lsEnemigos` v7 (`danar`).
- `DatosGame.Proyectiles` (Bala, BalaExplosiva). Disparo: objeto, animación, escala y velocidad salen de `Stats.ObjetoProyectil/AnimProyectil/EscalaProyectil/VelocidadProyectil`. `val/datos.py` comprueba proyectiles (objeto, animación, velocidad) y `TipoProyectil` de cada arma. Script `fase40_dano_proyectiles.py`.

## Fase 41 (15-dic-2026): mesa de trabajo, lista de encargos, tienda y móvil
- **Mesa de trabajo:** objeto nuevo `MesaTrabajo` (Santuario, en el sitio del antiguo vendedor Fabricador; dibujo provisional `Tragaperras.png`) + `DatosGame.Mesas`. F abre el inventario con un **panel de lista** a la derecha: una fila por receta con lo que tienes/necesitas y botón Fabricar (gris si falta material o está bloqueada). El resultado va a la mochila o, si está llena, al alijo; si no cabe en ninguno no se cobra. `Vendedores.Fabricador` eliminado (sus recetas ya apuntaban a `Banco: Fabricador`, que ahora es la mesa).
- **Encargos:** el Encargado abre una lista con todos sus encargos: Aceptar / En curso (con progreso) / Entregar / Hecha / Bloqueada (dice qué falta) / Máximo 3. `lsMisiones.hablar` queda como atajo sin interfaz para las pruebas.
- **Tienda:** el número bajo cada objeto es su precio (`+` = también material).
- **Móvil:** doble toque sobre un objeto = mover rápido (igual que clic derecho). Botones de la lista de 128×40 px.
- Librerías: `lsComercio` v4 (`mesa receta recetas fabricar filasMesa`; el stock ya no lleva recetas), `lsMisiones` v2 (`filas`). `val/datos.py`: `Recetas.Banco` ∈ `Mesas`, cada `MesaTrabajo` con Id válido. Script `fase41_mesa_misiones.py`.

## Fase 42 (15-dic-2026): idiomas
- `DatosGame.Idiomas` {Base `es`, Orden [es, en], Lista, Traducciones.en} con inglés completo de textos, objetos, vendedores, mesas, mapas, encargos, jefes, estados, ranuras, huecos y botones táctiles.
- `lsIdioma` v1 en `Sis_Config_AudioVideo` (grupo "Sistema Idioma"): carga `ConfigGlobal/Idioma/Indice` y aplica al empezar cada escena. Menú principal > Opciones > General: botón "Idioma: Español" que cambia al siguiente y lo guarda.
- Arreglo: los "Atrás" de Opciones comparaban el texto literal "Atras" para guardar; ahora comparan `DatosGame.Textos.Botones.Atras` (en inglés no guardaba).
- `val/datos.py`: cada texto traducido existe en `DatosGame` y es texto. Script `fase42_idiomas.py` + `fase42_en.json`.

## Fase 43 (15-dic-2026): sin luces, inglés por defecto
- Fuera la iluminación (petición del usuario: con la capa `Lighting` parpadeaban los tilemaps de Colisiones y del suelo): objetos `LuzJugador`, `Ambiente`, `TV_Selector`, sus instancias, las capas `Lighting` de los 3 escenarios, el comportamiento `LightObstacleBehavior` de `Suelos` (Santuario) y el evento que movía la luz en Sis_Jugador. `nuevo_mapa.py` ya no pone luces. Carpetas de objetos vacías borradas.
- `ConfigGame.Idioma = 1` (inglés) mientras no haya opción guardada.

## Fase 44 (15-dic-2026): limpieza
- 28 recursos sin uso fuera del proyecto y 149 archivos (png/aac/wav/ttf) que ningún recurso usaba, borrados con git (recuperables del historial). Fuera el objeto `PausaTitulo`, `Temporal.Iter` y la variable de escena `Santuario.Mundo` (sin referencias). Script `fase44_limpieza.py`.

## Fase 45 (15-dic-2026): menú principal e intro (adaptado de Astraflare)
- Intro: logo del estudio (16 fotogramas de Astraflare en `assets/intro/`, objeto `LogoEstudio` sobre `FondoIntro` negro en la capa `Layer`), espera y fundido; después la sintonía CRT de siempre. Solo la primera vez por sesión (`Menus.Estado.Intro.LogoMostrado`). Cualquier tecla/clic salta todo.
- CRT limpio al acabar: `Menus.Config.Intro.CRT`. Arreglo: Sis_Menu_Comun reiniciaba `Intro.Estado` después de que la intro arrancara (se quedaba en estática hasta pulsar algo).
- Menú: Jugar / Opciones / Extras / Salir; Opciones: General / Sonido; Extras = créditos (`TextoCreditos`).
- Arreglo: el texto "Slot N — Vacío" se comparaba en español (en inglés no ponía "Continuar"). Proyecto: nombre "Lost Signal", autor, sin splash, barra ni marca de agua.

## Fase 46 (19-dic-2026, S1): `lsStats` (ADR-030)
- `DatosGame.Config.Jugador.Base` = {VelocidadAndar 160, FactorCorrer 1,6, FactorAgachado 0,5, EnergiaMax 100, EnergiaDrenaje 20, EnergiaRegen 20, EnergiaRegenRetardo 1,2, EnergiaUmbral 25}: los mismos números que tenía el `Player` (el script comprueba que coinciden). `val/datos.py` los exige.
- `lsRobot` v4: `stats(raiz)` = capa Equipo ({Suma, Mult}: velocidad del chaleco × módulos). `lsStats` v1 en un bloque nuevo del grupo Integridad de Sis_Jugador (tras el de `lsRobot`): calcula `(Base + ΣSuma) × ΠMult` y deja el resultado en `Player.Movimiento.*` y `Player.Sprint.*`, que siguen siendo las variables que leen los eventos de movimiento y sprint (no cambian). La velocidad (`VelocidadActual`) ya no sale del bloque de integridad sino de este; el factor de tratamiento (`FactorMovTratando`) sigue allí hasta S2.
- Sin cambio de juego: la prueba de `sim.js` compara 20 combinaciones de equipo con la fórmula anterior (igualdad exacta). Script `Herramientas/fases/fase46_lsstats.py`. Sin probar en GDevelop (`Docs/12`).

## Fase 47 (19-dic-2026): sonido del logo de la intro
- `sfx_intro_solarin.wav` (3,9 s, ya estaba en la raíz del repo sin usar) = recurso de audio + una acción `PlaySound` (volumen `ConfigGame.Audio.VolumenSFX`) en el evento que arranca el logo (Estado 10: solo la primera vez por sesión). Script `Herramientas/fases/fase47_sonido_intro.py`.
- Límite: `PlaySound` no se corta; si se salta la intro con una tecla, el sonido termina solo. Si el navegador bloquea el audio antes del primer clic (política de autoplay), el logo sonará sin sonido; el CRT ya dependía de lo mismo.

## Fase 48 (19-dic-2026, S3): almacén con cupos por categoría (ADR-031)
- Una sola lista (`Perfil.Alijo`). `DatosGame.Config.Almacen`: categoría por `Tipo` (arma/accesorio → Armas, municion → Municion, reparacion → Medicina, material → Materiales, resto → General; `Items.<Id>.Categoria` lo fuerza), `Cupo` en celdas (Armas 30, Municion 15, Medicina 15, Materiales 25) y General = lo que sobra del alijo (suben con las filas de las mejoras). `lsInv` v12: `categoria`, `cupo`, `usado`, `admite`; `meter(..., sinCupo)` frena en el "Alijo" lo que supere el cupo (tienda, fabricación, entregas y mover rápido ya usan `meter`: no hacen falta cambios). Lo que ya supera un cupo se queda: solo se frenan entradas nuevas; cargar un guardado no aplica cupos.
- Interfaz: soltar (o intercambiar con un hueco de equipo) en el alijo respeta el cupo y avisa "Cupo de X lleno (n/max)"; una línea de contadores bajo el título del alijo. Sin pestañas de filtro (queda para S7).
- Terminal: `Contenedores.Almacen` (`Almacen: 1`) abre el mismo alijo que Tab. Las 2 cajas del Santuario (`Prueba_1/2`) ahora son de ese tipo; sus instancias siguen hasta S3b.
- Migración (en `carga_aplicar`, solo guardados v3): copia el contenido de las cajas `Config.Almacen.MigrarCajas` al alijo (sin cupos), y solo si el conteo por `ItemId` cuadra vacía las cajas, pone `Perfil.Migraciones.CajasSantuario = 1` y pide guardar. Lo que no cabe físicamente va a `Perfil.Excedente`. Si no cuadra, restaura el alijo y reintenta en la próxima carga. Aditivo (`Perfil.Version` sigue en 3).
- Script `Herramientas/fases/fase48_almacen.py`. `val/datos.py` comprueba categorías, cupos (la suma deja celdas a General), textos y el tipo terminal. Sin probar en GDevelop (`Docs/12`).


## Fase 49 (19-dic-2026, S4): módulos del Santuario (ADR-032)
- `DatosGame.Modulos` (Almacén central, Armería, Depósito de munición, Depósito médico, Reactor, Comunicaciones) con `Niveles[{Coste, Requiere, Efectos, Sustituye}]`; estado en `Perfil.Santuario.Modulos.<Id>.Nivel` (aditivo, `Perfil.Version` sigue en 3; carga tolerante: ids que ya no existen y niveles fuera de rango se descartan).
- `lsModulos` v1 (Sis_Objetos): `nivel = max(guardado, nivel que sustituye a una mejora antigua poseída)`, así que un perfil con las 6 mejoras antiguas da los mismos efectos que antes (prueba de equivalencia en `sim.js`) y `Perfil.Progreso.Mejoras` no se toca. Efectos solo desde módulos (nunca doble). `lsProgreso` v2 es la fachada (`tiene` acepta mejora antigua o `"Modulo:Nivel"`); `lsInv` v13 suma `AlmacenCupo` al cupo; `lsStats` v2 recibe el proveedor `lsModulos.stats()` (Reactor: +20 `EnergiaMax`, +4 `EnergiaRegen` por nivel).
- El Ingeniero ya no vende `Mejora_*` (los objetos se conservan) y abre la lista de módulos (panel de lista del inventario, `Vendedores.Ingeniero.Modulos = 1`). Compra = créditos + material, sin descuento.
- No incluido: instancias `ModuloSlot` (colocarlas en el editor), `Estacion`/`MisionesMax` (S5), imágenes. Límite: con una sola mejora antigua suelta, su nivel arrastra los inferiores (ver ADR-032).
- Script `Herramientas/fases/fase49_modulos.py`. `val/datos.py` valida módulos (costes, `Requiere`, `Sustituye` único, efectos, cupos, stats). Sin probar en GDevelop (`Docs/12`).

## Fase 50 (19-dic-2026, S5): pestañas del almacén, Taller y reparación de pago (ADR-031/033)
- Alijo: pestañas **Todo + una por categoría** sobre la cuadrícula (con el contador `usado/cupo`). Tocar una resalta esa categoría (las demás se atenúan; el contenido y los cupos no cambian). `Config.Almacen.Desbloqueo` abre cada pestaña con su módulo (Armas ← Armería 1, Munición ← Depósito de munición 1, Medicina ← Depósito médico 1; Materiales y General siempre). Cerrada: aviso "Requiere: …". `lsInv` v14 (`catAbierta`).
- Taller: módulo `Taller` (nivel 1: 250 + 2 Componentes) y `Mesas.Taller` (`Requiere`, `Reparar`). Sin el módulo la mesa sale bloqueada con el motivo. Munición 9 mm y Chaleco ligero pasan del Fabricador al Taller. Instancia `MesaTrabajo` Id `Taller` en Santuario (x 432, y 432 provisional).
- Reparación de pago (D7): la lista del Taller añade una fila por chaleco dañado (equipado, mochila o alijo); precio `ceil(puntos que faltan × Config.Reparacion.CreditosPorPunto)` (0,3). Se quita la reparación automática y gratis de `salud.js` (cambio de balance). `lsComercio` v5.
- No hecho: `Recetas.Categoria` y pestañas dentro de las mesas, estación Laboratorio, material en la reparación. Script `Herramientas/fases/fase50_almacen_taller.py`. Sin probar en GDevelop (`Docs/12`).

## Fase 51 (19-dic-2026, S3c): almacén por secciones (ADR-036)
- `Perfil.Alijo` sigue siendo una lista; cada objeto lleva `Seccion` (falta = General) y X,Y relativos a la cuadrícula de su sección. Tamaños en `Config.Almacen.Secciones` (se quitan `Cupo`; `Orden` empieza por General). `lsInv` v15: `gridAlijo`, `seccion`, `sec`; `hueco/libre/usado/meter` filtran por sección.
- Carga: `Seccion` tolerante (inválida = General) y migración `AlijoSecciones` (mueve de General lo que tiene sección abierta; comprueba conteos; sobrante a `Excedente`; reintenta si falla).
- Inventario: pestañas = secciones (General primero y por defecto); soltar solo admite objetos de la sección vista (aviso `Textos.Inventario.VaEn`); el equipo no lleva `Seccion`.
- Corrección posterior: la carga conservaba solo Cargador/Piezas del `Estado` y perdía `Durabilidad` de los chalecos; ahora la conserva.
- Pruebas: `sim.js` (secciones, migración, idempotencia, fallo forzado, mutaciones) y `val/datos.py`. Script: `Herramientas/fases/fase51_secciones.py`.

## Fase 52 (19-dic-2026, S6): índice de mapas y centro de expediciones (ADR-034)
- `Herramientas/indice_mapas.py` escribe `DatosGame.Mapas.<Id>.Ficha` {Enemigos, Zonas, Cajas, Extracciones, Portales, Firma} desde las instancias de la escena. `val/mapa.py` recalcula la firma y falla si no coincide: **tras editar un mapa en GDevelop, cerrar el editor y ejecutar el script**.
- A mano: `Mapas.<Id>.Peligro` (1-3) y `Textos.Expediciones.Mapas.<Id>.{Nombre,Descripcion}` (+ inglés).
- `lsExpediciones` v1 (Sis_Objetos, tras `lsModulos`; el Santuario no incluye Sis_Expedicion, donde vive `lsMapa`): `filas()` y `partirA`. F junto a `TV_MapaSelector` abre el panel de lista (`menu.tipo = expediciones`); **Partir** cierra el panel y hace la transición de siempre (la lanza Sis_Comercio).
- El grupo antiguo «Selector Mapas System» de Santuario queda **desactivado** (`disabled`), no borrado.
- No hecho: imagen del mapa, ficha a la derecha, botón «Preparar equipo», misiones activas del mapa (S7).

## Fase 53 (19-dic-2026, S2): rodar, combate y capa temporal (ADR-035)
- **Rodar:** Espacio (`ConfigGame.Input.Rodar`, `Input.Rodar`, botón táctil `Rodar`). `lsMovimiento` v1 (Sis_Jugador): `entrada()` (llamada desde Sis_Input) y `velocidad()` (entre el suavizado y el SetX/SetY del movimiento; mismas colisiones). Estado `Player.Rodar`. Mientras rueda se apagan disparar, recargar, armas, interactuar, uso rápido, correr y sigilo. Coste de energía al empezar; no si hay tratamiento, pausa, muerte, recuperación o poca energía. Sin invulnerabilidad salvo `Rodar.Inmune = 1`.
- **Combate:** `lsCombate` (Sis_Enemigos, tras la IA) escribe `Expedicion.Combate {Activo, Amenazas, Salida}`.
- **lsStats v3:** capa temporal = tratamiento (antes en el bloque de stats), coste de correr según combate y `Expedicion.Efectos.<Id> {Suma{}, Mult{}}`. Valores por defecto = juego de antes.
- Agacharse = sigilo (C), sin cambios.

## Fase 54 (19-dic-2026, S7): panel de lista común por datos
- `DatosGame.Config.UI.Lista` {Ancho, Alto, Separacion, Fondo, Opacidad, Borde, FondoFila, BordeFila}: aspecto de las filas.
- `DatosGame.Config.UI.Paneles.<tipo>` {Lib, Filas, Vacio}: de quién salen las filas de cada `menu.tipo` (fabricar, modulos, misiones, expediciones). Sis_Inventario ya no los nombra. Nuevo proveedor = librería con `Filas(id)` + entrada aquí + `lsInvUI.pedir = {menu:{tipo,id}}`.
- No hecho: panel de estadísticas y pestañas dentro del panel.

## Fase 55 (19-dic-2026): Santuario según el boceto
- `Herramientas/santuario.py` (generador, con vista previa: `python3 Herramientas/santuario.py "TX Tileset Grass.png" Tilemaps.png vista.png`; resultado en `Docs/historico/santuario_vista_fase55.png`) + `fases/fase55_santuario.py`. Santuario pasa de 40x28 a **48x48** tiles; solo cambia el mapa y la posición de lo existente (sin objetos nuevos ni borrados).
- Lectura del boceto: recinto oval; **cinco salas redondas** alrededor de un vestíbulo (arriba-centro Expediciones: tele + Encargado; arriba-izq Almacén: cajas del alijo; arriba-der Comercio: Chatarrero y Armero; medio-izq Taller: Fabricador, Taller, Mecánico; medio-der Ingeniería: Ingeniero); pasillo central al sur; **plaza** grande (el jugador aparece aquí); muros que separan vestíbulo y plaza; entrada oeste con escalera (solo adorno, sin destino) y vegetación/rocas abajo a la derecha.
- El reparto de salas es una interpretación: se cambia en `santuario.py` (SALAS, VENDEDORES, MESAS, CAJAS, TV) y se reaplica (ADR-021: rehacer pierde retoques a mano).

## Fase 56 (19-dic-2026, B3): pestañas del almacén al momento
- **Causa:** Sis_Inventario construye el panel del alijo (sección, tamaño) al principio del fotograma y procesa el clic de la pestaña después; ese fotograma redibujaba textos e iconos con la sección vieja y, como la firma no cambiaba, no se volvía a dibujar hasta otra interacción. Ratón y táctil (el toque llega como ratón) pasaban por el mismo camino.
- **Arreglo:** el clic en una pestaña recoloca el panel (`sec`, ancho, alto, x) antes de dibujar. Pestañas de 20 px con el nombre centrado (letra 11); el uso de la sección (celdas usadas/total) ya sale en el título del alijo, que sube encima de las pestañas.
- `val/sim.js`: el mismo clic deja los textos de la sección nueva y ninguno de la vieja (falla con el JSON anterior). `val/librerias.py`: acepta la guarda `if (M)` (falso positivo de `lsMovimiento` en Sis_Input).

## Fase 57 (19-dic-2026, B2): un solo almacén físico
- Las dos cajas del Santuario (`Contenedor` `Prueba_1`/`Prueba_2`, `Tipo` `Almacen`) ya abrían el mismo alijo que Tab: no había inventarios paralelos. Se quita la instancia `Prueba_2`; `Prueba_1` queda como terminal del almacén (sala Almacén, tile 15,11).
- Partidas viejas: `Config.Almacen.MigrarCajas` sigue nombrando las dos, así que lo guardado en `Perfil.Contenedores.Prueba_1/2` se pasa al alijo como antes (marca `Migraciones.CajasSantuario`, idempotente, con comprobación por conteo). No cambia `Perfil`.
- `santuario.py`: `CAJAS` con una sola caja.

## Fase 58 (19-dic-2026, B1): una sola estación de trabajo
- **Antes:** dos `MesaTrabajo` (`Fabricador` sin requisito, `Taller` con `Taller:1` y reparación) con las recetas repartidas por `Banco`.
- **Ahora:** una sola, `Mesas.Taller` («Mesa de trabajo»), en la sala del almacén (tile 17,13). `Categorias.<Cat> {Orden, Requiere, Reparar}`: Medicina y Consumibles abiertas; Armas, Armaduras y Reparación piden `Taller:1` (lo que antes pedía la mesa entera). `Recetas.<Id>.Categoria`; `Banco` = Taller. Textos en `Textos.Fabricar.Categorias` (+ inglés).
- `lsComercio` v6: `filasMesa` da filas con `cat`/`catNombre`; categoría cerrada = una fila con el motivo (`catBloq`); vacía = fila informativa. Fabricar y reparar siguen separados (`fabricar` / `filasReparacion`).
- Panel de lista (Sis_Inventario): pestañas genéricas cuando las filas traen `cat`; el clic cambia la lista en el mismo fotograma. Cualquier proveedor de filas puede usarlas.
- Guardado: sin cambios. `val/datos.py`: `Categoria` de cada receta existe en su mesa; requisitos y textos de cada categoría.
- **Reparación de armas (propuesta, no implementada):** las armas no tienen estado de condición (`Estado` = `Cargador`, `Piezas`). Mínimo: `Items.Arma_*.DurabilidadMax` + `Estado.Durabilidad` (aditivo, la carga ya lo conserva desde el PR #27); `reparables()` ya acepta cualquier objeto con `DurabilidadMax`. Falta decidir qué la gasta (disparos) y qué pasa con poca (encasquillado, menos precisión).

## Fase 59 (19-dic-2026, B4): movilidad
- **Andar:** sin cambios (160 px/s, sin energía).
- **Correr:** `Config.Combate.CosteCorrerFuera` = 0 (antes 20 = igual que en combate); en combate sigue `CosteCorrerCombate` 20/s. Antes, correr reiniciaba siempre el temporizador `RegenStamina` y la recuperación solo corría sin sprint: ahora el temporizador solo se reinicia si el sprint gasta (`StaminaDrenaje > 0`) y la recuperación corre si `Activo × Drenaje = 0` (correr gratis no frena la recuperación).
- **Sigilo:** C alterna (Sis_Input: `KeyFromTextJustPressed` = pulso; Sis_Jugador: `Movimiento.Sigilo = 1 - Sigilo`). Correr lo quita y no se entra corriendo. Botón táctil `Sigilo` (pulso). Mismo multiplicador (`FactorAgachado` 0,5) y mismo ruido (`Config.Ruido.Sigilo`).
- **Rodar:** `Config.Jugador.Rodar` 470 px/s × 0,18 s ≈ 85 px (antes 420 × 0,25 = 105), `Recuperacion` 0,8 s, `Coste` 30, `Inmune` 0. Rodar reinicia la espera de recuperación de energía (evento nuevo al final de «Sprint del Jugador»): con energía llena salen 3 seguidos y luego hay que esperar. Mismas colisiones que andar (la velocidad se fija antes del SetX/SetY). Al acabar frena a 0: la posición final la decide el rodar, no un deslizamiento.
- Pruebas sin motor: valores y coste en `sim.js`. Los eventos (sigilo, temporizador) no se simulan: probar en GDevelop.

## Fase 60 (19-dic-2026, B5): selector de expediciones por conexiones + ficha
- **Causa:** `lsExpediciones.filas()` listaba todos los `DatosGame.Mapas`. Los portales forman un círculo (Gasolinera ↔ Mina), así que de ellos solos no se sabe por dónde se entra.
- **Arreglo:** un único dato de entrada, `Config.Expediciones.Salidas` (hoy `[Gasolinera]`) = las conexiones de la tele del Santuario. El resto se calcula recorriendo `Ficha.Portales` (generado por `indice_mapas.py`): la Mina sale como «Se llega desde Gasolinera», con botón «Por portal» desactivado. Requisitos: los de las salidas bloquean Partir (como antes); los de un mapa por portal los sigue pidiendo su portal (portals.js) y la ficha los muestra.
- **Ficha** (`lsExpediciones.ficha(id)`, v2): nombre y peligro, desde dónde se llega, requisitos (con «cumplido»), enemigos con cantidad (+ zonas), jefes con probabilidad, botín característico (objetos con más peso en las `TablasLoot` de sus cajas, ponderado por número de cajas), extracciones con tiempo y portales. Imagen = `Mapas.<Id>.Imagen` (animación de `UI_Inv_Icono`); vacía = recuadro «Sin vista previa». Hoy ningún mapa tiene imagen.
- **Panel de lista (genérico):** `Config.UI.Paneles.<tipo>.Ficha` = función de la librería. Clic en una fila la elige (`U.menu.sel`, borde blanco) y la ficha se pinta debajo de la lista en el mismo fotograma. Arreglado de paso: dibujar con `U.menu` nulo cuando una fila cierra el panel.
- `val/datos.py`: `Salidas` no vacío y existente; aviso si un mapa no se alcanza; `Imagen` texto.

## Fase 61 (19-dic-2026, B6): botín de la expedición
- **Antes:** solo `Expedicion.Resultado {Objetos, Valor}` al terminar, que cuenta todo lo que llevas (también lo que saliste llevando).
- **Ahora:** `Expedicion.Botin {Objetos, Valor, SinValor}` y `Expedicion.BotinBase {Pilas, Unicos}` (lo que llevabas al salir, fijado al iniciar la expedición; los portales no lo reinician). Objetos de pila 1 por `uid` (lo tuyo nunca cuenta, aunque lo sueltes y lo recojas); pilas por `ItemId` con base = mínimo visto (gastar munición propia y recoger más cuenta lo recogido). Soltar o devolver descuenta. Valor solo con `Items.<Id>.Valor > 0`; el resto se cuenta aparte (`SinValor`), sin inventar precios.
- Se calcula en Sis_Expedicion cada 0,25 s (cada fotograma con el inventario abierto) y al terminar: `Resultado.Botin/BotinValor` (extraer o morir).
- Inventario: en la expedición, línea «Botín de esta expedición…» arriba a la izquierda; en el Santuario, «Última expedición: extraído con… / perdiste…». Textos en `Textos.Inventario` (+ inglés).
- Límite conocido: un objeto de pila propio que sueltas y vuelves a coger cuenta como botín (las pilas no tienen identidad). Estado de la run: no toca `Perfil`.

## Fase 62 — Durabilidad y estado del equipo (bloque A, 19-dic-2026)

- **Datos:** `Items.<Id>.DurabilidadMax` + `Desgaste` (opcional; sin `DurabilidadMax` no hay desgaste). Armas: 400/600/200/450/700/300 (Pistola/Rifle/Escopeta/SK9/SB24/SKD9), 1 por bala. Umbrales/colores en `Config.Durabilidad` (Dañado ≤ 50 %, Crítico ≤ 20 %, Roto = 0).
- **Estado:** `Estado.Durabilidad` en la instancia (falta = llena). Viaja con el objeto entre mochila/equipo/alijo y en el guardado (ya lo conservaba `carga_aplicar`). Suelo: variable `Durabilidad` de `ItemRecolectable` (-1 = sin dato) al tirar, en `Expedicion.Mapas.<Id>.Suelo` y al recoger.
- **Desgaste:** armas en Sis_Expedicion al bajar el cargador (recargar o recortar el cargador por accesorios no cuenta). Chaleco: solo la parte del daño que absorbe él (antes contaba también la protección de piezas/complementos).
- **A 0:** el arma no dispara (`Input.Disparo` y `DisparoSoltar` = 0 antes de Sis_Armas, aviso); el chaleco no protege; una pieza/complemento no da nada (`lsRobot.modulos`). No se borra; la Mesa repara todo el equipo (`lsComercio.reparables` v7).
- **Interfaz:** barra de color en cada objeto con durabilidad y borde rojo si está roto; línea en la ficha; en la expedición Tab abre «Estado del equipo» (panel de lista `equipo` → `lsRobot.filasEquipo`; filas sin botón y borde del color del estado). En el Santuario la vista es la barra + ficha (el panel derecho es el alijo).
- **Muerte:** sin cambios (se pierde lo llevado).

## Fase 63 — Integridad persistente y servicio médico (bloque B, 19-dic-2026)

- **Antes:** en el Santuario `salud.js` ponía la integridad al máximo cada fotograma (curación automática al volver). La muerte devolvía entero y se perdía lo llevado.
- **Ahora:** `Perfil.Robot {Actual (-1 = llena), Estructural}` (se guarda con el Perfil). Al extraer se copia `Expedicion.Robot` sin curar (los estados como la fuga no pasan). Al salir, `Expedicion.Robot` parte de `Perfil.Robot`. El daño estructural también persiste (baja la máxima hasta que lo cure el médico).
- **Muerte/abandono:** regla sin cambios (vuelves entero), ahora por datos: `Supervivencia.TrasMuerte`. Cerrar el juego a mitad cuenta como abandono y conserva la integridad de antes de salir.
- **Carga:** partidas viejas y nuevas sin `Robot` = entero (`perfilDefecto`, lsInv v17). Cambio aditivo, sin subir `Perfil.Version`.
- **Médico:** `lsComercio` v8 `salud/opcionMedico/curar/filasMedico`; precios `Config.Medico` (parcial 25 puntos, 1 crédito/punto, 2/estructural); dos pasos (Reparar → Confirmar/Cancelar); `pagar` antes de curar (sin dinero, nada cambia). Panel `medico` de la lista; lo abre el diálogo del NPC (bloque C).

## Fase 64 — Diálogo común de NPC (bloque C, 19-dic-2026)

- **Datos:** `Vendedores.<Id>.Dialogo {Descripcion, Saludo, Retrato, Charla[], Opciones[]}`; catálogo `Config.NPC.Opciones` (Comprar, Vender, Fabricar, Reparar, Curarse, Misiones, Entregar, Modulos, Hablar, Salir) con `Accion` tienda/panel/hablar/salir; textos `Textos.NPC` (+ inglés). Opciones con `Requiere` ("Modulo:Nivel" o mejora) salen cerradas con el motivo.
- **Interfaz:** sin pantalla nueva: panel de lista `npc` (filas = opciones; ficha = nombre, saludo/respuesta junto al retrato y descripción). La ficha genérica gana `lado` (líneas junto a la imagen).
- **Flujo:** F en el NPC → diálogo; una opción de servicio cierra el diálogo y deja `lsComercio.pedido`, que Sis_Comercio convierte en `lsInvUI.pedir` (tienda, médico, encargos, módulos, mesa en Reparación). Hablar = siguiente frase de `Charla`. Sin `Dialogo` el NPC se comporta como antes.
- **Reparto actual:** Armero y Chatarrero (comprar/vender), Encargado (encargos), Ingeniero (módulos), Mecánico (comprar, vender, curarme, reparar). Médico = Mecánico (vende las curas); sin NPC nuevo.
- `val/datos.py` comprueba opciones, paneles, textos y requisitos.

## Fase 65 — Saqueo contextual y tiempo de recogida (bloque D, 19-dic-2026)

- **Selector común** (Sis_Contenedores): `FUENTES` = contrato `{obj, tipo, clase, rango, info(o) → {nombre, accion, vacio, usar()} | null}`. Caja y cuerpo conservan búsqueda/apertura; el suelo inicia la recogida. Otro interactuable = otra entrada.
- **Selección:** se queda el elegido mientras sea válido; sin rueda solo cambia al más cercano si está `Config.Saqueo.Histeresis` (24 px) más cerca; la rueda (`Input.Rueda` desde `InputManager.getMouseWheelDelta`, comprobado en el código de GDJS) recorre en orden fijo (orden de aparición; vaciados al final) y fija la elección hasta que desaparezca. Un solo aviso: acción, nombre, tipo, (vacío), i/n · rueda; punto amarillo sobre el elegido si hay varios.
- **Recogida:** `lsInv.tiempoRecogida` (v18): `TiempoRecogida` del objeto o Base 0,25 + 0,06 por celda extra + 0,15 por rareza, entre 0,2 y 1,5 s. Anillo verde y cuenta atrás. Se mete con el `recoger()` de siempre al terminar (no cabe = se queda en el suelo con aviso; lo que no entra de una pila queda).
- **Política de corte (decisión):** moverse, disparar, recibir daño, alejarse (> 1,5 × rango), rueda, abrir el inventario u objeto desaparecido → se cancela sin coste; repetir empieza de cero. Igual que la búsqueda de cajas, que sí conserva su progreso.
- Táctil: el toque sobre un objeto usa la misma recogida; la rueda no tiene botón táctil todavía.

## Fase 66 (bloque E): resumen de expedición

- Al salir: `Expedicion.Inicio {Objetos, Valor}` (unidades y valor de mochila + equipo; la duración es `Expedicion.Tiempo`, sin pausas, desde la fase 190).
- Al terminar (`terminar()` de Sis_Expedicion): `Resultado` suma `Unidades` (lo que vuelve o se pierde), `Inicio/InicioValor`, `Duracion`, `Mapas` (visitados), `Kills` (`Stats.Kills`), `Jefes` (`Muertos` con Id `Jefe_*`), `Cajas` (`Buscado`), `Misiones` (con progreso en la run, foto antes de consolidar) y `Listas` (completas tras extraer). `Botin` (fase 61) = lo nuevo.
- Panel de lista `resumen` (`lsExpediciones.filasResumen`): Sis_Comercio lo pide al volver si `Config.Expediciones.Resumen = 1` y `Resultado.Visto` != 1. Continuar = `@cerrar`.
- No se muestran: recompensas (no se cobran al extraer), cuerpos saqueados (no se registra por separado), créditos (no cambian en la run).

## Fase 67 (bloque F): textos largos

- Raíz: Sis_Inventario dibujaba textos sin ancho y los recortaba por número de letras (62/70), con alturas fijas (18 px). Los botones de 128 px no tenían límite; fichaNPC repartía el texto a mano.
- Patrón único: `texto(s, x, y, tam, ancho, alto)` usa `setWrapping/setWrappingWidth` (Text de gdjs) y, si se pasa de `alto`, quita palabras del final y pone "...". `apila(lineas, ...)` coloca por altura real hasta `yMax`.
- Usado en filas (deja 164 px al botón), botones (centrado, 2 líneas), ficha (título, junto a la imagen, líneas), ayuda inferior, lista vacía, nombre corto en la cuadrícula y ficha flotante (`Config.UI.Texto.AnchoTip` 320, alto adaptable).
- Sin scroll: las listas ya paginan; la ficha corta con "...". HUD (barra, uso rápido, avisos) sin cambios.

## Fase 68 (bloque G): movimiento

- Revisado en conjunto: andar 160 gratis; correr x1,6 gratis fuera de combate y 20/s en combate (5 s); recupera 20/s tras 1,2 s, agotado hasta 25; agachado x0,5 y ruido 10, correr lo quita; rodar 470 px/s, coste 30 (3 seguidas), recuperación 0,8 s, sin invulnerabilidad, mismas colisiones (paso < 32 px a 20 FPS).
- Contexto de enemigos: melee 30-36 px con 0,3 s de preparación; balas 260 px/s, radio 14.
- Cambios: `Rodar.Duracion` 0,22 (85 → 103 px, saca del alcance melee en diagonal); `Config.Ruido.Rodar` 70 (antes rodar sonaba como andar o, agachado, como sigilo).
- Sin cambiar: velocidades, costes y recuperación (ya cumplen las reglas; cambiarlos sin probar en el motor sería a ciegas).

## Fase 69 (bloque C de la consolidación): rodar fuera de combate

- Problema: rodar costaba 30 de energía siempre, también explorando y en el Santuario.
- Cambio: `lsMovimiento` v2 con `coste(scene, cfg)`: `Rodar.Coste` solo en expedición con `Expedicion.Combate.Activo = 1` (la detección de siempre, `lsCombate`); si no, `Rodar.CosteFuera` (0). Gratis = rueda aunque no quede energía.
- Sin cambiar: la espera de recuperación de energía se reinicia al rodar también fuera de combate (evento de Sprint); el bloque B (peso) multiplicará el coste en `coste()`.

## Fase 70 (bloque A de la consolidación): búsqueda individual de botín, panel de saqueo sin pausa

- Problema: abrir una caja o cuerpo hacía una espera con lupa de una sola cuenta atrás y abría el inventario, que pausa el mundo.
- Causa técnica: `Sis_Inventario.abrir` siempre pone `EstadosGame.Pausa = 1`, `setTimeScale(0)`, vacía `menuMostrado` y hace zoom de cámara; el panel de lista de la caja era el mismo inventario.
- Solución: `Sis_Contenedores` abre el panel con `lsInvUI.pedir.saqueo = {o}` (solo en expedición). `Sis_Inventario.abrir` con `saqueo` marca `UIAbierta` y vuelve antes de pausa, escala de tiempo y zoom; `cerrar` solo borra el contexto. Un único punto de decisión; Tab, tiendas, alijo y Santuario no pasan por ahí.
- Búsqueda: cada objeto de `Cajas[Id].Contenido` sin descubrir lleva `Busqueda {Resto, Total}` (la crea `lsInv.preparaBusqueda` al tirar el botín). `lsInv.buscar(lista, dt)` descuenta del primero en orden Y, X; al llegar a 0 borra el campo (descubierto) y sigue el siguiente. Sin `Busqueda` = descubierto (cajas viejas, objetos del jugador). `meter` no apila sobre un objeto sin descubrir. El progreso vive en `Expedicion.Mapas.<Mapa>.Cajas[Id].Contenido`: sobrevive a portales y se borra al acabar la expedición.
- Tiempo: `lsInv.tiempoSaqueo(id, cfg, campo)` = `(Base + (celdas-1)·PorCelda + Rareza·PorRareza + Valor·PorValor) × Categoria[cat]`, entre `Min` y `Max`; `Items.<Id>[campo]` manda. Búsqueda usa `Config.Saqueo.Revelar` / `TiempoBusqueda`; la recogida del suelo usa `Config.Saqueo.Recogida` / `TiempoRecogida` (mismo resultado que antes).
- Cierre: Sis_Contenedores (antes de leer el resto) pone a cero disparo/recarga/armas y cierra por dirección o `Rodar`, `Rodar.Activo`, `Dano.Pendiente` o bajada de vida con la misma máxima, distancia > `Config.Saqueo.CierreDistancia`, objetivo perdido, muerte, pausa o F. Esc/Tab cierran como siempre.
- `Contenedores.<Tipo>.Busqueda` (Caja 2,5, CajaArmas 4, CajaRica 6, Cuerpo 3, Almacen 0, Prueba 0): ya no se lee; se deja como dato inerte. Quedan también sin uso `Textos.Expedicion.Buscar/Buscando` y `Interaccion.Tipos.Buscando` (lo usa la recogida del suelo).
- Limitación: con controles táctiles el joystick sigue desactivado con el panel abierto (`Sis_Input` lo trata como inventario); se cierra con el botón de inventario.
- Sin probar en GDevelop: tabla fase 70 de `Docs/12`.

## Fase 72: la lupa del mundo vuelve, mucho más rápida

- Petición: la lupa antigua (cuenta atrás en el mundo antes de ver el botín) se queda, pero rápida; la búsqueda por objeto de la fase 70 no cambia.
- Cambio: en un mapa, F sobre una caja/cuerpo sin abrir hace la lupa (código de antes de la fase 70: `lsBusqueda`, `Progreso`, se corta al moverte/disparar/recibir daño) y al acabar abre el panel de saqueo. Caja ya abierta (`Buscado` = 1) = panel al momento. `Contenedores.<Tipo>.Busqueda`: Caja 2,5→0,6, CajaArmas 4→1, CajaRica 6→1,5, Cuerpo 3→0,5. `lsInv.contenedor` vuelve a devolver `Busqueda`. Santuario sin lupa. Script `Herramientas/fases/fase72_lupa_rapida.py`; se revirtió la fase 71 (`FactorBusqueda`). Sin probar en GDevelop.

## Fase 73 (bloque B de la consolidación): peso y carga

- Problema: `Peso` era un campo reservado sin efecto; sin peso máximo ni indicador.
- Cambio (el peso solo penaliza; la cuadrícula sigue siendo el límite duro; nunca inmoviliza): `lsInv.pesoDe/peso(raiz)` (mochila + equipo × cantidad + accesorios; alijo no pesa; `Items.<Id>.Peso` > 0 o `Config.Peso.PorTipo`). `CargaMax` = atributo base 30 de `lsStats` (suman `Mod.CargaMax` de mochila/piezas/complementos y `Efectos.Stat` de módulos). `lsStats.carga(raiz)` = {peso, max, pct, mult} con `Config.Peso.Curva` (x1 hasta 75 %, 0,85 al 100 %, 0,6 al 150 %, mínimo 0,5 al 200 %; mínimo duro 0,1 en código). El mult se aplica una vez en la capa temporal: `VelocidadAndar` × mult, `EnergiaDrenaje` ÷ mult; `lsMovimiento.coste` (rodar en combate) ÷ mult. `lsRobot` v6: `Mod.CargaMax` (incluye el hueco Mochila). Peso mostrado en la ficha de cada objeto y barra + «Carga x / y kg» bajo la mochila.
- Datos de ejemplo (balance mío, editable): pesos por tipo, chalecos 3/5/9 kg, pistola 1 kg; mochila mediana +5, grande +10, `ServosCarga` +10.
- No hecho: indicador de carga en el HUD de juego (solo en el inventario); la munición cargada en el arma no pesa.
- Sin probar en GDevelop: tabla fase 73 de `Docs/12`.

## Fase 74: menú de objeto (Inspeccionar / Soltar) y color de la carga

- Pedido: texto de carga en verde / amarillo (cerca del límite) / rojo (pasado el máximo); tocar o mantener un objeto abre «Inspeccionar» y «Soltar»; Soltar para todos los objetos.
- Carga: `colCarga`: verde < 75 %, amarillo de 75 % a 100 %, rojo > 100 %; la barra bajo la mochila ahora se dibuja por fotograma (antes se dibujaba junto a los textos, que solo se rehacen al cambiar, y desaparecía).
- Menú (`U.ctx` en Sis_Inventario): tocar (soltar sin mover) o mantener ~0,45 s abre dos botones junto al objeto. Inspeccionar: un arma abre su panel de armado (antes se elegía solo al pulsarla); cualquier otro objeto deja su ficha fija (útil en táctil) hasta el siguiente clic. Soltar: tira la pila entera (con accesorios) al suelo en expedición; en el Santuario avisa (el suelo del Santuario no se guarda); en tiendas solo Inspeccionar. Arrastrar, clic derecho y doble toque no cambian (el doble toque no abre el menú).
- Sin probar en GDevelop: tabla fase 74 de `Docs/12`.

## Fase 75: kit inicial por NPC (bloque E)

- El kit ya no se da solo al cargar: un perfil nuevo empieza sin equipo y el Encargado ofrece «Kit inicial» (opción `Kit` de su diálogo, panel de lista `kit`).
- `Config.KitBasico {Objetos [{ItemId, Cantidad, Hueco?}], Condiciones {SinArma, UnaPorExpedicion}}` (antes `Arma/Municion/CantidadMunicion`). Hoy: pistola (Arma1), 36 de 9 mm, 2 selladores de cinta y mochila pequeña (hueco Mochila). Un hueco ocupado manda el objeto a la mochila; lo que no quepa, al alijo.
- (Fase 142: `UnaPorExpedicion`/`UltimaExpedicion` ya no se usan; manda `Condiciones.Renueva`, `Docs/32` §3.)
- `SinArma`: no hay arma en equipo, mochila **ni alijo** (un arma guardada voluntariamente no es kit perdido). `UnaPorExpedicion`: `Perfil.Kit {Entregas, UltimaExpedicion (-1 = nunca)}`; solo se repite si `Estadisticas.Expediciones` ha subido. `Perfil.Kit` se guarda (carga tolerante; partidas viejas = sin entregas, se pueden pedir).
- lsInv v21: `kitPerdido`, `kitCumple` ("" o clave de `Textos.Kit`), `kitDar`, `kitEntregar`; `kitBasico` queda solo para la vista previa directa de un mapa. lsComercio v11: `filasKit`.
- Sin probar en GDevelop: tabla fase 75 de `Docs/12`.

## Fase 76: Inspeccionar solo armas

- El menú de objeto ofrece «Inspeccionar» solo en armas y «Soltar» en todo (menos tiendas); un objeto sin opciones no abre menú.
- El panel de accesorios se cierra al pulsar en vacío o al tocar otro objeto (arrastrar un accesorio a su hueco sigue valiendo). Los huecos bajan 20 px para no tapar el texto de carga.
- Sin probar en GDevelop: tabla fase 76 de `Docs/12`.

## Fase 77: sprites de los objetos del suelo (bloque F)

- `ItemRecolectable` tiene las mismas animaciones que `UI_Inv_Icono` (mismos recursos, origen en el centro) más `Idle` (key.png, placeholder para lo que no tiene icono).
- `lsInv.soltar(scene, {ItemId, Cantidad, Cargador, Durabilidad}, x, y)` crea el objeto con la animación `Items.<Id>.Icono` (o `Idle`) y lo reduce para que su lado mayor sea `Config.Suelo.Tam` (28 px). Una sola función para tirar (Sis_Inventario) y restaurar el suelo de un mapa (Sis_Expedicion).
- Sprite definitivo de un objeto = animación con el nombre de su `Icono` en ambos objetos; `val/datos.py` lo exige. El área de recogida usa la caja del sprite: un icono grande reducido a 28 px queda con ~28 px (+8 de margen).
- Sin probar en GDevelop: tabla fase 77 de `Docs/12`.

## Fase 78: última posición en el Santuario (bloque I)

- `Perfil.Posicion {X, Y, Guardada}`. Santuario copia la posición al moverte (ya lo hacía) y marca `Guardada = 1` y `Guardado.PosSucia = 1`.
- Al empezar el Santuario (después de la carga, mismo fotograma) el grupo «Posicion del Santuario» pone al Player en `Perfil.Posicion` si `Guardada = 1`; si colisiona con `Colisiones` o `Solidos` vuelve a 832,1152 (el punto de la escena). Antes la posición se guardaba pero nunca se aplicaba.
- Guarda parado, solo si la posición cambió y como mucho cada 10 s (temporizador de escena `PosGuardado`, `Guardado.PedirPosicion`).
- Salir a una expedición pone `Guardada = 0`: al volver apareces en el punto normal, no donde cogiste la tele. Carga tolerante: sin `Guardada` = 0 (evita aplicar el 400,400 por defecto, que puede caer en un muro).
- Sin probar en GDevelop: tabla fase 78 de `Docs/12`. Las colisiones se comprueban con la condición `CollisionNP` ya usada en Sis_Jugador (no verificable sin motor).

## Fase 79: parpadeo de los menús de configuración (bloque G)

- Causa (hecho comprobado en los eventos): el fundido de `SonidoButtons`/`VideoButtons` empieza en `Click.Destino`, pero sliders, interruptores y textos solo se ponían con `MenuMostrado` (tras `Wait 0.3`), así que 0,3 s se veían los valores del editor. [Hipótesis: era lo que se veía; no verificable sin motor.]
- Arreglo: en `Sis_Config_AudioVideo`, un evento (Once) por panel con condición `Click.Destino = "SonidoOpciones" / "GeneralOpciones"` copia `ConfigGame` a sliders, interruptores y textos en ese mismo fotograma. Los eventos «Inicializar … al abrir» antiguos se dejan (ponen lo mismo).
- Sin probar en GDevelop: tabla fase 79 de `Docs/12`.

## Fase 80: instalaciones visibles por módulo (bloque H)

- `DatosGame.Modulos.<Id>.Niveles[n].Instalaciones [{Id, Animacion, X, Y, Escala, Color, Sustituye[]}]`. Objeto `Instalacion` (Sprite, carpeta «Santuario») con una animación por módulo (+ `Generica`), hoy placeholder (key.png tintado y ×2); el sprite definitivo es cambiar la imagen de esa animación.
- `lsModulos.instalaciones()` = las de los niveles 1..n menos las sustituidas (`Sustituye`); `sincroniza(scene)` borra y recrea todas las instancias solo si cambia el nivel de algún módulo (firma), así que nunca hay duplicados y se reconstruyen al cargar. Lo llama Sis_Comercio (solo Santuario).
- Las posiciones son provisionales (dentro de cada sala del boceto, sin comprobar contra el mapa): ajustar `X/Y` en los datos tras verlas. No son sólidas ni interactivas.
- Sin probar en GDevelop: tabla fase 80 de `Docs/12`.

## Fase 81: máquina de estados de animación (lsAnim)

- `DatosGame.Animaciones.<Objeto>.Estados.<Estado> {Anim, Alt}`. Jugador: Idle, Caminar, Correr, Sigilo (Alt Caminar), Rodar (Alt Correr), Muerte. Enemigos (`Animaciones.Enemigo`, vale para todo objeto de `DatosGame.Enemigos`): Idle, Caminar, Atacar, Aparecer, Herido, Muerte.
- `lsAnim` (v1, en Sis_Jugador): `estadoJugador` deduce el estado de las variables del Player (Rodar.Activo, Sprint.Activo, Movimiento.*), `resolver` sigue la cadena `Alt` hasta una animación real, `aplicar(objeto, nombre, estado)` la pone una vez (sirve para cualquier objeto).
- Sustituye los tres eventos que fijaban `Estado.AnimacionDeseada` (idle/walk/run) por un bloque; el evento que aplica el nombre y el sonido de pasos siguen como estaban. Con los datos actuales el resultado es el mismo que antes (rodar usa `run`).
- Para rodar: dibujar la animación en `Player`, poner su nombre en `Animaciones.Player.Estados.Rodar.Anim`. `val/datos.py` comprueba que la animación existe en el objeto y que no hay ciclos de `Alt`.
- Pendiente (no hecho): los enemigos y la muerte del jugador siguen fijando su animación con eventos literales; migrarlos es llamar a `lsAnim.aplicar`. Sin probar en GDevelop: tabla fase 81 de `Docs/12`.

## Fase 82: orden y limpieza
- Santuario: el comentario `[TEXTOS]` y su evento suelto van en el grupo «Textos estaticos del Hub». `Escena_Mapa`: el evento vacío de `Debug.Activo` se borró y el diagnóstico va en el grupo «Diagnostico del mapa».
- Bug arreglado: `EnemySpawner` `Patio_B` de Mapa_Gasolinera estaba sobre una pared (1585,882 → 1600,864); `val/mapa.py` ya da 0 errores. Ficha de mapas regenerada.
- Carpetas de objetos «Santuario», «Extraccion» e «Inventario» dentro de «Assets».
- No hecho: renombrar objetos (riesgo alto: JSON, cadenas JS, `getObjects`; regla 4 de CLAUDE.md), limpieza amplia de recursos, bloque D. Animaciones de enemigos y muerte siguen literales.

## Fase 83: comercio con casillas de trato (bloque D)
- La tienda ya no cobra ni paga al soltar. Bajo el panel del vendedor hay dos casillas (5x4): **Comprar** (clones del stock) y **Vender**; total «Cobras / Pagas» y botón «Hacer trato». Clic derecho o doble toque pone/quita; arrastrar también.
- Lo puesto a vender **sale de la mochila/equipo** a una lista protegida (`U.trato.venta`: no se puede tirar ni usar). Cerrar sin trato lo devuelve (`lsComercio.tratoDevolver`: mochila → alijo → `Perfil.Excedente`).
- `lsComercio.trato` es atómico: valida interés del vendedor, dinero, material y mejoras repetidas; guarda créditos/alijo/mochila y los restaura si lo comprado no cabe (aviso «No cabe en la mochila»). Lo comprado entra siempre en la mochila (ya no hay compra directa a un hueco de equipo).
- No hecho: pestañas por categoría de tienda (`Vendedores.<Id>.Categorias`, previstas en la propuesta). Riesgo: si el juego se cierra con la tienda abierta, lo puesto a vender se pierde (vive en memoria hasta cerrar). Sin probar en GDevelop: tabla fase 83 de `Docs/12`.

## Fase 84: animación de enemigos y muerte en la máquina de estados
- `lsAnim` v2 `enemigo()`: Muerte > Aparecer > Atacar > Herido > Caminar/Idle, animación por datos (`Animaciones.Enemigo` o la del objeto). Un bloque JS sustituye a los 4 eventos con nombres escritos a mano y al `SetName "spawn"` suelto (el `Once` de ese evento era global: ahora cada enemigo aparece con su animación y vuelve a su estado al acabar).
- `Estado.AnimAnterior` sigue escrito con el código del estado (4 = Muerte: «Muerte Enemys» borra al enemigo al acabar esa animación). **Herido**: baja de vida; se activa al poner `Animaciones.Enemigo.Estados.Herido.Anim` (+ `Duracion`), sin ella no cambia nada.
- Muerte del jugador: la animación sale de `Animaciones.Player.Estados.Muerte.Anim`. `val/datos.py`: la Muerte no puede quedar sin animación.

## Fase 85: carpetas de objetos
- Global: `Assets/` = 1 Jugador, 2 Armas, 3 Enemigos, 4 Saqueo (ItemRecolectable, Contenedor, Cuerpo), 5 Mundo (Zonas, Extraccion, Santuario), 6 Interfaz (HUD, Muerte, Pausa, Opciones, Transicion, Cursor, Inventario). Escenas: `1 Tiles` (Suelos, Decoraciones, Traspasables, Colisiones) siempre primera, después `2 Servicios` / `2 Temporal` / `3 Selector de Mapas`; Menu_Principal `1 Menu Principal`.
- Solo organización del editor (no cambia ningún nombre de objeto). `val/datos.py` falla si un objeto sale 0 o 2 veces en sus carpetas o queda suelto en la raíz.

## Fase 86: tienda con categorías y una sola casilla de trato
- Las dos casillas de la fase 83 (Comprar / Vender) hacían lo mismo: ahora hay **una casilla «Trato»** (8x3, `U.trato.lista`). Con `Tienda` = compra (clon del stock), sin `Tienda` = venta (sale de la mochila, protegida). Compra y venta pueden ir juntas en el mismo trato.
- Al colocar un objeto se ve su valor al momento: **-precio** en rojo (pagas; `+` si también pide material) o **+valor** en verde (cobras). Debajo, totales «Cobras / Pagas» y el botón «Hacer trato».
- **Categorías** por datos: `Config.Comercio.Categorias.<Cat> {Orden, Tipos[]}` (Tipo de objeto → categoría; sin tipo conocido = `Config.Comercio.Otros`), `Vendedores.<Id>.Categorias` = orden preferido (opcional) y `Textos.Comercio.Cat<Cat>` (es/en). Pestañas sobre el panel del vendedor (solo si hay 2 o más); abre en la primera. `lsComercio.stock(id, cat)` devuelve solo esa categoría colocada desde la esquina.
- `val/datos.py` comprueba textos de cada categoría (es/en), tipos repetidos, `Vendedores.<Id>.Categorias` y avisa del objeto a la venta sin categoría. `val/librerias.py` ahora también comprueba la **sintaxis** de cada bloque JS (con `node --check`): un `)` de más solo se veía al ejecutar `sim.js`.
- No hecho: categoría por objeto concreto (`Items.<Id>.CatTienda`), categorías del lado de la venta. Sin probar en GDevelop: tabla fase 86 de `Docs/12`.

## Fase 87: una opción «Comerciar» y de nuevo casillas Comprar / Vender
- Corrección de lectura de la fase 86: lo duplicado eran las **opciones del NPC** («Comprar» = ver lo que vende, «Vender» = vender objetos de la mochila), que abrían la misma tienda. Ahora `Config.NPC.Opciones.Comerciar {Accion: tienda}` y los vendedores (Armero, Chatarrero, Mecánico) la usan en lugar de las dos. Texto: `Textos.NPC.Opciones/Ayudas.Comerciar` (es/en).
- Las casillas de la tienda vuelven a ser dos, como en la fase 83 (**Comprar** y **Vender**, 5x3 cada una, `U.trato {compra, venta}`), conservando de la 86 las pestañas de categoría y el valor visible (-pagas rojo / +cobras verde). Un solo botón «Hacer trato». Textos `ZonaCompra`/`ZonaVenta`; se retira `ZonaTrato`.
- Script: `Herramientas/fases/fase87_comerciar.py`. Sin probar en GDevelop (Docs/12, tablas 86-87).

## Fase 88: Santuario, fragmentos de orbes, casillas amplias
- **Bug (Salir en los NPC):** `cerrar()` se llamaba en mitad del fotograma y el código seguía hasta la parte de dibujo, que recreaba textos y el dibujo que nadie borraba (`U.abierto` ya era falso). Ahora el botón hace `return` tras cerrar. `sim.js` comprueba que no queda ningún `UI_Inv_Texto`.
- **Casillas Comprar/Vender:** 6 columnas y de 3 a 6 filas según el espacio libre bajo el panel del vendedor (antes 5x3 fijas); separación 8 px.
- **Escena `Base_Hub` → `Santuario`** (nombre, `mangledName`, `associatedLayout` de los externos, comparaciones con `EscenaBase`, bloque JS que lo fija, `itemName` del editor). Los scripts antiguos de `Herramientas/fases/` que dicen `Base_Hub` solo valen para JSON viejos; los de ahora usan `Santuario`. `UI_Hub_*` y `Textos.Hub` no cambian.
- **Fragmentos de orbes** (`Items.FragmentoOrbe`, `Tipo: "moneda"`, `Valor` 5, pila 500): se llevan en la mochila durante la expedición; al **extraer** pasan solos a `Perfil.Creditos` (`Valor` × cantidad) y salen en el resumen (`Textos.Resumen.Fragmentos`, `Resultado.Fragmentos`, `lsExpediciones` v4). Morir o abandonar los pierde con el resto del botín. Botín en `Contenedor_Basico`, `Contenedor_Rico`, `Enemigo_Comun`, `Enemigo_Fuerte`, jefes (cantidades y pesos míos, sin balancear). `Config.Peso.PorTipo.moneda` 0,01 y `ColorTipo.moneda`. Un objeto nuevo de moneda = `Tipo: "moneda"` + `Valor`.
- No hecho: pagar en tiendas con fragmentos sueltos del Santuario (se cobran solo al extraer); icono propio.
- Script: `Herramientas/fases/fase88_santuario_fragmentos.py`. Sin probar en GDevelop (Docs/12).

## Fase 89: Ordenar, Tomar todo y comparar con lo equipado
- **Ordenar** (`lsInv` v24 `ordenar(lista, grid)`): junta pilas del mismo objeto (hasta `MaxPila`) y recoloca por categoría de tienda (`Config.Comercio.Categorias.Orden`: armas, munición, accesorios, equipo...) y de mayor a menor; si así no cabe todo, solo por tamaño; si tampoco, no toca nada y avisa (`Textos.Inventario.NoOrdena`). Botón junto a la mochila y en el almacén (ordena solo la sección que se ve).
- **Tomar todo**: botón bajo cajas y cuerpos (no en el almacén ni en tiendas). Pasa objeto a objeto como el clic derecho (un arma o pieza va a su hueco libre); lo que aún no se ha descubierto se queda; si algo no cabe avisa `NoCabeTodo`.
- **Comparar** (`lsRobot` v7 `comparar`): la ficha compara con lo que llevas puesto en el hueco compatible: piezas y complementos (integridad, protección, velocidad, carga, resistencias), mochilas (capacidad «5x4 -> 8x6» y carga) y armas (los stats de `Textos.Inventario.StatsArma` como «actual -> nuevo», con accesorios y piezas). Nada si el objeto ya va puesto.
- Textos nuevos (es/en): `Inventario.Ordenar/TomarTodo/NoOrdena/NoCabeTodo`, `Jugador.Mod.Capacidad`. Script `Herramientas/fases/fase89_ordenar_tomar_comparar.py`.

## Fase 90: viaje a expediciones roto, táctil en móvil y revisión de extensiones
- **Bug:** en la fase 88 `lsExpediciones` pasó a `version: 4` pero su guarda de arranque siguió en `=== 3`, así que `Sis_Objetos` recreaba la librería **cada fotograma** y borraba `partirA` antes de que `Sis_Comercio` viajase: «Partir» no hacía nada. Arreglado (guarda en 4). `val/librerias.py` ahora falla si la versión de la guarda no coincide con `version:` del objeto, y `sim.js` comprueba que `partirA` sobrevive a `Sis_Objetos` (la simulación no ejecutaba los dos bloques seguidos).
- **Táctil:** se enciende solo una vez por arranque si el agente de usuario es Android/iOS (Opciones lo puede apagar hasta el siguiente arranque; no se guarda). `Config.Tactil` se copia una vez por escena (`T.cfg`) en vez de cada fotograma. Ya existen botones de Rodar, Usar (F), Sigilo, Recargar, Arma, Correr, Inventario y disparo con apuntado automático (`AutoApuntado`).
- **Revisión (sin cambios de código):** el jugador es escalable por datos (`lsStats` por capas, `lsRobot`, `lsMovimiento`, `lsAnim`); lo único que no escala a multijugador es `Input.*` global y un solo `Player`. Extensiones del proyecto: Health (solo espejo de `lsRobot`, sustituible), CameraShake (36 funciones; el temblor de armas ya es propio, sustituible), AdvancedProjectile, SmoothCamera y Flash (útiles, baratas), PanelSprite*/SpriteToggleSwitch (solo el menú de opciones). Sustituirlas sería refactor aparte (regla 6) y no mejora FPS; lo caro es el Pathfinding. MSAA ya está apagado en móvil (`antialisingEnabledOnMobile: false`), no hay que tocarlo.
- Pendiente para Android: reutilizar los textos del inventario (se recrean al cambiar algo) y casillas más grandes que 40 px (`Config.Inventario.Celda` mueve todo el diseño: bloque aparte).

## Fase 91 (J0 de `Docs/historico/18`): correcciones del jugador
- **Sonido del golpe:** usaba `Player.Health` como volumen (fuerte con vida llena, mudo casi muerto). Ahora `ConfigGame.Audio.VolumenSFX` como el resto.
- **Aviso de golpe único:** flash, temblor, sonido y sangre salen de un solo evento («Aviso de dano recibido», justo tras `supervivencia.js`) cuando `Player.Dano.Fuente != ""`. Lo activan el cuerpo a cuerpo y los proyectiles enemigos (ya dejaban `Fuente`) y cada tick de un estado (supervivencia.js pone `Fuente` = id del estado). El evento borra `Fuente`; supervivencia.js ya no. Rodar inmune borra `Fuente` junto con el daño (sin aviso). Varios golpes en el mismo fotograma dan un solo aviso.
- **Recarga automática** (cargador a 0): exige `Pausa = 0` y `Estado.Actual = 0`, como la manual.
- Sin variables nuevas ni cambios en `Perfil`/`Expedicion`. Script `Herramientas/fases/fase91_j0_jugador.py`.

## Fase 92 (J1 de `Docs/historico/18`): reglas de acción del jugador
- `DatosGame.Config.Jugador.Acciones.<Id> {Entradas, ImpedidaPor, Cancela}`: Rodar (impedida por Tratar/Muerto, cancela Recargar), Disparar (por Rodar/Recargar/Muerto, cancela Tratar), Recargar (por Rodar/Tratar/Muerto), Tratar (por Rodar/Recargar/Muerto), Dano (cancela Tratar; J2 añadirá Recargar).
- `lsMovimiento` v4: `activas/accion/puede/cancela`. Sin variables nuevas: el estado sale de `Rodar.Activo`, `Curacion.Usando`, `Armas.Recarga.Recargando` y `Estado.Actual`/`EstadosGame.Muerte`. Dos activas incompatibles = `"Conflicto"`: aviso en consola una vez, `conflictos` sube y no empieza nada hasta que se resuelva (cada acción termina sola por su temporizador).
- `entrada()` pasa al final de Sis_Input (grupo «Acciones del jugador»): ahora también ve el táctil. Antes iba antes del táctil y el botón táctil de Rodar nunca llegaba (bug).
- La recarga automática ya no es un evento de Sis_Armas: `entrada()` pide `Input.Recargar` con cargador 0 y reserva > 0, y pasa por las mismas reglas que la manual.
- Cambios de comportamiento aprobados: no se recarga tratando ni se trata recargando; rodar cancela la recarga; soltar un tratamiento sobre el robot respeta las reglas (`Textos.Jugador.Ocupado`). Disparar sigue cortando el tratamiento (ahora por la tabla).
- `val/librerias.py` acepta la guarda `(game.lsX && ...)`. Script `Herramientas/fases/fase92_j1_acciones.py` (+ `fase92_lsmovimiento.js`).

## Fase 93 (J2 de `Docs/historico/18`): interrupción por daño y gracia
- `Acciones.Dano.Cancela = [Tratar, Recargar]`: un golpe que entra corta también la recarga (el cargador no cambia).
- Un golpe que entra reinicia `RegenStamina` (como correr y rodar) con `gdjs.evtTools.runtimeScene.resetTimer` (comprobado en el código de GDJS). Los ticks de estado no la reinician: con una fuga larga la energía seguiría sin volver nunca.
- `Config.Jugador.Gracia` (s, **0 por defecto** = comportamiento de antes): tras un golpe que entra, lo que llegue durante ese tiempo se ignora (sin daño, sin aviso, sin reiniciar la energía). La cuenta la abre solo un golpe que entra, así que una lluvia de golpes no la alarga. Vive en `runtimeScene.lsGracia` (no es variable del jugador ni se guarda; la pausa la congela). Los ticks de estado no la miran.
- Script `Herramientas/fases/fase93_j2_gracia.py`.

## Fase 94: revisión de combate (`Docs/19`) y línea libre compartida
- Revisión de las 10 áreas de combate en `Docs/19_COMBATE.md` (qué funciona, qué es código muerto de perks y qué no se cambia).
- `lsEnemigos` v8 `despejado(scene, x0, y0, x1, y1, paso)`: la prueba de muros de la vista de la IA pasa a la librería (ia_enemigos la llama igual; mismo resultado). La usan también las explosiones (fase 95).

## Fase 95: explosiones por datos y granada (`Docs/19` §3)
- `lsExplosivos` v1 (Sis_Armas, grupo «Sis_Armas_Explosivos»): `lanzar`, `paso`, `explotar`, `EFECTOS.Dano`. Daño a enemigos solo por `lsEnemigos.danar`; muros por `lsEnemigos.despejado`.
- `DatosGame.Explosiones.Fragmentacion` (radio 110, 90 → 20 con caída lineal, no daña al jugador), `Items.Granada` (Tipo nuevo `arrojadizo`, alcance 260, mecha 1,5 s), `Sonidos.Explosion` (`Explosion 10.aac`, ya estaba como recurso), `Config.Jugador.Acciones.Lanzar`.
- Objetos globales `Arrojadizo` (placeholder `projectil.png`) y `Explosion` (5 fotogramas de `assets/Explosion Generica/`, 216 px ≈ diámetro de un radio de 110, 0,07 s por fotograma).
- Se lanza con E desde la ranura de uso rápido (supervivencia.js). Armero la vende (60), sale en `Contenedor_Armas` y `Enemigo_Fuerte`.
- De Astraflare se tomó la idea, no los eventos: daño en un solo momento, borrar el visual al acabar, tope de 16 visuales vivos y un solo sonido si explotan varias a la vez (< 80 ms).
- Script `Herramientas/fases/fase95_granada.py` (+ `fase95_explosivos.js`).

## Fase 96: limpieza del combate y bala con explosión por datos (`Docs/19`)
- **Quitado (nada lo activaba):** grupo `Sis_Armas_Efectos` (Explosivos, Sangrado, Veneno, Eléctrico), el sangrado de enemigos bajo un `Or()` vacío en «Dano Armas General», los cooldowns `Ataque.CooldownExplosion/CooldownSangre`, el objeto `ZonaExplosion`, `Player.Stats.RadioExplosion`, `Bala.DanoAreaPropio`, `Armas.*.DanoArea/TipoEfecto` y la animación vacía `BalaExplosiva` del objeto `Bala`.
- **Variables de enemigo que solo se escribían** (los 5 enemigos y la escritura en `lsEnemigos.preparar`): `Sangrado.*`, `Stats.Puntos/MostrarPuntos`, `Knockback.KnockbackDirX/Y`, `Estado.FueraDeCamara`, `Movimiento.PosicionAnteriorX/Y`, `Identificacion.NombreEnemigo/TipoEnemigo`. Se queda `Identificacion.IDPropio`.
- **Del Santuario:** evento desactivado «Selector Mapas System» (lo sustituyó `lsExpediciones` en la fase 52), el grupo «Textos estaticos del Hub» (solo rotulaba esos botones), el grupo `Selector_mapa` y sus 8 objetos de interfaz (sin instancias) y las imágenes `Muerte_Panel2/3.png`, que se quedaron sin uso. Grupo vacío «Acciones» de `Sis_Menu_Principal`.
- **Nuevo:** `DatosGame.Proyectiles.<Id>.Explosion` (id de `Explosiones`) → `Stats.ExplosionProyectil` (`lsInv` v25) → `Bala.ExplosionPropia` al disparar. La bala explota donde choca, una sola vez: contra un enemigo al cumplirse su penetración y contra un muro (`lsExplosivos.proyectil`, v2). Sin explosión al llegar a `DistanciaMax`. Si la bala llega dentro del muro, retrocede por donde vino (hasta 24 px) para que el muro no tape su propia explosión.
- **Datos:** `Proyectiles.BalaExplosiva` (Animacion `Bala`, Velocidad 650, Escala 1,2, `Explosion: "BalaExplosiva"`) y `Explosiones.BalaExplosiva` (radio 60, 35 → 10). Ningún arma la usa hasta que se ponga como `TipoProyectil`. Su balance es provisional.
- Script `Herramientas/fases/fase96_combate_limpieza.py`; `val/datos.py` comprueba `Proyectiles.<Id>.Explosion`.


## Fases 97 y 98: IA de enemigos centralizada (`Docs/20` §0, ADR-038)
- **97:** el bloque ia_enemigos pasa a ser `lsIA` v1; estados nuevos `alerta` e `investiga`, rastreo, patrulla por puntos (`PuntoPatrulla`), torretas (`fijo`), ruidos sueltos, avisos, perfiles y `Debug.IA`. `Contenedor` es obstáculo del Pathfinding, separación solo contra `Colisiones`, suavizado 0. El golpe y el disparo empiezan con `IA.Ataca = 1`. `lsEnemigos` v9, `lsExplosivos` v3.
- **Quitado de los enemigos** (solo lo usaba la IA vieja): `IA.Espera/PatX/PatY/Patrullando/Quieto/Repath` y `Knockback`. Lo interno vive en `e.lsIA` y no se guarda.
- Una zona sin `Tipo` ni `Encuentro` elige entre todos los enemigos **menos los fijos**.
- **98:** escena `Prueba_IA` (`Herramientas/prueba_ia.py`; no se llega a ella jugando) y `SkornTorreta`. `nuevo_mapa.py` admite `PATRULLAS`; `val/mapa.py` comprueba rutas y avisa de enemigos sin camino hasta el jugador.
- Scripts `Herramientas/fases/fase97_lsia.py` (+ `fase97_lsia.js`) y `fase98_prueba_ia.py`.

## Fases 99 y 100: navegación por tamaño real y orden de Sis_Enemigos (`Docs/21`, ADR-039)
- `fase99_navegacion.py`: bloque `lsNav` v2 (márgenes exactos), `lsIA` v2, `Config.IA.FrenoCola`, `Prueba_IA` rehecha (44×72) con el laboratorio de 15 salas y su registro.
- `fase100_orden_enemigos.py`: `Sis_Enemigos` en 11 grupos planos, mismo orden de ejecución; fuera `Mapa.Temp.UltimaPosX/Y` y el temporizador `ActualizarPath`.
- Validadores: `val/navegacion.js` (nuevo), `val/enemigos.py` (tamaños), `val/mapa.py` (usa la misma huella).

## Fases 103 a 105: armas compartidas, robots y limpieza (ADR-040)
- **103** (`fase103_robots.py` + 3 JS): librería `lsArmas`; grupo `Sis_Enemigos_AtaqueArma`; `lsRobot` v8 (equipo, armadura y barra de cualquier dueño); tres robots provisionales con el sprite del jugador teñido. De paso: los perdigones salen a la vez (antes, uno por fotograma), `Proyectiles.<Id>.Escala` vuelve a aplicarse, un enemigo reciclado por el motor ya no hereda memoria del anterior y los cuerpos conservan color y tamaño de su variante.
- **104** (`fase104_prueba_ia.py`): `Prueba_IA` 61×89, 16 salas de 13×9 y el laboratorio debajo, todo con tiles completos de 32. Rótulos y equipo de prueba por datos (`Carteles`, `Kit`).
- **105** (`fase105_limpieza.py`): fuera 12 temporizadores que nadie leía (oleadas, ruletas, columnas), los objetos `PlayerCentro` y `DanoJugador`, el grupo `Jugador`, `Knockback`, 4 variables de escena y condiciones repetidas. `UI_Muerte_Oleada/Puntos` → `UI_Muerte_Objetos/Valor` (y sus textos). `Sis_Jugador`, `Sis_Jugador_Mapa` y `Sis_Armas` en grupos planos con el mismo orden de ejecución (lo comprueba el guion).

## Fases 106 a 110: robots, balas, efectos y cobertura (`Docs/22`, ADR-041 a 044)
Tabla de fases, datos y reparto en los mapas: `Docs/22` §6 y §7. Lo anterior de este documento que diga `Enemigos.<X>.Basico`, `Efectos`, `ProyectilEnemigo` o `Prueba_IA` es historia.

## Fases 111 a 115: restos de robot, muerte, entradas, cámara y cinemáticas (`Docs/23`, ADR-045 a 050)
Externos nuevos en `3 Gameplay comun`: `Sis_Camara` y `Sis_Cinematicas`, enlazados detrás de `Sis_Jugador` en Santuario y `Escena_Mapa`. Capa nueva `Cine`. Se va la extensión `SmoothCamera`.

## Fases 116 a 119: base modular, almacén, comparar y menús (`Docs/24`, ADR-051 a 054)
`Sis_Menu_Comun` = `lsMenu`; `Sis_Config_AudioVideo` = `lsOpciones` + `lsIdioma` (ahora se enlaza en Sis_EstadosGame, antes del menú de pausa). Fuera: los botones, popups, sliders e interruptores viejos, 7 diseños externos, 2 extensiones y 10 imágenes sin uso. Lo que documentos anteriores digan de `Menus.Estado.UI`, `Popup` o `PausaBotonTexto` es historia.

## Fase 120: parpadeo del menú y error de color
- `lsMenu` v2: las formas se dibujan en cada fotograma. Antes solo al cambiar algo, y el motor las borra siempre.
- Ficha de comparar: las filas sin borde pasaban `null` a `setOutlineColor`, que corta el juego.
- Intro: la nieve se anima con un solo tween, que se quita al terminar o al saltarla. Fuera `Menus.Estado.Intro.NoiseActual`.
- `sim.js`: los colores se comprueban como en el motor y los dibujos se borran entre fotogramas. Con el proyecto anterior reproduce los dos fallos.

## Fases 121 a 125: sonido, tele, estamina, recarga y limpieza (`Docs/25`, ADR-055 a 057)
Todo por `lsSonido` y `DatosGame.Transiciones`; HUD de estamina y recarga nuevos; `assets/` por tipo. Los guiones `Herramientas/fases/*` y `santuario.py` que se citan más arriba están en el historial de git. Sin probar en GDevelop.

## Fases 126 a 128: niveles 3D por tiles, zonas de botín y HUD (`Docs/26`, ADR-058 a 061)
- Nuevo externo `Sis_Nivel` (carpeta 3 Gameplay comun), enlazado en `Escena_Mapa`. Objetos `Muro3D` y `LuzNivel`. Escenas `Mapa_Nivel0` y `Mapa_Nivel1`.
- Datos nuevos: `DatosGame.Temas`, `ZonasBotin`, `Config.HUD`, `Mapas.<Id>.Tema`, `Mapas.<Id>.Ficha.ZonasBotin`; variable `Botin` en `ZonaTrigger`.
- Retirado: objeto `PanelArma` y su imagen, grupo «Ocultar Huds» del Santuario y los tweens de opacidad de los tilemaps.

## Fases 129 y 130: niveles 2D, luz, puertas y limpieza (`Docs/26` y `27`, ADR-062 y 063)
- Nuevo externo `Sis_Puertas` (carpeta 3 Gameplay comun), enlazado en `Escena_Mapa` tras `Sis_Jugador`. `Sis_Nivel` se enlaza también en `Santuario`. Objetos `Puerta` y `SombraMuro`; `LuzNivel` con variables `Radio` y `Color`. Capa `Avisos`.
- Datos nuevos: `DatosGame.Puertas`, `Enemigos.<X>.IA.Puertas`, `Temas.<T>.SinSombra`, `Temas.Santuario`, `Interaccion.Tipos.Puerta`, cuatro sonidos `Puerta*` (reutilizan archivos que ya estaban).
- Retirado: escenas `Mapa_Gasolinera` y `Mapa_Mina` con sus datos, textos, sonidos e imágenes; `Muro3D`; `Traspasables`; `Sis_Mundo_Comun`; `Herramientas/mina.py`.
- `Mejora_AccesoMina` pasa a `Mejora_AccesoNivel1` (la carga convierte las partidas viejas), `Mis_Mina` a `Mis_Nivel1` y `Mis_Limpieza` es del Nivel 0.

## Fase 131: cono de visión, mensajes, interiores, patrullas y Santuario nuevo (`Docs/28`, ADR-064 a 066)
- Librerías nuevas: `lsMensajes` (Sis_UI_HUD), `lsInterior` (Sis_Nivel), `lsPatrullas` (Sis_Enemigos). Objetos: `LuzCono`, `UI_Mensaje`, `Explorador`, `UnidadPesada`, `Umbral` (Santuario). Variables `Interior` y `Nombre` en `ZonaTrigger`.
- Datos nuevos: `Config.Mensajes`, `Interiores`, `Temas.<T>.Cono`, `Mapas.<Id>.Patrullas`, `Config.IA.AvisaGrupo`, `IA.Alarma`, `Combate.Arma.Azar` y `.Proyectil`, cinco `Encuentros.Ronda_*`, `Lanzamisiles` y su munición.
- Cambios de nombre: `Textos.ZonasBotin` → `Textos.Zonas`; `Config.Combate.CosteCorrerCombate` → `CosteCorrer`. Retirado: `Interaccion.Tipos.Aviso` y las tres imágenes del Santuario viejo.
- Niveles 0 y 1 rehechos con el generador (no tenían retoques a mano): mismo plano, con zonas oscuras, rutas y menos guardias sueltos.
