# 00 — Visión general del proyecto

## Qué es Lost Signal (dirección nueva)

Juego 2D top-down de **extracción PvE**. Single player en la alfa; arquitectura preparada para multijugador cooperativo futuro, sin networking en esta etapa.

### Loop principal

1. **Santuario** (base): gestionar alijo (stash), equipar, comprar/mejorar con progresión permanente.
2. **Selección de mapa** y entrada a la **expedición** con el equipo elegido (lo que se lleva se arriesga).
3. **Expedición**: explorar, combatir enemigos PvE, abrir zonas, conseguir loot y equipamiento.
4. **Puntos de extracción**: encontrarlos y activarlos (con condición/tiempo de espera).
5. **Extracción**: el botín transportado pasa al alijo del Santuario.
6. **Regreso**: gestionar recompensas, vender/guardar, mejorar.
7. Repetir.

### Regla de riesgo

| Resultado | Inventario transportado | Equipo llevado | Progresión permanente |
|---|---|---|---|
| Extracción | Se conserva → alijo | Se conserva | Se conserva (+ recompensas) |
| Muerte | **Se pierde** | Se pierde (ADR-006 lo concreta) | Se conserva |
| Abandono/cierre del juego en expedición | Tratado como muerte (propuesta, ADR-007) | Igual | Se conserva |

La progresión permanente (desbloqueos, mejoras del Santuario, moneda meta) **no** se mezcla con el inventario transportado.

## De dónde parte el proyecto (hechos del JSON, dic. 2026)

El juego actual es un **shooter de supervivencia por oleadas** con:
- Oleadas infinitas con dificultad creciente y oleadas especiales cada 5.
- Economía de **puntos** de la partida (por daño y por kill) usada para comprar armas en pared (`Compra_Arma`), girar una tragaperras de armas (`Slotmachine`) y comprar perks en altares (`Altar_Perk`).
- **Señal**: moneda permanente que se gana al morir (oleada × 10 + 0,5 por kill) y se gasta en la tienda de perks del Hub.
- Hub con NPCs, ciclo día/noche, selector de mapas y tienda de perks.
- Menú principal con 3 ranuras de guardado, opciones de audio/vídeo, popup Sí/No.
- Llaves/objetos de misión que abren obstáculos y zonas.

Mucha infraestructura es reutilizable (entrada, transiciones, guardado versionado, interacción, IA de enemigos, armas data-driven). La capa de reglas (oleadas, puntos, compras en pared, tragaperras, recompensa al morir) es incompatible con la extracción. Ver `historico/04_MIGRATION_DIAGNOSIS.md`.

## Pilares de diseño (para decisiones técnicas)

1. **Riesgo legible**: el jugador siempre sabe qué lleva encima y qué perdería.
2. **Contenido por datos**: nuevas armas, enemigos, objetos, tablas de loot y mapas se añaden editando definiciones, no duplicando eventos.
3. **Resultado de expedición verificable**: el paso de expedición → perfil es una transacción única y auditable (base para multijugador/anti-trampas futuro).
4. **Rendimiento en GDevelop**: pocas entidades activas, sin trabajo por fotograma innecesario.

## Alcance de la alfa (propuesta, a confirmar por el usuario)

- 1 Santuario funcional (alijo, equipar, 1 vendedor/mejoras).
- 1 mapa (`Mapa_CentroComercial` adaptado) con 2–3 puntos de extracción.
- 2 enemigos actuales (Vástago, Skorn) + 1 de rango si se implementa.
- Armas actuales como objetos de inventario.
- Loot con rarezas básicas y tablas por zona/contenedor.
- Guardado de perfil y alijo.

## Glosario

- **Definición**: dato de diseño inmutable en juego (stats de un arma, tabla de loot).
- **Instancia de objeto (item)**: un objeto concreto con id estable (`uid`), p. ej. "esta pistola con 7 balas".
- **Alijo (stash)**: inventario persistente del Santuario.
- **Inventario de expedición**: lo que el jugador lleva y puede perder.
- **Resultado de expedición**: registro único al terminar (extraído/muerto, objetos, estadísticas).
