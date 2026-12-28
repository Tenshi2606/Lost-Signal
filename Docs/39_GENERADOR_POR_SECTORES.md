# 39. Generador por sectores y varios planos por mapa

Fases 285 a 289 (EST-116 a 121). Decisiones: ADR-167 (sectores), ADR-168 (reparto por papeles), ADR-169 (varios planos). De dónde sale: `Docs/historico/38`. El generador de siempre (plantillas sin sectores): `Docs/37` §7.

## 1. Cómo se reparte el trabajo

| Capa | Quién | Qué decide |
|---|---|---|
| Geometría | `Herramientas/backrooms.py` + `sectores.py` (Python, antes de jugar) | regiones, paredes, formas, conexiones, cobertura, estructuras |
| Metadatos | `DatosGame.Mapas.<Id>.Planos.<Escena>` {Celdas, Sectores [{Id, Papeles}]} | qué celda de 8 x 8 tiles es de qué sector (`A` = el primero; un espacio separa las filas) y qué papeles puede tener |
| Contenido | `lsReparto` (en el juego, con la semilla) + `DatosGame.Papeles` | enemigos, cajas, terminales, eventos, puntos de interés y salidas de esa expedición |

Un mapa sin `SECTORES` tiene `Planos` = `{}` y funciona exactamente como antes.

## 2. Añadir cosas

| Quiero | Dónde |
|---|---|
| Un mapa por sectores | tres líneas en `Herramientas/niveles/`, como `bunker.py`; luego `nuevo_mapa.py` |
| Elegir buena semilla | `python3 Herramientas/planos.py Bunker --semillas=60`, y `--fotos=carpeta` o `--hoja` para verlas |
| Un perfil nuevo | una entrada con `SECTORES` y `PERFIL` en `niveles/plantillas.py` |
| Un sector | una línea en `SECTORES`: `{"Id": "Taller", "Papeles": ["Saqueo", "Exploracion"], "Parte": 20, "Reglas": "Cuartos"}`. Con varios papeles, el juego elige uno por expedición |
| Otra manera de construir | una entrada en `niveles/reglas.py` (o `{"Base": "Cuartos", "HUECOS": .6}` en el propio sector). Qué hace cada dato: cabecera de `sectores.py` |
| Cobertura dentro de una celda | un dibujo de 7 x 7 en `RELLENOS` de `niveles/estructuras.py` |
| Un edificio o sala especial | un dibujo en `ESTRUCTURAS` del mismo archivo, con sus cajas (`C`), zona y tropa |
| Cambiar qué sale en un papel | `DatosGame.Papeles.<Papel>`: pesos, 1 = lo normal, 0 = nunca. `Interes` = peso de los puntos de importancia 1, 2 y 3 |
| Un papel nuevo | `DatosGame.Papeles` y su riesgo en `PAPELES` de `sectores.py` (`val/planos.py` avisa si no coinciden) |
| Que una caja cuente como buena | `Contenedores.<Tipo>.Buena` = 1 |
| Otro plano para un mapa | `PLANOS=[33, 32]` (semillas) en su ficha y rehacerlo. Salen `Mapa_X_B`, `Mapa_X_C` |

Papeles: Entrada, Exploracion y Extraccion (riesgo 1), Saqueo, Combate, Instalacion y Secreto (2), AltoRiesgo (3).

## 3. Lo que se garantiza

- La misma semilla da el mismo plano. Hay como mucho `INTENTOS` repartos y, si ninguno vale, un error que dice por qué; nunca un bucle sin fin.
- Todo está comunicado, también para un enemigo grande.
- Nunca entras en un sector de alto riesgo, y a cada salida libre se llega sin pisar uno. Si no hay sitio, `lsReparto` lo dice en la consola.
- Cada sitio es de una sola cosa y ningún botín pasa de `RarezaMax`.

## 4. Varios planos por mapa

- `Mapas.<Id>.Escena` es la identidad del mapa: selector, portales, misiones y pacto entre amigos usan esa. A qué escena se va de verdad lo dice solo `lsDatos.escena(mapa, semilla)`; de qué mapa es una escena, `lsDatos.mapaDe(escena)`. No compares `Escena` a mano.
- La semilla se decide al partir (`lsDatos.siguiente`), así que dos amigos con la misma van al mismo plano.
- Todos los planos llevan las mismas salidas y los mismos portales, con el mismo Id (`val/mapa.py` falla si no). La cartografía de cada plano va aparte, con el nombre de su escena; al empezar en un mapa con varios planos se borra tu marca, porque señalaría otro sitio.
- Cada plano es una escena entera del proyecto (unos 0,26 MB de JSON, contando sus datos). Se empieza con tres por mapa; antes de subir, medir la carga en GDevelop.
- Retocar a mano una escena vale, pero `--rehacer` lo pisa.

## 5. Los tres mapas de demostración (pestaña Pruebas)

Medido con `planos.py` sobre los planos publicados. Amplio = parte del suelo que cabe en un claro de 9 x 9 tiles. Vista = distancia mediana hasta una pared. Obligado = conexiones sin otra vuelta.

| | Búnker | Páramo | Base militar |
|---|---|---|---|
| Perfil | laberinto cerrado | exterior abierto, sin borde | híbrido |
| Tamaño | 120 x 88 | 136 x 104 | 136 x 96 |
| Salas / conexiones | 99 / 126 | 8 / 17 | 69 / 91 |
| Amplio | 9 % | 55 % | 33 % |
| Vista | 160 px | 880 px | 288 px |
| Obligado | 17 % | no se mide | 18 % |
| Se juega | de oído y arma corta: esquinas, nichos, pasillos que se tuercen | a distancia: cruzar un claro es una decisión, el refugio son las casas y las ruinas | eliges: patio con cobertura o pasillos por dentro |
| Planos | 3 | 1 | 1 |

Enemigos por cada diez celdas (40 semillas): Entrada 0, Exploracion 0,5 a 0,9, Combate 1,2 a 1,8, AltoRiesgo 1,2 a 2,0. Cajas buenas: 0 en la entrada, 0,9 a 2,4 en alto riesgo, y siempre una en el secreto (`Papeles.Secreto.Segura`).

Descartados por ahora: `RarezaMax` 3 en estos mapas, porque el Nivel 0 y las tiendas llegan a 2 (ADR-099).

## 6. Herramientas

- `python3 Herramientas/planos.py <mapa | ficha.py | plantilla> [--semillas=N | a,b] [--fotos=dir] [--hoja]`: dibuja y mide un plano, avisa de lo raro y compara semillas.
- `python3 -I Herramientas/val/planos.py Lost_Signal_Extraction.json`: piezas, fichas que deben dar los mismos muros que su escena y 20 semillas por plantilla.
- `node Herramientas/val/reparto.js Lost_Signal_Extraction.json 40 Bunker`: reparto por papel y garantías de §3.

## 7. Sin comprobar

- Nadie ha jugado estos mapas: el motor real los corre sin ventana y sin errores, y eso no dice si son divertidos ni a cuántos FPS van. Pruebas: `Docs/12`.
- Los Niveles 0 y 1 no se han tocado. Pasarlos a sectores espera a que apruebes las demostraciones.
