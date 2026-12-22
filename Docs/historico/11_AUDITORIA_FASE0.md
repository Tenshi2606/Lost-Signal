# 11 — Auditoría técnica y de diseño (13-dic-2026)

Auditoría de solo lectura de `Lost_Signal_Extraction.json` (SHA-256 `1ee10ea1…90c3`, coincide con la fila de `09`; = salida de la fase 25). Sustituye a `01`–`03` como descripción **vigente** del proyecto (esos describen `Lost_Signal.json`, congelado y ya borrado del disco; siguen en git, `8dd703d`). El plan de trabajo está en `08`; las decisiones que esperan aprobación, en `07` (ADR-017 a ADR-023).

Leyenda: **[H]** hecho comprobado leyendo el JSON, el repo o ejecutando un script · **[Hip]** hipótesis · **[NV]** no verificable estáticamente (requiere ejecutar en GDevelop). Nada de lo que aquí se llama "probado" se ha jugado en el motor: lo único ejecutado fue `val/sim.js` (simulación sin motor, ver §1) y `val/mapa.py` / `val/enemigos.py`.

Clasificación: KEEP · POLISH · ADAPT · REFACTOR · REPLACE · MISSING · INVESTIGATE.

## 1. Diagnóstico general

**Qué es hoy:** una base de extracción PvE single player, jugable en teoría, con el bucle Santuario → mapa(s) → extraer/morir → Santuario implementado de punta a punta y casi todo el contenido ya movido a datos. No es un prototipo suelto: tiene un modelo de datos coherente, validadores y generadores.

**Cifras [H]:** GDevelop 5.6.289 · 4 escenas (`Menu_Principal`, `Santuario`, `Mapa_Gasolinera`, `Mapa_Mina`) · 20 eventos externos (carpetas `0 Escenas`…`6 Expedicion`) · 11 diseños externos de UI · 9 extensiones instaladas (SmoothCamera, Health, AdvancedProjectile, UUID, PanelSprite*, Flash, SpriteToggleSwitch, CameraShake; el proyecto no define ninguna propia, no se ha comprobado su origen [Hip: de la tienda]) · 10 variables globales · **28 bloques JS, 142 188 caracteres** (no 20 / 80 K como dice `CLAUDE.md`) · 35 objetos (`Items`), 6 armas, 5 enemigos, 2 jefes, 2 mapas, 8 tablas de loot, 5 tipos de contenedor, 3 vendedores, 4 transiciones, 4 sonidos, 2 estados negativos.

**Lo que funciona bien [H]:**
- Contenido = datos: `DatosGame` con 19 ramas; ningún evento ni JS escribe en `DatosGame` (comprobado en acciones de variable de eventos; en JS, búsqueda por patrón sin coincidencias, no es prueba exhaustiva). Las 4 capas de estado (Definiciones / Perfil / Expedición / Presentación) se respetan.
- Referencias cruzadas sanas: `TablasLoot`, `Vendedores`, `Enemigos.TablaLoot`, `Contenedores.TablaLoot` apuntan a objetos/tablas que existen; todos los `Link` resuelven; 150 recursos declarados con su archivo en disco; sin nombres de objeto duplicados por escena.
- Pruebas: `val/sim.js` (62 KB, ejecuta el JS real extraído del JSON con dobles de `gdjs`) **pasa** contra el JSON actual (ejecutado en esta auditoría: "OK simulacion: …", 30 áreas listadas). `val/mapa.py` y `val/enemigos.py`: SIN ERRORES.
- Herramientas Python para enemigo y mapa nuevos (`Herramientas/`), con validadores.

**Lo que preocupa:**
1. **Mucha lógica vive en JS monolítico** (ver §4) y el repo no contiene ni las fuentes ni la simulación que la protege.
2. **Nada se ha probado en el motor** desde la fase 8 [NV]; hay dos bugs abiertos sin reproducir (§4.6).
3. **Faltan sistemas de diseño completos:** misiones/eventos, fabricación, progresión permanente (§2, filas 3, 11, 13). Sin ellos el bucle "gestionar recompensas" es solo vender.
4. **Documentación desfasada:** `01`–`06` y `08` hablan de Señal, perks, oleadas, director; `CLAUDE.md` (§1 "fase 8", §2 "1 archivo, 3 escenas, 16 externos", §8b #5 "16 de 23 sin icono") no refleja el estado real.

## 2. Inventario de sistemas y estado

Estado: completitud (qué parte del sistema esperado existe) · Mant. = mantenibilidad · Riesgo = riesgo de modificarlo.

| # | Área / sistema | Dónde vive [H] | Completitud | Mant. | Riesgo | Clase |
|---|---|---|---|---|---|---|
| 1 | Flujo de escenas | `Menu_Principal` → `Santuario` ↔ `Mapa_*`. Mapas = 1 enlace a `Escena_Mapa` (14 externos); `Santuario` enlaza 12 externos a mano | Alta | Alta (mapas), Media (Hub) | Bajo | KEEP + POLISH |
| 2 | Expedición y persistencia | `Sis_Expedicion` (4 JS), `lsMapa` v3, `Sis_Guardado*`; `Perfil` v3 (solo se guarda el Santuario); `Expedicion` no se guarda | Alta | Media | Alto | KEEP; política de versión: ADAPT (ADR-019); guardado real: INVESTIGATE |
| 3 | Santuario y progresión permanente | Hub con alijo, 2 cajas, 3 vendedores, selector de mapa. `Perfil` = posición, equipo, mochila, alijo, créditos, contadores. **Sin mejoras permanentes, niveles ni desbloqueos** | Santuario Alta; progresión **nula** | Alta | Bajo | Santuario KEEP; progresión **MISSING** |
| 4 | Inventario, alijo, equipo | `lsInv` v8 (`Sis_Objetos`, 12 KB) + `Sis_Inventario` (**un bloque de 25 KB**: dibujo, arrastre, tienda, armado, robot) | Alta (sin rotar, sin dividir pilas) | Libs: Alta · UI: Baja | Alto | `lsInv` KEEP; UI: REFACTOR (ADR-022) |
| 5 | Loot y definición de objetos | `DatosGame.Items` (35), `TablasLoot` (8), `Contenedores` (5), `Sis_Contenedores` | Alta | Alta | Bajo | KEEP; **28 de 35 objetos sin icono** [H] → POLISH |
| 6 | Armas, proyectiles, combate | `DatosGame.Armas` (6), `Sis_Armas` (75 eventos + 1 JS), accesorios, feedback por arma, `AdvancedProjectile` | Media | Media | Medio | POLISH/ADAPT. Todas `TipoProyectil=Bala` y `TipoEfecto=Ninguno`; anim `BalaExplosiva` con 0 sprites; **sin arma cuerpo a cuerpo** (Látigo retirado) → MISSING parcial |
| 7 | Jugador y estadísticas | `Sis_Jugador` + `lsRobot` (integridad, piezas, armadura, estados), `salud.js`, ruido | Alta | Media | Medio | KEEP. Stats permanentes: MISSING |
| 8 | Enemigos y jefes | `lsEnemigos` v6, IA por cono/oído (`ia_enemigos`, 10 KB), distancia, 5 enemigos + 2 jefes (variantes de un objeto base) | Media-alta | Media | Medio | KEEP + POLISH. Variantes con otro dibujo exigen editor; jefes sin barra de vida (CLAUDE §8b #13) |
| 9 | Spawns y encuentros | Colocados a mano + `ZonaTrigger`/`EnemySpawner` (una vez, sin respawn) + jefe por probabilidad | Media | Media | Medio | ADAPT: encuentros no son datos |
| 10 | Mapas, tiles, colisiones | Tilemap (Suelos/Colisiones/Traspasables/Decoraciones, celda 32), generadores Python (`gasolinera.py`, `mina.py`), `val/mapa.py` | Media | Media | Medio | ADAPT: dos flujos incompatibles (ADR-021) |
| 11 | Misiones y eventos | Búsqueda de la palabra en JSON/JS: 0 resultados [H] | 0 | — | — | **MISSING** |
| 12 | Interfaces y HUD | 11 diseños externos, HUD de vida/munición en objetos + JS, inventario dibujado con rectángulos en JS, táctil opcional, textos en `DatosGame.Textos` (12 pantallas) | Media | Media | Medio | POLISH (`Texto_Vida` pequeño; sin probar en móvil [NV]) |
| 13 | Economía y fabricación | `Valor × FactorCompra`, 3 vendedores, `Coste` en material (trueque), `Perfil.Creditos` | Economía Media; **fabricación 0** | Alta | Bajo | Economía KEEP; fabricación **MISSING** |
| 14 | Audio, efectos, animaciones | 28 `PlaySound` en eventos, `lsSonido` (4 sonidos por datos), `Feedback` por arma, 4 transiciones; **ninguna acción de música en eventos** [H]; 14 audios en recursos | Media-baja | Alta | Bajo | POLISH; música/ambiente MISSING |
| 15 | Rendimiento | 12 / 9 / 6 luces (Gasolinera / Mina / Hub), 13 `ForEach` en `Sis_Enemigos`, `toJSObject()` en bloques por fotograma | — | — | — | **INVESTIGATE** (§4.5) |

## 3. Mapa de dependencias

Orden de ejecución de una escena de mapa (`Escena_Mapa`, el orden de los enlaces es el orden real [H]):

```
Sis_Input → Sis_Objetos(lsInv, lsSonido) → Sis_Expedicion(inicio, lsMapa, Portales, Jefes) → Sis_Contenedores
 → Sis_Inventario → Sis_Jugador(lsRobot) → Sis_EstadosGame → Sis_Escena_Transicion → Sis_UI_HUD
 → Sis_Jugador_Mapa(daño, ruido) → Sis_Armas → Sis_Enemigos(lsEnemigos, IA, spawn, cuerpos) → Sis_Mundo_Comun → Sis_Guardado
```
`Santuario` enlaza: Input, Objetos, Jugador, EstadosGame, Transición, HUD, Mundo_Comun, Contenedores, Comercio, Inventario, Guardado_Carga, Guardado. `Sis_Menu_Comun` se incluye desde Menu_Principal y EstadosGame; `Sis_Config_AudioVideo` desde Sis_UI_HUD.

Acoples reales (todos [H], leídos en el código):
- **Librerías creadas de forma perezosa** dentro de bloques que corren cada fotograma (`if (!game.lsX || game.lsX.version !== n) game.lsX = {…}`). Cada bloque asume que otro ya la creó: `lsInv` (Sis_Objetos) debe ir antes que casi todo; `lsMapa`, `lsJefes`, `Portales` dependen de `runtimeScene.lsExpedicion`; `lsRobot` (en `Sis_Jugador`) lo usan inventario, HUD, daño y `Sis_Jugador_Mapa`. Si se reordenan los enlaces, falla en silencio (cada bloque hace `return` si falta su librería).
- Convención de versión inconsistente: `version` (lsInv, lsMapa, lsEnemigos, lsComercio, lsSonido) vs `v` (lsRobot).
- **Estado por cadenas:** todo el código accede a `Expedicion`, `Perfil`, `DatosGame` con `getChild("…")` literales (stringly-typed). Un renombrado de variable no da error: da `undefined`/0. Solo lo atrapan `val/sim.js` y los validadores.
- Datos → código: `DatosGame.Mapas.<Id>.Escena`, `Enemigos.<Obj>` = nombre de objeto, `Contenedor` anima por nombre de arma, `Cuerpo` anima por nombre de enemigo, `UI_Inv_Icono` anima por `Icono`. Añadir contenido exige además trabajo de editor en 1–4 objetos.
- Enemigos: cada uno es una **copia** de objeto (12 variables + Pathfinding) dentro del grupo `Enemys`; plantilla `Skorn`, vigilada por `val/enemigos.py`.
- Todo asume un único `Player` (`getObjects("Player")[0]`).

## 4. Problemas arquitectónicos prioritarios

1. **Pruebas y fuentes fuera del repo [H].** `git ls-files`: no hay `val/sim.js`, `validate.py`, `vars.py`, `ovars.py`, `js/*.js` ni los `faseNN.py`. Viven en la carpeta compartida del proyecto (`lost-signal-contenido/scripts/`, `lost-signal-supervivencia/scripts/`). `CLAUDE.md` exige que `val/sim.js` pase tras cada cambio, pero en el repo no se puede ejecutar. El JSON es la única fuente de verdad del JS; las copias `.js` son artefactos generados.
2. **Política "nativo primero" contradicha por la práctica [H].** `CLAUDE.md` §3.8 y ADR-008 (propuesta, nunca aprobada) dicen eventos primero. Realidad: 28 bloques / 142 K caracteres; `Sis_Inventario`, `Sis_Expedicion`, `Sis_Objetos`, `Sis_Contenedores`, `Sis_Comercio` son 1–8 eventos de comentario y el resto JS. El usuario decidió (ADR-015/016) "eventos para lógica simple, JS libre para lo complejo". Hay que alinear la regla escrita con la decisión real (ADR-018).
3. **Monolitos JS.** `Sis_Inventario` = 25 263 caracteres en un bloque (20 `toJSObject`, 15 `fromJSObject`, 3 `JSON.stringify`); `ia_enemigos` 10 K; `Sis_Contenedores` 10 K. Difíciles de revisar en el editor de GDevelop y sin tests unitarios por función (solo la simulación global).
4. **Higiene del repo [H].** `Lost_Signal_Extraction.json.autosave` (1,3 MB) está versionado; no hay `.gitignore` (ADR-012 pedía ignorarlo); 218 PNG en la raíz, 95 no declarados como recurso (`CLAUDE.md` dice ~120), 53 con nombre `NNN sin título_…`. El usuario pidió no borrar PNG: no se propone borrar.
5. **Rendimiento sin medir [NV].** Código por fotograma que copia estructuras: p. ej. `lsRobot.cfg()` hace `toJSObject()` de `Supervivencia` y `modulos()` de `Equipo` en cada llamada de `Sis_Jugador`; la IA hace `Math.random` y `getObjects` por fotograma; `Sis_Enemigos` mantiene 13 `ForEach` (todos filtran por variable primero según fase 23, [Hip] no re-verificado). `Sis_Inventario` usa `JSON.stringify` para detectar cambios (¿solo con el inventario abierto?: INVESTIGATE). 27 luces en total repartidas en 3 escenas (el usuario decidió dejarlas). No hay ninguna medición con el profiler.
6. **Bugs abiertos sin reproducir** (memoria del proyecto y `CLAUDE.md` §8b): "la segunda caja no se lotea" y "Skorn que reaparece fuera de la Mina". Hay interruptores de diagnóstico (`ConfigGame.Debug.Cajas`, `Debug.Mapa`); faltan los registros del usuario.
7. **Versionado de guardado ad hoc.** `Perfil.Version` = 3 desde la fase 4 aunque el perfil ha cambiado (Creditos, huecos de equipo, `Estado.Piezas`, mochila): se resolvió con carga tolerante (campos ausentes → valores por defecto). Funciona, pero contradice `CLAUDE.md` §7 ("incrementar VersionActual") y no está decidido [ADR-019].
8. **Restos de datos.** `DatosGame.Mapas.<Id>.Combate/Temp` (estado de ejecución dentro de definiciones) y rama global `Mapa` duplicada; `Tarjeta` (tipo `llave`) solo sale de la tabla `Prueba` y no tiene uso desde que se retiraron puertas; `BalaExplosiva`/`TipoEfecto` sin uso. INVESTIGATE antes de tocar: `CLAUDE.md` §3.4 exige mapear referencias dinámicas.
9. **Dos flujos de mapa que se pisan.** Los mapas se *generan* con Python (reescriben tiles e instancias). Si el usuario pule un mapa en el editor y alguien regenera, se pierde. Hoy el flujo "correcto" no está escrito (ADR-021).
10. **Documentación** (ver §1 punto 4).

## 5. Qué conservar y pulir

| Sistema | Acción | Motivo |
|---|---|---|
| Modelo `DatosGame` / `Perfil` / `Expedicion` y `Input.*` | KEEP | Contenido por datos, 0 escrituras en definiciones |
| `lsInv` (objetos, cuadrículas, huecos, stats de arma) | KEEP | Única puerta para crear/mover instancias; simulado |
| `lsMapa`, portales, estado multi-mapa | KEEP | Resuelve el viaje entre mapas con un contrato claro |
| Loot por tablas, contenedores, búsqueda, cuerpos | KEEP | Todo en datos |
| `lsEnemigos` + IA + `Herramientas/nuevo_enemigo.py` + `val/enemigos.py` | KEEP + POLISH | Alta reutilización; pulir jefes (barra) |
| Supervivencia/integridad (`lsRobot`) | KEEP | Contrato claro; cachear configuración tras medir |
| Transiciones, sonidos y feedback por datos | KEEP | Patrón a imitar para audio/FX |
| `Escena_Mapa` (mapa = 1 enlace) | KEEP | Añadir mapas es barato |
| Iconos de objetos | POLISH | 28/35 sin imagen |
| HUD (`Texto_Vida`), táctil | POLISH | Probar en dispositivo real [NV] |
| `Santuario` (12 enlaces sueltos) | POLISH | Mismo patrón que `Escena_Mapa` (sin reorganizar escenas hoy) |

## 6. Qué necesita refactorización

- `Sis_Inventario` (25 KB): partir en piezas con responsabilidad única (dibujo, arrastre/reglas, panel de arma, tienda, robot). **No tocar hasta tener pruebas de la UI** y aprobación (ADR-022). Riesgo alto.
- Arranque de librerías: concentrar la creación de `lsInv/lsMapa/lsEnemigos/lsComercio/lsSonido/lsRobot` en un punto y unificar `version` (ADR-020). Riesgo medio: el orden de enlaces hoy lo hace implícito.
- Cache de configuración por fotograma (`cfg()`, `huecos()`, `toJSObject` de ramas de `DatosGame`): **solo después de medir** (no es refactor sin evidencia).
- Guardado: política de versión explícita (ADR-019), no reescritura.
- Restos de `DatosGame.Mapas.*.Combate/Temp` y rama `Mapa`: limpieza previa a mapear referencias.

## 7. Herramientas de creación de contenido: qué hay y qué falta

¿Añadir contenido obliga a tocar lógica? **No** en lo que ya es datos; **sí hay trabajo de editor** en lo gráfico. Estado por tipo:

| Contenido | Hoy | ¿Toca lógica? | Falta |
|---|---|---|---|
| Objeto/loot/contenedor/vendedor/accesorio/mochila/armadura | Entrada JSON en `DatosGame` (a mano en el editor o por script) | No | Validador de datos cruzado; script `nuevo_item`; icono (animación en `UI_Inv_Icono`) |
| Arma | `Armas.<X>` + `Items.Arma_X` + animación en `Arma`, `Contenedor`, `UI_Inv_Icono` + munición | No, pero **4 sitios** y es fácil olvidar uno (sim.js verifica animaciones del inventario) | `nuevo_arma.py` + validación (hoy no existe) |
| Enemigo (variante) | `Herramientas/nuevo_enemigo.py` + `val/enemigos.py` | No | OK. Enemigo con arte propio: editor |
| Jefe | `DatosGame.Jefes` + `Mapas.<Id>.Jefes` | No | Barra de vida de jefe |
| Mapa | Generador Python (copiar `mina.py`) + `nuevo_mapa.py` + `val/mapa.py` | No | Flujo escrito generador↔editor; vista previa sin Pillow no existe |
| Encuentro | Instancias en el mapa; zona = `ZonaTrigger`+`EnemySpawner` con `IDZona` | No, pero no es dato reutilizable | **MISSING:** definiciones de encuentro (tipos, cantidades, condiciones) en `DatosGame` |
| **Misión / evento** | No existe | — | **MISSING** (diseño primero, ADR-023) |
| **Receta / fabricación** | No existe (el trueque `Coste` del vendedor es lo más parecido) | — | **MISSING** |
| Interfaz | Diseño externo `UI_*` en editor; textos en `DatosGame.Textos` | Sí para pantallas nuevas; inventario es JS | Convención de pantalla nueva documentada |
| Audio | `Sonidos` + `lsSonido` por datos; música: nada | No | Música/ambiente por mapa como dato (`Mapas.<Id>.Musica`) |

Conclusión: **no se necesita editor propio ni framework.** Lo que falta son (1) un validador único de datos en el repo, (2) 2–3 scripts `nuevo_*` del mismo estilo que los existentes, (3) tener `val/` y fuentes JS dentro del repo y (4) los datos de misión/receta/encuentro cuando se diseñen. Las herramientas actuales (JSON en editor + scripts Python + sim) son suficientes mientras el contenido se mantenga en `DatosGame`; el límite real es el trabajo gráfico en editor (animaciones), que ningún script evita.

## 8. Arquitectura objetivo (gradual, sin reescribir)

Se mantiene `05` como principios; esta es la concreción mínima:

1. **Capas de datos** (ya cumplidas): `DatosGame` (lectura) / `Perfil` (guardado) / `Expedicion` (run) / presentación. **Añadir:** `Perfil.Progreso` (mejoras y desbloqueos del Santuario) y, si se aprueba, `Perfil.Misiones` (estado) con definiciones en `DatosGame.Misiones`/`Recetas`. Ningún sistema nuevo escribe en `DatosGame`.
2. **Una librería JS por dominio** (`lsInv`, `lsMapa`, `lsEnemigos`, `lsComercio`, `lsSonido`, `lsRobot` + futuras `lsMisiones`, `lsFabricacion`), con `version` uniforme y un arranque único. Los externos `Sis_*` son finos: orquestan y leen datos.
3. **Eventos para decisiones de juego y para lo que el diseñador toque a menudo; JS para geometría, bucles y estado complejo, siempre con comentario de cabecera y cubierto por `sim.js`** (ADR-018). Sin extensiones propias.
4. **Contenido nuevo = datos + (si es gráfico) una animación con el nombre del dato.** Cada tipo con un script `nuevo_*` y un validador (`val/datos.py`) que corre en cada cambio.
5. **Pruebas dentro del repo:** `val/` (sim + validadores) y las fuentes `js/` generadas, con el JSON como fuente de verdad (ADR-017).
6. **Orden de enlaces documentado y comprobado** (un test que falle si una librería falta o se crea tarde).
7. **Multijugador:** no se construye nada. Las únicas "precauciones" ya existentes y suficientes son `Input.*` único y separación Perfil/Expedición. Un solo `Player` es una limitación aceptada.

## 9. Qué no se verificó

- Nada en el motor: guardado/carga real, rendimiento, táctil, comportamiento de luces/tilemaps, los dos bugs abiertos.
- Origen de las 9 extensiones y si GDevelop las reporta como actualizables.
- Que las copias `.js` de la carpeta compartida coincidan con el JS embebido (la simulación se ejecutó contra el embebido).
- No se consultó documentación web nueva: no se propone ninguna capacidad del motor que el proyecto no use ya.
