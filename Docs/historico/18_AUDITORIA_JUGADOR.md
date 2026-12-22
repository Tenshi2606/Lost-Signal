# 18 — Auditoría funcional del jugador (20-dic-2026, tras la fase 90)

Solo auditoría: no se tocó el JSON ni el código. Objetivo: saber qué falta de verdad en el jugador antes de pasar a combate e IA, sin rediseñarlo.

**Método.** Lectura de eventos y JS reales de `Sis_Jugador` (bloques 1-4 + grupos de eventos), `Sis_Jugador_Mapa` (supervivencia, muerte, ruido), `Sis_Armas` (disparo, recarga, feedback), `Sis_Enemigos` (daño al jugador, combate), `Sis_Input` y `DatosGame.Config.Jugador/Estados/Supervivencia`.

**Qué significa «verificado».**
- *Inspeccionado* = leído en el código/JSON; es un hecho sobre lo que está escrito.
- *Simulado* = cubierto por `Herramientas/val/sim.js` (motor simulado con mocks de `gdjs`; no es el motor real).
- *Probado en GDevelop* = nada de esta auditoría. La última prueba en el motor que dio el usuario fue «la mayoría funciona» (fases 31-45); todo lo posterior sigue sin probar (`Docs/12`).

Clasificación: **EF** Existente y funcional · **EC** Existente, requiere corrección · **P** Parcial · **NI** No implementado · **OP** Opcional / post-alfa.

---

## 1. Sistemas existentes y dónde viven

| Área | Dónde | Estado | Verificación |
|---|---|---|---|
| Atributos (velocidad, correr, sigilo, energía, carga) | `lsStats` v4, Sis_Jugador bloque 4; base en `Config.Jugador.Base`; capas Base + proveedores (lsRobot, lsModulos, temporal) y espejo en `Player.Movimiento/Sprint` | **EF** | inspeccionado + simulado |
| Movimiento, dirección, rodar | `lsMovimiento` v3, Sis_Jugador bloque 1; `Config.Jugador.Rodar` (470 px/s × 0,22 s, coste 30, recuperación 0,8 s, Inmune 0) | **EF** | inspeccionado + simulado |
| Correr / energía (stamina) | **Eventos** del grupo «Sprint del Jugador» (Sis_Jugador): drena `StaminaDrenaje`, `Agotado` hasta `UmbralRecuperacion`, regen tras `RegenDelay` con el temporizador `RegenStamina` (lo reinician correr y rodar) | **EF** (lógica repartida: eventos + lsStats + lsMovimiento.coste) | inspeccionado; las constantes de energía salen de lsStats |
| Sigilo | Alterna con C (`Input.Sigilo`) en el mismo grupo; `FactorAgachado` 0,5; se cancela al correr; ruido bajo en `Config.Ruido` | **EF** | inspeccionado |
| Integridad / vida | `lsRobot` v7 (máxima, protección, resistencias) + `Expedicion.Robot {Actual, Estructural, Estados}`; `Player.Vida.*` es espejo; `Perfil.Robot` en el Santuario | **EF** | inspeccionado + simulado |
| Daño al jugador | Entra bruto por `Player.Dano.Pendiente` + `Dano.Fuente`; lo consume supervivencia.js (Sis_Jugador_Mapa, bloque 1): rodar inmune opcional → armadura/durabilidad → integridad → daño estructural (chance) → estados (chance × (1 − resistencia)) → corta tratamiento | **EF** | inspeccionado + simulado |
| Orígenes del daño | Cuerpo a cuerpo: evento de colisión `HitboxEnemys`↔`Player` (Sis_Enemigos); a distancia: ataque_distancia.js | **EF** | inspeccionado |
| Estados negativos | `DatosGame.Estados`: solo **SangradoLeve** (0,5/s ×pila, 40 s, máx 3) y **SangradoGrave** (1,5/s, hasta tratar, máx 2); motor genérico (pilas, `Resto`, `Tick`) en supervivencia.js | **EF** (solo sangrado) | inspeccionado + simulado |
| Tratamientos y uso rápido | supervivencia.js: Q cambia ranura, E usa; `TiempoUso`, uno a la vez; se corta al correr, disparar o recibir daño (el objeto no se gasta) | **EF** | inspeccionado + simulado |
| Armas | Sis_Armas: disparo (Auto / Semiautomático, cadencia, cargador), recarga con temporizador, cambio de slot, durabilidad por bala, feedback por arma | **EF** | inspeccionado + simulado (feedback) |
| Reacción al golpe (jugador) | Mismo evento de colisión: `Flash` 0,2 s, sacudida de cámara, sonido | **P** | inspeccionado |
| Muerte | `Health::IsDead` → `EstadosGame.Muerte 1/2`, `Player.Estado.Actual = 3`, animación `death`, pantalla de muerte, transición; `terminar("Muerto")` en expedicion.js liquida el botín | **EF** | inspeccionado + simulado (liquidación) |
| Ruido | `Sis_Jugador_Mapa` bloque 2: nivel = lo más alto que haces (andar/correr/sigilo/rodar/buscar/disparo) con caída por segundo; lo leen los enemigos | **EF** | inspeccionado + simulado |
| Combate (estado) | `lsCombate` (Sis_Enemigos bloque 4): amenazas a menos de `DistMax`; lo lee lsStats (coste de correr/rodar) | **EF** | inspeccionado + simulado |
| Animaciones | `lsAnim` v2 (idle, walk, run, death; Rodar y Sigilo caen a Correr/Caminar vía `Alt`) | **EF** (faltan dibujos) | inspeccionado + simulado |
| Entrada | `Input.*` único (Sis_Input), teclado/mando/táctil; auto-táctil en móvil (fase 90) | **EF** | inspeccionado + simulado |

## 2. Verificado funcionalmente frente a solo inspeccionado

- **Simulado en `sim.js`** (hechos): lsMovimiento (rodar, coste, bloqueos), lsStats (capas, carga), lsRobot (módulos, comparar), supervivencia (daño, armadura, estados, tratamientos), liquidación al morir/extraer, ruido, lsCombate, feedback de armas.
- **Solo inspeccionado, sin simulación**: los eventos GDevelop del jugador (grupo «Sprint del Jugador», animaciones, cámara, colisión de golpe, muerte/transición), disparo/recarga en Sis_Armas, interacción entre acciones.
- **No verificable estáticamente**: sensación de rodar y correr (distancia 103 px, 0,22 s), que `Health::IsDead` coincida con integridad 0 (la integridad es espejo en `Vida.Actual`; el comportamiento Health decide), orden de ejecución dentro del fotograma entre eventos y bloques JS, rendimiento en Android.
- **Probado en el motor**: nada de lo posterior a la fase 45 en este ámbito (rodar de fase 53/68, sigilo C de la fase 59, tratamientos de la fase 28 sí funcionaron según el usuario en su momento, sin confirmar después).

## 3. Problemas y dependencias

### Problemas comprobados leyendo el código

| # | Problema | Dónde | Clase |
|---|---|---|---|
| P1 | **Acciones simultáneas sin reglas.** Se puede *recargar durante un tratamiento* y *tratar durante la recarga* (ni `Recarga` mira `Curacion.Usando` ni el tratamiento mira `Recargando`). Rodar no cancela la recarga (`Recargar` está en `BLOQUEA`, pero solo borra la tecla, no la recarga en curso); correr tampoco. | Sis_Armas_Recarga, supervivencia.js, lsMovimiento | **EC** |
| P2 | **Disparar con tratamiento en curso**: el disparo no comprueba `Curacion.Usando`; el tratamiento solo se corta por `Input.Disparo`. En el mismo fotograma se dispara *y* se cancela. Hoy es «disparar cancela curar»; está implícito, no escrito. | Sis_Armas_Disparo vs supervivencia.js | **EC** |
| P3 | **`Player.Estado.Actual` solo vale 0 y 3** (0 = vivo, 3 = muerto; único escritor: grupo «Muerte y cambio de escena»). Los demás estados del jugador (rodando, tratando, recargando, agotado, sigilo) están en variables sueltas: `Rodar.Activo`, `Curacion.Usando`, `Armas.Recarga.Recargando`, `Sprint.Agotado`, `Movimiento.Sigilo`. Cada sistema repite sus propias condiciones (`Estado.Actual = 0 & Pausa = 0 & …`). | transversal | **P** |
| P4 | **Sin invulnerabilidad tras recibir daño** (ni «frames de gracia»). La única protección es por enemigo y fotograma (`Estado.DanoPlayerEsteFrame`) y por golpe (`HitboxEnemys.Terminado`). Varios enemigos a la vez suman daño sin límite; un enemigo que repite hitbox puede encadenar golpes. | colisión HitboxEnemys | **EC** (riesgo de balance, no bug lógico) |
| P5 | **Sin interrupción ni aturdimiento del jugador.** Recibir daño corta el *tratamiento*, pero no la recarga ni el rodar; no hay empuje (los `Knockback*` del JSON son variables de enemigo) ni «hit stun». | — | **NI** |
| P6 | **Estados negativos: solo sangrado.** `Veneno` aparece como cadena suelta en el JSON, sin definición en `DatosGame.Estados`. El motor de estados es genérico, pero cada tipo nuevo de efecto distinto de «quitar integridad» requiere código (fase 29: ya documentado). | `DatosGame.Estados` | **P** |
| P7 | **Reacción al golpe pobre**: flash 0,2 s + sacudida + sonido; sin direccional, sin viñeta, sin retardo de regeneración de energía al ser golpeado. | colisión HitboxEnemys | **P** |
| P8 | **Correr y rodar**: el consumo/regen está en eventos, el coste de rodar en JS; el modificador de carga y combate lo aplica lsStats. Funciona, pero un cambio de balance obliga a tocar 3 sitios. Sin ventana de recuperación explícita tras agotarse (existe `Agotado` + umbral, que equivale a ella). | grupo Sprint + lsMovimiento + lsStats | **EF** con deuda |
| P9 | **Muerte y vida tras morir**: sigue sin respuesta del usuario (`Supervivencia.TrasMuerte`, hoy «entero»). | `DatosGame.Supervivencia` | decisión pendiente |
| P11 | **El sonido del golpe recibido usa la vida como volumen** (`PlaySound` con volumen `Player.Health::Health()`): con vida llena suena fuerte, casi muerto casi no suena. Hecho comprobado en el JSON. | colisión HitboxEnemys | **EC** |
| P12 | **La reacción al golpe (flash, sacudida, sonido) solo sale en golpes cuerpo a cuerpo**: los disparos enemigos y el sangrado entran por `Dano.Pendiente` pero no avisan. | colisión HitboxEnemys vs supervivencia.js | **EC** |
| P13 | **La recarga automática (cargador 0 y reserva > 0) no comprueba Pausa ni `Estado.Actual`**: puede empezar en pausa o con el jugador muerto. Las demás condiciones de recarga sí las traen. | Sis_Armas_Recarga | **EC** |
| P10 | **Cabeza (Health) como segundo contador.** La extensión `Health` se mantiene como espejo (`Vida.*`) y solo decide `IsDead`; hay dos orígenes de verdad (integridad en `Expedicion.Robot`, Health del objeto). Se sincronizan cada fotograma. | salud.js, Sis_Jugador | **P** |

### Dependencias

- Todo cambio del estado del jugador toca a la vez: eventos del grupo Sprint, `lsMovimiento`, supervivencia.js y Sis_Armas. Hoy no hay un punto único donde preguntar «¿puede hacer X ahora?».
- IA y combate leen: `Player.Ruido.Nivel`, `Player.Vida.Actual`, `Expedicion.Combate`. No leen estados de acción del jugador, así que añadir un estado nuevo no los rompe.
- Durabilidad y protección ya integradas en el cálculo de daño (fase 62); no necesitan trabajo.
- No tocar: Santuario, inventario, almacén (sin dependencia directa demostrada).

## 4. Sistemas que faltan de verdad

| Propuesta del pedido | Clase | Veredicto |
|---|---|---|
| Máquina de estados de locomoción | **P** | Hay una implícita y dispersa (P3). **Hace falta un registro único de «acción actual»**, no una máquina completa de locomoción. |
| Sistema de acciones y restricciones | **P** | **Hace falta (mínimo):** una tabla de qué acción bloquea o cancela a cuál (P1, P2). |
| Agacharse / sigilo | **EF** | Ya existe como alternancia con efectos reales en velocidad y ruido. Falta solo indicador en el HUD (OP). |
| Aturdimiento e interrupciones | **NI** | Hace falta solo la **interrupción** (cancelar recarga/tratamiento al ser golpeado); el aturdimiento largo es **OP**. |
| Sangrado | **EF** | Hecho. |
| Veneno | **NI / OP** | Se añade por datos cuando exista un enemigo que lo cause; el motor ya lo soporta. |
| Reacciones al golpe | **P** | Hace falta una pequeña mejora (invulnerabilidad corta + retardo de regen). No más. |
| Gestión de acciones al recargar / usar consumibles | **NI** | Es el núcleo de P1/P2. |
| Recuperación de energía y ventanas de recuperación | **EF** | Hecho (`Agotado`, umbral, `RegenDelay`, rodar y correr reinician el retardo). Solo falta que ser golpeado también lo reinicie (P7). |
| Protección y durabilidad | **EF** | Hecho (fase 62). |

## 5. Arquitectura mínima propuesta

Una sola pieza nueva y pequeña, en la librería que ya existe para el jugador, sin tocar los datos de contenido:

1. **`lsMovimiento` (v4): `accion(raiz)`** devuelve la acción en curso del jugador a partir de las variables que ya existen (sin duplicar estado): `"Muerto" | "Rodar" | "Tratar" | "Recargar" | "Libre"` (+ las banderas de Pausa y Estado).
2. **Tabla en datos: `DatosGame.Config.Jugador.Acciones`** (una entrada por acción) con lo que *permite* y lo que *cancela*:
   `{ Rodar: {Cancela: ["Recargar", "Tratar"]}, Disparar: {Cancela: ["Tratar"]}, Recargar: {Bloquea: ["Tratar"]}, Tratar: {Bloquea: ["Recargar"]}, Dano: {Cancela: ["Recargar", "Tratar"]} }`.
   Es un dato de diseño, no código por acción; añadir una acción = una línea.
3. **Los consumidores llaman a `puede(accion)`**, en lugar de repetir condiciones:
   Sis_Armas (disparo, recarga), supervivencia.js (tratamiento), lsMovimiento (rodar). Cada uno conserva su temporizador y su variable; solo se sustituye la condición.
4. **Interrupción y gracia al recibir daño** dentro de supervivencia.js (ya consume `Dano.Pendiente`): aplicar la columna `Dano.Cancela` y arrancar una invulnerabilidad corta configurable (`Config.Jugador.Gracia`, 0 = desactivada) y reiniciar `RegenStamina`.
5. **No se crea** máquina de estados genérica, ni jerarquía de estados, ni nueva extensión, ni variable nueva de estado (el estado sigue siendo el de las variables existentes).

Compatibilidad: ningún cambio de forma en `Perfil`, `Expedicion` ni en las librerías existentes; `lsMovimiento` sube de versión (guarda de la misma versión, y `librerias.py` lo comprueba desde la fase 90).

## 6. Orden de implementación (bloques pequeños, un PR cada uno)

| Bloque | Contenido | Toca |
|---|---|---|
| **J0** Arreglos (P11, P12, P13) — **hecho, fase 91 (sin probar en GDevelop)** | Volumen fijo del sonido de golpe (`Config` o el de la hoja de sonidos); el aviso común se mueve a supervivencia.js (una sola vez por golpe, también disparos y sangrado); añadir Pausa/`Estado.Actual = 0` a la recarga automática. | colisión HitboxEnemys, supervivencia.js, Sis_Armas_Recarga |
| **J1** Reglas de acción — **hecho, fase 92 (sin probar en GDevelop)** | `lsMovimiento.accion/puede` + `Config.Jugador.Acciones`; usarlo en rodar, recarga, tratamiento y disparo (P1, P2). Sin cambio de balance. | Sis_Jugador bloque 1, Sis_Armas (condiciones), supervivencia.js, datos |
| **J2** Interrupción y gracia — **hecho, fase 93 (sin probar en GDevelop)** | Al recibir daño: cancelar recarga/tratamiento según la tabla; gracia corta opcional (P4, P5); reiniciar regen de energía (P7). `Gracia` en 0 por defecto → comportamiento actual salvo la interrupción. | supervivencia.js, evento de colisión (solo una acción más) |
| **J3** Reacción al golpe | Aviso direccional o viñeta corta, usando lo que ya hay (Flash, sacudida). Opcional dentro de J2 si queda pequeño. | evento de colisión, HUD |
| **J4** Veneno (solo si un enemigo lo necesita) | Entrada en `DatosGame.Estados` + `Enemigos.<X>.Dano.Estados`. Sin código. | datos |

Después de J0-J2 se pasa a combate e IA: nada del jugador queda bloqueando.

## 7. Criterios de aceptación verificables

- **J0.** (a) El sonido del golpe suena igual con la vida llena que casi muerto. (b) Un disparo enemigo y la Fuga dan el mismo aviso que un golpe. (c) Con el juego en pausa o muerto no empieza ninguna recarga.
- **J1.** (a) Con un tratamiento en curso, pulsar R no inicia recarga. (b) Con una recarga en curso, pulsar E no inicia tratamiento. (c) Rodar con recarga en curso: la recarga se cancela y el cargador no cambia. (d) Disparar con tratamiento en curso: el tratamiento se cancela y no se gasta el objeto; el disparo sale una sola vez. (e) `val/librerias.py` y `sim.js` pasan; `sim.js` tiene un caso por cada celda de la tabla.
- **J2.** (a) Recibir daño cancela recarga y tratamiento. (b) Con `Gracia = 0` el daño de dos enemigos en el mismo fotograma se suma como hoy. (c) Con `Gracia = 0,4` un segundo golpe a los 0,2 s no entra. (d) Un golpe reinicia `RegenStamina` (la energía no sube hasta pasado `RegenDelay`).
- **J3.** La reacción se ve y oye al recibir daño y no aparece al recibir 0 (rodar inmune).
- **General.** `Player.Estado.Actual` sigue valiendo 0 o 3; ninguna variable nueva de estado; ningún cambio en `Perfil`.

## 8. Pruebas que requieren GDevelop

1. Recargar y tratar a la vez (J1 a/b), en una expedición real con un arma de recarga larga.
2. Rodar con recarga en curso y comprobar que no queda `Recargando = 1` pegado (variable en el depurador).
3. Disparo con tratamiento: que no se dispare dos veces ni se gaste el objeto.
4. Golpes simultáneos de dos enemigos con `Gracia` 0 y 0,4; sentir si la gracia hace al enemigo «ridículo» o justo.
5. Que `Health::IsDead` coincida con integridad 0 (dos orígenes de verdad, P10): morir por sangrado y por golpe.
6. Sensación de rodar (0,22 s, ~103 px, coste 30) y de agotamiento; en móvil (botón Rodar) y con mando.
7. Rendimiento en Android al recibir muchos golpes (flash + sacudida + sonido a la vez).

## Notas

- Pendientes de decisión del usuario: vida tras morir (`TrasMuerte`) y si Gracia debe existir (afecta al balance de combate).
- No incluido por pedido: hambre, sed, sueño, fracturas, multijugador, redes, rediseño general.
- Clasificación final: **EF** 14 áreas · **EC** 6 (P1, P2, P4, P11, P12, P13) · **P** 5 (P3, P6, P7, P10 y reacción) · **NI** 1 (aturdimiento) · **OP** (indicador de sigilo, aturdimiento largo, veneno hasta que exista enemigo).
