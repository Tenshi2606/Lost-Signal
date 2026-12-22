# 08 — Roadmap

> **Vigente: la sección "Roadmap por etapas" (auditoría 13-dic-2026, ver `11`).** Todo lo que sigue después es **histórico** (plan de migración desde `Lost_Signal.json`, fases 0–6 de ese plan; la mayoría quedó superada por las fases 1–25 del trabajo real, resumidas en `10`).
> Decisiones en `07` (ADR-017 a ADR-023, aceptadas el 14-dic-2026). Una etapa = una o varias sesiones pequeñas y verificables; no mezclar refactor, funcionalidad y balance (CLAUDE.md §3.6).
> Campos: **Sis**=sistema · **Hoy**=estado actual · **Prob**=problema · **Obj**=objetivo · **Trab**=trabajo · **Dep**=dependencias · **Ries**=riesgos · **Prio** (P0 crítica … P3) · **Dif** (S/M/L) · **Acep**=criterios de aceptación · **Pruebas**.

## P5 — IA de enemigos centralizada (22-dic-2026; `Docs/20` §0, ADR-038)
- ☑ **F0–F5** en las fases 97 (`lsIA`, navegación, comportamientos, ataque, perfiles, `Debug.IA`) y 98 (escena `Prueba_IA`, `SkornTorreta`). **Sin probar en GDevelop** (`Docs/12`, tabla fases 97-98).
- ◐ **Navegación por tamaño real** (fases 99-100, ADR-039, `Docs/21`): `lsNav`, `lsIA` v2, laboratorio de 15 salas en `Prueba_IA`, `Sis_Enemigos` en 11 grupos. Paso por huecos pequeños **confirmado por el usuario en GDevelop** (22-dic); el resto de la tabla de `Docs/12`, no.
- ☑ Fases 101-102: huella por máscara (bug de `getAABB`), muros con tiles completos, efectos de enemigos por datos. El paso está confirmado; faltan los efectos.
- ☑ **Fase 103** (ADR-040): `lsArmas` y equipo comunes a jugador y enemigos; `RobotGuardia`, `RobotAsalto`, `RobotEscopeta` (provisionales). **Fase 104**: `Prueba_IA` rediseñada, 16 salas + laboratorio. **Fase 105**: limpieza y orden de Sis_Jugador, Sis_Jugador_Mapa y Sis_Armas. Falta probar en GDevelop (`Docs/12`).
- ☑ Márgenes exactos (elegido por el usuario; `lsNav` v2, `Docs/21` §3). ☑ Robots armados (`Docs/21` §7). ☐ Balance de los robots con partidas reales; sprite propio.
- ☑ **Fases 129-130** (`Docs/26` y `27`, ADR-062 y 063): niveles en 2D con luz y sombras, Nivel 0 y 1 más grandes, Santuario iluminado, puertas, cajas provisionales, número de vida centrado; fuera el 3D, Gasolinera y Mina. Falta probar en GDevelop (`Docs/12`). ☐ Arte definitivo de puertas y cajas.
- ☑ **Fases 126-128** (`Docs/26`, ADR-058 a 061): temas de 32 tiles, Nivel 0 y Nivel 1, zonas de botín y HUD en bloques (los muros 3D se quitaron en la 129). Falta probar en GDevelop (`Docs/12`). ☐ Arte definitivo de los temas (hoy provisional). ☐ Más niveles.
- ☑ **Fases 121-125** (`Docs/25`, ADR-055 a 057): gestor de sonido, efecto de tele por datos, estamina, recarga en el jugador, limpieza y carpetas de `assets/`. Falta probar en GDevelop (`Docs/12`). ☐ Sonidos y música definitivos (hoy provisionales).
- ☑ **Fase 120**: el menú parpadeaba y la ficha de comparar cortaba el juego (visto por el usuario en GDevelop). Corregido; falta que lo confirme.
- ☑ **Fases 116-119** (`Docs/24`, ADR-051 a 054): jugador creado por código, almacén General para todo, ficha de comparar, menús y opciones por datos. Falta probar en GDevelop (`Docs/12`). ☐ Música; ☐ sprites de los objetos sin icono.
- ☑ **Fases 111-115** (`Docs/23`, ADR-045 a 050): variables de enemigos por estructuras, restos de robot como panel de equipo, muerte por fases con revivir, entradas al azar, cámara y cinemáticas. Falta probar en GDevelop (`Docs/12`). ☐ Algo del juego que reviva al jugador; ☐ cinemáticas de jefes.
- ☑ **Fases 106-110** (`Docs/22`, ADR-041 a 044): fuera tiradores y `Prueba_IA`; balas por tramo; datos por categorías, `Arma2` y botín; `lsFx` y sonido por distancia; cobertura; robots en Gasolinera y Mina. **Sin probar en GDevelop** (`Docs/12`).
- ☐ Medir en el motor con `Debug.IA` y ajustar balance (`Reaccion`, `Busqueda`, `Avisa`) en una sesión aparte.
- ☐ IA propia de jefes: solo está el hueco (`lsIA.PERFILES`).

## Consolidación (19-dic-2026; plan aprobado en `Docs/historico/17`, un PR por bloque; orden C → A → B → E → F → D → I → G → H; no se empieza un bloque sin validar el anterior)
- Fase 73 (bloque B, PR): peso y carga (`lsInv.peso`, `lsStats.carga`, `Config.Peso`, `CargaMax`). Sin probar en GDevelop (`Docs/12`, tabla fase 73).
- Fase 70 (bloque A, PR): búsqueda individual de botín, panel de saqueo sin pausa (`lsInv` v19, `Config.Saqueo.Revelar`). Sin probar en GDevelop (`Docs/12`, tabla fase 70).
- Fase 69 (bloque C, PR): rodar gratis fuera de combate (`Rodar.CosteFuera` 0; `lsMovimiento.coste` usa `Expedicion.Combate.Activo`). Sin probar en GDevelop.

## Supervivencia, interacción y saqueo (19-dic-2026; un PR por bloque, ver `Docs/10`)
- ☑ **A** durabilidad opcional por datos (armas por bala, chalecos por daño absorbido), rotos sin efecto, suelo/guardado, reparación de todo el equipo y panel «Estado del equipo» (fase 62; sin probar en GDevelop)
- ☑ **B** integridad persistente (`Perfil.Robot`: extraer no cura, morir = `Supervivencia.TrasMuerte`, hoy entero) y servicio médico por datos (`lsComercio.filasMedico`, panel `medico`; se abre desde el NPC en C) (fase 63; sin probar en GDevelop)
- ☑ **C** diálogo común de NPC por datos (`Vendedores.<Id>.Dialogo`, catálogo `Config.NPC.Opciones`), reutiliza tienda, médico, encargos, módulos y mesa (fase 64; sin probar en GDevelop)
- ☑ **D** saqueo contextual (selector común cajas/cuerpos/suelo, rueda, selección estable) y recogida con tiempo por datos (fase 65; sin probar en GDevelop)
- Fase 66 (bloque E, PR): resumen de expedición. `Expedicion.Inicio` y `Resultado` ampliado con datos reales; panel `resumen` (lsExpediciones v3) que abre Sis_Comercio una vez al volver. Sin recompensas (las misiones se cobran en el Santuario). Sin probar en GDevelop.
- Fase 67 (bloque F, PR): textos largos con un solo patrón en el inventario (`texto` con ancho/alto y `apila`): filas, botones, ficha, ficha flotante, ayuda; fuera los cortes por número de letras; lsComercio v10 (ficha del NPC sin reparto a mano). Sin probar en GDevelop.
- Fase 68 (bloque G, PR): movimiento revisado en conjunto; rodar 0,18 → 0,22 s (~103 px) y `Config.Ruido.Rodar` 70 (rodar agachado ya no es silencioso). Resto de valores igual (justificado en Docs/10). Sin probar en GDevelop.

## Estabilización y pulido (19-dic-2026; un PR por bloque, ver `Docs/10`)
- ☑ **B3** pestañas del almacén: el clic recoloca el panel en el mismo fotograma (fase 56; sin probar en GDevelop)
- ☑ **B2** un solo almacén físico: fuera la caja Prueba_2; Prueba_1 abre el alijo de Tab (fase 57; sin probar en GDevelop)
- ☑ **B1** una sola estación de trabajo con categorías (Medicina, Armas, Armaduras, Consumibles, Reparación) en el almacén (fase 58; sin probar en GDevelop). Reparación de armas: propuesta, sin implementar
- ☑ **B4** movilidad: correr gratis fuera de combate, sigilo alterna con C, rodar ~85 px sin encadenar (fase 59; sin probar en GDevelop)
- ☑ **B5** selector por conexiones (Santuario → Salidas, resto por portales) y ficha del mapa (fase 60; sin probar en GDevelop)
- ☑ **B6** contador del botín de la expedición en el inventario (fase 61; sin probar en GDevelop)

- ☐ **C** pulido visual: pendiente de que el usuario pruebe B1–B6 en GDevelop y diga qué textos o paneles se ven mal (sin captura no se puede medir el texto real). Candidatos: indicador visible del sigilo en el HUD, imágenes de los mapas (`Mapas.<Id>.Imagen`), panel de estadísticas.
- ☑ **D** pruebas manuales de B1–B6, recorrido completo y muerte en `Docs/12`.
## Rediseño del Santuario (19-dic-2026; plan completo en `Docs/historico/16`, ADR-030..035 en `Docs/07`, estado: propuesta hasta aprobación)
Orden aprobado por el usuario: **S0 → S1 → S3 → S3b → S4 → S5 → S6 → S2 → S7.** Un PR por bloque; pruebas en tres niveles (estática = validadores, simulación = `sim.js`, GDevelop = `Docs/12`). Criterios y pruebas por bloque: `Docs/historico/16` §F.
- ☑ **S0** documentación: ADR-030..035, este roadmap, orden de arranque en `Docs/13`. Sin cambios de juego. Prerrequisito de S1: probar en GDevelop las fases 31–45 (tabla de abajo).
- ☑ **Santuario nuevo** (fase 55): Santuario 48x48 según el boceto del usuario (cinco salas redondas, pasillo central, plaza); sin probar en GDevelop; reparto de salas = mi lectura del dibujo
- ☑ **S7** panel de lista común por datos: `Config.UI` (fase 54; sin probar en GDevelop; falta panel de estadísticas y pestañas del panel)
- ☑ **S2** rodar (Espacio), estado de combate y capa temporal de lsStats (fase 53, ADR-035; sin probar en GDevelop: colisión del rodar a 20 FPS pendiente)
- ☑ **S6** índice de mapas generado + centro de expediciones (fase 52, ADR-034; sin probar en GDevelop; sin imagen ni «Preparar equipo»)
- ☑ **S3c** almacén por secciones con cuadrícula propia, General siempre abierta (fase 51, ADR-036; sin probar en GDevelop)
- ☑ **S1** `lsStats` v1 + `Config.Jugador.Base` (fase 46, sin cambio de juego; sin probar en GDevelop) · ☑ **S3** cupos por categoría, terminal = almacén, migración de cajas (fase 48; sin pestañas de filtro; sin probar en GDevelop) · ☐ **S3b** quitar las cajas del Santuario · ☐ **S3c** almacén por secciones con cuadrícula propia (ADR-036, propuesta: espera aprobación) · ☑ **S4** módulos + fachada `lsProgreso` (fase 49; sin `ModuloSlot` ni estaciones; sin probar en GDevelop) · ☑ **S5** pestañas de categoría en el almacén, estación Taller por módulo, reparación de pago (fase 50; sin `Categoria` de recetas; sin probar en GDevelop) · ☐ **S6** índice de mapas + centro de expediciones · ☐ **S2** combate, rodar, agacharse · ☐ **S7** UI común.

### Estado de prueba en GDevelop de las fases 31–45
Probadas por el usuario: fases 1–30 (`Docs/12`, fases 26–30). **Ninguna de la 31 a la 45 se ha probado en el motor**; el usuario dijo "de momento todo funciona bien" antes de la fase 40. Pasan la simulación y los validadores.
| Fase | Qué es | Prueba en `Docs/12` |
|---|---|---|
| 31 | librerías `ls*` con `version` y orden de arranque (`val/librerias.py`) | no hace falta (se ve al arrancar sin errores de consola) |
| 32 | `DatosGame.Encuentros` + `ZonaTrigger.Encuentro` | sin tabla: entrar en una zona con encuentro y ver que salen enemigos |
| 33 | mejoras permanentes, Ingeniero, Mina cerrada hasta comprar el permiso | sí (9 pasos) |
| 34 | misiones (4 objetivos, Encargado, HUD) | sí |
| 35 | HUD reordenado | sí |
| 36 | fabricación por recetas | sí |
| 37–38 | parpadeo de tiles: transparencias con histéresis; z de `Colisiones` | sí |
| 39 | eventos externos en grupos (solo orden visual) | no: abrir los externos en el editor y ver que cargan |
| 40 | daño a enemigos centralizado y proyectiles por datos | sí |
| 41 | mesa de trabajo, lista de encargos, precios, doble toque | sí |
| 42 | idiomas (inglés/español) | sí |
| 43 | sin luces, inglés por defecto | sí |
| 44 | limpieza de recursos y archivos sin uso | no: abrir el proyecto y buscar recursos rotos |
| 45 | intro de logo, menú Jugar/Opciones/Extras | sí |

## Estado (14-dic-2026)
Hecho: **0.1** (ADR-017), **0.2** (`.gitignore`: `*.autosave`, `__pycache__`), **0.3** (CLAUDE.md al día), **1.1** parcial: fases 26-30 probadas en GDevelop por el usuario (`Docs/12`); **2.1** (ADR-020, fase 31, `val/librerias.py`), **3.3** (ADR-021: `nuevo_mapa.py` no rehace mapas existentes). ADR-017..023 aceptadas.
Pendiente que depende del usuario/motor: **1.2** línea base con el profiler (sin ella no se optimiza: 2.5), confirmar el alcance de la alfa (`Docs/historico/14_ALCANCE_ALFA.md`, ADR-023).
Hecho también: **B2 = 3.1** `val/datos.py` (ids cruzados de items, armas, munición, accesorios, piezas, loot, contenedores, vendedores, enemigos, jefes, mapas, estados, sonidos, iconos y huecos; probado con datos rotos a propósito).
Hecho: **B3 = 3.4** (fase 32) `DatosGame.Encuentros` + `ZonaTrigger.Encuentro`; sin chance ni jefe (los jefes ya van por `Mapas.<Id>.Jefes`). Sin probar en GDevelop.
Hecho: **B4 = 3.2** `nuevo_item.py` / `nuevo_arma.py` (copian uno existente, no sobrescriben, rechazan erratas, guardan solo si `val/datos.py` pasa; opción `--loot`).
Hecho: **B5 = 4.1** progresión (fase 33): mejoras permanentes (alijo, descuento, extracción rápida), desbloqueo de mapas y de ventas. Sin probar en GDevelop.
Hecho: **B6 = 4.2** misiones (fase 34): 4 tipos de objetivo, máx. 3, consolidación al extraer, Encargado, HUD. Sin probar en GDevelop.
**Etapa actual: integración (Docs/historico/15).** **Siguientes bloques (orden):** B4 = 3.2 `nuevo_item.py`/`nuevo_arma.py` → (alcance alfa confirmado) B5 = 4.1 progresión mínima → B6 = 4.2 misiones mínimas → B7 = 4.3 fabricación mínima. Cada bloque: un PR, con objetivo, contratos, criterios, validaciones, riesgos y estado de pruebas.

## Roadmap por etapas

### Etapa 0 — Red de seguridad y documentación fiel (sin cambios de gameplay)
**0.1 Pruebas y fuentes en el repo** — **Sis** herramientas. **Hoy** `val/sim.js`, validadores y fuentes `js/` solo en la carpeta compartida. **Prob** la prueba obligatoria no se puede ejecutar desde el repo. **Obj** que cualquier sesión corra la validación completa con `git clone`. **Trab** copiar `val/` a `Herramientas/val/`; `extraer_js.py` que vuelca el JS embebido (ADR-017). **Dep** ADR-017. **Ries** bajo. **Prio** P0 · **Dif** S. **Acep** `node Herramientas/val/sim.js Lost_Signal_Extraction.json` imprime OK y `python Herramientas/val/*.py` SIN ERRORES en un clon limpio. **Pruebas** ejecutarlos; romper a propósito un nombre de variable y ver que fallan.

**0.2 Higiene del repo** — **Sis** git. **Hoy** el `.autosave` (1,3 MB) está versionado; no hay `.gitignore`. **Prob** el autosave del editor ensucia diffs y puede pisar trabajo. **Obj** historial limpio. **Trab** `.gitignore` con `*.autosave`; `git rm --cached` del autosave (no se borra del disco); **no** se tocan los PNG. **Dep** ADR-012 (aprobar/cerrar). **Ries** bajo. **Prio** P1 · **Dif** S. **Acep** `git status` limpio tras abrir y guardar en GDevelop. **Pruebas** abrir el proyecto en GDevelop y guardar.

**0.3 Documentación y CLAUDE.md al día** — **Sis** docs. **Hoy** `01`–`06` describen el proyecto original; `CLAUDE.md` §1/§2/§8b desfasados. **Obj** que una sesión nueva no tenga que re-auditar. **Trab** (parcial hecho: banners en `01`–`03`, `11`, ADR, `09`) reescribir `CLAUDE.md` §1, §2 y §8b con cifras reales y condensar `01`–`06` cuando se apruebe archivarlos. **Dep** ninguna. **Ries** nulo. **Prio** P1 · **Dif** S. **Acep** cifras de `CLAUDE.md` = las de `11` §1. **Pruebas** revisión del usuario.

### Etapa 1 — Verificar en el motor (antes de construir más)
**1.1 Pasada manual completa y bugs abiertos** — **Sis** todo el bucle. **Hoy** sin abrir en GDevelop desde la fase 8 [NV]; bugs: "segunda caja no se lotea", "Skorn reaparece fuera de la Mina". **Prob** deuda de verificación acumulada de ~17 fases. **Obj** lista verde/roja real. **Trab** guion de prueba (Santuario → Gasolinera → Mina → extraer / morir / cerrar a mitad / guardar-cargar / táctil) con `Debug.Cajas` y `Debug.Mapa` activos; registrar consola. **Dep** el usuario abre el proyecto. **Ries** descubrir roturas. **Prio** P0 · **Dif** M. **Acep** guion ejecutado, cada fallo con log y reproducción. **Pruebas** manuales en editor y en el exportado web.

**1.2 Línea base de rendimiento** — **Sis** rendimiento. **Hoy** sin mediciones. **Obj** cifras (fps, ms/fotograma) en Gasolinera, Mina y Santuario, escritorio y móvil. **Trab** profiler de GDevelop; anotar en `11`. **Dep** 1.1. **Ries** bajo. **Prio** P1 · **Dif** S. **Acep** tabla con fps mínimos y las 5 funciones más caras. **Pruebas** profiler.

### Etapa 2 — Pulido de cimientos (sin funcionalidad nueva)
**2.1 Convención y orden de librerías** — **Sis** `ls*`. **Prob** orden implícito, `v` vs `version`. **Trab** unificar nombre; test en `sim.js` de orden (ADR-020). **Dep** 0.1, ADR-020. **Ries** medio. **Prio** P2 · **Dif** S. **Acep** `sim.js` falla si una librería se usa antes de existir. **Pruebas** sim + previsualizar las 4 escenas.

**2.2 Política de guardado y prueba real** — **Sis** persistencia. **Prob** versión ad hoc; guardado nunca probado en motor [NV]. **Trab** aplicar ADR-019, escribir en `06` el contrato de `Perfil`, prueba de ida y vuelta con partida real. **Dep** 1.1, ADR-019. **Ries** medio (pérdida de partida). **Prio** P1 · **Dif** S. **Acep** guardar, cerrar, cargar: mismo alijo, mochila, equipo, créditos, cajas. **Pruebas** manuales en 3 slots; sim.

**2.3 Limpieza de restos de datos** — **Sis** `DatosGame`. **Prob** `Mapas.*.Combate/Temp`, rama `Mapa`, `Tarjeta`, `BalaExplosiva`/`TipoEfecto` sin uso aparente. **Trab** mapear referencias (incluidas cadenas dinámicas y `getChild`) y luego eliminar o documentar. **Dep** 0.1. **Ries** medio (referencia dinámica olvidada). **Prio** P3 · **Dif** S. **Acep** sim + validadores OK; 0 referencias rotas. **Pruebas** sim + previsualizar.

**2.4 Iconos y HUD** — **Sis** UI. **Prob** 28/35 objetos sin icono; `Texto_Vida` pequeño. **Trab** animaciones en `UI_Inv_Icono` (sprites del usuario) y ajustes de HUD. **Dep** arte. **Ries** bajo. **Prio** P3 · **Dif** S. **Acep** inventario sin texto de relleno en objetos de loot. **Pruebas** visual.

**2.5 Optimización dirigida** — **Sis** `lsRobot`, IA, `Sis_Inventario`. **Trab** solo lo que 1.2 señale (cache de `toJSObject`, filtros). **Dep** 1.2. **Ries** medio. **Prio** condicional · **Dif** M. **Acep** mejora medida; `sim.js` igual. **Pruebas** profiler antes/después.

### Etapa 3 — Herramientas de contenido
**3.1 Validador de datos cruzado `val/datos.py`** — **Sis** `DatosGame`. **Hoy** referencias comprobadas ad hoc (este documento lo hizo a mano). **Obj** detectar al instante ids rotos. **Trab** comprobar items↔armas↔munición↔loot↔vendedores↔contenedores↔enemigos↔jefes↔mapas↔transiciones↔sonidos↔iconos↔animaciones. **Dep** 0.1. **Ries** bajo. **Prio** P1 · **Dif** S. **Acep** falla con un id roto y pasa con el JSON actual. **Pruebas** inyectar 5 errores.

**3.2 Scripts `nuevo_arma.py` / `nuevo_item.py`** — **Sis** armas, objetos. **Prob** un arma toca 4 sitios. **Trab** misma forma que `nuevo_enemigo.py`. **Dep** 3.1. **Ries** bajo. **Prio** P2 · **Dif** M. **Acep** arma nueva de ejemplo aparece en tienda, loot y HUD sin editar eventos. **Pruebas** 3.1 + sim + partida.

**3.3 Flujo de mapas** — **Sis** mapas. **Trab** aplicar ADR-021; una sola guía "añadir X" que reúna `CLAUDE.md` §2b y `10`. **Dep** ADR-021. **Ries** bajo. **Prio** P2 · **Dif** S. **Acep** guía probada creando un mapa de prueba por un tercero. **Pruebas** `val/mapa.py`.

**3.4 Encuentros como datos** — **Sis** spawns. **Prob** zonas y guardias solo como instancias. **Trab** `DatosGame.Encuentros` (composición, cantidad, chance, jefe) referenciado por `ZonaTrigger.Encuentro`; sin respawn. **Dep** 3.1, 1.1. **Ries** medio (toca `spawn_zona`). **Prio** P2 · **Dif** M. **Acep** cambiar un encuentro sin abrir el editor de escenas. **Pruebas** sim de spawn por zona + prueba en mapa.

### Etapa 4 — Sistemas de diseño que faltan (requieren ADR-023: el usuario decide el alcance de la alfa)
**4.1 Progresión permanente** — **Sis** Santuario/Perfil. **Hoy** ninguna. **Prob** sin motivo para volver más allá de comprar. **Trab** `Perfil.Progreso` + `DatosGame.Mejoras` (p. ej. tamaño de alijo, descuento, hueco extra), compra con créditos/material. **Dep** 2.2, 3.1, ADR-023. **Ries** medio (guardado). **Prio** P1 · **Dif** M. **Acep** una mejora comprada persiste y cambia una regla. **Pruebas** sim + guardado real.

**4.2 Misiones y objetivos** — **Sis** nuevo `lsMisiones`. **Trab** `DatosGame.Misiones` (objetivo: extraer objeto, matar tipo, llegar a zona, extraer con X), estado en `Perfil.Misiones` / `Expedicion`, entrega en el Santuario. **Dep** 4.1 (recompensas), ADR-023. **Ries** medio. **Prio** P2 · **Dif** L. **Acep** misión de ejemplo completa de punta a punta sin eventos nuevos por misión. **Pruebas** sim + prueba manual.

**4.3 Fabricación** — **Sis** nuevo `lsFabricacion`. **Trab** `DatosGame.Recetas`, UI en el panel del vendedor (reutiliza `Coste`). **Dep** 4.1, ADR-023. **Ries** medio. **Prio** P3 · **Dif** M. **Acep** receta convierte materiales en objeto, sin duplicar ni perder. **Pruebas** sim (invariantes de inventario).

### Etapa 5 — Combate y enemigos
**5.1 Arma cuerpo a cuerpo y tipos de proyectil/efecto** — **Sis** `Sis_Armas`. **Prob** todo `Bala`/`Ninguno`. **Dep** 3.2. **Ries** medio. **Prio** P3 · **Dif** M. **Acep** una arma melee y una con efecto jugables. **Pruebas** sim + manual.
**5.2 Barra de vida de jefe y pulido de jefes** — **Sis** `jefes.js`/HUD. **Dep** 1.1. **Ries** bajo. **Prio** P3 · **Dif** S. **Acep** barra visible con fases. **Pruebas** manual.

### Etapa 6 — Audio y alfa
**6.1 Música/ambiente por mapa** — `DatosGame.Mapas.<Id>.Musica` + `lsSonido`. **Dep** 1.1. **Prio** P3 · **Dif** S. **Acep** cada escena con su pista y volumen del menú de opciones. **Pruebas** manual.
**6.2 Pasada de contenido de alfa y balance** (sesión separada de cualquier refactor) — **Dep** etapas 3–4 según ADR-023. **Prio** P2 · **Dif** L. **Acep** 3–4 mapas, curva de armas/armaduras, economía sin callejones. **Pruebas** partidas completas.
**6.3 Lista de publicación** — exportación, rendimiento móvil, créditos de recursos/licencias (fuentes y audios en `assets/`). **Dep** 1.2, 6.2. **Prio** P2 · **Dif** M. **Acep** build exportado jugable en el dispositivo objetivo.

**Orden recomendado:** 0.1 → 0.2 → 1.1 → 1.2 → 3.1 → 2.2 → 2.1 → 3.3 → (aprobar ADR-023) → 4.1 → 3.4 → 4.2 → resto. Motivo: primero poder verificar (0.1, 1.1), luego medir (1.2), luego herramientas baratas de alto valor (3.1) y solo entonces ampliar contenido.

---
# Histórico (plan de migración original, 11-dic-2026; superado)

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

## 22-dic-2026: fase 131 hecha (cono de visión, mensajes, interiores, patrullas, Explorador, Unidad pesada, Santuario nuevo; `Docs/28`). Siguiente: probarla en GDevelop (`Docs/12`) y ajustar luz y número de enemigos.

## 22-dic-2026: fase 132 hecha (mapas sin fin, base para varios jugadores, datos leídos una vez, taller con almacén, documentación ordenada; `Docs/29`). Siguiente, si el usuario lo aprueba: salas con versiones (`Docs/29` §2). Antes: probar en GDevelop (`Docs/12`).

## 22-dic-2026: fases 133-136 hechas (enemigos que no dan la espalda y granadas, apuntar con precisión, velocidad base, lo que tapa la vista, silueta y salas con versiones; `Docs/30` y `29` §2). Siguiente: probarlas en GDevelop (`Docs/12`) y ajustar números. Si gusta: salas que cambien también durante la partida.

## 22-dic-2026: fase 137 hecha (cursor solo en menús, mira telescópica del SKD9, revisión para muchos mapas; `Docs/30` §5 y `Docs/26` §9). Siguiente: probarla en GDevelop (`Docs/12`). Propuesto, sin aprobar: dificultad y botín por mapa.

## 22-dic-2026: fases 138-140 hechas (marcas de daño, acierto y muerte; niveles que se descubren y selector por categorías; enemigos que zigzaguean, esquivan, rodean y huyen; `Docs/31`). Siguiente: probarlas en GDevelop (`Docs/12`) y ajustar números. Falta contenido: niveles nuevos que aprovechen `Fija` y `Desbloquea`.

## 22-dic-2026: fases 141-145 hechas (armas y accesorios por datos, sacar balas, aturdir, esquiva que protege, kit por extracción, misiones por datos con eventos en mapas, botín suelto, 52 objetos con icono provisional; `Docs/32`). Siguiente: probarlas en GDevelop (`Docs/12`) y ajustar precios y daño.

## 22-dic-2026: fases 146-150 hechas (objetos comprados que no se venden hasta extraerlos, recogida con clic derecho y selector único, rayo del botín, sitios por objeto, planos; `Docs/33`). Siguiente: probarlas en GDevelop (`Docs/12`). Sugerencias de extracción pasadas al usuario, sin aprobar.

## 22-dic-2026: fases 151-156 hechas (salidas con condición, puertas con llave, sonido por arma y de impactos, máquinas de los módulos, caja fuerte, una sola pantalla de resultados, pestaña de salidas y opciones; `Docs/34`). Siguiente: probarlas en GDevelop (`Docs/12`). Después, según la revisión (`Docs/34` §8): dificultad y botín por nivel, y partir `Sis_Inventario`.

## 22-dic-2026: fase 157 hecha (revisión de errores). Corregido: el juego se cortaba al apuntar con mira telescópica (`lsArmas.dibujaMira` leía un color que la fase 156 quitó; visto por el usuario en GDevelop) y los dos botones del ratón a la vez duplicaban un objeto en el inventario. Nuevo `val/azar.js`: partidas al azar con todos los bloques JavaScript de la escena. Siguiente: seguir probando en GDevelop (`Docs/12`).

## 22-dic-2026: fases 158-161 hechas (seis calidades con un solo color por objeto, Banco de desguace, eventos al azar y pelea entre bandos, 20 armas nuevas con energía; `Docs/35`). Era el último bloque de contenido según el usuario. Siguiente: fase de pulido. Empezar por probar en GDevelop las tablas pendientes de `Docs/12` y ajustar números.

## 22-dic-2026: fases 162-164 hechas (filtro de tele también durante el juego; 8 accesorios, 6 armaduras y conjuntos de equipo para enemigos, `Docs/36`; reparto de mapas por reglas y semilla, y estilos de mapa, `Docs/37`). Siguiente: probarlo en GDevelop (`Docs/12`) y ajustar `Reparto` y los números de `Docs/36` §5 jugando.
