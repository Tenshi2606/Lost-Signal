# 15 — Matriz de integración y vertical slice (14-dic-2026)

Estado tras B7. Objetivo: comprobar que la base funciona **como conjunto** antes de añadir sistemas. Leyenda: **E** = validación estática (`val/*.py`), **S** = simulación sin motor (`val/sim.js`, sección entre paréntesis), **G** = solo se puede probar en GDevelop (número de `Docs/12`). **Nada de B3, B5, B6, fase 35, 36 ni 37 se ha probado en GDevelop** (solo hasta la fase 30).

## Matriz

| # | Interacción | E | S | G (pendiente) |
|---|---|---|---|---|
| 1 | Guardar/cargar: Perfil completo (equipo, alijo, mochila, rápido, créditos, progreso, misiones); partida vieja sin campos nuevos | `librerias.py` (orden de creadores) | cargas con y sin `Creditos`, `Misiones`, `Armadura` (secciones Misiones, fase 29, créditos) | 6 y 7 de fase 33/34: salir y Continuar |
| 2 | Inventario ↔ alijo ↔ mochila ↔ equipo (huecos, mochila pequeña, excedente) | `datos.py` (items) | fase 27 (equipo, carga segura), mochilas | fase 27 #1–6 |
| 3 | Progresión: mejora instalada ↔ alijo +filas, descuento, extracción rápida, desbloqueo de mapa/venta | `datos.py` (`Requiere`, `Efecto`) | Progresión B5 (compra, tope, descuento, licencia), Extractor en extracción, portal cerrado | fase 33 |
| 4 | Misiones: Matar/Interactuar/Explorar durante la expedición; Recoger desde el alijo; se aseguran al extraer, morir descarta | `datos.py` (misiones, zonas, cajas existen) | Misiones B6 (aceptar, tope, entregar, recarga) + "misiones en la expedición" (extraer/morir) | fase 34 |
| 5 | Fabricación ↔ economía ↔ inventario: paga alijo→mochila, créditos, sin materiales no gasta, mochila llena no cobra | `datos.py` (recetas) | Fabricación B7 (alijo, mochila, créditos, mochila llena) | fase 36 |
| 6 | Encuentros ↔ enemigos: spawn por zona una vez, Id estable, persisten al cambiar de mapa | `datos.py` (encuentros) , `enemigos.py` | spawn por zona, encuentros, vuelven vivos y heridos | fase 29 #9 |
| 7 | Extracción / muerte: extraer = conservar; morir = perder botín; progreso permanente (mejoras, créditos, alijo) intacto | — | Expedición (extraer, morir, abandonar) | 9 y 10 de fase 27–30 |
| 8 | Santuario → mapa → portal → mapa → vuelta sin perder estado | `mapa.py` | Portales (ir a la Mina y volver) | fase 29 #9 |
| 9 | Tiles/luces sin parpadeo | — | — (no simulable) | fase 37 |

## Vertical slice (¿qué existe?)

Santuario → **preparación** (comprar con Armero/Mecánico, equipar, mochila: ✔) → **expedición** (selector de mapa x704,y704: ✔) → **combate** (✔) → **misión** (Encargado: ✔) → **botín** (cajas, cuerpos: ✔) → **extracción** (✔) → **regreso** (✔) → **almacenamiento** (Tab en el Santuario: ✔) → **fabricación** (Fabricador x448: ✔) → **progresión** (Ingeniero x672: ✔). Todos los tramos existen y tienen simulación; **ninguno está probado completo en el motor**. Recorrido sugerido para la primera prueba (≈10 min): hablar con el Encargado y aceptar → comprar Cinta/chaleco → entrar a la Gasolinera → matar 3 Vastagos y abrir una caja → extraer → Tab: guardar en el alijo → Fabricador: hacer Cintas con la chatarra → Ingeniero: comprar Alijo I → entregar la misión al Encargado.

## Problemas encontrados (demostrables)

1. **Parpadeo de tiles (fase 37).** `Sis_Mundo_Comun/Sis_Mundo_Transparencias` fundía toda la capa `Traspasables`/`Decoraciones` con "Once" + colisión. Al pisar el borde de un tile la colisión alterna cada fotograma, el "Once" se rearma y el tween se relanza (50/100 ↔ 255). Fix: histéresis de 0,25 s con `ResetTimer`/`CompareTimer` (instrucciones ya usadas en el proyecto). *Hipótesis razonable, no verificada en el motor.* Si sigue parpadeando, ver "Si persiste" abajo.
2. Contratos de librerías: sin inconsistencias nuevas (`librerias.py` y simulación verdes). El material para fabricar sale del alijo y luego de la mochila igual que las compras (probado en S).
3. Intermitencia previa de `sim.js` ("andando no te oye", ~1/30): sin tocar, no es de integración.

## Si el parpadeo persiste (investigación)

- ¿Mejor un tile único de suelo+decoración? **No lo recomiendo**: no quita el parpadeo y pierdes poder fundir la decoración aparte. El parpadeo de *tiles* suele ser (a) el fundido de capa entera (arreglado) o (b) costuras entre tiles por posición de cámara no entera con `scaleOuter`/MSAA. Para (b): prueba poner `antialiasingMode` en `none` (Propiedades del juego) o seguir con la cámara en píxeles enteros. Para (c) luces: las luces `Lighting::LightObject` van en la capa `Lighting` (z 9) y no dependen de la z de los tilemaps.
- Prueba rápida para aislar: desactiva el grupo "Z Indez Paredes"/"Z Indez Decoracion" en `Sis_Mundo_Comun`; si deja de parpadear era el fundido; si no, apaga la capa `Lighting`.

## Plan de ejecución (un PR por bloque)

| Bloque | Contenido | Depende de pruebas del usuario |
|---|---|---|
| I1 (este PR) | Matriz, fix parpadeo (fase 37), 2 pruebas S nuevas de fabricación | No |
| I2 | Corregir lo que falle en la primera pasada del recorrido en GDevelop | **Sí** (resultados de Docs/12) |
| I3 | Perfilado con profiler (roadmap 1.2) y decisiones de rendimiento con datos | **Sí** |
| Después | Contenido nuevo solo si I2 queda limpio | — |

El Santuario ya está ordenado para probar: fila de vendedores en y192 (Fabricador 448, Encargado 512, Ingeniero 672, Chatarrero 832, Armero 992, Mecánico 1152), selector de mapa junto al spawn (704,704), alijo con Tab. No lo moví: cambiar posiciones sin ver el editor añade riesgo y la rejilla actual cumple "comprar, fabricar, entrar a un mapa, alijo".
