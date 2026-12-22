# 26 — Niveles por tiles con muros 3D, zonas de botín y HUD (fases 126-128, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-058 a 061); pruebas en `12`. **Nada probado en GDevelop**: solo simulación y una imagen simulada con three.js.

## 1. Cuántos tiles y para qué
Un tema (el aspecto de un nivel) = **una imagen de 8 × 4 tiles de 32 px (32 tiles)**, siempre en el mismo orden. Cambiar de tema es cambiar la imagen.

| Capa | Tiles | Cuáles |
|---|---|---|
| Suelos | 8 | 0-3 normal, 4-5 zona de botín 1, 6-7 zona de botín 2 |
| Colisiones | 8 | 8 muro, 9 muro bajo, 10 columna, 11 bloque, 12-15 libres |
| Decoraciones | 16 | 16-17 lámpara, 18 luz de emergencia, 19 luz de salida, 20-27 detalles, 28-31 libres |

Más 3 imágenes para el muro 3D: `Muro` (caras norte y sur, 32 × 48), `Lado` (este y oeste, más oscura para que se lean las esquinas) y `Techo` (32 × 32). Todo está en `assets/mundo/Nivel_<Tema>_*.png` y es **provisional**: se pinta encima con el mismo tamaño.

## 2. Por qué parpadeaban los tiles
**Comprobado en el código de GDevelop 5.7.290**
- Un tilemap no es un sprite: cada cambio de opacidad obliga a rehacer el tilemap entero (`updateOpacity`: «Changing the alpha requires a full re-render»). El efecto de pared transparente usaba un tween de 0,3 s, es decir, unas 18 reconstrucciones seguidas. Además se aclaraban todas las paredes del mapa, no la que tapaba.
- Arreglo en Gasolinera, Mina y Santuario: la opacidad cambia de golpe, una sola vez. En los niveles nuevos no hay transparencias: el muro 3D se inclina hacia fuera y no tapa al jugador.

**El truco del cubo 3D es real**
- Con una capa de luz y varios tilemaps, los que van detrás del primero se ven blanquecinos. Un desarrollador de GDevelop recomienda tener un objeto 3D en la lista de objetos (no hace falta ponerlo en el mapa): [foro](https://forum.gdevelop.io/t/lighting-layer-tilemap-object-giving-visual-issues/73843). Hay una incidencia abierta donde a una persona no le bastó: [#7091](https://github.com/4ian/GDevelop/issues/7091).
- Por qué funciona (código del motor): si el juego tiene algún objeto 3D, el motor dibuja capa por capa en vez de todo de una vez. El proyecto ya tiene uno, `Muro3D`, así que el truco está puesto en todas las escenas.

**2D y 3D juntos**
- En una capa 2D + 3D, todo lo 2D (suelo, robots, balas) es un plano a altura 0 y los cubos suben desde ahí. Un muro tapa lo que tiene detrás sin hacer nada.
- Las luces 3D no iluminan lo 2D. Por eso la luz es la 2D de siempre (capa `Lighting`), que oscurece suelo, muros y robots por igual. Los muros usan material `Basic`: no necesitan luces 3D.

## 3. Cómo se levanta un nivel (fase 126)
Se dibuja con tiles normales. Al empezar, `lsNivel` (evento externo `Sis_Nivel`) lee `Colisiones`, une los tiles iguales en los menos rectángulos posibles y pone un cubo `Muro3D` en cada uno. El dibujo 2D se oculta, pero sigue siendo lo que choca y lo que esquivan los enemigos. Donde hay una lámpara pone una luz. **En el editor se ven los tiles planos; el 3D sale al previsualizar.**

| Quiero | Dónde |
|---|---|
| Altura, color o textura de un muro | `DatosGame.Temas.<Tema>.Muros [{Tile, Altura, Cara, Lado, Techo, Color}]` |
| Luz de una lámpara | `Temas.<Tema>.Luces [{Tile, Radio, Color}]` |
| Luz general | `Temas.<Tema>.Ambiente` ("r;g;b"). **"" = sin luces**: si algo parpadea o va lento, es lo primero que hay que probar |
| Luz del jugador | `Temas.<Tema>.LuzJugador {Radio, Color}` (Radio 0 = no) |
| Que un mapa use un tema | `DatosGame.Mapas.<Id>.Tema`; sus tilemaps con la imagen del tema y la capa `Lighting` encima de la base. Sin `Tema`, el mapa se queda como estaba (Gasolinera y Mina) |
| Tema nuevo | `python3 Herramientas/nuevo_tema.py …` (dibuja las 4 imágenes provisionales y lo da de alta) |

## 4. Niveles backrooms (fase 127)
`Nivel 0` (oficinas amarillas, peligro 1, sale en la tele) y `Nivel 1` (almacén de hormigón, peligro 2). Se baja y se sube por portales con la luz roja; las salidas tienen luz verde. El estado de cada nivel se conserva al ir y volver, como en los demás mapas.

Nivel nuevo:
1. Copiar `Herramientas/niveles/nivel0.py` y cambiar los datos: semilla, tamaño, huecos, luz, zonas, enemigos, portales, salidas. La explicación de cada uno está al principio de `backrooms.py`.
2. `python3 Herramientas/nuevo_mapa.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Herramientas/niveles/mi_nivel.py Mapa_Gasolinera` (GDevelop cerrado). Deja hecho el mapa, los textos, el sonido, la cámara y la ficha.
3. `python3 -I Herramientas/val/mapa.py Lost_Signal_Extraction.json`.
4. Retocarlo a mano en GDevelop y, si se mueve algo, repetir `indice_mapas.py`. También se puede dibujar un nivel entero a mano: el 3D sale de los tiles.

El portal del nivel anterior se añade a mano o con `ENLACES`.

## 5. Zonas con botín propio (fase 127)
Una `ZonaTrigger` con la variable `Botin` = Id de `DatosGame.ZonasBotin`. Las cajas que estén dentro usan la tabla de la zona: `ZonasBotin.<Id>.Tablas {<Tipo de caja>: <TablaLoot>}`; un tipo que no esté ahí conserva su tabla. Al entrar sale el nombre (`Textos.ZonasBotin.<Id>`) y el suelo es distinto.

| Zona | Dónde | Qué da |
|---|---|---|
| Enfermería | Nivel 0 | Cinta, kits, placas, pantallas |
| Oficinas | Nivel 0 | Discos de datos, fragmentos de orbe |
| Taller | Nivel 1 | Chatarra, componentes, baterías, piezas |
| Armería | Nivel 1 | Munición, granadas; sus cajas de armas, armas |

## 6. HUD (fase 128)
- Abajo a la izquierda, un solo bloque: ruido, vida (con el número dentro) y estamina, con las barras alineadas.
- Abajo a la derecha, el arma: nombre, balas en grande, reserva y una barra del cargador que se pone roja al 25 %. Sin arma no sale. Con botones táctiles pasa arriba.
- Abajo en el centro, el uso rápido. Arriba a la izquierda, las misiones.
- Todo en `DatosGame.Config.HUD`, `HUDVida`, `HUDEnergia`, `UsoRapido`, `Misiones` y `Ruido.Medidor`.

## 7. Límites conocidos
- La luz 2D atraviesa los muros: las lámparas de GDevelop solo hacen sombra con objetos sueltos, no con tilemaps.
- Una barra de vida, un número de daño o un cartel que caiga sobre un muro 3D queda tapado por él.
- `Limites` de la cámara va a 0 en estos niveles: con él, un muro del borde podría tapar al jugador. Fuera del mapa se ve negro.
