# CLAUDE.md — Lost Signal

Instrucciones permanentes para cualquier sesión que trabaje en este proyecto. Léelo entero antes de tocar nada.

## 1. Identidad y dirección

- **Proyecto:** Lost Signal, juego 2D top-down hecho en **GDevelop 5.6.288** (`gdVersion` del JSON).
- **Estado actual (dic. 2026):** shooter de oleadas tipo "supervivencia por rondas" (puntos por daño/kills, compra de armas en pared, máquina tragaperras de armas, altares de perks, oleadas infinitas) con un Hub (`Base_Hub`) y un mapa (`Mapa_CentroComercial`).
- **Dirección nueva:** **juego de extracción PvE**, single player primero, con arquitectura preparada para multijugador futuro (sin networking todavía).
- **Loop objetivo:** Santuario → preparar → elegir mapa → expedición (explorar, combatir, lootear) → extraer → volver y gestionar recompensas.
- **Regla de riesgo:** extraer = conservar lo transportado; morir = perder el botín de la expedición. La progresión permanente vive separada del inventario transportado.
- Fase actual del proyecto y pendientes: ver `Docs/08_MIGRATION_ROADMAP.md`.
- **Desde el 11-dic-2026 se trabaja en `Lost_Signal_Extraction.json`** (base de extracción: sin Señal, perks, NPC, oleadas ni puntos; inventario, alijo, contenedores, director y extracción). `Lost_Signal.json` queda congelado como referencia. Ver `Docs/10_BASE_EXTRACCION.md`; `Docs/01`–`03` describen el archivo original.

## 2. Arquitectura general (resumen)

Detalle real en `Docs/01_CURRENT_ARCHITECTURE.md`; objetivo en `Docs/05_TARGET_ARCHITECTURE.md`.

- 1 archivo de proyecto: `Lost_Signal.json` (≈3,8 MB). No hay git.
- 3 escenas: `Menu_Principal` (primera), `Base_Hub`, `Mapa_CentroComercial`.
- 16 eventos externos `Sis_*` / `Perks_*` incluidos por `Link`. La lógica vive en ellos, no en las escenas.
- 17 diseños externos `UI_*` para las interfaces.
- 20 bloques JavaScript (≈80 K caracteres) en sistemas críticos (spawn, oleadas, perks, prompts, slot machine).
- 9 variables globales raíz: `DatosGame`, `Partida`, `Perfil`, `ConfigGame`, `Temporal`, `Input`, `Menus`, `Mapa`, `Interaccion`.
- Capas de estado objetivo: **Definiciones** (datos de diseño, solo lectura) / **Perfil** (persistente) / **Expedición** (estado de la run) / **Presentación** (UI).

## 3. Reglas obligatorias de desarrollo

1. Nunca inventes acciones, condiciones, expresiones, comportamientos ni APIs `gdjs`. Usa los tipos internos que ya aparecen en el JSON o en la documentación oficial (wiki.gdevelop.io). Si no puedes verificar algo, dilo.
2. Distingue en todo informe: **hecho comprobado** / **hipótesis** / **no verificable estáticamente**.
3. No reescribas sistemas funcionales sin justificarlo en un ADR (`Docs/07_TECHNICAL_DECISIONS.md`).
4. No borres eventos, objetos, variables ni recursos sin mapear sus referencias (incluidas cadenas dinámicas como `DatosGame.Armas[Player.VariableString(...)]` y `runtimeScene.getObjects(nombre)` en JS).
5. No crees extensiones salvo que un ADR lo apruebe. Si se crea una, debe ser pequeña y legible.
6. No mezcles en una misma tarea refactorización, funcionalidad nueva y balance.
7. Datos de configuración y estado de ejecución van en ramas de variables distintas (ver §5).
8. Nativo primero: eventos GDevelop. JavaScript solo con motivo escrito (rendimiento medido, lógica imposible o muy repetitiva en eventos). El JS existente se conserva salvo ADR.
9. No cambies convenciones existentes sin documentar la migración.
10. Valida el JSON tras cada modificación (ver §6).
11. Decisiones arquitectónicas importantes → ADR en estado *propuesta* → aprobación del usuario → implementación.
12. Mantenible antes que ingenioso.

## 4. Convenciones de nombres (existentes; respetarlas)

- Eventos externos: `Sis_<Dominio>` (sistemas base), `Perks_<Escena>_<Parte>` (módulo perks). Nuevos: `Sis_<Dominio>` en PascalCase sin tildes.
- Carpetas de eventos externos (en `Lost_Signal_Extraction.json`): `1 Nucleo`, `2 Menus`, `3 Gameplay comun`, `4 Combate`, `5 Objetos`, `6 Expedicion`. Cada externo nuevo va en su carpeta; ver `Docs/10_BASE_EXTRACCION.md`.
- Grupos de eventos dentro de un externo: `Sis_<Dominio>_<Subsistema>` (p. ej. `Sis_Armas_Disparo`).
- Diseños externos de interfaz: `UI_<Pantalla>` / `UI_Hub_<Pantalla>` / `UI_Menu_<Pantalla>`.
- Objetos de interfaz: `UI_<Pantalla>_<Elemento>`. Escenas: `Menu_*`, `Base_Hub`, `Mapa_<Nombre>`.
- Variables: PascalCase, sin tildes ni eñes en claves nuevas (hay legado: `UI_Señal`, `TextoDaño`, `DañoJugador`; no renombrar sin ADR).
- Comentarios-ancla existentes: `[PERKS-HOOK]`, `[MAPA-CARGA]`, `[TRANSITO-GUARDAR]`, `[TRANSITO-RESTAURAR]`, `[TEXTOS]`. Úsalos para buscar acoples.
- Ids de contenido: `Perk_<Nombre>`, armas por clave de `DatosGame.Armas` (`Pistola`, `Rifle`, `Escopeta`, `SKD9`, `SB24`, `SK9`, `Latigo`). El nombre de objeto de enemigo = clave en `DatosGame.Enemigos`.

## 5. Organización de datos y archivos

- `Lost_Signal.json`: proyecto. `Lost_Signal.json.autosave`: autoguardado del editor (no editar).
- Recursos en la raíz y en `assets/`. Hay ~120 PNG sueltos sin referenciar (ver `Docs/02`); no borrar sin ADR.
- `Docs/`: documentación técnica (este sistema documental). `CLAUDE.md`: este archivo.
- Separación de estado (objetivo, ver ADR-002):
  - `DatosGame.*` → **definiciones** (no se escribe en tiempo de juego). Hoy se viola: `DatosGame.Armas.*.Cargador/Reserva/Dano` y `DatosGame.Oleadas.Estado` son estado de ejecución.
  - `Perfil.*` → **persistente** (único origen de lo que se guarda).
  - `Expedicion.*` (nuevo) → estado de la run; se descarta o se liquida al terminar.
  - `Temporal.*`, variables de escena `UI.*` → presentación/temporales.

## 6. Protocolo de modificación del JSON

1. Cierra GDevelop (o confirma que el usuario lo tiene cerrado) antes de escribir el archivo; si el editor guarda después, pisa los cambios.
2. Copia de seguridad: `Lost_Signal.json` → `Backups/Lost_Signal_<AAAAMMDD-HHMM>.json` (fuera del alcance del editor).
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
- Si se tocó persistencia: `Partida.Sistema.VersionActual` incrementado y migración escrita.
- Prueba manual en GDevelop: abrir proyecto, previsualizar las escenas afectadas, revisar consola del depurador.
Los scripts de auditoría de la Fase 0 están descritos en `Docs/09_WORKFLOW.md`.

## 8. Restricciones de rendimiento

- Objetivo 60 FPS (`maxFPS` 60, `minFPS` 20). Ventana 1280×720, `scaleOuter`, pixel rounding.
- Evitar `ForEach` sobre grupos grandes cada fotograma si una condición previa puede filtrar; hoy `Sis_Mapa` hace varios `ForEach Enemys` por frame.
- Limitar `Create`/`Delete` por fotograma (balas, partículas, textos de daño). Considerar reutilización antes de añadir más efectos.
- Pathfinding: recalcular destino con temporizador (patrón existente `ActualizarPath` > 0.6 s). Mantenerlo.
- Iluminación (`Lighting::LightObject`, 16 luces de ambiente en el mapa) es cara: no añadir luces sin medir.
- No serializar JSON (ToJSON / JSON.stringify) cada fotograma; solo en puntos estables (fin de expedición, salir del Santuario).

## 9. Procedimiento para futuras sesiones

1. Lee este archivo y `Docs/09_WORKFLOW.md`. Luego solo los documentos relevantes para la tarea.
2. Comprueba si `Lost_Signal.json` cambió desde la última auditoría (hash en `Docs/09_WORKFLOW.md` §Estado). Si no cambió, **no re-audites**: confía en `Docs/01`–`Docs/03`.
3. Una sesión = un objetivo concreto del roadmap (`Docs/08`). Trabaja en unidades pequeñas y verificables.
4. Antes de decisiones arquitectónicas: ADR propuesto. Las técnicas rutinarias y reversibles no requieren aprobación.
5. Al terminar: actualiza `Docs/08` (progreso), `Docs/07` (si hubo decisiones), los documentos afectados y el hash de `Docs/09`.
