# 08 — Roadmap de pulido

Único plan vigente (aprobado por el usuario el 22-dic-2026). El porqué de cada tarea, con cifras: informe «Lost Signal: auditoría integral y plan de pulido» (https://claude.ai/artifact/41g4m8w88h6CPehyRstKnq). El plan anterior y el registro de las fases 0-164: `historico/08_ROADMAP_FASES_0_164.md`.

- Un PR por tarea. No mezclar refactor, funcionalidad y balance (`CLAUDE.md` §3.6).
- Pruebas: **V** validadores, **S** caso nuevo en simulación, **M** en GDevelop. Con M, no se da por terminada hasta verla en el motor.
- ☐ pendiente · ◐ hecha, falta el motor · ☑ terminada. «Dep» = depende de.
- «Nivel 0» es el primer nivel del juego; «Nivel 1», el segundo.

## P0 — Asegurar y probar
- ☑ **P0.1 Poner el trabajo a salvo.** PR #76 fusionado en `main` (contenía los #46-#75), carpeta local en `main`. Los commits propios del usuario siguen en `claude/j0-correcciones`.
- ☐ **P0.2 Sesión de prueba corta** (usuario). Recorrido del principio de `Docs/12`. *Acepta:* cada paso marcado. **M**
- ☐ **P0.3 Medir rendimiento** (usuario). Pasos 23 a 25 del mismo recorrido. *Acepta:* FPS y los tres costes mayores de cada escena. **M**
- ☐ **P0.4 Corregir lo que salga.** Un PR por fallo. *Dep:* P0.2. *Acepta:* nada corta el juego ni pierde objetos. **V S M**
- ◐ **P0.5 Recuperar un guardado dañado** (ADR-103). Copia buena en cada carga; si el guardado no se lee, se usa sola y avisa. **V S M**
- ☑ **P0.6 Documentos al día.** Este archivo, `CLAUDE.md` y ADR 099 a 103. **V**

## P1 — Extracción y combate
- ☐ **P1.1 Enlace de extracción** (ADR-100). `lsExtraccion`: llamar, progreso que baja poco a poco al salir, un golpe lo congela, ruido por tipo, oleadas que se reintentan. *Dep:* P0.4. *Acepta:* cada salida se siente distinta y salir un instante no lo anula. **V S M**
- ☐ **P1.2 Señal, sonido y cierre.** Luz por estado, tono que sube, efecto de salida y «Botín asegurado» antes de los resultados. *Dep:* P1.1. *Acepta:* se sabe de oído cuánto falta; el cierre dura menos de 2 s. **S M**
- ☐ **P1.3 Reacción al impacto.** `lsEnemigos.danar`: empuje por arma y peso sin atravesar muros; tope a la pausa de impacto. *Dep:* P0.4. *Acepta:* se distingue pistola de escopeta; nadie acaba en un muro. **V S M**
- ☐ **P1.4 Familias de armas.** Ligera, automática, pesada y energía en `Config`, con excepciones por arma; casquillos con `lsFx`. *Dep:* P1.3. *Acepta:* se distingue la familia sin mirar el HUD. **V M**
- ☐ **P1.5 Rodada y golpe enemigo.** `lsMovimiento`: salida con velocidad y pulsación anticipada; aviso y dirección fijada en el cuerpo a cuerpo. *Dep:* P0.4. *Acepta:* un golpe avisado se esquiva rodando. **S M**
- ☐ **P1.6 Recarga, curación y vida baja.** Recarga en dos sonidos por familia, final de curación, pulso de borde. *Dep:* P1.4. *Acepta:* se sabe si la recarga acabó sin mirar la barra. **S M**

## P2 — Botín y dificultad por nivel
- ☐ **P2.1 Validador de botín.** En `val/`: probabilidad de cada color y valor, por nivel y fuente. *Acepta:* reproduce las cifras del informe (§5). **V**
- ☐ **P2.2 Tope de rareza** (ADR-099). Nivel 0 azul, Nivel 1 morado; `Riesgo` sube un color en salas con llave, jefes y eventos peligrosos. *Dep:* P2.1. *Acepta:* nada supera su tope en mil expediciones simuladas. **V S**
- ☐ **P2.3 Revisar tablas.** Toda fuente de riesgo, por encima de una caja reforzada de su nivel. *Dep:* P2.2. *Acepta:* lo comprueba el validador. **V S M**
- ☐ **P2.4 Dificultad por nivel.** `Ajustes.Vida` y `Dano`, y composición por mapa. *Dep:* P2.2. *Acepta:* el Nivel 1 es más duro sin enemigos esponja. **S M**
- ☐ **P2.5 Economía.** Precios de módulos y acceso al Nivel 1. *Dep:* P2.3 y cinco expediciones reales. *Acepta:* llegar al Nivel 1 pide varias expediciones buenas. **S M**

## P3 — Audio, efectos e interfaz
- ☐ **P3.1 Variantes de sonido.** `lsSonido`: lista de archivos sin repetir el último, y prioridades. *Dep:* P0.4. *Acepta:* pasos, disparos e impactos no suenan calcados. **S M**
- ☐ **P3.2 Pasos y enemigos.** Pasos por velocidad; alerta, preparación y muerte por familia. *Dep:* P3.1. *Acepta:* se reconoce al enemigo antes de verlo. **S M**
- ☐ **P3.3 Ambiente por nivel** y capa de tensión en combate y extracción. *Dep:* P3.1. *Acepta:* los niveles se distinguen de oído. **S M**
- ☐ **P3.4 Repaso de interfaz.** Solo lo que se viera mal en P0.2. *Acepta:* sin cortes ni solapes a 1280 × 720. **S M**
- ☑ **P3.5 Controles táctiles (fase 165, pedido del usuario).** Reparto nuevo, correr con el joystick y fijar enemigo con el dedo. Falta probarlo en un móvil (`Docs/12`).

## P4 — IA y jefe de referencia
- ☐ **P4.1 Detección legible.** Icono y sonido al sospechar y detectar; el aviso a otros tarda y se puede evitar. *Dep:* P3.2. *Acepta:* sabes por qué te han visto. **V S M**
- ☐ **P4.2 Búsqueda en grupo.** Reparto de puntos cerca del último visto. *Dep:* P4.1. *Acepta:* dos del mismo grupo no miran el mismo rincón. **S M**
- ☐ **P4.3 Papeles por unidad.** Perfiles de `lsIA` por tipo. *Dep:* P4.2. *Acepta:* cada tipo se reconoce por lo que hace. **S M**
- ☐ **P4.4 Motor de patrones** (ADR-101). `lsIA.PERFILES.jefe`: embestida, golpe de área y refuerzos; aviso, debilidad y barra. *Dep:* P1.3, P1.5. *Acepta:* el Capataz se define solo con datos. **V S M**
- ☐ **P4.5 Aparición.** Un sorteo por mapa con contexto; las tres vías actuales pasan por él. *Dep:* P4.4. *Acepta:* nunca dos jefes en un mapa y la semilla lo repite. **V S**
- ☐ **P4.6 Ajustar el Capataz.** *Dep:* P4.4, P2.3. *Acepta:* dura entre 30 y 60 s y se mata con la munición de una mochila normal. **S M**

## P5 — Ciudad (ADR-102)
- ☐ **P5.1 Ficha del Centro**, una página. *Dep:* P2, P4.6. *Acepta:* aprobada por el usuario.
- ☐ **P5.2 Plano gris.** `backrooms.py`: avenidas; escena y portal con aspecto provisional. *Dep:* P5.1, P0.3. *Acepta:* se recorre sin perderse a 60 FPS. **V M**
- ☐ **P5.3 Contenido.** Zonas, interiores, rutas, eventos y salidas por datos. *Dep:* P5.2. *Acepta:* cumple su tope y tres rutas llevan a salidas. **V S M**
- ☐ **P5.4 Aspecto y sonido.** Tema Ciudad y su ambiente. *Dep:* P5.3. *Acepta:* una captura se reconoce como ciudad. **V M**
- ☐ **P5.5 Cierre.** Rendimiento y tres expediciones completas. *Dep:* P5.4. *Acepta:* sin fallos graves. **V M**

## Fuera del plan
Más armas o jefes, otro generador de mapas, partir `Sis_Inventario` porque sí o cambiar la navegación.
