# 07 — Registro de decisiones técnicas (ADR)

Estados: **propuesta** (necesita aprobación del usuario) · **aprobada** · **descartada**.
Al aprobar o descartar, cambia el estado y añade fecha. No borres ADR: si cambia la decisión, crea uno nuevo que lo sustituya.

---

## ADR-001 — Documentación en `Docs/` y `CLAUDE.md` en la raíz
- **Contexto:** no existía documentación; los comentarios del JSON citan un `claude/perks_manifiesto.md` que no está en la carpeta.
- **Problema:** cada sesión re-auditaba el proyecto.
- **Opciones:** (a) `Docs/` + `CLAUDE.md`; (b) todo en comentarios del JSON; (c) carpeta `claude/`.
- **Decisión:** (a).
- **Justificación:** formato pedido por el usuario; GDevelop ignora archivos `.md`; legible fuera del editor.
- **Consecuencias:** los comentarios `[PERKS-HOOK]` deberán apuntar a `Docs/` cuando se edite ese código.
- **Estado:** aprobada (pedida explícitamente en la Fase 0, 11-dic-2026).

## ADR-002 — Cuatro capas de estado: Definiciones / Perfil / Expedición / Presentación
- **Contexto:** `DatosGame` mezcla definiciones con estado (munición, oleadas); perks mutan definiciones de armas.
- **Problema:** imposible tener objetos con estado propio, difícil resetear, bloquea multijugador.
- **Opciones:** (a) cuatro raíces separadas (`DatosGame`, `Perfil`, `Expedicion`, escena/`Temporal`); (b) mantener `DatosGame` mixto con disciplina; (c) mover todo a variables de objeto.
- **Decisión:** (a).
- **Justificación:** coincide con el patrón ya iniciado (`Perfil` aislado, plantilla `Mapa`); reglas simples de un escritor.
- **Consecuencias:** refactor de armas, oleadas y perks para no escribir en `DatosGame`; nueva raíz global `Expedicion`.
- **Estado:** implementada en `Lost_Signal_Extraction.json` (11-dic-2026, a petición del usuario).

## ADR-003 — Objetos de inventario como instancias con `uid`
- **Contexto:** hoy no hay objetos; munición por tipo de arma global; llaves como contadores.
- **Problema:** el loop de extracción necesita saber exactamente qué se lleva, se pierde o se extrae.
- **Opciones:** (a) instancias `{uid, ItemId, Cantidad, Estado}` en arrays de variables; (b) contadores por `ItemId`; (c) objetos GDevelop vivos como inventario.
- **Decisión:** (a), con apilado para objetos `Apilable` (una instancia con `Cantidad`).
- **Justificación:** serializable con `ToJSON`, verificable, preparado para multijugador; (b) no permite estado por objeto (cargador, durabilidad); (c) no persiste entre escenas.
- **Consecuencias:** `Sis_Inventario` como única puerta; uso de la extensión `UUID` ya instalada.
- **Estado:** implementada en `Lost_Signal_Extraction.json` (opción a).

## ADR-004 — Señal: moneda meta obtenida al extraer, no al morir
- **Contexto:** hoy morir suma Señal (oleada × 10 + 0,5/kill).
- **Problema:** contradice la regla de riesgo.
- **Opciones:** (a) Señal se obtiene vendiendo loot extraído / recompensa de extracción; (b) Señal sigue por kills pero solo se conserva al extraer; (c) eliminar Señal.
- **Decisión recomendada:** (a) con un pequeño consuelo fijo al morir **opcional** (decisión de diseño).
- **Justificación:** mantiene la tienda/mejoras existentes con una fuente coherente.
- **Consecuencias:** reescribir el bloque "Al morir, guardar la Señal"; valor de venta en `DatosGame.Items.*.Valor`.
- **Estado:** descartada: la Señal se elimina (petición del usuario, 11-dic-2026).

## ADR-005 — Munición
- **Contexto:** `Cargador/Reserva` globales por tipo de arma.
- **Opciones:** (a) munición como objeto de inventario por calibre + cargador en la instancia del arma; (b) reserva infinita y solo cargador; (c) reserva por arma dentro de la instancia.
- **Decisión recomendada:** (a).
- **Justificación:** la munición pasa a ser loot y recurso de riesgo, típico del género.
- **Consecuencias:** campo `Calibre` en armas; HUD de munición lee inventario.
- **Estado:** implementada: munición como item por calibre en la mochila.

## ADR-006 — Qué se pierde al morir
- **Opciones:** (a) se pierde inventario de expedición **y** equipo llevado; (b) solo inventario, el equipo vuelve; (c) equipo con "seguro" opcional.
- **Decisión recomendada:** (a) para la alfa, con un equipo básico gratuito siempre disponible en el Santuario para evitar bloqueo.
- **Consecuencias:** al iniciar expedición el equipo sale del alijo.
- **Estado:** implementada: al morir se pierde todo lo transportado, armas incluidas.

## ADR-007 — Cierre del juego durante una expedición
- **Opciones:** (a) se trata como muerte; (b) se guarda la expedición a mitad; (c) se ignora (el equipo vuelve).
- **Decisión recomendada:** (a): `Perfil.ExpedicionEnCurso` guardado al entrar; si al cargar hay una expedición en curso sin resultado → se liquida como `Abandonado`.
- **Justificación:** evita la trampa de cerrar el juego para no perder; no requiere guardar estado de mundo (Save State) a mitad de combate, que la documentación oficial desaconseja.
- **Estado:** implementada: cerrar a mitad de expedición cuenta como abandono (= muerte).

## ADR-008 — Política de JavaScript y extensiones
- **Contexto:** 20 bloques JS (~80 K caracteres) en sistemas críticos; 0 extensiones propias.
- **Opciones:** (a) conservar JS existente, nuevo código en eventos, JS solo para serialización/transacciones con motivo escrito; (b) migrar todo JS a eventos; (c) mover lógica a extensiones de funciones.
- **Decisión:** (a). Extensiones propias solo si un sistema necesita llamarse desde varios sitios con parámetros (candidato: `Sis_Inventario`), y con ADR propio.
- **Justificación:** reescribir JS que funciona tiene riesgo sin beneficio; las funciones de extensión cambian alcance de variables y selección de objetos.
- **Estado:** propuesta.

## ADR-009 — Tránsito de enemigos entre escenas
- **Contexto:** sistema implementado y nunca activado (`Partida.Transito.Conservar` nunca vale 1).
- **Opciones:** (a) retirarlo; (b) conservarlo inactivo para mapas multi-escena futuros.
- **Decisión recomendada:** (b) hasta decidir si habrá mapas de varias escenas; no consume nada mientras `Conservar = 0`.
- **Estado:** descartada: tránsito eliminado en la base de extracción.

## ADR-010 — Sustituir oleadas por un Director de expedición
- **Contexto:** el sistema de oleadas (JS 12 K) define el ritmo actual.
- **Opciones:** (a) Director simple: población objetivo por zona + reaparición con temporizador + escalado por tiempo/alarma de extracción; (b) mantener oleadas con otro HUD; (c) enemigos solo colocados a mano.
- **Decisión recomendada:** (a), reutilizando los JS de selección de spawner y spawn centralizado.
- **Consecuencias:** retirar oleadas, especiales y HUD de rondas; nuevos campos en la plantilla de mapa.
- **Estado:** implementada: `Sis_Director`.

## ADR-011 — Retirar economía de puntos, compra en pared, tragaperras y altares
- **Contexto:** cuatro sistemas dependen de `Player.Stats.Puntos`.
- **Decisión recomendada:** retirarlos en una tarea dedicada (desactivar primero, borrar después de validar). Reconvertir instancias de `Compra_Arma`/`Slotmachine`/`Altar_Perk` en contenedores de loot si sirve al mapa.
- **Estado:** implementada.

## ADR-012 — Control de versiones
- **Contexto:** no hay git; el único respaldo es el autosave del editor.
- **Opciones:** (a) inicializar git en la carpeta (con `.gitignore` para `*.autosave`); (b) copias con fecha en `Backups/` antes de cada modificación; (c) ambas.
- **Decisión recomendada:** (c). Git da historial y diff; `Backups/` es la red de seguridad simple.
- **Estado:** propuesta.

## ADR-013 — Desactivar depuración por defecto
- **Contexto:** `ConfigGame.Debug.Activo = 1` en el proyecto; trucos accesibles con `g`/`t`.
- **Decisión recomendada:** valor por defecto 0 y agrupar trucos en `Sis_Debug`; activar solo en previsualización.
- **Estado:** implementada en `Lost_Signal_Extraction.json`.

## ADR-014 — Base de extracción como archivo nuevo copiado del original
- **Contexto:** el usuario pidió quitar todo lo que no sea extracción y dejar una base para avanzar.
- **Decisión:** generar `Lost_Signal_Extraction.json` con un script reproducible (`transform.py`) a partir de `Lost_Signal.json`, que queda intacto. Mismos recursos y carpeta.
- **Consecuencias:** se trabaja solo en el archivo nuevo; el original sirve de referencia y de copia de seguridad.
- **Estado:** aprobada e implementada (11-dic-2026).

## ADR-015 — Inventario por cuadrícula que pausa el juego
- **Contexto:** el usuario pidió inventario por slots tipo extracción, que pause y enfoque al jugador, objetos como base de datos y quitar el Látigo.
- **Decisión:** cuadrículas (Mochila 8×6, Alijo 10×12, Contenedor 6×4) con instancias `{uid, ItemId, Cantidad, X, Y, Estado}`; tamaños e iconos en `DatosGame.Items`. Interfaz en JS (`Sis_Inventario`) con arrastrar y soltar, dibujada con un Drawer, iconos y textos creados al vuelo. Pausa = escala de tiempo 0 + `EstadosGame.Pausa`; enfoque = zoom de la cámara base. La mochila se prepara en el Santuario y se pierde al morir. Perfil v3.
- **Por qué JS:** colocación en cuadrícula y arrastre son bucles y geometría que en eventos serían muy repetitivos (ADR-008).
- **Estado:** aprobada (pedida por el usuario) e implementada (11-dic-2026).

## ADR-016 — Cimientos: expedición multi-mapa, búsqueda, cuerpos, ruido, armas armables, jefes (aceptado, 12-dic-2026)
Decisiones del usuario: estado del mapa solo durante la expedición (nueva run = mapas y loot nuevos); cuerpos con loot toda la run; armas armables; jefes en zonas ricas o con % al entrar.
- Una expedición cruza mapas: `Expedicion.Transito = 1` al pasar un `Portal` (no cuenta como abandono). Estado por mapa en `Expedicion.Mapas.<Id>` (`lsMapa`, mapa_estado.js).
- Búsqueda con cuenta atrás (`Contenedores.<Tipo>.Busqueda`), progreso guardado; se corta al moverse, disparar o recibir daño.
- Cuerpos = objeto `Cuerpo` buscable; botín de `Basico.TablaLoot` (o del jefe).
- Ruido único `Player.Ruido.Nivel` (ruido.js); la IA oye `Oido × Nivel/100`. Paso lento con eventos (`Input.Sigilo`, Ctrl).
- Armas: accesorios en `Estado.Piezas.<Ranura>` de la instancia; `lsInv.statsArma` → `Expedicion.ArmaActual.Stats`; los 20 eventos de Sis_Armas/HUD leen de ahí. Panel ARMADO en el inventario (clic en un arma).
- Jefes como variante de un enemigo existente (no objeto nuevo): menos copias de variables; `Jefe` = variable de instancia. Tirada por mapa una vez por run.
- Partidas viejas: se aceptó romperlas; aun así `carga_aplicar` conserva `Piezas` y no hizo falta Perfil v4.
