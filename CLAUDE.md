# CLAUDE.md — Lost Signal

Instrucciones permanentes para cualquier sesión que trabaje en este proyecto. Léelo entero antes de tocar nada.

## 1. Identidad y dirección

- **Proyecto:** Lost Signal, juego 2D top-down hecho en **GDevelop 5.7.290** (`gdVersion` del JSON). El jugador es un **robot con cabeza de televisor**.
- **Estado (28-dic-2026, fase 300, `Docs/42`):** extracción jugable. Santuario en una sala partida en tres (taller y módulos al oeste, expediciones en el centro, mercado al este; `Docs/28` §6) y dos niveles backrooms **sin fin** (`Mapa_Nivel0`, `Mapa_Nivel1`) unidos por portales, con luz, puertas, zonas de botín, interiores y patrullas. Salidas con condición (corriente, pago, tiempo, ruido), salas con llave, máquinas por módulo, caja fuerte y una sola pantalla de resultados. Seis calidades con su color, banco de desguace, eventos al azar por mapa y 30 armas (`Docs/35`). Cada expedición reparte salidas, puntos de interés, cajas y enemigos por reglas y semilla (`Docs/37`). Etapa de **estabilización**: la lista única de tareas es `Docs/08` (EST-nn); no se añade contenido por cantidad. Inventario por cuadrícula, equipo por piezas, uso rápido, supervivencia, enemigos y robots con IA común, misiones por datos con eventos en mapas, botín suelto, módulos, idiomas (es/en), táctil opcional. Lo probado y lo que no: `Docs/12`.
- **Dirección nueva:** **juego de extracción PvE**, single player primero, con arquitectura preparada para multijugador futuro (sin networking todavía).
- **Loop objetivo:** Santuario → preparar → elegir mapa → expedición (explorar, combatir, lootear) → extraer → volver y gestionar recompensas.
- **Regla de riesgo:** extraer = conservar lo transportado; morir = perder el botín de la expedición. La progresión permanente vive separada del inventario transportado.
- Fase actual del proyecto y pendientes: ver `Docs/08_MIGRATION_ROADMAP.md`.
- **Desde el 11-dic-2026 se trabaja en `Lost_Signal_Extraction.json`** (base de extracción: sin Señal, perks, NPC, oleadas ni puntos; inventario, alijo, contenedores, director y extracción). `Lost_Signal.json` queda congelado como referencia. Cambios fase a fase: `Docs/10_BASE_EXTRACCION.md`.

> Índice de la documentación: `Docs/README.md`. Lo superado está en `Docs/historico/` (no leer salvo que haga falta el porqué de algo viejo). Herramientas y validadores en `Herramientas/` (ADR-017).

## 2. Arquitectura general (resumen)

Librerías, orden y estado: `Docs/13_LIBRERIAS.md`; principios: `Docs/05_TARGET_ARCHITECTURE.md`.

- 1 archivo de proyecto: `Lost_Signal_Extraction.json`, versionado con git (rama de trabajo + PR por bloque).
- 14 escenas: `Menu_Principal` (primera), `Santuario`, `Mapa_Nivel0`, `Mapa_Nivel1` y `Mapa_Centro` (ciudad de prueba con edificios por pisos, ADR-150; se llega por el Nivel 1), y los cuatro de prueba del generador, `Mapa_Bosque`, `Mapa_Campo`, `Mapa_Alcantarillas` y `Mapa_Comercio` (EST-30 y 34), más las cinco de las demostraciones por sectores, `Mapa_Bunker` (con `_B` y `_C`), `Mapa_Paramo` y `Mapa_Base` (`Docs/39`) (los mapas solo enlazan `Escena_Mapa`).
- Eventos externos `Sis_*` incluidos por `Link`; la lógica vive en ellos, no en las escenas. `Sis_Base` es **siempre el primero** (`lsDatos`, `lsJugador`).
- Bloques JavaScript para algoritmos y librerías `ls*` (contratos y orden de arranque: `Docs/13_LIBRERIAS.md`).
- 10 variables globales raíz: `DatosGame`, `Partida`, `Temporal`, `ConfigGame`, `Perfil`, `Input`, `Menus`, `Mapa`, `Interaccion`, `Expedicion`.
- Capas de estado objetivo: **Definiciones** (datos de diseño, solo lectura) / **Perfil** (persistente) / **Expedición** (estado de la run) / **Presentación** (UI).

## 2b. Modularidad (regla de oro: contenido = datos, no código)

Todo lo que se añade a menudo vive en `DatosGame` y lo leen sistemas genéricos. Para añadir contenido **no se tocan eventos ni JS**:

**La tabla «quiero añadir… → dónde» está en `Docs/GUIA_CONTENIDO.md`.** Búscala antes de tocar nada (`grep -i "<lo que sea>" Docs/GUIA_CONTENIDO.md`): casi todo ya es un dato.

Reglas:
- Una librería JS por dominio en `runtimeScene.getGame().ls<Dominio>` con `version` (subirla al cambiarla; nunca `v`): `lsInv`, `lsSonido`, `lsProgreso`, `lsMisiones`, `lsMapa`, `lsRobot`, `lsArmas`, `lsFx`, `lsEnemigos`, `lsNav`, `lsIA`, `lsComercio`, `lsIdioma`, `lsMenu`, `lsOpciones`, `lsNivel`, `lsReparto`, `lsCarto`, `lsMapaPanel`, `lsInterior`, `lsMensajes`, `lsMarcas`, `lsPatrullas`, `lsPuertas`, `lsDatos`, `lsJugador`, `lsBucle`, `lsVision`, `lsExtraccion`, `lsResumen`, `lsSensores`, `lsTactil`, `lsClima`, `lsPeligro`, `lsPatrones`, `lsRed`, `lsEspejos`, `lsInicio`, `lsViaje`, `lsTiempo`, `lsDimension`, `lsDirectorExpedicion`. La interfaz del inventario va por partes (`game.lsInvPartes.<Nombre>`, ADR-105): un panel o una acción nueva es una parte, no más código en el núcleo; se dibuja con `K.marco`, `K.cabecera` y `K.boton` (`Config.UI`, fase 200), sin colores propios. Qué necesita cada librería para llevársela a otro juego: `Herramientas/piezas.py`; dos que se necesiten a la vez es un error. Contratos y orden: `Docs/13_LIBRERIAS.md`. Nada de copiar lógica entre externos: se llama a la librería. Quien la use antes de su creador, con guarda.
- Una librería grande va en piezas (ADR-130): núcleo + bloques `// [pieza de lsX] Nombre: …` justo detrás; lo privado compartido, en `lsX.dentro`; lo de cada fotograma, en `Paso`. Lo nuevo con tema propio es una pieza. `val/librerias.py` falla si un bloque pasa de 24 mil letras: se saca una pieza, no se sube el tope. Cómo: `Docs/13`.
- En JS, `getAABB()` es el fotograma entero: el cuerpo (máscara) sale de `getHitBoxes()` o `lsNav.cuerpo(obj)`.
- `DatosGame` se lee en JS con `game.lsDatos.leer("Rama.Sub")` (copia compartida, **solo lectura**: para cambiar algo, haz tu copia). Nada de `toJSObject()` de datos de diseño en cada fotograma (ADR-068).
- `Player` es siempre el jugador de esta pantalla. Una regla que valga para cualquiera (a quién ve un enemigo, quién dispara una zona) pregunta a `game.lsJugador` (`cercano`, `todos`), no a `getObjects("Player")[0]` (ADR-069, `Docs/29` §3).
- En un mapa sin fin las coordenadas crecen: no compares con el tamaño del mapa ni con posiciones fijas; usa `lsBucle.cerca` (ADR-067).
- Entrada solo por `Input.*` (Sis_Input). Ningún sistema lee teclas, ratón ni toques directamente; para apuntar se usa `Input.ApuntarX/ApuntarY` y en los menús `Input.Menu*`. Las teclas se pueden cambiar en Opciones: en pantalla se escribe `ConfigGame.Input.Etiqueta*`, nunca la letra.
- A qué distancia y cómo pelea un robot sale de su arma (`Config.IA.Posicion`, ADR-164); en el robot solo lo que lo hace distinto.
- Cuánto ve un enemigo sale de `Deteccion.Vision` × `Armas.<X>.Vista`; lo junta `lsIA.conArma` en `c.def`: dentro de la IA lee `c.def`, nunca `DatosGame.Enemigos` (ADR-136).
- La línea de un francotirador es el camino de su bala (ADR-138): sale de la boca del arma y su error ya va dentro del punto fijado (`e.lsArmado.fijo`). Si cambias una, cambia la otra.
- Solo `lsNav` llama a `moveTo` (la IA pasa por `lsIA.ir`) del Pathfinding de un enemigo, y un enemigo solo ataca con `IA.Ataca = 1` (lo decide `lsIA`). Sin ruta se para: nunca se teletransporta.
- Sostener y disparar un arma solo pasa por `lsArmas`, sea quien sea el dueño. `Bala.Enemigo` = "" si es del jugador; si no, el nombre del enemigo (esas balas solo hieren al jugador). El choque lo decide solo `lsArmas.balas` (tramo recorrido, ADR-042): nada de `CollisionNP` con `Bala`.
- Partículas y sprites de efecto solo se crean con `lsFx`; lluvia, niebla y parecidos, con `lsClima` (`Climas`, `Mapas.<Id>.Climas`, ADR-107).
- Una interfaz abierta pone `UIAbierta` = 1 y con eso basta para que nada dispare (bloque de `Sis_Input`, ADR-110): no apagues `Input.*` en cada panel. Ni inventario, ni cofres, ni tiendas ponen `Pausa` (ADR-111): el juego sigue debajo.
- Multijugador = opción prealfa, apagada de serie (ADR-120). Lo nuevo se diseña y se prueba para un jugador: no lo adaptes ni lo retrases por la red.
- Zona que hace daño: dato de `DatosGame.Peligros` y `lsPeligro` (ADR-121). La luz de un día o de un apagón: `Climas.<Id>.Luz` (ADR-122), no otro tema.
- Red (ADR-116): solo `lsRed` habla con otros juegos; un amigo es un `JugadorRemoto`. Lo que llega de fuera pasa por `lsRed.revisa`. Nada de red escribe `Perfil`, ni la mochila ni el equipo; única excepción, un objeto que te da un amigo (pieza `Regalo`, ADR-135).
- Con un amigo, las cajas y los restos son los mismos para todos (pieza `Botin` de `lsRed`, ADR-134): quien cambie lo de dentro de una caja no tiene que avisar a nadie, se detecta solo.
- Volver a una partida cortada es la pieza Volver de `lsRed` (`Perfil.Reconexion`, ADR-156). Una fuente del selector devuelve siempre `obj`: sin él no se ofrece.
- Una explosión hiere a todos, también a quien la lanza (ADR-157): no añadas excepciones por bando; `Explosiones.<Id>.Propios` = 0 solo si no es una bomba.
- Cambiar de nivel pasa por `lsViaje` (ADR-158): juntos, con cuenta, y el portal queda cerrado.
- Con un amigo en pie no mueres, caes (ADR-131): `Player.Estado.Ayuda` lo escribe solo `lsRed` (pieza Ayuda) y retiene `Muerte_2_Caido`.
- Tu última expedición es `Perfil.Vuelta` (ADR-146 y 147): no se repite mientras un amigo siga en ella. Quien mira (`scene.lsMira`) no participa: lo que mandes de un jugador pregunta antes a `lsRed.fuera(scene)`. `Estado.Recuperado` no se quita nunca y pasa a lo que salga del objeto: quien cree algo a partir de otros lo hereda (`lsComercio.deRecuperado`).
- Un vendedor al azar es `Vendedores.<Id>.Azar` (ADR-145); su tanda (`Perfil.Tandas`) solo la cambia `lsComercio.renueva`. Cuánto has avanzado lo dice `lsExpediciones.ganado()` (mapas de los que has extraído), no qué mapas están abiertos.
- Dónde salen los pasos entre mapas lo decide `lsReparto` (`Reparto.Pasos`, ADR-143). La animación de curarse con un objeto es `Items.<Id>.Anim` (ADR-144).
- Enemigos con un amigo (ADR-117): los lleva un solo jugador; en las demás pantallas son espejos (`e.lsEspejo`), que no piensan. Lo que decida algo por un enemigo va en `lsIA`, nunca en otro bloque; lo que se vea de él (velocidad, tiros) se pregunta a `lsNav.velocidad` y `e.lsArmado`. Salir de expedición pasa por `lsRed.propone` (ADR-118).
- Lo que un jugador tira al suelo es de todos (pieza `Suelo`, ADR-151): quien suelte algo desde el inventario pasa el objeto por `lsRed.tira`; `lsInv.soltar` a secas es botín de cada uno.
- Una planta alta es otro recinto del mismo mapa (ADR-150): en qué planta está algo lo dice solo `lsInterior.planta`, y un `Portal` con `Destino` vacío es una escalera, no un paso a otro mapa.
- El élite que entra a saquear es `Mapas.<Id>.Incursor` (ADR-148), no una patrulla. Pueden entrar varios (`Max`) y son enemigos entre sí. Lo que lo hace listo son módulos por datos (`IA.Energia`, `Cautela`, `Engano`; ADR-152); rodar, solo con `rueda` de `lsIA`.
- Un sitio del mapa es de una sola cosa (ADR-153): quien cree algo en un nivel fuera de `lsReparto` pide sitio a `lsReparto.hueco`.
- Un dedo es del botón donde empezó hasta que se levanta (ADR-154). La luz de cualquier jugador la pone `lsNivel.alumbra` (ADR-155).
- Una pared separa de verdad (ADR-135): lo que use, hiera o avise a distancia pregunta a `lsNivel.alMano`, `muro` o `alcance` (pieza Muros), no solo a la distancia. `Explosiones.<Id>.Muros` = parte del daño que quita una pared.
- Tiles animados: 32-63 (`Temas.<T>.Animados`, ADR-115); nunca cambies tiles cada fotograma. Un panel se cierra por un golpe (`Player.lsGolpes`), no por un estado (ADR-114).
- Un nivel generado sale de `Herramientas/niveles/plantillas.py` (ADR-113). Un árbol (tile 15) va en `Decoraciones`: se cruza. Sólidos: 8-15 y 29.
- Un sitio de la pantalla se escribe para 1280 x 720 y se lee con `lsDatos.sitio` o `lsDatos.ancla` (ADR-166): con el táctil la pantalla crece. En el inventario, nada de medidas fijas: `K.C`, `K.der`, `K.alto`.
- Un botón táctil es un dato (`Config.Tactil.Botones`) y dónde está lo dice `lsTactil.sitios()`, nunca `Config.Tactil` a pelo: el jugador lo puede haber movido (ADR-108).
- Luces y sombras de un nivel existen solo cerca de la cámara (`lsNivel`, ADR-109): no recorras `LuzNivel` para saber qué hay en el mapa.
- Todo lo que suena pasa por `lsSonido`; nunca `PlaySound`/`PlayMusic` ni el gestor de sonido del motor. Cómo suena un enemigo es su `Config.Voz` (`Config.Voces`, fase 179), no código.
- Dibujar por código (fase 120): el motor borra cada Shape Painter antes de cada fotograma, así que las formas se dibujan **todos** los fotogramas (si no, parpadean); solo los textos esperan a un cambio. Un color nunca es `null` ni `undefined` (GDevelop se corta): `sim.js` lo comprueba.
- La capa y el efecto `Silueta` de un enemigo solo los toca `lsVision`, y `Sis_Vision` es siempre el **último** enlace de una escena jugable. Los tiles de un nivel solo los cambia `lsNivel`, antes de poner sombras (`Docs/29` §2).
- El cursor del sistema solo lo muestra u oculta el bloque `Raton` de `Sis_UI_HUD` (sale con `Pausa` o `UIAbierta`; fase 137).
- Capas, variables y objetos de escena van iguales en todos los mapas: se cambian en todos a la vez (`val/datos.py` lo comprueba, ADR-075). Límites con muchos mapas: `Docs/26` §9.
- La pausa del menú para dos capas, la base y `Avisos` (ahí viven los enemigos con silueta): lo que se mueva solo en otra capa seguiría en pausa. En JS, nada de `getTimeFromStart` para esperas del juego: suma `dt` (fase 188).
- La cámara del mundo solo la mueve `lsCamara` (nada de acciones de cámara ni zoom en otros sitios; se pide un foco). Solo `lsCine` quita el control al jugador.
- En una instancia de enemigo solo se edita `Colocacion {Arma, Id, Mirada, Ruta}`, con los cuatro campos (ADR-045, `Docs/23` §6).
- La integridad solo la escriben `salud.js` (máxima) y `supervivencia.js` (daño, estados, tratamientos) en `Expedicion.Robot`; `Perfil.Robot` solo lo escriben expedicion.js (al extraer/morir), la carga y el servicio médico (`lsComercio.curar`); Health es un espejo (`Vida.Actual/Maxima`), a 0 mueres (no hay muerte por cabeza). El daño entra en bruto por `Player.Dano.Pendiente` + `Dano.Fuente` (nombre del enemigo).
- Por qué sabe de ti un enemigo es `c.motivo` de `lsIA`; un enemigo que llama a otros lo hace con `lsIA.ruido(..., true)` y nunca al instante (`Config.IA.AvisoTarda`, fase 182).
- Quien dañe al jugador desde un sitio concreto pone también `pl.lsGolpeDe = [x, y]`: de ahí sale el arco que dice de qué lado llega (`lsMarcas`).
- Un suceso que cuente para una misión se dice con `lsMisiones.evento(tipo, datos)`; nunca lógica de una misión en otro sitio (ADR-081). Aturdir, solo con `lsEnemigos.aturdir`; empujar, solo con `lsEnemigos.empujar` (nunca `setPosition` a un enemigo: la ruta lo pisa y puede acabar en un muro).
- `fromJSObject` sobre una lista rehace todas sus variables: un `getChild` guardado de antes ya no apunta a nada y lo que escribas ahí se pierde. Búscalo otra vez al escribir (en el inventario, `K.pieza`; fase 169).
- El botín del mapa va en muebles o encima de ellos, nunca por el suelo (ADR-123); el kit de una partida es `Config.KitBasico.Kits.<Perfil.Kit.Id>` (`lsInv.kitObjetos`, ADR-125).
- Un atajo del inventario se lee en `scene.lsTeclasInv`, no en `Input.*` (que está a 0 con el panel abierto; fase 225).
- Un paso entre mapas es un `Portal` con la animación de su forma (`DatosGame.Portales`, ADR-128). Las zonas peligrosas no salen hoy en ningún nivel: no las pongas sin que el usuario lo pida (ADR-129).
- Lo que sale del kit lleva `Estado.Kit` (no se vende hasta extraerlo, ADR-126): quien copie un objeto o lo pase al suelo lo conserva (ADR-080). Igual `Estado.Comprado` (no se vende hasta extraer, ADR-084); usar `lsInv.marcado`/`marcaSuelo`.
- Todo lo que se usa con F o clic derecho en el mundo es una fuente del selector: `runtimeScene.lsFuentes.<Objeto>` (Sis_Contenedores), no un aviso propio (ADR-085 y 089).
- El color de una calidad sale solo de `lsInv.rareza` y `lsInv.casilla` (`DatosGame.Rarezas`, ADR-093).
- Un ataque avisado es un dato de `Jefes.<Id>.Patrones` o `Enemigos.<X>.IA.Patrones` que ejecuta `lsPatrones.PATRONES` (fases 185 y 197): siempre avisa y deja hueco. Hacerlo más débil un rato, solo con `lsEnemigos.aturdir(e, s, debil)`.
- Un jefe por mapa como mucho: quién es lo decide solo `lsMisiones.jefe` y solo lo crea `scene.lsJefeNuevo` (fase 186).
- `o.lsBando` solo lo pone `lsMapa.seguir` (sale del Id, o `*<nombre>` si tiene `IA.Objetivos`). Si dos enemigos se pelean lo dice solo `lsEnemigos.hostil`; ese daño entra con tipo `Rival` y quien lo hace: no cuenta como tuyo (ADR-095 y 141).
- El progreso de una extracción solo lo lleva `lsExtraccion.enlazar` (ADR-100).
- El final de una expedición solo lo enseña `lsResumen`, y solo él viaja al Santuario (ADR-092). Una salida es un tipo de `DatosGame.Extracciones` (ADR-089).
- Bolsillos, mochila puesta y llavero son zonas (`e.Seccion`) de una sola lista, `Mochila` (ADR-161 y 162): quien meta algo usa `lsInv.meter`. Una mochila fuera lleva lo suyo en `Estado.Contenido`.
- Qué objeto usa un acceso rápido lo decide solo `lsInv.accesos.elige` (ADR-159). Un ataque o movimiento nuevo del jugador es `Config.Jugador.Habilidades.<Id>` (ADR-160).
- Lo que lleva el jugador se cuenta y se gasta con `lsInv.llevas`/`gasta` (mochila y `Perfil.CajaFuerte`), no leyendo la mochila. La caja fuerte es la excepción a «en la run se arriesga todo» (ADR-091).
- Todo botín al azar sale de `lsInv.tirar(tabla, fuente)`, que respeta `Mapas.<Id>.Ajustes.RarezaMax`; por encima solo lo que esté en `Ajustes.Excepciones` con su motivo, y una vez por expedición (ADR-099).
- Dónde van salidas, interruptores, terminales, cajas sueltas y guardias lo decide solo `lsReparto` al montar el nivel; lo que deba quedarse en su sitio lleva `Fija` = 1 (ADR-098). Un azar que tenga que repetirse con la semilla sale de `lsDatos.azar("texto")`, nunca de `Math.random`.
- Un mapa puede tener varios planos, uno por escena (ADR-169): a cuál se va lo dice solo `lsDatos.escena(mapa, semilla)` y de qué mapa es una escena, `lsDatos.mapaDe(escena)`; no compares `Mapas.<Id>.Escena` a mano.
- Qué sale en cada sector lo dice su papel (`DatosGame.Papeles`, ADR-168), y cómo se construye, `Herramientas/niveles/` (`Docs/39` §2). Un mapa sin sectores tiene `Planos` = `{}` y va como siempre.
- Estructuras y tiles del catálogo son datos (`estructuras.py`, `arte_props.py`); quién guarda cada sector, `DatosGame.Grupos`; la altura son bordes sólidos y subidas, sin variable de nivel (ADR-170 a 172 y 177, `Docs/40`). Una colina es `Abierta` = 1: terreno, no edificio.
- Cada mapa tiene su tiempo (`Mapas.<Id>.Tiempo`; lo lleva solo `lsTiempo`, ADR-174). Todo final por muerte pasa por `lsDimension.rompe` antes de `lsResumen` (ADR-175).
- Salir sin lo recomendado solo avisa (`lsComercio.avisaSalida`, ADR-178): nada impide salir. Qué lleva cada plantilla de Equipar rápido lo dice solo `lsInv.plantillas` (`Perfil.Plantillas`); equipar no gasta, comprar es aparte. Curar, Tratar y Granada son listas (`plantillas.varios(k)`): no leas `.Id` a pelo. Un arma lleva además `Piezas` (ADR-180).
- Con un amigo, el reloj de expedición, la corriente y las llamadas de las salidas son de todos (pieza `Salidas` de `lsRed`, ADR-181): lo que dependa de `Expedicion.Tiempo` ya va igual en las dos pantallas.
- Lo que pasa durante la expedición lo decide solo `lsDirectorExpedicion` con `DatosGame.Acontecimientos` (ADR-182, `Docs/42`): uno nuevo es un dato. Nunca nombra mapas ni escenas, nada suyo va al `Perfil`, y un grupo solo nace fuera de cámara. Los eventos de mapa y de misión siguen siendo de `lsMisiones`.
- Una ventana del HUD (misiones, amigos, tiempo) se dibuja en el bloque «Ventanas del HUD» de `Sis_UI_HUD`, con los colores de `Config.HUD` (ADR-179).
- Lo explorado lo lleva solo `lsCarto` (ADR-104 y 136): `Expedicion.Mapas.<Id>.Carto`; cada expedición empieza sin descubrir. Si tocas las paredes o puertas de un nivel, pasa `Herramientas/cartografia.py`: con el plano viejo el juego solo apunta lo de esa salida. El mapa (M) lo dibuja solo `lsMapaPanel`: no pausa, se anda con él abierto y nunca pregunta por cajas, enemigos ni objetos del suelo. Conocido (contorno que da un terminal) no es explorado; lo que descubra una salida o un lugar pasa por `lsCarto.aprende`, y lo que se deja un rato, por `lsCarto.senal`. Tu marca (una por nivel): `Perfil.Marcadores` (preferencia, se escribe también en la run).
- El efecto `CRT` va en la capa base y en `Pausa` de cada escena jugable; solo lo enciende y apaga `lsOpciones` (fase 162).
- Qué niveles están abiertos lo dice solo `lsExpediciones.estado(id)`; `Perfil.Mapas` guarda cómo se conoce cada uno (`Docs/31` §2).
- El daño a un enemigo entra solo por `Enemys.Dano.Pendiente` + `Dano.Tipo` (eventos) o `lsEnemigos.danar(obj, n, tipo)` (JS); nadie más resta `Stats.VidaActual` (ADR-028).
- El dinero es `Perfil.Creditos` (se guarda). Las compras pueden costar material (`Coste`): sale del alijo y luego de la mochila.
- Cada carga legible deja una copia en `<Partida>_Copia`, que se usa sola si el guardado no se lee (ADR-103); quien borre una partida borra las dos. Tras guardar se relee lo escrito y se avisa si falta (fase 198): el motor no avisa.
- Lo que se guarda solo está en `Perfil`; la run en `Expedicion`; `DatosGame` no se escribe en juego (única excepción: `lsIdioma` cambia sus textos, ADR-029). No comparar textos visibles en eventos (se traducen): comparar claves o `DatosGame.Textos.*`.
- Saqueo (fases 65 y 70): F en una caja o cuerpo (mapa) hace primero la lupa corta del mundo (`Contenedores.<Tipo>.Busqueda`) y abre el panel **sin pausar** (tampoco en el Santuario, que lo abre todo descubierto). Cada objeto de `Cajas[Id].Contenido` sin descubrir lleva `Busqueda {Resto, Total}`; se busca uno a la vez en orden de cuadrícula dentro del panel (`lsInv.buscar`); sin `Busqueda` = descubierto (cajas viejas, lo que mete el jugador). El panel se cierra solo al moverte, rodar, recibir daño, alejarte o perder el objetivo; el progreso se conserva. Cajas, cuerpos y suelo pasan por un solo selector en Sis_Contenedores (`FUENTES`); la rueda (`Input.Rueda`) cambia de objetivo y F lo usa. Recoger del suelo (F, o clic derecho/toque encima, contorno "Contorno") tarda `lsInv.tiempoRecogida` y se corta al rodar, disparar, recibir daño, alejarte, usar la rueda o abrir el inventario; el objeto entra solo al terminar.
- Pruebas tras cada cambio (desde la raíz): `node Herramientas/val/sim.js Lost_Signal_Extraction.json`, `node Herramientas/val/navegacion.js Lost_Signal_Extraction.json` (si toca enemigos) y `python3 -I Herramientas/val/{mapa,enemigos,librerias,datos}.py Lost_Signal_Extraction.json`. Si tocas inventario, comercio o una escena jugable, también `node Herramientas/val/azar.js Lost_Signal_Extraction.json` (partidas al azar con todos los bloques JS, ~2 min; una semilla repite la misma partida; las pares, con un amigo falso). En `sim.js`, un doble que sustituya a un método de dibujo conserva la comprobación de color (`esColor`). Si tocas mapas, `Reparto` o `PuntosInteres`, `node Herramientas/val/reparto.js Lost_Signal_Extraction.json` (muchas semillas, ~30 s). Si tocas el plano de un nivel o `lsCarto`, `node Herramientas/val/carto.js Lost_Signal_Extraction.json` (~15 s). Si tocas `Perfil`, el guardado o la carga, `node Herramientas/val/guardado.js Lost_Signal_Extraction.json` (~10 s). Si tocas botín, enemigos, eventos o premios, `node Herramientas/val/botin.js Lost_Signal_Extraction.json` (~20 s): mide todas las fuentes y falla si algo pasa del tope o el riesgo paga mal. Si tocas el Director, sus datos, patrullas o puertas, `node Herramientas/val/director.js Lost_Signal_Extraction.json 4` (~1 min). Si tocas `lsRed`, `JugadorRemoto` o los menús de jugar con un amigo, `node Herramientas/val/red.js Lost_Signal_Extraction.json` (~5 s). Si tocas una herramienta `nuevo_*`/`nueva_*` o la forma de los datos que copian, `python3 -I Herramientas/val/herramientas.py Lost_Signal_Extraction.json` (~10 s). Si tocas el generador, sus plantillas o estructuras, `python3 -I Herramientas/val/planos.py Lost_Signal_Extraction.json` (~5 s). Esas son pruebas sin motor. **Antes de entregar cualquier cambio del JSON, `node Herramientas/val/motor.js Lost_Signal_Extraction.json`** (~40 s): exporta el juego con el motor 5.7.290 y lo juega al azar en todas las escenas; falla con cualquier excepción (cómo prepararlo, en su cabecera; `--tactil`, `--fotos=dir` para mirar pantallas). La red, un móvil real, el rendimiento y cómo se siente se prueban a mano (`Docs/12`).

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

- Eventos externos: `Sis_<Dominio>` en PascalCase sin tildes.
- Carpetas de **objetos** (fase 85): global `Assets/` = `1 Jugador`, `2 Armas`, `3 Enemigos`, `4 Saqueo`, `5 Mundo`, `6 Interfaz`; en cada escena `1 Tiles` primero y luego `2 Servicios`/`2 Temporal`/`3 ...`. Objeto nuevo = en la carpeta de su sistema, nunca suelto (`val/datos.py` lo comprueba).
- Carpetas de eventos externos (en `Lost_Signal_Extraction.json`): `1 Nucleo`, `2 Menus`, `3 Gameplay comun`, `4 Combate`, `5 Objetos`, `6 Expedicion`. Cada externo nuevo va en su carpeta; ver `Docs/10_BASE_EXTRACCION.md`.
- Grupos de eventos dentro de un externo: `Sis_<Dominio>_<Subsistema>` (p. ej. `Sis_Armas_Disparo`). Todo evento de primer nivel va dentro de un grupo con nombre (fase 39); el comentario que lo explica es su primer evento.
- Diseños externos de interfaz: `UI_<Pantalla>` / `UI_Hub_<Pantalla>` / `UI_Menu_<Pantalla>`.
- Objetos de interfaz: `UI_<Pantalla>_<Elemento>`. Escenas: `Menu_*`, `Santuario`, `Mapa_<Nombre>`.
- Variables: PascalCase, sin tildes ni eñes en claves nuevas (hay legado: `UI_Señal`, `TextoDaño`, `DañoJugador`; no renombrar sin ADR).
- Comentarios-ancla existentes: `[MAPA-INICIO]`, `[TEXTOS]`.
- Ids de contenido: armas por clave de `DatosGame.Armas` (`Pistola`, `Rifle`, `Escopeta`, `SKD9`, `SB24`, `SK9`…). El nombre de objeto de enemigo = clave en `DatosGame.Enemigos`.

## 5. Organización de datos y archivos

- `Lost_Signal_Extraction.json`: proyecto. `.autosave`: autoguardado del editor (no editar).
- Recursos en `assets/{jugador, enemigos, armas, mundo, interfaz, iconos, intro, efectos, sonidos, fuentes}`; la raíz solo tiene el proyecto. Sin archivos ni recursos sin uso (los borrados siguen en el historial de git); `val/datos.py` comprueba que cada recurso tiene su archivo.
- `Docs/`: documentación técnica (`Docs/README.md` = índice). `CLAUDE.md`: este archivo.
- Separación de estado (objetivo, ver ADR-002):
  - `DatosGame.*` → **definiciones** (no se escribe en tiempo de juego).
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

## 8. Restricciones de rendimiento

- Objetivo 60 FPS (`maxFPS` 60, `minFPS` 20). Ventana 1280×720, `scaleOuter`, pixel rounding.
- Evitar `ForEach` sobre grupos grandes cada fotograma si una condición previa puede filtrar.
- Limitar `Create`/`Delete` por fotograma (balas, partículas, textos de daño). Considerar reutilización antes de añadir más efectos.
- Pathfinding: recalcular destino con temporizador (patrón existente `ActualizarPath` > 0.6 s). Mantenerlo.
- Luz (fase 129, `Docs/26` §2 y §3): toda escena jugable lleva, encima de la base, `Lighting` y `Avisos` (lo que no se debe oscurecer: barras, lupas, números). El parpadeo de los tilemaps era un fallo de mezcla de Pixi que corrige `lsNivel` al arrancar; **sin confirmar en el motor**. Si vuelve, `Temas.<T>.Ambiente` = "" apaga la luz.
- Orden Z del mundo: 0 suelo, 1 decoración, 2 salidas, 3 muros, 4 pasos entre mapas, puertas, cajas, cuerpos y objetos, 5 jugador y vendedores, 6 enemigos (`val/datos.py` lo comprueba); lo alto (`Alto`) 7, o 4 con alguien delante, y `Techo` 8: los pone `lsVision`.
- Nunca un tween de opacidad en un tilemap: cada cambio lo reconstruye entero.
- No serializar JSON (ToJSON / JSON.stringify) cada fotograma; solo en puntos estables (fin de expedición, salir del Santuario).

## 8b. Problemas conocidos (12-dic-2026), por prioridad

1. (Mitigado: git) El editor guarda el mismo JSON: no escribir el archivo con GDevelop abierto. El `.autosave` ya no se versiona (`.gitignore`).
2. `Sis_Enemigos` hace 13 `ForEach` sobre enemigos por fotograma. Revisado en fase 23: todos filtran por variable primero (coste lineal); lo caro es el Pathfinding, ya repartido. Medir con el profiler antes de tocarlo.
3. (Fase 9: mitigado) Variables de enemigo: `Skorn` es la plantilla; `val/enemigos.py` avisa si otro enemigo difiere. Sigue siendo una copia por objeto (GDevelop lo exige para el grupo).
4. (Fase 129) Gasolinera y Mina se borraron a petición del usuario; están en el historial de git. Los documentos antiguos aún las nombran.
5. Los iconos de objetos son provisionales (fase 145, `Herramientas/iconos.py`); los definitivos se pintan encima de `assets/iconos/<Id>.png`.
6. (Fase 9: ñ quitadas de identificadores) Quedan tildes en nombres de recurso que son nombres de archivo PNG (`sin título…`): no tocar sin renombrar el PNG. Los PNG sin referenciar se borraron en la fase 44 (petición del usuario).
7. (Fase 35: HUD reordenado, sin probar en el motor) `Texto_Vida` sigue siendo pequeño; si el texto de estados no cabe, subir su tamaño en el editor.
8. Táctil: en móvil se enciende solo la primera vez; después manda lo guardado en Opciones > Controles. Reparto y fijar enemigo con el dedo: fase 165 (`Config.Tactil`; sitio del HUD, `lsDatos.sitio`). Sin probar en un dispositivo real.
9. GDevelop guarda las estructuras en orden alfabético: `DatosGame.Jugador.Partes` sale Cabeza, Piernas, Torso en el inventario. Si importa el orden, añadir un campo `Orden`.
11. Expedición multi-mapa (fase 29): los enemigos de zona también se guardan (Id `Zona<IDZona>_<n>`, `Vivos` con `Tipo`). Se conserva posición y vida; la IA vuelve a guardia. Colocados y jefes igual: `Muertos` (también si desaparecen sin pasar por Muriendo) y `Vivos` (posición y vida) vía `lsMapa.seguir`.
12. (Fase 215: resuelto, sin probar en el motor) Un arma tirada al suelo conserva sus accesorios. Al venderla o desarmarla vuelven a tu inventario (`lsComercio.vaciar`, fase 189).
13. Jefe = mismo objeto que su enemigo base, más grande y teñido. Solo el que tiene `Patrones` lleva barra en el HUD; los demás, la pequeña de cualquier enemigo.
10. Enemigos: el paso por huecos pequeños está confirmado en GDevelop (22-dic). El resto de las fases 97-283 (robots, balas, cobertura, efectos, sonido, restos de robots, muerte, entradas, cámara, cinemáticas, jugador creado, almacén, comparar, menús, tele, estamina, recarga, niveles 2D, luz, puertas, zonas de botín, HUD, cono, mensajes, interiores, patrullas, robots nuevos, Santuario, mapas sin fin, puntería, granadas de robots, transparencias, siluetas, salas que cambian, cursor, mira telescópica, marcas de combate, niveles que se descubren y maniobras de los enemigos, misiones, botín suelto, aturdir, kit, iconos, objetos comprados, recogida con clic derecho, rayo del botín, sitios, planos, salidas, llaves, sonidos, máquinas, caja fuerte, resultados, opciones nuevas, calidades, desguace, eventos de mapa, bandos, armas nuevas, filtro de tele, accesorios, conjuntos, reparto de mapas, inventario por partes, clics y opciones del inventario, salida de la rodada, aviso del golpe, sonidos de recarga, borde de vida baja, tope de rareza y dificultad por nivel, lo explorado de cada nivel, el mapa, terminales y señales, iconos de detección, robots que apuntan, búsqueda en grupo y papel de cada enemigo, patrones y barra del Capataz, un jefe por mapa, región de prueba de la ciudad, versiones de sonido, pasos y voces de enemigos, ambiente por nivel y tensión, enlace de extracción, editor táctil, selector por páginas, granadas nuevas, clima y luces solo cerca, carga y guardado comprobados, munición arrastrada al arma aspecto nuevo de inventario, HUD y menús, carga con tiempo, niveles de bosque, campo y alcantarillas, interfaz que no dispara, inventario sin pausa, agua, árboles que se cruzan, lámparas que fallan, centro comercial, fuga sin cerrar paneles, tiles animados, pisadas por suelo, explosiones nuevas, jugar con un amigo, enemigos y puertas compartidos, marca de color, salir juntos, piezas de robot, chapoteo, embestida del Bruto, miedo y compañero caído, opción prealfa, zonas peligrosas, manadas, luz de cada día, muebles, equipar al recoger, recolocar la mochila, atajos, partida nueva con kits, introducción, reposición del kit, robots que se asoman e impulsan, pasos con forma, salidas libres lejos, muebles nuevos, sistemas en piezas, levantar a un amigo, fabricar comprando, Santuario, vendedores animados, cajas compartidas, paredes que separan, pasos centrados, enfoque de salas, saltar cinemáticas, mapa con una marca, terminales, dar objetos, destello del saqueo, puertas abiertas, equipar al comprar, mapa por expedición, salas giradas, vista según el arma, miras montadas, francotiradores que se adelantan, robot francotirador y de élite, retirada y curación de enemigos, pasos repartidos, animaciones de sigilo y de curarse, Viajante, esperar, mirar y recuperar con un amigo, élite que entra a saquear, enemigos que se reponen, armas gastadas, edificios por pisos, ciudad, suelo compartido, energía, cautela y engaño del élite, varios élites, nada encimado en el reparto, dedo con dueño, botones táctiles, luz de amigos y todo lo de las fases 273 a 283, y los mapas por sectores y los varios planos de las fases 285 a 289, y la embestida del élite, el tiempo del mapa, el túnel, el final, las plantillas de equipar rápido y las colinas de las fases 293 a 297, y las plantillas con varios consumibles, las ventanas del HUD y copiar el código de la fase 298, y los accesorios y nombres de plantilla, comparar y las salidas compartidas de la fase 299, y el Director de la fase 300) sigue sin que nadie lo haya jugado a mano; `motor.js` (fase 284) solo comprueba que corre sin errores: empieza por el recorrido corto de `Docs/12`.

## 9. Procedimiento para futuras sesiones

1. Lee este archivo y `Docs/09_WORKFLOW.md`. Luego solo los documentos relevantes para la tarea.
2. Mira `Docs/README.md` para saber qué documento toca la tarea. No re-audites el proyecto entero: los validadores y `Docs/13` dicen lo que hay.
3. Una sesión = un objetivo concreto del roadmap (`Docs/08`). Trabaja en unidades pequeñas y verificables.
4. Antes de decisiones arquitectónicas: ADR propuesto. Las técnicas rutinarias y reversibles no requieren aprobación.
5. Al terminar: actualiza `Docs/08` (progreso), `Docs/07` (si hubo decisiones), `Docs/12` (qué probar), `Docs/13` (librerías), `Docs/GUIA_CONTENIDO.md` y §8b si cambian los problemas.
6. Preferencias del usuario: cambios mínimos y completos (modo *ponytail*) y respuestas cortas y simples (modo *caveman*). Trabaja en español.

> 12-dic-2026: `Lost_Signal.json` (original congelado) se borró del disco a petición del usuario. Sigue en el historial de git (commit `8dd703d`, `git show 8dd703d:Lost_Signal.json`). Las referencias a él en `Docs/` son históricas. Único archivo de trabajo: `Lost_Signal_Extraction.json`.

> Teclas: no usar Ctrl con WASD (Ctrl+W cierra la ventana/pestaña, Ctrl+D es marcador). Sigilo = `c` alterna (`ConfigGame.Input.Sigilo`, fase 59). Accesos rápidos (fase 277): `e` curar, `q` tratar, `g` granada; mantener abre el selector. Embestida: `v`. Mapa = `m` (`Input.Mapa`, `EtiquetaMapa`, fase 176). Diagnóstico de cajas: `ConfigGame.Debug.Cajas = 1` escribe en consola por qué se corta o no empieza una búsqueda.

> Fase 18: variables de cadena sin valor = "" (no "0"). Tweens de opacidad = `AddObjectOpacityTween3` (capacidad `Opacity`); no usar los `...Tween2` ocultos. Un tween o sonido en un evento sin `Trigger Once` se relanza cada fotograma (causaba el parpadeo de tilemaps).

> Fase 26: `runtimeScene.getObjects(n)` devuelve la lista VIVA del motor y `deleteFromScene()` saca el objeto de ella al instante: nunca borrar dentro de `getObjects(n).forEach(...)` ni `for...of`; recorrer `getObjects(n).slice()`. `val/sim.js` (ahora en `Herramientas/val/`) imita ese comportamiento. Destinos de ruta: `lsNav.celda` comprueba que el destino cabe (huella del cuerpo en la rejilla de 16 px) antes de llamar a `moveTo`.


> Fase 27: equipo = Cabeza, Brazos, Torso, Piernas (`pieza`), Mochila (aparte, junto al Torso), y 3 complementos (el hueco Armadura se retiró en la fase 29: los chalecos son piezas de Torso). Todo lo que modifica al robot sale de `lsRobot.modulos(raiz)` (v2); no leer piezas por otro camino. Desde la fase 279 la mochila puesta suma casillas a los 12 bolsillos (ADR-161). Lo que no cabe al cargar (mochila más pequeña) pasa al Alijo y, si tampoco cabe, a `Perfil.Excedente`; nunca se borra. `Perfil.Version` sigue en 3 (cambios aditivos).

> Fase 28: las 3 ranuras de uso rápido se retiraron en la fase 277 (ADR-159). `Perfil.Accesos` es una preferencia: se edita también durante la expedición (no mueve objetos).

> Fase 29: sin hueco `Armadura` (migración en carga: chaleco viejo → Torso, o alijo si está ocupado; lo que no encaja en su hueco al cargar va al alijo, nunca se borra). Enemigos de zona vivos se conservan por expedición. Pruebas manuales en el motor: `Docs/12_PRUEBAS_GDEVELOP.md`.
