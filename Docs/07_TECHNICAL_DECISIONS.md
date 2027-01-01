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

---
## Propuestas de la auditoría del 13-dic-2026 (ver `11`). Todas en estado **propuesta**: no se implementa nada hasta que el usuario las apruebe.

## ADR-017 — Pruebas, validadores y fuentes JS dentro del repo
- **Contexto:** `val/sim.js`, `validate.py`, `vars.py`, `ovars.py` y las fuentes `js/*.js` solo existen en la carpeta compartida del proyecto; `CLAUDE.md` exige `sim.js` tras cada cambio pero el repo no lo contiene (`git ls-files`).
- **Opciones:** (a) copiar `val/` y `js/` a `Herramientas/` (el JSON sigue siendo la fuente de verdad; los `.js` son copias de lectura); (b) dejar todo fuera; (c) extraer el JS del JSON en cada sesión con un script y no versionar copias.
- **Recomendada:** (a) para `val/`; (c) para las fuentes `js/` (un script `extraer_js.py` evita copias que se desincronizan).
- **Riesgo:** bajo (añade archivos, no toca gameplay).
- **Estado:** aceptada (14-dic-2026). Hecho: `Herramientas/val/` (sim.js, mapa.py, enemigos.py, librerias.py), `Herramientas/fases/`, `Herramientas/extraer_js.py`; las fuentes `js/` no se versionan (se extraen del JSON).

## ADR-018 — Política de JavaScript (sustituye en la práctica a ADR-008)
- **Contexto:** ADR-008 nunca se aprobó y `CLAUDE.md` §3.8 dice "nativo primero", pero hay 28 bloques JS / 142 K caracteres y el usuario decidió "eventos para lógica simple, JS libre para lo complejo".
- **Decisión recomendada:** eventos para decisiones de juego y lo que se toque a menudo; JS libre para geometría, bucles, estado complejo y librerías `ls*`, con comentario de cabecera y cobertura en `sim.js`; sin extensiones propias.
- **Estado:** aceptada (14-dic-2026): eventos para decisiones de juego y lógica sencilla; JavaScript para algoritmos, geometría y sistemas complejos reutilizables (librerías `ls*`), con cabecera y cobertura en `sim.js`. ADR-008 queda sustituida.

## ADR-019 — Política de versión del guardado
- **Contexto:** `Perfil.Version` sigue en 3 pese a varios cambios compatibles; se usa carga tolerante.
- **Opciones:** (a) cambios aditivos = sin subir versión, subir solo si cambia el significado o la forma de un campo existente, siempre con migración escrita; (b) subir versión en cada cambio de Perfil.
- **Recomendada:** (a), y cambiar `CLAUDE.md` §7 en consecuencia. El usuario ya aceptó que partidas viejas se rompan (ADR-016).
- **Estado:** aceptada (14-dic-2026): cambios aditivos compatibles no suben `Perfil.Version`; un cambio incompatible exige migración en `carga_aplicar` o una política escrita (p. ej. descartar el campo). CLAUDE.md §7 actualizado.

## ADR-020 — Arranque y convención de librerías `ls*`
- **Contexto:** cada librería se crea de forma perezosa dentro de un bloque que corre por fotograma; el orden de enlaces es una dependencia implícita; `lsRobot` usa `v` y el resto `version`.
- **Propuesta:** unificar a `version`; documentar el orden obligatorio (Docs/historico/11 §3) y añadir a `sim.js` una comprobación de que cada librería existe antes de su primer uso. No mover el código a otro sitio hasta que haga falta.
- **Riesgo:** bajo si es solo convención y test; medio si se centraliza el arranque.
- **Estado:** aceptada y hecha (14-dic-2026, fase 31): `lsRobot` pasa a `version: 3`; contratos y orden en `Docs/13_LIBRERIAS.md`; `val/librerias.py` comprueba orden, guardas y convención.

## ADR-021 — Flujo de mapas: generador vs editor
- **Contexto:** los mapas se generan con Python; regenerar pisa lo pulido a mano en GDevelop.
- **Opciones:** (a) el generador es la fuente: nada se pule a mano en el tilemap (decoración sí, en capa propia no regenerada); (b) tras la primera generación, el editor es la fuente y el generador queda solo para mapas nuevos; (c) generador solo como esqueleto.
- **Recomendada:** (b) con regla escrita: un mapa se genera una vez; después se edita en GDevelop y `val/mapa.py` lo comprueba.
- **Estado:** aceptada (14-dic-2026): los mapas existentes y pulidos tienen como fuente el editor de GDevelop. Los generadores solo crean mapas nuevos y nunca sobrescriben una escena existente (fase 31: `nuevo_mapa.py` se niega).

## ADR-022 — Partir `Sis_Inventario` (25 KB, un bloque)
- **Propuesta:** no tocar ahora. Hacerlo solo cuando haya (1) medición, (2) pruebas de UI en `sim.js` y (3) una razón de producto (rotar objetos, dividir pilas) que lo exija. Entonces, partir en bloques por responsabilidad dentro del mismo externo.
- **Riesgo:** alto.
- **Estado:** sustituida por ADR-105 (23-dic-2026). Antes, aceptada (14-dic-2026): no se parte por tamaño.

## ADR-023 — Alcance de misiones, progresión permanente y fabricación para la alfa
- **Contexto:** los tres sistemas no existen (MISSING). Son decisiones de diseño, no técnicas.
- **Recomendación:** definir primero el mínimo para la alfa y diseñarlo como datos (`DatosGame.Misiones`, `Recetas`, `Perfil.Progreso`) con una librería por dominio. El usuario debe decidir qué entra en la alfa (ver `08`, Etapa 4).
- **Estado:** aceptada en principio (14-dic-2026): alcance mínimo funcional para misiones, progresión y fabricación. El alcance concreto de la alfa se fija en `Docs/historico/14_ALCANCE_ALFA.md` (aprobado el 14-dic-2026 con ajustes).

## ADR-024 — Corrección de la persistencia de enemigos y de las pruebas sin motor (aceptado, 14-dic-2026)
- **Contexto:** enemigos muertos reaparecían al volver de otro mapa (causa: borrado mientras se recorre la lista viva de `getObjects`, ver `10`, fase 26). El simulador lo ocultaba porque devolvía una copia filtrada.
- **Decisión:** (a) no se rediseña `lsMapa`: el modelo Id estable + `Muertos`/`Vivos` es correcto; solo se recorre una copia; (b) `sim.js` imita la lista viva del motor y se versiona en `Herramientas/val/` (adelanta ADR-017 solo para el simulador); (c) los destinos de ruta se validan antes de pedirlos al Pathfinding (`RepathFallo` en `DatosGame.Config.IA`).
- **Pendiente de decisión del usuario:** los enemigos de zona vivos al salir siguen sin guardarse (se pierden). Guardarlos exigiría Id estable por zona (`Zona<IDZona>_<n>`), tipo y posición en `Vivos` y recrearlos al volver.
- **Estado:** aceptada (corrección de error dentro de la política existente).



### ADR-025 — Modelo de equipo del robot (aceptada, 14-dic-2026)
- **Contexto:** pedido de 4 piezas + 3 complementos + mochila independiente, sin tocar el arte del jugador.
- **Decisión:** ampliar `DatosGame.Jugador.Equipo` (huecos con `Pos`) y un solo agregador de modificadores `lsRobot.modulos`. Tipo nuevo `complemento` (el `accesorio` ya es de armas). Se conserva el hueco `Armadura` (chaleco con durabilidad) por compatibilidad; no sale en la lista del usuario y puede retirarse en otra fase.
- **Persistencia:** Perfil v3 sin subir versión (aditivo, ADR-019); carga tolerante y `Perfil.Excedente`.
- **No hecho:** efectos especiales, requisitos y peso (campos reservados).


### ADR-026 — Uso rápido por referencias (aceptada, 14-dic-2026)
- **Decisión:** las 3 ranuras guardan solo un ItemId (`Perfil.Rapido`); no contienen objetos. Q cicla, E usa. La cantidad es la de la mochila.
- **Por qué:** una ranura que guardara instancias duplicaría la propiedad y exigiría sincronizar mochila, suelo, venta y muerte.
- **Coste:** una ranura enlaza todos los apilados de ese ItemId (no se elige un objeto concreto) y `Perfil.Rapido` se edita también en expedición (preferencia, no botín).
- **Cambia:** Q ya no repara solo; la reparación automática se retiró (pedido del usuario: selección y uso separados).


### ADR-027 — Chalecos como piezas de Torso; persistencia de enemigos de zona (aceptada, 14-dic-2026)
- **Decisión:** retirar el hueco `Armadura` (decisión del usuario: sin quinto hueco) y tratar el chaleco como pieza de Torso con durabilidad; guardar los enemigos de zona vivos con Id estable.
- **Coste:** chasis y chaleco ya no se combinan; la durabilidad no sobrevive al guardado (como antes).

### Estado de ADR-017..023 (14-dic-2026)
- **Ejecutables sin cambiar el alcance:** ADR-017 (hecho: `Herramientas/val/`, `fases/`, `extraer_js.py`; las fuentes `js/` no se versionan) y ADR-020 (solo convención: unificar `lsRobot.v` a `version` y test de orden; sin mover código; aún no ejecutado).
- **Necesitan tu aprobación:** ADR-018 (política JS), ADR-019 (versión de guardado: ya se aplica de hecho, pide formalizar), ADR-021 (mapas: generador vs editor), ADR-022 (partir Sis_Inventario: aplazada, recomiendo no hacerlo), ADR-023 (alcance de misiones/progresión/fabricación: decisión de diseño).

### ADR-028 — Daño a enemigos centralizado y proyectiles por datos (aceptada, 15-dic-2026, pedida por el usuario)
- **Decisión:** toda fuente de daño a un enemigo suma a `Enemys.Dano.Pendiente` y pone `Dano.Tipo`; el grupo `Sis_Enemigos_DanoRecibido` (inicio de `Sis_Combate_Enemigos`, antes de la muerte) lo aplica una vez por fotograma (vida, número, color, flash, sangre). JS: `lsEnemigos.danar(obj, n, tipo)`. Igual que el jugador (`Player.Dano.Pendiente` → supervivencia.js).
- **Proyectiles:** `DatosGame.Proyectiles.<Id>` {Objeto, Animacion, Velocidad ≤ 1000, Escala, Efecto}; `lsInv.statsArma` los copia a `Stats` (los accesorios pueden modificarlos).
- **Coste:** el daño de la bala se aplica al principio del fotograma siguiente (1 fotograma). Velocidad máxima 1000 (StartingSpeed del comportamiento; subirla exige cambiar el comportamiento en el editor).

### ADR-029 — Idiomas por capa de datos (aceptada, 15-dic-2026, pedida por el usuario: "adaptar el sistema de idiomas de mi otro juego")
- **Decisión:** como en Astraflare (base `es` + capa del idioma activo, solo textos no vacíos), pero la capa es un árbol parcial de `DatosGame` en `DatosGame.Idiomas.Traducciones.<cod>`. `lsIdioma` guarda la base la primera vez y reescribe los textos de `DatosGame` al cambiar: los ~60 lectores actuales (`DatosGame.Textos.*`, `Items.<Id>.Nombre`…) no cambian.
- **Excepción:** `DatosGame` deja de ser de solo lectura para los textos (solo `lsIdioma` los escribe).
- **Persistencia:** `ConfigGame.Idioma` (índice en `Orden`) en ConfigGlobal `Idioma/Indice`, como el resto de opciones (no va en la partida).
- **Coste:** cambiar de idioma solo desde el menú principal (los textos puestos al empezar una escena se refrescan al cambiar de escena). Sin iconos de bandera (Astraflare los tiene): un botón que cicla.

## Rediseño del Santuario (propuestas del 19-dic-2026, plan en `Docs/historico/16`; estado: **propuesta** hasta que el usuario las apruebe)
Decisiones D1–D12 ya resueltas por el usuario (ver `Docs/historico/16` §A). Cada ADR se implementa en su bloque (`Docs/08`, S1–S7), un PR por bloque.

### ADR-030 — `lsStats`: cálculo central de atributos del jugador (hecho en S1, fase 46; pendiente de aprobación formal)
- **Decisión:** `valor(a) = clamp((Base[a] + ΣSuma[a]) × ΠMult[a], Min[a], Max[a])`. Base en `DatosGame.Config.Jugador.Base`. Proveedores = funciones puras `(game, raiz) → {Suma, Mult}`: `lsRobot.stats` (equipo), `lsModulos.stats` (Santuario, S4) y temporales (S2). Los proveedores no llaman a `lsStats`; solo lo llaman los consumidores (Sis_Jugador escribe espejos en `Player.*`, HUD, panel de estadísticas). S1 recalcula una vez por fotograma (lo mismo que ya hacía `salud.js` con la velocidad); la marca "sucio" se añade solo si el profiler lo pide. `clamp` con `Limites` no se usa todavía (`lsRobot` ya acota la velocidad de módulos a 0,5–1,5); se añade con el primer atributo que lo necesite.
- **S1 no cambia el juego:** mismos números que hoy (VelocidadBase 160, Sprint ×1,6, Stamina 100/20/20, 1,2 s, umbral 25, sigilo ×0,5). `FactorMovTratando` sigue en `salud.js` hasta S2 (D12). La integridad sigue escribiéndola solo `salud.js`/`supervivencia.js`.
- **Coste:** los valores base pasan de variables del objeto `Player` a `DatosGame`; las variables del `Player` quedan como espejo (patrón de `Health`).

### ADR-031 — Almacén único con cupos por categoría y migración de las cajas (hecho en S3, fase 48; pendiente de aprobación formal)
- **Decisión:** `Perfil.Alijo` sigue siendo una lista (formato intacto, `Perfil.Version` 3). Categorías por `Tipo` en `Config.Almacen.Categorias`; cupo en celdas por categoría; `General = total − Σ resto`. Una sola comprobación `lsInv.admite` en `meter` y en el soltar de `Sis_Inventario`. Lo que ya excede un cupo se queda; la fabricación y las recompensas que no caben van a `Perfil.Excedente`.
- **Migración de las 2 cajas del Santuario (D5):** sobre copias, sin aplicar cupos, comprobando que el conteo por `ItemId` antes = después; marca `Perfil.Migraciones.CajasSantuario`; idempotente; las instancias se quitan en S3b, tras probarlo en GDevelop.
- **Hecho:** `Config.Almacen` {Categorias por Tipo, Orden, Cupo en celdas, MigrarCajas}; `lsInv` v12 (`categoria cupo usado admite`, `meter(..., sinCupo)`); terminal = `Contenedores.Almacen` (Almacen 1) que abre el mismo alijo que Tab; contadores y aviso de cupo en el panel del alijo. **Decisión tomada al implementar:** la munición es categoría propia en el almacén (D6 se aplica a la fabricación); si prefieres Armas, es cambiar `Categorias.municion`. **Sin filtro por pestañas** todavía (solo contadores): añadirlo es trabajo de UI aparte.

### ADR-032 — Módulos del Santuario con niveles; `lsProgreso` como fachada (hecho en S4, fase 49; pendiente de aprobación formal)
- **Decisión:** `DatosGame.Modulos.<Id>` {Slot, Niveles[{Coste, Requiere, Efectos, Sustituye}]} y `Perfil.Santuario.Modulos.<Id>.Nivel`. Posición fija = instancia `ModuloSlot` con `Id`. `lsModulos` se crea en `Sis_Objetos` (existe en todas las escenas). Efectos admitidos: lista cerrada (`Stat`, `AlmacenCupo`, `AlijoFilas`, `Descuento`, `ExtraccionRapida`, `Estacion`, `MisionesMax`).
- **Compatibilidad (D1):** `lsProgreso.tiene(id)` acepta ids de mejora antigua (poseída o sustituida por un módulo instalado) y `"Modulo:Nivel"`. Los efectos solo se suman desde módulos (nunca doble). `Perfil.Progreso.Mejoras` no se borra; los `Mejora_*` se quitan de `Vende` pero siguen en `Items`.
- **Hecho (S4):** `DatosGame.Modulos` (Almacén, Armería, Depósito de munición, Depósito médico, Reactor, Comunicaciones; precios de las mejoras antiguas conservados), `Perfil.Santuario.Modulos`, `lsModulos` v1, `lsProgreso` v2, `lsInv` v13 (bonus `AlmacenCupo`), `lsStats` v2 (proveedor de módulos). El Ingeniero abre la lista de módulos (`Vendedores.Ingeniero.Modulos`). **Límites:** sin instancias `ModuloSlot` (hay que colocarlas en el editor); sin `Estacion`/`MisionesMax` (S5). Con solo una mejora antigua suelta el nivel que la sustituye arrastra los inferiores (p. ej. solo `Mejora_AccesoMina` → Comunicaciones 3 regala los niveles 1-2); las mejoras se compraban por separado, así que es una bonificación puntual.

### ADR-033 — Servicios del Santuario por datos (S5 hecho en fase 50; S7 pendiente; pendiente de aprobación formal)
- **Decisión:** reparación de chalecos = filas de pago en la lista del Mecánico (`Config.Reparacion`), se retira la reparación automática de `salud.js` (D7). Estaciones de fabricación = módulos (`Taller`, `Laboratorio`). Todas las pantallas usan el panel de lista existente; un NPC nuevo es datos + proveedor de filas. Sin durabilidad de armas.
- **Hecho (S5, fase 50):** módulo `Taller` + `Mesas.Taller {Requiere, Reparar}` (instancia `MesaTrabajo` Id `Taller` en Santuario: moverla en el editor); munición y chaleco ligero se fabrican allí. Reparación de chalecos de pago (`Config.Reparacion.CreditosPorPunto` 0,3; equipado, mochila y alijo) y se quita la reparación automática de `salud.js`. **No hecho:** `Recetas.Categoria`, estación Laboratorio, pestañas por categoría dentro de las mesas.

### ADR-034 — Índice de mapas generado (hecha en la fase 52; bloque S6; amplía ADR-021)
- **Decisión:** `Herramientas/indice_mapas.py` escribe `DatosGame.Mapas.<Id>.Ficha` desde las instancias de la escena, con una `Firma`; `val/mapa.py` falla si no coincide. Presentación (`Peligro`, `Imagen`; nombre y descripción en `Textos`) a mano. Flujo: editar el mapa en GDevelop → cerrar → regenerar.

### ADR-035 — Movimiento: postura, rodar y estado de combate (hecha en la fase 53; bloque S2)
- **Decisión:** agacharse = el sigilo actual (C, `Input.Sigilo`), sin entrada nueva (D8). Rodar (Espacio, `Input.Rodar`) reutiliza el movimiento actual (`SetX/SetY` + `SeparateFromObjects`), no un Tween; velocidad ≤ 600 para no atravesar muros de 32 px a 20 FPS; bloquea disparar, recargar, cambiar arma, interactuar, uso rápido, correr y agacharse; sin invulnerabilidad salvo `Config.Jugador.RodarInmune`. Combate = `lsCombate.tick` con amenazas reales (`IA.Estado`, `Dano.Fuente`) y `TiempoSalida`.
- **Riesgo:** la colisión a velocidad alta solo se valida en GDevelop.

### ADR-036 — Almacén por secciones con cuadrícula propia (APROBADA y hecha en la fase 51; bloques S3c-1 y S3c-2; sustituye en parte a ADR-031/D3)
- **Origen:** el usuario eligió (19-dic-2026) "cuadrícula propia por categoría" en vez de la vista filtrada de la fase 50. Cambia D3 ("una sola cuadrícula con cupos") y la regla "una sola lista, nunca otro inventario por categoría". **Requiere aprobación antes de implementar.**
- **Decisión propuesta:**
  - `Perfil.Alijo` sigue siendo **una lista** (formato intacto), pero cada objeto lleva `Seccion` (Armas, Municion, Medicina, Materiales, General) y su `X,Y` es relativo a **la cuadrícula de esa sección**. Aditivo; `Perfil.Version` sigue en 3.
  - Tamaños por datos: `Config.Almacen.Secciones.<Cat> {Ancho, Alto}` (Armas 6×5, Munición 5×3, Medicina 5×3, Materiales 5×5, General 7×5 = 30/15/15/25/35 celdas, los cupos de hoy). El cupo pasa a ser `Ancho × Alto`. `AlijoFilas` añade filas a General; `AlmacenCupo{Cat:n}` añade `ceil(n/Ancho)` filas a esa sección.
  - Pestañas = secciones (se quita "Todo"). Cada una muestra su cuadrícula. Soltar en una sección solo admite objetos de ella; el clic derecho / mover rápido / compras / loot / fabricación los envía a su sección solos.
  - **Sección cerrada** (sin su módulo): sus objetos van a **General** (`Seccion = "General"`) y se quedan allí al abrir la sección (no se mueven solos). **Materiales abierta desde el principio** (Chatarra y Componentes hacen falta desde la primera expedición); Armas, Munición y Medicina con Armería 1, Depósito de munición 1 y Depósito médico 1 (`Config.Almacen.Desbloqueo`, ya existe).
- **Migración (condición: segura, verificable, idempotente, sin pérdidas):** marca `Perfil.Migraciones.AlijoSecciones`. Sobre copias: cada objeto del alijo recibe su `Seccion` (la suya si está abierta, si no General) y se recoloca con `lsInv.hueco` en esa cuadrícula; lo que no cabe va a `Perfil.Excedente` (política existente, nunca se borra). Comprobación: unidades por `ItemId` antes = después; si no cuadra no se escribe nada y se reintenta. Con la marca no hace nada. Partidas sin `Seccion` se tratan igual (es la misma migración).
- **Consecuencias (revisadas):**
  - `lsInv`: `grid("Alijo", sec)`, `hueco/libre/cabeEn` deben **filtrar por sección** (si no, objetos de dos secciones con las mismas coordenadas se pisan); `usado/cupo/admite` pasan a contar por `Seccion`; `meter(..., "Alijo")` elige la sección del objeto. Subida de versión de `lsInv` y de todos los llamadores de `grid("Alijo")` (carga, inventario, contenedores, comercio, misiones: se auditan con grep antes).
  - `Sis_Inventario`: dibujo por pestaña, reglas de soltar, contadores, doble toque; `Sis_Guardado_Carga`: `Seccion` tolerante y la migración; `lsComercio`, `lsMisiones.entregar`, fabricación: sin cambios si pasan por `meter`.
  - Cambia el balance: hoy la capacidad total es 120 celdas repartidas; con las secciones propuestas queda en 120 (sin ganar ni perder) pero un objeto ya no puede ocupar el hueco de otra categoría.
  - La mochila, la tienda y los contenedores no cambian.
- **Riesgos:** (1) solape por no filtrar la sección al buscar hueco (prueba en `sim.js` con coordenadas iguales en dos secciones); (2) migración que no cabe → `Excedente` (visible, no pierde nada); (3) interfaz táctil con pestañas más grandes; (4) la regla de CLAUDE.md "una sola lista" se reformula como "una lista con `Seccion`".
- **Plan:** **S3c-1** datos + `lsInv` + migración + pruebas (sin cambiar la interfaz: la vista actual sigue usando la sección activa) y **S3c-2** pestañas con cuadrícula propia en `Sis_Inventario`. Un PR cada uno; pruebas en tres niveles; Docs/12 con guardado real.
- **Preguntas para aprobar:** (a) ¿aprobada la propuesta? (b) ¿sección cerrada → General? (c) ¿Materiales abierta desde el principio? (d) ¿tamaños propuestos?

- **Decisiones finales (fase 51):** (a) aprobada; (b) sección sin módulo → sus objetos van a **General**, que siempre está abierta y es la pestaña por defecto al abrir; (c) Materiales abierta desde el inicio (sin `Desbloqueo`; el usuario no lo discutió); (d) tamaños más grandes, todo por datos en `Config.Almacen.Secciones`: Armas 8×5, Munición 6×4, Medicina 6×4, Materiales 8×5, General 10×12 (+`AlijoFilas`). `AlmacenCupo{Cat:n}` = n celdas extra → `ceil(n/Ancho)` filas. **Cambio de balance:** la capacidad total sube (de 120 a 288 celdas). `lsInv` v15; migración `Perfil.Migraciones.AlijoSecciones` (conteo por ItemId, sobrante → `Excedente`, restaura si no cuadra).

- **Fase 53 (ajustes al implementar):** parámetros en `Config.Jugador.Rodar {Velocidad, Duracion, Coste, Recuperacion, Inmune}` (no `RodarInmune`). Rodar no empieza con un tratamiento en curso (en vez de cancelarlo: más seguro). `Config.Combate {TiempoSalida, DistMax, CosteCorrerCombate, CosteCorrerFuera}`: ambos costes valen 20 como hoy; poner `CosteCorrerFuera` a 0 hace gratis correr fuera de combate (decisión de balance del usuario, no aplicada). Amenaza = `Estado.Encombate` (persigue/busca) en vez de leer `IA.Estado`. `lsStats` v3 con capa temporal (tratamiento, combate, `Expedicion.Efectos`).

- **ADR-033 / S7 (fase 54):** panel de lista común dirigido por datos: `Config.UI.Lista` (tema) y `Config.UI.Paneles.<tipo> {Lib, Filas, Vacio}` (proveedor de filas por tipo). Un proveedor nuevo no toca Sis_Inventario. Panel de estadísticas (`lsStats.resumen`) sin punto de entrada: pendiente.

## ADR-037 — Panel de saqueo sin pausa y búsqueda por objeto (aceptado, 19-dic-2026; implementado en la fase 70, pendiente de probar en GDevelop)
- **Contexto:** abrir una caja o un cuerpo abre el inventario, que pausa el juego (escala de tiempo 0). Con pausa, revelar objetos uno a uno sería esperar sin riesgo.
- **Decisión (del usuario):** en expedición el panel de saqueo no pausa el mundo. Se revela un objeto a la vez en orden de cuadrícula (`Busqueda` por objeto, progreso propio); al acabar uno empieza el siguiente; cerrar el panel para la búsqueda sin perder progreso; un desconocido no se recoge ni muestra su identidad. Se quita la cuenta atrás por caja (lupa). Tab y el Santuario siguen con pausa. Búsqueda ≠ recogida del suelo (comparten fórmula de tiempo, no estado).
- **Consecuencias:** Sis_Inventario distingue panel de saqueo (sin pausa, cierra al moverte/rodar/recibir daño/alejarte) de inventario con pausa; Sis_Contenedores abre directamente; `Contenedores.<Tipo>.Busqueda` queda sin efecto. Detalle y política en `Docs/historico/17` §A.

## ADR-038 — IA de enemigos centralizada en `lsIA` (aceptada, 22-dic-2026; P5)
- **Contexto:** ya hay una IA común en JS (ia_enemigos) para todos los enemigos, por datos. Faltan comportamientos (alerta, investigar ruidos, búsqueda, patrulla por puntos, torretas), reparto del trabajo por fotograma y un arreglo de navegación. Causas leídas en el código de GDevelop 5.6.289: `Contenedor` está en `Solidos` pero no es obstáculo de pathfinding (pelea con `SeparateFromObjects`); el suavizado recorta esquinas sin mirar obstáculos; tras un fallo de ruta se sigue la ruta vieja; el A\* se rinde tras 50 × distancia recta en celdas (el aviso `No path was found…`). Detalle en `Docs/20`.
- **Opciones:** (a) partir ia_enemigos en la librería `lsIA` (`defs/percibir/decidir/navegar/ruido`, tabla de comportamientos y de perfiles) con los mismos estados y variables; (b) reescribir la IA por eventos; (c) extensión de navmesh. 
- **Decisión propuesta:** (a). Pathfinding nativo de rejilla (16 px, una sola configuración) tras corregir obstáculos y separación (F1). La IA decide el ataque (`IA.Ataca`); daño, hitbox y proyectiles no cambian (ADR-028). Estado de la IA sin guardar, como hoy. Fases F0–F5 de `Docs/20` §6, una por PR; F2 es refactor puro.
- **Decidido por el usuario (22-dic):** separación solo contra `Colisiones` y cajas como obstáculos; `PuntoPatrulla` como objeto marcador; escena `Prueba_IA` dentro del proyecto; todas las fases de una vez.
- **Estado:** aceptada e implementada (fases 97-98, `Docs/20` §0). Sin probar en GDevelop.

## ADR-039 — Navegación por tamaño real en `lsNav` (aceptada en lo aditivo, 22-dic-2026)
- **Contexto:** el Pathfinding prueba la caja del fotograma, no el cuerpo: tras la fase 97 varios enemigos no pasaban por huecos de un tile (causas en `Docs/21` §2).
- **Decisión:** `lsNav` (obstáculos, rutas, movimiento, separación) aparte de `lsIA` v2 (percepción y comportamiento). La huella se calcula sola de la máscara × escala y se aplica a cada instancia: rejilla con `setGridOffset` y los 4 márgenes exactos con la función interna `_searchContext.setObjectSize` (**elegido por el usuario**, 22-dic); si no existe, vuelve solo a `setExtraBorder`. Sin configuración global ni por enemigo.
- **Coste asumido:** al actualizar GDevelop, mirar la consola con `Debug.IA` (desde la fase 106 ya no hay `Prueba_IA`) (`Docs/21` §3).
- **Descartado:** encoger obstáculos, quitar colisiones, A\* propio.
- **Estado:** implementada (fases 99-101). El usuario confirmó en GDevelop que los enemigos pasan por huecos pequeños (22-dic).

## ADR-040 — Armas y equipo con un dueño cualquiera: `lsArmas` y `lsRobot` (aceptada, 22-dic-2026)
- **Contexto:** sostener y disparar un arma eran eventos atados a `Player`; un enemigo con arma habría obligado a copiarlos. El usuario pidió una base común, sin duplicar.
- **Decisión:** `lsArmas` (Sis_Armas) sostiene, apunta, balancea, da retroceso y dispara para cualquier objeto. El jugador solo le pasa su ratón y su cargador; `Sis_Enemigos_AtaqueArma` le pasa el objetivo de `lsIA` y el arma de `Enemigos.<X>.Equipo`. Mismos datos (`Armas`, `Proyectiles`, `Feedback`) y mismo objeto `Bala` (`Bala.Enemigo` = nombre de quien dispara, "" = jugador). `lsRobot` v8 calcula piezas, armadura y barra de cualquier equipo.
- **Descartado:** un objeto de bala propio para enemigos (dos sistemas de impacto) y mover el jugador a la IA (no comparten entrada).
- **Después (fase 106):** el usuario pidió quitar `SkornTirador` y `SkornTorreta`; con ellos se fue `ProyectilEnemigo`.
- **Estado:** implementada (fase 103). Sin probar en GDevelop.

## ADR-041 — Datos de enemigos por categorías (pedida por el usuario, 22-dic-2026)
- **Contexto:** `Basico` mezclaba 17 campos y cada fase añadía ramas sueltas (`Dano`, `Efectos`, `Arma`…).
- **Decisión:** `Enemigos.<X>` = `Config, Stats, Equipo, Combate, IA, Loot, VFX` (`Docs/22` §2). `Equipo` usa los huecos del jugador. El botín sale de `Loot` y de lo que lleva puesto; su munición solo existe como botín.
- **Migración:** un solo guion convierte datos y lectores; sin capa de compatibilidad (los datos de enemigos no se guardan). `val/enemigos.py` rechaza la forma vieja.
- **Estado:** implementada (fase 108). Sin probar en GDevelop.

## ADR-042 — El choque de las balas se mira por tramo (aceptada en lo aditivo, 22-dic-2026)
- **Contexto:** `CollisionNP` una vez por fotograma dejaba que balas rápidas se saltaran cuerpos y esquinas, y las balas perforantes herían varias veces al mismo.
- **Decisión:** se conservan `Bala`, `AdvancedProjectile` y `lsArmas.disparar`; `lsArmas.balas` recorre el tramo entre dos posiciones contra los sólidos del Pathfinding (`lsNav.recta`) y las máscaras. Sustituye a los eventos de choque.
- **Descartado:** subpasos o bajar la velocidad (no arreglan los FPS bajos); otro objeto de bala.
- **Estado:** implementada (fase 107). Sin probar en GDevelop.

## ADR-043 — Efectos y sonido con una sola puerta: `lsFx` y `lsSonido` v2 (pedida por el usuario, 22-dic-2026)
- **Contexto:** cuatro caminos distintos para crear efectos y solo el disparo del enemigo miraba la distancia.
- **Decisión:** `DatosGame.VFX` + `lsFx` para jugador, enemigos, jefes, armas, explosiones y ambiente, con tope y distancia; `lsSonido` con posición y sin repetición. Un efecto lleva su sonido y su temblor.
- **Estado:** implementada (fase 109). Sin probar en GDevelop.

## ADR-044 — Combate a distancia dentro de `persigue` (22-dic-2026)
- **Decisión:** sin estados nuevos en `IA.Estado` (los leen otros sistemas): `lsIA.tirador` lleva fases internas y prueba puntos de la rejilla de `lsNav`; `IA.Tactica` da el carácter. Una búsqueda por fotograma entre todos.
- **Descartado:** marcadores de cobertura a mano (trabajo por mapa) y mallas de cobertura precalculadas.
- **Estado:** implementada (fase 110). Sin probar en GDevelop.

## ADR-045 — Variables de instancia de los enemigos por estructuras (pedida por el usuario, 22-dic-2026)
- **Decisión:** `Colocacion, Identificacion, Stats, Ataque, Dano, Estado, IA` (`Docs/23` §6). En el mapa solo se edita `Colocacion`. Un guion convierte objetos, instancias, eventos y JS a la vez.
- **Límite:** GDevelop sustituye la estructura entera al cambiar un campo en una instancia; por eso `Colocacion` lleva siempre sus cuatro campos y `val/mapa.py` lo comprueba.
- **Estado:** implementada (fase 111). Sin probar en GDevelop.

## ADR-046 — Restos de un robot como panel de equipo (pedida por el usuario, 22-dic-2026)
- **Decisión:** el mismo panel del inventario pinta las casillas del cuerpo con los huecos de `Enemigos.<X>.Equipo` y las posiciones de `Jugador.Equipo`; no hay una interfaz aparte. Lo que se rompe se enseña destruido en vez de desaparecer. Un robot lleva un arma (el usuario lo pidió): `RobotAsalto` pierde la segunda; el código sigue admitiendo `Arma2`.
- **Estado:** implementada (fase 112). Sin probar en GDevelop.

## ADR-047 — Muerte por fases, con un estado «caído» que se puede deshacer (pedida por el usuario, 22-dic-2026)
- **Decisión:** `EstadosGame.Muerte` 0-4 en cuatro grupos; la expedición se cierra en la 2, no al caer. `Config.Muerte.Caido` = 0 deja el juego como estaba. Revivir es una petición (`Player.Estado.Revivir`), la haga quien la haga.
- **Descartado:** muerte por jugador para multijugador: no hay red todavía (sigue siendo una variable de escena).
- **Estado:** implementada (fase 113). Sin probar en GDevelop.

## ADR-048 — Puntos de aparición al azar (pedida por el usuario, 22-dic-2026)
- **Decisión:** objeto marcador `PuntoAparicion`; el ángulo de la instancia dice hacia dónde entra. Solo en el primer mapa de una expedición; los portales no cambian.
- **Estado:** implementada (fase 114). Sin probar en GDevelop.

## ADR-049 — Una sola dueña de la cámara: `lsCamara` (pedida por el usuario, 22-dic-2026)
- **Contexto:** la movían cuatro sitios (extensión `SmoothCamera`, evento de arranque, JS del inventario, tween de la muerte) y cada uno devolvía el zoom a su manera.
- **Decisión:** datos en `Config.Camara`; los demás piden un foco. Se borra la extensión `SmoothCamera`: estaba a 0,99 (sin suavizado apreciable) y dos dueños se pisarían.
- **Descartado:** cámara por jugador o pantalla partida (no hace falta en un jugador).
- **Estado:** implementada (fase 115). Sin probar en GDevelop.

## ADR-050 — Cinemáticas por datos: `lsCine` (pedida por el usuario, 22-dic-2026)
- **Decisión:** lista de pasos en `DatosGame.Cinematicas`. El jugador anda porque la cinemática escribe en `Input`: usa el movimiento, las animaciones y las colisiones de siempre. No congela a los enemigos; con `Bloquea` el jugador no recibe daño.
- **Descartado:** línea de tiempo con curvas y editor propio; mover al jugador por coordenadas (atravesaría muros).
- **Estado:** implementada (fase 115). Sin probar en GDevelop.

## ADR-051 — El jugador no se coloca en las escenas (pedida por el usuario, 22-dic-2026)
- **Decisión:** ninguna escena tiene instancias de `Player` ni `Arma`; un bloque de `Sis_Objetos` lo crea en el primer `PuntoAparicion` y `lsArmas` crea su arma. `val/mapa.py` falla si una escena los tiene o no tiene punto.
- **Estado:** implementada (fase 116). Sin probar en GDevelop.

## ADR-052 — General guarda todo; las demás secciones, solo lo suyo (pedida por el usuario, 22-dic-2026)
- **Contexto:** al ampliar la sección de armas, General dejaba de aceptarlas y con Armas llena no se podía guardar nada.
- **Decisión:** el sitio libre es el único límite. Ordenar reparte lo de General a su sección mientras quepa y ordena todas. Si algo no cabe se queda donde estaba.
- **Estado:** implementada (fase 117). Cambia ADR-031/036 (cupos por categoría). Sin probar en GDevelop.

## ADR-053 — Comparar como ficha con iconos y casillas más pequeñas (pedida por el usuario, 22-dic-2026)
- **Decisión:** `lsRobot.comparar` da filas con el valor de cada objeto y su diferencia; verde = mejora, rojo = empeora. En `Config.UI.Comparar.MenosEsMejor` (peso, ruido, dispersión, recarga, cadencia) bajar es mejorar. Casilla de 40 a 36 px y líneas propias.
- **Estado:** implementada (fase 118). Sin probar en GDevelop.

## ADR-054 — Menús y opciones por datos: `lsMenu` y `lsOpciones` (pedida por el usuario, 22-dic-2026)
- **Contexto:** el menú principal y el de pausa eran dos copias de los mismos eventos, con botones de texto, esperas y tweens; cada opción tenía sus eventos y se guardaba solo al pulsar Atrás. Crear una partida iba a una escena «Base» que ya no existe.
- **Decisión:** una librería dibuja y maneja los dos menús desde `Menus.Data`; otra lleva las opciones desde `DatosGame.Config.Opciones` y guarda al cambiar. Mismas claves de guardado: las partidas y opciones de antes valen.
- **Descartado:** extensiones de botones o sliders (se retiran `PanelSpriteSlider` y `SpriteToggleSwitch`); menú por objetos en el editor (dos sitios que mantener).
- **Estado:** implementada (fase 119). Sin probar en GDevelop.

## ADR-055 — Un solo gestor de sonido por datos: `lsSonido` v3 (pedida por el usuario, 22-dic-2026)
- **Contexto:** 12 eventos usaban `PlaySound` con el archivo escrito a mano y sin forma de pararlos: al saltar el logo su sonido seguía hasta el final.
- **Decisión:** `Sis_Sonido` lleva todos los sonidos por nombre, con grupos (cada uno su volumen en Opciones), música y ambiente por escena, fundidos y parada. Los eventos solo piden nombres por `Temporal.Sonido.Tocar/Parar`. `stopSoundsOnStartup` se apaga en las escenas para poder fundir. `val/datos.py` falla si un evento usa `PlaySound`.
- **Descartado:** usar canales de GDevelop desde eventos (otro sitio que mantener) y una extensión.
- **Ampliada (23-dic, fases 178-180):** versiones que no se repiten seguidas, prioridad y tope de sonidos a la vez, voz por familia de enemigo (`Config.Voces`; una misma voz con otro `Tono` vale para varios) y un bucle de tensión en combate y al extraer. Las versiones son archivos hechos con `sonidos.py`, no filtros en marcha: GDevelop no los tiene.
- **Estado:** implementada (fase 121). Sin probar en GDevelop.

## ADR-056 — El efecto de tele es una transición más (pedida por el usuario, 22-dic-2026)
- **Contexto:** la nieve del arranque vivía en eventos y tweens propios del menú; solo salía ahí y dejaba ver el menú detrás.
- **Decisión:** estilo `tele` en `DatosGame.Transiciones` y una capa `Transicion` arriba del todo con el efecto CRT. Gris que tapa + grano, y los dos bajan a la vez. Qué transición se usa por escena de destino: `ConfigGame.Transicion.PorDestino`.
- **Estado:** implementada (fase 122). Sin probar en GDevelop.

## ADR-057 — Estamina dibujada por código, recarga en el jugador y limpieza (pedida por el usuario, 22-dic-2026)
- **Decisión:** la barra de estamina se dibuja como la de integridad y se retira la extensión que solo usaba ella. La recarga la enseña `lsArmas.sostener` con el arma y una barra sobre la cabeza. Los guiones de fases ya aplicados salen del repositorio (historial de git) y los recursos se ordenan por tipo.
- **Estado:** implementada (fases 123-125). Sin probar en GDevelop.

## ADR-058 — Un nivel se dibuja con tiles y sus muros 3D se levantan solos: `lsNivel` (pedida por el usuario, 22-dic-2026)
- **Contexto:** el usuario quiere mapas estilo backrooms en 3D, hechos con tiles, sin parpadeos al dar transparencia. Un tween de opacidad en un tilemap lo reconstruye entero en cada fotograma.
- **Decisión:** 32 tiles por tema en un orden fijo; al empezar, `lsNivel` convierte los tiles de `Colisiones` en cubos `Muro3D` según `DatosGame.Temas`. La colisión y el pathfinding siguen siendo los del tilemap. Los tweens de opacidad de tilemaps se cambian por un cambio único.
- **Descartado:** colocar cubos a mano en el editor (dos dibujos que mantener) y un juego entero en 3D (habría que rehacer movimiento, balas e IA).
- **Estado:** retirada en la fase 129 (el usuario prefiere 2D); la sustituye ADR-062.

## ADR-059 — Luz 2D solo en los niveles con tema (pedida por el usuario, 22-dic-2026)
- **Contexto:** la fase 43 quitó la capa `Lighting` porque los tilemaps parpadeaban. Con un objeto 3D en el proyecto el motor dibuja capa por capa.
- **Decisión:** `Lighting` vuelve solo en los niveles con `Tema`, creada por datos y con un interruptor (`Temas.<T>.Ambiente` = ""). Gasolinera, Mina y Santuario siguen sin luz.
- **Descartado:** luces 3D (no iluminan lo 2D: suelo y robots se quedarían igual).
- **Estado:** sustituida por ADR-062 (fase 129): la luz vuelve a todas las escenas jugables.

## ADR-060 — Niveles laberínticos por semilla y zonas de botín (pedida por el usuario, 22-dic-2026)
- **Decisión:** `backrooms.py` genera el plano desde unos pocos datos y `nuevo_mapa.py` lo da de alta entero. Es un punto de partida que luego se edita en GDevelop (ADR-021), no un mapa distinto en cada partida. El botín por zona es una variable de `ZonaTrigger` y una tabla en `DatosGame.ZonasBotin`.
- **Estado:** implementada (fase 127). Sin probar en GDevelop.

## ADR-061 — HUD en bloques y por datos (pedida por el usuario, 22-dic-2026)
- **Decisión:** `DatosGame.Config.HUD` lleva fondos, etiquetas y el arma; se retira el dibujo `PanelArma`. Las barras existentes solo cambian de sitio.
- **Estado:** implementada (fase 128). Sin probar en GDevelop.

## ADR-062 — Niveles 2D con luz y sombras: `lsNivel` v2 (pedida por el usuario, 22-dic-2026)
- **Contexto:** el usuario quiere los niveles completamente en 2D, con luces y tilemaps, sin parpadeos y con el orden Z correcto, y el Santuario iluminado. La causa del parpadeo se encontró en Pixi: el dibujante de tilemaps hereda el modo de mezcla de las luces.
- **Decisión:** fuera los cubos 3D. El muro se lee por su cara y su sombra, dibujadas en los tiles. `lsNivel` corrige el modo de mezcla al arrancar y pone tiras invisibles con «Obstáculo de luz» en el borde de los muros. Capas `Lighting` y `Avisos` y un orden Z fijo en todas las escenas jugables, comprobados por `val/datos.py`. Gasolinera, Mina, `Traspasables` y `Sis_Mundo_Comun` se borran.
- **Descartado:** seguir con el objeto 3D escondido como truco (no siempre bastaba) y un obstáculo de luz por tile (unos 3000 por nivel).
- **Riesgo:** el arreglo toca una pieza interna del motor (`renderer.plugins.tilemap`). Si cambia, solo se pierde el arreglo; las luces se apagan con un dato.
- **Estado:** implementada (fase 129). El fallo y el arreglo, comprobados con Pixi 7.4.2 fuera de GDevelop; sin probar en GDevelop.

## ADR-063 — Puertas por datos y cómo las pasa cada enemigo: `lsPuertas` (pedida por el usuario, 22-dic-2026)
- **Decisión:** un solo objeto `Puerta`; el tipo es el nombre de su animación y sus datos están en `DatosGame.Puertas`. Es un obstáculo de pathfinding que se quita al abrirse. `Enemigos.<X>.IA.Puertas` dice si la abre, la rompe o la trata como un muro; solo mientras ese enemigo pide ruta, las que sabe pasar no le cuentan.
- **Descartado:** un objeto por tipo de puerta (cada tipo obligaría a tocar eventos) y una segunda rejilla de navegación por clase de enemigo.
- **Estado:** implementada (fase 130). Comprobada en el laboratorio sin motor; sin probar en GDevelop.

## ADR-064 — Mensajes por canales, aparte del prompt: `lsMensajes` (pedida por el usuario, 22-dic-2026)
- **Contexto:** los avisos se colaban en el prompt de interacción con más prioridad que él: por eso no se podía cerrar una puerta recién abierta, y el nombre de una zona salía donde las teclas.
- **Decisión:** el prompt solo dice qué se puede hacer. Lo que sale un momento va por canales de `Config.Mensajes`, cada uno con su sitio y su aspecto. `lsInv.aviso` no cambia para quien lo llama.
- **Estado:** implementada (fase 131). Sin probar en GDevelop.

## ADR-065 — Interiores en la misma escena: `lsInterior` (pedida por el usuario, 22-dic-2026)
- **Decisión:** un interior es una `ZonaTrigger` con `Interior`. Lo de fuera se tapa con cuatro rectángulos en la capa `Avisos` y la cámara va con un foco de `lsCamara` por debajo de los del inventario, la muerte y las cinemáticas.
- **Descartado:** una escena por interior (cambio de escena, estado que guardar) y ocultar objetos uno a uno (caro, y cada objeto nuevo habría que añadirlo).
- **Límite:** rectángulos. Una estructura en L necesitaría unir zonas.
- **Estado:** implementada (fase 131). Sin probar en GDevelop.

## ADR-066 — Patrullas en grupo que se reponen: `lsPatrullas` (pedida por el usuario, 22-dic-2026)
- **Decisión:** un repartidor por mapa saca grupos (`Encuentros`) en rutas (`PuntoPatrulla`) y los repone. El grupo comparte el punto al que va; cada uno sigue con la IA de siempre, así que un grupo se rompe y se rehace solo. Los vivos se guardan con el mapa por su Id, como el resto.
- **Descartado:** un jefe de grupo al que siguen los demás (si muere, hay que elegir otro) y formaciones fijas (no caben por puertas y pasillos).
- **Estado:** implementada (fase 131). Comprobada sin motor en los dos niveles reales; sin probar en GDevelop.

## ADR-067 — Mapas sin fin: `lsBucle` (pedida por el usuario, 22-dic-2026)
- **Contexto:** el usuario quiere que los niveles parezcan infinitos: que sus lados se conecten y se pueda andar siempre en la misma dirección.
- **Decisión:** el plano se cierra sobre sí mismo (como un rollo) y lo que se mueve es el mundo, no el jugador: cada 0,25 s, lo que queda a más de media vuelta pasa al otro lado. Media vuelta son 1150 px o más, bastante más de lo que enseña la pantalla, así que no se ve nunca. De los tilemaps hay copias alrededor. El generador hace los bordes a juego y `val/mapa.py` lo comprueba.
- **Descartado:** teletransportar al jugador (salta la cámara, las balas, los enemigos que le siguen y, en red, los demás jugadores); generar trozos nuevos sin parar (nada de volver a un sitio, el botín y las patrullas pierden su lugar, y no se podría editar a mano en GDevelop).
- **Coste:** tilemaps repetidos (3 × 3 los muros, 2 × 2 el resto) y un repaso de posiciones cuatro veces por segundo.
- **Límite:** las coordenadas crecen. Un punto fijo del mapa se lee con `cerca()`.
- **Estado:** implementada (fase 132). Comprobada sin motor (patrullas y persecuciones de varias vueltas, varias semillas); sin probar en GDevelop.

## ADR-068 — Datos de diseño leídos una vez: `lsDatos` (fase 132, 22-dic-2026)
- **Contexto:** unas 74 copias de ramas de `DatosGame` por fotograma (unos 30 KB) solo para leerlas.
- **Decisión:** una copia compartida por rama, creada la primera vez que se pide. Quedan unas 20 copias (6,5 KB), que son de estado, no de datos.
- **Riesgo:** si alguien escribe en la copia, lo ven todos. `sim.js` las congela: escribir en una hace fallar la prueba.
- **Estado:** implementada. Medido sin motor.

## ADR-069 — Más de un jugador: `lsJugador` (fase 132, 22-dic-2026)
- **Decisión:** el objeto `Player` es siempre el de esta pantalla; un jugador remoto será **otro objeto** (`JugadorRemoto`) con las mismas variables. Los más de cien usos de `Player` en eventos, cámara, HUD e inventario siguen siendo correctos sin tocarlos. Las reglas que valen para cualquiera preguntan a `lsJugador`: a quién ve y ataca cada enemigo, dónde nacen las patrullas, qué zona se dispara, si una puerta puede cerrarse.
- **Descartado:** varias instancias de `Player` (cada evento que lo nombra actuaría sobre todos a la vez).
- **Estado:** implementada la parte de reglas; no hay red. Lo que falta: `Docs/29` §3.

## ADR-070 — Un enemigo que vuelve a su sitio no está sordo (pedida por el usuario, 22-dic-2026)
- **Contexto:** al volver ignoraba al jugador a propósito, para que no se quedara enganchado en el borde de su `Correa`. Resultado: daba la espalda con el jugador pegado.
- **Decisión:** quien ya no está en guardia nota al jugador en todas direcciones a `Config.IA.Reengancha` px, y la `Correa` solo lo retira si no lo ve y no está herido. Las granadas usan `lsExplosivos` (las mismas del jugador) y solo salen contra alguien a cubierto.
- **Estado:** implementada (fase 133). Comprobada en el laboratorio sin motor; sin probar en GDevelop.

## ADR-071 — Precisión al apuntar con el `Spread` que ya había (pedida por el usuario, 22-dic-2026)
- **Decisión:** `Stats.Spread` pasa a ser el error sin apuntar también en las armas de un tiro (en ellas no hacía nada), y así los accesorios que lo bajan sirven. `Config.Punteria` dice cuánto queda al apuntar, moverse o disparar seguido.
- **Descartado:** un dato de precisión nuevo por arma (dos números para lo mismo).
- **Estado:** implementada (fase 134). Sin probar en GDevelop ni en un móvil.

## ADR-072 — Lo que tapa la vista sale de los tiles: `lsVision` (pedida por el usuario, 22-dic-2026)
- **Decisión:** la parte alta de una columna o un árbol es un sprite que el juego pone sobre su tile, solo para los que se ven en pantalla, y que se reutiliza. Un solo bloque decide transparencia, orden y siluetas. La silueta es un efecto del propio enemigo, que pasa a la capa `Avisos`.
- **Descartado:** dibujar lo alto en otro tilemap (no se puede hacer transparente una sola columna, y cambiar su opacidad lo reconstruye entero); un objeto por árbol colocado a mano (hay que repetirlo en cada nivel y se desencaja del tile).
- **Límite:** el orden es por objeto, no por la Y de cada uno: con alguien delante y alguien detrás a la vez, se ven los dos.
- **Estado:** implementada (fase 135). Sin probar en GDevelop.

## ADR-073 — Salas con versiones elegidas por semilla (aprobada por el usuario, 22-dic-2026)
- **Decisión:** `lsNivel` escribe en los tilemaps la versión de cada sala antes de poner sombras, luces y copias del mapa sin fin. La elección sale de la semilla de la expedición, el nivel y el sitio de la sala; no se guarda nada más.
- **Estado:** implementada (fase 136); el cambio durante la partida queda fuera. Sin probar en GDevelop.

## ADR-074 — Un solo dueño del cursor y la mira telescópica como dato del arma (pedida por el usuario, 22-dic-2026)
- **Decisión:** un bloque de `Sis_UI_HUD` decide cada fotograma si se ve el cursor según `Pausa`, `UIAbierta` y `Tactil`. La mira es `Armas.<X>.Telescopica`; la dibuja `lsArmas` en la capa `Interfaz` y `lsCamara` usa su adelanto.
- **Descartado:** mostrar y ocultar el cursor en cada panel (se olvida en el siguiente); alejar el zoom con el franco (los tiles se ven pequeños y se pierde la nitidez); un accesorio de mira (se puede añadir luego: hoy el arma ya la trae).
- **Estado:** implementada (fase 137). Sin probar en GDevelop.

## ADR-075 — Los mapas se comparan entre sí en `val/datos.py` (22-dic-2026)
- **Decisión:** como GDevelop copia capas, variables y tilemaps en cada escena, el validador exige que todos los mapas las tengan iguales. `sim.js` prueba el centro de expediciones con dos mapas conocidos y ya no falla al añadir otros.
- **Estado:** implementada (fase 137). Los límites que quedan están en `Docs/26` §9.

## ADR-076 — Marcas de combate en una librería propia: `lsMarcas` (pedida por el usuario, 22-dic-2026)
- **Decisión:** quien hace el daño deja su origen en `Player.lsGolpeDe` y solo se dibuja si el golpe entra. El acierto se cuelga de `lsEnemigos.danar`, por donde solo pasa el daño del jugador; la muerte, de la cuenta de `Expedicion.Stats.Kills`.
- **Descartado:** marcar en cada arma (se olvida en la siguiente).
- **Límite:** en un cuerpo a cuerpo con varios enemigos iguales encima, señala al más cercano.
- **Estado:** implementada (fase 138). Sin probar en GDevelop.
- **Ampliada (23-dic, fase 182, P4.1):** `lsMarcas` pinta encima de cada enemigo que ves por qué te busca (`c.motivo` de `lsIA`). Solo si lo tienes a la vista: detrás de un muro se le oye, no se le ve. La llamada a otros deja de ser instantánea (`Config.IA.AvisoTarda`) para que matarlo o aturdirlo a tiempo sirva de algo; y los robots apuntan antes de cada ráfaga dentro de su pausa, así que solo se retrasa el primer tiro.

## ADR-077 — Los niveles se descubren y se fijan por datos (pedida por el usuario, 22-dic-2026)
- **Decisión:** `Perfil.Mapas` guarda solo cómo se conoce cada mapa; que quede abierto lo dicen los datos (`Fija`, `Salidas`, `Desbloquea`), así que cambiar un dato vale también para partidas ya empezadas. Descubrir se guarda al llegar, no al extraer. Cambio aditivo: `Perfil.Version` sigue en 3.
- **Descartado:** guardar «desbloqueado» en el perfil; un sistema de categorías nuevo (el panel de lista ya tenía pestañas).
- **Estado:** implementada (fase 139). Sin probar en GDevelop.

## ADR-078 — Maniobras de los enemigos como datos opcionales de `lsIA` (pedida por el usuario, 22-dic-2026)
- **Decisión:** zigzag, esquivar, rodear y huir son funciones comunes que se activan con un dato del enemigo. No hay estados nuevos: se usan dentro de «persigue». El salto sube un momento la aceleración del Pathfinding, porque con la normal (400 px/s²) nadie se aparta de una bala a 1000 px/s.
- **Descartado:** un perfil por enemigo (copiaría la lógica); un planificador de grupo (el reparto por turnos basta).
- **Estado:** implementada (fase 140). Medida en el laboratorio sin motor; sin probar en GDevelop.

## ADR-079 — Un arma es solo datos, y un accesorio puede cambiarlo todo (pedida por el usuario, 22-dic-2026)
- **Decisión:** `Config.ArmaBase` da los valores que falten, `Dibujo` comparte sprite y `Pon` cambia textos (tipo de disparo, proyectil). Aturdir y crítico son stats del arma, así que «Sobrecarga» es un accesorio más y no un sistema aparte. Las semiautomáticas disparan al apretar, no al soltar.
- **Descartado:** un sistema propio de Sobrecarga con su barra; código por arma.
- **Balance que cambió:** SB24 20 → 10 de daño y Rifle 15 → 20 (la SB24 ganaba a todo).
- **Estado:** implementada (fase 141). Sin probar en GDevelop.

## ADR-080 — El kit inicial se renueva al extraer y no vale nada (pedida por el usuario, 22-dic-2026)
> Cambiada por ADR-126: ahora se repone una vez por expedición, aunque mueras, y lo del kit se puede vender una vez extraído.
- **Decisión:** la marca va en el objeto (`Estado.Kit`), no en una lista aparte: así sobrevive a tirarlo, guardarlo o cargar la partida. Cambio aditivo: `Perfil.Version` sigue en 3.
- **Consecuencia:** quien muere con el kit no puede pedir otro hasta extraer.
- **Estado:** implementada (fase 142). Sin probar en GDevelop.

## ADR-081 — Las misiones escuchan sucesos (pedida por el usuario, 22-dic-2026)
- **Decisión:** `lsMisiones.evento(tipo, datos)` compara los filtros del objetivo con los datos, sin conocer ningún tipo. Los eventos en mapas son acciones con nombre y se atan a un objetivo, no a un guion. El objeto `Vendedor` pasa a ser global para poder ponerlo en cualquier mapa.
- **Descartado:** un motor de guiones con ramas (aún no hay ninguna misión que lo pida); eventos de GDevelop por misión.
- **De paso:** al volver a un mapa con jefe se creaba además una copia normal suya; ahora solo vuelve el jefe.
- **Estado:** implementada (fase 143). Sin probar en GDevelop.

## ADR-082 — El botín suelto se reparte por código al entrar (pedida por el usuario, 22-dic-2026)
- **Decisión:** los sitios salen de los tiles (mesas y suelo libre de cada zona), así que vale para cualquier mapa y para las salas que cambian sin colocar nada a mano. Tras repartirlo usa el guardado del suelo que ya había.
- **Descartado:** un objeto «punto de botín» en cada mesa.
- **Estado:** implementada (fase 144). Sin probar en GDevelop.

## ADR-083 — Iconos provisionales generados (pedida por el usuario, 22-dic-2026)
- **Decisión:** `Herramientas/iconos.py` da un PNG propio a cada objeto; el definitivo se pinta encima sin tocar el proyecto. El inventario ya no enseña el nombre corto cuando hay icono: se lee en la ficha (ratón encima).
- **Estado:** implementada (fase 145). Sin probar en GDevelop.

## ADR-084 — Lo comprado no se vende hasta extraerlo (pedida por el usuario, 22-dic-2026)
- **Decisión:** marca en el objeto (`Estado.Comprado`), igual que la del kit y con el mismo código. Se quita al extraer. Lo fabricado con material marcado hereda la marca, para que fabricar no la limpie.
- **Límite:** las balas compradas la pierden dentro de un arma encontrada (seguir cada bala no compensa).
- **Estado:** implementada (fase 146). Sin probar en GDevelop.

## ADR-085 — Un solo selector para todo lo que se usa, y el clic derecho recoge (pedida por el usuario, 22-dic-2026)
- **Decisión:** las puertas entran en el selector de cajas, cuerpos y suelo; manda lo señalado. El clic derecho (o un toque) usa lo señalado y no empieza a apuntar hasta soltarlo.
- **Cambia:** el clic izquierdo ya no recoge (disparaba y recogía a la vez); andar no corta la recogida.
- **Estado:** implementada (fase 147). Sin probar en GDevelop.

## ADR-086 — Rayo del botín y botín decidido al morir (pedida por el usuario, 22-dic-2026)
- **Decisión:** el rayo se dibuja con Shape Painter encima de la luz y usa las luces de `lsNivel`. El botín del cuerpo se tira al morir el enemigo.
- **Descartado:** un sprite o partículas por objeto (más instancias, y el color y el alto ya son datos).
- **Estado:** implementada (fase 148). Sin probar en GDevelop.

## ADR-087 — El sitio de cada objeto es un dato (pedida por el usuario, 22-dic-2026)
- **Decisión:** el tema dice qué tiles son cada mueble y el objeto dice en qué muebles puede estar. Sustituye a `Temas.<T>.Mesas` y a `Suelto.Mesa` (una proporción sin relación con el objeto).
- **Descartado:** un punto de botín por mueble colocado a mano (no vale para las salas que cambian).
- **Estado:** implementada (fase 149). Sin probar en GDevelop.

## ADR-088 — Planos como requisito de receta (pedida por el usuario, 22-dic-2026)
- **Decisión:** un plano es un objeto y un requisito más de `lsProgreso.tiene`; no hay sistema nuevo. Se aprende solo en el Santuario, así que perderlo en la expedición es un riesgo. `Perfil.Planos` es aditivo: `Perfil.Version` sigue en 3.
- **Estado:** implementada (fase 150). Sin probar en GDevelop.

## ADR-089 — Salidas por tipos y un registro común de lo que se usa (pedida por el usuario, 22-dic-2026)
- **Decisión:** una salida es un punto con un tipo, y un tipo es una lista de condiciones en datos. Lo que se usa con F se apunta en `runtimeScene.lsFuentes`; decide un solo selector.
- **Descartado:** un objeto o un evento por clase de salida (cinco copias de la misma cuenta atrás).
- **Regla:** cada nivel conserva una salida libre.
- **Estado:** implementada (fase 151). Sin probar en GDevelop.

## ADR-090 — Llaves como objetos que se gastan (pedida por el usuario, 22-dic-2026)
- **Decisión:** la llave es un objeto normal y la puerta dice cuál quiere. Se gasta, y la puerta queda abierta esa expedición.
- **Descartado:** llaves permanentes (la sala dejaría de ser una apuesta) y que los robots abran esas puertas.
- **Estado:** implementada (fase 152). Sin probar en GDevelop.

## ADR-091 — Máquinas puestas en el editor y caja fuerte por módulo (pedida por el usuario, 22-dic-2026)
- **Decisión:** la posición de cada máquina la dice la escena y no los datos. La caja fuerte es un efecto de módulo y vive en `Perfil`, así que no hay nada que copiar al empezar o al terminar una expedición.
- **Límite puesto a propósito:** no acepta armas, mochilas ni planos, y es de 2 o 4 casillas. Con más, morir dejaría de doler.
- **Compatibilidad:** `Perfil.CajaFuerte` es aditivo; `Perfil.Version` sigue en 3.
- **Estado:** implementada (fase 154). Sin probar en GDevelop.

## ADR-092 — Una sola pantalla de resultados (pedida por el usuario, 22-dic-2026)
- **Problema:** al morir salía un resumen en el mapa y otro en el Santuario; al extraer, solo el del Santuario.
- **Decisión:** `Sis_Resumen` enseña los tres resultados con la misma pantalla y es quien lleva al Santuario. Los objetos de la pantalla de muerte antigua se borraron.
- **Descartado:** un diseño externo con objetos fijos (el número de objetos cambia en cada partida).
- **Estado:** implementada (fase 155). Sin probar en GDevelop.

## ADR-093 — Los colores de calidad en un solo sitio (pedida por el usuario, 22-dic-2026)
- **Problema:** el inventario pintaba por tipo de objeto, el suelo por calidad y los resultados con otra tabla: el mismo objeto cambiaba de color.
- **Decisión:** `DatosGame.Rarezas.<0-5>` {Nombre, Color, Rayo} y dos funciones, `lsInv.rareza` y `lsInv.casilla`. Se quitan `Config.Inventario.ColorRareza`, `ColorTipo` y `Config.Rayo.Rareza`.
- **Descartado:** seguir distinguiendo el tipo por color (ya lo dice el icono).
- **Estado:** implementada (fase 158). Sin probar en GDevelop.

## ADR-094 — Desarmar como módulo del Santuario (pedida por el usuario, 22-dic-2026)
- **Decisión:** un módulo con panel propio (`Modulos.<Id>.Panel`), no una pestaña más del Taller. El material sale del valor del objeto y de su calidad, y nunca vale más que él.
- **Descartado:** devolver los ingredientes de la receta: casi ningún objeto tiene receta.
- **Estado:** implementada (fase 159). Sin probar en GDevelop.

## ADR-095 — Los eventos de mapa usan el motor de los de misión (pedida por el usuario, 22-dic-2026)
- **Decisión:** `lsMisiones` ya sabía poner enemigos, jefes y objetos en un mapa, señalarlos y recordarlos. Los eventos al azar son los mismos datos sin misión, sorteados una vez por mapa y expedición.
- **Bandos:** solo existen dentro de una pelea (`o.lsBando`, sacado del Id). El resto de enemigos sigue sin atacarse entre sí. La pelea espera a que haya un jugador cerca, porque lejos nadie la vería.
- **Descartado:** bandos permanentes por tipo de enemigo (cambiaría todas las patrullas) y una librería nueva de eventos.
- **Límite:** entre bandos solo valen enemigos con arma; el golpe cuerpo a cuerpo está en eventos y solo busca al jugador.
- **Estado:** implementada (fase 160). Sin probar en GDevelop.

## ADR-096 — Dibujos de armas por código y calibre de energía (pedida por el usuario, 22-dic-2026)
- **Decisión:** 20 armas nuevas solo con datos. Su dibujo, su icono y su sonido provisionales salen de herramientas del repositorio, y se sustituyen pintando encima del archivo. Las de energía comparten un calibre nuevo y proyectiles propios (`Laser`, `Rayo`, `Plasma`, `Estatica`, `Esquirla`).
- **Nombres:** inventados; ninguna lleva el de un arma o marca real.
- **Estado:** implementada (fase 161). Sin probar en GDevelop.

## ADR-097 — Accesorios con efecto y conjuntos de equipo solo con datos (pedida por el usuario, 22-dic-2026)
- **Decisión:** los accesorios nuevos usan los huecos `Acc1-3` y tres campos de objeto (`Sensor`, `Rescate`, `AbreLlaves`). Una pieza puede cambiar cualquier atributo de `lsStats` con `Mod.Stat`, con la misma forma que los módulos. Un enemigo elige conjunto de `DatosGame.Conjuntos`, con los mismos objetos que el jugador.
- **Descartado:** huecos nuevos, un sistema de habilidades activas con tecla propia y armaduras solo para enemigos.
- **Detalle:** `Docs/36`. **Estado:** implementada (fase 163). Sin probar en GDevelop.

## ADR-098 — El mapa se reparte por reglas sobre un plano fijo (pedida por el usuario, 22-dic-2026)
- **Problema:** salidas a 256-362 px unas de otras en un mapa sin fin, 7 de 12 sectores vacíos en el Nivel 0 y siempre la misma distribución.
- **Decisión:** el plano sigue siendo el del editor. Una librería, `lsReparto`, coloca salidas, puntos de interés, cajas y guardias al empezar, según `Mapas.<Id>.Reparto` y la semilla. Todo usa la misma función para elegir sitio. Lo puesto a mano con `Fija`, ruta o Id manda.
- **Por qué no un plano nuevo en cada expedición:** habría que hacer en marcha puertas, zonas, rutas de patrulla e interiores, y se perdería lo retocado a mano. La recomendación se dejó en la propuesta; si el usuario elige otra opción, `lsReparto` sirve igual.
- **Entornos:** un solo generador de planos con `ESTILO` por datos; no hay uno por tipo de mapa.
- **Límites:** el contenido de las cajas, el botín suelto y las patrullas no dependen de la semilla. Un claro de 7 x 7 es obligatorio para un punto de interés.
- **Detalle:** `Docs/37`. **Estado:** implementada (fase 164). Sin probar en GDevelop.

## ADR-099 — Tope de rareza y ajustes por mapa (plan aprobado por el usuario, 22-dic-2026; revisada el 23-dic)
- **Problema:** abriendo todas las cajas del Nivel 0 hay un 93 % de sacar un legendario (calculado); `Peligro` es solo texto.
- **Decisión:** `Mapas.<Id>.Ajustes {RarezaMax, Vida, Dano, Excepciones}`; sin él, el mapa sigue como hoy. Manda el mapa donde está la fuente, no de dónde viene el jugador.
- **Botín normal:** toda tirada al azar respeta `RarezaMax`. Las entradas son dos: `lsInv.tirar` (cajas, suelto, puntos de interés, cuerpos, salas con llave, eventos, jefes) y el sorteo de arma y conjunto de los robots en `lsEnemigos`. Lo que supera el tope sale del sorteo antes de tirar, así que no quedan cajas vacías.
- **Recompensa excepcional:** una segunda tirada, aparte, de un solo objeto. Solo existe si la fuente está en `Excepciones [{Fuente, Rareza, Chance, Motivo}]`, con `Rareza` un color por encima del tope como mucho. `Motivo` dice el riesgo: gasta llave, combate por encima del nivel, tiempo límite o ruido. Sustituye al `Riesgo` = 1 de la primera versión, que subía un color a toda la tabla. Máximo una por expedición.
- **Probabilidades de partida:** sala con llave 10 %, jefe 15 %, evento con guardia 5 %. El resto de fuentes, ninguna. Se añade el premio dorado de `Mis_Capataz`.
- **No son sorteo:** premios de misión y tiendas. El validador los enseña con su nivel; superar el tope también exige estar en la lista. Lo que el jugador trae, el kit y lo que ya hay en el almacén no se tocan.
- **Armas de firma:** `UnidadPesada` solo tiene armas doradas y rojas: combate con ella y al caer queda inservible (el cuerpo da materiales dentro del tope).
- **Límite:** filtrar no basta, porque deja una sala con llave peor que una caja reforzada: también se revisan sus tablas (P2.3).
- **Hecho (23-dic, fase 172):** `lsInv.tirar(tabla, fuente)` filtra y `lsInv.excepcional` hace la tirada aparte (objeto de la misma tabla, por encima del tope); la suerte de cada fuente la fija la semilla. Lo que un robot lleve por encima del tope queda inservible al caer. Tablas: Archivo 5 tiradas, Depósito 6, Capataz 5, Alfa 6; el cuerpo de la Unidad pesada paga más que el de cualquier otro robot; la caja de Suministros, sin vigilar, vale una reforzada.
- **Consecuencias:** con dos niveles, lo rojo no sale de ningún sitio (tampoco `FragmentoAnomalo`, así que Nova y Desgarrador no se pueden fabricar) y lo dorado solo como excepción o en el Taller. Se reserva para niveles futuros. `Mis_Archivista` premia un morado en el Nivel 0: está en la lista.
- **Estado:** aceptada e implementada, sin probar en el motor. `Vida` 1,15 y `Dano` 1,2 en el Nivel 1 (P2.4, fase 173): números de partida; `val/datos.py` no deja pasar de 1,25 y 1,5.

## ADR-100 — Extraer es sostener un enlace (plan aprobado por el usuario, 22-dic-2026; criterios del 23-dic)
- **Problema:** hoy basta con quedarse en un círculo; salir un instante pone el progreso a cero y solo la salida ruidosa atrae enemigos.
- **Decisión:** sobre `lsExtraccion`, por datos de `Extracciones`: llamada, progreso que baja poco a poco, congelado breve al recibir daño y ruido por tipo con `lsIA.ruido`. Sin librería nueva.
- **Tensión:** tres momentos que se notan sin texto (llamada, resistencia, cierre) y en cada uno cambia algo.
- **Reacción:** al menos 1,5 s entre el aviso de una amenaza y su primer golpe; los refuerzos llegan desde fuera de cámara y por un lado que se oye; se puede soltar el enlace y volver.
- **Decisiones:** qué salida, cuándo llamar, aguantar o romper para defenderse, y qué gastar.
- **Diferencias:** cada tipo hace una pregunta distinta. Libre: ¿limpio antes o defiendo? Corriente: ¿qué camino entre interruptor y salida? Pago y contrabando: ¿vale mi botín lo que cuesta salir en silencio? Tardía: ¿aguanto cargado hasta que abra? Ruidosa: ¿tengo munición para un asedio a cambio de una salida que siempre está en su sitio? Un tipo que gana o pierde en todo frente a otro se corrige.
- **Hecho (23-dic, P1.1 y P1.2):** `lsExtraccion` v3 (`enlazar`, `golpe`, `total`, `color`); números en `Config.Salidas.Enlace` y ruido en `Extracciones.<Tipo>.Enlace.Ruido`. El cierre es una cinemática por datos (`Cinematicas.Extraccion`, 1,5 s). Una prueba compara los tipos: si uno gana o empata en todo a otro, falla.
- **Estado:** aceptada e implementada, sin probar en el motor. Los números son puntos de partida.

## ADR-101 — Jefes por patrones y un solo sorteo (plan aprobado por el usuario, 22-dic-2026; criterios del 23-dic)
- **Problema:** un jefe es un enemigo con más vida; el Capataz tiene 75 y cae en cuatro disparos de pistola. Puede salir por lista del mapa, evento y misión a la vez.
- **Decisión:** `Jefes.<Id>.Patrones`, `Fases[].Patrones` y `Aparicion`, ejecutados por un perfil de `lsIA.PERFILES`. Un jefe por mapa como mucho; el de misión ocupa el hueco. Un jefe sin estos datos sigue como hoy.
- **Identidad:** una frase que lo resume, silueta y sonido propios, y una regla que no tenga ningún otro enemigo.
- **Contrajuego:** todo patrón avisa, tiene al menos dos respuestas (rodar, cubrirse, colocarse, interrumpir) y deja un hueco para castigar. Nada inevitable, nada que encadene aturdimientos, y siempre se puede huir.
- **Evolución:** cada fase cambia una decisión del jugador, no solo números. Los patrones conocidos vuelven con una variación legible, y el cambio de fase tiene su propio momento, sin daño.
- **Capataz:** fase 1, embestida que se castiga llevándolo contra un muro; fase 2, el choque acaba en golpe de área y ya no conviene pegarse a él; fase 3, llama a dos Skorn una vez y encadena dos embestidas, la segunda corregida.
- **Sin fijar:** su vida y su duración. Salen de probar tres vidas con tres equipos (P4.6). 30 a 60 s es una hipótesis.
- **Hecho (fase 185):** `Patrones` y `Fases[].Patrones` del Capataz, en `lsIA` (perfil `jefe`). Un patrón es aviso, acción y descanso; aturdirlo durante el aviso lo corta. Los refuerzos se apuntan en `Expedicion.Mapas.<Id>.Llamadas` para que no se repitan al volver.
- **Un solo sorteo (fase 186):** `lsMisiones.jefe(mapa)` decide al pisar el mapa quién ocupa el hueco (`Expedicion.Mapas.<Id>.Jefe`): evento forzado, misión activa, lista del mapa y, si sigue libre, el primer evento con jefe. `Aparicion` no hace falta como dato nuevo: bastan `Mapas.<Id>.Jefes`, `Eventos` y `Misiones`.
- **Estado:** aceptada; falta la vida (P4.6).

## ADR-102 — La ciudad son regiones del generador actual (plan aprobado por el usuario, 22-dic-2026; revisada el 23-dic)
- **Decisión:** cada región es una escena sin borde hecha con `backrooms.py` y su `ESTILO`, unida a las demás por portales. Se empieza solo con el Centro.
- **Primero, una región de prueba** de unos 80 × 64 tiles, en gris. Más pequeña no sirve: el ruido más fuerte alcanza 900 px y, dando la vuelta al mapa, llegaría a todas partes. No se hace contenido hasta que transiciones, persistencia, IA, interiores, rendimiento y cartografía pasen en el motor (P5.3). El tamaño máximo sale de esa medida; 150 × 150 es el techo previsto.
- **Descartado:** un generador aparte y una sola escena gigante.
- **Ficha del Centro aprobada (usuario, 23-dic):** se entra desde el Nivel 1 por portal, tope dorado sin excepciones, sin jefe al principio y sin armas, enemigos ni sistemas nuevos. En la calle mandan los robots; dentro, los Skorn. Edificios: farmacia, oficinas, taller y comisaría (con llave). Salidas: Metro (libre), Aparcamiento (corriente), Azotea (ruidosa) y Puente (tardía).
- **Hecho (fase 187):** la región de prueba, `Mapa_Centro` (`niveles/centro.py`), 80 × 64. `backrooms.py` gana `AVENIDAS` y `LLAVES`; los niveles de antes salen idénticos.
- **Estado:** aceptada; falta validarla en GDevelop (P5.3) antes de construir más.

## ADR-103 — Copia buena de cada partida (P0.5, 22-dic-2026)
- **Problema:** un guardado ilegible empezaba la partida de cero, y el siguiente guardado lo pisaba.
- **Decisión:** al cargar, si el texto se lee, se copia al archivo `<Partida>_Copia`. Si no se lee o falta, se usa la copia, se avisa y se pide guardar; el texto roto queda en `Perfil_Backup_Danado_v0`. El menú enseña los datos de la copia y borrar una partida la borra también.
- **Por qué al cargar y no al guardar:** es el único momento en que se sabe que el texto se lee. Se pierde como mucho lo hecho desde la última carga.
- **Por qué otro archivo:** si el archivo entero no se puede leer, GDevelop lo sustituye por uno vacío en cuanto lo consulta (`storagetools.ts`, leído en su repositorio).
- **Compatibilidad:** `Perfil.Version` no cambia. **Estado:** implementada. Sin probar en GDevelop.

## ADR-104 — Cartografía: un mapa bajo demanda para todos los niveles (aprobada por el usuario, 23-dic-2026)
- **Pedido:** mapa completo con M y un botón, que se descubre al explorar; sin minimapa permanente; una base para todos los niveles, incluida la ciudad.
- **Lo que hay (leído):** el plano de cada nivel es fijo; por expedición cambian salidas, interruptores, puntos de interés, cajas sueltas, guardias y el interior de 26 y 30 salas, sin tocar paredes ni pasos. `backrooms.py` conoce celdas, regiones y pasos, pero no los exporta. Tienen Id propio las puertas, los portales y las salidas (por nombre); no lo tienen habitaciones, pasos ni sectores.

**Tres capas separadas**

| Capa | Dónde | Qué guarda |
|---|---|---|
| Definición | `DatosGame.Cartografia.<Mapa>` (la escribe una herramienta) | `Sectores`, `Habitaciones {Id, Tipo, Nombre, Sector, Celdas}`, `Conexiones {Id, A, B, Tipo, Puerta o Portal}`, `Firma` |
| Permanente | `Perfil.Cartografia.<Mapa>` | Habitaciones y conexiones exploradas o conocidas, salidas fijas vistas, marcadores propios |
| De la expedición | `Expedicion.Mapas.<Mapa>.Carto` | Lo nuevo de esta salida, salidas y puntos de interés vistos, señales con caducidad |

- **Cambiado por ADR-136 (fase 247):** ya no hay capa permanente; cada expedición empieza sin descubrir.
- **Regla para saber qué es permanente:** lo que no cambia entre expediciones se conserva; lo que se sortea se borra al acabar.
- **Ids fijos:** la herramienta los da una vez y no los reutiliza. Al repetirla, una habitación con la misma forma conserva el suyo; si cambia de forma, recibe uno nuevo. Así un descubrimiento guardado nunca enseña una sala que ya no es así.
- **Se deduce de la escena, no del generador:** el Nivel 0 está retocado a mano. Se parte en celdas de 8 × 8 tiles; donde no hay pared entre celdas, es la misma habitación. En una zona abierta, la habitación grande se descubre celda a celda.
- **Si el plano no coincide:** al montar el nivel, `lsCarto` compara las paredes con `Firma`. Si difieren, avisa en consola y dibuja solo lo pisado en esa expedición, con los tiles reales. Un nivel futuro con varios planos dirá cuál toca en `Expedicion`.
- **Tres estados y un bloqueo:** desconocida (no se dibuja), conocida por información (contorno), explorada (rellena). Una conexión vista hacia una sala desconocida es un trazo que se corta. Bloqueada = puerta con llave sin abrir.
- **`lsCarto`, una librería:** `tick` (solo trabaja al cambiar de celda), `revelar(origen, ids)`, `senal(tipo, sitio, segundos)`, `marcador`, `consolidar`, `dibujar`. Ningún mapa lleva lógica propia. Nunca pregunta por cajas ni enemigos.
- **Panel sin pausa**, como el de saqueo (ADR-037): `UIAbierta` = 1 sin `Pausa`. Los enemigos, los eventos y la extracción siguen. Rueda y arrastre para zoom y desplazamiento. En el Santuario no hay simulación que parar.
- **Entrada:** `ConfigGame.Input.Mapa` = `m` (libre), se cambia en Opciones. Botón en el HUD táctil. En PC el cursor no existe mientras se juega, así que el botón va en el inventario y en la pausa.
- **Mapa sin fin:** se guarda la celda canónica y se dibuja una sola copia, centrada en el jugador.
- **Interiores y ciudad:** un interior de la misma escena es una habitación de tipo `Interior`. Una escena aparte es otro mapa con su definición, unido por un portal.
- **Santuario:** un módulo de datos. Propuesta: 1, consultar los niveles conocidos; 2, los terminales dan el sector entero; 3, los aparatos llegan más lejos.
- **Dependencias:** `lsNivel` (tiles reales), `lsBucle` (vuelta), `lsPuertas` y `Expedicion.Mapas.<Id>.Puertas` (bloqueos), `lsMapa` (estado de la expedición), `lsReparto` (salidas y puntos de interés ya colocados), `lsExtraccion` (estado de la salida), `lsSensores` (señales), `runtimeScene.lsFuentes` (terminales), `lsMisiones` (objetivos con `Marca`), `lsProgreso` (módulo), `Sis_Input`, `lsOpciones` e idiomas. `val/mapa.py` avisa si la definición está vieja.
- **Compatibilidad:** rama nueva en `Perfil`, sin subir `Version`. `Perfil.Mapas` no cambia: sigue diciendo qué niveles conoces.
- **Descartado:** pintar el mapa desde los tiles sin Ids (no distingue salas ni sobrevive a un cambio), usar la rejilla de `lsNav` (pensada para rutas) y una textura de niebla por nivel (pesa y no dice qué es cada sala).
- **Riesgos:** que se note que el nivel se repite; que las celdas de 8 × 8 no encajen con un mapa futuro dibujado a mano; el coste real del dibujo, sin medir.
- **C1 hecha (23-dic, fase 174):** `cartografia.py`. La definición se guarda como texto JSON (`Cartografia.<Mapa>.Plano`): en variables de GDevelop, dos niveles sumaban 35 000 líneas; así, 66 KB. Un borde con 5 o más de sus 7 tiles libres cuenta como abierto (hay columnas en medio). `Firma` sale solo de los bordes de las celdas, tal como están en el editor.
- **C4 hecha (23-dic, fase 177):** casi nada se guarda aparte. Un portal y una salida fija se ven si su celda está explorada; una salida sorteada, si ya la has visto en esta expedición (`lsExtraccion.vista`); un punto de interés, solo si has pisado su celda en esta expedición, porque cambia en cada una. Los objetivos son los que la misión ya señala en pantalla (`lsMisiones.senaladas`). Lo único nuevo en el perfil son las marcas del jugador: `Perfil.Marcadores.<Mapa>`, 12 por nivel. Los interruptores vistos no salen.
- **C3 hecha (23-dic, fase 176):** el panel va en su propia librería, `lsMapaPanel`, y no en `lsCarto.dibujar`: así lo que se guarda no depende de cómo se pinta. Muros y huecos salen siempre de los tiles reales, no del plano: vale igual para salas sorteadas y para un nivel sin plano; del plano solo salen puertas, nombres y tipos. Con el mapa abierto el clic izquierdo arrastra y no dispara; por eso «disparar lo cierra» queda en clic fuera del panel. En PC el botón está en el inventario de la expedición y en la pausa.
- **C2 hecha (23-dic, fase 175):** `lsCarto` v1. Corrige dos cosas de arriba: cuatro salas que se sortean (Enfermería, Oficinas, Armería, Taller) sí tapan algún borde, así que la firma se saca antes de sortearlas; y las conexiones no se guardan, se deducen de las celdas exploradas. Por lo mismo, `Tabiques` no vale dentro de una sala sorteada: C3 los dibuja con los tiles reales. Lo guardado es un texto por nivel (unas 170 letras tras diez expediciones; 30 niveles de 400 salas, menos de 100 KB).
- **C5 hecha (23-dic, fase 181):** objeto `Terminal`, uno por sector como mucho; los pone `lsReparto` con la semilla (`Reparto.Terminales`). Consultarlo hace ruido y se puede repetir. **Conocido** es permanente y va detrás de lo explorado en el mismo texto (`"1a 2c|S3"`): el plano no cambia entre expediciones. Se dibujan sus muros y puertas en gris, sin suelo ni nombres, y no suma al porcentaje. **Señales** en `Expedicion.Mapas.<Mapa>.Carto.Senales`, con hora de caducidad: salidas y «anomalías» del sector. Una anomalía es un punto de interés sin decir cuál: puede ser un alijo o un nido. El localizador de salidas deja también la que encuentra (`Sensor.Senal`); radar y detector, nunca (`val/datos.py` lo impide).
- **Estado:** aceptada; C1 a C5 hechas (simuladas), C6 sin implementar. Al morir se conserva lo descubierto; moverse, rodar, disparar o recibir daño cierra el panel.

## ADR-105 — El inventario se divide en partes (el usuario lo pidió el 23-dic-2026)
- **Problema:** `Sis_Inventario` era un bloque de 700 líneas. Añadir un panel o una acción de objeto obligaba a tocar tres o cuatro sitios separados, y copiaba datos de diseño cada fotograma. Vienen más paneles (mapa, señales).
- **Decisión:** seis partes con su propio bloque (`Robot`, `Tienda`, `Almacen`, `Lista`, `Menu`, `Ficha`) y un núcleo con lo común: abrir y cerrar, huecos, mochila, arrastrar y dibujar casillas. Una parte se apunta en `game.lsInvPartes.<Nombre>` con los pasos que necesite; el núcleo las llama en el orden de los bloques. El contrato está en la cabecera del núcleo.
- **Descartado:** repartirlo en eventos externos distintos (más enlaces en cada escena y ninguna ventaja) y una librería de interfaz genérica (nadie la pide).
- **Comprobado:** 8 partidas al azar, antes y después, comparadas fotograma a fotograma (dibujo, textos, perfil y expedición): idénticas.
- **Sustituye** a ADR-022, que pedía una razón de producto y pruebas de interfaz: ahora hay las dos.
- **Estado:** aceptada e implementada, sin probar en el motor.

## ADR-106 — Clics del inventario: izquierdo elige, derecho abre opciones (el usuario lo pidió el 23-dic-2026)
- **Decisión:** el izquierdo elige y enciende en verde lo que va con lo elegido (`lsInv.vaCon`); el derecho abre las opciones; mover rápido queda en el doble clic, en correr + clic y en las propias opciones. En táctil, tocar elige y mantener abre las opciones; con ratón, mantener ya no hace nada.
- **Consecuencia:** el clic derecho deja de mover rápido. En las casillas de uso rápido sigue vaciando.
- **Fallo corregido:** un accesorio puesto en un arma que estaba en la mochila, el almacén o una caja podía perderse, porque se escribía en una variable que la lista ya había rehecho.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-107 — Clima por datos, dibujado solo donde se ve (el usuario lo pidió el 23-dic-2026)
- **Decisión:** `lsClima` pinta gotas con un dibujo por código y niebla con un `TiledSprite` por capa, siempre del tamaño de la pantalla. Un clima es un dato (`Climas.<Id>`) y cada mapa sortea el suyo con la semilla de la expedición (`Mapas.<Id>.Climas`).
- **Descartado:** partículas de GDevelop por todo el mapa (cuestan según el tamaño) y un efecto de capa (no sabe de interiores ni se puede oscurecer con la luz).
- **Límite:** es solo aspecto y sonido. No cambia la vista ni el oído de los enemigos.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-108 — Controles táctiles en una librería propia y ajustables (el usuario lo pidió el 23-dic-2026)
- **Decisión:** `lsTactil` sabe de dedos, círculos y nombres de acción, y de nada del juego. Lo que el jugador mueve se guarda en `ConfigGlobal` (es del aparato, no de la partida) y solo lo que ha tocado: si cambia el reparto de fábrica, el resto lo sigue.
- **Editor:** un panel «libre» de `lsMenu`, abierto desde Opciones. `lsMenu` no sabe qué hay dentro: otro editor es otro panel.
- **Descartado:** una extensión de GDevelop (§3.5) y guardar el ajuste en `Perfil`.
- **Estado:** aceptada e implementada, simulada; sin probar en un móvil.

## ADR-109 — Luces y sombras solo cerca de la cámara (el usuario pidió optimizar mapas grandes, 23-dic-2026)
- **Problema:** cada lámpara y cada tramo de muro creaba su objeto al empezar, en todo el mapa.
- **Decisión:** `lsNivel` guarda la lista de sitios y crea o quita los objetos al moverse la cámara, a 700 px del borde. `lsReparto` elige en una pasada. Con la misma semilla sale el mismo mapa que antes.
- **Medido en simulación, no en el motor:** en un mapa nueve veces mayor, montar baja de 8,2 a 2,2 s y los objetos de 4214 a 845.
- **Queda:** un mapa sin fin guarda copias de sus tiles. Para uno enorme, `Bucle` = 0 (`Docs/26` §9).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-110 — Una interfaz abierta no dispara (el usuario lo pidió el 23-dic-2026)
- **Problema:** cada panel apagaba el disparo por su cuenta; al que se le olvidaba, o al soltar el botón justo después de cerrar, el arma disparaba.
- **Decisión:** lo hace un solo bloque de `Sis_Input`, antes de las acciones del jugador: con `UIAbierta`, `Pausa` o transición, y hasta que se suelte el botón, no hay disparo, clic ni apuntado. Un panel nuevo solo pone `UIAbierta`.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-111 — Inventario, cofres y tiendas no paran el juego (el usuario lo pidió el 23-dic-2026; sustituye a ADR-015 en la pausa y amplía ADR-037)
- **Decisión:** nada de eso pone `Pausa` ni para el tiempo, tampoco en el Santuario. El robot se queda quieto con el inventario abierto. Solo paran la pausa, los resultados y las transiciones.
- **Al cortarse** (muerte, pausa, transición, cinemática, final): el inventario se cierra solo y lo que se llevaba arrastrando vuelve a su sitio antes de liquidar la expedición.
- **Mi elección, sin confirmar:** recibir daño no cierra el inventario (el panel de saqueo sí se cierra).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-112 — Lo que se pisa, lo que se cruza y la luz son datos del tema (el usuario lo pidió el 23-dic-2026)
- **Suelo:** `Temas.<T>.Pisos` [{Tiles, Paso, Efecto}]; lo leen los pasos del jugador y de los enemigos con `lsNivel.piso`. Hoy, agua. No frena.
- **Árboles:** el tile 15 se pinta en `Decoraciones`: no choca ni para balas, no es obstáculo de ruta. `lsVision` busca lo alto también ahí. No esconde de los enemigos: la vista solo la cortan los muros y las rocas.
- **Luz:** `Luces[].Parpadea` 0-1, siempre las mismas lámparas y despacio (la prueba falla con dos cambios por segundo: nada de destellos). `Redondos`: una sombra redonda por roca en vez de tiras rectas. Un nivel de día es solo un `Ambiente` claro (`PALETA.Dia`).
- **Patrullas:** en terreno abierto cada uno rodeaba por su lado; el que se separa del primero vuelve con él (`lsIA` v22).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-113 — Plantillas de nivel en un solo archivo (el usuario lo pidió el 23-dic-2026)
- **Decisión:** `Herramientas/niveles/plantillas.py` = `COMUN` + una entrada por entorno; un nivel es `nivel("Plantilla", ID, NOMBRE, SEMILLA, cambios)`. El plano sigue saliendo de `backrooms.py`, con espacios nuevos: pasillos, tarimas con escalera, piscinas, tiendas, calzada y sendas.
- **Por qué no prefabs de sala dibujados a mano:** ya existen para el detalle (`VersionesSala`, `PuntosInteres`); lo que faltaba era el conjunto.
- **Los mapas anteriores no cambian:** el generador da el mismo plano para Nivel 0, Nivel 1 y Centro.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-114 — Un panel lo cierra un golpe, no una fuga (el usuario lo pidió el 24-dic-2026)
- **Decisión:** `Player.lsGolpes` sube solo cuando entra daño de un ataque; el saqueo y el mapa se cierran si cambia. Sangrar, fugas y demás estados siguen quitando vida con el panel abierto, sin cerrarlo.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-115 — Tiles animados con la animación de tiles del propio motor (el usuario lo pidió el 24-dic-2026)
- **Decisión:** la imagen de un tema pasa de 32 a 64 tiles; la mitad nueva son tiras de 8 fotogramas (32 agua quieta, 40 corre a la derecha, 48 corre hacia abajo, 56 hierba o gotera). `Temas.<T>.Animados` {Fps, Tiles}. Los 32 de antes no cambian de número.
- **Cómo:** `lsNivel.anima` marca una vez los tiles y luego solo avanza el contador del dibujante: lo mueve la gráfica, sin rehacer el mapa. **Descartado:** cambiar tiles cada fotograma (reconstruye el mapa entero) y un sprite por charco (cientos de objetos).
- **Riesgo:** usa por dentro el dibujante de tilemaps de GDevelop 5.7.290 (leído en su código). Si una versión nueva lo cambia, el agua se queda quieta; nada más falla.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-116 — Red: P2P con código, manda el anfitrión, y de momento solo verse (el usuario lo pidió el 24-dic-2026)
- **Decisión:** extensión P2P de GDevelop (ya viene con el editor). El anfitrión activa desde su partida (menú de pausa) y da un código de 8 cifras; el amigo entra desde el menú principal. Todo pasa por el anfitrión. Librería `lsRed`, objeto `JugadorRemoto`, datos en `Config.Red`.
- **Se comparte:** posición, puntería, arma y disparos (a la vista) y la semilla del mapa. **No se comparte:** cajas ni botín (enemigos y puertas, desde ADR-117). Nadie escribe en la partida de otro. Lo siguiente está en `Docs/29` §3 y empieza por EST-28.
- **Seguridad:** lo que llega de fuera se mide y se recorta (`revisa`); lo que no cuadra se tira. El otro ve tu IP, y el menú lo avisa. El servidor de encuentro es el público de PeerJS: vale para probar; antes de publicar, uno propio.
- **Estado:** aceptada e implementada; simulada, y la conexión probada entre navegadores con PeerJS y un servidor local. Sin probar: la extensión dentro de GDevelop, el servidor público y dos casas distintas.

## ADR-117 — Enemigos compartidos: un jugador los lleva y los demás ven un espejo (el usuario lo pidió el 24-dic-2026; amplía ADR-116)
- **Decisión:** en cada mapa manda uno, el primero que llega (en empate, el número más bajo). Los demás guardan los suyos sin contarlos como muertos y ven un **espejo** de los que lleva él. Librería `lsEspejos` (`Sis_Red`).
- **Un espejo es un enemigo normal** (`e.lsEspejo`) que no piensa: se ve, suena, deja cuerpo, dispara y pega en cada pantalla a su propio jugador. Así el daño que recibes lo decide lo que tú ves, y sirven igual los enemigos futuros sin escribir red.
- **Daño a un enemigo:** cada uno manda el total que lleva hecho, no cada golpe: repetir o perder un mensaje no cuenta dos veces. El golpe de gracia lo confirma quien manda.
- **Si el que manda se va,** otro sigue con ellos donde estaban. Los Id iguales (la misma emboscada en dos pantallas) se quedan en uno.
- **También se comparten:** puertas y ruidos. **No:** cajas, botín, salidas, misiones ni bajas a medias; cada uno tiene los suyos. Nada de fuera escribe `Perfil`, ni la mochila ni el equipo de otro.
- **Por eso no hizo falta EST-28** para los enemigos: lo que se comparte del mapa es solo `Muertos`. Para compartir cajas y botín sí hará falta.
- **Límites:** 24 enemigos a menos de 1500 px (`Config.Red.Enemigos`); no se ven las balas del amigo (sí su fogonazo) ni la recarga de un robot ajeno; el empujón de quien no manda no mueve al enemigo.
- **Estado:** aceptada e implementada, simulada (`val/red.js`, `val/sim.js` y partidas al azar con un amigo falso, `val/azar.js` con semilla par). Sin probar en el motor.

## ADR-118 — Salir juntos: se empieza si todos dicen que sí (el usuario lo pidió el 24-dic-2026)
- **Decisión:** con amigos en el Santuario, elegir mapa y salir es una propuesta. A los demás se les abre la pregunta; si uno dice que no, cierra el menú o tarda, nadie sale. Si todos aceptan, salen con la misma semilla.
- **Mi elección, sin confirmar:** si un amigo ya está dentro, vas a su mapa sin preguntar; dentro de un mapa con un amigo, el menú de pausa no para el mundo.
- **Marca:** cada jugador lleva encima una figura de su color (`Config.Red.Marcas`); la figura también cambia, por quien no distingue colores.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-119 — Más comportamientos con datos, no con enemigos nuevos (el usuario lo pidió el 24-dic-2026)
- **Decisión:** los ataques avisados de un jefe (`lsPatrones`) valen para cualquier enemigo: `Enemigos.<X>.IA.Patrones`. Nuevo `IA.Miedo` y, para todos, `Config.IA.VeCaidos` (quien encuentra a uno de los suyos caído va a mirar).
- **Quién lo usa hoy:** el Bruto embiste y se aturde contra un muro; el Skorn herido y solo huye una vez y vuelve con otro. Los números son míos: ajustar jugando.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-120 — Jugar con un amigo es una opción prealfa, apagada (el usuario lo decidió el 24-dic-2026)
- **Decisión:** `ConfigGame.Juego.Multijugador` = 0. Mientras esté así, los menús no enseñan «Jugar con un amigo» ni «Unirse» (`Si: "Multijugador"` en sus botones) y `lsRed` no se conecta. Se enciende en Opciones > General; al apagarla, se corta la conexión.
- **Consecuencia:** lo nuevo se diseña y se prueba para un jugador. No hay que retrasar ni adaptar nada por la red; se pulirá al final.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-121 — Zonas peligrosas: un dato que se pega a una zona o a un punto de interés (el usuario lo pidió el 24-dic-2026)
- **Decisión:** `DatosGame.Peligros.<Id>` dice qué hace (un `Estado` mientras estás dentro, o un `Golpe` con su ritmo y su aviso). Vale para una `ZonaTrigger` puesta a mano (variable `Peligro`) y para un punto de interés (`Peligro`), que la crea alrededor de su plano. Librería `lsPeligro`.
- **Lo que quita el estado no cuenta como golpe,** así que no te cierra la caja: decides cuánto aguantas registrando. Una descarga sí te corta, pero se ve venir y rodar la evita.
- **El premio** es la primera caja del punto, con tabla propia (`Zona_Peligro`): vale más que una caja reforzada (`val/botin.js` falla si no) y respeta el tope del nivel; un 5 % de las expediciones da un objeto un color por encima (`Ajustes.Excepciones`, fuente `Interes_<Id>`).
- **Descartado:** una variable nueva en cada enemigo o caja, y zonas con código propio.
- **Límite:** solo hiere al jugador. Los enemigos la cruzan sin daño; para lo contrario, `lsNav` tendría que rodearla.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-122 — La luz del día la pone el clima (el usuario lo pidió el 24-dic-2026; amplía ADR-107)
- **Decisión:** `Climas.<Id>.Luz` {Ambiente o Brillo, Apagadas, Falla}. Un día de sol, un atardecer o un apagón en los pasillos son lo mismo que la lluvia: una fila en `Mapas.<Id>.Climas`, elegida con la semilla. Se aplica una vez, al montar el nivel, y no cuesta nada después.
- **Descartado:** un tema por hora del día (duplica tiles y sonidos) y un ciclo de día y noche en marcha (no lo ha pedido).
- **Límite:** es solo aspecto: los enemigos ven igual con sol que a oscuras (el usuario no quiere lo contrario por ahora).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-123 — El botín del mapa va en muebles, no por el suelo (el usuario lo pidió el 24-dic-2026)
- **Decisión:** un mueble es un `Contenedor` más, con `Sitio` ("Suelo" en un rincón, "Muro" pegado a una pared, "Pared" colgado de ella) y `Tiradas`. Los coloca `lsReparto.muebles` con la semilla: `ZonasBotin.<Id>.Muebles` y `Mapas.<Id>.Reparto.Muebles`. Lo suelto solo sale encima de mesas y estanterías; el suelo ya no es un sitio (`Config.Sitios`). La letra `S` de un punto de interés es su `Mueble`.
- **Descartado:** un objeto de escena por mueble (habría que copiarlo a todos los mapas) y un sistema aparte del saqueo.
- **Límite:** los diez dibujos son provisionales (`Herramientas/arte_mundo.py`). El que cuelga de la pared tiene su centro dentro del muro: por eso lleva apuntada su zona (`o.lsZona`).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-124 — Lo que recoges busca sitio solo (el usuario lo pidió el 24-dic-2026)
- **Decisión:** un arma, pieza o mochila del suelo va a su hueco si está libre (`lsInv.equiparLibre`, opción «Equipar al recoger»). `lsInv.meter` recoloca la mochila o el almacén si así cabe; si no cabe, no mueve nada. Las cajas del mundo no se recolocan. Arrastrar de un panel a otro sobre un sitio ocupado lo mete donde quepa (en ámbar).
- **Límite:** nunca cambia lo que ya llevas puesto, aunque lo nuevo sea mejor, ni se pone una pieza inutilizada. Los objetos siguen sin girar.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-125 — Kit inicial elegido al crear la partida, e introducción por datos (el usuario lo pidió el 24-dic-2026)
- **Decisión:** `Config.KitBasico.Kits` (cuatro). La pantalla es un panel «libre» de `lsMenu` y la introducción vive en la misma librería, `lsInicio`. El Id elegido viaja en `Meta/Kit` del archivo de la partida; la carga de una partida nueva lo entrega y lo deja en `Perfil.Kit.Id`, y es el que repite el Encargado.
- **Compatibilidad:** aditiva. Una partida vieja, sin Id, tiene el kit de `Defecto`, que es el de siempre.
- **Límite:** los textos de la introducción son provisionales (`Textos.Introduccion`).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-126 — El Encargado repone lo que falta, una vez por expedición (el usuario lo pidió el 24-dic-2026; cambia ADR-080)
- **Problema:** el kit solo volvía al extraer y solo si no tenías ningún arma en ningún sitio, así que al morir te quedabas sin nada.
- **Decisión:** `Condiciones.Renueva` = "Expediciones": cuenta salir, acabes como acabes. `lsInv.kitFalta(perfil)` mira arma, sus balas, curas, chaleco y mochila en el equipo, la mochila, la caja fuerte y el almacén, y da solo lo que no tengas (lo inutilizado no cuenta). Sale de tu kit y, si el kit no lo trae, de `Config.KitBasico.Reposicion` (el chaleco).
- **La marca «no $»:** lo gratis y lo comprado no se vende hasta extraerlo una vez; `limpiaMarca` la quita a los dos. Antes lo del kit no se vendía nunca.
- **Riesgo:** quien guarde todo en el almacén no recibe nada; quien venda lo que extrae puede ganar unos créditos por salida.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-127 — Los robots recargan y se cubren como un jugador, y se impulsan (el usuario lo pidió el 24-dic-2026)
- **Decisión:** tres datos. `Tactica.Asoma {Rafagas, Veces}`: sale del refugio, suelta sus ráfagas y se vuelve a tapar. `Config.IA.RecargaAntes`: recarga antes de quedarse a cero si está a cubierto o hace rato que no te ve; mientras recarga busca refugio o retrocede, nunca avanza. `IA.Dash {Cada, Paso, Velocidad, Impulso}`: salto corto de lado, hacia ti o hacia atrás, con estela.
- **Munición:** infinita, pero el cargador se vacía.
- **Dos enemigos nuevos** con esos datos: `RobotVeloz` y `RobotCazador`, solo en el Nivel 1 y el Centro. Papel de cada uno: `Docs/20`.
- **Límite:** un impulso va recto y no pasa de 600 px/s (`val/enemigos.py`), para que `lsNav.desplaza` no cruce muros.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-128 — Un paso entre mapas tiene forma (el usuario lo pidió el 24-dic-2026)
- **Decisión:** `DatosGame.Portales.<Forma>` {Sonido, Transicion} y la animación del mismo nombre del objeto `Portal`: EscaleraBaja, EscaleraSube, Ventana y Tunel. La forma es la animación de la instancia; el texto sale de `Textos.Portales`. Nada de lógica nueva: sigue siendo el mismo portal.
- **Colocación:** la escalera que baja va en el suelo; las otras tres, contra una pared al norte. `backrooms.py` busca ese sitio solo y, si no lo hay, pone una escalera que baja. `val/mapa.py` lo comprueba.
- **Límite:** los dibujos son provisionales.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-129 — Salidas libres lejos, y salas con sentido (el usuario lo pidió el 24-dic-2026)
- **Salidas:** `Reparto.Salidas.Libres {Entrada, Separacion}`. Las que no piden nada quedan lejos de donde entras esa vez y de las que sí piden algo. Si no cabe, se afloja poco a poco, como el resto del reparto.
- **Salas:** las zonas Enfermería pasan a Cocina o Vestuario. Diez muebles más y cinco puntos de interés, con `Muebles {letra: tipo}` en su plano para poner varios tipos distintos. Cada nivel tiene su lista.
- **Zonas tóxicas y de descargas:** fuera de todos los niveles y plantillas; el código, los datos y sus pruebas siguen. Idea del usuario: un nivel especial de túneles de búnker (EST-56).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-130 — Una librería grande va en piezas (el usuario lo pidió el 24-dic-2026)
- **Problema:** once sistemas crecían en un solo bloque cada uno.
- **Decisión:** la librería sigue siendo una (`game.lsX`, mismos métodos). Su bloque es el **núcleo**: crea el objeto, `lsX.piezas = {}` y `lsX.dentro` (funciones y constantes privadas que las piezas necesitan). Los bloques siguientes, en el mismo grupo, son **piezas**: empiezan por `// [pieza de lsX] Nombre: ...`, se ejecutan una vez y añaden sus métodos con `Object.assign`. Lo que corre cada fotograma va al final, en la pieza `Paso`.
- **Inventario y saqueo** no son objetos sino pasos de un fotograma: cada pieza recibe lo común en `K` por `scene.lsInvPaso` / `scene.lsSaqueoPaso`, y solo corre si la anterior llegó al final.
- **Descartado:** una librería nueva por trozo (cambiaría todas las llamadas) y extensiones de GDevelop (regla 5).
- **Control:** `val/librerias.py`, tope de 24 mil letras por bloque. Las pruebas las ven enteras gracias a `val/junta.js`; `piezas.py` también.
- **Estado:** aceptada e implementada; partidas simuladas idénticas; sin probar en el motor.

## ADR-131 — Levantar a un amigo caído (el usuario pidió avanzar el multijugador el 24-dic-2026)
- **Decisión:** con alguien en pie en tu mapa, a 0 de integridad caes en lugar de morir. Tienes `Config.Red.Ayuda.Segundos`; un amigo te levanta con F durante `Levantar` segundos, y mientras tanto tu reloj se para. Si no queda nadie en pie, mueres. Solo o sin red, nada cambia (`Config.Muerte.Caido` sigue en 0).
- **Cómo:** pieza `lsRed.Ayuda`. `Player.Estado.Ayuda` = 1 retiene el evento de muerte. Cada uno dice «estoy caído» y «te levanto»; el que se levanta lo hace él, con la revivida de la fase 113.
- **Números míos, sin confirmar:** 25 s en el suelo, 4 s para levantar, 55 px.
- **Red:** `Config.Red.Version` pasa a 3: dos versiones distintas no se juntan.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor ni con dos aparatos.

## ADR-132 — Fabricar comprando lo que falta y Nivel 1 abierto (pedido por el usuario el 24-dic-2026)
- **Decisión:** el material que falta para una receta y que vende alguna tienda se compra solo al fabricar, por unidades sueltas y al precio de la tienda más barata (con su descuento). O se consigue todo o no se compra nada. El Chatarrero y el Mecánico venden todo el material hasta el morado; el dorado y el rojo hay que encontrarlos.
- **Regla que se conserva:** lo fabricado con algo comprado sale marcado `Comprado` (ADR-084): no se vende hasta extraerlo.
- **Nivel 1:** `Mapas.Nivel1` ya no lleva `Requiere` y está en `Config.Expediciones.Salidas`. El candado por datos sigue existiendo para otros niveles. Con el Nivel 1 abierto, las tiendas llegan al morado desde el principio (ADR-099).
- **Comunicaciones 3** solo servía para abrirlo: ahora da un 5 % más de descuento. Quien tenía el permiso viejo recibe lo mismo. El objeto `Mejora_AccesoNivel1` se queda por las partidas antiguas.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-133 — Santuario pequeño, en una sola zona (pedido por el usuario el 24-dic-2026)
- **Decisión:** una sala de 28 × 19 tiles (antes 33 × 29) partida por dos tabiques con puertas anchas: taller y módulos al oeste, recibidor con el selector de expediciones y el tablón en el centro, mercado al este. Apareces en el recibidor. Sin decorados de backrooms (fase 238; la primera versión era un claro en el campo).
- **Dibujos por código** (`Herramientas/arte_santuario.py`), provisionales: tiles, puestos, tablón y cinco vendedores con tres animaciones. El tile 14 de este tema es un obstáculo invisible que va debajo de un `Decorado`.
- **Vendedores:** `lsComercio` pone la animación por nombre (`<Id>_Quieto`, `_Trabaja`, `_Saluda`; tiempos en `Config.NPC.Gente`). Sin dibujos propios sale el robot teñido de antes.
- **Partidas viejas:** la posición guardada en el plano anterior se descarta una vez (`Perfil.Migraciones.SantuarioHabitacion`).
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-134 — Con un amigo, cajas y restos compartidos (pedido por el usuario el 24-dic-2026)
- **Decisión:** lo que hay dentro de cada caja y cada cuerpo es el mismo para todos; la mochila, el equipo y las misiones siguen siendo de cada uno. Se avisa de lo que coge el otro. El panel dice «Jugadores n de máximo».
- **Cómo:** pieza `lsRed.Botin`. Cada caja lleva `Red {V, N, F}`: gana el cambio más nuevo y, a la vez, el jugador de número más bajo. Lo que llega se limpia (`botinRevisa`). `Config.Red.Botin`. Los restos usan el Id del robot, igual en todas las pantallas.
- **Límite conocido:** si los dos cogen lo mismo antes de que llegue el mensaje, los dos se lo quedan. Lo que se tira al suelo sigue siendo de cada uno.
- **Levantar a un amigo:** un golpe ya no lo corta (`Config.Red.Ayuda.CortaGolpe` = 0), 40 s en el suelo, 3 s para levantar, 70 px, y si cae fuera de la pantalla su marca queda en el borde. Cambia los números de ADR-131.
- **Red:** `Config.Red.Version` = 4.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor ni con dos aparatos.

## ADR-135 — Lo justo detrás de una pared, el mapa que acompaña y dar objetos a un amigo (pedido por el usuario el 24-dic-2026)
- **Paredes:** lo que se usa con F, las explosiones, los avisos de granada enemiga y los golpes de cerca preguntan a los tiles (`lsNivel`, pieza Muros). `Explosiones.<Id>.Muros` pasa a ser una parte de 0 a 1: cuánto daño quita una pared. Fragmentación y las demás, 1; Pulso, 0,6.
- **Mapa:** una sola marca por nivel (`Config.Mapa.Marcas`), con clic o toque, y se ve en el mundo con su distancia. Se anda con el mapa abierto: sustituye a la decisión de cerrarlo al moverse. Sigue cerrándose con un golpe.
- **Terminales:** antes solo dejaban aros que caducaban. Ahora cada uno, una vez por expedición, enseña las salidas de su sector y la más cercana que no conozcas, los lugares del sector con su nombre, y pone tu marca en esa salida si no tenías. Cambia a ADR-104.
- **Dar objetos:** excepción única a «nada de red escribe la mochila» (ADR-116): lo mete el juego de quien lo recibe, tras limpiarlo, y quien lo da no lo pierde hasta la confirmación. **Límite conocido:** si se corta justo en medio, lo tienen los dos.
- **Compartido con un amigo:** marca, salidas encontradas y terminales usados. Lo explorado, no.
- **Cinemáticas:** saltar pide mantener F un momento, eres intocable mientras dura y 1 s después, y ningún menú ni invitación la corta.
- **Red:** `Config.Red.Version` = 5.
- **Números míos, sin confirmar:** 0,6 de Pulso, 64 px de aire y 0,35 de seguimiento en interiores, 260 px para dar, 30 % de puertas de madera abiertas, una salida por terminal.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor ni con dos aparatos.

## ADR-136 — El mapa se descubre en cada expedición, el arma decide cuánto ve un enemigo y miras en más armas (pedido por el usuario el 24-dic-2026)
- **Mapa:** lo explorado y lo que enseña un terminal valen solo para esa expedición. Sustituye a «lo cartografiado se conserva al morir» de ADR-104. Desaparece `Perfil.Cartografia`; una partida vieja que la traiga carga igual y se ignora. La marca sí se guarda, una por nivel y cada una por su lado.
- **Salas que cambian:** cada versión de una celda suelta sale además girada o en espejo (`VersionesSala.<G>.<V>.Gira`), y cambian más celdas: 44 en el Nivel 0 (antes 26) y 51 en el Nivel 1 (antes 30). Las paredes y los pasos siguen fijos. Las zonas de botín no giran: sus cajas tienen sitio.
- **Equipar solo:** lo que compras, o coges con «Tomar», va a su hueco si está libre. Nunca cambia lo que llevas. Se apaga con la misma opción que ya había (Equipar al recoger).
- **Vista de los enemigos:** `Armas.<X>.Vista` multiplica su distancia de visión (sin él, 1). Con mira, además disparan de algo más lejos (la mitad de lo que ganan de vista). Oído, cono, reacción y a qué distancia te pierden no bajan nunca. Lo aplica solo `lsIA.conArma`.
- **Miras:** `Telescopica` vale también en un accesorio. Entre la del arma y la montada manda la más larga. La holográfica no lleva: solo mejora números.
- **Números míos, sin confirmar:** vista 1,7-1,8 (francotiradores), 1,25 (SK9), 1,2 (Cicatriz), 0,8-0,85 (subfusiles), 1,4 (mira larga montada); la SK9 y la Cicatriz ganan una mira corta.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-137 — Los francotiradores apuntan adonde vas a estar (pedido por el usuario el 24-dic-2026)
- **Problema (leído):** la Unidad pesada con SKD9 disparaba a donde estabas, con 6° de error y una bala a 325 px/s: andando en línea recta no te daba nunca.
- **Decisión:** `Armas.<X>.Tirador` (dato opcional; lo llevan SKD9, Halcón y Behemot) manda sobre `Combate.Arma` de quien la lleve. `Predice` = cuánto de tu movimiento adelanta; `Fija` = al final del aviso deja de seguirte y la línea roja engorda. Ese hueco es la defensa: cambiar de rumbo, parar, rodar o taparte.
- **Medido en `sim.js`** (300 px, 20 tiros por caso): quieto, andando recto o corriendo recto te da en 9 o 10 de cada 10; cambiando de rumbo o parando cuando la línea engorda, 0. Taparte corta el aviso y empieza de nuevo.
- **Con un amigo:** el espejo que te apunta a ti calcula el adelanto en tu pantalla; si no, el retraso de la red haría fallar siempre.
- **Números míos, sin confirmar:** `Fija` 0,25 s, error 1,5° (1° desde ADR-138), bala a 650 px/s. El daño no cambia.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor. La línea y el fijado los cambia ADR-138.

## ADR-138 — La línea del francotirador es el camino de su bala (EST-75, aprobado por el usuario el 25-dic-2026)
- **Problema (leído):** la línea iba al sitio previsto pero medía lo que había hasta ti: acababa en el vacío. Salía del centro del robot y no de la boca; la bala se desviaba hasta 1,5° después de marcar el centro; se guardaba un ángulo, y al moverse el robot se desplazaba; perderte un instante la reiniciaba.
- **Decisión:** la línea fina te sigue a ti. A `Fija` s del tiro se elige un punto (adonde vas a estar, con el error ya dentro), la línea salta allí, engorda y no se mueve, y el robot se para. Sale de la boca y llega al primer muro o al alcance del arma. La puntería compensa que la boca no esté en el centro.
- **Parpadeo:** `Config.IA.Apunta.Aguanta` (0,2 s): perderte menos que eso no reinicia el aviso. Taparte más sí lo corta.
- **Medido en `sim.js`** (20 tiros por caso, contra el cuerpo del jugador): quieto o en línea recta, 19 o 20 de cada 20, a 300 px de lado y a 400 px de arriba abajo; cambiando de rumbo o parando al engordar, 0. La bala no se separa de la línea.
- **Números míos, sin confirmar:** error 1° (antes 1,5°) y `Aguanta`. El daño, la velocidad y los 0,25 s de reacción no cambian. Los robots sin `Tirador` apuntan igual; su línea ahora también sale de la boca.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-139 — Robot francotirador y Unidad pesada con lanzamisiles (EST-76 y 77, aprobado por el usuario el 25-dic-2026)
- **Problema (leído):** ningún robot jugaba a distancia de verdad: los que llevaban francotirador avanzaban a buscarte como los demás. La Unidad pesada podía salir con francotirador y su misil era el tuyo.
- **Decisión, francotirador:** `RobotTirador` es un dato (copia del Guardia). Lo nuevo de la IA vale para cualquier tirador: con el jugador a menos de `Distancia.Minima` y sin sitio mejor, se aparta con `lsIA.escape`; `Tactica.Vigila` s: al perderte no va a buscarte, toma un sitio con tiro a donde te vio y espera.
- **Decisión, Unidad pesada:** solo `Arma_Lanzamisiles`, con `Combate.Arma.Proyectil` = `MisilRobot` (proyectil y explosión suyos; los del jugador no cambian). `Combate.Arma.Zona` 1: desde que elige el punto se pinta en el suelo lo que va a dañar (lo recortan los muros) y el misil explota allí aunque no choque.
- **Medido:** francotirador, se aparta en menos de 1 s y al perderte se queda a más de 300 px; misil de lleno 50 de vida o menos (de 100) y apartarse 115 px lo esquiva entero.
- **Números míos, sin confirmar:** todos los de `Enemigos.RobotTirador`, `Explosiones.MisilRobot` y el aviso de 1,1 s. Sale en Nivel 1 y Centro y, pocas veces, en la Escuadra.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-140 — Un robot malherido se retira y se cura con lo suyo (EST-78, aprobado por el usuario el 25-dic-2026)
- **Decisión:** pieza Retirada de `lsIA`, por datos (`Enemigos.<X>.IA.Cura`). Por debajo de `Vida` busca un sitio donde no le lleguen tiros y gasta un curativo de verdad: tarda y repara lo que dice el objeto (`Repara` = tanto por ciento de su vida). Si le dan, se corta y no lo gasta. Sin sitio en 7 s, pelea. Mientras se cura no dispara.
- **Quién:** Guardia (sellador), Asalto y Francotirador (kit). Uno cada uno. Lo que no gasta puede quedar en su cuerpo (`Suelta` 0,3). Escopeta, Relámpago, Cazador y Unidad pesada no: su papel es apretar.
- **Con un amigo:** la vida ya viajaba; un bit nuevo hace que el destello y el sonido salgan también en su pantalla.
- **Límite conocido:** al volver a un mapa, un robot guardado vuelve con su curativo.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-141 — Cazadores: un enemigo que elige a quién ataca (EST-79, aprobado por el usuario el 25-dic-2026)
- **Decisión:** pieza Objetivo de `lsIA`. Con `IA.Objetivos`, un enemigo pelea con todos los demás (bando `*<su nombre>`, que pone `lsMapa.seguir`). Puntúa a quien ve, oye o le acaba de dar: distancia menos ventajas (tú si te ve, quien le da, el que ya tiene) y se queda con la nota más baja. Lo piensa cada `Cada` s y recuerda `Memoria` s a quien pierde de vista.
- **Los demás no cambian:** siguen yendo al jugador más cercano, y los bandos a su rival. Solo contra un cazador, y solo si lo tienen a la vista y más cerca que tú, le contestan.
- **Daño entre enemigos:** `lsEnemigos.hostil(bandoA, bandoB)` es la única regla (balas, explosiones y golpes cuerpo a cuerpo, que antes no hacían nada a un rival). Entra como `Rival`: no cuenta como tuyo. `e.lsAgresor` = quién le dio el último.
- **Con un amigo:** las balas de un espejo ya no hieren a otros enemigos en su pantalla: se sumaban a las del dueño y el daño entre bandos contaba dos veces (fallo que ya estaba).
- **Fallo encontrado de paso:** en un mapa sin fin, una patrulla que andaba justo a media vuelta del jugador cambiaba de lado una y otra vez y se quedaba allí. `lsBucle` v2 deja 32 px de margen.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-142 — Robot élite: un enemigo que juega como tú (EST-80 y 81, aprobado por el usuario el 25-dic-2026)
- **Decisión:** `RobotElite` es un dato (copia del Asalto) que junta lo ya hecho: equipo real del jugador (7 conjuntos con dos armas de distinta familia), esquiva, cobertura, impulso, retirada con tres curativos y pelea con todos. Su dibujo es el del jugador en gris, con bufanda roja y pantalla ámbar (`Herramientas/arte_elite.py`, provisional), y rueda de verdad.
- **Lo nuevo, por datos y para cualquiera:** `Combate.Arma.Cambia` (saca la que mejor va a esa distancia, sin ir de una a otra), `Cargadores` (al acabarlos guarda esa arma; la última no se acaba nunca, para no dejarlo inofensivo), `Familias` (cuántos tiros por ráfaga según el arma) y `Combate.Distancia.PorArma` (pelea a la distancia de la que lleva en la mano).
- **Dificultad por decisiones:** 60 de vida (el Escopeta tiene 60, la Unidad pesada más) y 0,42 del daño de su arma, como un Asalto.
- **Medido con el juego entero en Node** (`Mapa_Nivel1`, 12 duelos por rival, sitios al azar): gana 12 de 12 al Guardia y al Vástago, 11 al Escopeta, 10 al Francotirador y al Skorn (sin perder ninguno), 8 al Asalto (1 perdido, 3 sin acabar en un minuto). A un jugador que se queda quieto sin disparar lo tumba en 10 s (el Asalto, en 17); uno que le dispara sin fallar casi nunca le gana, y sale con 7 u 8 décimas de su vida. El golpe cuerpo a cuerpo y el jugador son una imitación: el ajuste fino es en GDevelop.
- **Aparición:** `Encuentros.Ronda_Elite`, uno solo; una patrulla poco frecuente del Nivel 1 y rara en el Centro. **Premio:** su cuerpo, con tabla propia (`TablasLoot.Robot_Elite`), 60 % de dejar el arma y 45 % cada pieza, siempre con el tope de calidad del mapa.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-143 — Los pasos entre mapas también se reparten (EST-82, aprobado por el usuario el 25-dic-2026)
- **Problema (medido, 60 semillas):** los `Portal` se quedaban donde los puso el editor. La subida del Nivel 1 estaba siempre a 324 px de la salida fija (el mapa da la vuelta) y la vuelta del Centro, a 223 px de una entrada.
- **Decisión:** `Mapas.<Id>.Reparto.Pasos` {Entrada, Salida, Separacion}. `lsReparto.pasos` los coloca lo primero, con las mismas reglas que lo demás (azar con semilla, un sector cada uno, afloja la distancia hasta el 40 %). Las salidas ya se alejaban de los pasos. Si no cabe en ningún sitio, se queda en el del editor; `Fija` = 1 en la instancia lo deja siempre ahí. Un mapa sin `Pasos` no cambia.
- **Sitio válido:** 2 x 2 casillas libres con hueco alrededor, a las que se llega; los de pared, contra una pared vista de frente.
- **Al llegar por uno:** el jugador va con él (`scene.lsLlego`), y al volver sigue en el mismo sitio.
- **Medido (25 semillas por mapa):** de donde entras a un paso, 912 px como poco (antes 223); de un paso a una salida, 479 px como poco (antes 324 siempre en la subida); entre dos pasos, 1.202.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-144 — Dibujos provisionales de sigilo y de curarse (EST-83 y 84, aprobado por el usuario el 25-dic-2026)
- **Decisión:** se hacen con los dibujos que ya hay (`Herramientas/arte_jugador.py`): sigilo encogido con la pantalla tenue, andando y quieto; reparar con la pantalla verde y una cruz; sellar con la pantalla ámbar y chispas. Las dos últimas, andando y quieto.
- **Por objeto:** `Items.<Id>.Anim` = estado de `Animaciones.Player.Estados` (sin él, `Curar`). Hoy Cinta, Sellador y Placa usan `Sellar`.
- **Duración:** la animación sale de `Curacion.Usando`, así que dura lo que el objeto y se corta con él. Rodar manda. La máscara de choque es la misma que de pie.
- **Con un amigo:** `JugadorRemoto` tiene las mismas animaciones y su nombre ya viajaba.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-145 — Progreso por mapas extraídos y vendedor de mercancía al azar (EST-85 y 86, aprobado por el usuario el 25-dic-2026)
- **Problema:** los seis mapas abiertos son de prueba, así que «mapa abierto» no dice cuánto has avanzado; y no había ninguna tienda cuya mercancía cambiara.
- **Progreso:** `Perfil.Extraidos {<Mapa>: veces}`, que sube solo al extraer. `lsExpediciones.ganado()` da la mejor calidad de esos mapas; sin ninguno, la del primero de `Config.Expediciones.Salidas`. Una partida vieja empieza sin ninguno. Las tiendas de siempre no cambian: siguen con `tope()`. Con los mapas definitivos no hay que tocar código.
- **Mercancía:** `Vendedores.<Id>.Azar` (Articulos, MaxCategoria, Categorias, Calidad, Especial, Descuento, SinReferencia, Suelo, Fuera). `lsComercio` (pieza Tanda) sortea la tanda y la guarda en `Perfil.Tandas.<Id> {N, Lista}`; solo se renueva si han subido las extracciones. Morir, abandonar o salir y entrar no la cambia.
- **Precio:** el más barato de los demás vendedores (o `SinReferencia` x Valor) menos el descuento, que se fija al crear la tanda y no se suma al del banco. Nunca baja de `Suelo` x Valor, que está por encima de lo que paga cualquier vendedor: revender no da ganancia, y además lo comprado no se vende hasta extraerlo (ADR-084).
- **Cada artículo, una vez:** al cerrar el trato sale de la tanda, y si ya no está el trato entero se deshace.
- **Hoy:** `Ambulante` («Viajante»), en el mercado del Santuario. Los mapas definitivos cambiarán qué vende, no cómo.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-146 — Al acabar tu expedición mientras la de tu amigo sigue: esperar y mirar (EST-88 y 89, aprobado por el usuario el 25-dic-2026)
- **Problema:** quien volvía al Santuario y salía otra vez entraba en la misma expedición (tomaba la semilla del amigo); y al morir solo quedaba la pantalla de resultados.
- **Esperar:** `Perfil.Vuelta.Semilla` es la última expedición en la que entraste. Mientras un amigo siga en ella, salir está bloqueado y se dice por qué; se avisa cuando acaba. Cortar la conexión, uno u otro, también lo desbloquea. Está en `Perfil`, así que cerrar el juego no lo salta. La partida del amigo no cambia: si llevabas tú los enemigos, los toma él (ADR-117).
- **Mirar:** al morir del todo con un amigo en tu mapa, la pérdida se guarda en ese momento, y la pantalla de resultados espera. Tu robot, escondido, va con el suyo: así cámara, luces, techos y mapa sin fin funcionan sin código nuevo. Se deja con F, Enter o espacio, tocando el aviso, o solo cuando el amigo sale del mapa, muere o se corta.
- **No participas:** para los demás ya no estás (semilla 0); solo viaja `mi`, la semilla que miras, para que el dueño te cuente los enemigos de esa zona. Nada de lo que hagas llega a su partida.
- **Límites:** con varios amigos se mira a uno (el primero en pie); al cruzar él a otro nivel, se acaba.
- **Estado:** aceptada e implementada, simulada con pantallas y red de mentira; sin probar en el motor ni con dos aparatos.

## ADR-147 — Recuperar lo que trajiste si un amigo extrae (EST-90, aprobado por el usuario el 25-dic-2026)
- **Regla:** mueres y un amigo que estaba en tu expedición extrae: recuperas lo que sacaste del Santuario y aún llevabas al morir. El botín, nunca. En solitario se pierde todo, como siempre.
- **Qué cuenta como tuyo:** `Expedicion.BotinBase`, lo mismo que ya separa tu botín en los resultados. Lo que tiraste y volviste a coger, o lo que estabas dando a un amigo, no vuelve. Las armas vuelven sin balas y sin los accesorios que encontraste. Lo de la caja fuerte no se había perdido.
- **Una sola vez:** la lista se apunta en `Perfil.Vuelta.Lista` en el mismo guardado que la pérdida, y se vacía en el mismo que la entrega. Los objetos salieron del `Perfil` al partir, así que no hay copia posible. Al salir a otra expedición se olvida.
- **Desconectarse no da ventaja:** si se corta antes de que tu amigo extraiga, solo vuelve si os juntáis otra vez con él todavía en esa expedición o recién salido.
- **Marca:** `Estado.Recuperado` = 1 no se quita nunca. No se vende, no se junta con lo demás, y pasa a lo que salga de desarmarlo, fabricar con él o pagarlo en un trueque. Sobrevive al suelo, a las cajas, a darlo y al guardado.
- **Límite aceptado:** las balas recuperadas pierden la marca si se cargan en un arma y se sacan; valen menos de lo que costaron.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor ni con dos aparatos.

## ADR-148 — El élite entra a saquear como otro jugador, y todos se reponen (EST-93 y 94, pedido por el usuario el 25-dic-2026)
- **Problema:** el élite caía fácil, salía en una patrulla y no buscaba nada; un enemigo herido se quedaba herido.
- **Un jugador más:** misma vida que tú (100), un conjunto completo de piezas que protege igual que el tuyo, y sueltas todo: arma, piezas, balas y las curas que no gastó. `Mapas.<Id>.Incursor {Encuentro, Chance, Tarda, Distancia}` lo mete una vez por expedición en una entrada que no es la tuya, lejos de todos, con aviso; la semilla decide si sale y cuándo.
- **Qué hace:** `Enemigos.<X>.IA.Incursion` (pieza Incursion de `lsIA`): va de caja en caja, y cada cierto tiempo recibe una pista con error de por dónde andas. No sabe dónde estás: te tiene que ver u oír. Herido se cubre y se cura, como en ADR-140, ahora también si no estaba peleando.
- **Reponerse:** `Config.IA.Repone {Tras, Ritmo, Tope}`: cualquier enemigo al que dejas en paz recupera vida poco a poco, hasta el 80 %.
- **Medido (duelos simulados):** antes perdía 12 de 12; ahora gana 5 de 12.
- **Límites:** no se marcha por una salida ni recoge lo que tiras. El botín de las cajas que mira no desaparece: solo se apuntan.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-149 — Las armas de los robots sobreviven gastadas y los planos salen (EST-95 y 96, pedido por el usuario el 25-dic-2026)
- **Armas:** la que suelta un robot sale con la durabilidad de `Loot.Desgaste [min, max]`, no casi rota. Para que no sea dinero fácil, lo gastado se vende por menos: `Config.Reparacion.ValorRoto` es lo que vale a cero.
- **Planos:** `Config.Progreso.PlanoSobre` = 1 deja que un plano pase un color del tope del mapa, y los que ya sabes no salen. Más peso en las tablas de sala, jefe, élite y zona peligrosa.
- **Estado:** aceptada e implementada; `botin.js` mide que el riesgo siga pagando. Sin probar en el motor.

## ADR-150 — Edificios por pisos con el sistema de interiores (EST-97, pedido por el usuario el 25-dic-2026)
- **Problema:** los edificios eran de una planta y la ciudad de prueba, pequeña.
- **Decisión:** una planta alta es otro trozo del mismo mapa, cerrado, con su `ZonaTrigger` de `Interior` "Piso". Una escalera son dos `Portal` con `Destino` vacío que se nombran por `Llegada`. Nada de cambiar de escena, ni de colisiones por altura: luz, puertas, IA, guardado y amigo funcionan como en cualquier sala.
- **Quién lo sabe:** solo `lsInterior` (pieza Pisos). La IA pregunta `hacia` para ir de una planta a otra; el reparto cuenta las escaleras como pasos.
- **Si te vas por la escalera:** quien te ve cogerla te sigue. No es un botón de escape.
- **Generador:** `CASAS` con un 6.º dato, sus plantas; `EDIFICIOS` y plantilla «Ciudad». `Mapa_Centro` se ha rehecho: 144 x 112 tiles y 10 plantas altas. Cambia la regla de no ampliarlo hasta EST-05, porque el usuario lo ha pedido.
- **Límites:** la planta alta está en otro solar: en la calle se ve como un edificio cerrado y no se dispara de una planta a otra. A la ciudad se llega por el portal del Nivel 1; luego queda en la tele.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-151 — Lo que tiras al suelo lo recoge tu amigo (EST-98, pedido por el usuario el 25-dic-2026)
- **Decisión:** pieza Suelo de `lsRed`. Cada objeto que un jugador tira lleva un Id; los demás lo ven y lo cogen con F. Al recogerlo, el Id pasa a `SueloIdos` y desaparece para todos. Si coges solo una parte, lo que queda es un objeto nuevo. Conserva balas, desgaste, accesorios y marcas.
- **Qué no:** el botín suelto que trae el mapa sigue siendo de cada uno. Versión de red 6: los dos necesitan el mismo juego.
- **Límite:** si los dos lo cogen en el mismo cuarto de segundo, los dos se lo quedan, como en las cajas (ADR-134).
- **Estado:** aceptada e implementada, simulada con red de mentira; sin probar con dos aparatos.

## ADR-152 — El élite por módulos: energía, cautela y engaño; hasta tres, todos contra todos (EST-99 y 100, pedido por el usuario el 25-dic-2026)
- **Decisión:** lo que hace listo al élite son datos sueltos de `Enemigos.<X>.IA` que lee cualquier enemigo: `Energia` (barra como la del jugador, `Reserva` para la rodada), `Cautela` (cruzar rodando la esquina que vigilas), `Engano` (agacharse y levantarse para parecer otro jugador). Piezas Energia y Astucia de `lsIA`; la rodada (`rueda`) es una sola para todos los robots.
- **Engaño:** se corta con un tiro, aunque sea con silenciador; esquiva y, si insistes, va a matar.
- **Varios:** `Mapas.<Id>.Incursor` {Max, Otro}: `Otro` es la probabilidad de cada uno de más. Cada cazador es su propio bando.
- **Botín:** todo robot suelta el arma y las piezas que lleva, muy gastadas (`Loot.Desgaste`), y lo casi roto vale poco (`ValorRoto`).
- **Límite:** entre élites puede haber peleas largas. **Estado:** aceptada e implementada, simulada con duelos; sin probar en el motor.

## ADR-153 — Un sitio del mapa solo es de una cosa (EST-101, pedido por el usuario el 25-dic-2026)
- **Decisión:** `lsReparto` lleva una ocupación común de todo lo que pone (salidas, pasos, cajas, muebles, terminales, jefes, rondas, entradas). Quien coloque algo después pregunta a `lsReparto.hueco(scene, x, y, con)`, que da el sitio libre más cercano. Es regla de todos los mapas; cada uno solo pone sus números.
- **Qué no cambia:** el plano (paredes y salas) ni las semillas como sistema; sí cambia dónde cae cada cosa.
- **Estado:** aceptada e implementada; `reparto.js` falla si dos cosas se pisan. Sin probar en el motor.

## ADR-154 — Cada dedo es del botón donde empezó (EST-102, pedido por el usuario el 25-dic-2026)
- **Decisión:** `lsTactil` guarda de qué botón es cada dedo hasta que se levanta. Si un panel cambia los botones con el dedo puesto, ese dedo no pulsa el nuevo. Entre dos botones gana el más cercano. `datos.py` falla si dos se tocan (8 px) o si uno baja de 30 px de radio.
- **Estado:** aceptada e implementada, simulada; sin probar en un móvil. Quien haya movido sus botones conserva sus sitios.

## ADR-155 — La luz de cada jugador se ve en todas las pantallas (EST-103, pedido por el usuario el 25-dic-2026)
- **Decisión:** `lsNivel.alumbra` y `apaga` ponen luz y cono a cualquier dueño; `lsRed` (pieza Vista) lo usa con cada amigo. No viaja nada nuevo: sale del ángulo que ya se mandaba. Quien mira no alumbra.
- **Menos datos:** un enemigo que no cambia se repite cada 0,4 s, no en cada envío. Versión de red 7: todos necesitan el mismo juego.
- **Estado:** aceptada e implementada, simulada; sin probar con dos aparatos.

> Pedido por el usuario el 26-dic-2026 («Actualización integral»): ADR-156 a 166, EST-104 a 114, fases 273 a 283.

## ADR-156 — Levantar, ver el daño y volver a una partida (EST-104)
- **Por qué no se podía levantar a nadie:** la opción de ayudar era una fuente del selector que devolvía el sitio pero no el objeto (`obj`), y el selector la descartaba siempre. Nunca salía «Levantar».
- **Uno solo levanta:** con alguien ya en ello, al otro se le dice «Ya lo están levantando». Cada caída lleva su número: al acabar se levanta una vez, y lo hace el propio caído.
- **Daño:** cada uno resuelve lo suyo (ADR-116) y manda su vida; los demás ven su barra (`Config.Red.Marcas.Vida`), el destello y la reacción del golpe (`Config.Red.Golpe`). Nada se resta dos veces porque nadie resta por otro.
- **Volver tras un corte:** tu expedición sigue sola en tu pantalla y el juego vuelve a llamar durante `Segundos`; al entrar eres el mismo jugador (Codigo, Ficha), no uno nuevo. Pasado ese tiempo juegas solo y puedes llamar desde la pausa.
- **Volver tras cerrar el juego:** `Perfil.Reconexion` guarda una copia de tu `Expedicion` y tu sitio cada `Cada` s. Al cargar, el Santuario pregunta: volver o darla por perdida. Solo se vuelve si alguien sigue en esa expedición; si no, se dice y cuenta como abandonada. El anfitrión reserva tu sitio `Guarda` s. Datos: `Config.Red.Reconexion` {Segundos 120, Silencio 8, Guarda 900, Cada 10}.
- **Límites:** el anfitrión no puede volver, porque la partida es suya: al cerrarla, cada uno sigue solo en la suya. Cerrar el juego estando caído es perder la expedición. Si los dos registráis la misma caja justo durante el corte, puede duplicarse algo.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor. Ni con dos aparatos.

## ADR-157 — Una explosión hiere a cualquiera (EST-105)
- **Decisión:** `lsExplosivos` aplica el daño a todo lo que haya en el radio, una vez por explosión: quien la lanzó, sus compañeros, otros bandos y otros jugadores. Única excepción por datos, `Explosiones.<Id>.Propios` = 0 (el golpe del Capataz, que es su puño y no una bomba). Un amigo recibe la tuya por `lsRed` (pieza Explosiones), y cada pantalla resuelve a su jugador.
- **Cambia al jugar:** tus granadas, el pulso, el misil y las balas explosivas también te hieren a ti (`Jugador` = 1 en las ocho).
- **Huir:** pieza Explosivos de `lsIA`, con `Config.IA.Granada` para todos y `Enemigos.<X>.IA.Granada` para afinar. Ven o reconocen la granada tras un tiempo de reacción, eligen salida contando paredes y otras explosiones, y luego siguen con lo suyo. El élite reconoce también las suyas, no la lanza si le va a dar, y mira que la salida no sea un callejón.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor. Versión de red 9: todos necesitan el mismo juego.

## ADR-158 — Un portal se cruza juntos y se cierra (EST-107)
- **Decisión:** `lsViaje` (Sis_Expedicion). F junto a un portal pide el viaje. Si todos los que están en pie en este mapa están a `Rango` px y en su mismo lado, sin pared en medio, empieza la cuenta (`Cuenta` s; `Solo` si vas solo); si falta alguien, espera. Quien se aparta la reinicia; F otra vez, o apartarse quien la pidió, la cancela. Al acabar viajáis a la vez, el portal se desvanece y queda cerrado para todos (`Expedicion.Mapas.<Id>.Pasos.<IdPortal>`), y el del otro lado también al rato de llegar. Datos: `Config.Viaje`.
- **Quién manda:** la cuenta es de quien la pidió, y va en su estado; si la piden dos, vale la del número más bajo. Si se cae de la partida, se cancela; si ya ha llegado al otro lado, vas detrás.
- **Excepción:** un portal cerrado se abre para quien se quedó separado de su compañero (volvió de un corte), y solo para él.
- **Consecuencia:** ya no se vuelve al nivel anterior por el mismo portal. Las escaleras de un edificio (ADR-150) no son un viaje y siguen igual.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor. Ni con dos aparatos.

## ADR-159 — Accesos rápidos por categoría (EST-108)
- **Decisión:** pieza Accesos de `lsInv`. Curar, Tratar y Granada (`Config.Accesos.Lista`); un toque usa lo que más conviene y mantener (`Mantener` s) abre un selector que elige sin gastar. Lo elegido se recuerda en `Perfil.Accesos`; lo automático nunca lo pisa.
- **Cómo elige:** Curar puntúa lo que sobra, lo que falta, el tiempo y cuántos quedan (`Pesos`). Tratar solo mira estados que tienes, por `Estados.<Id>.Prioridad`; `Urgente` (una fuga grave) manda sobre tu preferido. Granada usa la última elegida y, si se acaba, otra que lleves.
- **Sustituye** a las tres ranuras (`Perfil.Rapido`, `Config.UsoRapido`, `Input.Rapido` y `Uso1-3`), que ya no existen. De una partida vieja solo pasa la granada como preferida.
- **De paso:** la célula rápida nunca se podía usar (se miraba solo la vida); ya sirve si te falta energía.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-160 — Habilidades del jugador por datos: la embestida (EST-109)
- **Decisión:** `Config.Jugador.Habilidades.<Id>`; la primera, `Embestir` {Distancia 56, Velocidad 480, Enfriamiento 1.6, Coste 12, Dano 20…}. Vive en `lsMovimiento`, con las mismas reglas de acciones que rodar, y pega una vez a cada enemigo que toca. Para en la primera pared: se mueve a pasos cortos, no salta.
- **No sustituye a rodar:** recorre la mitad y no te hace intocable.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-161 — La mochila lleva lo suyo dentro (EST-110)
- **Decisión:** los bolsillos (4x3) y la mochila puesta son zonas de la misma lista (`Expedicion.Mochila`, `e.Seccion`: "", "Bolsa", "Llavero"). Todo lo que ya sumaba, gastaba o guardaba esa lista sigue valiendo. Al soltar, guardar o dar una mochila, lo de dentro va en `Estado.Contenido`.
- **Mochila en mochila:** cada una dice cuáles acepta (`Items.<Mochila>.Guarda`, solo más pequeñas). Vacías, las que quepan; con cosas dentro, `Config.Mochilas` {Llenas 1 a la vez, Profundidad 1}. Son copias, nunca referencias: no hay ciclos. En los bolsillos no entra ninguna y al almacén entra vacía (lo de dentro se guarda aparte).
- **Cambia el espacio:** antes la mochila sustituía a los 12 huecos; ahora se suma.
- **Partidas de antes:** si llevabas mochila, todo queda en ella en el mismo sitio (`Perfil.Migraciones.Bolsas`). Nada se borra; lo que no quepa va al almacén o a `Perfil.Excedente`.
- **Si mueres**, se pierde con lo de dentro; si cambias de nivel, lo que dejaste en el suelo sigue en su mapa.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-162 — Llavero (EST-110)
- **Decisión:** módulo `Llavero` del Santuario, como la caja fuerte: `Config.Llavero.Tamanos` (4 y luego 8 casillas). Las llaves van solas a él; sin el módulo, a los bolsillos, como siempre. Las puertas las buscan donde estén (`lsInv.llevas`).
- **Riesgo:** no es la caja fuerte: al morir, las llaves se pierden.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-163 — «Tu expedición» y encargos por nivel (EST-111)
- **Decisión:** el panel de la derecha tiene pestañas: equipo, expedición y salidas. La de expedición (`lsMisiones.filasExpedicion`) reúne nivel, tiempo, bajas, cajas y el progreso de cada encargo.
- **Encargos:** `Misiones.<Id>.Mapa` = el nivel donde se hacen; el Encargado enseña una pestaña por nivel y otra general para los que valen en cualquiera. Sin `Mapa`, o con uno que no existe, caen en la general: ninguna misión guardada se pierde.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-164 — Cada robot busca el sitio de su arma (EST-112)
- **Problema:** las distancias eran del robot, no del arma: con otra arma peleaba como si llevara la suya.
- **Decisión:** `Config.IA.Posicion` = perfiles Corta, Media y Larga según el alcance útil del arma (la mitad si dispara varios perdigones). Cada uno da distancias, táctica y cobertura; lo que un robot escriba en `Combate.Distancia`, `IA.Tactica` o `IA` manda campo a campo. Se recalcula al cambiar de arma. Sustituye a `Combate.Distancia.PorArma`.
- **Corta:** se acerca de cobertura en cobertura y busca tu lado (`Tactica.Aborda`). **Larga:** guarda distancia, y si le persigues corre hacia atrás disparando y evita los callejones (`Tactica.Retrocede`).
- **Medido (simulado):** el de corta pasa 3,0 s a la vista al acercarse, y 5,8 s si va recto. Perseguido en una sala cerrada, el de larga mantiene 114 px de media, antes 73.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-165 — El arma avisa cuando se rompe (EST-113)
- **Decisión:** sonido propio `ArmaRota`, con prioridad, en el disparo que la deja a cero, y una vez; apretar el gatillo después suena a «no se puede». Pasa por `lsSonido` (volumen, distancia).
- **Quién más:** las armas de los robots no se gastan peleando; solo la tuya puede romperse. La de un amigo no la oyes.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor.

## ADR-166 — La interfaz táctil ocupa el móvil y reparte el sitio (EST-114)
- **Problema:** en un móvil alargado el juego salía con franjas a los lados, y las casillas medían lo mismo que en el ordenador.
- **Pantalla:** con el táctil, `Config.Tactil.Pantalla` = "scaleOuter" (modo del motor): siempre se ven 1280 x 720 o más, y solo crece el lado que sobra. Todo dato de sitio sigue escrito para 1280 x 720; `lsDatos.ancla` pega cada tercio a su lado. `lsDatos.sitio` ya devuelve anclado.
- **Inventario:** la casilla es la mayor que cabe (tope `Config.Tactil.Inventario.Celda`), contando bolsillos, mochila puesta, piezas y panel de la derecha. En un móvil 20:9 pasa de 36 a 50 px; en 16:9, a 40. Para ganar ese sitio, los accesos rápidos no salen en el inventario táctil (se eligen manteniendo su botón o en las opciones del objeto) y el almacén se ve por partes, con Subir y Bajar.
- **Dedos:** botones de 36 px o más de alto; al rozar varios gana el más cercano; lo que arrastras va por encima del dedo (`Alza`); un toque que no se mueve no mueve nada. La X de cerrar tiene su margen propio a la derecha.
- **Selector de accesos:** casillas de 76 px que encogen si hay muchas, para no llegar a los botones.
- **Límite:** en el menú principal vale desde que se carga la opción; en una tableta 4:3 las casillas casi no crecen, porque manda el ancho.
- **Estado:** aceptada e implementada, simulada; sin probar en el motor. Comprobado que nada se pisa ni se sale en 1280 x 720, 1600 x 720 y 1280 x 960. Sin probar en un móvil.

## ADR-167 — Los mapas se generan por sectores (EST-116 a 118)
- **Problema:** un mapa entero salía de una sola receta: ni zonas distintas, ni sitios que evitar o buscar.
- **Decisión:** se amplía `backrooms.py` con `sectores.py`: regiones conectadas, cada una con su papel, riesgo y reglas de construir. Formas en `niveles/reglas.py` y dibujos en `niveles/estructuras.py`: son datos.
- **Compatibilidad:** sin `SECTORES` en la ficha, los muros salen idénticos (`val/planos.py` lo comprueba en cinco mapas). Niveles 0 y 1 sin tocar.
- **Límites:** 60 intentos de reparto y error claro. Un plano tarda alrededor de 0,1 s.
- **Descartado:** otro generador aparte y generar paredes dentro del juego.
- **Estado:** dirección aprobada por el usuario (27-dic); implementada y simulada. Sin jugar a mano.

## ADR-168 — El reparto lee el papel del sector (EST-119)
- **Problema:** `lsReparto` trataba igual todo el mapa; el riesgo no pagaba ni avisaba.
- **Decisión:** pieza `Sectores` de `lsReparto`: los pesos de `DatosGame.Papeles` multiplican a los de siempre. Un sector puede tener varios papeles y la semilla elige. Sin salidas libres ni entradas en alto riesgo, y a cada salida libre se llega sin cruzarlo.
- **Botín:** mejor caja, nunca más calidad: `RarezaMax` sigue mandando.
- **Compatibilidad:** un mapa sin sectores reparte lo mismo que antes, comprobado con 25 semillas en cada uno.
- **Estado:** aprobada, implementada y simulada.

## ADR-169 — Varios planos por mapa, elegidos por la semilla (EST-121)
- **Problema:** un mapa con un solo plano se aprende en pocas partidas.
- **Decisión:** cada plano es una escena; `lsDatos.escena(mapa, semilla)` dice cuál. `Mapas.<Id>.Escena` sigue siendo la identidad del mapa para selector, portales, misiones y red. La semilla se decide al partir, no al cargar.
- **Por qué no otra cosa:** GDevelop pinta los tilemaps y sus colisiones desde la escena; montarlos en juego obligaría a rehacer lo que ya funciona.
- **Consecuencias:** la cartografía va por plano y tu marca se borra al empezar en un mapa con varios. La versión de `lsRed` sube a 11: dos amigos necesitan la misma versión del juego.
- **Estado:** aprobada, implementada y probada en el motor sin ventana; con dos aparatos, sin probar.

## ADR-170 — Catálogo de estructuras, tiles propios en filas nuevas (EST-123)
- **Problema:** se reciclaban los mismos muebles y paredes para todo.
- **Decisión:** el catálogo son datos en `estructuras.py`; los dibujos nuevos van en las filas 8-11 del atlas, solo en temas con `Props`. `val/datos.py` compara entre mapas solo los tiles sólidos menores de 64.
- **Compatibilidad:** las fichas sin lo nuevo dan el mismo plano que antes.
- **Estado:** implementada; el arte es provisional.

## ADR-171 — Grupos de enemigos por papel de sector (EST-124)
- **Decisión:** `DatosGame.Grupos`, pieza `Grupos` de `lsReparto`, mismo cupo por sector. Una ronda guarda su recorrido en `Colocacion.Ruta` (`*x,y;x,y`), que entiende `lsIA` (v36): aguanta guardar y volver sin estado nuevo. No hay un segundo sistema de enemigos.
- **Estado:** implementada y simulada.

## ADR-172 — Altura simulada con bordes y subidas (EST-125)
- **Decisión:** la altura es dibujo más conectividad: el borde es un tile sólido bajo y solo se sube por tiles de escalera o rampa. Sin variable de nivel.
- **Por qué:** una altura real obliga a cambiar tiro, vista, navegación y cartografía; antes de eso se consulta.
- **Límite:** sin pasos por debajo ni ventaja de altura.
- **Estado:** prototipo.

## ADR-173 — La embestida del élite es un patrón, no una IA aparte (EST-126)
- **Decisión:** el élite usa el patrón `Embestida` que ya había, con dos datos nuevos: `Empuja` y `Astuta` (cuándo le conviene). El golpe con el arma y el arma baja al agacharse van en `lsArmas.sostener`, igual para todos.
- **Estado:** implementada y simulada.

## ADR-174 — Tiempo máximo por mapa (EST-127)
- **Decisión:** `Mapas.<Id>.Tiempo`; lo gastado vive en `Expedicion.Mapas.<Id>.Reloj`. A cero, mueres sin que un amigo te pueda levantar. No corre en pausa ni en cinemáticas.
- **Límite:** cerrar el juego a media expedición sigue la regla de siempre; el reloj no cuenta fuera del juego.
- **Estado:** implementada; los minutos son una propuesta.

## ADR-175 — Final y túnel dibujados por código (EST-127 y 128)
- **Decisión:** `lsDimension` dibuja grietas, rotura y túnel con un Shape Painter; no captura la pantalla. `lsResumen` espera a que acabe. El túnel es una cinemática de `lsCine` con tope de espera.
- **Estado:** implementada; vista en el motor sin ventana.

## ADR-176 — Equipo mínimo con salida de emergencia (EST-129)
- **Decisión:** sin arma, munición, curación y armadura no se sale, salvo que no haya forma de conseguirlo. «Equipar rápido» usa lo tuyo, luego el kit gratis y al final la tienda más barata; gastar pide una segunda pulsación.
- **Por qué:** sin la excepción, una partida sin créditos quedaría bloqueada.
- **Estado:** sustituida por ADR-178 (fase 297).

## ADR-177 — Dos alturas y estructuras abiertas (EST-130)
- **Decisión:** amplía ADR-172 con una segunda altura (tile 85), con las mismas reglas de borde y rampa, y `Abierta` = 1 para que una colina no se trate como edificio.
- **Límite:** igual que ADR-172: sin ventaja de altura.
- **Estado:** prototipo.

## ADR-178 — Equipar rápido con plantillas; salir sin lo recomendado es solo un aviso (EST-131)
- **Decisión (pedida por el usuario):** el jugador monta tres plantillas y «Equipar» pone lo que tenga de la elegida, sin elegir por él ni gastar. Comprar lo que falta es otro botón. Salir a un mapa nunca se impide: avisa una vez.
- **Cómo:** `Perfil.Plantillas` es aditivo (sin subir versión; se sanea al cargar). Se guarda qué objeto es, no una pieza concreta: al equipar se toma la que esté más entera y con más accesorios. La pantalla es una parte propia del inventario (`Config.UI.Paneles.equipar.Propio`), porque el panel de filas no sirve para una rejilla.
- **Límite:** la plantilla no recuerda los accesorios montados en un arma.
- **Estado:** implementada; vista en el motor sin ventana, sin jugar a mano.

## ADR-179 — Varios consumibles por plantilla y ventanas del HUD (EST-133 y 134)
- **Decisión (pedida por el usuario):** en una plantilla, Curar, Tratar y Granada son listas `[{Id, N}]`; la forma de antes, `{Id, N}`, se lee igual (aditivo, sin subir versión). Cada cambio pide guardar un segundo después del último, para no escribir en cada clic. Misiones, amigos y tiempo se dibujan en un solo bloque con los colores del HUD; `lsTiempo` ya no dibuja, solo cuenta.
- **Rendimiento:** medido con el motor real sin ventana y sin dibujar, en Nivel 1 y Búnker: unos 3 ms de lógica por fotograma, de los 16,7 que hay. Lo más caro son las sombras del motor (0,4 ms) y separar enemigos de paredes (0,2 ms). No se toca: ganar tan poco no compensa el riesgo. Lo que cuesta dibujar en un equipo real sigue sin medir (EST-12).
- **Límite:** no se puede poner nombre a una plantilla (se ve el de su arma); los accesorios del arma siguen sin recordarse.
- **Estado:** implementada; vista en el motor sin ventana, sin jugar a mano.

## ADR-180 — La plantilla recuerda los accesorios y tiene nombre (EST-135)
- **Decisión (pedida por el usuario):** en un hueco de arma, `Piezas {<Ranura>: ItemId}`; una ranura sin poner se deja como esté. `P<n>.Nombre`, hasta `Config.Preparacion.LargoNombre` letras. Aditivo, sin subir versión.
- **Cómo:** al equipar se toma primero el arma que ya los lleve; si falta alguno, se monta uno suelto. No se desmonta otra arma guardada: quitarle piezas sin avisar sería peor que decir que falta. El nombre se escribe en un campo del navegador puesto encima del botón: es la única forma de que salga el teclado del móvil, y el motor no oye las teclas mientras está activo (comprobado leyendo su código y escribiendo en el motor real).
- **Estado:** implementada; vista en el motor sin ventana. Sin probar en un móvil real.

## ADR-181 — Con un amigo, las salidas y el reloj de expedición son de todos (EST-136)
- **Problema:** cada pantalla contaba sola. «Abre en» y «Llega en» decían tiempos distintos (quien entra más tarde, quien pausa, quien cae), y una salida llamada o encendida por un amigo seguía cerrada en la tuya.
- **Decisión:** pieza `Salidas` de `lsRed`. Vale el reloj que más lleva y nunca baja; la corriente y la llamada más antigua valen para todos. Pagar, enlazar y extraer siguen siendo de cada uno. Las oleadas de una salida ruidosa las pone solo quien lleva los enemigos: si no, saldrían dobles.
- **Consecuencia:** los mensajes cambian, `Config.Red.Version` 11: los dos necesitan esta versión. La duración de los resultados es la de la expedición, no la de cada uno.
- **Estado:** implementada; simulada con la red de mentira de `red.js`. Sin probar con dos aparatos.

## ADR-182 — Un Director que coordina, no un sistema nuevo (EST-138)
- **Decisión (pedida por el usuario):** `lsDirectorExpedicion` decide si pasa algo, qué y dónde, y se lo pide a las librerías que ya lo hacen. Lo que puede pasar son datos (`DatosGame.Acontecimientos`). No llama a mapas ni escenas por su nombre.
- **Cómo:** evalúa una vez por segundo; los dados salen de la semilla; su estado vive en `Expedicion.Mapas.<Id>.Director`, nada en `Perfil`. Un grupo lejano es solo un sitio y unos sonidos hasta que te acercas: así el mundo parece activo sin simular enemigos de más.
- **Descartado:** mover a los eventos de `lsMisiones` dentro del Director. Funcionan, los usan las misiones y no estorban.
- **Límite:** en mapas abiertos hay menos variedad de ambiente. Con un amigo: ADR-184.
- **Estado:** implementada; simulada con `val/director.js` y vista en el motor sin ventana, sin jugar a mano. Detalle y límites: `Docs/42`.

## ADR-183 — Una categoría para los mapas definitivos y otra para los de prueba (EST-141)
- **Decisión (pedida por el usuario):** el selector tiene dos pestañas: `Sectores`, vacía, donde irán los mapas que se queden, y `Pruebas`, con los diez de ahora. Los diez salen desde el vendedor de expediciones (Centro solo se alcanzaba por el Nivel 1). El generador crea los mapas nuevos en `Sectores`. Una pestaña vacía se ve y dice que aún no hay mapas; el panel abre en la primera que tenga alguno.
- **Problema que destapó:** las tiendas vendían hasta la calidad del mejor mapa **abierto**. Al abrir Centro habrían pasado a vender dorado desde el principio, y cualquier mapa futuro movería las tiendas sin querer.
- **Decisión:** `Config.Expediciones.Tienda` (3, lo mismo que había con el Nivel 1 abierto) y, por encima, lo que gane el jugador al extraer (`ganado()`).
- **Estado:** implementada; simulada y vista en el motor sin ventana.

## ADR-184 — Con un amigo, el Director es de todos (EST-140)
- **Problema:** dirigía solo el juego que mueve los enemigos, mirando solo a su jugador. El otro veía los enemigos, pero no las cajas, luces, sonidos, avisos ni señales, y algo podía nacer delante de él. `Docs/42` decía que el botín se veía en las dos pantallas: era falso.
- **Decisión (pedida por el usuario):** sigue dirigiendo uno. Cuenta con todos los que están en pie (sectores pisados, distancias, salidas, peleas, cámara) y manda su estado entero en el mensaje de `lsRed` (`dr`). El otro pone solo lo que se ve o se oye (`Ve` en `EFECTOS`) y las cajas; los enemigos ya le llegaban. Si quien dirige se va, el otro sigue por donde iba.
- **Descartado:** que cada pantalla decida por su cuenta con la misma semilla. Los dos juegan distinto y saldrían cosas distintas.
- **Límite:** una puerta trabada sigue siendo solo de uno (podría encerrar al otro); si llega un amigo, se suelta. Quien mira tras morir no ve las luces del Director.
- **Consecuencia:** `Config.Red.Version` 12: los dos necesitan esta versión.
- **Estado:** implementada; simulada (`director.js` y `red.js`). Sin probar con dos aparatos.

## ADR-185 — Las librerías `ls*` no pasan a una extensión (EST-143)
- **Problema:** GDevelop copia el código de los externos en cada escena que los enlaza. Con 14 escenas, el juego exportado lleva 26 MB de código (6 MB comprimidos) cuando distinto hay unos 3.
- **Medido (1-ene, motor 5.7.290, Chromium sin ventana):** con los 176 bloques JS en una extensión, 13 MB (2 comprimidos). El arranque no mejora: 0,5-0,6 s en las dos y, con el procesador frenado 4 veces, 1,0 s ahora y 1,1 con la extensión. Memoria, 25 y 21 MB.
- **Decisión:** se queda como está. Solo se ganarían unos 4 MB de descarga y habría que rehacer las herramientas y pruebas que leen los externos. Retirar mapas de Pruebas da lo mismo sin tocar nada (unos 2 MB de código por escena).
- **Para llevar un sistema a otro juego** ya está `Herramientas/piezas.py`. Las cuatro extensiones de la tienda (Health, AdvancedProjectile, Flash y CameraShake) se usan y se quedan.
- **Revisar si** el juego final pasa de diez escenas de mapa.
- **Estado:** aceptada; medida, sin cambios en el juego.

## ADR-186 — El editor de contenido aprende las reglas del propio proyecto (EST-144)
- **Problema:** en el PC del usuario no hay Python ni Node: los `nuevo_*.py` no los puede usar él, y el árbol de variables de GDevelop no avisa de una errata.
- **Decisión (pedida por el usuario):** una página suelta, sin instalar ni dependencias, que lee y escribe el archivo desde Chrome o Edge. Qué es válido no está escrito en ella: al abrir mira los valores que ya hay (si todos los de un campo son Ids de `Items`, es una referencia a `Items`). Un campo nuevo sale solo. Lo poco que no se puede adivinar va en `PISTAS`.
- **Seguridad:** no guarda con errores, ni si el archivo ha cambiado desde que se abrió; relee lo escrito; «Volver al original» lo deja como al abrirlo.
- **Límite:** comprueba referencias, números y rangos, no todo lo que mira `val/datos.py`. No borra lo que ya existía ni cambia Ids: eso puede romper guardados y mapas.
- **Estado:** implementada; probada en Chromium (`val/editor.js`). Sin probar en el PC del usuario.
