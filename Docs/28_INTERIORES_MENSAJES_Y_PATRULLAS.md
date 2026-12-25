# 28 — Cono de visión, mensajes, interiores, patrullas y Santuario nuevo (fase 131, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-064 a 066); pruebas en `12`. **Nada probado en GDevelop**: solo simulación y dibujos simulados. Los dibujos y el sonido nuevos son **provisionales**: se cambia la imagen o el recurso y ya está.

## 1. Cono de visión
Es una luz más (objeto `LuzCono`), que sale del jugador hacia donde apunta. Como suma sobre la luz de la zona, a oscuras se nota mucho y bajo una lámpara casi nada, sin reglas aparte. Los muros y las puertas cerradas lo cortan. Lo que queda fuera del cono se ve igual, más oscuro.

| Quiero | Dónde |
|---|---|
| Alcance y fuerza del cono | `DatosGame.Temas.<Tema>.Cono {Radio, Color}` (Radio 0 = sin cono, como en el Santuario) |
| Forma del cono | la imagen `assets/efectos/Luz_Cono.png` (apunta a la derecha; negro = sin luz) |
| Lo oscuro que es lo de fuera | `Temas.<Tema>.Ambiente` |
| Zonas oscuras de un nivel | `OSCURAS` (cuántas zonas de 3 × 3 celdas sin lámparas) y `LUZ` en `Herramientas/niveles/*.py`, o quitar tiles de lámpara a mano |

## 2. Mensajes (`lsMensajes`, `Sis_UI_HUD`)
Tres cosas que antes se mezclaban van ahora separadas:
- **Prompt** (`lsInteraccion`): qué tecla usar aquí. No cambia; ya no lleva avisos.
- **Zona**: el sitio en el que entras, grande, arriba y corto.
- **Aviso**: lo que acaba de pasar (tratos, NPC, mochila llena), abajo, en su propia franja. Se ve también con el inventario abierto.

Cada canal es una entrada de `DatosGame.Config.Mensajes` (sitio, tamaño, color, tiempos, fondo). Canal nuevo = una entrada más y `game.lsMensajes.decir(scene, "<Canal>", texto)`. `lsInv.aviso(scene, texto, s)` sigue siendo la forma de dar un aviso. El nombre de una zona es la variable `Nombre` de la `ZonaTrigger` (vacía = la de `Botin`), con su texto en `Textos.Zonas`.

## 3. Interiores (`lsInterior`, `Sis_Nivel`)
Al entrar no se cambia de escena: lo de fuera se apaga y la cámara se queda fija en el centro.
1. Poner una `ZonaTrigger` que tape el suelo de la estructura (sin los muros).
2. `Interior` = Id de `DatosGame.Interiores` (hoy `Sala`) y, si se quiere, `Nombre`.

`Interiores.<Id> {Oscurece 0-1, Margen px, Aire px, Sigue 0-1, Duracion s, ZoomMin, ZoomMax}`. `Aire` deja sitio al HUD y `Sigue` mueve la cámara un poco con el jugador (fase 242). Si la sala no cabe ni con `ZoomMin`, la cámara sigue al jugador sin salirse de ella. Hoy son interiores las cuatro zonas de botín. Límite: una zona es un rectángulo.

**Pisos (fase 265, ADR-150).** Una planta alta es un recinto cerrado del mismo mapa con `Interior` "Piso"; se llega por una escalera (dos `Portal` con `Destino` vacío). Quien te ve cogerla te sigue. `val/mapa.py` comprueba que cada escalera tiene pareja y que no hay planta sin escalera; `val/navegacion.js`, que se sube, te ven y vuelven.

## 4. Patrullas (`lsPatrullas`, `Sis_Enemigos`)
Grupos que recorren rutas de `PuntoPatrulla` juntos: todos van al mismo punto, al paso del más lento, y salen al siguiente cuando han llegado. Si uno te descubre, avisa a los de su alrededor (`Config.IA.AvisaGrupo` px). Cuando cae un grupo, pasado un tiempo sale otro, siempre lejos de ti.

`DatosGame.Mapas.<Id>.Patrullas {Inicio, Max, Cada s, Distancia px, Grupos [{Encuentro, Peso, Rutas []}]}`. Quién va en el grupo = `DatosGame.Encuentros.<Id>` (los mismos de las zonas). Grupo nuevo = un encuentro y una línea en `Grupos`. En los niveles generados, las rutas salen de `RUTAS` (`backrooms.py`): las de skorns solo pasan por huecos sin puerta.

| Nivel | Al entrar | Máximo | Repone cada | Grupos |
|---|---|---|---|---|
| 0 | 3 | 4 | 50 s | skorns (lo normal), skorn bruto, robots, unidad pesada (raro) |
| 1 | 3 | 5 | 45 s | robots (lo normal), unidad pesada, skorns, skorn bruto, explorador |

## 5. Enemigos nuevos
- **Explorador** (`Enemigos.Explorador`): esfera pequeña y rápida, sin arma. Hace una ronda larga por el mapa. Si te ve, da la alarma y huye (fase 140, `Docs/31` §3; antes mantenía la distancia). Da la alarma cada 5 s: suena, se ve y acuden todos los que estén a 700 px. `IA.Alarma {Alcance, Cada, VFX}` sirve para cualquier enemigo. `Combate.Tipo = "ninguno"` = no ataca.
- **Unidad pesada** (`Enemigos.UnidadPesada`): 140 de vida y chaleco, lenta; dispara despacio balas lentas que explotan. Un 15 % lleva lanzamisiles. `Combate.Arma.Proyectil` = qué dispara en vez de la bala de su arma; `Combate.Arma.Azar [{ItemId, Peso}]` = qué arma le toca.
- **Lanzamisiles** (`Armas.Lanzamisiles`, munición `Municion_Cohete`): un misil lento de 60 de daño en 95 px. También en cajas ricas, muy raro. Tus explosiones no te hieren (`Explosiones.Misil.Jugador` = 0, igual que la granada); las de un enemigo sí, y a los suyos no.

## 6. Santuario
Desde la fase 238 (ADR-133) es una sala partida en tres por dos tabiques con puertas anchas, sin interiores: taller y módulos al oeste, recibidor en el centro (ahí apareces; selector `TV_MapaSelector`, tablón y Encargado) y mercado al este. En el mercado, entre el armero y el mecánico, está el Viajante (fase 258, ADR-145): seis artículos al azar que cambian al extraer.
- **Adorno:** objeto `Decorado` (una animación por cosa: `Tablon`, `Puesto_*`), con el tile 14 (invisible, choca) debajo.
- **Aspecto:** `python3 Herramientas/arte_santuario.py`; su cabecera dice qué es cada tile. `Temas.Santuario` pone la luz.

## 7. Otros cambios
- **Estamina:** en partida, correr (`Config.Combate.CosteCorrer`) y rodar (`Config.Jugador.Rodar.Coste`) gastan siempre, haya combate o no. En el Santuario, nada (`CosteCorrerFuera`, `CosteFuera`).
- **Puertas:** se pueden cerrar estando pegado a ellas: te apartan. Solo lo impide tener el cuerpo en medio del hueco, y entonces lo dice.
