# 04 — Diagnóstico de migración

> **HISTÓRICO (13-dic-2026).** Describe `Lost_Signal.json` (shooter de oleadas, congelado y borrado del disco; `git show 8dd703d:Lost_Signal.json`). El estado vigente del proyecto está en `11_AUDITORIA_FASE0.md` y `10_BASE_EXTRACCION.md`.

Clasificación de cada sistema actual frente a la dirección de extracción PvE.
KEEP conservar · ADAPT adaptar (misma estructura, cambia comportamiento/datos) · REFACTOR reorganizar (mismo propósito, otra estructura) · REPLACE sustituir · REMOVE eliminar · INVESTIGATE investigar.

Ninguna eliminación se ejecuta en esta fase. REMOVE significa "se desactivará y retirará en la tarea correspondiente del roadmap, tras mapear referencias".

## 1. Infraestructura

| Sistema | Decisión | Justificación |
|---|---|---|
| `Sis_Input` | **KEEP** | Capa única de entrada, contrato limpio (`Input.*`). Base perfecta para mando y para separar "intención" del jugador (útil para multijugador: la entrada local se convierte en comandos). Añadir acciones nuevas (abrir inventario de expedición, extraer) aquí. |
| `Sis_Escena_Transicion` (efecto) | **KEEP** | Funciona y es independiente del género. |
| Tránsito de enemigos entre escenas | **INVESTIGATE → probable REMOVE** | Implementado pero nunca activado. En extracción no hay viaje entre escenas a mitad de expedición (salvo que el diseño quiera mapas multi-escena). Decidir con ADR-009 antes de tocarlo. |
| `Sis_EstadosGame` | **ADAPT** | La máquina por solicitudes es correcta. Añadir estados `Extrayendo` y `Extraido`, y separar "muerte" de "fin de expedición". |
| `Sis_Menu_Principal`, `Sis_Menu_Comun`, popup | **KEEP** | Infraestructura de menús por datos reutilizable. Solo cambian textos/ranuras. |
| `Sis_Config_AudioVideo` | **KEEP + REFACTOR menor** | Funciona. Desacoplarlo de `Sis_UI_HUD` (hoy se incluye a través del HUD) para que cada escena lo incluya explícitamente. |
| `Sis_Guardado_Carga` / `Sis_Guardado` | **ADAPT** | Muy buena base: JSON versionado, migración, backups, bloqueo de downgrade. Hay que ampliar el esquema (`Perfil` v2: alijo, equipo, moneda meta, estadísticas) y añadir el punto de guardado transaccional al terminar expedición. |
| Motor de interacción (prompts) | **KEEP** | Árbitro por prioridad/distancia ya data-driven (`DatosGame.Interaccion.Tipos`). Nuevos proveedores: contenedores de loot, puntos de extracción, alijo, vendedor. |
| Textos centralizados `DatosGame.Textos` | **KEEP** | Buena práctica; seguir añadiendo textos aquí. |
| Depuración (teclas g/t, +400 Señal) | **ADAPT** | Mantener pero con `ConfigGame.Debug.Activo = 0` por defecto en builds públicas y agrupar los trucos en un único externo `Sis_Debug`. |

## 2. Jugador

| Sistema | Decisión | Justificación |
|---|---|---|
| Movimiento, sprint/estamina, animación, cámara, luz (`Sis_Jugador`) | **KEEP** | Independientes del género. |
| Vida (extensión `Health`) | **KEEP** | Funciona; la armadura (`Vida.ArmaduraActual`, hoy alimentada por perks en `Perks_Mapa_Efectos` y usada en `Sis_Mapa`) puede pasar a alimentarse del equipo. |
| Variables del jugador (`Player.Base/Stats/Perks/Armas`) | **REFACTOR** | Mezclan stats base, modificadores, estado y moneda (`Stats.Puntos`). Separar: stats derivados = base + equipo + mejoras permanentes; estado (vida actual, estamina) aparte. |
| Muerte + recompensa de Señal | **REPLACE** | Hoy morir **da** moneda permanente. En extracción morir **quita** el botín. Sustituir por el cierre de expedición (`ResultadoExpedicion`). La animación/pantalla de muerte y transición se reutilizan. |
| Perk Fénix (revivir) | **INVESTIGATE** | Puede sobrevivir como objeto consumible raro; decisión de diseño. |

## 3. Armas y combate

| Sistema | Decisión | Justificación |
|---|---|---|
| Definiciones `DatosGame.Armas` | **REFACTOR** | La idea data-driven es correcta, pero mezcla definición (`*Base`, `CapacidadCargador`) con estado (`Cargador`, `Reserva`, `Dano` modificado). Pasar a definiciones inmutables + instancias de objeto con su munición. |
| Disparo Auto/Semi/Melee, multiproyectil, spread, críticos, penetración | **KEEP (lógica) / ADAPT (fuente de datos)** | Lógica válida. Cambiar `DatosGame.Armas[NombreActual]` por "arma equipada" (definición + instancia). |
| Recarga | **ADAPT** | Munición de reserva pasa a ser objeto de inventario (o contador por calibre; ADR-005). |
| Slots de arma | **ADAPT** | 3 slots se mantienen como "equipo"; quitar el slot 3 fijo al Látigo y tomarlo del equipo. |
| Daño a enemigos (bala/látigo/knockback/hit-stop) | **REFACTOR** | Funciona, pero el cálculo de daño está duplicado entre bala y látigo y otorga puntos. Unificar en una ruta de daño ("aplicar daño" con origen, cantidad, tipo) que sirva para multijugador (atribución por `uid` del atacante). |
| Efectos Explosión, Sangrado | **KEEP** | |
| Efectos Veneno, Eléctrico | **REMOVE (eventos vacíos)** | No implementados; recrear cuando se diseñen. |
| Compra de armas en pared (`Compra_Arma`) | **REMOVE** | Depende de puntos de la run; en extracción las armas vienen del alijo o del loot. Las instancias se pueden reconvertir en contenedores de loot. |
| Tragaperras de armas (`Slotmachine`) | **REMOVE** | Mecánica propia del modo oleadas. Su tabla de pesos es un precedente útil para tablas de loot. |
| Bala con `AdvancedProjectile` | **KEEP** | Considerar reutilización/pool si el profiler muestra coste de creación **[Hip]**. |

## 4. Enemigos

| Sistema | Decisión | Justificación |
|---|---|---|
| Definiciones `DatosGame.Enemigos` | **KEEP + ADAPT** | Añadir tabla de loot y recompensa por enemigo; quitar `Puntos`/`PuntosDano`. |
| Selección de spawner + SpawnCentralizado (JS) | **ADAPT** | Reutilizable como "spawn de encuentro": elegir spawner por zona y crear tipo por peso. Desligarlo de la oleada. |
| Oleadas (`Sis_Combate_Oleadas`, JS 12 K) | **REPLACE** | El ritmo de una extracción se basa en población por zonas, patrullas y escalado por tiempo/alarma, no en oleadas infinitas. Se sustituye por un **Director de expedición** sencillo (población máxima por zona, reaparición controlada, escalado por tiempo). |
| Oleadas especiales/hordas | **INVESTIGATE** | Puede reconvertirse en "evento de alarma" al activar la extracción. |
| Despawn fuera de cámara / atascos | **ADAPT** | El despawn agresivo no encaja con enemigos persistentes en zonas; mantener detección de atascos. |
| Máquina de estados IA, pathfinding melee | **KEEP** | Núcleo funcional. |
| Movimiento de rango | **ADAPT** | Completar con ataque a distancia cuando haya enemigo de rango. |
| Ataque melee con hitbox | **KEEP** | |
| `Identificacion.IDPropio` | **ADAPT** | Ya existe un id por enemigo: convertirlo en id estable de entidad (base multijugador). |

## 5. Mundo

| Sistema | Decisión | Justificación |
|---|---|---|
| Obstáculos, llaves, zonas | **ADAPT** | Las puertas con llave encajan con extracción (llaves = loot). Quitar el coste en puntos. |
| Items recolectables + inventario de llaves | **REPLACE** | Sustituir por el sistema de inventario de expedición y loot con instancias. Arreglar el defecto `LlaveOro` no aplica: se reemplaza. |
| Transparencias de paredes | **KEEP** | |
| Plantilla de mapa (`DatosGame.Mapas` → `Mapa`) | **KEEP + ADAPT** | Patrón correcto (una plantilla por mapa, copia limpia al entrar). Sustituir contenido de oleadas/tragaperras por: zonas, población, tablas de loot, puntos de extracción. |

## 6. Hub / meta / perks

| Sistema | Decisión | Justificación |
|---|---|---|
| Escena `Santuario` | **ADAPT → Santuario** | Ya es la base con NPCs, selector de mapas y guardado. Añadir alijo, equipar, vendedor. |
| Selector de mapas | **ADAPT** | Añadir validación de equipo antes de entrar ("preparación"). |
| NPC y diálogos | **KEEP** | |
| Ciclo día/noche y reloj | **INVESTIGATE** | Funciona; decidir si tiene función de diseño en extracción (p. ej. variación de mapas). Coste: luces. |
| Señal (moneda permanente) | **ADAPT** | Puede seguir siendo la moneda meta, pero se obtiene **al extraer** (vendiendo loot o como recompensa), no al morir. ADR-004. |
| Tienda de perks del Hub | **ADAPT** | Pasa a ser mejoras permanentes del Santuario/personaje. |
| Altares de perks en mapa (puntos) | **REMOVE** | Dependen de la economía de puntos. Los perks pasan a ser mejoras permanentes o equipo. |
| Script de efectos de perks (JS 10 K) | **REFACTOR** | Reescribe stats de jugador y **definiciones de armas**. Reestructurar como cálculo de stats derivados (base + equipo + mejoras) sin mutar definiciones. |
| `Partida.Desbloqueos.PerksData` | **REFACTOR** | Separar definición de perk (a `DatosGame.Perks`) del estado desbloqueado (en `Perfil`). |

## 7. HUD

| Elemento | Decisión |
|---|---|
| Vida, estamina, arma/munición, recarga, números de daño | KEEP |
| Puntos, rondas, parpadeo de ronda, iconos de perks de altar | REMOVE |
| Objetos de misión (llaves) | REPLACE por resumen de inventario de expedición |
| Contadores de slots UI (JS 3,4 K) | ADAPT |

## 8. Recursos y archivos

| Elemento | Decisión |
|---|---|
| ~120 PNG sueltos sin declarar (`1.png`…`95.png`, `2xx sin título_*.png`, `ChatGPT Image…png` 2,4 MB, `pngegg.png`) | **INVESTIGATE**: no los usa el proyecto; probablemente fuentes de arte. Mover a `_ArteFuente/` (no borrar) previa aprobación. |
| 27 recursos declarados no referenciados | INVESTIGATE (pueden usarse en tilemaps o animaciones por nombre). |
| `Lost_Signal.json.autosave` | KEEP (gestionado por el editor). |
| Comentarios `[PERKS-HOOK]` que apuntan a `claude/perks_manifiesto.md` inexistente | ADAPT: redirigir a `Docs/` cuando se toque Perks. |

## Resumen

- **Reutilizable sin cambios (KEEP):** entrada, transición, menús/popup, audio/vídeo, motor de interacción, movimiento del jugador, IA melee y máquina de estados, efectos implementados, textos.
- **Reutilizable con adaptación:** guardado versionado, estados de flujo, armas (lógica), spawn, obstáculos/llaves, plantilla de mapa, Hub, Señal, tienda de mejoras.
- **Debe desaparecer o sustituirse:** oleadas, economía de puntos, compra en pared, tragaperras, altares, recompensa al morir, items/llaves actuales, HUD de rondas/puntos, efectos vacíos.
