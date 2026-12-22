# 02 — Inventario de sistemas

> **HISTÓRICO (13-dic-2026).** Describe `Lost_Signal.json` (shooter de oleadas, congelado y borrado del disco; `git show 8dd703d:Lost_Signal.json`). El estado vigente del proyecto está en `11_AUDITORIA_FASE0.md` y `10_BASE_EXTRACCION.md`.

Generado a partir de `Lost_Signal.json` (SHA-256 `1532fc2a…70a1`). Las secciones A–H se generaron por script (ver `09_WORKFLOW.md`); la tabla de sistemas está escrita a mano tras leer los eventos.

Estados: **IMPL** implementado · **PARCIAL** parcialmente implementado · **NO** no implementado (solo estructura) · **NV** no verificable estáticamente · **INACTIVO** implementado pero nunca se activa.

## Sistemas lógicos

| Sistema | Ubicación | Estado | Notas |
|---|---|---|---|
| Entrada (acciones lógicas) | `Sis_Input` | IMPL | Teclado/ratón; táctil solo `Click`. |
| Transición de escena | `Sis_Escena_Transicion` | IMPL | Efecto CRT 3 fases; único `Scene()` de juego (más 2 en menú). |
| Tránsito de enemigos entre escenas | `Sis_Escena_Transicion` + `Mapa_CentroComercial` (JS) | INACTIVO | Nadie pone `Partida.Transito.Conservar = 1`. |
| Estados de flujo (Jugando/Pausa/Muerte) | `Sis_EstadosGame` | IMPL | Por solicitudes; NV en ejecución. |
| Menú de pausa por datos | `Sis_EstadosGame` + `Menus.Data.Pausa` | IMPL | |
| Menú principal, ranuras, intro | `Sis_Menu_Principal` | IMPL | 3 slots `Partida0..2`. |
| Popup Sí/No | `Sis_Menu_Comun` | IMPL | |
| Opciones audio/vídeo | `Sis_Config_AudioVideo` | IMPL | Grupo de almacenamiento `ConfigGlobal`. |
| Carga de perfil versionada | `Sis_Guardado_Carga` | IMPL / NV | JSON v1 + migración legado + backups. Solo en Hub. |
| Guardado por solicitud | `Sis_Guardado` | IMPL / NV | Banderas `Guardado.Pedir*`. |
| Motor de interacción (prompts) | `Sis_UI_HUD` (JS) | IMPL | Proveedores en 5 sistemas. |
| HUD (vida, munición, puntos, rondas, estamina, perks) | `Sis_UI_HUD` | IMPL | Mezcla HUD genérico y HUD de oleadas. |
| Jugador: movimiento, sprint, animación, cámara, luz | `Sis_Jugador` | IMPL | |
| Muerte del jugador + Fénix + recompensa Señal | `Sis_Mapa/Sis_Jugador_Muerte` | IMPL | Recompensa al morir: incompatible con extracción. |
| Armas: slots | `Sis_Mapa/Sis_Armas_Slots` | IMPL | Slot 3 fijo a Látigo. |
| Armas: disparo Auto/Semi/Melee, multiproyectil, críticos | `Sis_Armas_Disparo` | IMPL | Data-driven por `DatosGame.Armas`. |
| Armas: recarga | `Sis_Armas_Recarga` | IMPL | |
| Efectos: Explosión, Sangrado | `Sis_Armas_Efectos` | IMPL | |
| Efectos: Veneno, Eléctrico | `Sis_Armas_Efectos` | NO | Evento vacío. |
| Compra de armas en pared | `Sis_Armas_Compra` (JS) | IMPL | Economía de puntos. |
| Tragaperras de armas | `Sis_Mundo_SlotMachine` (JS) | IMPL | Economía de puntos. |
| Spawn por spawner/peso | `Sis_Combate_Oleadas` (JS) | IMPL | |
| Oleadas, dificultad, especiales | `Sis_Combate_Oleadas` (JS) | IMPL | |
| Despawn fuera de cámara / atascos | `Sis_Combate_Enemigos` | IMPL | |
| IA: máquina de estados, flip | `Sis_Combate_Enemigos` | IMPL | |
| IA: movimiento melee | `Sis_Combate_Enemigos` | IMPL | |
| IA: movimiento de rango | `Sis_Combate_Enemigos` | PARCIAL | Movimiento sí; no hay ataque a distancia ni enemigo `rango`. |
| Ataque melee enemigo (hitbox) | `Sis_Combate_Enemigos` | IMPL | |
| Daño a enemigos (bala, látigo, knockback, hit-stop) | `Sis_Combate_DanoArmas` | IMPL | |
| Obstáculos, llaves y zonas | `Sis_Mundo_Comun` | IMPL | Abren zonas y spawners. |
| Items recolectables / inventario de llaves | `Sis_Mundo_Comun` | PARCIAL | Bug: comprueba siempre `LlaveOro`; no persiste. |
| Transparencias de paredes | `Sis_Mundo_Comun` | IMPL | |
| Hub: NPC y diálogos | `Sis_Hub` | IMPL | |
| Hub: ciclo día/noche y reloj | `Sis_Hub` + `Santuario` | IMPL | Reloj se guarda. |
| Hub: selector de mapas | eventos de `Santuario` | IMPL | 1 mapa real + 1 placeholder. |
| Perks: tienda del Hub (Señal) | `Perks_Hub_Tienda` | IMPL | |
| Perks: altares y mejoras (puntos) | `Perks_Mapa_Altares` (JS) | IMPL | |
| Perks: efectos | `Perks_Mapa_Efectos` (JS) | IMPL / NV | Script de 10 K que reescribe stats de jugador y de `DatosGame.Armas`. |
| Textos centralizados (i18n básico) | `DatosGame.Textos` + bloques `[TEXTOS]` | PARCIAL | Sin cambio de idioma; `ConfigGame.Idioma` citado pero no existe. |
| Depuración | escenas | IMPL | `ConfigGame.Debug.Activo = 1` por defecto. |
| Inventario/loot/alijo/extracción | — | NO | No existe nada equivalente. |


## A. Eventos externos

| Externo | Escena asociada (editor) | Nº eventos | Bloques JS |
|---|---|---|---|
| `Sis_Escena_Transicion` | Santuario | 33 | 1 |
| `Sis_Config_AudioVideo` | Mapa_CentroComercial | 50 | 0 |
| `Sis_Guardado_Carga` | Santuario | 74 | 0 |
| `Sis_Menu_Principal` | Menu_Principal | 76 | 0 |
| `Sis_Menu_Comun` | Menu_Principal | 16 | 0 |
| `Sis_UI_HUD` | Mapa_CentroComercial | 79 | 2 |
| `Sis_Jugador` | Santuario | 82 | 0 |
| `Sis_Mundo_Comun` | Santuario | 54 | 3 |
| `Sis_Hub` | Santuario | 61 | 1 |
| `Sis_Guardado` | Mapa_CentroComercial | 14 | 0 |
| `Sis_Input` | Santuario | 19 | 0 |
| `Sis_Mapa` | Mapa_CentroComercial | 405 | 8 |
| `Perks_Mapa_Efectos` | Mapa_CentroComercial | 38 | 1 |
| `Perks_Mapa_Altares` | Mapa_CentroComercial | 106 | 2 |
| `Perks_Hub_Tienda` | Santuario | 46 | 0 |
| `Sis_EstadosGame` | Santuario | 51 | 0 |

## B. Diseños externos

| Diseño | Escena | Instancias |
|---|---|---|
| `UI_HUD` | Mapa_CentroComercial | 15 |
| `UI_Inventario` | Mapa_CentroComercial | 14 |
| `UI_Muerte` | Mapa_CentroComercial | 10 |
| `UI_Pausa` | Mapa_CentroComercial | 4 |
| `UI_Opciones` | Mapa_CentroComercial | 8 |
| `UI_Transicion` | Mapa_CentroComercial | 1 |
| `UI_Altar` | Mapa_CentroComercial | 18 |
| `UI_Mejora` | Mapa_CentroComercial | 10 |
| `UI_Hub_SeleccionMapa` | Santuario | 8 |
| `UI_Hub_Reloj` | Santuario | 1 |
| `UI_Hub_Dialogo` | Santuario | 3 |
| `UI_Hub_TiendaPerks` | Santuario | 19 |
| `UI_Menu_Slots` | Menu_Principal | 4 |
| `UI_Menu_Audio` | Menu_Principal | 6 |
| `UI_Menu_Pantalla` | Menu_Principal | 2 |
| `UI_Menu_Popup` | Menu_Principal | 2 |
| `UI_Menu_Transicion` | Menu_Principal | 1 |

## C. Objetos globales

| Objeto | Tipo | Comportamientos | Variables raíz |
|---|---|---|---|
| `Player` | Sprite | FlashColor, FlashEffect, Health, SmoothCamera, TweenBehavior | Estado, Movimiento, Sprint, Vida, Stats, Inventario, Base, Perks, Armas |
| `Texto_Vida` | Text | TweenBehavior |  |
| `Arma` | Sprite | Flash, TweenBehavior |  |
| `Bala` | Sprite | AdvancedProjectile | PenetracionB, EnemigosAtravesados, EfectoPropio, DanoPropio, DanoAreaPropio |
| `EnemySpawner` | Sprite |  | Activo, IDSpawner, PrioridadSpawn, ZonaPertenece, ElegidoParaSpawn, ContadorSpawns |
| `Vastago` | Sprite | FlashEffect, PathfindingBehavior, PathfindingObstacleBehavior | Stats, Knockback, Ataque, Estado, Modificadores, Identificacion, Movimiento, Sangrado |
| `UI_ArmaPuntos` | Text | AnchorBehavior, TweenBehavior |  |
| `Texto_MunicionActual` | Text | AnchorBehavior, TweenBehavior |  |
| `Texto_NombreArmaActual` | Text | AnchorBehavior, TweenBehavior |  |
| `HitboxEnemys` | Sprite |  | DanoAtaque, PropietarioID, Terminado, DuracionHitbox |
| `PanelArma` | Sprite | AnchorBehavior, TweenBehavior |  |
| `RecargaSegundos` | Text | AnchorBehavior, TweenBehavior |  |
| `ZonaTrigger` | Sprite |  | IDZona, Desbloqueada, Activada |
| `ItemRecolectable` | Sprite | TweenBehavior | Identificacion, Recoleccion, InventarioDestino, Debug, UniqueID |
| `UI_Inventario_Item` | Sprite | AnchorBehavior, TweenBehavior | SlotID, Recogido, IniciarFade |
| `UI_Inventario_Item_Cantidad` | Text | AnchorBehavior, TweenBehavior | SlotID, Categoria |
| `Skorn` | Sprite | FlashEffect, PathfindingBehavior, PathfindingObstacleBehavior | Stats, Knockback, Ataque, Estado, Modificadores, Identificacion, Movimiento, Sangrado |
| `Obstaculo` | Sprite | PathfindingObstacleBehavior | IDZona, TipoObstaculo, Desbloqueado, Costo, RequiereLlave, NombreLlave, TipoAnimacion, VisualNombreLlave |
| `UI_Prompt` | BBText | AnchorBehavior, TweenBehavior |  |
| `Compra_Arma` | Sprite |  | CompraArmaData |
| `CursorMouse` | Sprite | TweenBehavior |  |
| `UI_Muerte_Fondo` | Sprite | AnchorBehavior, TweenBehavior |  |
| `TV_Vida` | Sprite | AnchorBehavior, TweenBehavior |  |
| `PopupTexto` | BBText | TweenBehavior |  |
| `PopupBotonTexto` | Text | TweenBehavior | Indice |
| `PausaBotonTexto` | Text | TweenBehavior | Indice |
| `PausaOverlay` | Sprite | AnchorBehavior, TweenBehavior |  |
| `PopupPanel` | Sprite | AnchorBehavior, TweenBehavior |  |
| `PausaBotonIniciador` | Sprite | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Kills` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Oleada` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Tiempo` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Puntos` | Text | AnchorBehavior, TweenBehavior |  |
| `Transition_Cortina` | Drawer | AnchorBehavior, TweenBehavior |  |
| `Slider_SFX` | PanelSpriteSlider | AnchorBehavior, TweenBehavior |  |
| `Slider_Musica` | PanelSpriteSlider | AnchorBehavior, TweenBehavior |  |
| `Slider_Master` | PanelSpriteSlider | AnchorBehavior, TweenBehavior |  |
| `Texto_Master` | Text | AnchorBehavior, TweenBehavior |  |
| `Texto_SFX` | Text | AnchorBehavior, TweenBehavior |  |
| `Texto_Musica` | Text | AnchorBehavior, TweenBehavior |  |
| `Toggle_Fullscreen` | SpriteToggleSwitch | AnchorBehavior, TweenBehavior |  |
| `Texto_Fullscreen` | Text | AnchorBehavior, TweenBehavior |  |
| `Polvo_Caminar` | ParticleEmitter | TweenBehavior |  |
| `PlayerCentro` | Sprite |  |  |
| `Obstacle_Pathfading` | Sprite | PathfindingObstacleBehavior |  |
| `ZonaExplosion` | Sprite |  | DanoZona, DuracionActiva, TipoEfecto |
| `Effect_Arma` | Sprite | TweenBehavior |  |
| `LuzJugador` | LightObject |  |  |
| `Ambiente` | LightObject |  |  |
| `HitboxLatigo` | Sprite |  |  |
| `TextoDaño` | Text | TweenBehavior |  |
| `SangreImpacto` | ParticleEmitter |  |  |
| `UI_BarraStamina` | PanelSpriteContinuousBar | TweenBehavior |  |
| `UI_RondaActual` | Text | FlashEffect, TweenBehavior |  |
| `UI_TextoPuntos` | Text | TweenBehavior |  |
| `PuntoSlotmachine` | Sprite |  | IDPunto |
| `SlotmachineHUD` | Sprite |  |  |
| `Slotmachine` | Sprite | PathfindingObstacleBehavior, TweenBehavior | PuntoActual |
| `TextSlotMachine` | Text | Flash |  |
| `SlotmachineSpinDisplay` | Sprite | Flash, TweenBehavior | Columna |
| `UI_Señal` | Text | TweenBehavior |  |
| `UI_PerkIcono` | Sprite | TweenBehavior | SlotIndex |
| `UI_Inventario_Panel` | Sprite | AnchorBehavior, TweenBehavior |  |
| `Bordes` | Sprite | AnchorBehavior, TweenBehavior |  |
| `UI_Inventario_Titulo` | Text | AnchorBehavior, TweenBehavior |  |
| `PausaTitulo` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Titulo` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Text1` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Text2` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Text3` | Text | AnchorBehavior, TweenBehavior |  |
| `UI_Muerte_Text4` | Text | AnchorBehavior, TweenBehavior |  |

### Grupos globales

- `UI_Inventario_Llaves`: UI_Inventario_Item
- `UI_Muerte`: UI_Muerte_Titulo, UI_Muerte_Kills, UI_Muerte_Oleada, UI_Muerte_Text1, UI_Muerte_Text2, UI_Muerte_Text3, UI_Muerte_Tiempo, UI_Muerte_Puntos, UI_Muerte_Text4
- `UI_Inventario_Todo`: UI_Inventario_Panel, UI_Inventario_Titulo, Bordes, UI_Inventario_Item_Cantidad
- `HUD`: Texto_Vida, Texto_MunicionActual, PanelArma, Texto_NombreArmaActual, UI_ArmaPuntos, RecargaSegundos, TV_Vida, UI_BarraStamina, UI_RondaActual, UI_Señal
- `Solidos`: Obstaculo, Compra_Arma, Slotmachine, Colisiones, TV_MapaSelector
- `VideoButtons`: Toggle_Fullscreen, Texto_Fullscreen
- `Jugador`: Arma, Player
- `SonidoButtons`: Slider_SFX, Slider_Master, Slider_Musica, Texto_Musica, Texto_Master, Texto_SFX
- `Enemys`: Vastago, Skorn

## D. Escena `Menu_Principal`

| Objeto | Tipo | Comportamientos | Variables raíz |
|---|---|---|---|
| `BotonIniciador` | Sprite | AnchorBehavior, TweenBehavior |  |
| `BotonTexto` | Text | AnchorBehavior, TweenBehavior | Indice |
| `Transition_Cortina` | Drawer | TweenBehavior |  |
| `Fondo` | Sprite | AnchorBehavior |  |
| `BotonBorrarPartida` | Text | AnchorBehavior, TweenBehavior | NumeroSlot |
| `PopupPanel` | Sprite | AnchorBehavior |  |
| `PopupBotonTexto` | Text | AnchorBehavior, TweenBehavior | Indice |
| `PopupTexto` | Text | AnchorBehavior, TweenBehavior |  |

Grupos: `BotonOpciones` (BotonTexto)

Instancias: Fondo×1

## D. Escena `Santuario`

| Objeto | Tipo | Comportamientos | Variables raíz |
|---|---|---|---|
| `TextDebugg` | Text |  |  |
| `TextDebugg2` | Text |  |  |
| `TextDebugg3` | Text |  |  |
| `Suelos` | SimpleTileMap | LightObstacleBehavior |  |
| `Traspasables` | SimpleTileMap | TweenBehavior |  |
| `Colisiones` | SimpleTileMap | PathfindingObstacleBehavior |  |
| `TV_MapaSelector` | Sprite |  | Activo, MapasDisponibles |
| `UI_Mapa_Nombre` | Text | TweenBehavior |  |
| `UI_Mapa_Estado` | Text | TweenBehavior |  |
| `UI_BotonAnterior` | Text | TweenBehavior |  |
| `UI_BotonSiguiente` | Text | TweenBehavior |  |
| `UI_BotonJugar` | Text | TweenBehavior |  |
| `UI_BotonCancelar` | Text | TweenBehavior |  |
| `TV_Selector` | LightObject |  |  |
| `Decoraciones` | SimpleTileMap | TweenBehavior |  |
| `RelojTexto` | Text | TweenBehavior |  |
| `UI_DialogoCaja` | Sprite | TweenBehavior |  |
| `UI_DialogoNombre` | Text | TweenBehavior |  |
| `UI_DialogoTexto` | BBText | TweenBehavior |  |
| `NPCs` | Sprite |  | IDNPC |
| `UI_TiendaFondo` | Sprite | TweenBehavior |  |
| `UI_PerkCard` | Sprite | TweenBehavior | SlotIndex |
| `UI_PerkEstado` | Text | TweenBehavior | SlotIndex |
| `UI_PerkDesc` | Text | TweenBehavior | SlotIndex |
| `UI_TiendaCosto` | Text | TweenBehavior | SlotIndex |
| `UI_PerkNombre` | Text | TweenBehavior | SlotIndex |
| `UI_TiendaSeñal` | Text | TweenBehavior |  |
| `UI_PerkConfirmar` | Text | TweenBehavior | SlotIndex |
| `UI_TiendaSalir` | Text | TweenBehavior |  |
| `UI_SeleccionMapa_Fondo` | Sprite | TweenBehavior |  |
| `UI_Mapa_Imagen` | Sprite | TweenBehavior |  |
| `UI_DialogoPrompt` | Text | TweenBehavior |  |
| `UI_TiendaTitulo` | Text | TweenBehavior |  |
| `UI_TiendaCerrar` | Text | TweenBehavior |  |

Grupos: `Selector_mapa` (UI_Mapa_Nombre, UI_Mapa_Estado, UI_BotonAnterior, UI_BotonSiguiente, UI_BotonJugar, UI_BotonCancelar, UI_SeleccionMapa_Fondo, UI_Mapa_Imagen, RelojTexto); `Dialogue_Npc` (UI_DialogoNombre, UI_DialogoPrompt, UI_DialogoTexto); `Tienda_Perks` (UI_PerkCard, UI_TiendaTitulo, UI_TiendaCerrar, UI_PerkEstado, UI_PerkDesc, UI_TiendaCosto, UI_PerkNombre, UI_TiendaSeñal, UI_PerkConfirmar, UI_TiendaSalir); `BotonOpciones` (PausaBotonTexto); `HUD_Hub` (TV_Vida, UI_BarraStamina, Texto_Vida, UI_Prompt)

Instancias: Ambiente×4, NPCs×2, Player×1, Suelos×1, Polvo_Caminar×1, PlayerCentro×1, TV_MapaSelector×1, Traspasables×1, TV_Selector×1, LuzJugador×1, Decoraciones×1, Colisiones×1

## D. Escena `Mapa_CentroComercial`

| Objeto | Tipo | Comportamientos | Variables raíz |
|---|---|---|---|
| `TextDebugg` | Text |  |  |
| `TextoOleada` | Text |  |  |
| `TextDebugg2` | Text |  |  |
| `TextDebugg3` | Text |  |  |
| `Suelos` | SimpleTileMap |  |  |
| `Traspasables` | SimpleTileMap | TweenBehavior |  |
| `Colisiones` | SimpleTileMap |  |  |
| `DañoJugador` | ParticleEmitter |  |  |
| `Decoraciones` | SimpleTileMap | TweenBehavior |  |
| `Altar_Perk` | Sprite |  | NivelActual, IDAltar, PerkActivo, OfertaGenerada, OfertaSlot0, OfertaSlot1, OfertaSlot2 |
| `AltarUI` | Sprite | TweenBehavior |  |
| `UI_AltarCostoReroll` | Text | TweenBehavior |  |
| `UI_AltarCard` | Sprite | TweenBehavior | SlotIndex |
| `UI_AltarDesc` | Text | TweenBehavior | SlotIndex |
| `UI_AltarCategoria` | Text | TweenBehavior | SlotIndex |
| `UI_AltarSalir` | Text | TweenBehavior |  |
| `UI_AltarReroll` | Text | TweenBehavior |  |
| `UI_AltarConfirmar` | Text | TweenBehavior |  |
| `MejoraUI` | Sprite | TweenBehavior |  |
| `UI_MejoraDescSig` | Text | TweenBehavior |  |
| `UI_MejoraCosto` | Text | TweenBehavior |  |
| `UI_MejoraBtn` | Text | TweenBehavior |  |
| `UI_MejoraSalir` | Text | TweenBehavior |  |
| `UI_AltarNombre` | Text | TweenBehavior | SlotIndex |
| `UI_MejoraCard` | Sprite | TweenBehavior | SlotIndex |
| `UI_MejoraDescActual` | Text | TweenBehavior |  |
| `UI_AltarTitulo` | Text | TweenBehavior |  |
| `UI_MejoraTitulo` | Text | TweenBehavior |  |
| `SiguienteMejora` | Text | TweenBehavior |  |
| `ActualMejora` | Text | TweenBehavior |  |

Grupos: `SlotMachineHUD` (SlotmachineHUD, SlotmachineSpinDisplay, TextSlotMachine); `Altar_UI` (UI_AltarCard, UI_AltarTitulo, UI_AltarCostoReroll, UI_AltarDesc, UI_AltarCategoria, UI_AltarSalir, UI_AltarReroll, UI_AltarConfirmar, UI_AltarNombre); `Altar_Mejora` (UI_MejoraTitulo, UI_MejoraDescSig, UI_MejoraCosto, UI_MejoraSalir, UI_MejoraBtn, UI_MejoraCard, UI_MejoraDescActual, ActualMejora, SiguienteMejora); `AllAltar` (AltarUI, UI_AltarTitulo, UI_AltarCostoReroll, UI_AltarCard, UI_AltarDesc, UI_AltarCategoria, UI_AltarSalir, UI_AltarReroll, UI_AltarConfirmar, UI_MejoraDescSig, MejoraUI, UI_MejoraTitulo, UI_MejoraCosto, UI_MejoraBtn, UI_MejoraSalir, UI_AltarNombre, UI_MejoraCard, UI_MejoraDescActual); `BotonOpciones` (PausaBotonTexto); `Altar_Todo` (UI_AltarCard, UI_AltarCostoReroll, UI_AltarDesc, UI_AltarCategoria, UI_AltarSalir, UI_AltarReroll, UI_AltarConfirmar, UI_AltarNombre, AltarUI, UI_MejoraDescSig, UI_MejoraCosto, UI_MejoraSalir, UI_MejoraBtn, UI_MejoraCard, UI_MejoraDescActual, MejoraUI, UI_AltarTitulo, UI_MejoraTitulo)

Instancias: Obstacle_Pathfading×17, EnemySpawner×16, Ambiente×16, Compra_Arma×5, Altar_Perk×5, ZonaTrigger×4, ItemRecolectable×3, Obstaculo×3, SlotmachineSpinDisplay×3, PuntoSlotmachine×2, Player×1, Arma×1, TextDebugg×1, TextDebugg3×1, Suelos×1, Traspasables×1, Colisiones×1, PlayerCentro×1, Polvo_Caminar×1, TextDebugg2×1, LuzJugador×1, Slotmachine×1, SlotmachineHUD×1, TextSlotMachine×1

## E. Extensiones

| Extensión | Versión | Comportamientos | Objetos |
|---|---|---|---|
| SmoothCamera | 0.4.4 | SmoothCamera, SmoothPlatformerCamera |  |
| Health | 0.4.0 | Health |  |
| AdvancedProjectile | 1.1.0 | AdvancedProjectile |  |
| UUID | 1.0.0 |  |  |
| PanelSpriteSlider | 2.0.1 | Slider, ButtonFSM | PanelSpriteSlider |
| Flash | 1.4.0 | Flash, FlashColor, FlashOpacity, FlashEffect |  |
| SpriteToggleSwitch | 2.0.2 | SwitchFSM, ButtonFSM | SpriteToggleSwitch |
| CameraShake | 3.2.0 |  |  |
| PanelSpriteContinuousBar | 2.0.0 | ResourceBar | PanelSpriteContinuousBar |

## F. Recursos

Declarados: 149 (image: 134, audio: 14, font: 1). Ficheros faltantes: ninguno.

Recursos declarados cuyo nombre no aparece en ningún objeto/evento (0, candidatos a limpieza, verificar en editor): 

Ficheros en disco no declarados como recurso (122): `1.png`, `10.png`, `11.png`, `12.png`, `13.png`, `14.png`, `15.png`, `16.png`, `17.png`, `18.png`, `19.png`, `2.png`, `20.png`, `21.png`, `22.png`, `23.png`, `24.png`, `25.png`, `254 sin título_20260222012349.png`, `254 sin título_20260222012356.png`, `254 sin título_20260222012425.png`, `254 sin título_20260222012429.png`, `254 sin título_20260222012435.png`, `254 sin título_20260222012454.png`, `254 sin título_20260222012458.png`, `254 sin título_20260222012505.png`, `26.png`, `260 sin título_0000-15-40_20260222011223.png`, `269 sin título_20260222012829.png`, `269 sin título_20260222012835.png`, `269 sin título_20260222012855.png`, `269 sin título_20260222012856.png`, `269 sin título_20260222012900.png`, `269 sin título_20260222012904.png`, `269 sin título_20260222012910.png`, `269 sin título_20260222012955.png`, `269 sin título_20260222012956.png`, `269 sin título_20260222012959.png`, `269 sin título_20260222013005.png`, `269 sin título_20260222013010.png`, `269 sin título_20260222013140.png`, `269 sin título_20260222013146.png`, `269 sin título_20260222013154.png`, `269 sin título_20260222013159.png`, `269 sin título_20260222013204.png`, `269 sin título_20260222013208.png`, `27.png`, `28.png`, `29.png`, `3.png`, `30.png`, `31.png`, `32.png`, `4.png`, `5.png`, `6.png`, `7.png`, `8.png`, `9.png`, `Arma2.png`, `Borde.png`, `Bullet.png`, `Bullet2.png`, `Choque de bala.png`, `Compraritems.png`, `CursorMouse.png`, `Disparo.png`, `Dron fusil.png`, `Escopeta.png`, `Gun.png`, `Hitbox latigo.png`, `Hitbox latigo2.png`, `Hitbox latigo3.png`, `Hitbox latigo4.png`, `Hitbox.png`, `Hitbox2.png`, `Hitbox3.png`, `Hitbox4.png`, `Interfaz.png`, `Invent.png`, `Muerte_Panel.png`, `PocaVida.png`, `Spawn.png`, `Tarjeta1.png`, `Tarjeta2.png`, `Tilesmaps.png`, `assets/32 - famicommunist manifesto.aac`, `assets/Among the crowd.aac`, `assets/Bullet2.png`, `assets/CarterOne-Regular.ttf`, `assets/Execute_01.aac`, `assets/Explosion1.png`, `assets/Explosion3.png`, `assets/Flat Bar Red Fill Bar.png`, `assets/Flat Bar White Border.png`, `assets/Hitbox.png`, `assets/Kenney Blocks.ttf`, `assets/Kenney Mini Square.ttf`, `assets/MetalV2_Walk_13.wav`, `assets/New image.png`, `assets/Rubik-Regular.ttf`, `assets/Run_01.wav`, `assets/SangreImpacto.png`, `assets/SangreImpacto3.png`, `assets/Smoke.png`, `assets/Smoke2.png`, `assets/Transparent Button With White Blue Border_Hovered.png`, `assets/Transparent Button With White Blue Border_Idle.png`, `assets/Transparent Button With White Blue Border_Pressed.png`, `assets/enemys.png`, `assets/enemys2.png`, `assets/enemys3.png`, `enemys.png`, `enemys2.png`, `interfazVida.png`, `key.alum.png`, `key2.png`, `losa.png`, `player.png`, `pngegg.png`, `projectil.png`, `rieta spanw.png`

## G. Variables globales (hasta 3 niveles; arrays muestran sus primeros elementos)

- `DatosGame` (structure, 373 hojas)
  - `Armas` (structure, 129 hojas)
    - `Escopeta` (structure, 20 hojas)
    - `Latigo` (structure, 9 hojas)
    - `Pistola` (structure, 20 hojas)
    - `Rifle` (structure, 20 hojas)
    - `SB24` (structure, 20 hojas)
    - `SK9` (structure, 20 hojas)
    - `SKD9` (structure, 20 hojas)
  - `Colores` (structure, 5 hojas)
    - `Critico` = 255;215;0
    - `Fuego` = 255;120;0
    - `Normal` = 255;255;255
    - `Sangrado` = 255;20;20
    - `Veneno` = 50;255;50
  - `Enemigos` (structure, 26 hojas)
    - `Skorn` (structure, 13 hojas)
    - `Vastago` (structure, 13 hojas)
  - `Interaccion` (structure, 16 hojas)
    - `Config` (structure, 1 hojas)
    - `Tipos` (structure, 15 hojas)
  - `Mapas` (structure, 105 hojas)
    - `CentroComercial` (structure, 105 hojas)
  - `Oleadas` (structure, 25 hojas)
    - `Config` (structure, 5 hojas)
    - `Estado` (structure, 20 hojas)
  - `Textos` (structure, 67 hojas)
    - `Altar` (structure, 9 hojas)
    - `Botones` (structure, 20 hojas)
    - `Comun` (structure, 1 hojas)
    - `HUD` (structure, 3 hojas)
    - `Hub` (structure, 3 hojas)
    - `Inventario` (structure, 1 hojas)
    - `Mapa` (structure, 2 hojas)
    - `Menu` (structure, 8 hojas)
    - `Muerte` (structure, 7 hojas)
    - `Opciones` (structure, 5 hojas)
    - `Perk` (structure, 2 hojas)
    - `SlotMachine` (structure, 1 hojas)
- `Partida` (structure, 189 hojas)
  - `Actual` (structure, 6 hojas)
    - `Archivo` = Partida0
    - `EscenaBase` = Santuario
    - `SlotActivo` = 0
    - `SlotExiste` (array, 3 hojas)
  - `Carga` (structure, 15 hojas)
    - `Perks` (structure, 7 hojas)
    - `Posicion` (structure, 2 hojas)
    - `Progreso` (structure, 2 hojas)
    - `Reloj` (structure, 3 hojas)
    - `Version` = 0
  - `Defecto` (structure, 0 hojas)
    - `Progreso` (structure, 0 hojas)
  - `Desbloqueos` (structure, 154 hojas)
    - `Mapas` (structure, 1 hojas)
    - `PerksData` (structure, 153 hojas)
  - `MapaId` = 
  - `Sistema` (structure, 9 hojas)
    - `Activo` = 1
    - `Aplicable` = 0
    - `CargaHecha` = 0
    - `DefectoCapturado` = 0
    - `EscrituraBloqueada` = 0
    - `JSONTexto` = 
    - `Resultado` = 
    - `VersionActual` = 1
    - `VersionLeida` = 0
  - `Transito` (structure, 4 hojas)
    - `CamposObjeto` = Stats,Knockback,Ataque,Estado,
    - `Cantidad` = 0
    - `Conservar` = 0
    - `Paquete` = 
- `Temporal` (structure, 14 hojas)
  - `Compra` (structure, 2 hojas)
    - `Ok` = 0
    - `PerkId` = 
  - `GuardarPartida` (structure, 2 hojas)
    - `TempCargaTexto` = ""
    - `TempCargaValor` = 0
  - `IDCounter` = 0
  - `IDSpawnerElegido` = ""
  - `Inventario` (structure, 3 hojas)
    - `CategoriaItemTemp` = ""
    - `NombreItemTemp` = ""
    - `UltimoItemCercano` = ""
  - `Iter` (structure, 2 hojas)
    - `Hijo` = 0
    - `Id` = 
  - `Obstaculo` (structure, 2 hojas)
    - `LlaveDisponible` = 0
    - `ObstaculoNombreLlave` = 0
  - `TempOleadaMenosUno` = 0
  - `Varios` (structure, 0 hojas)
- `ConfigGame` (structure, 23 hojas)
  - `Audio` (structure, 3 hojas)
    - `VolumenMaster` = 100
    - `VolumenMusica` = 80
    - `VolumenSFX` = 100
  - `Camara` (structure, 1 hojas)
    - `Zoom` = 2.5
  - `Debug` (structure, 1 hojas)
    - `Activo` = 1
  - `Input` (structure, 14 hojas)
    - `Abajo` = s
    - `Arma1` = Num1
    - `Arma2` = Num2
    - `Arma3` = Num3
    - `Arriba` = w
    - `Atras` = Escape
    - `Correr` = LShift
    - `Derecha` = d
    - `Disparo` = Left
    - `EtiquetaInteractuar` = F
    - `Interactuar` = f
    - `Inventario` = Tab
  - `Transicion` (structure, 3 hojas)
    - `Espera` = 1
    - `TransicionDestino` = ""
    - `Velocidad` = 2
  - `Video` (structure, 1 hojas)
    - `PantallaCompleta` = 0
- `Perfil` (structure, 15 hojas)
  - `Perks` (structure, 7 hojas)
    - `Perk_Enfriamientodemecanismos` = 0
    - `Perk_Extractordeenergia` = 0
    - `Perk_Fenix` = 0
    - `Perk_Impactoletal` = 0
    - `Perk_Piernasmecanizadas` = 0
    - `Perk_RecargaEmergente` = 0
    - `Perk_Vitalidad` = 0
  - `Posicion` (structure, 2 hojas)
    - `X` = 400
    - `Y` = 400
  - `Progreso` (structure, 2 hojas)
    - `CostoPerk` = 100
    - `Senal` = 0
  - `Reloj` (structure, 3 hojas)
    - `Hora` = 3
    - `M` = PM
    - `Minuto` = 0
  - `Version` = 0
- `Input` (structure, 17 hojas)
  - `Abajo` = 0
  - `Arma1` = 0
  - `Arma2` = 0
  - `Arma3` = 0
  - `Arriba` = 0
  - `Atras` = 0
  - `Click` = 0
  - `Correr` = 0
  - `CorrerSoltar` = 0
  - `Derecha` = 0
  - `Disparo` = 0
  - `DisparoSoltar` = 0
- `Menus` (structure, 138 hojas)
  - `Config` (structure, 7 hojas)
    - `Intro` (structure, 1 hojas)
    - `Popup` (structure, 3 hojas)
    - `PopupConfirm` (structure, 3 hojas)
  - `Data` (structure, 109 hojas)
    - `Pausa` (structure, 43 hojas)
    - `Principal` (structure, 66 hojas)
  - `Estado` (structure, 22 hojas)
    - `Click` (structure, 4 hojas)
    - `Contexto` = 
    - `Intro` (structure, 2 hojas)
    - `Layout` (structure, 4 hojas)
    - `Popup` (structure, 7 hojas)
    - `SlotABorrar` = 0
    - `Temp` (structure, 1 hojas)
    - `UI` (structure, 2 hojas)
- `Mapa` (structure, 105 hojas)
  - `Altares` (structure, 23 hojas)
    - `Activo` = 0
    - `AltarIDActual` = ""
    - `CostoReroll` = 500
    - `Mejoras` (structure, 4 hojas)
    - `NivelMostrando` = 0
    - `OfertaModo` = 
    - `PerkIDs` (array, 7 hojas)
    - `PerksMostrados` (structure, 3 hojas)
    - `PromptActivo` = 0
    - `RerollsEstaRonda` = 0
    - `SlotSeleccionado` = -1
    - `UltimoComprado` = ""
  - `Combate` (structure, 6 hojas)
    - `Melee` (structure, 3 hojas)
    - `Proyectil` (structure, 3 hojas)
  - `Compras` (structure, 1 hojas)
    - `AudioSignal` = 
  - `Config` (structure, 1 hojas)
    - `Nombre` = "Centro Comercial"
  - `Oleadas` (structure, 10 hojas)
    - `BonusPuntosEspecial` = 500
    - `BurstIntervalo` = 0.25
    - `BurstMaximoAbsoluto` = 4
    - `DecrementoPorOleada` = 0.15
    - `FrecuenciaOleadasEspeciales` = 5
    - `IntervaloSpawnBase` = 4
    - `IntervaloSpawnMinimo` = 0.08
    - `MultiplicadorEspecial` = 2
    - `OleadaInicioBurst` = 1
    - `TiempoEntreOleadas` = 10
  - `Run` (structure, 1 hojas)
    - `SenalGanada` = 0
  - `SlotMachine` (structure, 32 hojas)
    - `Armas` (array, 18 hojas)
    - `General` (structure, 10 hojas)
    - `Spin` (structure, 4 hojas)
  - `Spawn` (structure, 29 hojas)
    - `FormulaConfig` (structure, 11 hojas)
    - `TiposEnemigos` (array, 18 hojas)
  - `Temp` (structure, 2 hojas)
    - `UltimaPosX` = 0
    - `UltimaPosY` = 0
- `Interaccion` (structure, 1 hojas)
  - `Tipo` = 

### Variables de escena `Menu_Principal`

- `UI` (structure, 4 hojas)
  - `Transiciones` (structure, 4 hojas)
    - `TransicionAltura` = 0
    - `TransicionEntrada` = 0
    - `TransicionEstado` = 0
    - `TransicionLinea` = 360

### Variables de escena `Santuario`

- `Hub` (structure, 18 hojas)
  - `Base` (structure, 2 hojas)
    - `MapaConfirmado` = ""
    - `MapaSeleccionado` = 0
  - `Luz` (structure, 4 hojas)
    - `B` = 255
    - `G` = 255
    - `R` = 255
    - `VelocidadTransicion` = 0.001
  - `Mapas` (array, 8 hojas)
    - `[i]` (structure, 4 hojas)
    - `[i]` (structure, 4 hojas)
  - `Reloj` (structure, 4 hojas)
    - `Hora` = 3
    - `M` = PM
    - `Mediodia` = True
    - `Minuto` = 0
- `UI` (structure, 35 hojas)
  - `Dialogo` (structure, 4 hojas)
    - `Activo` = 0
    - `LineaActual` = 0
    - `NPCActual` = ""
    - `TotalLineas` = 0
  - `Inventario` (structure, 1 hojas)
    - `UI` (structure, 1 hojas)
  - `Items` (structure, 12 hojas)
    - `Slot1` (structure, 3 hojas)
    - `Slot2` (structure, 3 hojas)
    - `Slot3` (structure, 3 hojas)
    - `Slot4` (structure, 3 hojas)
  - `NPCs` (structure, 9 hojas)
    - `Tacos` (structure, 4 hojas)
    - `VendedorPerks` (structure, 5 hojas)
  - `TiendaPerks` (structure, 5 hojas)
    - `Activo` = 0
    - `PerksMostrados` (structure, 3 hojas)
    - `SlotSeleccionado` = -1
  - `Transiciones` (structure, 4 hojas)
    - `TransicionAltura` = 0
    - `TransicionEntrada` = 0
    - `TransicionEstado` = 0
    - `TransicionLinea` = 360
- `Mundo` (structure, 2 hojas)
  - `Muerte` (structure, 1 hojas)
    - `TiempoStats` = 10
  - `Zonas` (structure, 1 hojas)
    - `ZonaActual` = 0
- `EstadosGame` (structure, 6 hojas)
  - `Flujo` (structure, 2 hojas)
    - `Estado` = Jugando
    - `Solicitud` = 
  - `MapaAbierto` = 0
  - `Muerte` = 0
  - `Pausa` = 0
  - `UIAbierta` = 0
- `Guardado` (structure, 5 hojas)
  - `Pedir` = 0
  - `PedirHub` = 0
  - `PedirPerk` = 0
  - `PedirPosicion` = 0
  - `PedirProgreso` = 0

### Variables de escena `Mapa_CentroComercial`

- `UI` (structure, 17 hojas)
  - `Inventario` (structure, 1 hojas)
    - `UI` (structure, 1 hojas)
  - `Items` (structure, 12 hojas)
    - `Slot1` (structure, 3 hojas)
    - `Slot2` (structure, 3 hojas)
    - `Slot3` (structure, 3 hojas)
    - `Slot4` (structure, 3 hojas)
  - `Transiciones` (structure, 4 hojas)
    - `TransicionAltura` = 0
    - `TransicionEntrada` = 0
    - `TransicionEstado` = 0
    - `TransicionLinea` = 360
- `Mundo` (structure, 3 hojas)
  - `Muerte` (structure, 2 hojas)
    - `FenixGastado` = 0
    - `TiempoStats` = 10
  - `Zonas` (structure, 1 hojas)
    - `ZonaActual` = 0
- `EstadosGame` (structure, 6 hojas)
  - `Flujo` (structure, 2 hojas)
    - `Estado` = Jugando
    - `Solicitud` = 
  - `MapaAbierto` = 0
  - `Muerte` = 0
  - `Pausa` = 0
  - `UIAbierta` = 0
- `Guardado` (structure, 5 hojas)
  - `Pedir` = 0
  - `PedirHub` = 0
  - `PedirPerk` = 0
  - `PedirPosicion` = 0
  - `PedirProgreso` = 0

## H. Variables de objeto (globales con variables)

- `Player`: Estado{Actual, AnimacionActual, AnimacionDeseada}, Movimiento{Aceleracion, DirX, DirY, EstaMoviendose, Friccion, MultiplicadorVelocidad, Tasa, VelocidadActual, VelocidadBase, VelocidadX, VelocidadY}, Sprint{Activo, Agotado, MultiplicadorSprint, RegenDelay, StaminaActual, StaminaDrenaje, StaminaMaxima, StaminaRegen, UmbralRecuperacion}, Vida{Actual, ArmaduraActual, Maxima, RegeneracionPorSegundo, TVVidaEstado, TVVidaNuevo, UmbralCritico, UmbralNeutral, UmbralTriste, VidaPorcentaje}, Stats{DanoCritico, PenetracionExtra, ProbabilidadCritico, Puntos, PuntosGanados, RadioExplosion, RoboVida}, Inventario{Llaves, UIInventario}, Base{DanoCriticoBase, Regeneracion, StaminaDrenaje, StaminaMaxima, VidaMaxima}, Perks{Activos, BonusRecarga, Flags}, Armas{Recarga, Slots}
- `Bala`: PenetracionB, EnemigosAtravesados, EfectoPropio, DanoPropio, DanoAreaPropio
- `EnemySpawner`: Activo, IDSpawner, PrioridadSpawn, ZonaPertenece, ElegidoParaSpawn, ContadorSpawns
- `Vastago`: Stats{CadenciaAtaque, ColorDano, DanoActual, DuracionHitbox, MostrarDano, MostrarPuntos, Puntos, PuntosDano, RangoAtaque, RangoMinimo, RangoOptimo, TiempoPreparacion, UltimoDano, VelocidadActual, VidaActual, VidaMaxima}, Knockback{FuerzaResidual, KnockbackActivo, KnockbackDirX, KnockbackDirY}, Ataque{CooldownExplosion, CooldownSangre, TipoAtaque}, Estado{AnimAnterior, DanoPlayerEsteFrame, Encombate, EstadoAtaque, FueraDeCamara, GolpeadoLatigo, HitboxCreada, Inicializado, Muriendo, SpawnAnimacion, SpawnTiempoInicio, TiempoDeSpawn}, Modificadores{ModificadoresAplicados, VelocidadMultTipo, VidaMultTipo}, Identificacion{IDPropio, NombreEnemigo, OleadaID, TipoEnemigo}, Movimiento{PosicionAnteriorX, PosicionAnteriorY, TipoMovimiento}, Sangrado{SangradoActivo, SangradoDano, SangradoTicks}
- `HitboxEnemys`: DanoAtaque, PropietarioID, Terminado, DuracionHitbox
- `ZonaTrigger`: IDZona, Desbloqueada, Activada
- `ItemRecolectable`: Identificacion{NombreVisual}, Recoleccion{MostrarPrompt, RangoRecoleccion, Recogido}, InventarioDestino{CategoriaInventario, NombreVariableGlobal}, Debug{Inicializado}, UniqueID
- `UI_Inventario_Item`: SlotID, Recogido, IniciarFade
- `UI_Inventario_Item_Cantidad`: SlotID, Categoria
- `Skorn`: Stats{CadenciaAtaque, ColorDano, DanoActual, DuracionHitbox, MostrarDano, MostrarPuntos, Puntos, PuntosDano, RangoAtaque, RangoMinimo, RangoOptimo, TiempoPreparacion, UltimoDano, VelocidadActual, VidaActual, VidaMaxima}, Knockback{FuerzaResidual, KnockbackActivo, KnockbackDirX, KnockbackDirY}, Ataque{CooldownExplosion, CooldownSangre, TipoAtaque}, Estado{AnimAnterior, DanoPlayerEsteFrame, Encombate, EstadoAtaque, FueraDeCamara, GolpeadoLatigo, HitboxCreada, Inicializado, Muriendo, SpawnAnimacion, SpawnTiempoInicio, TiempoDeSpawn}, Modificadores{ModificadoresAplicados, VelocidadMultTipo, VidaMultTipo}, Identificacion{IDPropio, NombreEnemigo, OleadaID, TipoEnemigo}, Movimiento{PosicionAnteriorX, PosicionAnteriorY, TipoMovimiento}, Sangrado{SangradoActivo, SangradoDano, SangradoTicks}
- `Obstaculo`: IDZona, TipoObstaculo, Desbloqueado, Costo, RequiereLlave, NombreLlave, TipoAnimacion, VisualNombreLlave
- `Compra_Arma`: CompraArmaData{NombreArma, NombreVisual, PrecioCompra, PrecioMunicion, TipoAnimacion}
- `PopupBotonTexto`: Indice
- `PausaBotonTexto`: Indice
- `ZonaExplosion`: DanoZona, DuracionActiva, TipoEfecto
- `PuntoSlotmachine`: IDPunto
- `Slotmachine`: PuntoActual
- `SlotmachineSpinDisplay`: Columna
- `UI_PerkIcono`: SlotIndex
