# 38. Auditoría del generador de mapas y propuesta de evolución

27-dic-2026, sobre `main` = `e1ecc33` (fase 284, PR #114 fusionado; sin PR abiertos). Solo análisis: no se ha tocado el JSON, ni librerías, ni herramientas, ni mapas. Lo recomendado aquí **no está aprobado**: las decisiones pendientes están en §13.

**Cómo leerlo.** Cada afirmación lleva su grado de certeza:

| Marca | Significa |
|---|---|
| **[I]** | Confirmado por inspección del código, los datos o la documentación |
| **[S]** | Comprobado con una herramienta o una simulación. **No es el juego jugado a mano** |
| **[H]** | Hipótesis: hay que probarla, casi siempre en GDevelop |
| **[R]** | Recomendación de diseño |

---

## 1. Resumen del estado actual

Lost Signal no tiene un generador, tiene dos mitades que se complementan **[I]**:

1. **El plano** (muros, puertas, zonas, rutas de patrulla) lo hace un programa Python fuera del juego, una sola vez, y queda escrito en una escena de GDevelop que se puede retocar a mano.
2. **El contenido** (salidas, pasos, puntos de interés, cajas, muebles, terminales, guardias) lo reparte el juego en cada expedición con una semilla, sobre ese plano fijo.

Las dos funcionan y son sólidas: 360 de 360 planos nuevos generados son válidos, y 280 repartos en los 7 mapas pasan sin cosas encimadas ni sitios inalcanzables **[S]**. **No hace falta otro generador.**

Lo que impide llegar a la visión son cinco cosas:

| # | Límite | Prueba |
|---|---|---|
| 1 | **Las reglas son del mapa entero.** No se puede pedir «laberinto aquí y explanada allí» | Un solo `HUECOS`, `ESTILO`, `SALAS` por mapa **[I]** |
| 2 | **Todo cae en una rejilla de 8 tiles**, con rectángulos y huecos de 2 o 3 tiles siempre centrados | 100 % de los muros altos sobre la rejilla en 5 de 7 mapas **[S]** |
| 3 | **Las rutas dan igual.** Casi cualquier camino vale, así que ninguno es una decisión | En el Nivel 1 solo 5 de 140 conexiones son de paso obligado **[S]** |
| 4 | **El riesgo no paga por sitio.** El peligro y la calidad son del mapa, no de la zona | Relación entre enemigos y cajas por sector: entre −0,22 y 0,36, cerca de cero **[S]** |
| 5 | **La estructura no cambia entre expediciones.** Cambian los muebles de las salas y el contenido, nunca las conexiones | Entre dos semillas cambia el 20 % de los muros en los Niveles 0 y 1, y del 0,2 al 10 % en los demás **[S]** |

**Recomendación en una frase [R]:** conservar las dos mitades, enseñar al generador Python a trabajar por **sectores con papel propio**, hacer que el reparto del juego lea esos papeles, y dar a cada mapa **varios planos** entre los que elige la semilla.

---

## 2. Funcionamiento real del generador

### 2.1 De principio a fin [I]

```
FUERA DEL JUEGO (una vez por mapa)
 niveles/plantillas.py   COMUN + plantilla + cambios del mapa  = ficha de datos
 backrooms.py genera()   ficha + SEMILLA = tiles, puertas, zonas, rutas, sitios
 nuevo_mapa.py           lo escribe: escena, DatosGame.Mapas.<Id>, tema, textos, sonido
 cartografia.py          lee la escena: habitaciones y conexiones -> DatosGame.Cartografia
 (editor de GDevelop)    retoques a mano; desde aquí la fuente es la escena (ADR-021)

EN EL JUEGO (cada expedición)
 Expedicion.Semilla      se sortea al partir (o la fija ConfigGame.Debug.Semilla, o la da un amigo)
 lsNivel.montar          firma del plano -> salas con versión -> cartografía -> lsReparto -> luces
 lsReparto.hacer         pasos -> salidas -> terminales -> puntos de interés -> cajas -> muebles -> enemigos -> validar
 lsBucle                 copia los tilemaps alrededor: el mapa no tiene borde
 lsMapa                  recuerda lo que cambia mientras dure la expedición
```

### 2.2 Las doce preguntas

**1. Cómo se define un mapa.** Como una ficha de datos en `Herramientas/niveles/<mapa>.py`. Los mapas nuevos son de pocas líneas: `nivel("Bosque", ID=…, SEMILLA=11, …)` mezcla `COMUN`, la plantilla y los cambios. Los Niveles 0 y 1 son anteriores y llaman a `genera` directamente. Dentro del juego el mapa es una escena más `DatosGame.Mapas.<Id>` (tema, peligro, `Reparto`, `Ajustes`, eventos, climas, patrullas, `Incursor`, jefes). **[I]**

**2. Dimensiones y límites.** `CELDAS = (columnas, filas)`; cada celda son 8 × 8 tiles de 32 px (256 px). Mínimo 4 × 4 celdas. No hay borde: todos los mapas usan `Bucle = 1` y se unen por los lados. Media vuelta tiene que ser mayor que la pantalla. El techo previsto es 150 × 150 tiles, sin medir en el motor. **[I]**

**3. Estructura.** `genera(d)` trabaja por celdas:
 1. `coloca` da celda a portales y salidas que no la tienen, lo más separados posible.
 2. `casas` pone edificios rectangulares y, si llevan pisos, otra parcela del mismo mapa para cada planta.
 3. Reserva zonas de botín, avenidas, pasillos y salas grandes. Cada una es una **región**; el resto son celdas sueltas.
 4. Une las regiones con un **árbol al azar** (union-find): así todo queda conectado.
 5. Abre conexiones de más con probabilidad `HUECOS` (12 % en el borde de una zona de botín).
 6. Dibuja: tabiques, suelo, agua, tarimas, muros, columnas, góndolas, coberturas, lámparas. **[I]**

**4. Habitaciones y espacios.** Una sala grande es siempre 2 × 2, 3 × 2 o 2 × 3 celdas, en sitio al azar. No hay formas en L, T, redondas ni irregulares. Lo demás son celdas de 7 × 7 tiles útiles. **[I]**

**5. Pasillos y conexiones.** Cada borde entre dos celdas es uno de cuatro: muro, puerta (2 tiles), paso (3 tiles) o nada (abierto del todo). El hueco está siempre en el centro del borde. Un pasillo es una fila de celdas: no hay pasillos estrechos de verdad salvo por muros gruesos (`ESTILO.Grosor` 3, Alcantarillas). **[I]**

**6. Qué puede aparecer.** Lo dicen listas con pesos en datos: `Reparto.Interes.Lista`, `Mapas.<Id>.Eventos`, `Climas`, `Patrullas.Grupos`, `Suelto`, `Jefes`. El tope de calidad es `Ajustes.RarezaMax` (ADR-099). **[I]**

**7. Colocación de contenido.** `lsReparto` mira primero el terreno (casillas libres, holgura, distancia andando desde las entradas con las puertas de llave cerradas) y reparte en este orden, sin pisar nada ya puesto (ADR-153):

| Paso | Regla |
|---|---|
| Pasos entre mapas | lejos de la entrada, de las salidas y entre sí |
| Salidas | separación mínima y, si se pide, **dos caminos distintos** hasta una entrada |
| Terminales | uno por sector como mucho |
| Puntos de interés | hasta gastar un presupuesto; cada uno cuesta su `Importancia` y los caros salen más lejos; exigen un claro de 7 × 7 |
| Cajas y muebles | cajas en rincones, muebles contra la pared o colgados |
| Enemigos | los guardias van al sector con menos carga; un sector vacío recibe un grupo con probabilidad `Relleno` |

 Si no hay sitio, `elige` afloja las separaciones al 80, 60 y 40 %. Los jefes van aparte (`lsMisiones.jefe`), y también eventos y emboscadas (`ZonaTrigger`), patrullas (`lsPatrullas`) y el élite (`Incursor`). **[I]**

**8. Obstáculos y zonas transitables.** El tilemap `Colisiones` manda: son sólidos los tiles 8 a 15 y 29. Es a la vez choque, obstáculo de Pathfinding, tapa de la vista y base de las sombras. Los árboles van en `Decoraciones` y se cruzan. Puertas y cajas son obstáculos aparte. **[I]**

**9. Validez.** Cuatro redes: `comprobar()` en el generador (todo se alcanza), `val/mapa.py` sobre la escena, `lsReparto.validar` en el juego y `val/reparto.js` con muchas semillas. Todas comprueban que el mapa **funciona**; ninguna que sea **interesante**. **[I]**

**10. Guardar y recuperar.** El plano no se guarda: es la escena. El reparto tampoco: se **recalcula igual** desde `Expedicion.Semilla` al volver a un mapa. Solo se guarda lo que cambió (`Expedicion.Mapas.<Id>`: cajas, muertos, vivos, puertas, suelo, cuerpos, explorado, salidas…). La expedición se pierde si se cierra el juego a mitad; es la regla actual. **[I]** Con la misma semilla sale lo mismo, y al volver por un portal nada se mueve. **[S]**

**11. Semillas.** Dos, sin relación entre ellas:

| Semilla | Quién | Decide |
|---|---|---|
| `SEMILLA` de la ficha | Python, una vez | el plano |
| `Expedicion.Semilla` | el juego, cada vez | entrada, versión de las salas, salidas, puntos de interés, cajas, guardias, grupos, jefe, eventos, clima, lámparas |

 No dependen de la semilla el interior de las cajas, el botín suelto, el equipo de los robots ni las patrullas. **[I]**

**12. Diferencias entre mapas.** Ver §8.1.

---

## 3. Arquitectura y dependencias actuales [I]

| Pieza | Responsabilidad | Depende de |
|---|---|---|
| `plantillas.py` | identidad: qué tipo de sitio es | nada |
| `backrooms.py` | geometría y sitios posibles | la ficha |
| `nuevo_mapa.py`, `nuevo_tema.py` | escribir la escena y sus datos | una escena base de la que copia capas, variables y tilemaps |
| `cartografia.py` | sacar habitaciones y conexiones | la escena, celdas de 8 y huecos sobre la rejilla |
| `lsNivel` | montar, cambiar tiles, luz y sombras | tilemaps, `Temas` |
| `lsReparto` | decidir sitios | `lsNivel`, `lsInterior`, `lsMapa`, `lsDatos.azar` |
| `lsCarto`, `lsMapaPanel` | lo explorado y el mapa | la firma de `cartografia.py` |
| `lsBucle` | mapa sin borde | tamaño del plano |
| `lsMapa` | memoria de la expedición | Ids estables (algunos salen de la posición) |

**Un dato importante:** el grafo de habitaciones y conexiones **ya existe en el juego** (`DatosGame.Cartografia.<Mapa>.Plano`), pero solo lo usa el mapa. `lsReparto` no lo mira: usa una rejilla uniforme (`Reparto.Sectores`, por ejemplo 4 × 3) que corta habitaciones por la mitad y solo sirve para equilibrar cantidades.

Decisiones vigentes que condicionan esto: ADR-021 (la fuente es el editor), ADR-073 (salas con versiones), ADR-098 (contenido repartido sobre plano fijo), ADR-102 (regiones, 150 × 150), ADR-104 y 136 (cartografía), ADR-109 (luz solo cerca), ADR-113 (plantillas), ADR-153 (nada encimado).

---

## 4. Capacidades existentes

- 9 plantillas: Pasillos, Oficinas, Piscinas, Comercio, Alcantarillas, Bosque, Campo, Carretera y Ciudad **[I]**. Todas válidas con 40 semillas cada una; de 19 a 56 ms por plano en Python **[S]**.
- Crear un mapa jugable nuevo son pocas líneas y no toca código **[I]**.
- Edificios con interior, plantas altas, tiendas, tarimas, piscinas, avenidas, sendas y salas con llave **[I]**.
- 13 puntos de interés que se giran y reflejan (8 formas) y versiones de sala elegidas por semilla **[I]**.
- **Escribir tiles en el juego ya funciona**: salas y puntos de interés lo hacen antes de poner luces y copias **[I]**. Es la base de cualquier variación futura.
- El reparto entiende distancias andando, llaves, dos rutas y escaleras **[I]**.
- Una prueba por mapa con muchas semillas, y otra (`motor.js`) que lo juega con el motor real sin errores en las 8 escenas jugables **[S]**.

---

## 5. Limitaciones y problemas

### 5.1 Del plano
1. **Sin sectores.** `HUECOS`, `ESTILO`, `SALAS`, `TABIQUES` valen para todo el mapa. `Docs/37` §7 ya lo admite: «ni varias zonas distintas en un mismo mapa». **[I]**
2. **Rejilla visible.** Muros cada 8 tiles y huecos centrados: desde el centro de una celda se ven alineadas las puertas de las siguientes. **[I]**
3. **Solo rectángulos.** Salas, casas, zonas de botín e interiores. Los interiores no admiten una L (`lsInterior` lo dice en un comentario). **[I]**
4. **Demasiadas conexiones.** Ver la tabla de §8.2. Sin pasos obligados no hay emboscada, ni defensa, ni rodeo que valga la pena. **[S]**
5. **Sin noción de ruta principal, secundaria ni secreta.** El generador conoce el árbol y lo tira al acabar. **[I]**
6. **No hay grandes estructuras propias.** Lo más grande dibujado a mano son versiones de sala (hasta 23 × 7 y 15 × 15) y los puntos de interés son de 5 × 5. **[I]**

### 5.2 Del contenido
7. **Riesgo y recompensa no van juntos** dentro de un mapa. Tampoco influye la distancia a la entrada (de −0,15 a 0,11 con las cajas). Las excepciones son las salas con llave, el jefe y los puntos de interés importantes. **[S]**
8. **El presupuesto de interés no se gasta** en mapas estrechos: Alcantarillas saca 1,2 puntos de media porque casi no hay claros de 7 × 7. **[S]**
9. **El Bosque saca siempre los mismos cuatro** puntos de interés: su lista cabe entera en el presupuesto. **[S]**
10. **Quedan sectores vacíos**: la mediana es de 2 o 3 de cada 12 en varios mapas. Puede ser descanso o relleno sin sentido; hoy es casualidad, no diseño. **[S]**

### 5.3 De herramientas y datos
11. **No se puede ver un plano sin abrir GDevelop**, ni medir si es variado. **[I]**
12. **Los Niveles 0 y 1 no se pueden regenerar sin perder retoques.** Pero los retoques son pocos: 21 tiles de muro en cada uno, 2 salidas, 6 cajas y unas zonas. Los otros cinco mapas salen idénticos a sus muros actuales desde su ficha. **[S]**
13. **Documentación con cifras viejas**: `Docs/26` §4 da el Centro como 80 × 64 (es 144 × 112) y `Docs/37` da presupuestos 5 y 7 a los Niveles 0 y 1 (son 7 y 9). **[I]**

---

## 6. Elementos reutilizables

| Elemento | Dónde | Tamaño | Entradas | Giro | Lleva contenido | ¿Sirve en cualquier mapa? |
|---|---|---|---|---|---|---|
| Plantilla | `plantillas.py` | libre | no aplica | no | sí | sí |
| Punto de interés | `DatosGame.PuntosInteres` | hasta 5 × 5, claro de 7 × 7 | rodeado de paso: no necesita | 8 formas | cajas, enemigos, decoración | sí, si hay claro |
| Versión de sala | `VersionesSala` por grupo | exacto a su zona | respeta los huecos del plano | solo si es cuadrada y lleva `Gira` = 1 | cajas y coberturas por leyenda | solo donde haya zona de ese grupo: hoy Niveles 0 y 1 |
| Zona de botín | `ZonasBotin` | rectángulo de celdas | por los bordes de celda | no | tipo de cajas y muebles | sí |
| Edificio y pisos | `EDIFICIOS`, `CASAS`, `Interiores` | rectángulo de celdas | puertas y escaleras | no | zona, cajas | sí |
| Encuentro, evento, salida, clima, patrulla | `DatosGame` | no aplica | no aplica | no aplica | son contenido | sí |
| Tema (atlas) | `Temas` | 64 tiles | no aplica | no | no | sí; los 32 fijos están llenos |

**Cómo se evita el solape [I]:** en Python, una celda es de una sola región; en el juego, la ocupación común de `lsReparto`. **Puntos de aparición dentro de una pieza:** sí en puntos de interés y versiones de sala, por letras de una leyenda. **Dependencia de un mapa concreto:** ninguna pieza nombra objetos o eventos de un mapa; dependen de los objetos globales y del tema.

### ¿Qué piezas hacen falta de verdad? [R]
No todo debe ser una habitación modular. Montar el mapa solo con habitaciones prefabricadas daría piezas reconocibles y repetidas, y no sirve para un bosque. Hacen falta ocho tipos, tres de ellos ya hechos:

| Pieza | Qué es | Estado |
|---|---|---|
| **Sector** | región irregular con papel y reglas propias | nuevo |
| **Espacio** | habitación o claro hecho de varias celdas: rectángulo, L, T, cruz, irregular | hoy solo rectángulo |
| **Conexión** | paso entre espacios: grieta (2), normal (3), ancha (5), abierta, puerta, con llave, cortable | hoy 2, 3 y abierta |
| **Estructura** | instalación dibujada a mano de 2 × 2 a 4 × 4 celdas, con bocas y contenido | nuevo; amplía la idea de `Plano` |
| **Patrón de cobertura** | cómo se cubre un espacio de combate | hoy una regla global |
| **Hito** | algo único que se ve de lejos y orienta | nuevo; puede ser una estructura |
| **Versión de sala** | relleno que cambia | hecho |
| **Punto de interés** | detalle pequeño con recompensa | hecho |

---

## 7. Elementos comunes, duplicados y específicos

| Responsabilidad | Hoy | Propuesta [R] |
|---|---|---|
| Estructura espacial | común, reglas por mapa | común, reglas **por sector** |
| Colocación | común (`lsReparto`) | igual |
| Conexiones | común, una probabilidad por mapa | común; cuántas y de qué tipo, por sector |
| Reglas de distribución | por mapa (`Reparto`) | por mapa, más el papel del sector |
| Habitaciones y estructuras | comunes; grupos usados en 2 mapas | biblioteca común; cada perfil elige qué admite |
| Zonas abiertas y cerradas | por mapa (`Abierto`) | por sector |
| Enemigos y encuentros | listas por mapa | igual, con densidad por papel |
| Botín | tope por mapa, tabla por zona | igual, con cantidad y tabla por papel, **sin pasar el tope** |
| Eventos | pesos por mapa | igual, con sitio preferido por papel |
| Extracciones | tipos y separación por mapa | igual, con papel admitido |
| Ambientación | tema, clima, sonido por mapa | por mapa; suelo o luz distintos por sector |
| Navegación | común | común, sin cambios |
| Validación | común | común; objetivos numéricos por perfil |
| Persistencia | común | común, más «qué plano tocó» |

**Duplicado de verdad [I]:** capas, variables y tilemaps en cada escena (obliga GDevelop; `val/datos.py` vigila), el rango de tiles sólidos escrito en cuatro sitios, y la regla de «qué es una habitación», en `cartografia.py` y en la firma de `lsCarto`.
**Específico de un mapa [I]:** las fichas de los Niveles 0 y 1, anteriores a las plantillas; `centro.py`, que añade su función `interes`; y los retoques a mano.

---

## 8. Variedad y calidad espacial

### 8.1 Los siete mapas, medidos [S]

| Mapa | Tiles | Amplio | Mayor claro | Vista media / larga (px) | Cobertura en combate | Muros que cambian por semilla |
|---|---|---|---|---|---|---|
| Nivel 0 | 112 × 72 | 0 % | 7 | 192 / 608 | 93 % | 19,8 % |
| Nivel 1 | 120 × 80 | 0 % | 7 | 208 / 672 | 96 % | 19,5 % |
| Centro | 144 × 112 | 33 % | 15 | 208 / 784 | 56 % | 0,9 % |
| Bosque | 112 × 80 | 40 % | 15 | 1280 / 1280 | 94 % | 6,2 % |
| Campo | 128 × 96 | 94 % | 17 | 1280 / 1280 | 45 % | 10,1 % |
| Alcantarillas | 104 × 72 | 0 % | 7 | 128 / 400 | 95 % | 0,2 % |
| Comercio | 128 × 88 | 17 % | 15 | 384 / 1280 | 93 % | 2,3 % |

*Amplio*: parte del suelo dentro de un cuadrado libre de 9 × 9. *Cobertura*: parejas a distancia de tiro (6 a 11 tiles) en las que hay algo tras lo que cubrirse a 8 tiles o menos en línea recta. Definiciones completas en el Anexo A. En Bosque y Campo el porcentaje de cambio engaña: hay tan pocos muros que un punto de interés ya cuenta mucho.

### 8.2 Las rutas [S]

| Mapa | Habitaciones | Conexiones | De paso obligado | Con un solo acceso |
|---|---|---|---|---|
| Nivel 0 | 65 | 114 | 5 | 8 % |
| Nivel 1 | 76 | 140 | 5 | 5 % |
| Centro | 112 | 152 | 24 | 19 % |
| Bosque | 5 | 7 | 2 | 40 % |
| Campo | 7 | 16 | 0 | 0 % |
| Alcantarillas | 75 | 104 | 12 | 13 % |
| Comercio | 30 | 71 | 2 | 7 % |

### 8.3 Respuesta a cada duda

| Pregunta | Respuesta |
|---|---|
| ¿Repetición? | Sí. Con otra semilla la misma plantilla da otro dibujo y la misma experiencia: en Oficinas, de 78 a 86 habitaciones y de 2,6 a 3,1 conexiones por habitación en 40 semillas **[S]** |
| ¿Simetría? | No hay simetría; hay **regularidad**: todo al paso de 8 tiles **[S]** |
| ¿Exceso de cuadrados? | Sí. No existe otra forma, y dos de cada tres habitaciones de los Niveles 0 y 1 son una sola celda (66 y 67 %) **[S]** |
| ¿Falta de espacios abiertos? | En Nivel 0, Nivel 1 y Alcantarillas, total. En Campo pasa lo contrario. **Ningún mapa mezcla las dos cosas por sectores**; el Centro y el Comercio son los más cercanos **[S]** |
| ¿Rutas simples? | Al revés: hay tantas que ninguna importa **[S]** |
| ¿Sectores inútiles? | Los hay sin enemigos y sin nada que los distinga **[S]** |
| ¿Puntos de interés mal puestos? | Bien separados, pero el sitio no los hace más peligrosos ni más accesibles; faltan en Alcantarillas y se repiten en Bosque **[S]** |
| ¿Riesgo y recompensa? | Entre mapas sí (peligro y tope suben juntos). Dentro de un mapa, casi nada **[S]** |
| ¿Orientación? | El mapa ayuda, pero no hay hitos y las habitaciones se parecen. Que el jugador se pierda «mal» es **[H]**: se comprueba jugando |

### 8.4 Cómo ganar variedad sin dibujar más habitaciones [R]
Por orden de lo que dan a cambio de lo que cuestan:

1. **Contraste por sectores.** Un laberinto junto a una explanada se nota más que veinte habitaciones nuevas.
2. **Menos conexiones, pero distintas.** Cada sector con 2 a 4 bocas; dentro, las que pida su papel.
3. **Papeles que rotan.** Un sector puede ser hoy de saqueo y mañana de alto riesgo: mismo sitio, otra decisión. Es dato, no geometría.
4. **Varios planos por mapa**, elegidos por la semilla.
5. **Formas compuestas** (L, T, cruz) uniendo celdas, esquinas cortadas, nichos y huecos descentrados.
6. **Estructuras** únicas como hitos: pocas y memorables.
7. **Conexiones cortables**: un derrumbe o una puerta soldada cambia la ruta de hoy.

---

## 9. Sectores: papeles y control del riesgo [R]

Un **papel** es una fila de datos. Estos valores son punto de partida para probar, no balance cerrado:

| Papel | Geometría | Bocas | Enemigos | Cajas | Otros |
|---|---|---|---|---|---|
| Entrada | media, cubierta | 3 o más | ×0,3 | ×0,5 | sin élite cerca |
| Exploración | la del perfil | 2 a 4 | ×0,8 | ×0,8 | terminal, historia, atajos |
| Saqueo | habitaciones pequeñas | 2 o 3 | ×1 | ×1,5 | muebles, versiones de sala |
| Alto riesgo | estructura más explanada | 2, una puede llevar llave | ×1,8 | ×1,2, mejor tabla | jefe, élite, interés caro |
| Instalación | una estructura | 2 o 3 | ×1,2 | la suya | interruptor, máquina, hito |
| Combate | claro de 12 × 12 o más con patrón de cobertura | 3 o 4 | ×1,2 | ×0,3 | sitio para eventos y convoyes |
| Extracción | mixta, con cobertura | 2 o más | ×0,8 | ×0,2 | una salida |
| Secreto | pequeña | 1, escondida o con llave | 0 a ×1 | pocas y buenas | no cuenta para llegar a nada |

«Zona de interés» no es un papel aparte: es la suma de Instalación, Alto riesgo y los puntos de interés.

**Cómo se controla cada cosa:** dificultad y densidad, multiplicador por papel sobre los datos del mapa; calidad, tabla por papel con el tope de `RarezaMax` intacto; élite, papeles por los que entra y que visita; eventos, papel preferido; visibilidad, claro máximo y patrón de cobertura; accesibilidad, número y tipo de bocas.

**Reglas que hacen táctico un mapa, y que una prueba puede medir:**
1. De cada entrada a cada salida libre hay un camino que **no pisa Alto riesgo**, y el que lo pisa es más corto o pasa por más valor.
2. Todo sector de Alto riesgo tiene dos bocas separadas: se puede rodear y se puede huir.
3. Ninguna salida depende de un solo paso (ya existe: `Rutas 2`).
4. Todo sector de Combate tiene un 80 % de cobertura o más.
5. Dos sectores vecinos no comparten papel, salvo Exploración.
6. Lo secreto nunca corta el camino a nada obligatorio.

### PvP: aclaración necesaria
**Hoy no hay PvP [I].** El juego es PvE; el modo con amigos es cooperativo, en prealfa y apagado de serie, y a otro jugador solo lo hieren las explosiones (ADR-157), no las balas. Quien hace de rival es el **élite incursor** (`Mapas.<Id>.Incursor`): saquea, se cubre y pelea también con otros élites. Todo lo de arriba (rodeos, emboscadas, atracción de los puntos de interés) sirve igual para élites y para un PvP futuro, así que **el generador no tiene que esperar a esa decisión**. El PvP real sería un proyecto aparte de red y reglas.

---

## 10. Integración, riesgos técnicos y rendimiento

### 10.1 Con los demás sistemas

| Sistema | Relación hoy | Qué exige a los planos nuevos |
|---|---|---|
| **Pathfinding** (`lsNav`) | rejilla de 16 px; el tilemap es un obstáculo y las puertas y cajas también; como mucho 4 rutas por fotograma **[I]** | huecos de 2 tiles o más; ninguna «grieta» de 1 tile en rutas de enemigos, porque los cuerpos grandes no caben |
| **Robots que buscan sitio** (`lsIA`) | se cubren a 192 px como mucho y en línea recta; cada arma ataca entre 130 y 300 px **[I]** | cobertura cada 6 tiles o menos en lo abierto. Hoy Campo (45 %) y Centro (56 %) se quedan cortos **[S]** |
| **Élite** | va de caja en caja y por los `PuntoPatrulla`; entra lejos de ti **[I]** | que cada sector tenga puntos de ronda; si no, no lo visita |
| **Colisiones** | tiles sólidos 8 a 15 y 29 **[I]** | nada nuevo mientras se usen esos tiles. No hay diagonales: una esquina cortada es una escalera de tiles |
| **Luz y sombras** | se crean solo cerca de la cámara **[I]** | nada; muchos muros sueltos en pantalla crean más tiras de sombra **[H]** |
| **Patrullas** | puntos fijos puestos en Python **[I]** | que se generen por sectores; si una conexión se corta, la ronda no puede pasar por ella |
| **Botín, jefes, eventos** | por mapa y por zona **[I]** | leer el papel (§11) |
| **Puertas y llaves** | una puerta por borde; la de llave se decide al final para no encerrar nada **[I]** | que la llave nunca sea el único camino a algo obligatorio |
| **Interiores** | un rectángulo **[I]** | un sector en L no puede ser un solo `Interior`; o rectangular, o sin techo |
| **Cartografía** | un plano por mapa, con firma y celdas de 8 **[I]** | los muros entre celdas deben seguir en la rejilla; dentro de la celda hay libertad. Un plano por variante |
| **Persistencia** | recalcula desde la semilla **[I]** | recordar qué plano tocó; Ids estables en cada plano |
| **Portales entre mapas** | por Id de portal **[I]** | los mismos Ids en todos los planos de un mapa |
| **Misiones** | un suceso puede apuntar a un punto X, Y, a una zona o a un Id del mapa **[I]** | zonas e Ids iguales en todos los planos; nada de X, Y fijos |
| **Marca del jugador** | `Perfil.Marcadores.<Mapa>` se conserva entre expediciones **[I]** | guardarla por plano, o señalará otro sitio |
| **Con amigos** | la semilla se comparte y cada uno monta el mismo mapa **[I]** | nada, si el plano sale de la semilla y los dos tienen la misma versión del juego |

### 10.2 Rendimiento

| Tema | Lo comprobado | Lo que falta |
|---|---|---|
| Generar un plano | 19 a 56 ms en Python **[S]** | nada: es fuera del juego |
| Montar y repartir | mediana 52 a 174 ms según mapa, máximo 215 **[S]**, en Node, sin dibujar | en GDevelop y en un móvil **[H]** |
| Objetos al empezar | 237 (Campo) a 804 (Nivel 1) en la simulación **[S]** | cuántos aguanta un móvil **[H]** |
| Muros | se guardan 9 copias por el mapa sin fin: 72.000 tiles en el Nivel 0, 145.000 en el Centro **[I]** | coste real en el motor **[H]** |
| Pathfinding | rutas limitadas y repartidas **[I]** | laberintos grandes alargan la búsqueda **[H]** |
| Tamaño del proyecto | 10,8 MB; cada escena de mapa ocupa 113 a 266 KB, más 3 a 33 KB de cartografía **[S]** | cuándo se resiente el editor **[H]** |
| Guardado | el plano no se guarda; crece solo con lo que tocas **[I]** | nada |

**No hay ni una medida de fotogramas por segundo en GDevelop** (EST-12 sigue pendiente). Por eso no se propone ninguna optimización. Lo único prudente es no pasar de 150 × 150 y medir antes de crecer.

### 10.3 Riesgos de la propuesta

| Riesgo | Gravedad | Cómo se evita |
|---|---|---|
| Cambiar `backrooms.py` altera los mapas actuales | alta | regla: una ficha sin `SECTORES` da el mismo resultado, tile a tile. Hoy ya se cumple en 5 de 7 mapas y se puede automatizar |
| `backrooms.py` se vuelve inmanejable (350 líneas muy densas, casi todo en una función) | media | sacar a funciones solo lo que se toca en cada fase |
| Planos bonitos y malos de jugar | alta | puerta de salida: el usuario juega los tres perfiles antes de migrar nada |
| El sistema de papeles se complica | media | multiplicadores sobre lo que ya hay; ninguna regla nueva en código por cada papel |
| Mucho sin probar acumulado | alta | las fases 97 a 284 no se han jugado a mano; la fase 0 lo ataja para lo que toca |

---

## 11. Arquitectura recomendada

### 11.1 Alternativas

| Opción | A favor | En contra | Veredicto |
|---|---|---|---|
| **A. Dejarlo y añadir plantillas** | gratis | sigue la rejilla, las reglas globales y el plano fijo | no llega a la visión |
| **B. Ampliar `backrooms.py` con sectores y hacer varios planos por mapa** | aprovecha todo; los planos se ven y retocan en GDevelop; puertas, rutas, interiores y validadores siguen valiendo | número finito de planos; el proyecto crece | **recomendada** |
| **C. Generar el plano dentro del juego (JavaScript)** | planos infinitos | rehacer en JS el generador, las puertas, zonas, rutas, interiores y la cartografía; doble mantenimiento con Python; no se puede retocar; un plano malo le llega al jugador | no ahora. **La velocidad no es el problema**: lo es todo lo que cuelga del plano |
| **D. Montar habitaciones prefabricadas** | cada pieza, muy cuidada | muchas piezas o se repiten; no vale para exteriores; encajar bocas | solo como **estructuras** dentro de B |
| **E. Colapso de onda, BSP y similares** | conocidos | dan textura, no intención: no saben de rutas ni de riesgo; BSP da más rectángulos | no |

**¿Y los planos finitos?** En este género no es un defecto: aprenderse el sitio es parte de la gracia. Tres planos, por papeles que rotan, por versiones de sala, por reparto, dan más partidas distintas de las que nadie jugará, y todas revisadas **[R]**. Si algún día hiciera falta la opción C, los sectores y papeles de B serían su entrada: no se tira nada.

### 11.2 Dónde viven los planos: escenas

Se comparan dos formas:

| | **Una escena por plano** | Un texto con el plano que el juego aplica |
|---|---|---|
| Puertas, zonas, rutas, interiores | ya funcionan | hay que crearlos en marcha antes de que arranquen las librerías |
| Retocar a mano | en el editor | no |
| Validadores | los de hoy | nuevos |
| Coste | 113 a 266 KB por plano | menos de la mitad **[H]** |

**Se recomienda la escena [R].** `Docs/29` §2 descartó «varias escenas enteras por nivel» porque habría que *dibujar y mantener* cada una tres veces. Con planos generados desde una ficha esa razón desaparece; la otra («dentro de una partida no cambia nada») sigue siendo cierta y no es lo que se busca aquí. Requiere tu visto bueno.

### 11.3 El diseño

```
Biblioteca común (datos)                    Perfil de cada mapa (datos)
  Papeles      cuánto de cada cosa            plantilla: estilo y sectores que pide
  Estructuras  instalaciones dibujadas        planos: una SEMILLA por plano
  Versiones de sala, puntos de interés        Reparto, Ajustes, listas con pesos
             \                               /
              backrooms.py: sectores -> bocas -> espacios -> bordes -> dibujo -> comprobar
                              |
              escena por plano + Cartografía (habitaciones, conexiones y SECTORES)
                              |
              juego: semilla -> plano -> papel de cada sector -> lsReparto -> validar
```

**El generador, por pasos.** Entre `casas` y las regiones se añade un paso:
1. **Sectores:** se siembran centros separados y crecen celda a celda hasta su tamaño. Salen irregulares y dan la vuelta al mapa.
2. **Bocas:** árbol entre sectores vecinos más las conexiones que pida cada papel. Un borde de sector sin boca es muro, agua, árboles o desnivel según el estilo.
3. **Dentro de cada sector**, lo de hoy, pero leyendo sus reglas: `regla(celda, "HUECOS")` en lugar de `d["HUECOS"]`. Ese es el cambio de fondo; el resto del código sigue.

**Cómo se configura** (ejemplo orientativo, no es formato cerrado):

```python
"Complejo": {
  "SECTORES": [
    {"Id": "Patio",    "Papeles": ["Combate"],              "Parte": .20, "Reglas": "Explanada"},
    {"Id": "Oficinas", "Papeles": ["Saqueo", "AltoRiesgo"], "Parte": .25, "Reglas": "Oficinas"},
    {"Id": "Tuneles",  "Papeles": ["Exploracion"],          "Parte": .30, "Reglas": "Laberinto"},
    {"Id": "Central",  "Papeles": ["Instalacion"],          "Estructura": "SalaMaquinas"},
  ],
  "OBJETIVOS": {"Amplio": (15, 40), "Cobertura": (80, 100)},
}
```

`Papeles` con más de uno es lo que permite rotar: el juego elige con la semilla. `Reglas` reutiliza las claves de estilo que ya existen.

**En el juego:**
- `DatosGame.Mapas.<Id>.Planos`: lista de escenas. Sin ella, se usa `Escena` como hoy.
- `DatosGame.Cartografia` pasa a guardarse por plano y gana los sectores: una letra por celda (unas 126 letras en un mapa como el Nivel 0) y su papel.
- `lsReparto` cambia la rejilla uniforme por ese dato. Sin él, sigue la rejilla: los mapas viejos no se enteran.
- `DatosGame.Papeles.<Papel>`: multiplicadores y listas admitidas (§9).

**Estructuras:** el mismo formato de texto con leyenda que `PuntosInteres.<Id>.Plano`, más las bocas y los papeles en que valen. Las estampa el generador, así que pueden tener puertas y zonas de verdad, cosa que un punto de interés no puede.

**Expedición ya generada:** se conserva igual que hoy. El plano y los papeles salen de `Expedicion.Semilla`; se apunta el plano en `Expedicion.Mapas.<Id>` y al volver todo coincide.

### 11.4 Qué se conserva, qué cambia, qué no se hace

| Se conserva | Se modifica | No se hace |
|---|---|---|
| `lsNav`, `lsIA`, `lsBucle`, `lsNivel`, `lsMapa`, puertas, luces | `backrooms.py`: reglas por celda y sectores | otro generador |
| la semilla y el recálculo | `lsReparto`: sector con papel | un editor visual propio |
| `PuntosInteres`, `VersionesSala`, `ZonasBotin` | `cartografia.py`: sectores y un plano por escena | generación en JavaScript |
| validadores | los sitios que leen `Mapas.<Id>.Escena` (abajo) | reglas de código por mapa |
| `nuevo_mapa.py` como única puerta | `plantillas.py`: perfiles con sectores | optimizar sin medir |

**Sitios que suponen una escena por mapa [I]** (los que toca la fase de planos): bloque de inicio de `Escena_Mapa`; portales y `lsViaje` en `Sis_Expedicion`; el selector y un efecto en `Sis_Objetos`; `lsRed` (acuerdo, nombre de escena y Volver); `Config.Sonido.Escenas` y `Config.Camara.Escenas`; y en herramientas, `nuevo_mapa.py`, `cartografia.py`, `indice_mapas.py`, `val/mapa.py`, `val/datos.py`, `val/reparto.js` y `val/carto.js`. Es una lista corta: una función «escena de este mapa hoy» y otra «mapa de esta escena» lo cubren.

### 11.5 Herramientas

| Necesidad | Hoy | Falta |
|---|---|---|
| Ver la estructura | solo en GDevelop | **sí** |
| Habitaciones y conexiones | datos en `Cartografia`, sin dibujo | dibujarlas |
| Rutas principales y alternativas | solo «dos rutas» de las salidas | pasos obligados y rutas |
| Zonas inaccesibles | `comprobar`, `val/mapa.py`, `val/reparto.js` | no |
| Puntos de aparición | `VER=1` en `reparto.js`, en texto | dibujarlos |
| Solapamientos | `val/reparto.js` | no |
| Objetivos y extracciones | `val/reparto.js` | no |
| Repetir por semilla | `ConfigGame.Debug.Semilla` y el tercer dato de `reparto.js` | no |
| Estadísticas | reparto, no geometría | **sí** |
| Detectar problemas | errores, no aburrimiento | umbrales por perfil |

**Con una herramienta basta [R]:** `Herramientas/planos.py`, que lee una escena o una ficha y saca (a) un PNG con sectores, conexiones, pasos obligados, entradas, salidas, cajas y rondas, y (b) las medidas del Anexo A. Con varias semillas, una hoja de contactos. Todo lo demás ya existe. En el juego no hace falta nada.

---

## 12. Roadmap de evolución [R]

Cada fase es un PR, deja el juego jugable y se puede parar ahí. Al aprobarse, entran en `Docs/08` desde EST-116.

```
F0 decidir -> F1 ver y medir -> F2 sectores -> F3 formas y conexiones --> F5 tres perfiles -> F6 varios planos -> F7 cierre
                                     \-------> F4 reparto por papeles --/
```

### F0. Decidir y tener una referencia
- **Objetivo:** respuestas a §13 y una partida jugada en Nivel 0, Centro y Campo.
- **Problema que resuelve:** se diseñaría sobre mapas que nadie ha jugado y sin saber su coste.
- **Sistemas y archivos:** `Docs/07` (ADR nuevo), `Docs/08`, `Docs/12`; EST-05 y EST-12.
- **Cambios:** ninguno en el juego.
- **Dependencias:** el usuario.
- **Riesgos:** saltársela.
- **Criterios de aceptación:** decisiones escritas; fotogramas por segundo y tiempo de carga de los tres mapas apuntados.
- **Pruebas:** a mano en GDevelop, con su depurador.

### F1. Ver y medir
- **Objetivo:** `Herramientas/planos.py` (§11.5).
- **Problema que resuelve:** no se puede juzgar un plano ni compararlo con otro.
- **Sistemas y archivos:** el archivo nuevo, `Herramientas/LEEME.md`, `val/herramientas.py`.
- **Cambios:** solo añade. De paso, corregir las cifras viejas de `Docs/26` y `Docs/37`.
- **Dependencias:** ninguna; se puede hacer sin esperar a F0.
- **Riesgos:** ninguno para el juego.
- **Criterios de aceptación:** da las tablas de §8 para los siete mapas y un PNG legible de cada uno; una comprobación confirma que las cinco fichas regenerables dan los mismos muros que su escena.
- **Pruebas:** `val/herramientas.py`.

### F2. Sectores en el generador
- **Objetivo:** un plano con zonas de reglas distintas.
- **Problema que resuelve:** límites 1 y 3 de §1.
- **Sistemas y archivos:** `backrooms.py`, `plantillas.py`, `cartografia.py`.
- **Cambios:** paso de sectores y bocas; reglas leídas por celda; rondas, guardias y cajas por sector; la cartografía guarda los sectores.
- **Dependencias:** F1.
- **Riesgos:** alterar mapas actuales; romper la unión por los lados.
- **Criterios de aceptación:** sin `SECTORES`, mismo resultado tile a tile; con ellos, 40 de 40 semillas válidas; cada sector con las bocas que pide; en un mismo plano, un sector con 0 % de amplio y otro con más del 60 %.
- **Pruebas:** `planos.py`, `val/herramientas.py`, `val/mapa.py`, `val/carto.js`.

### F3. Formas, conexiones y estructuras
- **Objetivo:** quitar la sensación de cuadrícula y tener hitos.
- **Problema que resuelve:** límite 2.
- **Sistemas y archivos:** `backrooms.py`, `plantillas.py`, un archivo de datos con las estructuras.
- **Cambios:** espacios en L, T y cruz; huecos descentrados y de 5 tiles; esquinas cortadas y nichos dentro de la celda; patrones de cobertura; de 4 a 6 estructuras para empezar.
- **Dependencias:** F2.
- **Riesgos:** la cartografía exige que el muro entre celdas siga en la rejilla; los interiores son rectángulos; un nicho puede atrapar a un robot.
- **Criterios de aceptación:** menos de un tercio de habitaciones de una sola celda en los sectores que no sean laberinto; ningún hueco en ruta de enemigos menor de 2 tiles; cobertura del 80 % o más en sectores de Combate; cartografía válida.
- **Pruebas:** las de F2, `val/navegacion.js` y ver a un robot grande cruzar cada estructura en GDevelop.

### F4. Reparto por papeles
- **Objetivo:** que el peligro pague.
- **Problema que resuelve:** límite 4, y los puntos de interés de Alcantarillas y Bosque.
- **Sistemas y archivos:** `lsReparto`, `DatosGame.Papeles`, `Mapas.<Id>.Reparto`, `lsPatrullas` e `Incursor` (solo por dónde entran), `Docs/37`, `val/reparto.js`, `val/botin.js`, `val/datos.py`.
- **Cambios:** el sector sale de los datos; multiplicadores y listas por papel; papel elegido por semilla cuando hay varios.
- **Dependencias:** F2. No necesita F3.
- **Riesgos:** desequilibrar el botín; `lsReparto` supera su tamaño y hay que sacar una pieza (ADR-130).
- **Criterios de aceptación:** un mapa sin sectores reparte igual que antes; con ellos, relación entre enemigos y valor por sector de 0,5 o más; siempre hay un camino a una salida libre sin pisar Alto riesgo; nada pasa de `RarezaMax`.
- **Pruebas:** `sim.js`, `val/reparto.js`, `val/botin.js`, `val/azar.js`, `val/motor.js`.

### F5. Los tres perfiles
- **Objetivo:** demostrar que un solo núcleo da tres experiencias.
- **Problema que resuelve:** la duda de fondo de esta auditoría.
- **Sistemas y archivos:** tres fichas en `niveles/`, tres escenas en la pestaña Pruebas.
- **Cambios:** solo datos. **Si un perfil necesita una línea de código propia, F2 a F4 no están bien.**
- **Dependencias:** F3 y F4.
- **Riesgos:** que cumplan los números y aburran.
- **Criterios de aceptación:** la tabla de abajo en 20 semillas de cada uno, y **tu visto bueno tras jugarlos**.
- **Pruebas:** todos los validadores, `val/motor.js` y partida a mano.

| Objetivo | 1. Complejo laberíntico | 2. Exterior abierto | 3. Híbrido |
|---|---|---|---|
| Idea | búnker de túneles, salas y un patio interior | campo con granja, bosque denso y torre de radio | base: patio, oficinas, túneles y central |
| Suelo amplio | 5 a 15 % | 50 a 75 % | 25 a 45 % |
| Vista media | menos de 250 px | más de 700 px | 300 a 600 px |
| Cobertura en combate | 90 % o más | 80 % o más | 85 % o más |
| Conexiones de paso obligado | 10 a 25 % | menos del 10 % | 10 a 20 % |
| Papeles distintos | 5 o más | 4 o más | 6 o más |
| Puntos de interés por expedición | 3 o más | 4 o más | 4 o más |
| Qué arma manda | corta | larga | depende del sector |

Los tres usan el mismo `backrooms.py`, el mismo `lsReparto` y los mismos papeles; solo cambia la ficha.

### F6. Varios planos por mapa
- **Objetivo:** que la estructura cambie entre expediciones.
- **Problema que resuelve:** límite 5.
- **Sistemas y archivos:** la lista de §11.4, `Perfil.Marcadores`, `Docs/29`.
- **Cambios:** `Mapas.<Id>.Planos`; el plano sale de la semilla; mismos Ids de portales y de misión en todos.
- **Dependencias:** F5 aprobada.
- **Riesgos:** volver a otro plano a mitad de expedición; amigos en planos distintos; el proyecto crece unos 0,2 MB por plano.
- **Criterios de aceptación:** 3 planos en un mapa; ir y volver por un portal no cambia nada; dos jugadores con la misma semilla ven lo mismo; la marca del mapa no aparece donde no es.
- **Pruebas:** `val/guardado.js`, `val/red.js`, `val/azar.js`, `val/carto.js`, `val/motor.js` y una partida con amigo a mano.

### F7. Cierre
- **Objetivo:** llevar lo aprobado al juego de verdad y decidir qué se queda.
- **Problema que resuelve:** mapas viejos y nuevos conviviendo sin criterio.
- **Sistemas y archivos:** fichas de los Niveles 0 y 1, mapas de Pruebas, `Docs/26`, `Docs/37`, `Docs/GUIA_CONTENIDO.md`.
- **Cambios:** según §13. Opcional, y solo si F6 sabe a poco: conexiones cortables por semilla, usando las que sobran del árbol para no encerrar nada.
- **Dependencias:** F6.
- **Riesgos:** perder retoques a mano (están contados en §5.3).
- **Criterios de aceptación:** ningún mapa sin dueño ni sin ficha; la guía explica cómo hacer un perfil nuevo.
- **Pruebas:** todas, y recorrido corto de `Docs/12`.

**Si solo se hiciera una parte:** F1, F2 y F4 dan la mayor mejora con el menor cambio.

---

## 13. Decisiones que requieren tu aprobación

| # | Decisión | Recomiendo | Si no |
|---|---|---|---|
| 1 | ¿Ampliar `backrooms.py` con sectores en lugar de generar dentro del juego? | **Sí** (opción B) | la C es un proyecto mucho mayor y tira lo hecho |
| 2 | ¿Varios planos por mapa, uno por escena? Cambia ADR-098 y lo descartado en `Docs/29` | **Sí, 3 por mapa**, a partir de F6 | el mapa sigue siendo el mismo y solo rotan papeles y contenido |
| 3 | ¿PvP real o élites que hacen de rival? | **Élites**; el diseño ya sirve para los dos | el PvP es otro proyecto, sobre todo de red |
| 4 | ¿Qué pasa con los Niveles 0 y 1? | **No tocarlos** hasta aprobar los tres perfiles | rehacerlos pierde retoques, pocos y conocidos |
| 5 | ¿Un sector más peligroso puede dar mejor botín que el resto de su mapa? | **Sí, sin pasar el tope del mapa** (ADR-099 intacto) | el riesgo solo dará más cantidad |
| 6 | ¿Los tres perfiles sustituyen a mapas de Pruebas? | **Decidirlo al jugarlos**; no borrar nada antes | la pestaña crece |
| 7 | ¿Tamaño máximo? | **Seguir en 150 × 150** hasta medir en GDevelop | puede ir lento en móvil, sin saberlo |
| 8 | ¿Exteriores sin borde, como ahora? | **Sí** | con borde hay que cerrar el mapa y revisar ruido, patrullas y entradas |

Las que hacen falta para empezar son la 1 y la 4. F1 no necesita ninguna.

---

## Anexo A. Cómo se ha medido

| Prueba | Resultado |
|---|---|
| `val/reparto.js`, 40 semillas × 7 mapas | pasa |
| `val/mapa.py`, `datos.py`, `enemigos.py`, `librerias.py` | sin errores |
| `val/navegacion.js`, `carto.js`, `botin.js` | pasan |
| `val/motor.js`, motor 5.7.290, 8 escenas, semilla 1 | sin errores |
| Generador, 9 plantillas × 40 semillas | 360 de 360 válidas |

**Medidas propias** (guiones de usar y tirar, fuera del repositorio; F1 las convierte en herramienta). Los muros se leen de `Colisiones`, tal como está la escena guardada y con el mapa unido por los lados:
- **Amplio:** casillas libres dentro de algún cuadrado libre de 9 × 9, sobre el total de libres.
- **Habitación:** la regla de `cartografia.py` (dos celdas son la misma si su borde tiene 5 tiles abiertos o más).
- **Paso obligado:** conexión de `Cartografia` que, si se quita, separa el mapa. En el Centro no se cuentan las escaleras.
- **Vista:** distancia libre en línea recta desde casillas al azar, con tope de 1280 px. Mediana y percentil 90. Los obstáculos bajos no la tapan.
- **Cobertura:** parejas a 6-11 tiles con tiro limpio; se busca a 8 tiles o menos del enemigo una casilla tapada a la que llegue en línea recta.
- **Muros que cambian:** 12 semillas por mapa, todas contra todas; casillas distintas sobre la unión de sus muros; mediana.
- **Riesgo y recompensa:** correlación por sector de `Reparto.Sectores` entre número de enemigos y número de cajas (muebles incluidos) al empezar; mediana de 12 semillas. Cuenta cajas, no su valor.

**No comprobado:** nada se ha jugado a mano ni medido en GDevelop o en un móvil. Que los sectores, papeles y planos propuestos **diviertan** es una hipótesis hasta F5.
