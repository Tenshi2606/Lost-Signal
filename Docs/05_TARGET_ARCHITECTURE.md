# 05 — Arquitectura objetivo

> **Parcialmente vigente (13-dic-2026).** Los principios siguen; los detalles de Señal, perks, oleadas y director ya no existen en `Lost_Signal_Extraction.json`. Arquitectura objetivo concreta: `historico/11_AUDITORIA_FASE0.md` §8.

Diseño propuesto para Lost Signal como extracción PvE. Se construye **sobre** la infraestructura existente (eventos externos `Sis_*`, variables estructuradas, plantilla de mapa, motor de prompts, guardado versionado). Las piezas marcadas *(ADR-xxx)* requieren aprobación.

## 1. Principios aplicados

1. **Cuatro capas de estado** (ADR-002):
   | Capa | Raíz | Ciclo de vida | Se guarda |
   |---|---|---|---|
   | Definiciones | `DatosGame` (global) | Inmutable en juego | No (viene con el proyecto) |
   | Perfil | `Perfil` (global) | Persistente entre sesiones | Sí, como JSON versionado |
   | Expedición | `Expedicion` (global, nuevo) | Desde "entrar a mapa" hasta "resultado liquidado" | No (salvo marca de expedición en curso, ADR-007) |
   | Presentación | variables de escena `UI.*`, `Temporal.*` | Por escena / por frame | No |
2. **Una sola escritura del perfil por transacción**: el paso Expedición → Perfil ocurre en un único punto (`Sis_Expedicion` al liquidar el resultado).
3. **Contenido por datos**: definiciones en `DatosGame.<Categoria>.<Id>`; la lógica lee por id. Añadir un arma/enemigo/objeto = añadir datos (+ objeto/animación si tiene visual).
4. **Ids estables**: cada objeto de inventario tiene `uid` (UUID v4, extensión `UUID` ya instalada); cada entidad del mundo relevante (enemigo, contenedor, punto de extracción) tiene `EntityId`.
5. **Sin dependencias del "jugador local" en la lógica de reglas**: los sistemas de reglas reciben el actor (objeto `Player` seleccionado) en vez de suponer `getObjects('Player')[0]`. En single player hay una instancia, pero los contratos ya lo admiten.
6. **Nativo primero**: eventos GDevelop; JS existente se conserva; JS nuevo solo para serialización/transacciones o recorridos de datos que en eventos serían muy repetitivos (ADR-008).

## 2. Módulos (eventos externos)

| Módulo | Tipo | Responsabilidad | Origen |
|---|---|---|---|
| `Sis_Input` | existente | Entrada → `Input.*` | KEEP |
| `Sis_Escena_Transicion` | existente | Cambio de escena | KEEP |
| `Sis_EstadosGame` | existente | Flujo: Jugando / Pausa / Extrayendo / Muerte / Resultado | ADAPT |
| `Sis_Menu_*`, `Sis_Config_AudioVideo` | existentes | Menús y opciones | KEEP |
| `Sis_Guardado_Carga`, `Sis_Guardado` | existentes | Persistencia del `Perfil` v2 | ADAPT |
| `Sis_Interaccion` | extraído de `Sis_UI_HUD` | Motor de prompts | REFACTOR (mover, no reescribir) |
| `Sis_Jugador` | existente | Movimiento, sprint, animación, cámara | KEEP |
| `Sis_Stats` | nuevo | Calcula stats derivados del actor = base + equipo + mejoras permanentes; solo cuando algo cambia | Sustituye la parte de stats del script de perks |
| `Sis_Inventario` | nuevo | Contenedores (inventario de expedición, equipo, alijo), mover/apilar/soltar objetos | Nuevo |
| `Sis_Loot` | nuevo | Tablas de loot → genera instancias de objeto; contenedores y drops de enemigos | Nuevo (reusa patrón de pesos de la tragaperras/spawn) |
| `Sis_Armas` | de `Sis_Mapa/Armas` | Disparo/recarga/slots leyendo arma equipada (definición + instancia) | ADAPT |
| `Sis_Combate` | de `Sis_Mapa/Combate` | Ruta única de daño, efectos, muerte de enemigos | REFACTOR |
| `Sis_Enemigos` | de `Sis_Combate_Enemigos` | IA, pathfinding, ataque | KEEP/ADAPT |
| `Sis_Director` | nuevo (sustituye oleadas) | Población por zona, reaparición, escalado por tiempo/alarma; usa el spawn existente | REPLACE |
| `Sis_Extraccion` | nuevo | Puntos de extracción: activar, cuenta atrás, condición, éxito | Nuevo |
| `Sis_Expedicion` | nuevo | Inicio (copia equipo del perfil → expedición), fin (construye `ResultadoExpedicion`), liquidación al perfil | Nuevo |
| `Sis_Mundo_Comun` | existente | Obstáculos/llaves/zonas, transparencias | ADAPT |
| `Sis_Santuario` | de `Sis_Hub` | Alijo, equipar, vendedor, mejoras, selector de mapa | ADAPT |
| `Sis_UI_*` | existentes/nuevos | Solo presentación: leen estado, escriben solicitudes | ADAPT |
| `Sis_Debug` | nuevo | Agrupa trucos; desactivado por defecto | REFACTOR |

Reglas de dependencia: UI → (lee) estado y (escribe) solicitudes; Reglas → Datos; ningún sistema de reglas lee objetos de UI. `Sis_Expedicion` es el único que escribe en `Perfil` durante el juego (además de las acciones del Santuario).

## 3. Escenas

| Escena | Rol | Externos |
|---|---|---|
| `Menu_Principal` | Ranuras, opciones | sin cambios |
| `Santuario` (Santuario) | Gestión y preparación | Input, Jugador, EstadosGame, Transicion, Interaccion, Santuario, Inventario, Stats, Guardado_Carga, Guardado, UI |
| `Mapa_<Nombre>` | Expedición | Input, Jugador, EstadosGame, Transicion, Interaccion, Expedicion, Inventario, Stats, Armas, Combate, Enemigos, Director, Loot, Extraccion, Mundo_Comun, Guardado, UI |

Cada mapa: escena propia + plantilla `DatosGame.Mapas.<MapaId>` (patrón `[MAPA-CARGA]` existente). Un mapa nuevo = duplicar escena, cambiar `MapaId`, crear plantilla.

## 4. Modelo de datos (resumen; detalle en `historico/06_DATA_CONTRACTS.md`)

```
DatosGame
 ├ Items.<ItemId>        {Nombre, Tipo(arma|municion|consumible|llave|material|valor), Rareza, Apilable, MaxPila, Valor, Peso?, Icono, ArmaId?}
 ├ Armas.<ArmaId>        {solo definición: Cadencia, CapacidadCargador, Dano, ... sin Cargador/Reserva}
 ├ Enemigos.<Obj>.Basico {..., TablaLoot}
 ├ TablasLoot.<TablaId>  {Tiradas, Entradas[] {ItemId, Peso, Min, Max}}
 ├ Mejoras.<MejoraId>    {definición de perks/mejoras permanentes y sus niveles}
 ├ Mapas.<MapaId>        {Zonas, Poblacion, Contenedores, Extracciones, TablasPorZona}
 └ Textos, Colores, Interaccion (existentes)

Perfil (v2)
 ├ Version
 ├ Progreso {Senal, ...}
 ├ Mejoras.<MejoraId> = nivel
 ├ Alijo[]   {uid, ItemId, Cantidad, Estado{Cargador?}}
 ├ Equipo    {Arma1, Arma2, Cuerpo?, ...} → uid
 ├ Posicion, Reloj (Hub)
 └ Estadisticas {Expediciones, Extracciones, Muertes}

Expedicion
 ├ Id, MapaId, Estado(Preparando|EnCurso|Extrayendo|Terminada), TiempoInicio
 ├ Inventario[] {uid, ItemId, Cantidad, Estado}
 ├ Equipo {...}         (copiado del perfil al entrar; se arriesga)
 ├ Stats {Kills, DanoHecho, ...}
 └ Resultado {Tipo(Extraido|Muerto|Abandonado), Items[], Recompensas, Liquidado}
```

## 5. Flujos principales

**Entrar en expedición:** Santuario → validar equipo → `Sis_Expedicion.Iniciar`: crear `Expedicion` (Id = UUID), mover equipo del `Perfil.Equipo/Alijo` a `Expedicion.Equipo` (ADR-006), marcar `Perfil.ExpedicionEnCurso` y guardar → transición al mapa.

**Durante:** loot → `Sis_Inventario.Añadir(Expedicion.Inventario, instancia)`; armas leen instancia equipada; enemigos mueren → `Sis_Loot` genera drop.

**Extraer:** jugador en punto de extracción → `Sis_Extraccion` (cuenta atrás, Director sube alarma) → éxito → `Sis_Expedicion.Terminar("Extraido")`.

**Morir:** `Sis_EstadosGame` Muerte → `Sis_Expedicion.Terminar("Muerto")` (inventario y equipo se descartan).

**Liquidar (en el Santuario, `SceneJustBegins` tras cargar perfil):** si hay `Resultado` no liquidado → aplicar al `Perfil` (alijo += items si Extraido; estadísticas; Señal) → `Liquidado = 1` → guardar una vez. Idempotente: liquidar dos veces no duplica.

## 6. Preparación multijugador (sin implementarla)

- Estado de reglas separado de presentación → el futuro servidor/host ejecuta reglas; los clientes, UI.
- Entrada como acciones lógicas (`Input.*`) → futuras "órdenes" por jugador.
- Inventarios y entidades con `uid` → sincronización y validación por id.
- Resultado de expedición como registro explícito → verificable por un host.
- Contratos que reciben el actor en vez de asumir `Player` único.
- GDevelop 5.6 tiene una extensión oficial de multijugador; **no se evalúa ni se usa** en esta etapa. Cualquier decisión que dependa de ella exige consultar su documentación oficial antes (regla de CLAUDE.md).

## 7. Rendimiento

- `Sis_Stats` recalcula solo con bandera `StatsSucios = 1` (no por frame; hoy el script de perks se ejecuta con filtros, verificar coste en profiler).
- `Sis_Director` limita población por zona y global (reusa `MaxEnemigosSimultaneos`).
- Loot en el suelo: máximo de pickups simultáneos; fusionar pilas cercanas.
- Serialización JSON solo en transacciones (iniciar/terminar/liquidar, guardar Santuario).
