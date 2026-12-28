# 13 — Librerías `ls*`: contratos y orden de arranque (ADR-020)

Cada librería vive en `runtimeScene.getGame().ls<Dominio>`, la crea **un solo bloque JS** y se recrea si su `version` no coincide (subir `version` al cambiar la librería). Todas usan `version` (no `v`). Comprobación automática: `python3 Herramientas/val/librerias.py Lost_Signal_Extraction.json` (orden, guardas y convención).

**Llevarse una librería a otro juego (fase 201):** `python3 Herramientas/piezas.py` dice qué necesita cada una y `python3 Herramientas/piezas.py lsSonido` da su ficha: bloque que copiar, librerías obligatorias y opcionales, ramas de `DatosGame`, variables y objetos. Pega primero `Sis_Base` (`lsDatos`, `lsJugador`), luego los bloques en este orden y sus datos.

| Librería | La crea | Versión | Responsable de | Funciones | Estado que toca |
|---|---|---|---|---|---|
| `lsDatos` | **Sis_Base** (el primer enlace de toda escena) | 5 | `DatosGame` convertido una sola vez y compartido (fase 132, ADR-068). **Solo lectura** | `leer(ruta) azar(texto, semilla) siguiente(gasta) escena(mapa, semilla) mapaDe(escena) sitio(bloque) ancla(q) limpiar()` | copias en memoria; se olvidan al cambiar de escena o de idioma |
| `lsJugador` | **Sis_Base** | 7 | quién juega: el de esta pantalla (`Player`) y, el día que haya red, los demás (`JugadorRemoto`) (fase 132, ADR-069) | `local(scene) todos(scene) vivo(scene, o) cercano(scene, x, y)` | nada |
| `lsInv` | Sis_Objetos (1er bloque) | 48 | instancias de objeto, cuadrículas, huecos de equipo, stats de arma, accesos rápidos, zonas de la mochila | `dur pesoDe peso tiempoSaqueo tiempoRecogida tiempoBusqueda oculto preparaBusqueda siguiente buscar def nombre tam maxPila uid nueva vacio grid gridMochila cabeEn libre hueco meter quitar contar tirar valor esItem esMunicion armaId statsArma encaja encajaPieza vaCon huecos equipoDe raiz contenedor perfilDefecto kitBasico kitDar kitPerdido kitCumple kitEntregar soltar aviso rapido*` | lee `DatosGame`; escribe las listas que recibe (Perfil/Expedicion), `Perfil.Rapido` |
| `lsSonido` | Sis_Sonido (tras Sis_Input) | 5 | todo lo que suena, por nombre (fase 121, ADR-055, `Docs/25`): grupos con su volumen, música y ambiente por escena, fundidos, distancia, versiones sin repetir la última, prioridad y tensión | `tocar(scene, nombre, x, y, cambios) parar(scene, nombre, seg) suena(nombre) paso(scene)` | vacía `Temporal.Sonido.Tocar/Parar`; voces en memoria |
| `lsFx` | Sis_Objetos | 2 | todos los efectos visuales por datos (fase 109, ADR-043) | `crear rastro de paso` | `scene.lsVfx` (no se guarda), `Player.Armas.Temblor` |
| `lsProgreso` | Sis_Objetos (3er bloque) | 4 | fachada de módulos/mejoras antiguas (ADR-032): efectos (solo de módulos), desbloqueo de mapas y ventas; `tiene` acepta mejora antigua o `"Modulo:Nivel"` | `tiene cumple faltan valor filasAlijo descuento extraccionRapida precio comprar esMejora` | `Perfil.Progreso.Mejoras` (lectura; `comprar` escribe) |
| `lsMisiones` | Sis_Objetos (4º bloque) | 13 | encargos: aceptar, contar objetivos, consolidar al extraer, entregar; `Desbloquea` abre mapas (v3) | `def activas libres aceptar entregar evento tick consolidar cuanto completa lineas hablar senaladas` | `Perfil.Misiones`; `Expedicion.Misiones` (solo la run) |
| `lsMapa` | Sis_Expedicion (estado de mapa) | 15 | estado de cada mapa en la expedición: cajas, muertos, vivos, zonas, suelo, cuerpos | `estado aparecer seguir volcar idDe crearCuerpo log` | `Expedicion.Mapas.<Id>` (solo la run) |
| `lsRobot` | Sis_Jugador | 11 | integridad, modificadores de piezas/complementos, chaleco | `cfg mod modulos filasEquipo maxima armadura estado sirve resumen comparar stats` (`stats` = capa Equipo de `lsStats`) | lee `Expedicion`/`Perfil.Equipo`; no escribe integridad (eso es salud.js / supervivencia.js) |
| `lsStats` | Sis_Jugador (2.º bloque del grupo Integridad, tras `lsRobot`) | 7 | atributos del jugador por capas (ADR-030): `(Base + ΣSuma) × ΠMult` | `base capas valor todos resumen carga`; `proveedores[]` | escribe solo espejos en `Player.Movimiento/Sprint` (cada fotograma); lee `Config.Jugador.Base` |
| `lsCamara` | Sis_Camara | 6 | única dueña de la cámara del mundo y de las capas que la acompañan (fase 115, ADR-049) | `foco estado instancia dt destino paso` | cámara; `scene.lsCam` (no se guarda) |
| `lsVision` | Sis_Vision (el último de toda escena jugable) | 3 | lo que tapa la vista (fase 135, ADR-072, `Docs/30` §1): columnas y árboles por tile, techos, siluetas | `altos techar silueta paso` | crea `Alto` y `Techo`; capa y efecto `Silueta` de los enemigos; `scene.lsVisionE` |
| `lsNivel` | Sis_Nivel (mapas y Santuario) | 19 | niveles por tiles (fase 129, ADR-062, `Docs/26`): luz, sombras de los muros, zonas de botín y arreglo de mezcla de los tilemaps | `sorteo(scene, zona) salas` (salas que cambian, fase 136, `Docs/29` §2) `sombras(tiles, sin, bucle) sombra(scene, x, y, w, h) zona(scene, x, y) tabla(scene, obj, tipo, normal) paso(scene)` | crea `SombraMuro` y `LuzNivel`; lee `Mapa.Tema` y `Temas`; `scene.lsNivelEstado` |
| `lsReparto` | Sis_Nivel (lo llama `lsNivel.montar` antes de luces y sombras) | 14 | dónde van salidas, terminales, puntos de interés, cajas sueltas y guardias, por reglas y semilla (fase 164, ADR-098, `Docs/37`); v14 pieza Grupos (ADR-171); `lsIA` v36 lee rutas escritas en su nombre y `lsCarto` v7 ignora celdas macizas | `hacer terreno elige dosRutas salidas terminales interes cajas enemigos validar` | posición de esos objetos y tiles de los puntos de interés; `scene.lsRepartoE` |
| `lsCarto` | Sis_Nivel (primer bloque; lo abre `lsNivel.montar`) | 6 | qué se ha explorado de cada nivel, celda a celda, qué sectores se conocen y las señales que caducan (fases 175 y 181, ADR-104) | `plano(mapa) abrir celda(scene, x, y) paso leer escribir firma marcas(mapa) marcar consultar(scene, terminal) senal(scene, tipo, x, y, nombre, seg) senales(scene) tile(scene, o)` | `Expedicion.Mapas.<Id>.Carto`, `Perfil.Marcadores`; `scene.lsCartoE {vale, plano, vistas, sectores, conocidas, senales, ahora}` |
| `lsMapaPanel` | Sis_Nivel (2.º bloque, antes de quien lee el clic y las teclas de acción) | 7 | el mapa en pantalla (fases 176, 177 y 181, ADR-104): abrir, cerrar, zoom, arrastre y dibujo de lo que dice `lsCarto`. Datos: `Config.Mapa` | `pedir(scene) puede geometria puertas lugares marcar abrir cerrar motivo entrada dibujar paso` | `scene.lsMapaUI`, `EstadosGame.UIAbierta`; pone a 0 las teclas de acción mientras está abierto |
| `lsBucle` | Sis_Nivel (último bloque) | 2 | mapas sin fin (fase 132, ADR-067, `Docs/29` §1) | `cerca(scene, x, y, rx, ry) iniciar paso`; quien guarde posiciones de un objeto pone `obj.lsMover(dx, dy)` | posición de todo lo del mundo menos el Player y las balas; `scene.lsBucleE {w, h}` |
| `lsInterior` | Sis_Nivel (mapas y Santuario) | 3 | interiores sin cambiar de escena (fase 131, ADR-065, `Docs/28`) | `de(scene, x, y, holgura) paso` | `scene.lsInteriorE`; foco `Interior` de `lsCamara` |
| `lsMarcas` | Sis_UI_HUD (todas las escenas jugables) | 3 | de qué lado llega el daño, marca de acierto y de muerte con sonido (fase 138, ADR-076), y por qué te busca cada enemigo (fase 182) | `dano acierto cura vidaBaja enemigos motivo paso` | `scene.lsMarcasE` |
| `lsSensores` | Sis_UI_HUD (escenas jugables) | 2 | radar, localizador y detector del equipo (fase 163, ADR-097, `Docs/36` §2) | ver cabecera | dibujo propio en el HUD; no se guarda |
| `lsMensajes` | Sis_UI_HUD (todas las escenas jugables) | 1 | mensajes que salen y se van, por canales (fase 131, ADR-064) | `decir(scene, canal, texto, dura) paso` | `scene.lsMensajes` |
| `lsPatrullas` | Sis_Enemigos (tras el spawn por zona) | 6 | grupos que recorren rutas y se reponen (fase 131, ADR-066) | `estado juntar avanzar sacar paso` | `Expedicion.Mapas.<Id>.Patrullas {N, T}`; `e.lsPatrulla` |
| `lsPuertas` | Sis_Puertas (solo mapas) | 8 | puertas por datos (fase 130, ADR-063, `Docs/27`) | `lista abrir cerrar golpear corta(scene, x0, y0, x1, y1) deja cruza paso` | `Expedicion.Mapas.<Id>.Puertas`; `scene.lsPuertasLista` |
| `lsExtraccion` | Sis_Expedicion | 4 | salidas por tipos y enlace para extraer (ADR-089 y 100, `Docs/34` §1) | `def estado coste llamar encender info abierta total enlazar golpe color oleada filas paso` | `Expedicion.Mapas.<Id>.Salidas`, `Expedicion.Tiempo`, `Expedicion.Extraccion {Progreso, Punto}` |
| `lsDirectorExpedicion` | Sis_Director (detrás de `Sis_Enemigos`) | 2 | ritmo de la expedición y acontecimientos por datos (ADR-182, `Docs/42`) | `contexto ritmo motivo peso sitio decide empieza lleva acaba para informe` | `Expedicion.Mapas.<Id>.Director`, `scene.lsDirectorE` |
| `lsInvPartes` | Sis_Inventario (un bloque por parte; el núcleo, el último) | 1 o 2 | partes de la interfaz del inventario (ADR-105): `Robot Tienda Almacen Lista Menu Ficha` | los pasos `abrir cerrar armar firma destino soltar rapido opciones pulsar clic pintar textos encima pie nota ayuda`; contrato en la cabecera del núcleo | `runtimeScene.lsInvUI` |
| `lsResumen` | Sis_Resumen (penúltimo de toda escena jugable) | 1 | la única pantalla de resultados (fase 155, ADR-092, `Docs/34` §6) | `cuentas causa historia abierto reparte abrir dibuja paso continuar` | lee `Expedicion.Resultado`; viaja al Santuario |
| `lsCine` | Sis_Cinematicas | 2 | gestor de cinemáticas por datos (fase 115, ADR-050) | `jugar terminar activa entrada paso` (`entrada` la llama Sis_Input) | `Input.*` mientras dura, `Temporal.Cinematica`, `Expedicion.Cinematicas`; `scene.lsCineE` |
| `lsArmas` | Sis_Armas | 20 | sostener, apuntar y disparar un arma, y el choque de todas las balas (`balas`, fase 107), para el jugador y cualquier enemigo (fase 103, ADR-040) | `cfg crear sostener disparar punteria (fase 134, `Docs/30` §2) telescopica dibujaMira (fase 137, §5) balas barraRecarga jugador disparoJugador delJugador` | objetos `Arma`, `Bala`, `Effect_Arma`; en el jugador, su cargador |
| `lsEnemigos` | Sis_Enemigos | 33 | preparar enemigos desde `DatosGame.Enemigos`; daño centralizado; línea sin muros (fase 94) | `nombres preparar danar aturdir empujar despejado botin grupo sortea` | variables de la instancia |
| `lsNav` | Sis_Enemigos | 7 | Navegación de cualquier objeto con Pathfinding (fase 99, `Docs/21`): huella según la máscara, destinos, rutas, atascos y separación. Única que llama a `moveTo` | `fotograma crear ir parar olvidar desplaza celda destino recta toca` | `Config.IA`; memoria en `e.lsIA.nav` (no se guarda) |
| `lsIA` | Sis_Enemigos | 35 | IA de todos los enemigos (fase 97, `Docs/20` §0): percepción, estados, patrullas (andar = `lsNav`), ruidos. Cada enemigo tiene su objetivo (`e.lsIA.objetivo` = jugador vivo más cercano, fase 132); maniobras por datos: zigzag, esquivar, rodear, huir (v10, `Docs/31` §3) | `paso defs ruido ir parar pasear tirador puesto cobertura ESTADOS PERFILES` | `IA.*`, `Estado.Encombate`, `e.lsIA` (memoria, no se guarda), `scene.lsRuidos` |
| `lsOpciones` | Sis_Config_AudioVideo | 5 | opciones por datos (`Config.Opciones`): cargar, aplicar, guardar (fase 119, ADR-054) | `cargar categorias lista def valor texto frac poner mover restablecer` | `ConfigGame.*`, archivo `ConfigGlobal` |
| `lsMenu` | Sis_Menu_Comun | 7 | menú principal y de pausa por datos (`Menus.Data`) y archivos de partida (fase 119, ADR-054) | `paso partida ultima entrar borrar` | `scene.lsMenuUI`, `Partida.Actual`, `EstadosGame.Flujo.Solicitud`, archivos `Partida<n>` |
| `lsIdioma` | Sis_Config_AudioVideo (tras `lsOpciones`, al empezar cada escena) | 2 | idioma activo: base + capa de `DatosGame.Idiomas.Traducciones.<cod>` | `actual codigos nombre aplicar` | textos de `DatosGame` (ADR-029), `ConfigGame.Idioma` |
| `lsComercio` | Sis_Comercio | 26 | créditos, precios, stock de vendedores | `creditos puedePagar pagar cobrar precioVenta costeTexto materiales stock vendedor mesa receta recetas fabricar filasMesa` | `Perfil.Creditos`, alijo/mochila (costes), `DatosGame.Recetas`, `DatosGame.Mesas` (v4: fabricar en mesas; el stock ya no lleva recetas; v6: `filasMesa` con `Mesas.<Id>.Categorias` da filas con `cat`/`catNombre`/`catBloq`); v7: `reparables` incluye todo el equipo con `DurabilidadMax`, armas incluidas); v8: servicio médico `salud opcionMedico curar filasMedico`); v9: diálogo de NPC `filasNPC opcionNPC fichaNPC`; v11: `filasKit`, `pedido` lo abre Sis_Comercio) |
| `lsTactil` | Sis_Input (antes del bloque de apuntado) | 3 | botones y joystick en pantalla, y dónde los ha puesto el jugador (fase 191, ADR-108). No depende del juego | `sitios leer acciones pinta quita`; contrato en su cabecera | `Controles/TactilAjuste` en `ConfigGlobal` |
| `lsClima` | Sis_Nivel | 1 | lluvia, niebla y parecidos por datos (fase 194, ADR-107) | `elegir(mapa) paso` | `scene.lsClimaE`; no se guarda |
| `lsViaje` | Sis_Expedicion | 1 | cruzar un portal juntos, con cuenta, y cerrarlo (fase 276, ADR-158) | contrato en su cabecera | `Expedicion.Mapas.<Id>.Pasos` |
| `lsPatrones` | Sis_Enemigos (tras `lsIA`) | 3 | ataques de jefe por datos (fases 185 y 197, ADR-101); los llama `lsIA` | `patrones empieza elige patron`; un tipo nuevo es una entrada en `PATRONES` | `e.lsIA.P` y `e.lsIA.usados` |

## Orden de arranque (mapas: `Escena_Mapa`)
**Sis_Base** (`lsDatos`, `lsJugador`: las demás cuentan con ellas sin guarda) → Sis_Input → **Sis_Sonido** (`lsSonido`) → **Sis_Objetos** (`lsInv`, `lsFx`, `lsProgreso`, `lsMisiones`) → [MAPA-INICIO] → **Sis_Nivel** (`lsCarto`, `lsMapaPanel`, `lsNivel`, `lsInterior`, `lsBucle`) → **Sis_Expedicion** (`lsMapa`) → Sis_Contenedores → Sis_Inventario → **Sis_Jugador** (`lsRobot`) → **Sis_Puertas** (`lsPuertas`) → **Sis_Camara** (`lsCamara`) → **Sis_Cinematicas** (`lsCine`) → Sis_EstadosGame → Sis_Escena_Transicion → Sis_UI_HUD (`runtimeScene.lsInteraccion`) → Sis_Jugador_Mapa → Sis_Armas → **Sis_Enemigos** (`lsIA`, que en el primer fotograma espera a `lsEnemigos`) → Sis_Guardado → debug.
Santuario: igual sin Sis_Expedicion/Sis_Enemigos y con **Sis_Comercio** (`lsComercio`) y, detrás, Sis_Nivel.

**Regla:** un bloque que corre antes que el creador de una librería (o en una escena sin ella) debe protegerse (`const L = game.lsInv; if (!L) return;` o `E ? … : …`). En el primer fotograma esos bloques no hacen nada; desde el segundo todo existe. El validador falla si falta la guarda.

## Librerías en piezas (ADR-130)
| Sistema | Núcleo y piezas |
|---|---|
| `lsIA` | núcleo (memoria, pensar, perfiles) · Percepcion · Estados · Maniobras · Impulsos · Energia · Astucia · Posicion · Tirador · Explosivos · Golpes · Depurar · Paso |
| `lsInv` | núcleo (instancias, cuadrículas, equipo, peso) · Almacen · Botin · Armas · Accesos · Bolsas · Kit |
| `lsComercio` | núcleo (catálogo, precios, pagar) · Taller · Personas · Trato · Tanda (mercancía al azar) · Paso (vendedores) |
| `lsMisiones` | núcleo (progreso) · Eventos · Tablon |
| `lsReparto` | núcleo (terreno, sitios, validar) · Sectores · Salidas · Lugares · Enemigos · Grupos |
| `lsRed` | núcleo (conexión, mensajes, `revisa`) · Acuerdo · Ayuda · Botin · Regalo · Suelo · Explosiones · Mapa · Salidas · Volver (reconexión) · Vuelta (esperar, mirar, recuperar) · Vista · Paso |
| `lsMapaPanel` | núcleo (panel) · Contenido (qué se dibuja: geometría, puertas y lugares) · Guia (la marca en el mundo) · Paso |
| `lsArmas` | núcleo (sostener, disparar) · Balas · Mira · Jugador · Paso |
| `lsNivel` | núcleo (montar, salas, tiles) · Muros · Luz · Botin · Paso |
| `lsExtraccion` | núcleo (tipos, progreso) · Vista · Oleada · Paso |
| `lsDirectorExpedicion` | Núcleo · Ritmo · Seleccion · Efectos · Vista · Amigos · Paso |
| Inventario | paneles · Raton · Dibujo, más las partes `lsInvPartes` (ADR-105) |
| Saqueo | panel abierto · Cajas · Selector |

**Añadir una pieza:** copia un bloque `// [pieza de lsX] ...`, ponlo detrás del núcleo y antes de `Paso`, cambia el nombre en la primera línea, en la guarda y en la última línea. Lo privado del núcleo se pide con `const { ... } = X.dentro` (si no está, se añade allí). Un método que ya existe en otra pieza se cambia allí, no se repite. Pasa `val/librerias.py`.

**¿Cuándo?** Cuando el validador avisa del tope, o cuando lo nuevo es un tema propio (una maniobra, un tipo de panel, algo más con un amigo).

## Estado: temporal vs persistente
- `DatosGame`: definiciones, solo lectura.
- `Perfil`: lo único que se guarda (`ToJSON(Perfil)` en Sis_Guardado, solo al pedirlo).
- `Expedicion`: la run (mapas, robot, mochila, equipo arriesgado); no se guarda; se liquida al extraer/morir.
- `runtimeScene.ls*` (cachés y estado de escena): se pierden al cambiar de escena a propósito.

## Más librerías
| Librería | La crea | Versión | Notas | Funciones | Estado |
|---|---|---|---|---|---|
| `lsExpediciones` | Sis_Objetos (5.º bloque, tras `lsModulos`) | 14 | centro de expediciones: destinos por conexiones (`Config.Expediciones.Salidas` + portales), filas del panel, ficha del mapa, `partirA`; v3 resumen de la última expedición; v6 mapas que se descubren (`estado`, `descubrir`) y categorías | `rutas nombre filas ficha partirA filasResumen` | — |
| `lsMovimiento` | Sis_Jugador (bloque del movimiento) | 10 | rodar y reglas de accion (fase 92): `Config.Jugador.Acciones`; `entrada()` se llama al final de Sis_Input | `entrada velocidad activo cfg coste activas accion puede cancela reglas` | — |
| `lsExplosivos` | Sis_Armas (grupo «Sis_Armas_Explosivos») | 14 | granadas y explosiones por datos (`DatosGame.Explosiones`, `Items.<Id>.Lanzar`, `Proyectiles.<Id>.Explosion`); fase 95-96 | `def libre EFECTOS explotar proyectil lanzar paso` | — |
| `lsCombate` | Sis_Enemigos (tras la IA) | 1 | estado de combate (`Expedicion.Combate`) | — (solo estado) | — |
| `lsAnim` | Sis_Jugador (grupo `Sis_Jugador_Animacion`) | 8 | máquina de estados de animación por datos (`DatosGame.Animaciones`) | `estados resolver estadoJugador aplicar` | solo lectura de `DatosGame.Animaciones` y variables del Player |
| `lsModulos` | Sis_Objetos (4.º bloque, tras `lsMisiones`) | 5 | niveles de módulos (`Perfil.Santuario.Modulos`), efectos, proveedor de `lsStats`, filas del panel | `est def ids max nivel tiene sustituida efectos sincroniza fuente ficha textoEfectos sincroniza valor cupo stats pago cumple comprar filas` | `Perfil.Santuario.Modulos` (lectura; `comprar` escribe). `lsProgreso`, `lsInv` y `lsStats` la usan con guarda. |

## Historial de versiones
Cambios en librerías existentes: `lsInv` (`admite`, `usado`, `cupo`; v13 suma el bonus de módulos; v14 `catAbierta`; v15 secciones (`gridAlijo`, `seccion`, `sec`; `cupo/usado(sec)`); `lsComercio` v5: `reparables`, `filasReparacion`, mesa bloqueada por módulo), `lsProgreso` (fachada de módulos, v2), `lsComercio` (`filasMesa` con categoría, filas de reparación), `lsRobot` (`stats`, hecho en S1).

Panel de lista (S7): `DatosGame.Config.UI.Paneles.<tipo> {Lib, Filas, Vacio}` dice qué librería da las filas de cada tipo de panel; la función recibe el `id` y devuelve filas `{id, titulo, lineas[], boton, ok, hacer()}` (`hacer` devuelve un aviso, o `"@cerrar"` para cerrar el panel).

Fase 62 (durabilidad): `lsInv.dur(e)` v16 = `{dur, max, frac, estado, color, def}` o null (umbrales en `Config.Durabilidad`); `lsRobot` v5: `modulos` ignora lo inutilizado y `filasEquipo(id)` da las filas del panel `equipo`; `lsComercio` v7 repara todo el equipo.

Fase 63 (salud): `lsInv` v17 (`perfilDefecto` con `Robot`); `lsComercio` v8 servicio médico sobre `Perfil.Robot`.

Fase 64 (NPC): `lsComercio` v9 diálogo común; la ficha del panel de lista acepta `lado` (líneas cortas junto a la imagen).

Fase 65 (saqueo): `lsInv` v18 `tiempoRecogida(id)`; estado del selector en `runtimeScene.lsSaqueo {sel, manual, n}` y de la recogida en `runtimeScene.lsRecogida {o, t, total}` (no son librerías).

Fase 83 (trato): `lsComercio` v12 `tratoCuenta(id, compra, venta)` (cobras/pagas) y `trato(id, compra, venta)` atómico (copia de créditos/alijo/mochila y la restaura si algo no cabe) + `tratoDevolver(lista)` (mochila → alijo → `Perfil.Excedente`). Fase 84: `lsAnim` v2 `enemigo(escena, objeto, nombre)` + `CODIGOS`.
Fase 89: `lsInv` v24 `ordenar(lista, grid)` (lista nueva o null); `lsRobot` v7 `comparar` con armas y mochilas.

Fase 88: `lsExpediciones` v4 (`filasResumen` con la línea de fragmentos de orbe). Fase 127: v5 (la ficha dice las zonas de botín).

Fase 86 (tienda): `lsComercio` v13 `catDe(itemId)`, `categorias(id)` ([{cat, n}], pestañas) y `stock(id, cat)` (solo esa categoría).

Fase 103 (robots): `lsRobot` v8 `modulosDe(equipo)`, `armaduraDe`, `absorber`, `vestir` y `barra` (la misma barra en el HUD y sobre un enemigo); `lsEnemigos` v10 viste al enemigo (`Enemigos.<X>.Equipo` → `e.lsEquipo`) y limpia la memoria de instancias recicladas; `lsAnim` v3 y `Config.Animaciones` (varios enemigos, un juego de animaciones); `lsMapa` v5: el cuerpo guarda color, escala y lo que llevaba.

Fase 132 (base y mapas sin fin): `lsInv` v28, `lsRobot`, `lsStats`, `lsMovimiento`, `lsComercio` y el HUD leen los datos por `lsDatos`; `lsNav` v5 `mover(e, dx, dy)`; `lsNivel` v4 `sombras(…, bucle)`; `lsPuertas` v3 y `lsPatrullas` v2 miran a todos los jugadores.

Fases 141-145 (`Docs/32`): `lsArmas` v9 `gatillo`, `dibujo`; `lsInv` v31 `municionDe`, `descargar`, `esKit`, `mismo`; `lsEnemigos` v17 `aturdir`, `aturdido`; `lsMisiones` v4 `evento(tipo, datos, n)` genérico, `pendientes`, `falta`, `sitio`, `eventos`, `decir`, `descubre`; `lsProgreso` v3 `nombre(requisito)` y misiones como requisito; `lsNivel` v6 `sitios(scene, zona)`, `dejar(scene, e, [x, y])`, `esparcir`; `lsMapa` v9 los jefes los recrea quien los puso (`scene.lsJefeNuevo`).

Fases 146-150 (`Docs/33`): `lsInv` v32 `comprado`, `marcado`, `limpiaMarca`, `marcaSuelo`; `lsComercio` v15 `noVende(e)`; `lsMisiones` v5 cuenta y entrega desde la mochila; `lsPuertas` v4 `usar` (el aviso y la F los lleva el selector de Sis_Contenedores); `lsNivel` v7 `luz` pública, `sitios` por mueble y `lugar(sitios, itemId)`; `lsProgreso` v4 `aprender(id)` y planos en `tiene`.

Fases 151-156 (`Docs/34`): `lsInv` v33 `llevas`, `gasta`, `bolsas` (mochila y caja fuerte), `cajaAcepta`, `suena`; `lsEnemigos` `grupo(scene, encuentro, x, y, id)`; `lsPuertas` v5 (llaves); `lsSonido` v4 `pide(nombre)`; `lsModulos` v3 `sincroniza`, `fuente`, `ficha`, `textoEfectos`; `lsOpciones` v2 tipo `lista`, `elegido(id)`; `lsExpediciones` ya no tiene `filasResumen`; registro común `runtimeScene.lsFuentes`.

Fases 158-161 (`Docs/35`): `lsInv` v34 `rareza`, `casilla`, v35 `nombreArma`; `lsModulos` v4 `Panel` propio; `lsComercio` v18 `desarme`, `desarmar`, `filasDesarme`, v19 coloca primero lo grande en la tienda; `lsMisiones` v7 `sorteo` y eventos de mapa (acciones `Pelea` y `Botin`), v8 nombre del arma; `lsMapa` v10 pone el bando (`o.lsBando`) según el Id; `lsEnemigos` v19 `rival` y daño `Rival`; `lsIA` v12 elige entre rival y jugador; `lsArmas` v12 `bando` en cada bala; `lsJugador` v2 `vivo` vale para un enemigo con bando.

Fase 167 (P1.3): `lsEnemigos` v22 `empujar(e, px, dx, dy)` apunta el golpe en `e.lsEmpuje`; `lsIA` v13 `empujado` lo mueve cada fotograma con `lsNav` v6 `desplaza` (único que saca a un enemigo de su ruta; para en lo primero sólido).

Fase 168 (P1.4): `lsArmas` v14 `cfg` = `Config.FeedbackArma` < `Config.Familias.<Familia>` < `Armas.<X>.Feedback`; `lsFx` v2 `Adorno`.

Fase 169: `lsInv` v38 `vaCon(idA, idB)` (arma con sus balas y accesorios); partes `Menu` (paso `opciones`), `Robot` (`reparar` público), `Almacen` y `Ficha` v2; el núcleo presta `K.elegir`, `K.va(e)`, `K.huecos(e)`, `K.pieza(uid, ranura)`, `K.otroLado(p)` y `K.puedeSacar(p)`.

Fase 170 (P1.5): `lsMovimiento` v8 (salida con impulso y pulsación anticipada en `scene.lsPideRodar`); `lsIA` v14 `golpe` lleva `IA.Mirada` mientras `Ataque.Fase` ≠ 0 y pinta dónde cae.

Fase 171 (P1.6): `lsArmas` v15 suena al empezar y al completar la recarga del jugador (los eventos ya no lo hacen); `lsMarcas` v2 `cura`, `vidaBaja`.

Fase 172 (P2.1-P2.3, ADR-099): `lsInv` v39 `ajustes`, `dentroTope`, `excepcional`, y `tirar(tabla, fuente)`; `lsNivel` v9 `fuente(scene, caja)`; `lsEnemigos` v23 sortea arma y conjunto dentro del tope y deja inservible lo que lo supera; `lsMisiones` v10 pasa el Id del evento a sus acciones; `lsExpediciones` v8 `tope` (lo que venden las tiendas). Fase 173 (P2.4): `lsEnemigos` v24 aplica `Ajustes.Vida` y `Dano` al preparar.

Fases 178-180 (P3.1-P3.3, `Docs/25` §5): `lsSonido` v5 `cambios.Tono`, `Variantes`, `Prioridad`, `Alcance`, `Config.Sonido.{Juntos, Tension}`; `lsIA` v15 el aviso del golpe es el de la voz del enemigo; `lsEnemigos` v25 limpia `e.lsVoz`. Pasos y voces de enemigos: bloque «Efectos y voces de enemigos»; pasos del jugador: bloque «Polvo del jugador y pasos» (ya no hay temporizador `Pasos`).

Fase 182 (P4.1): `lsIA` v16 `c.motivo` (vista, ruido, aviso, golpe), llamada con retraso en `c.tAviso` y `ruido(..., aviso)`; `lsMarcas` v3 `enemigos`; los enemigos equipados apuntan `Combate.Arma.Aviso` s antes de cada ráfaga; `Config.Voces.<Voz>.Duda`.

Fase 183 (P4.2): `lsIA` v17 `batida` (quién más busca lo mismo) y `c.rincones`; `pasear(..., otros)` no elige un punto a menos de `Config.IA.Rincon` px de los de otro.

Fase 184 (P4.3): `lsIA` v18 `acecha` (dato `IA.Acecha`); `lsJugador` v3 `mira(scene, o)`, hacia dónde apunta el jugador de esta pantalla.

Fase 185 (P4.4, ADR-101): `lsIA` v19 perfil `jefe`, `patron` y `PATRONES` (un tipo nuevo de ataque de jefe es una entrada ahí); `lsEnemigos` v26 `aturdir(e, s, debil)`: aturdido por su propio error, dura entero y recibe más daño. La barra del jefe la dibuja el bloque de jefes de Sis_Expedicion.

Fase 186 (P4.5): `lsMisiones` v12 `jefe(mapa)`, quién ocupa el único hueco de jefe del mapa (`Expedicion.Mapas.<Id>.Jefe`); `scene.lsJefeNuevo` lo respeta.

Fase 188: `lsVision` v2 `e.lsTapado.si` (algo tapa a ese enemigo, combata o no); `lsIA` v20 lleva su propio reloj, que no corre en pausa; la barra de vida de todos los enemigos la dibuja el bloque «Enemigos equipados» con `lsRobot.barra`.

Fase 189: `lsComercio` v21 `vaciar(e, orden)` (balas y accesorios de un arma a los contenedores de `Perfil` en ese orden; false = no caben) y `guardar(x, orden)`; los usan `trato` y `desarmar`.

Fases 191-197: `lsMenu` v5 paneles «libres» (`Panel` = librería con `panel(scene, S, P, u)`), elementos que se arrastran y botones propios de una categoría de opciones; parte `Lista` v2 filas y páginas por datos (`Config.UI.Paneles.<tipo>.Fila`); `lsExpediciones` v9 orden de pestañas y niveles; `lsReparto` v3 una pasada; `lsNivel` v11 `cerca` (luces y sombras cerca de la cámara, ADR-109); `lsIA` v21 presta `datos` a `lsPatrones`.

Fases 202-206: el núcleo del inventario carga un arma con tiempo (`U.carga`, reloj real); `lsReparto` v4 `gira(plano, 0-7)`.

Fases 207-210: bloque «Una interfaz no dispara» de Sis_Input (ADR-110); `lsMovimiento` v9; `lsNivel` v12 `piso(scene, x, y)`, `S.deco`, lámparas que fallan y sombras redondas; `lsVision` v3 (lo alto también en `Decoraciones`); `lsReparto` v5 (no coloca nada sobre un árbol); `lsIA` v22 (el grupo de patrulla no se separa).

Fases 211-215: **`lsRed` v1** (Sis_Red, carpeta 1 Nucleo; ADR-116): `activar`, `unir`, `salir`, `semilla`, `tiro`, `panel`, `paso`; no la necesita nadie (todos la llaman con guarda). `lsNivel` v13 `anima`; `lsJugador` v4 (`todos` y `cercano` no cuentan a quien tenga `lsSoloVista`); `lsArmas` v16 `fogonazo(scene, arma, id)`; `lsInv` v43 y `lsMapa` v13 (`Piezas` en el suelo). Validador nuevo: `val/red.js` (varias pantallas y una red falsa).

Fases 216-219: **`lsEspejos` v1** (Sis_Red, antes de `lsRed`; ADR-117): `revisa`, `mio`, `foto`, `paso`; estado en `scene.lsEspejosE`; un espejo lleva `e.lsEspejo`. `lsRed` v2: `fuera`, `presentes`, `propone`, `contesta` (ADR-118), marcas y menú sin pausa; ya no existe `lsSoloVista`, un remoto lleva `lsRedN`. `lsJugador` v5 (`todos` cuenta a los remotos). `lsMapa` v14 `foto(o)` y `recrear(scene, id, v)`. `lsNav` v7 `velocidad(e)` (úsala en vez de `pf.getSpeed()`: vale para espejos). `lsIA` v24 (`caido`, `asustado`, `espejo`, `c.pats`). `lsPatrones` v2 (cualquier enemigo). `lsPatrullas` v4, `lsEnemigos` v27 (tipo de daño `Amigo`), `lsPuertas` v7 (`q.id`, `pon`).

Fases 220-223: **`lsPeligro` v1** (Sis_Nivel, después de `lsClima`; ADR-121): `fase(d, t)`, `paso`; estado en `scene.lsPeligroE`; deja en `Player.lsPeligro` el estado de la zona pisada, que pone `supervivencia.js`. `lsNivel` v14: luz del clima al montar, y `fuente` da `Interes_<Id>` en las cajas de un punto de interés. `lsReparto` v6: `Peligro` de un punto. `lsMenu` v6: condición `Multijugador`. `lsOpciones` v4: `Aplica: "Red"`.

Fases 228-233: `lsInv` v47 `kitFalta(perfil)`, `kitCumple` ("Tiene", "Espera" o ""), `kitEntregar(perfil, todo)`, y `meter` da `uid` nuevo a lo que no cabe; `lsComercio` v22 (filas del kit); `lsIA` v25 `refugio`, `dash` y datos `Tactica.Asoma`, `IA.Dash`; `lsReparto` v9 `Salidas.Libres` y `Muebles {letra: tipo}` de un punto de interés; formas de `Portal` (`DatosGame.Portales`).

Fases 224-227: **`lsInicio` v1** (Sis_Menu_Principal; ADR-125): `kits`, `panel`, `empezar`, `paso` (true mientras dura la introducción); estado en `scene.lsIntroE`. `lsReparto` v7 `rincon`, `mueble`, `muebles`; `lsNivel` v15 lee `o.lsZona`; `lsInv` v46 `equiparLibre`, `kitObjetos`, y `meter` recoloca (`L.reordenada`); `lsMenu` v7 `P.rects`, `P.iconos` y `entrar(scene, n, kit)`; partes `Almacen` v4 y `Menu` v3 con atajos (`scene.lsTeclasInv`, lo pone «Una interfaz no dispara»).

Fases 236-237: `lsComercio` v23 `enVenta(oferta)`, `ofertas()` ({ItemId: créditos por unidad}), `pagoReceta(receta, ofertas)` con `Compra`; Paso anima a los vendedores (`Config.NPC.Gente`).

Fases 238-240: `lsRed` v4, pieza **Botin** (`botinMio`, `botinRevisa`, `botin`); parte de inventario `Menu` v4 (`Montar`).

Fase 251 (ADR-138): `lsIA` v27 (un tirador con `e.lsArmado.fijo` se para); el bloque de enemigos equipados dibuja la línea por donde va la bala, y `fijo` es un punto [x, y].

Fase 250 (ADR-137): el bloque de enemigos equipados lee `Armas.<X>.Tirador`; `lsRed` v5 no reenvía a quien lleva `Config.Red.Olvida` s callado.

Fase 252 (ADR-139): `lsIA` v28 `vigila` (`Tactica.Vigila`); `lsArmas` v18 `disparar` con `hasta` y `zona`; `lsExplosivos` v12 `avisa(scene, x, y, id, s)`.

Fase 253 (ADR-140): `lsIA` v29, pieza **Retirada** (`retirada`, `aSalvo`, `curando`); `lsEnemigos` v29 (`botin` suma lo que no gastó); `lsEspejos` v3 (marca 8 = curándose).

Fase 254 (ADR-141): `lsIA` v30, pieza **Objetivo** (`objetivo`, `elige`); `lsEnemigos` v30 `hostil`, `rivales` (sustituye a `rival`) y `danar(e, n, tipo, quien)`; `lsArmas` v19 (`quien`, `espejo`); `lsExplosivos` v13 (`bando`); `lsBucle` v2; `lsJugador` v7.

Fase 255 (ADR-142): `lsIA` v31 `conArma(e, def, inst)` con `Combate.Distancia.PorArma`; enemigos equipados con `Cambia`, `Cargadores` y `Familias` (la configuración es de cada arma, `M.armas[i].a`); `lsAnim` v5, estado `Rodar` para un enemigo con impulso.

Fase 256 (ADR-143): `lsReparto` v10, `pasos`, `cabePaso` y `entro` (pieza Salidas); `scene.lsLlego` = el `Portal` por el que acabas de llegar.

Fase 257 (ADR-144): `lsAnim` v6, `estadoJugador` con `SigiloQuieto`, `Curar`, `Sellar` y sus `...Andando`; `Player.Curacion.Anim`.

Fase 258 (ADR-145): `lsExpediciones` v10 `ganado()` (calidad por mapas extraídos); `lsComercio` v25, pieza Tanda: `tanda(id)`, `referencia(itemId, A)`, `sorteaTanda(A, tope)`, `renueva()` (la llama la carga del Santuario) y `vende(id, compra)` (la llama `trato`).

Fases 259-261 (ADR-146 y 147): `lsRed` v6, pieza **Vuelta** (`espera`, `mirar`, `miran`, `apunta`, `anota`, `vuelta`); `lsResumen` espera a `lsRed.mirar`; `lsInv` `recuperado(e)`; `lsComercio` `deRecuperado(coste)`; `lsArmas` v20 `amigo(scene, arma, id)` (las balas de un amigo se ven y no hieren).

Fases 246-249 (ADR-136): `lsComercio` v24 (`trato` equipa lo que tiene hueco libre); parte de inventario `Menu` v6; `lsCarto` v5 sin `permanente` ni `consolidar`, y `lsMapaPanel` v5 (solo `vistas`); `lsNivel` v17 `plano(scene, zona)` con `Gira`; `lsIA` v26 `conArma(e, def)` (`c.def` ya trae la vista de su arma); `lsArmas` v17 `telescopica(pl)` lee `pl.lsMira`, que apunta Sis_Expedicion con `lsInv.statsArma(...).Telescopica`.

Fases 241-245 (ADR-135): `lsNivel` v16 `tile(scene, capa, x, y)` y pieza **Muros** (`muro`, `alMano`, `alcance`); `lsEnemigos` v28; `lsExplosivos` v11 (`Muros` 0-1); `lsInterior` v2; `lsCamara` v6; `lsCine` v2; `lsJugador` v6 (`vivo`); `lsCarto` v4 `sector`, `aprende(scene, sectores, salidas)`, `salidas(scene)`, `ensena`; `lsMapaPanel` v4 `panel`, `tactil`, `pasos`, `amigos` y pieza **Guia**; `lsRed`, piezas **Regalo** (`puedeDar`, `dar`, `aQuien`) y **Mapa**, más `figura`; `lsPuertas` v8 (`Abierta`); parte de inventario `Menu` v5 (`Dar`).

Fases 263-264 (ADR-148 y 149): `lsIA` v32, pieza **Incursion**, y `repone(e, dt)`; `lsPatrullas` v5 `incursor`; `lsEnemigos` v31 (`e.lsCarga`, `Loot.Desgaste`); `lsInv.dentroTope` deja pasar un plano un color; `lsComercio` v26 (valor de lo gastado).

Fases 265-266 (ADR-150): `lsInterior` v3, pieza **Pisos**: `planta(scene, x, y)`, `pisos(scene)`, `pie(portal)`, `rotulo(portal)`, `hacia(scene, x, y, tx, ty)` (primera escalera del camino) y `usa(scene, portal)`; `lsIA` v33 cruza plantas; `lsReparto` v11 `pasos()` y `PorZona`.

Fase 267 (ADR-151): `lsRed` v7, pieza **Suelo**: `tira(objeto)`, `sueloMio`, `sueloRevisa`, `idosRevisa`, `suelo`; el Id va en `o.lsRedId` y se guarda como `RedId`.

Fases 268-272 (ADR-152 a 155): `lsIA` v34, piezas **Energia** y **Astucia** y una sola `rueda`; `lsReparto` v12 `hueco(scene, x, y, con)`; `lsTactil` v2 (dueño de cada dedo, `ignora`); `lsNivel` v18 `alumbra`/`apaga`; `lsRed` v8 y `lsEspejos` v5 (lo que no cambia se repite cada 0,4 s).

Fases 273-283 (ADR-156 a 166): `lsNivel` v19 (sombras sin huecos); `lsRed` v10, piezas **Volver** y **Explosiones**; `lsExplosivos` v14 (daño a todos, `Propios`); `lsViaje` v1; `lsInv` v48, piezas **Accesos** (`accesos.elige pref prefiere sitio bajo`) y **Bolsas** (`zonas puesta contenido mochilaVar cambiaMochila`); `lsMovimiento` v10 (`Habilidades`); `lsModulos` v5; `lsMisiones` v13 (`filasExpedicion`); `lsIA` v35, piezas **Explosivos** y **Posicion** (`perfil colocado`); `lsDatos` v4 `ancla`; `lsTactil` v3 (sitios según la pantalla). En el inventario, `K.C` ya no es fija: usa `K.der` (borde derecho), `K.alto(h)` (alto de un botón) y `K.ventana` (cuadrícula por partes).

Fases 285-289 (ADR-167 a 169, `Docs/39`): `lsDatos` v5 (`siguiente`, `escena`, `mapaDe`); `lsReparto` v13, pieza **Sectores** (`papeles(mapa, escena)`, `sectores`, `pesa(scene, sitios, clave)`); `lsCarto` v6 (sectores con nombre y un plano por escena); `lsRed` v11 (el pacto va con el mapa y la semilla).

Fases 293-296 (ADR-173 a 177, `Docs/41`): **`lsTiempo` v1** (Sis_Expedicion; reloj del mapa, `scene.lsSinTiempo`) y **`lsDimension` v1** (Sis_Cinematicas; `grietas rompe tunel fueraTunel`, no guarda nada); `lsArmas` v21 (`sostener` con `agachado` y `embiste`); `lsPatrones` v4 (`Empuja`, `Astuta`) y `lsIA.embiste`; `lsCine` v3 (tipo `Tunel`); `lsRed` v12 (`faltan`, versión de red 10); `lsResumen` v2 (espera a `rompe`); `lsExpediciones` v12 (`listoPara` antes de salir); `lsComercio`, pieza **Preparar** (`preparar preparaTodo pidePreparar filasEquipar listoPara`).

Fase 297 (ADR-178): `lsInv` v49, pieza **Plantillas** (`plantillas.una cual elige pon copia sanea guarda vale equipo`, `cargador(armaId)`); `lsComercio` v27, pieza Preparar rehecha (`plan equipa opciones faltas faltaTexto avisaSalida avisado pidePreparar`; ya no hay `listoPara` ni `filasEquipar`); parte **Plantilla** v1 del inventario; `lsExpediciones` v13. Un panel con `Propio` en `Config.UI.Paneles` lo dibuja su parte, no la lista.

Fase 298 (ADR-179): `lsInv` v50, `plantillas` con listas de consumibles (`varios lleva borra arma peso`; `pon` cambia uno sin tocar los demás); parte **Plantilla** v2; `lsMisiones.lineas()` da `[{titulo, lista, hecha}]`; `lsTiempo` v2 solo cuenta (`scene.lsTiempoE {ver, s, poco}`) y lo dibuja el bloque «Ventanas del HUD» de Sis_UI_HUD; `lsRed` v13 (copiar y pegar el código; los mensajes no cambian).

Fase 299 (ADR-180 y 181): `lsInv` v51, `plantillas` con `Piezas` y `Nombre` (`esArma ranuras monta renombra titulo nombre`); `lsComercio` v28 (`plan().E.<Arma>.piezas`, `opciones(hueco, arma, ranura)`); `lsRobot.comparar(e, raiz, con)` y `parejo(a, b)`; partes de inventario **Comparar** v1 (en el bloque de `Ficha` v3), `Menu` v9 y `Plantilla` v3; `lsExtraccion` v5; `lsRed` v14, pieza **Salidas** (`salidasMio`, `salidasRevisa`, `salidas`; deja `scene.lsEnlaces`).
Fase 300 (ADR-182): **`lsDirectorExpedicion` v1**; `lsPatrullas` v7 `desvia(scene, ruta, x, y)`; `lsPuertas` v9 `traba(scene, q, si)` y `q.trabada`; `lsNivel` v20 lámparas con `q.director` ("Apaga" o "Falla"); `lsFx` v3 `VFX.<Id>.Tamano` (partículas grandes con su `Flujo`); `lsMisiones.dentro.ACCIONES`.

Fase 301 (ADR-183 y 184): `lsExpediciones` v14 `cats()` (todas las pestañas) y `tope()` sin depender de los mapas abiertos; parte `Lista` v4 (`Config.UI.Paneles.<tipo>.Cats`); `lsDirectorExpedicion` v2, pieza **Amigos** (`manda revisa copia espejo toma`) y `gente cuanto alaVista`; `lsRed` v15 (`dr`, versión de red 12); `lsMapaPanel` v7, pieza **Contenido**; `lsOpciones` v5 (idioma del aparato).
