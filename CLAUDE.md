# CLAUDE.md — Lost Signal

Instrucciones permanentes para cualquier sesión que trabaje en este proyecto. Léelo entero antes de tocar nada.

## 1. Identidad y dirección

- **Proyecto:** Lost Signal, juego 2D top-down hecho en **GDevelop 5.6.289** (`gdVersion` del JSON). El jugador es un **robot con cabeza de televisor**.
- **Estado actual (14-dic-2026, fase 31, probado en GDevelop hasta la fase 30):** base de extracción jugable: Santuario (`Santuario`) con alijo, cajas y vendedores; mapas `Mapa_Gasolinera` y `Mapa_Mina` unidos por portales con estado por expedición; inventario por cuadrícula; equipo Cabeza/Brazos/Torso/Piernas + 3 complementos + mochila; 3 ranuras de uso rápido (Q/E); supervivencia (integridad, daño estructural, estados); enemigos con IA, jefes y loot; controles táctiles opcionales.
- **Dirección nueva:** **juego de extracción PvE**, single player primero, con arquitectura preparada para multijugador futuro (sin networking todavía).
- **Loop objetivo:** Santuario → preparar → elegir mapa → expedición (explorar, combatir, lootear) → extraer → volver y gestionar recompensas.
- **Regla de riesgo:** extraer = conservar lo transportado; morir = perder el botín de la expedición. La progresión permanente vive separada del inventario transportado.
- Fase actual del proyecto y pendientes: ver `Docs/08_MIGRATION_ROADMAP.md`.
- **Desde el 11-dic-2026 se trabaja en `Lost_Signal_Extraction.json`** (base de extracción: sin Señal, perks, NPC, oleadas ni puntos; inventario, alijo, contenedores, director y extracción). `Lost_Signal.json` queda congelado como referencia. Ver `Docs/10_BASE_EXTRACCION.md`; `Docs/01`–`03` describen el archivo original.

> Inventario, dependencias y roadmap vigentes: `Docs/11_AUDITORIA_FASE0.md` y `Docs/08`. Herramientas y validadores en `Herramientas/` (ADR-017).

## 2. Arquitectura general (resumen)

Detalle real en `Docs/01_CURRENT_ARCHITECTURE.md`; objetivo en `Docs/05_TARGET_ARCHITECTURE.md`.

- 1 archivo de proyecto: `Lost_Signal_Extraction.json`, versionado con git (rama de trabajo + PR por bloque).
- 4 escenas: `Menu_Principal` (primera), `Santuario`, `Mapa_Gasolinera` y `Mapa_Mina` (los mapas solo enlazan `Escena_Mapa`).
- Eventos externos `Sis_*` incluidos por `Link`; la lógica vive en ellos, no en las escenas.
- Bloques JavaScript para algoritmos y librerías `ls*` (contratos y orden de arranque: `Docs/13_LIBRERIAS.md`).
- 9 variables globales raíz: `DatosGame`, `Partida`, `Perfil`, `ConfigGame`, `Temporal`, `Input`, `Menus`, `Mapa`, `Interaccion`.
- Capas de estado objetivo: **Definiciones** (datos de diseño, solo lectura) / **Perfil** (persistente) / **Expedición** (estado de la run) / **Presentación** (UI).

## 2b. Modularidad (regla de oro: contenido = datos, no código)

Todo lo que se añade a menudo vive en `DatosGame` y lo leen sistemas genéricos. Para añadir contenido **no se tocan eventos ni JS**:

| Quiero añadir… | Dónde | Lo usa |
|---|---|---|
| Objeto (item) | `python3 Herramientas/nuevo_item.py` (copia uno del mismo tipo; `--loot Tabla=Peso`) o `DatosGame.Items.<Id>` a mano (Tipo: arma, municion, reparacion, pieza, material, valor…) | `lsInv` (Sis_Objetos) |
| Botín | `DatosGame.TablasLoot.<Tabla>.Entradas` (`ItemId: ""` = entrada "nada"). Comprobar ids con `val/datos.py` | contenedores y enemigos |
| Tipo de contenedor | `DatosGame.Contenedores.<Tipo>` | Sis_Contenedores |
| Enemigo | `python Herramientas/nuevo_enemigo.py` (variante de uno existente: objeto + grupo + Cuerpo + datos). Todo está en `DatosGame.Enemigos.<Objeto>` por categorías (ADR-041, `Docs/22` §2): `Config` (nombre, aspecto), `Stats`, `Equipo`, `Combate`, `IA`, `Loot`, `VFX`. Para otro dibujo, cambiar sus animaciones en GDevelop. Comprobar con `Herramientas/val/enemigos.py` | `lsEnemigos`, `lsIA`, `lsArmas`, `lsFx` |
| Vendedor | `DatosGame.Vendedores.<Id>` (Nombre, Color, Compra, FactorCompra, Ancho/Alto, Vende) + instancia de `Vendedor` (Santuario) con variable `Id` | `lsComercio` (Sis_Comercio), inventario |
| Precio / moneda | `DatosGame.Items.<Id>.Valor` (venta = Valor × FactorCompra), `DatosGame.Economia` | `lsComercio` |
| Pieza del robot (Cabeza/Brazos/Torso/Piernas) | `DatosGame.Items.<Id>` `Tipo:"pieza"`, `Parte`, y `Mod` = `{Integridad, Proteccion, Velocidad (x), Resist{Estado:0-1}, Arma{Mult{Stat:x},Suma{Stat:+}}}` (piezas viejas: `BonusMaxima`/`Armadura`). Peso: `Peso` (kg; > 0 manda, si no `Config.Peso.PorTipo`) y `Mod.CargaMax`. Reservados sin efecto: `Requisitos`, `Efectos` | `lsRobot.modulos/mod/resumen/comparar` (salud.js); no cambian el sprite |
| Complemento (3 huecos Acc1-3) | `Items.<Id>` `Tipo:"complemento"` con el mismo `Mod`; hueco `Equipo.Acc<N>` (`Acepta:"complemento"`). No confundir con `accesorio` (mejora de arma) | igual que pieza |
| Hueco de equipo en pantalla | `DatosGame.Jugador.Equipo.<Hueco>.Pos {Col, Fila}` y `Etiqueta` (sin `Pos`: disposición vieja) | Sis_Inventario |
| Hueco de equipo | `DatosGame.Jugador.Equipo.<Hueco>` (Acepta, Parte, Ancho, Alto) | inventario, expedicion, guardado |
| Botón táctil | `DatosGame.Config.Tactil.Botones.<Nombre>` (X, Y, R, Texto, Accion = `Input.<Accion>`) | controles_tactiles (Sis_Input) |
| Texto de interfaz | `DatosGame.Textos.<Pantalla>.<Clave>` | todos |
| Mapa | (ADR-021: los mapas existentes se editan en GDevelop; el generador solo crea nuevos y se niega a rehacer uno existente salvo `--rehacer`) `python Herramientas/nuevo_mapa.py` con un generador (copia de `Herramientas/mina.py`; ver `Herramientas/LEEME.md`), o a mano: duplicar la escena `Mapa_Mina` (sus eventos = solo `Enlace a Escena_Mapa` + lo propio, p. ej. su música), cambiar tiles e instancias + `DatosGame.Mapas.<Id>` con `Escena`. Cajas y enemigos con `Id` único. Comprobar con `val/mapa.py` | Escena_Mapa (carpeta "0 Escenas") |
| Sistema nuevo para todos los mapas | un externo nuevo + un enlace dentro de `Escena_Mapa` (en su orden) | todos los mapas |
| Comportamiento de un enemigo (ADR-038, `Docs/20` §0) | `Enemigos.<X>.IA {Movimiento melee / rango / fijo (torreta), Perfil, Deteccion {…, Reaccion s, Busqueda px, Avisa px}, Patrulla {Radio, Espera, Velocidad}}`. Patrulla por puntos: objetos `PuntoPatrulla {Ruta, Orden}` en el mapa y `Colocacion.Ruta` en la instancia del enemigo. Reparto del trabajo: `Config.IA`. Estados propios (jefes) = entrada en `lsIA.PERFILES` + `Perfil` en `Jefes.<Id>` o `Enemigos.<X>.IA`. Depurar: `ConfigGame.Debug.IA` | `lsIA` (Sis_Enemigos) |
| Enemigo de otro tamaño (fase 99, ADR-039, `Docs/21`) | Nada: `lsNav` saca por dónde cabe de su máscara de colisión × `Escala`. En el objeto, Pathfinding con celda 16, margen 0 y suavizado 0. `val/enemigos.py` dice por qué pasillos cabe. Usa una función interna de GDevelop: **al actualizar el editor, jugar con `ConfigGame.Debug.IA = 1`**: si la consola dice «MARGENES APROXIMADOS», mirar `Docs/21` §3 | `lsNav` (Sis_Enemigos) |
| Sala de prueba de navegación | un dibujo en `SALAS` de `Herramientas/val/laboratorio.py`; `node Herramientas/val/navegacion.js` la corre sin motor (y un combate con cada robot) | val/laboratorio.js |
| Obstáculo para los enemigos | comportamiento «Obstáculo de pathfinding» en el objeto (hoy `Colisiones` y `Contenedor`); no tocar la separación de `Enemys` (solo `Colisiones`) | Pathfinding, `lsNav.celda` |
| Efecto visual (fase 109, ADR-043) | `DatosGame.VFX.<Id>` {Objeto (partículas o sprite), Animacion, Escala, Color, ColorFin, Cantidad, Flujo, Baja, Duracion (0 = su animación), Z, Sonido, Temblor}. Quién lo usa: `Config.VFX` (`Jugador`/`Enemigo` {Pasos, Impacto, Muerte}, `Disparo`, `Muro`, tope `Max`, `Distancia`), y lo que cambie en `Enemigos.<X>.VFX`, `Jefes.<Id>.VFX`, `Explosiones.<Id>.VFX`. Ambiente de un mapa: `Mapas.<Id>.Ambiente [{VFX, X, Y, Cada s}]`. En JS: `lsFx.crear(scene, id, x, y, angulo)` / `lsFx.rastro(scene, objeto, id, k)`. "" = sin efecto. Comprobar con `val/datos.py` | `lsFx` (Sis_Objetos) |
| Robot / enemigo con arma y equipo (ADR-040/041, `Docs/22`) | `nuevo_enemigo.py` copiando `RobotGuardia` y cambiar: `Equipo {Arma1, Arma2, Cabeza, Torso, Brazos, Piernas, Acc1-3}` (ItemId, "" = vacío; munición infinita), `Combate.Arma {Rafaga, Cadencia x, Recarga x, Dispersion, VelocidadBala x, Giro}`, `Combate.Distancia {Ataque, Minima, Preferida}`, `IA.Tactica {Agresividad 0-1, BuscaCobertura s, Exposicion s, Recuperacion s}`. `Colocacion.Arma` en la instancia cambia el arma de uno. Barra encima: `Config.BarraEnemigo`; `Config.Etiqueta` 0 = su nombre no sale en su cuerpo | `lsArmas` (Sis_Armas), `lsRobot`, `Sis_Enemigos_AtaqueArma`, `lsIA.tirador` |
| Botín de un enemigo (ADR-041) | `Enemigos.<X>.Loot` {Tabla (TablasLoot), Arma 0-1 y Piezas 0-1 (probabilidad de soltar cada cosa que lleva; el arma sale descargada), Municion {Chance, Min, Max} (del calibre de sus armas), Objetos [{ItemId, Chance, Min, Max}]}. Jefes: `Jefes.<Id>.TablaLoot`. Al saquear a un robot sale su equipo en casillas como las del jugador: los huecos de `Enemigos.<X>.Equipo` (ADR-046, `Docs/23` §5) | `lsEnemigos.botin`, cuerpos, Sis_Inventario |
| Paso entre mapas | instancia de `Portal` (`Id`, `Destino` = Id de mapa, `Llegada` = Id del portal de llegada en el otro mapa, `SalidaX/Y`) | portales.js |
| Entrada al mapa desde el selector (fase 114, ADR-048) | instancia de `PuntoAparicion` (invisible; su ángulo = hacia dónde entra). Uno al azar solo en el primer mapa de una expedición nueva; por `Portal`, su `Llegada`. Sin puntos: donde está el `Player` en el editor. Comprobar con `val/mapa.py` | `lsMapa.aparecer` (Sis_Expedicion) |
| Cámara (fase 115, ADR-049, `Docs/23` §1) | `DatosGame.Config.Camara` {Objetivo, Zoom, Suavizado, Adelanto, AdelantoMax, Limites, Capas.<Capa> {Sigue, Zoom}, Escenas.<Escena> {lo que cambie}, Focos.<Id>}. Mirar otra cosa un rato: `lsCamara.foco(scene, id, {ZoomX, Objeto, Id, X, Y, Duracion})` y `null` para volver. Comprobar con `val/datos.py` | `lsCamara` (Sis_Camara) |
| Cinemática (fase 115, ADR-050, `Docs/23` §2) | `DatosGame.Cinematicas.<Id>` {Bloquea, Saltable, UnaVez, Barras, Oculta[], Pasos[{Tipo: Camara / Mover / Texto / Espera / Sonido / VFX, Duracion, Junto}]}; textos en `Textos.Cinematicas`. Se lanza con `Mapas.<Id>.Cinematica`, la variable `Cinematica` de una `ZonaTrigger` o `Temporal.Cinematica.Pedir = "<Id>"` en eventos. Paso nuevo = función en `TIPOS`. Comprobar con `val/datos.py` | `lsCine` (Sis_Cinematicas) |
| Muerte / revivir (fase 113, ADR-047, `Docs/23` §4) | `DatosGame.Config.Muerte {Caido s, Resumen s, Revivir {Integridad 0-1, Inmune s}}`. Revivir = `Player.Estado.Revivir = 1` mientras `EstadosGame.Muerte` = 1 (caído). Fases: 0 vivo, 1 caído, 2 muerto (se cierra la expedición), 3 resumen, 4 saliendo | grupos `Muerte_1..4` (Sis_Jugador_Mapa), supervivencia.js |
| Tiempo de búsqueda (fase 70, ADR-037) | `DatosGame.Config.Saqueo.Revelar {Base, PorCelda, PorRareza, PorValor, Categoria{Cat:x}, Min, Max}` (segundos por objeto, misma fórmula que la recogida del suelo) y `Items.<Id>.TiempoBusqueda` (sobrescribe; 0 = ya descubierto). `Config.Saqueo.CierreDistancia` (px). `Contenedores.<Tipo>.Busqueda` = segundos de la lupa del mundo que precede al panel (fase 72: Caja 0,6, CajaArmas 1, CajaRica 1,5, Cuerpo 0,5; 0 = abre al momento; una caja ya abierta no la repite). Cuerpos: `Contenedores.Cuerpo` | `lsInv.tiempoBusqueda/preparaBusqueda/siguiente/buscar`, contenedores.js |
| Peso y carga (fase 73, bloque B) | `DatosGame.Config.Peso {PorTipo{Tipo: kg}, Curva[{Carga (fracción de CargaMax), Mult}]}`, `Config.Jugador.Base.CargaMax`, `Items.<Id>.Peso` (kg; > 0 manda sobre su tipo), `Items.<Id>.Mod.CargaMax` (mochilas, piezas, complementos) o `Efectos.Stat.CargaMax` de un módulo. Peso = mochila + equipo × cantidad + accesorios (el alijo no pesa). Texto de carga verde < 75 %, amarillo hasta el máximo, rojo por encima. El peso solo PENALIZA (la cuadrícula es el límite): `VelocidadAndar` × mult, `EnergiaDrenaje` ÷ mult y rodar en combate ÷ mult, una sola vez (capa temporal de lsStats); la curva interpola y su último punto es el mínimo (nunca inmoviliza). Comprobar con `val/datos.py` | `lsInv.peso/pesoDe`, `lsStats.carga` (v4), `lsMovimiento.coste` (v3), panel de la mochila |
| Cuerpo de un enemigo nuevo | animación con el nombre del enemigo en el objeto `Cuerpo` (último fotograma de su `death`) | loot_enemigos.js |
| Ruido | `DatosGame.Config.Ruido` (andar, correr, sigilo, buscar, rodar, decae, medidor), `DatosGame.Armas.<X>.Ruido`, `Explosiones.<Id>.Ruido`, `Enemigos.<X>.IA.Deteccion.Oido/Cerca`; otro ruido: `lsIA.ruido(scene, x, y, nivel)` | ruido.js, `lsIA` |
| Accesorio de arma | `DatosGame.Items.<Id>` con `Tipo: "accesorio"`, `Ranura`, `Armas` ([] = todas), `Mult{Stat: x}`, `Suma{Stat: +}`. Ranuras de cada arma: `DatosGame.Armas.<X>.Ranuras`; nombres: `DatosGame.Ranuras` | `lsInv.statsArma`, inventario |
| Arma nueva | `python3 Herramientas/nuevo_arma.py` (crea `Armas.<Id>` + `Items.Arma_<Id>` copiando otra; las armas son solo datos) | Sis_Armas, `lsInv` |
| Proyectil | `DatosGame.Proyectiles.<Id>` (Objeto con AdvancedProjectile, Animacion del objeto, Velocidad ≤ 1000, Escala, `Explosion` = id de `Explosiones`: la bala explota al chocar, fase 96) y `Armas.<X>.TipoProyectil = <Id>`. Comprobar con `val/datos.py` | `lsInv.statsArma` → `Stats.*Proyectil`, Sis_Armas |
| Stat de arma nuevo | campo en `DatosGame.Armas.<X>` y leerlo en eventos como `Expedicion.ArmaActual.Stats.<Campo>` (ya incluye accesorios) | Sis_Armas |
| Jefe | `DatosGame.Jefes.<Id>` (Objeto = enemigo base, Vida/Dano multiplican, Escala, Color, TablaLoot, Nombre, Fases[{Umbral, Velocidad, Dano, Cadencia}]) + `DatosGame.Mapas.<Mapa>.Jefes` [{Jefe, Chance 0-1, X, Y}] | jefes.js |
| Mochila | `DatosGame.Items.<Id>` con `Tipo: "mochila"`, `CapAncho`/`CapAlto` (sin mochila: `Config.Inventario.Mochila` 4x3) | `lsInv.grid("Mochila")`, inventario |
| Transición | `DatosGame.Transiciones.<Nombre>` (Estilo barras/fundido/cortina/glitch, Salida, Entrada, Color); se elige con la variable `Transicion` del Portal o `DatosGame.Mapas.<Id>.Transicion` | transiciones.js (Sis_Escena_Transicion) |
| Sensación de un arma | `DatosGame.Armas.<X>.Feedback` (Sonido, Volumen, TonoMin/Max, Retroceso, Temblor, PausaImpacto); por defecto `Config.FeedbackArma` | feedback_arma.js (Sis_Armas) |
| Sonido de un suceso | `DatosGame.Sonidos.<Nombre>` (Recurso, Volumen, TonoMin/Max) y `lsSonido.tocar(scene, nombre, x, y)`: con posición baja con la distancia (`ConfigGame.Audio.Alcance`) y no se repite encima (`Audio.Repetir`) | `lsSonido` (Sis_Objetos) |
| Barra de vida del HUD | `DatosGame.Config.HUDVida` (posición, colores, zona gris, línea de armadura); texto en `Texto_Vida` | hud_vida.js (Sis_UI_HUD) |
| Integridad / daño estructural | `DatosGame.Supervivencia` (IntegridadBase, IntegridadMinima, EstructuralMax, ProteccionMax, FactorMovTratando, DanoPorDefecto); estado en `Expedicion.Robot` durante la run y `Perfil.Robot {Actual (-1 = llena), Estructural}` en el Santuario (fase 63: extraer no cura; morir = `Supervivencia.TrasMuerte`) | salud.js (`game.lsRobot`), supervivencia.js, expedicion.js |
| Estado negativo (fuga, …) | `DatosGame.Estados.<Id>` (Duracion, Intervalo, DanoTick, MaxApilado, Modo, Sonido) + `Enemigos.<X>.Combate.Efectos.Estados` | supervivencia.js (efecto nuevo distinto de quitar integridad = código allí) |
| Chaleco (armadura con durabilidad) | `DatosGame.Items` Tipo `pieza`, `Parte:"Torso"`, `Proteccion`, `DurabilidadMax`, `Desgaste`, `Velocidad`; ocupa el hueco Torso; durabilidad en `Estado.Durabilidad` | supervivencia.js, salud.js |
| Tratamiento | Tipo `reparacion` (Repara, Estructural, Quita[], TiempoUso, Energia) | supervivencia.js (E usa la ranura de uso rápido elegida; también soltar sobre el robot) |
| Granada / explosión (fase 95) | `DatosGame.Explosiones.<Id>` {Efecto ("Dano"; otro efecto = función en `lsExplosivos.EFECTOS`), Radio, Dano, DanoMin (caída lineal), TipoDano, Muros 1/0, Jugador (x daño; 0 = no), VFX (lo que se ve, suena y tiembla)} + `Items.<Id>` Tipo `arrojadizo` {Explosion, Lanzar {Alcance, Velocidad, Mecha, Objeto, Animacion, Giro}}. Se lanza con E desde el uso rápido (acción `Lanzar`). Comprobar con `val/datos.py` | `lsExplosivos` (Sis_Armas), supervivencia.js |
| Objeto de uso rápido | Tipos permitidos: `DatosGame.Config.UsoRapido.Tipos` (hoy `reparacion` y `arrojadizo`); nº de ranuras `Huecos`; posición del HUD en el mismo bloque. Las ranuras son referencias (`Perfil.Rapido[i]` = ItemId, sin duplicar objetos); la cantidad sale de la mochila; la elegida = `Expedicion.Rapido.Sel`. Un tipo nuevo (granada…) = añadirlo a `Tipos` y su efecto en supervivencia.js | `lsInv.rapido*`, hud_rapido (Sis_UI_HUD), Sis_Inventario |
| Encuentro de zona | `DatosGame.Encuentros.<Id>` = `{Cantidad, Tipos:[{Tipo, Peso}]}` y variable `Encuentro` en la instancia de `ZonaTrigger` (Cantidad de la zona > 0 manda; Tipo del spawner manda). Ids siguen `Zona<IDZona>_<n>`. Comprobar con `val/datos.py` | spawn por zona (Sis_Enemigos) |
| Módulo del Santuario (ADR-032) | `DatosGame.Modulos.<Id>` {Orden, Nombre, Descripcion, Niveles[{Coste{Creditos, ItemId:n}, Requiere[], Efectos, Sustituye[Mejora_*]}]}; efectos: `AlijoFilas`, `Descuento`, `ExtraccionRapida`, `AlmacenCupo{Cat:n}`, `Stat{Atributo:{Suma\|Mult}}`. Se compra en el panel del Ingeniero (`Vendedores.<Id>.Modulos = 1`); nivel en `Perfil.Santuario.Modulos.<Id>.Nivel`; `Requiere` acepta `"Modulo:Nivel"`. Comprobar con `val/datos.py` | `lsModulos` (Sis_Objetos), `lsProgreso` (fachada), `lsStats` |
| Mejora permanente (antigua; los efectos ya salen de los módulos) | `DatosGame.Items.<Id>` `Tipo:"mejora"` con `Efecto {AlijoFilas\|Descuento\|ExtraccionRapida}` (o `{}` = solo desbloqueo) + entrada en `Vende` del Ingeniero (o de quien la venda). Tope en `Config.Progreso`. Se guarda en `Perfil.Progreso.Mejoras` | `lsProgreso` (Sis_Objetos), `lsComercio`, `lsInv.grid` |
| Desbloquear un mapa / una venta | `DatosGame.Mapas.<Id>.Requiere [ItemId de mejora]` / `Vende[].Requiere [...]` | portales.js, `lsComercio.stock` |
| Misión | `DatosGame.Misiones.<Id>` (Objetivos Matar/Recoger/Explorar/Interactuar, Recompensa) + su id en `Vendedores.<Npc>.Misiones`; progreso por expedición, se asegura al extraer. Comprobar con `val/datos.py` | `lsMisiones` (Sis_Objetos), Sis_Comercio, `lsMapa`, Sis_Contenedores, HUD |
| Receta (fabricar) | `DatosGame.Recetas.<Id>` = `{Resultado, Cantidad, Coste {ItemId:n, Creditos:n}, Banco (Id de mesa), Categoria (de `Mesas.<Banco>.Categorias`), Requiere [mejoras]}`. Sale en la lista de su mesa; fabricar es inmediato (material alijo→mochila, créditos); el resultado va a la mochila o, si no cabe, al alijo. Comprobar con `val/datos.py` | `lsComercio.fabricar/filasMesa` (v4), panel de lista de Sis_Inventario |
| Mesa de trabajo (una sola, fase 58) | `DatosGame.Mesas.Taller {Nombre, Categorias.<Cat> {Orden, Requiere["Modulo:Nivel"], Reparar:1}}` + instancia de `MesaTrabajo` (almacén del Santuario) con variable `Id`. Categoría nueva = entrada en `Categorias` + `Textos.Fabricar.Categorias.<Cat>`; cerrada = pestaña con el motivo; `Reparar` = filas de reparación (`Config.Reparacion.CreditosPorPunto`) | Sis_Comercio (F), panel de lista con pestañas |
| Animación de un estado (fase 81) | `DatosGame.Animaciones.<Objeto>.Estados.<Estado> {Anim, Alt}`: `Anim` = animación del objeto ("" = aún sin dibujar), `Alt` = estado que se usa mientras tanto (Rodar → Correr, Sigilo → Caminar). Enemigos sin entrada propia usan `Animaciones.Enemigo` (fase 84: `lsAnim.enemigo` elige Muerte > Aparecer > Atacar > Herido > Caminar/Idle; **Herido** = poner su `Anim` y `Duracion`; la muerte del jugador y de los enemigos sale de `Estados.Muerte.Anim`, que no puede quedar vacía). **Animación de rodar nueva** = añadir la animación al objeto `Player` en GDevelop y poner su nombre en `Animaciones.Player.Estados.Rodar.Anim`; sin tocar eventos. Otros objetos: `game.lsAnim.aplicar(objeto, "Nombre", "Estado")`. Comprobar con `val/datos.py` | `lsAnim` (Sis_Jugador, «Animaciones y sonido») |
| Instalación visible de un módulo (fase 80) | `DatosGame.Modulos.<Id>.Niveles[n].Instalaciones [{Id, Animacion, X, Y, Escala, Color, Sustituye[Id]}]`. Se ven las de los niveles 1..n menos las que otra activa sustituye; objeto `Instalacion` (placeholder tintado): sprite definitivo = animación nueva con el nombre de `Animacion`. Se reconstruyen desde `Perfil.Santuario.Modulos` (borrar y recrear al cambiar un nivel; sin estado propio). Comprobar con `val/datos.py` | `lsModulos.instalaciones/sincroniza` (v2), Sis_Comercio (Santuario) |
| Última posición en el Santuario (fase 78) | `Perfil.Posicion {X, Y, Guardada}`: Santuario la copia al moverte y marca `Guardada = 1`; al empezar la escena el grupo «Posicion del Santuario» coloca al Player ahí (si choca con `Colisiones`/`Solidos`, vuelve a 832,1152) y guarda parado como mucho cada 10 s (temporizador `PosGuardado`). Salir a expedición pone `Guardada = 0` (al volver, punto normal); partidas viejas sin `Guardada` no se aplican. Solo Santuario escribe la posición | Santuario (eventos), `carga_aplicar`, expedicion.js |
| Tienda con trato y categorías (fases 83, 86 y 87) | Categorías: `DatosGame.Config.Comercio.Categorias.<Cat> {Orden, Tipos[]}` (+ `Textos.Comercio.Cat<Cat>` es/en; `Vendedores.<Id>.Categorias` = orden preferido): un Tipo de objeto nuevo entra en una categoría existente o en una nueva; las pestañas salen solas. Cada vendedor abre su panel + dos casillas, Comprar y Vender (con su valor visible); en el diálogo del NPC hay UNA opción «Comerciar» (`Config.NPC.Opciones.Comerciar`); precios = `Vende[].Precio/Coste` y `Valor × FactorCompra`. `lsComercio.trato(id, compra, venta)` es atómico; lo puesto a vender sale de la mochila a `U.trato.venta` (protegido) y vuelve al cerrar; textos `Textos.Comercio.Trato*` | `lsComercio.tratoCuenta/trato/tratoDevolver` (v12), Sis_Inventario |
| Sprite de un objeto del suelo (fase 77) | Mismo nombre que su `Items.<Id>.Icono`: animación en `UI_Inv_Icono` (inventario) **y** en `ItemRecolectable` (suelo); sin Icono se ve `Idle` (key.png, placeholder). Lado mayor en el suelo = `Config.Suelo.Tam`. `val/datos.py` comprueba que existe en ambos | `lsInv.soltar` (v22), Sis_Inventario (tirar), Sis_Expedicion (restaurar) |
| Kit inicial (fase 75) | `DatosGame.Config.KitBasico {Objetos [{ItemId, Cantidad, Hueco?}], Condiciones {SinArma, UnaPorExpedicion}}`: objeto con `Hueco` libre va a ese hueco, si no a la mochila y luego al alijo. Lo entrega el Encargado (opción `Kit`, panel `kit`); `Perfil.Kit {Entregas, UltimaExpedicion}` evita duplicados (arma en equipo, mochila o alijo = no hace falta). Ya no se da al cargar. Comprobar con `val/datos.py` | `lsInv.kitCumple/kitDar/kitEntregar`, `lsComercio.filasKit` |
| Menú de objeto (fase 74) | Tocar (clic y soltar sin mover) o mantener ~0,45 s un objeto del inventario abre `U.ctx` con **Inspeccionar** (solo armas → panel de accesorios, que se cierra al pulsar en vacío o al tocar otro objeto; en tiendas, ficha fija) y **Soltar** (todos los objetos, solo en expedición: tira la pila entera y los accesorios al suelo; en el Santuario avisa `Textos.Inventario.SoloExpedicion`; las tiendas solo Inspeccionar). Arrastrar, clic derecho y doble toque (mover rápido) siguen igual. Ya no se elige el arma solo por pulsarla | Sis_Inventario |
| Lista nueva en el inventario (otro tipo de panel con botones) | una función de librería que devuelva filas `{id, titulo, lineas[], boton, ok, hacer()}` (con `cat`/`catNombre`/`catBloq` salen pestañas) (`hacer` devuelve aviso o `"@cerrar"`), una entrada `DatosGame.Config.UI.Paneles.<tipo> {Lib, Filas, Vacio}` (aspecto: `Config.UI.Lista`) y abrir con `lsInvUI.pedir = {titulo, menu: {tipo, id}}` | Sis_Inventario (panel de lista) |
| Texto largo en el inventario / panel (fase 67) | Nada: pasar el texto entero. `texto(s, x, y, tam, ancho, alto)` envuelve por palabras y corta con "..." lo que no cabe (no reduce la letra); `apila(lineas, x, y, tam, ancho, yMax)` las pone una bajo otra por su altura real. Ancho de la ficha flotante: `Config.UI.Texto.AnchoTip`. No recortar por número de letras | Sis_Inventario |
| Traducción / idioma nuevo | `DatosGame.Idiomas`: código en `Orden` y `Lista.<cod>.Nombre`; textos en `Traducciones.<cod>` = mismo árbol que `DatosGame` pero solo con los textos que cambian (lo que falta sale en español). Plantilla: `Herramientas/fases/fase42_en.json`. Comprobar con `val/datos.py`. Textos nuevos de interfaz: siempre en `DatosGame.Textos`, nunca escritos en eventos | `lsIdioma` (Sis_Config_AudioVideo); botón Idioma en Opciones > General del menú principal |
| Menú principal (botones) | `Menus.Data.Principal.<Menu>` (Etiquetas = claves de `DatosGame.Textos.Botones`, Acciones, Destinos, Inicio/Paso) | Sis_Menu_Principal (generador único) |
| Intro (logo + sintonía CRT) | Fotogramas en `assets/intro/` (objeto `LogoEstudio`); tiempos y CRT final en `Menus.Config.Intro` (EsperaFinal, Salida, Duracion, CRT {Ruido, Curvatura, Velocidad, Contraste}) | Sis_Menu_Principal, grupo Intro |
| Créditos | `DatosGame.Textos.Creditos.Texto` (y su traducción) | Extras del menú principal |
| Atributo base del jugador (velocidad, correr, sigilo, energía) | `DatosGame.Config.Jugador.Base` (los valores salen de `lsStats`; `Player.Movimiento/Sprint` son espejo, no se editan a mano). Capas nuevas = proveedor `(raiz) => {Suma, Mult}` en `lsStats.proveedores` | `lsStats` (Sis_Jugador) |
| Sección o tamaño del almacén (alijo) | `DatosGame.Config.Almacen` {Categorias por Tipo, Orden (General primero), Secciones {Cat:{Ancho,Alto}}; General = `Config.Inventario.Alijo`} y `Items.<Id>.Categoria` para excepciones. Una sola lista `Perfil.Alijo`; cada objeto con `Seccion` (falta = General) y X,Y de la cuadrícula de su sección (ADR-036). Pestañas = secciones; General siempre abierta y por defecto; `Config.Almacen.Desbloqueo {Cat: "Modulo:Nivel"}` abre las demás; sin módulo sus objetos van a General. Terminal del Santuario = `Contenedor` con `Tipo` `Almacen` (abre el mismo alijo que Tab) | `lsInv.categoria/cupo/usado/admite` y `meter` (v12), Sis_Inventario |
| Ficha / peligro de un mapa (ADR-034) | `DatosGame.Mapas.<Id>.Ficha` la genera `python3 Herramientas/indice_mapas.py Lost_Signal_Extraction.json` (cerrar GDevelop; **repetirlo tras editar un mapa**: `val/mapa.py` falla si la firma no coincide). A mano: `Peligro` 1-3 y `Textos.Expediciones.Mapas.<Id>.{Nombre,Descripcion}`. F junto a `TV_MapaSelector` abre el panel | `lsExpediciones` (Sis_Objetos), panel de lista |
| Destinos del Santuario / ficha de expedición (fase 60) | `DatosGame.Config.Expediciones.Salidas` = mapas a los que sale la tele; los demás se alcanzan por sus portales (`Ficha.Portales`) y salen como «se llega desde…». Imagen de la ficha = `Mapas.<Id>.Imagen` (animación de `UI_Inv_Icono`; vacío = marcador). Ficha en el panel: `Config.UI.Paneles.<tipo>.Ficha` = función de la librería | `lsExpediciones` v2 (`rutas`, `filas`, `ficha`) |
| Regla entre acciones del jugador (fase 92) | `DatosGame.Config.Jugador.Acciones.<Id> {Entradas[Input.*], ImpedidaPor[ids], Cancela[ids]}` (Rodar, Disparar, Recargar, Tratar, Dano; `Muerto` solo en ImpedidaPor). Gracia tras un golpe: `Config.Jugador.Gracia` (s, 0 = no; fase 93). El estado sale de las variables de siempre (Rodar.Activo, Curacion.Usando, Armas.Recarga.Recargando, Estado.Actual 3); acción nueva con estado = entrada en `ACTIVA`/`PARAR` de lsMovimiento. Dos activas incompatibles = `Conflicto` (aviso en consola, no empieza nada) | `lsMovimiento.accion/puede/cancela` (v4), `entrada()` al final de Sis_Input |
| Rodar / estado de combate (ADR-035) | `DatosGame.Config.Jugador.Rodar` {Velocidad ≤ 600, Duracion, Coste (en combate), CosteFuera (fuera de combate y Santuario, 0), Recuperacion, Inmune 0/1} (distancia ≈ Velocidad × Duracion), tecla `ConfigGame.Input.Rodar`, botón `Config.Tactil.Botones.Rodar`; `DatosGame.Config.Combate` {TiempoSalida, DistMax, CosteCorrerCombate, CosteCorrerFuera}. Efecto temporal: `Expedicion.Efectos.<Id> {Suma{}, Mult{}}` (lo crea y borra quien lo da) | `lsMovimiento` (Sis_Jugador), `lsCombate` (Sis_Enemigos), `lsStats` v3 |
| Botín de la expedición (fase 61) | Nada que añadir: `Expedicion.Botin {Objetos, Valor, SinValor}` lo calcula Sis_Expedicion (lo que entra en mochila/equipo durante la run; lo que llevabas no cuenta). Valor = `Items.<Id>.Valor` (sin valor = `SinValor`). Resultado: `Expedicion.Resultado.Botin/BotinValor` | expedicion.js, inventario |
| Resumen de expedición (fase 66) | Nada que añadir: Sis_Expedicion rellena `Expedicion.Resultado` (Inicio, Botin, Unidades, Mapas, Duracion, Kills, Jefes, Cajas, Misiones, Listas) con lo ya registrado; textos `Textos.Resumen`; `Config.Expediciones.Resumen` (1 = se abre al volver, una vez por `Resultado.Visto`). Un dato nuevo = campo en `terminar()` + línea en `filasResumen` | `lsExpediciones.filasResumen` (v3), Sis_Comercio |
| Durabilidad (fase 62) | `Items.<Id>.DurabilidadMax` (> 0) y `Desgaste` (armas: por bala gastada; chalecos: por daño absorbido). Sin `DurabilidadMax` = no se desgasta. Estado en `Estado.Durabilidad` de la instancia (falta = llena). Umbrales/colores: `DatosGame.Config.Durabilidad`. A 0: no dispara / no protege / sin efecto; no desaparece; se repara en la Mesa (Reparación) | `lsInv.dur`, `lsRobot.modulos`, supervivencia.js, expedicion.js, `lsComercio.reparables`, panel `equipo` (Tab en la expedición) |
| Servicio médico (fase 63) | Precios en `DatosGame.Config.Medico` {Parcial (puntos), CreditosPorPunto, CreditosPorEstructural}; textos `Textos.Medico`. Panel de lista `medico` (`lsComercio.filasMedico`, confirmar en dos pasos, sin dinero no cobra) | `lsComercio.salud/opcionMedico/curar` |
| NPC con diálogo (fase 64) | `DatosGame.Vendedores.<Id>.Dialogo {Descripcion, Saludo, Retrato (animación de `UI_Inv_Icono`), Charla[], Opciones[Id \| {Id, Requiere[]}]}`; opciones en `Config.NPC.Opciones.<Id> {Accion tienda\|panel\|hablar\|salir, Panel, Id, Cat}` y textos `Textos.NPC`. Opción nueva = entrada en el catálogo (+ texto); servicio nuevo = un panel de lista. Comprobar con `val/datos.py` | `lsComercio.filasNPC/opcionNPC/fichaNPC` (v9), Sis_Comercio, panel `npc` |
| Saqueo / recogida (fase 65) | Tiempo: `Items.<Id>.TiempoRecogida` o `DatosGame.Config.Saqueo.Recogida {Base, PorCelda, PorRareza, Min, Max}` (Max 0 = al momento); `Config.Saqueo.Histeresis` (px). Interactuable de saqueo nuevo = una entrada en `FUENTES` de Sis_Contenedores `{obj, tipo, clase, rango, info(o)}` + `Textos.Expedicion.Clase.<clase>` | Sis_Contenedores, `lsInv.tiempoRecogida` |
| Ordenar / Tomar todo / comparar (fase 89) | Nada que añadir: `lsInv.ordenar` usa el `Orden` de `Config.Comercio.Categorias` (un Tipo nuevo ordena con su categoría); `lsRobot.comparar` lee `Textos.Inventario.StatsArma` para las armas (un stat nuevo en esa plantilla también se compara) | Sis_Inventario |
| Zona rica | caja `Contenedor` con `Tipo` = `CajaRica` (tabla `Contenedor_Rico`) cerca del jefe | contenedores.js |

Reglas:
- Una librería JS por dominio en `runtimeScene.getGame().ls<Dominio>` con `version` (subirla al cambiarla; nunca `v`): `lsInv`, `lsSonido`, `lsProgreso`, `lsMisiones`, `lsMapa`, `lsRobot`, `lsArmas`, `lsFx`, `lsEnemigos`, `lsNav`, `lsIA`, `lsComercio`, `lsIdioma`. Contratos y orden: `Docs/13_LIBRERIAS.md`. Nada de copiar lógica entre externos: se llama a la librería. Quien la use antes de su creador, con guarda.
- En JS, `getAABB()` es el fotograma entero: el cuerpo (máscara) sale de `getHitBoxes()` o `lsNav.cuerpo(obj)`.
- Entrada solo por `Input.*` (Sis_Input). Ningún sistema lee teclas, ratón ni toques directamente; para apuntar se usa `Input.ApuntarX/ApuntarY`.
- Solo `lsNav` llama a `moveTo` (la IA pasa por `lsIA.ir`) del Pathfinding de un enemigo, y un enemigo solo ataca con `IA.Ataca = 1` (lo decide `lsIA`). Sin ruta se para: nunca se teletransporta.
- Sostener y disparar un arma solo pasa por `lsArmas`, sea quien sea el dueño. `Bala.Enemigo` = "" si es del jugador; si no, el nombre del enemigo (esas balas solo hieren al jugador). El choque lo decide solo `lsArmas.balas` (tramo recorrido, ADR-042): nada de `CollisionNP` con `Bala`.
- Partículas y sprites de efecto solo se crean con `lsFx`.
- La cámara del mundo solo la mueve `lsCamara` (nada de acciones de cámara ni zoom en otros sitios; se pide un foco). Solo `lsCine` quita el control al jugador.
- En una instancia de enemigo solo se edita `Colocacion {Arma, Id, Mirada, Ruta}`, con los cuatro campos (ADR-045, `Docs/23` §6).
- La integridad solo la escriben `salud.js` (máxima) y `supervivencia.js` (daño, estados, tratamientos) en `Expedicion.Robot`; `Perfil.Robot` solo lo escriben expedicion.js (al extraer/morir), la carga y el servicio médico (`lsComercio.curar`); Health es un espejo (`Vida.Actual/Maxima`), a 0 mueres (no hay muerte por cabeza). El daño entra en bruto por `Player.Dano.Pendiente` + `Dano.Fuente` (nombre del enemigo).
- El daño a un enemigo entra solo por `Enemys.Dano.Pendiente` + `Dano.Tipo` (eventos) o `lsEnemigos.danar(obj, n, tipo)` (JS); nadie más resta `Stats.VidaActual` (ADR-028).
- El dinero es `Perfil.Creditos` (se guarda). Las compras pueden costar material (`Coste`): sale del alijo y luego de la mochila.
- Lo que se guarda solo está en `Perfil`; la run en `Expedicion`; `DatosGame` no se escribe en juego (única excepción: `lsIdioma` cambia sus textos, ADR-029). No comparar textos visibles en eventos (se traducen): comparar claves o `DatosGame.Textos.*`.
- Saqueo (fases 65 y 70): F en una caja o cuerpo (mapa) hace primero la lupa corta del mundo (`Contenedores.<Tipo>.Busqueda`) y abre el panel **sin pausar** (expedición; el Santuario abre todo descubierto y con pausa como siempre). Cada objeto de `Cajas[Id].Contenido` sin descubrir lleva `Busqueda {Resto, Total}`; se busca uno a la vez en orden de cuadrícula dentro del panel (`lsInv.buscar`); sin `Busqueda` = descubierto (cajas viejas, lo que mete el jugador). El panel se cierra solo al moverte, rodar, recibir daño, alejarte o perder el objetivo; el progreso se conserva. Cajas, cuerpos y suelo pasan por un solo selector en Sis_Contenedores (`FUENTES`); la rueda (`Input.Rueda`) cambia de objetivo y F lo usa. Recoger del suelo (F o clic/toque encima, contorno "Contorno") tarda `lsInv.tiempoRecogida` y se corta al moverte, disparar, recibir daño, alejarte, usar la rueda o abrir el inventario; el objeto entra solo al terminar.
- Pruebas tras cada cambio (desde la raíz): `node Herramientas/val/sim.js Lost_Signal_Extraction.json`, `node Herramientas/val/navegacion.js Lost_Signal_Extraction.json` (si toca enemigos) y `python3 -I Herramientas/val/{mapa,enemigos,librerias,datos}.py Lost_Signal_Extraction.json`. Son pruebas sin motor: lo que dependa del motor se prueba en GDevelop (`Docs/12`).

## 3. Reglas obligatorias de desarrollo

1. Nunca inventes acciones, condiciones, expresiones, comportamientos ni APIs `gdjs`. Usa los tipos internos que ya aparecen en el JSON o en la documentación oficial (wiki.gdevelop.io). Si no puedes verificar algo, dilo.
2. Distingue en todo informe: **hecho comprobado** / **hipótesis** / **no verificable estáticamente**.
3. No reescribas sistemas funcionales sin justificarlo en un ADR (`Docs/07_TECHNICAL_DECISIONS.md`).
4. No borres eventos, objetos, variables ni recursos sin mapear sus referencias (incluidas cadenas dinámicas como `DatosGame.Armas[Player.VariableString(...)]` y `runtimeScene.getObjects(nombre)` en JS).
5. No crees extensiones salvo que un ADR lo apruebe. Si se crea una, debe ser pequeña y legible.
6. No mezcles en una misma tarea refactorización, funcionalidad nueva y balance.
7. Datos de configuración y estado de ejecución van en ramas de variables distintas (ver §5).
8. (ADR-018) Eventos para decisiones de juego y lógica sencilla; JavaScript para algoritmos, geometría y sistemas complejos reutilizables (librerías `ls*`), con cabecera y prueba en `sim.js`. El JS existente se conserva salvo ADR.
9. No cambies convenciones existentes sin documentar la migración.
10. Valida el JSON tras cada modificación (ver §6).
11. Decisiones arquitectónicas importantes → ADR en estado *propuesta* → aprobación del usuario → implementación.
12. Mantenible antes que ingenioso.

## 4. Convenciones de nombres (existentes; respetarlas)

- Eventos externos: `Sis_<Dominio>` (sistemas base), `Perks_<Escena>_<Parte>` (módulo perks). Nuevos: `Sis_<Dominio>` en PascalCase sin tildes.
- Carpetas de **objetos** (fase 85): global `Assets/` = `1 Jugador`, `2 Armas`, `3 Enemigos`, `4 Saqueo`, `5 Mundo`, `6 Interfaz`; en cada escena `1 Tiles` primero y luego `2 Servicios`/`2 Temporal`/`3 ...`. Objeto nuevo = en la carpeta de su sistema, nunca suelto (`val/datos.py` lo comprueba).
- Carpetas de eventos externos (en `Lost_Signal_Extraction.json`): `1 Nucleo`, `2 Menus`, `3 Gameplay comun`, `4 Combate`, `5 Objetos`, `6 Expedicion`. Cada externo nuevo va en su carpeta; ver `Docs/10_BASE_EXTRACCION.md`.
- Grupos de eventos dentro de un externo: `Sis_<Dominio>_<Subsistema>` (p. ej. `Sis_Armas_Disparo`). Todo evento de primer nivel va dentro de un grupo con nombre (fase 39); el comentario que lo explica es su primer evento.
- Diseños externos de interfaz: `UI_<Pantalla>` / `UI_Hub_<Pantalla>` / `UI_Menu_<Pantalla>`.
- Objetos de interfaz: `UI_<Pantalla>_<Elemento>`. Escenas: `Menu_*`, `Santuario`, `Mapa_<Nombre>`.
- Variables: PascalCase, sin tildes ni eñes en claves nuevas (hay legado: `UI_Señal`, `TextoDaño`, `DañoJugador`; no renombrar sin ADR).
- Comentarios-ancla existentes: `[PERKS-HOOK]`, `[MAPA-CARGA]`, `[TRANSITO-GUARDAR]`, `[TRANSITO-RESTAURAR]`, `[TEXTOS]`. Úsalos para buscar acoples.
- Ids de contenido: `Perk_<Nombre>`, armas por clave de `DatosGame.Armas` (`Pistola`, `Rifle`, `Escopeta`, `SKD9`, `SB24`, `SK9`, `Latigo`). El nombre de objeto de enemigo = clave en `DatosGame.Enemigos`.

## 5. Organización de datos y archivos

- `Lost_Signal.json`: proyecto. `Lost_Signal.json.autosave`: autoguardado del editor (no editar).
- Recursos en la raíz y en `assets/`. Fase 44: borrados los archivos y recursos sin uso (siguen en el historial de git). Todo archivo de recurso que quede está referenciado.
- `Docs/`: documentación técnica (este sistema documental). `CLAUDE.md`: este archivo.
- Separación de estado (objetivo, ver ADR-002):
  - `DatosGame.*` → **definiciones** (no se escribe en tiempo de juego). Hoy se viola: `DatosGame.Armas.*.Cargador/Reserva/Dano` y `DatosGame.Oleadas.Estado` son estado de ejecución.
  - `Perfil.*` → **persistente** (único origen de lo que se guarda).
  - `Expedicion.*` (nuevo) → estado de la run; se descarta o se liquida al terminar.
  - `Temporal.*`, variables de escena `UI.*` → presentación/temporales.

## 6. Protocolo de modificación del JSON

1. Cierra GDevelop (o confirma que el usuario lo tiene cerrado) antes de escribir el archivo; si el editor guarda después, pisa los cambios.
2. Copia de seguridad: git (commit antes de tocar). No se usan copias en `Backups/` (petición del usuario).
3. Edita con un parser JSON (Python `json`), nunca con regex sobre texto, salvo cambios triviales verificados.
4. Escribe con `ensure_ascii=False`, misma indentación que el original (2 espacios), UTF-8, sin reordenar claves ni arrays (el orden de eventos es el orden de ejecución).
5. Copia la forma de instrucciones y eventos de nodos hermanos ya existentes del mismo proyecto.
6. Validación estática obligatoria (ver §7) y diff acotado a lo previsto.
7. Informa: qué cambió (ruta de evento), qué se verificó y qué queda por probar en el editor.

## 7. Reglas de validación

Tras cada cambio, comprobar como mínimo:
- El JSON parsea.
- Todos los `Link.target` existen en `externalEvents`.
- Todo objeto usado por un externo existe (global o de cada escena que lo incluye).
- No hay nombres duplicados en el mismo ámbito.
- Las variables nuevas están declaradas (el proyecto usa sintaxis simplificada).
- Si se tocó persistencia (ADR-019): cambio aditivo compatible = sin subir versión y con carga tolerante; cambio incompatible = migración en `carga_aplicar` o política escrita.
- Prueba manual en GDevelop: abrir proyecto, previsualizar las escenas afectadas, revisar consola del depurador.
Los scripts de auditoría de la Fase 0 están descritos en `Docs/09_WORKFLOW.md`.

## 8. Restricciones de rendimiento

- Objetivo 60 FPS (`maxFPS` 60, `minFPS` 20). Ventana 1280×720, `scaleOuter`, pixel rounding.
- Evitar `ForEach` sobre grupos grandes cada fotograma si una condición previa puede filtrar; hoy `Sis_Mapa` hace varios `ForEach Enemys` por frame.
- Limitar `Create`/`Delete` por fotograma (balas, partículas, textos de daño). Considerar reutilización antes de añadir más efectos.
- Pathfinding: recalcular destino con temporizador (patrón existente `ActualizarPath` > 0.6 s). Mantenerlo.
- Sin iluminación desde la fase 43 (la capa `Lighting` hacía parpadear los tilemaps). No volver a añadir luces sin medir ni probar el parpadeo.
- No serializar JSON (ToJSON / JSON.stringify) cada fotograma; solo en puntos estables (fin de expedición, salir del Santuario).

## 8b. Problemas conocidos (12-dic-2026), por prioridad

1. (Mitigado: git) El editor guarda el mismo JSON: no escribir el archivo con GDevelop abierto. El `.autosave` ya no se versiona (`.gitignore`).
2. `Sis_Enemigos` hace 13 `ForEach` sobre enemigos por fotograma. Revisado en fase 23: todos filtran por variable primero (coste lineal); lo caro es el Pathfinding, ya repartido. Medir con el profiler antes de tocarlo.
3. (Fase 9: mitigado) Variables de enemigo: `Skorn` es la plantilla; `val/enemigos.py` avisa si otro enemigo difiere. Sigue siendo una copia por objeto (GDevelop lo exige para el grupo).
4. (Fase 9: hecho) Escena renombrada a `Mapa_Gasolinera` (`DatosGame.Mapas.Gasolinera`).
5. 16 de 23 objetos sin icono (`Icono` vacío): el inventario muestra texto. Faltan sprites.
6. (Fase 9: ñ quitadas de identificadores) Quedan tildes en nombres de recurso que son nombres de archivo PNG (`sin título…`): no tocar sin renombrar el PNG. Los PNG sin referenciar se borraron en la fase 44 (petición del usuario).
7. (Fase 35: HUD reordenado, sin probar en el motor) `Texto_Vida` sigue siendo pequeño; si el texto de estados no cabe, subir su tamaño en el editor.
8. Táctil: no se activa solo en móvil; hay que encenderlo en Opciones. Sin probar en un dispositivo real.
9. GDevelop guarda las estructuras en orden alfabético: `DatosGame.Jugador.Partes` sale Cabeza, Piernas, Torso en el inventario. Si importa el orden, añadir un campo `Orden`.
11. Expedición multi-mapa (fase 29): los enemigos de zona también se guardan (Id `Zona<IDZona>_<n>`, `Vivos` con `Tipo`). Se conserva posición y vida; la IA vuelve a guardia. Colocados y jefes igual: `Muertos` (también si desaparecen sin pasar por Muriendo) y `Vivos` (posición y vida) vía `lsMapa.seguir`.
12. Un arma con accesorios tirada al suelo suelta los accesorios aparte (el suelo solo guarda ItemId/Cantidad/Cargador). Vender un arma con accesorios los pierde: quitarlos antes.
13. Jefe = mismo objeto que su enemigo base, más grande y teñido. Sin barra de vida propia en el HUD.
10. Enemigos: el paso por huecos pequeños está confirmado en GDevelop (22-dic). El resto de las fases 97-115 (robots, balas, cobertura, efectos, sonido, restos de robots, muerte, entradas, cámara, cinemáticas) sigue sin probar en el motor: tablas en `Docs/12`.

## 9. Procedimiento para futuras sesiones

1. Lee este archivo y `Docs/09_WORKFLOW.md`. Luego solo los documentos relevantes para la tarea.
2. Comprueba si `Lost_Signal.json` cambió desde la última auditoría (hash en `Docs/09_WORKFLOW.md` §Estado). Si no cambió, **no re-audites**: confía en `Docs/01`–`Docs/03`.
3. Una sesión = un objetivo concreto del roadmap (`Docs/08`). Trabaja en unidades pequeñas y verificables.
4. Antes de decisiones arquitectónicas: ADR propuesto. Las técnicas rutinarias y reversibles no requieren aprobación.
5. Al terminar: actualiza `Docs/08` (progreso), `Docs/07` (si hubo decisiones), los documentos afectados, el hash de `Docs/09` y §8b si cambian los problemas.
6. Preferencias del usuario: cambios mínimos y completos (modo *ponytail*) y respuestas cortas y simples (modo *caveman*). Trabaja en español.

> 12-dic-2026: `Lost_Signal.json` (original congelado) se borró del disco a petición del usuario. Sigue en el historial de git (commit `8dd703d`, `git show 8dd703d:Lost_Signal.json`). Las referencias a él en `Docs/` son históricas. Único archivo de trabajo: `Lost_Signal_Extraction.json`.

> Teclas: no usar Ctrl con WASD (Ctrl+W cierra la ventana/pestaña, Ctrl+D es marcador). Sigilo = `c` alterna (`ConfigGame.Input.Sigilo`, fase 59). Uso rápido: `q` cicla la ranura (`Input.Rapido`), `e` usa la elegida (`Input.Curar`, `EtiquetaCurar`). Diagnóstico de cajas: `ConfigGame.Debug.Cajas = 1` escribe en consola por qué se corta o no empieza una búsqueda.

> Fase 18: variables de cadena sin valor = "" (no "0"). Tweens de opacidad = `AddObjectOpacityTween3` (capacidad `Opacity`); no usar los `...Tween2` ocultos. Un tween o sonido en un evento sin `Trigger Once` se relanza cada fotograma (causaba el parpadeo de tilemaps).

> Fase 26: `runtimeScene.getObjects(n)` devuelve la lista VIVA del motor y `deleteFromScene()` saca el objeto de ella al instante: nunca borrar dentro de `getObjects(n).forEach(...)` ni `for...of`; recorrer `getObjects(n).slice()`. `val/sim.js` (ahora en `Herramientas/val/`) imita ese comportamiento. Destinos de ruta: `lsNav.celda` comprueba que el destino cabe (huella del cuerpo en la rejilla de 16 px) antes de llamar a `moveTo`.


> Fase 27: equipo = Cabeza, Brazos, Torso, Piernas (`pieza`), Mochila (aparte, junto al Torso), y 3 complementos (el hueco Armadura se retiró en la fase 29: los chalecos son piezas de Torso). Todo lo que modifica al robot sale de `lsRobot.modulos(raiz)` (v2); no leer piezas por otro camino. Lo que no cabe al cargar (mochila más pequeña) pasa al Alijo y, si tampoco cabe, a `Perfil.Excedente`; nunca se borra. `Perfil.Version` sigue en 3 (cambios aditivos).

> Fase 28: uso rápido = 3 ranuras (`Perfil.Rapido`, referencias por ItemId, se guardan). Q cambia de ranura, E usa solo la elegida; vacía, sin existencias o sin efecto no gasta nada. Ya no hay auto-elección de la mejor reparación. `Perfil.Rapido` es una preferencia: la edita el inventario también durante la expedición (excepción a "solo Sis_Expedicion escribe Perfil en la run"; no mueve objetos).

> Fase 29: sin hueco `Armadura` (migración en carga: chaleco viejo → Torso, o alijo si está ocupado; lo que no encaja en su hueco al cargar va al alijo, nunca se borra). Enemigos de zona vivos se conservan por expedición. Pruebas manuales en el motor: `Docs/12_PRUEBAS_GDEVELOP.md`.
