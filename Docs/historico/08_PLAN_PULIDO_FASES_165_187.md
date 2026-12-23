# 08 — Plan de pulido (fases 165-187)

> Cerrado el 23-dic-2026. Lo que quedaba pendiente está en `../08_MIGRATION_ROADMAP.md`, con su Id viejo entre paréntesis.

Único plan vigente (aprobado por el usuario el 22-dic-2026; revisión aprobada el 23-dic). El porqué de cada tarea, con cifras: informe «Lost Signal: auditoría integral y plan de pulido» (https://claude.ai/artifact/41g4m8w88h6CPehyRstKnq). El plan anterior y el registro de las fases 0-164: `08_ROADMAP_FASES_0_164.md`.

- Un PR por tarea. No mezclar refactor, funcionalidad y balance (`CLAUDE.md` §3.6).
- Pruebas: **V** validadores, **S** caso nuevo en simulación, **M** en GDevelop. Con M, no se da por terminada hasta verla en el motor.
- ☐ pendiente · ◐ hecha, falta el motor · ☑ terminada. «Dep» = depende de.
- «Nivel 0» es el primer nivel del juego; «Nivel 1», el segundo.
- **Orden:** P0, P1, P2, C1-C4 (mapa), P3, C5-C6 (información y Santuario), P4, P5. Un bloque cada vez: todos tocan el mismo JSON.

## Criterio común (todas las tareas de todos los bloques)
Además de su «Acepta», una tarea solo se cierra si cumple estos seis puntos. El PR dice cuáles no le aplican y por qué.
1. **Respuesta:** lo que hace el jugador se nota en el mismo fotograma o en el siguiente, y ninguna pulsación se pierde.
2. **Imagen:** se entiende qué ha pasado, a quién y desde dónde sin leer un texto.
3. **Sonido:** lo importante suena distinto, por `lsSonido`, y no tapa un aviso de peligro.
4. **Game feel:** el usuario juega el antes y el después, y el después es mejor. Si empata o empeora, se ajusta o se retira.
5. **Rendimiento:** 60 FPS y como mucho 1 ms más por fotograma que la medida de P0.3 en esa escena; nada se crea sin límite.
6. **Sin regresiones:** validadores y `azar.js` en verde, guardados viejos que cargan, y los pasos afectados del recorrido corto de `Docs/12` repetidos.

## P0 — Asegurar y probar
- ☑ **P0.1 Poner el trabajo a salvo.** PR #76 fusionado en `main` (contenía los #46-#75), carpeta local en `main`. Los commits propios del usuario siguen en `claude/j0-correcciones`.
- ☐ **P0.2 Sesión de prueba corta** (usuario). Recorrido del principio de `Docs/12`. *Acepta:* cada paso marcado. **M**
- ☐ **P0.3 Medir rendimiento** (usuario). Pasos 23 a 25 del mismo recorrido. *Acepta:* FPS y los tres costes mayores de cada escena. **M**
- ☐ **P0.4 Corregir lo que salga.** Un PR por fallo. *Dep:* P0.2. *Acepta:* nada corta el juego ni pierde objetos. **V S M**
- ◐ **P0.5 Recuperar un guardado dañado** (ADR-103). Copia buena en cada carga; si el guardado no se lee, se usa sola y avisa. **V S M**
- ☑ **P0.6 Documentos al día.** Este archivo, `CLAUDE.md` y ADR 099 a 103. **V**
- ◐ **P0.7 Inventario por partes** (ADR-105, lo pidió el usuario). Seis partes y un núcleo, sin cambiar cómo funciona. **V S M**
- ◐ **P0.8 Inventario cómodo** (fase 169, ADR-106, lo pidió el usuario; simulado). Izquierdo elige y enciende en verde lo que va con ello, derecho abre las opciones. *Acepta:* se ve qué balas usa un arma sin leer. **V S M**

## P1 — Extracción y combate
- ◐ **P1.1 Enlace de extracción** (ADR-100). `lsExtraccion`: llamar, progreso que baja poco a poco al salir, un golpe lo congela, ruido por tipo, oleadas que se reintentan. *Dep:* P0.4. *Acepta:* cada tipo obliga a jugar distinto y ninguno es siempre el mejor; entre ver u oír una amenaza y su primer golpe hay al menos 1,5 s; nada aparece dentro del radio ni en pantalla; se puede abandonar y volver. **V S M**
- ◐ **P1.2 Señal, sonido y cierre.** Luz por estado, tono que sube, efecto de salida y «Botín asegurado» antes de los resultados. *Dep:* P1.1. *Acepta:* se distinguen sin texto llamada, resistencia y cierre; se sabe de oído cuánto falta; el cierre dura menos de 2 s; tras perder una extracción, el usuario sabe decir por qué. **S M**
- ◐ **P1.3 Reacción al impacto** (fase 167, simulado; falta sentirlo). `lsEnemigos.empujar`: empuje por arma y peso sin atravesar muros; tope a la pausa de impacto. *Dep:* P0.4. *Acepta:* se distingue pistola de escopeta; nadie acaba en un muro. **V S M**
- ◐ **P1.4 Familias de armas** (fase 168, simulado). Ligera, automática, pesada y energía en `Config.Familias`, con excepciones por arma; casquillos con `lsFx`. *Dep:* P1.3. *Acepta:* se distingue la familia sin mirar el HUD. **V M**
- ◐ **P1.5 Rodada y golpe enemigo** (fase 170, simulado; falta sentirlo). `lsMovimiento`: salida con velocidad y pulsación anticipada; aviso pintado en el suelo y dirección fijada en el cuerpo a cuerpo (`lsIA.golpe`). *Dep:* P0.4. *Acepta:* un golpe avisado se esquiva rodando. **S M**
- ◐ **P1.6 Recarga, curación y vida baja** (fase 171, simulado; falta oírlo). Recarga en dos sonidos por familia (el final solo si se completó), aro al terminar de curarse, borde de la pantalla que late con poca integridad. *Dep:* P1.4. *Acepta:* se sabe si la recarga acabó sin mirar la barra. **S M**

## P2 — Botín y dificultad por nivel
- ☑ **P2.1 Validador de botín** (fase 172, `val/botin.js`). En `val/`: probabilidad de cada color y valor, por nivel y por **toda** fuente: cajas, suelto, puntos de interés, cuerpos, armas y conjuntos de robots, salas con llave, eventos, jefes, misiones y tiendas. *Acepta:* reproduce las cifras del informe (§5) y falla si aparece una fuente que no conoce. **V**
- ◐ **P2.2 Tope de rareza** (fase 172, ADR-099, simulado). Botín normal: Nivel 0 azul, Nivel 1 morado, venga de donde venga. Recompensa excepcional: tirada aparte, un solo objeto, solo si está en la lista `Excepciones` del nivel con su riesgo escrito. *Dep:* P2.1. *Acepta:* en mil expediciones simuladas, nada supera el tope sin estar en la lista y sale como mucho un excepcional por expedición. **V S**
- ◐ **P2.3 Revisar tablas** (fase 172, simulado). Toda fuente de riesgo, por encima de una caja reforzada de su nivel. *Dep:* P2.2. *Acepta:* lo comprueba el validador. **V S M**
- ◐ **P2.4 Dificultad por nivel** (fase 173, simulado; falta sentirlo). `Ajustes.Vida` y `Dano`; la composición por mapa ya era distinta y no se toca. *Dep:* P2.2. *Acepta:* el Nivel 1 es más duro sin enemigos esponja. **S M**
- ☐ **P2.5 Economía.** Precios de módulos y acceso al Nivel 1. *Dep:* P2.3 y cinco expediciones reales. *Acepta:* llegar al Nivel 1 pide varias expediciones buenas. **S M**

## C — Mapa y cartografía (ADR-104)
Un solo mapa completo, bajo demanda, para todos los niveles. Sin minimapa permanente. C1-C4 van tras P2; C5 y C6, tras P3.
- ☑ **C1 Definición por nivel** (fase 174; solo datos y herramienta, el juego aún no la usa). `Herramientas/cartografia.py` lee la escena (tiles, puertas, zonas, portales) y escribe `DatosGame.Cartografia.<Mapa>`: sectores, habitaciones y conexiones con Id fijo. *Dep:* P2. *Acepta:* todo tile libre pertenece a una habitación, toda conexión une dos y toda puerta y portal tiene la suya; ejecutarla dos veces da lo mismo; retocar una sala solo cambia el Id de esa sala. **V**
- ☑ **C2 Descubrir y guardar** (fase 175, simulado; `val/carto.js`). `lsCarto` v1, sin pantalla: qué se ha explorado, qué es permanente y qué es de esta expedición. Las salidas y lugares vistos llegan con C4. Cerrar el juego a mitad de una expedición pierde lo descubierto en ella. *Dep:* C1. *Acepta:* con diez semillas, lo descubierto es exactamente lo pisado, también al cruzar el borde del mapa sin fin; extraer, morir y abandonar guardan lo que toca; un guardado sin este dato carga; un plano cambiado a propósito no enseña nada falso; con 30 niveles de 400 salas el guardado crece menos de 100 KB. **V S**
- ◐ **C3 Panel** (fase 176, simulado; falta verlo en GDevelop y en un móvil). Tecla M y botón, sin pausa, con zoom, arrastre y centrar; explorado, desconocido y bloqueado se distinguen. *Dep:* C2. *Acepta:* dos partidas simuladas con la misma semilla, una abriendo el mapa y otra no, acaban igual; nunca se dibuja una caja, un enemigo ni una sala sin descubrir; se lee a 1280 × 720 y en móvil. **V S M**
- ◐ **C4 Salidas, lugares y marcadores** (fase 177, simulado; falta que el usuario vuelva a una salida con él). Salidas, portales y puntos de interés al verlos; objetivos que ya señala la misión; marcadores propios. *Dep:* C3, P1.1. *Acepta:* con el mapa, el usuario vuelve a una salida ya vista sin dar vueltas; los marcadores se ponen, se quitan y siguen ahí en la expedición siguiente. **V S M**
- ◐ **C5 Información temporal** (fase 181, simulado; falta el motor). Terminales de sector y aparatos (`lsSensores`): conexiones, anomalías y señales que caducan. *Dep:* C4, P3.1. *Acepta:* cada señal desaparece a su hora; un terminal solo da el contorno de su sector, nunca lo marca como explorado ni enseña el botín. **V S M**
- ☐ **C6 Cartografía en el Santuario.** Un módulo más de `DatosGame.Modulos` y consulta de los niveles conocidos. *Dep:* C5, P2.5. *Acepta:* cada mejora cambia una decisión de la expedición y se define solo con datos. **S M**

## P3 — Audio, efectos e interfaz
- ◐ **P3.1 Variantes de sonido** (fase 178, simulado; falta oírlo). `lsSonido`: lista de archivos sin repetir el último, y prioridades. *Dep:* P0.4. *Acepta:* pasos, disparos e impactos no suenan calcados. **S M**
- ◐ **P3.2 Pasos y enemigos** (fase 179, simulado; falta oírlo.). Pasos por velocidad; alerta, preparación y muerte por familia. *Dep:* P3.1. *Acepta:* se reconoce al enemigo antes de verlo. **S M**
- ◐ **P3.3 Ambiente por nivel** (fase 180, simulado; falta oírlo) y capa de tensión en combate y extracción. *Dep:* P3.1. *Acepta:* los niveles se distinguen de oído. **S M**
- ☐ **P3.4 Repaso de interfaz.** Solo lo que se viera mal en P0.2. *Acepta:* sin cortes ni solapes a 1280 × 720. **S M**
- ◐ **P3.5 Controles táctiles (fase 165, pedido del usuario).** Reparto nuevo, correr con el joystick y fijar enemigo con el dedo. Falta probarlo en un móvil (`Docs/12`).

## P4 — IA y jefe de referencia
- ◐ **P4.1 Detección legible** (fase 182, simulado; falta el motor). Icono y sonido al sospechar y detectar; el aviso a otros tarda y se puede evitar. *Dep:* P3.2. *Acepta:* sabes por qué te han visto. **V S M**
- ◐ **P4.2 Búsqueda en grupo** (fase 183, simulado; falta el motor). Reparto de puntos cerca del último visto. *Dep:* P4.1. *Acepta:* dos del mismo grupo no miran el mismo rincón. **S M**
- ◐ **P4.3 Papeles por unidad** (fase 184, simulado; falta el motor). Perfiles de `lsIA` por tipo. *Dep:* P4.2. *Acepta:* cada tipo se reconoce por lo que hace. **S M**
- ◐ **P4.4 Motor de patrones** (ADR-101; fase 185, simulado; falta el motor). `lsIA.PERFILES.jefe`: embestida, golpe de área y refuerzos; aviso, debilidad y barra. *Dep:* P1.3, P1.5. *Acepta:* el Capataz se define solo con datos; cada patrón tiene aviso propio y al menos dos respuestas válidas; ninguna exige un arma concreta. **V S M**
- ◐ **P4.5 Aparición** (fase 186, simulado; falta el motor). Un sorteo por mapa con contexto; las tres vías actuales pasan por él. *Dep:* P4.4. *Acepta:* nunca dos jefes en un mapa y la semilla lo repite. **V S**
- ☐ **P4.6 Ajustar el Capataz.** Probar tres vidas distintas con tres equipos (inicial, azul y morado) y apuntar duración, munición, daño recibido y causa de muerte. *Dep:* P4.4, P2.3. *Acepta:* la vida la elige el usuario con esas medidas; cada fase obliga a cambiar algo y se reconoce al jefe por silueta y sonido. La duración de 30 a 60 s es solo una hipótesis. **S M**

## P5 — Ciudad (ADR-102)
Nada de contenido extenso hasta que P5.3 pase entera en el motor.
- ☑ **P5.1 Ficha del Centro**, una página (aprobada el 23-dic; resumen en ADR-102). *Dep:* P2, P4.6. *Acepta:* aprobada por el usuario.
- ◐ **P5.2 Región de prueba** (fase 187, simulado; falta el motor). Pequeña y en gris, unos 80 × 64 tiles: una avenida, una calle, dos interiores (uno con llave), una salida, una patrulla y portal de ida y vuelta. `backrooms.py`: avenidas. *Dep:* P5.1, P0.3, C4. *Acepta:* pasa los validadores y se recorre entera. **V S M**
- ☐ **P5.3 Validar la base (puerta)** (pasos en `Docs/12`, «Fase 187»). *Dep:* P5.2. *Acepta* las seis, en GDevelop: **V S M**
  - Transiciones: diez idas y vueltas sin perder el control, el arma ni la vida; se aparece en suelo libre y sin enemigos encima.
  - Persistencia: al volver siguen igual cajas, puertas, cuerpos, muertos, objetos del suelo, eventos y mapa.
  - IA: persigue por la avenida, entra y sale de interiores y no se atasca en el borde; un disparo no despierta a toda la región.
  - Interiores: puerta, llave, techo, luz y botín funcionan entrando y saliendo.
  - Rendimiento: 60 FPS con diez enemigos y un combate; montar la región no tarda más que el Nivel 1. Aquí se fija el tamaño máximo de una región.
  - Cartografía: la región se cartografía con la misma herramienta y sin código propio.
- ☐ **P5.4 Centro completo.** Tamaño real, zonas, interiores, rutas, eventos y salidas por datos. *Dep:* P5.3. *Acepta:* cumple su tope de rareza, tres rutas llevan a salidas y repite P5.3. **V S M**
- ☐ **P5.5 Aspecto y sonido.** Tema Ciudad y su ambiente. *Dep:* P5.4. *Acepta:* una captura se reconoce como ciudad. **V M**
- ☐ **P5.6 Cierre.** Rendimiento y tres expediciones completas. *Dep:* P5.5. *Acepta:* sin fallos graves. **V M**

## Decisiones aprobadas (usuario, 23-dic-2026)
1. Diseño de la cartografía (ADR-104) y su sitio en el orden.
2. Al morir se conserva lo cartografiado: se pierde el botín, no lo aprendido.
3. El mapa abierto se cierra al moverse, rodar, disparar o recibir daño, como el panel de saqueo.
4. En un mapa sin fin se dibuja una sola copia del plano, centrada en el jugador, con el borde difuminado.
5. Excepciones de rareza de ADR-099, incluida la recompensa dorada de `Mis_Capataz`.
6. La Unidad pesada combate con su arma dorada o roja, pero al caer queda inservible.
7. Las tiendas venden hasta el tope del nivel más alto desbloqueado.

## Fuera del plan
Minimapa permanente, aviso de sector en el HUD, más armas o jefes, otro generador de mapas o cambiar la navegación.
