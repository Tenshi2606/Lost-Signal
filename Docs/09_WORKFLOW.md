# 09 — Flujo de trabajo con Claude

Objetivo: cada sesión rinde al máximo sin re-auditar ni repetir lo ya documentado.

## Estado de la auditoría

Auditoría vigente: `11_AUDITORIA_FASE0.md` (13-dic-2026, mismo hash que la fila de abajo: no se re-audita hasta que cambie).

| Archivo | SHA-256 | Fecha auditoría |
|---|---|---|
| `Lost_Signal.json` | `1532fc2ace466bf20ca75c65d89ca5095b1fe4a78398cc6f5151808a3b0670a1` | 11-dic-2026 (Fase 0) |
| `Lost_Signal_Extraction.json` | `1689a39674103001aeb675afbef776b35039b7c36d1001fe6b7d6c64c83d042c` | 22-dic-2026 (fases 111-115: variables de enemigos por estructuras, restos de robot, muerte por fases, PuntoAparicion, lsCamara, lsCine; parte del archivo guardado por el usuario). Anterior (`a588e41a…`): 22-dic-2026 (fases 106-110: balas por tramo, datos de enemigos por categorias, lsFx, sonido por distancia, cobertura, robots en los mapas; parte del archivo guardado por el usuario en GDevelop 5.7.290). Anterior (`a0947bdb…`): 22-dic-2026 (fases 103-105: lsArmas, robots armados, Prueba_IA nueva y limpieza). Anterior (`0e7f9fae…`): 22-dic-2026 (fases 101-102: huella por mascara, tiles completos, efectos por datos). Anterior: 22-dic-2026 (fases 99-100: lsNav v2 con margenes exactos, laboratorio y orden de Sis_Enemigos). Anterior: 22-dic-2026 (fases 97-98: lsIA y escena Prueba_IA). Anterior: 21-dic-2026 (fase 96: limpieza del combate, bala con explosion por datos). Anterior: 21-dic-2026 (fase 95: lsExplosivos y granada de fragmentacion). Anterior: 21-dic-2026 (fase 94: lsEnemigos.despejado compartido; revision de combate Docs/19). Anterior: 21-dic-2026 (fase 93 / J2: interrupcion por dano y gracia). Anterior: 21-dic-2026 (fase 92 / J1: reglas de accion del jugador). Anterior: 21-dic-2026 (fase 91 / J0: correcciones del aviso de golpe y de la recarga automatica). Anterior: fase 90: arreglo del viaje a expediciones y tactil en movil). Anterior: fase 89: Ordenar, Tomar todo y comparar con lo equipado). Anterior: fase 88: escena Base_Hub renombrada a Santuario, fragmentos de orbes, casillas amplias, arreglo de Salir en los NPC). Anterior: fase 87: una opción «Comerciar» en el NPC y de nuevo casillas Comprar/Vender). Anterior: fase 86, tienda con categorías. fases 83-85 (trato, animación de enemigos, carpetas de objetos); fase 82, orden y limpieza; fase 81, máquina de estados de animación; fase 80, instalaciones por módulo. Anterior: fase 79, menús sin parpadeo. Anterior: fase 78, última posición. Anterior: fase 77, sprites del suelo. Anterior: fase 76, Inspeccionar solo armas. Anterior: fase 75, kit inicial por NPC. Anterior (`3e0cb264…`): fase 74, menú de objeto y color de carga. Anterior (`51074692…`): fase 73, peso y carga. Anterior (`800da428…`): fase 72, lupa rápida. Anterior (`cd7dc7cf…`): fase 70, búsqueda individual de botín. Anterior (`f685af69…`): fase 69, rodar gratis fuera de combate. Anterior (`67202c9c…`): 19-dic-2026 (fase 68, movimiento). Anterior (`69a578ff…`): 19-dic-2026 (fase 67, textos largos). Anterior (`b8ecf1b0…`): 19-dic-2026 (fase 66, resumen de expedición). Anterior (`13b69a19…`): 19-dic-2026 (fase 65 saqueo). Anterior (`2b904034…`): 19-dic-2026 (fase 64 NPC). Anterior (`a47f8097…`): 19-dic-2026 (fase 63 salud). Anterior (`37c98b5d…`): 19-dic-2026 (fase 62 durabilidad). Anterior (`10ac2c13…`): 19-dic-2026 (fase 61 = B6: botín de la expedición). Anterior (`cf20afb2…`): 19-dic-2026 (fase 60 = B5: selector por conexiones y ficha). Anterior (`5637356c…`): 19-dic-2026 (fase 59 = B4: movilidad). Anterior (`0edce8bb…`): 19-dic-2026 (fase 58 = B1: una sola estación de trabajo). Anterior (`b584f248…`): 19-dic-2026 (fase 57 = B2: un solo almacén físico). Anterior (`9137d961…`): 19-dic-2026 (fase 56 = B3: pestañas del almacén). Anterior (`1e4cb08f…`): 19-dic-2026 (fase 55: Santuario rediseñado). Anterior (fase 54 = S7: panel de lista común por datos). Anterior (fase 53 = S2: rodar, combate, capa temporal). Anterior (fase 52 = S6: índice de mapas y centro de expediciones). Anterior (fase 51 = S3c: almacén por secciones). Anterior (fase 50: fase 50 = S5: pestañas del almacén, Taller, reparación de pago). Anterior (`2dc5c0e5…`): fase 49 = S4: módulos del Santuario. Anterior (`23f0d833…`): fase 48 = S3: almacén con cupos y terminal. Anterior (`bec53e1a…`): fase 47: sonido del logo de la intro. Anterior (`b056e604…`): fase 46 = S1: `lsStats` v1. Anterior (`3fb27113…`): 15-dic-2026 (fase 45: intro de logo, menú, créditos). Anterior: (fase 44: limpieza de recursos y archivos sin uso). Anterior: (fase 43: sin luces, inglés por defecto). Anterior: (fase 42: idiomas es/en, sin probar en el motor). Anterior (`b1ed6425…`) (fase 41: mesa de trabajo, lista de encargos, doble toque). Anterior (`39c45cae…`) (fase 40: daño a enemigos centralizado y proyectiles por datos, sin probar en el motor). Anterior (`f57df77d…`) (fase 39: eventos externos en grupos, sin cambio de ejecución). Anterior (fase 38 `08560ae4…`) (fase 38: z de Colisiones, sin probar en el motor). Anterior (fase 37 `e5c63a63…`) (fase 37: histéresis del fundido de tiles, sin probar en el motor). Anterior (fase 36 `918d9b30…`) (fase 36: fabricación, sin probar en el motor). Anterior (fase 35 `71ae7558…`) (fase 35: HUD ordenado, sin probar en el motor). Anterior (fase 34 `8d0f3cbc…`). Anterior (fase 33 `171cd7a6…`, sin probar en el motor). Anterior (fase 32 `e87df98c…`, sin probar en el motor) (fase 30, **probada en GDevelop por el usuario**): `e701095c…` |

Si el hash actual coincide, `Docs/01`–`Docs/03` describen el proyecto real. Si no coincide, audita **solo** lo que cambió (comparar con la copia en `Backups/` o con git) y actualiza la fila.

Comprobar hash (en la carpeta del proyecto):
- Linux/macOS/WSL: `sha256sum Lost_Signal.json`
- PowerShell: `Get-FileHash Lost_Signal.json -Algorithm SHA256`

## Cómo empezar una sesión (plantilla de petición)

```
Sesión: <tarea N del roadmap, p. ej. "Fase 1 · tarea 2: script de validación">
Contexto: lee CLAUDE.md y Docs/<los relevantes>.
Restricciones: <lo que no se toca>.
Entregable: <archivo/cambio concreto>.
```

Claude debe:
1. Leer `CLAUDE.md` y este archivo; luego solo los documentos relevantes.
2. Comprobar el hash. No re-auditar si no cambió.
3. Proponer el plan en pocas líneas solo si la tarea toca arquitectura; si es rutinaria y reversible, ejecutar.
4. Hacer copia de seguridad antes de escribir el JSON (protocolo en `CLAUDE.md` §6).
5. Validar (CLAUDE.md §7) e indicar las pruebas manuales en GDevelop.
6. Cerrar actualizando: roadmap (`08`), ADR (`07`) si hubo decisión, documentos afectados y el hash de arriba.

## Qué documento leer según la tarea

| Tarea | Leer |
|---|---|
| Cualquier cambio en el JSON | CLAUDE.md, 03 |
| Estado real del proyecto (inventario, dependencias, problemas) | **11**, luego 10 |
| Tocar un sistema concreto | 11 §2–§3, 10; (01/02/04 solo si se mira el juego original) |
| Diseñar sistema nuevo | 05, 06, 07 |
| Planificar | 08 (sección "Roadmap por etapas"), 07 (ADR-017…023 en propuesta) |
| Persistencia | 01 §7, 06 §2.9–2.10, ADR-007 |

## Herramientas de auditoría (Fase 0)

Los análisis se hicieron con scripts Python de solo lectura (stdlib `json`) que:
- listan escenas, externos, diseños externos, extensiones, variables (árbol) y objetos con comportamientos;
- construyen el grafo de `Link` y detectan enlaces rotos/externos sin incluir;
- comprueban que los objetos usados por cada externo existen en las escenas que lo incluyen;
- cuentan tipos de instrucción y extraen los bloques JS;
- comparan recursos declarados con ficheros en disco.
Fase 1 · tarea 2 los convierte en `Tools/validar.py` reutilizable. Hasta entonces, pedir a Claude "ejecuta la validación estática de CLAUDE.md §7".

## Ahorro de tokens

- No pegar el JSON ni pedir lecturas completas: Claude extrae solo el externo o la rama de variables necesaria.
- Una tarea por sesión; no mezclar refactor + funcionalidad + balance.
- Las decisiones ya registradas no se vuelven a discutir salvo que el usuario lo pida.
- Respuestas: resultado, archivos tocados, verificación, pendientes. Sin repetir documentación.

## Coordinación con el editor GDevelop

- Cerrar GDevelop (o no guardar desde él) mientras Claude escribe el JSON; si el editor guarda después, sobrescribe el cambio.
- Tras un cambio de Claude: abrir el proyecto, revisar que carga sin avisos, previsualizar la escena afectada.
- Si el usuario edita en GDevelop entre sesiones, decirlo al empezar: el hash cambiará y Claude auditará solo el diff.

## Registro de sesiones

| Fecha | Sesión | Resultado |
|---|---|---|
| 11-dic-2026 | Fase 0: auditoría y documentación | CLAUDE.md + Docs 00–09 creados. JSON intacto. |
| 13-dic-2026 | Fase 0 (auditoría técnica y de diseño) | Solo documentación: `11` nuevo, `08` y `07` ampliados, banners en `01`–`06`. JSON sin cambios (hash `1ee10ea1…` verificado). `sim.js`, `val/mapa.py` y `val/enemigos.py` ejecutados: OK. Nada probado en el motor. |
