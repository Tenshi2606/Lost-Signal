# 01 — Arquitectura actual (encontrada)

> **HISTÓRICO (13-dic-2026).** Describe `Lost_Signal.json` (shooter de oleadas, congelado y borrado del disco; `git show 8dd703d:Lost_Signal.json`). El estado vigente del proyecto está en `11_AUDITORIA_FASE0.md` y `10_BASE_EXTRACCION.md`.

Auditoría estática de `Lost_Signal.json` (SHA-256 `1532fc2a…70a1`, 05-dic-2026). Solo se describe lo que existe en el JSON.
Leyenda: **[H]** hecho comprobado en el JSON · **[Hip]** hipótesis · **[NV]** no verificable estáticamente (requiere ejecutar).

## 1. Proyecto

- GDevelop 5.6.288 **[H]**. 1280×720, landscape, `scaleOuter`, MSAA, pixel rounding, 60 FPS máx / 20 mín **[H]**.
- Escena inicial `Menu_Principal` **[H]**.
- Sin control de versiones (no hay `.git`) **[H]**. Existe `Lost_Signal.json.autosave` del 01-dic (más antiguo que el JSON) **[H]**.
- No había documentación previa en la carpeta **[H]**. Los comentarios del JSON citan `claude/perks_manifiesto.md`, que **no existe** en la carpeta **[H]** (referencia huérfana de una sesión anterior).

## 2. Escenas y composición

| Escena | Objetos propios | Instancias | Eventos propios | Capas | Externos incluidos (orden) |
|---|---|---|---|---|---|
| `Menu_Principal` | 8 | 1 | 9 | base, Layer | Sis_Input → Sis_Config_AudioVideo → Sis_Menu_Principal (→ Sis_Menu_Comun) → Sis_Escena_Transicion |
| `Santuario` | 34 | 16 | 64 | base, Lighting, Interfaz, Pausa, Controles | Sis_Input → Sis_Jugador → Sis_EstadosGame (→ Sis_Menu_Comun) → Sis_Escena_Transicion → Sis_UI_HUD (→ Sis_Config_AudioVideo) → Sis_Hub (→ Perks_Hub_Tienda) → Sis_Mundo_Comun → Sis_Guardado_Carga → (selector de mapas en escena) → Sis_Guardado |
| `Mapa_CentroComercial` | 30 | 88 | 40 | igual que Hub | Sis_Input → (carga plantilla de mapa JS, resets) → Sis_Jugador → Sis_EstadosGame → Sis_Escena_Transicion → Sis_UI_HUD → Sis_Mapa (→ Perks_Mapa_Efectos, Perks_Mapa_Altares) → Sis_Mundo_Comun → debug → Sis_Guardado |

- 71 objetos **globales** (jugador, arma, bala, enemigos, UI comunes) + objetos de escena **[H]**.
- Grupos globales: `Enemys` (Vastago, Skorn), `Jugador`, `HUD`, `Solidos`, `UI_Muerte`, `UI_Inventario_*`, `SonidoButtons`, `VideoButtons` **[H]**. `Solidos` incluye `Colisiones` y `TV_MapaSelector`, que son objetos de escena (válido en GDevelop, pero el grupo global depende de objetos locales) **[H]**.
- Instancias del mapa: 16 `EnemySpawner`, 17 `Obstacle_Pathfading`, 16 luces `Ambiente`, 5 `Compra_Arma`, 5 `Altar_Perk`, 4 `ZonaTrigger`, 3 `ItemRecolectable`, 3 `Obstaculo`, 2 `PuntoSlotmachine` **[H]**.
- 17 diseños externos `UI_*` que se instancian con `CreateObjectsFromExternalLayout` (17 llamadas) **[H]**.
- Ningún externo queda sin incluir y no hay `Link` roto **[H]**. Todos los objetos usados por cada externo existen en las escenas que lo incluyen **[H]** (comprobación por nombre exacto en parámetros).

## 3. Variables globales (raíces)

| Raíz | Uso real encontrado | Naturaleza |
|---|---|---|
| `DatosGame` | Definiciones de armas, enemigos, colores, interacción, textos (i18n), plantillas de mapa (`Mapas.CentroComercial`) **y** estado de oleadas (`Oleadas.Estado`) **y** munición/stats en vivo de armas (`Armas.*.Cargador/Reserva/Dano…`) | **Mixta** (definición + runtime) |
| `Mapa` | Copia en vivo de `DatosGame.Mapas.<MapaId>` al iniciar cada mapa (JS `fromJSObject`) | Estado de run |
| `Partida` | Slot activo, sistema de guardado (versión, flags), buffer de carga, desbloqueos y definiciones de perks (`Desbloqueos.PerksData`), paquete de tránsito | Mixta |
| `Perfil` | Esquema persistente v1: `Perks`, `Posicion`, `Progreso{CostoPerk,Senal}`, `Reloj`, `Version` | Persistente |
| `ConfigGame` | Audio, cámara, debug, mapeo de teclas, transición, vídeo | Config + estado de transición |
| `Input` | Acciones lógicas por fotograma (`Input.Disparo`, `Input.Interactuar`…) | Estado por frame |
| `Menus` | Datos de menús generados (`Data`) y estado (`Estado`, popup) | Config + UI |
| `Temporal` | Iteradores, temporales de inventario, compra, contador de ids | Temporal |
| `Interaccion` | `Tipo` (string) | Temporal |

Variables de escena: `UI` (transiciones, diálogos, inventario), `Mundo`, `EstadosGame` (Flujo/Pausa/Muerte/UIAbierta), `Guardado` (banderas de solicitud), `Hub` (mapas, reloj, luz) **[H]**.

Variables de objeto clave **[H]**:
- `Player`: `Estado`, `Movimiento`, `Sprint`, `Vida`, `Stats` (incluye `Puntos`), `Inventario` (Llaves), `Base` (stats base), `Perks` (Activos/Flags/BonusRecarga), `Armas` (Slots, Recarga).
- `Vastago`/`Skorn`: `Stats`, `Knockback`, `Ataque`, `Estado`, `Modificadores`, `Identificacion` (`IDPropio`, `OleadaID`), `Movimiento`, `Sangrado`.
- `Bala`: `DanoPropio`, `DanoAreaPropio`, `EfectoPropio`, `PenetracionB`, `EnemigosAtravesados`.
- `ItemRecolectable`: `UniqueID` (UUID v4), `InventarioDestino`, `Recoleccion`.
- `Obstaculo`: `IDZona`, `Costo`, `RequiereLlave`, `NombreLlave`…; `Compra_Arma.CompraArmaData`.

## 4. Sistemas encontrados

### Infraestructura
- **Sis_Input** [H implementado]: única capa de entrada; lee `ConfigGame.Input.*` y escribe `Input.*` cada fotograma, antes que el resto. Teclado y ratón; táctil solo para `Click`.
- **Sis_Escena_Transicion** [H implementado]: cortina CRT en 3 fases (entrada y salida) con `Transition_Cortina`; cambia escena con `Scene(ConfigGame.Transicion.TransicionDestino)`. Incluye JS `[TRANSITO-GUARDAR]` que serializa enemigos vivos si `Partida.Transito.Conservar = 1`; **ningún evento pone `Conservar` a 1** → función implementada pero inactiva **[H]**.
- **Sis_EstadosGame** [H implementado]: máquina de estados de flujo (`Jugando/Pausa/Muerte`) por solicitudes (`EstadosGame.Flujo.Solicitud`) + menú de pausa generado por datos (`Menus.Data.Pausa`).
- **Sis_Menu_Comun / Sis_Menu_Principal** [H implementado]: menús generados desde `Menus.Data.*`, popup Sí/No único, intro, 3 ranuras (`Partida0..2`), borrar partida.
- **Sis_Config_AudioVideo** [H implementado]: sliders/toggle, persistencia en almacenamiento `ConfigGlobal`.
- **Sis_Guardado_Carga + Sis_Guardado** [H implementado, comportamiento NV]: el perfil se serializa entero (`ToJSON(Perfil)`) en la clave `Perfil` del grupo de almacenamiento del slot. Carga solo en `Santuario` con clasificación Nuevo/Dañado/Downgrade/Cargado/Migrado, migración del formato antiguo por claves y copia de seguridad `Perfil_Backup_*`. Guardado por banderas (`Guardado.PedirX = 1`).
- **Motor de interacción (prompts)** en `Sis_UI_HUD` [H implementado]: JS que guarda en `runtimeScene.lsInteraccion` un árbitro; los "proveedores" (obstáculos, items, compra de armas, tragaperras, altares) proponen `(tipo, distancia, texto)` y gana mayor prioridad/menor distancia. Config en `DatosGame.Interaccion.Tipos`.

### Jugador
- **Sis_Jugador** [H implementado]: movimiento con aceleración/fricción, sprint con estamina, animaciones, polvo, flip, cámara (SmoothCamera), indicador "TV vida", luz del jugador. Vida con la extensión `Health`.
- **Muerte** (en `Sis_Mapa`) [H implementado]: perk Fénix revive una vez; al morir: stats, **suma Señal permanente** (`Mapa.Run.SenalGanada` + oleada×10) y vuelve a `Partida.Actual.EscenaBase`.

### Armas y combate
- **Armas data-driven** [H implementado]: definiciones en `DatosGame.Armas.<Id>` (Cadencia, Cargador, Daño, Penetración, Proyectiles, Spread, TipoDisparo Auto/Semiautomatico/Melee, TipoEfecto, TipoProyectil). Disparo, recarga y creación de balas leen la definición del arma actual por nombre. Bala con `AdvancedProjectile`.
- **Slots de arma** [H implementado]: 3 slots en `Player.Armas.Slots`; slot 3 fijado a `Latigo` (melee) en eventos; arma inicial `Pistola` en `SceneJustBegins`.
- **Munición** [H]: `Cargador`/`Reserva` viven en `DatosGame.Armas.<Id>` (por tipo de arma, global), reseteados al entrar al mapa.
- **Efectos** [H parcial]: Explosión y Sangrado implementados; `Veneno` y `Electrico` son grupos con un evento vacío → **no implementados**.
- **Daño a enemigos** [H implementado]: `ForEach Enemys` + `CollisionNP` con `Bala`; críticos, penetración, sangrado, números de daño, puntos por daño. Látigo con hitbox, knockback y hit-stop (`ChangeTimeScale 0.1` + `Wait 0.02`).
- **Compra de armas en pared** (`Compra_Arma`) y **tragaperras** (`Slotmachine`, pesos por arma, reubicación tras N usos) [H implementados, JS].

### Enemigos y oleadas
- **Spawn** [H implementado, JS]: "Script Spawn Distancia" elige `EnemySpawner` activo por prioridad y distancia; "SpawnCentralizado" elige tipo por peso (`Mapa.Spawn.TiposEnemigos`), crea el objeto por nombre e inicializa variables desde `DatosGame.Enemigos.<Obj>.Basico` con multiplicadores de oleada.
- **Oleadas** [H implementado, JS 12 K]: total por oleada por fórmula cuadrática, intervalos, ráfagas, especiales cada 5, despawn fuera de cámara, detección de atascos.
- **IA** [H implementado]: máquina de estados centralizada (IDLE/WALK/ATTACK/DEATH), pathfinding por `TipoMovimiento` (`melee` con rodeo; `rango` con distancia óptima — **no hay ningún enemigo de rango definido**, rama inactiva), ataque melee con hitbox temporal.

### Mundo
- **Obstáculos/zonas** [H implementado]: puertas que se abren con puntos o llave, activan `ZonaTrigger`/spawners de su zona.
- **Items recolectables** [H implementado con defecto]: suman a `Player.Inventario[Categoria][Nombre]`. Defecto: "Verificar si ya fue recogido" comprueba siempre `Inventario.Llaves.LlaveOro` para **todos** los items **[H]**.
- **Transparencias** de paredes/decoración por Z [H].

### Hub / meta
- **Sis_Hub** [H]: NPC con diálogos (`UI.NPCs`), ciclo día/noche con reloj guardado, tienda de perks (`Perks_Hub_Tienda`, cuesta Señal).
- **Selector de mapas** (eventos de escena de `Santuario`) [H]: `Hub.Mapas[]` (Centro Comercial desbloqueado; "Error 404" bloqueado y sin escena).
- **Perks** [H implementado, JS 10 K "Script Cerebro"]: 7 perks con 3 niveles, desbloqueo en Hub con Señal, compra/mejora en altares del mapa con puntos, efectos aplicados a stats del jugador y de las armas.

### Depuración
- `ConfigGame.Debug.Activo = 1` por defecto **[H]**: teclas `g` (+20 oleadas, +50 000 puntos), `t` (desbloquear perks), y +400 Señal en Hub; textos debug. Peligroso si se publica así.

## 5. Extensiones instaladas

`SmoothCamera`, `Health`, `AdvancedProjectile`, `UUID`, `PanelSpriteSlider`, `Flash`, `SpriteToggleSwitch`, `CameraShake`, `PanelSpriteContinuousBar` **[H]**. Todas son extensiones de la comunidad/oficiales instaladas en el proyecto; no hay extensiones propias.
Comportamientos nativos usados: Pathfinding, PathfindingObstacle, Tween, Anchor, LightObstacle; objetos: Sprite, Text, BBText, SimpleTileMap, ParticleEmitter, LightObject, PrimitiveDrawing.

## 6. JavaScript embebido (20 bloques)

| Externo | Función | Tamaño aprox. |
|---|---|---|
| Mapa_CentroComercial | Copiar plantilla de mapa; restaurar tránsito | 0,5 K; 1,1 K |
| Sis_Escena_Transicion | Serializar enemigos en tránsito | 1,4 K |
| Sis_UI_HUD | Motor de prompts; contadores de slots UI | 1,9 K; 3,4 K |
| Sis_Mundo_Comun | Proveedores de prompt (obstáculos, items) | 4,4 K; 1,8 K; 2,5 K |
| Sis_Hub | Diálogos | 1,8 K |
| Sis_Mapa | Compra de armas (2), selección de spawner, spawn centralizado, oleadas, tragaperras (4) | ≈ 40 K |
| Perks_Mapa_Efectos | Aplicar perks | 10 K |
| Perks_Mapa_Altares | Ofertas/compra de altar | 8,5 K |

Usan APIs `gdjs` de lectura/escritura de variables (`getVariables().get()`, `getChild`, `fromJSObject`, `toJSObject`), `runtimeScene.createObject`, `getObjects`, `getBehavior("Pathfinding").setMaxSpeed`. Guardan estado en propiedades ad-hoc de `runtimeScene` (`lsInteraccion`) **[H]**.

## 7. Guardado (detalle)

- Almacenamiento GDevelop por grupos (acciones internas `EcrireFichierTxt/Exp`, `ReadStringFromStorage`, `GroupExists`, `DeleteFichier`) **[H]**. No se usa la extensión Save State **[H]**.
- Grupo `ConfigGlobal`: audio/vídeo. Grupo `Partida<N>`: `Perfil` (JSON), `Meta/Existe`, `Meta/Nombre`, backups.
- Qué se guarda: perks desbloqueados, posición en el Hub, Señal, coste de perk, reloj. **No** se guarda nada de la run del mapa (no hay inventario persistente de objetos) **[H]**.
- Si se entra al juego sin pasar por `Santuario`, `CargaHecha` queda en 0 y se descartan los guardados **[H]** (en el flujo normal siempre se pasa por el Hub **[Hip]**).
