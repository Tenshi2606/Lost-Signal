# 08 — Roadmap de migración

Ordenado por dependencias. Cada tarea es una sesión pequeña y verificable. No mezclar refactor, funcionalidad y balance.
Estado: ☐ pendiente · ◐ en curso · ☑ hecha.

## Base del juego (guía actual, 11-dic-2026)
La hoja de ruta vigente es la guía "Lost Signal: guía de la base del juego" (9 pasos). Hecho: guardado del Santuario completo (cajas en `Perfil.Contenedores`).
- ☐ 1 (usuario) probar guardado · ☐ 2 limpiar restos (Costo, UI_Muerte oleada/puntos, Oleada→Nivel) · ☐ 3 partir `Sis_Mapa` en externos (7 Combate, 8 Mundo)
- ☑ 4 enemigos colocados a mano (`lsEnemigos.preparar` + `Estado.Colocado`, fase 5) · ☐ 5 (usuario) pintar mapa provisional con Simple Tilemap, 4 capas, celda 32
- ☐ 6 quitar `Obstacle_Pathfading` si sobra · ◐ 7 contenido provisional colocado por JSON (fase 5; sin puertas); falta revisarlo en el editor · ☑ 8 comprobador `val/mapa.py` + `Nombre`/`Tiempo` por punto de extracción (fase 5) · ☐ 9 partida completa

## Fase 0 — Organización y auditoría ☑ (11-dic-2026)
- ☑ Auditoría estática completa del JSON.
- ☑ `CLAUDE.md` y `Docs/00`–`Docs/09`.
- Criterio: documentos creados, archivos del juego intactos (verificado por hash).

## Fase 1 — Red de seguridad (sin cambios de gameplay)
Depende de: aprobación ADR-012, ADR-013.
1. ☐ Inicializar git y/o `Backups/` (ADR-012). *Aceptación:* commit inicial con el JSON actual; `.gitignore` con `*.autosave`.
2. ☐ Script de validación reutilizable (`Tools/validar.py`: parseo, links, objetos por escena, nombres duplicados). *Aceptación:* ejecutado sobre el JSON actual sin errores.
3. ☐ `ConfigGame.Debug.Activo = 0` por defecto (ADR-013). *Aceptación:* previsualización sin textos debug; trucos solo con Debug = 1.

## Fase 2 — Separación de estado (refactor puro, el juego actual sigue funcionando igual)
Depende de: ADR-002 aprobado.
4. ☐ Mover `DatosGame.Oleadas.Estado` a una raíz de estado de run. *Aceptación:* oleadas funcionan igual; `DatosGame` no se escribe en oleadas.
5. ☐ Separar definición/estado de armas: munición y stats modificados fuera de `DatosGame.Armas`. *Aceptación:* disparo, recarga, HUD y perks idénticos en prueba manual.
6. ☐ Separar definición de perks (`DatosGame.Mejoras`) de su estado desbloqueado. *Aceptación:* tienda y guardado iguales; migración no necesaria si el esquema de `Perfil` no cambia.
7. ☐ Extraer motor de prompts a `Sis_Interaccion` y desacoplar `Sis_Config_AudioVideo` del HUD. *Aceptación:* prompts y menú de opciones funcionan en Hub y mapa.

## Fase 3 — Núcleo de extracción
Depende de: Fase 2, ADR-003, ADR-005, ADR-006.
8. ☐ `DatosGame.Items` + `Sis_Inventario` (contenedores en variables, sin UI). *Aceptación:* añadir/quitar/mover con invariantes verificados en un evento de prueba.
9. ☐ Raíz `Expedicion` + `Sis_Expedicion` (iniciar/terminar/liquidar) y `Perfil` v2 con migración v1→v2 (ADR-007). *Aceptación:* cargar un guardado v1 real → v2 sin perder Señal ni perks; liquidar dos veces no duplica.
10. ☐ Armas leen arma equipada (instancia) — ADR-005. *Aceptación:* pistola inicial desde el equipo; munición por instancia.
11. ☐ `Sis_Extraccion` + punto de extracción en `Mapa_CentroComercial`. *Aceptación:* extraer lleva al Santuario con `Resultado = Extraido`.
12. ☐ Muerte → `Resultado = Muerto` (sustituye recompensa de Señal; ADR-004). *Aceptación:* morir pierde inventario; Señal no sube.

## Fase 4 — Contenido y mundo
Depende de: Fase 3.
13. ☐ `Sis_Loot` + `DatosGame.TablasLoot`; contenedores en el mapa; drops de enemigos. *Aceptación:* contenedor genera instancias con `uid` únicos.
14. ☐ `Sis_Director` sustituye oleadas (ADR-010). *Aceptación:* población por zona estable, sin HUD de rondas.
15. ☐ Retirar puntos, compra en pared, tragaperras, altares (ADR-011): primero desactivar, probar, luego borrar. *Aceptación:* validador sin referencias rotas; sin `Stats.Puntos` en eventos.
16. ☐ Obstáculos/llaves: llaves como objetos de inventario; quitar coste en puntos.

## Fase 5 — Santuario
Depende de: Fase 3–4.
17. ☐ UI de alijo y equipo. 18. ☐ Vendedor (Señal ↔ objetos). 19. ☐ Mejoras permanentes (antigua tienda de perks) + `Sis_Stats`. 20. ☐ Preparación antes de elegir mapa.

## Fase 6 — Alfa
21. ☐ HUD de expedición (inventario, extracción). 22. ☐ Limpieza de recursos (ADR pendiente). 23. ☐ Pasada de rendimiento con el profiler. 24. ☐ Balance (sesión separada).

## Pendientes abiertos
- Decisiones de diseño: ADR-004, ADR-006, Fénix, ciclo día/noche, oleadas especiales como "alarma".
- Verificar en ejecución (NV): guardado/carga real, coste del script de perks, comportamiento tras `Wait`.
- Bug conocido del sistema actual (no se arregla porque se sustituye): items siempre comprueban `LlaveOro`.

## 12-dic-2026: fases 11-16 hechas (ADR-016). Siguiente: fase 17 (rendimiento: pasar ForEach de Sis_Enemigos a JS; mina grande).
