# 03 — Mapa de dependencias

> **HISTÓRICO (13-dic-2026).** Describe `Lost_Signal.json` (shooter de oleadas, congelado y borrado del disco; `git show 8dd703d:Lost_Signal.json`). El estado vigente del proyecto está en `11_AUDITORIA_FASE0.md` y `10_BASE_EXTRACCION.md`.

Basado en `Link`, lecturas/escrituras de variables y objetos usados por cada externo (análisis estático). **[H]** salvo indicación.

## 1. Grafo de inclusión (Link)

```
Menu_Principal ─ Sis_Input
               ├ Sis_Config_AudioVideo
               ├ Sis_Menu_Principal ─ Sis_Menu_Comun
               └ Sis_Escena_Transicion

Santuario ─ Sis_Input
         ├ Sis_Jugador
         ├ Sis_EstadosGame ─ Sis_Menu_Comun
         ├ Sis_Escena_Transicion
         ├ Sis_UI_HUD ─ Sis_Config_AudioVideo
         ├ Sis_Hub ─ Perks_Hub_Tienda
         ├ Sis_Mundo_Comun
         ├ Sis_Guardado_Carga
         └ Sis_Guardado

Mapa_CentroComercial ─ Sis_Input
                     ├ [JS MAPA-CARGA] [JS TRANSITO-RESTAURAR]
                     ├ Sis_Jugador
                     ├ Sis_EstadosGame ─ Sis_Menu_Comun
                     ├ Sis_Escena_Transicion
                     ├ Sis_UI_HUD ─ Sis_Config_AudioVideo
                     ├ Sis_Mapa ─ Perks_Mapa_Efectos
                     │          └ Perks_Mapa_Altares
                     ├ Sis_Mundo_Comun
                     └ Sis_Guardado
```

Sin ciclos de inclusión. `Sis_Config_AudioVideo` se incluye en el Hub y el mapa **a través de `Sis_UI_HUD`** (acoplamiento accidental: el HUD arrastra el menú de opciones).

## 2. Dependencias por datos (quién escribe → quién lee)

| Dato | Escritores | Lectores | Riesgo |
|---|---|---|---|
| `Input.*` | Sis_Input (cada frame, primero) | Todos | Bajo. Contrato limpio. Depende de que `Sis_Input` sea el **primer** Link de cada escena. |
| `EstadosGame.Flujo.Solicitud` / `Pausa` / `Muerte` | Sis_EstadosGame, Sis_Mapa (muerte) | Casi todos (condición `Pausa = 0`) | Medio. Variable de escena repetida en Hub y Mapa con el mismo esquema (duplicación manual). |
| `DatosGame.Armas.<Id>.*` (Cargador, Reserva, Dano, Cadencia…) | Sis_Mapa (disparo, recarga, reset al iniciar), Perks_Mapa_Efectos, Sis_Armas_Compra, tragaperras | Disparo, recarga, HUD, daño látigo | **Alto**. Definición global mutada en juego; munición por *tipo* de arma, no por objeto; perks reescriben la definición. Bloquea loot con instancias y multijugador. |
| `DatosGame.Oleadas.Estado.*` | Mapa (reset), Sis_Combate_Oleadas (JS), Muerte enemigos, tránsito | HUD, muerte, debug | Alto: el estado de run vive dentro de "DatosGame". |
| `Mapa.*` (copia de plantilla) | JS MAPA-CARGA | Oleadas, spawn, tragaperras, altares, muerte (`Mapa.Run.SenalGanada`) | Medio. Bien aislado por mapa, pero mezcla config de mapa y estado (`SlotMachine.General.Estado`, `Altares.*`). |
| `Player.Stats.Puntos` | Daño/muerte de enemigos, debug | Compra armas, tragaperras, altares, obstáculos, HUD | Alto para la migración: es la moneda de todo el diseño de oleadas. |
| `Perfil.*` | Muerte (Señal), Tienda perks, Hub (reloj, posición), Carga | Sis_Guardado (serializa) | Medio: buen punto único de persistencia. |
| `Partida.Desbloqueos.PerksData` | Tienda Hub, debug | Perks efectos/altares, Guardado | Mezcla definición del perk (Nombre, Categoría, Niveles) y estado (`Desbloqueado`). |
| `Partida.Actual.*` | Menú (slot), selector de mapas (`EscenaBase`) | Guardado, muerte | Bajo. |
| `ConfigGame.Transicion.TransicionDestino` | Selector de mapas, muerte, menús | Sis_Escena_Transicion | Bajo. Contrato claro. |
| `runtimeScene.lsInteraccion` (JS) | Motor de prompts (Sis_UI_HUD) | 5 proveedores JS | Medio: el motor debe ejecutarse antes que los proveedores **dentro del mismo frame**; el orden real es HUD (dibuja el ganador del frame anterior) → proveedores. Funciona con 1 frame de latencia. |
| `Temporal.IDSpawnerElegido` | JS selección spawner | JS SpawnCentralizado | Bajo; acoplados en el mismo evento. |

## 3. Dependencias de objetos

- `Player` (objeto global, se asume **una** instancia): lo leen Sis_Jugador, Sis_Mapa (armas, daño, muerte), Sis_Mundo_Comun, HUD, perks y varios JS (`runtimeScene.getObjects('Player')[0]`). Es el principal bloqueo para multijugador.
- `Enemys` (grupo Vastago+Skorn): añadir un enemigo exige añadirlo al grupo **y** a `DatosGame.Enemigos` **y** a `Mapa.Spawn.TiposEnemigos` (convención documentada en el JS de spawn).
- Nombres de objeto usados como cadena en JS: `Player`, `UI_Prompt`, tipos de enemigo (`ObjetoGDevelop`), `EnemySpawner`, `Compra_Arma`, `Slotmachine`… Renombrar cualquiera rompe en silencio (no hay validación del editor sobre cadenas JS).
- Recursos de sonido referenciados por nombre con hash (`95fe…_Death.aac`). Renombrar recursos rompe `PlaySound`.

## 4. Orden de ejecución relevante

1. `Sis_Input` primero en cada escena (documentado así en su comentario).
2. En el mapa, la carga de plantilla (`[MAPA-CARGA]`) y los resets de oleadas/armas ocurren en `SceneJustBegins` **antes** de `Sis_Jugador`; el tránsito se restaura **después** del reset de `Oleadas.Estado` (comentado explícitamente).
3. `Sis_Guardado` es el último Link: procesa solicitudes del frame.
4. Varias acciones usan `Wait` (cambio de slot, hit-stop): ejecución asíncrona → el orden real tras `Wait` no es el del listado **[NV]**.

## 5. Puntos de ruptura previsibles en la migración

| # | Cambio previsto | Qué se rompe |
|---|---|---|
| R1 | Quitar economía de puntos | Obstáculos (coste), compra de armas, tragaperras, altares, HUD de puntos, debug. |
| R2 | Quitar oleadas | Spawn (lo dispara el estado de oleada), muerte (lee oleada), HUD rondas, especiales, `Oleadas.Estado.Enemigos.Vivos` usado por tránsito. |
| R3 | Mover munición a instancias de objeto | Disparo, recarga, HUD munición, compra de munición, perks (`RecargaEmergente`, `Enfriamiento`), reset al iniciar mapa. |
| R4 | Cambiar recompensa de muerte | Sis_Jugador_Muerte, `Perfil.Progreso.Senal`, tienda de perks (fuente de Señal). |
| R5 | Cambiar esquema de `Perfil` | Sis_Guardado_Carga (clasificación por versión), backups; exige `VersionActual = 2` y migración v1→v2. |
| R6 | Renombrar objetos/variables | JS con cadenas literales; sonidos por nombre. |
| R7 | Separar `Sis_Config_AudioVideo` del HUD | Menú de opciones en pausa del Hub/Mapa. |
