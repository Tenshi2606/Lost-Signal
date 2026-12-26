# Salidas, llaves, sonido, máquinas, caja fuerte y resultados (fases 151-156)

Nada de esto se ha probado en GDevelop: tabla de pruebas en `Docs/12`.

## 1. Salidas distintas (ADR-089)
Cada `PuntoExtraccion` tiene una variable `Tipo`. Un tipo son solo datos (`DatosGame.Extracciones.<Tipo>`); lo que no se pone, no se pide.

| Tipo | Qué pide | Dónde está |
|---|---|---|
| `Libre` | nada | Nivel 0 Escalera, Nivel 1 Conducto |
| `Corriente` | encender su generador (objeto `Interruptor` con `Salida` = nombre del punto) | Nivel 0 Montacargas |
| `Pago` | 2 Componentes y 4 Chatarra; tarda 12 s | Nivel 0 Compuerta |
| `Contrabando` | 300 créditos; tarda 15 s | Nivel 1 Contrabandista |
| `Tardia` | que pasen 5 minutos de expedición | Nivel 1 Túnel |
| `Ruidosa` | llamarla y aguantar 50 s: la sirena se oye a 900 px y salen 4 grupos fuera de la cámara que van hacia ella | Nivel 0 Ascensor viejo, Nivel 1 Muelle |

- **Extraer es sostener un enlace (23-dic, ADR-100):** dentro del círculo el anillo se llena; al salir espera 0,8 s y luego baja a la mitad de velocidad; un golpe lo para 0,6 s. Todo en `Config.Salidas.Enlace`.
- **Ruido mientras enlazas** (`Extracciones.<Tipo>.Enlace.Ruido`, px): Libre 520, Ruidosa 600, Corriente y Tardía 200, Pago y Contrabando 0. Encender el generador, esperar o pagar compra una salida más tranquila.
- **Señales:** luz roja = cerrada, ámbar = llamarla o esperarla, verde = abierta; un pitido se acelera y sube hasta el final; los refuerzos se oyen y un aviso dice por dónde vienen. Al terminar, destello y «Botín asegurado» (1,5 s, se puede saltar) y después los resultados.
- Los campos se combinan: una salida que pague y además haga ruido es `Coste` + `Oleadas` en un tipo nuevo.
- Los grupos salen de `Encuentros`, aparecen en un `PuntoPatrulla` (nunca dentro de un muro ni a la vista) y su primera orden es ir a la salida.
- Lo que hagas dura toda la expedición, también al cruzar un portal: `Expedicion.Mapas.<Mapa>.Salidas.<Nombre>`.
- El cartel sobre el punto dice cómo está. En el inventario, la pestaña **Salidas** las enseña todas; de las que ya has visto (`Config.Salidas.Vista` px) dice a cuántos pasos y hacia dónde.
- Siempre hay una salida libre por nivel: nadie se queda encerrado sin material (`val/mapa.py` no deja que una salida quede detrás de una llave).

## 2. Un solo selector para todo lo que se usa
Antes cada sistema buscaba «lo más cercano» y ponía su propio aviso. Ahora cualquiera se apunta con `runtimeScene.lsFuentes.<Objeto> = {obj, tipo, info(o)}` y Sis_Contenedores decide, señala con el contorno y dice la tecla. Lo usan cajas, cuerpos, suelo, puertas, salidas, generadores, vendedores, mesa, tele y máquinas.

## 3. Llaves (ADR-090, `Docs/27` §6)
- Variable `Llave` en la instancia de `Puerta` = el objeto que la abre. Se gasta y la puerta queda abierta esa expedición. Un robot no la abre ni la rompe.
- 4 salas: Archivo y Puesto de seguridad (Nivel 0), Depósito y Cámara acorazada (Nivel 1), con 3 cajas cada una. La llave se busca en lo que llevas (bolsillos, mochila y llavero) y luego en la caja fuerte. Con el módulo Llavero van solas a sus casillas (`Config.Llavero.Tamanos`, ADR-162); al morir se pierden.
- `val/mapa.py` avisa si la llave no existe, si no sale en ninguna tabla de botín o si detrás queda una salida, un portal o una entrada.

## 4. Sonido
- Cada arma tiene el suyo (`Armas.<X>.Feedback.Sonido` = `Disparo_<Arma>`); volumen y tono solo se tocan en `DatosGame.Sonidos`.
- Impactos: `ImpactoMuro`, `ImpactoMetal` (robots y piezas) e `ImpactoCarne`. Recibir daño, golpe seco con chasquido eléctrico.
- Acciones: coger (y otro más llamativo desde rareza 3, `Config.Saqueo.Sonido`), abrir caja, soltar en el inventario, fabricar, curar, cerrar un trato, aprender un plano, construir y «no se puede».
- Se hacen con `python3 Herramientas/sonidos.py`; el definitivo se guarda encima con el mismo nombre en `assets/sonidos/`.

## 5. Máquinas de los módulos y caja fuerte (ADR-091)
- La máquina es una instancia de `Instalacion` puesta en la escena del Santuario, con la variable `Modulo`. Se mueve en el editor; ya no hay coordenadas en los datos.
- Animaciones: `Base` (sin construir) y `<Modulo><nivel>`. Luz con `Modulos.<Id>.Luz`. F sobre ella abre el panel en ese módulo.
- Módulos nuevos: Soporte vital (3 niveles, +10 de integridad cada uno), Servos (carga y velocidad) y Caja fuerte (2x1 y luego 2x2).
- Efectos nuevos para `Niveles[].Efectos`: `Integridad` y `CajaFuerte` (cuántos escalones de `Config.CajaFuerte.Tamanos`).
- **Caja fuerte** (`Perfil.CajaFuerte`): es la misma en el Santuario y en la expedición y no se pierde al morir. No acepta `Config.CajaFuerte.NoAcepta` (armas, mochilas y planos), para que el riesgo siga ahí.

## 6. Final de partida (ADR-092)
- Una sola pantalla (`lsResumen`, `Sis_Resumen`), al extraer, al morir y al abandonar. En el mapa si extraes o mueres; al llegar al Santuario si abandonaste. Nunca dos veces.
- Enseña lo ganado o lo perdido, tu inventario objeto a objeto con su valor (botín, equipo, caja fuerte), lo mejor que sacas o lo que más duele, un resumen escrito y las cifras de la partida. Al pasar el ratón por un objeto dice cuál es.
- Frases en `Textos.Resumen.Historia.<Tipo>`: lista de frases; cada una es una lista de versiones y sale la primera cuyos datos existen. Claves: {salida} {mapa} {tiempo} {causa} {mejor} {v} {n} {nCaja} {vCaja} {fragmentos} {misiones} {listas}…
- Aspecto en `Config.Resumen` {Colores, Bloques, Datos, Cuenta…}. Un resultado nuevo = su color, sus bloques y sus textos.
- La primera pulsación termina la cuenta; la segunda continúa. Opciones > General > «Resultados sin espera» la quita.

## 7. Interfaz y opciones
- Panel de lista: icono por fila (`icono`), ayuda propia (`Config.UI.Paneles.<tipo>.Ayuda`) y varias librerías en un panel (`Pestanas`).
- «Guardar todo» pasa la mochila al almacén. Las cantidades llevan fondo.
- Opciones nuevas: marcas de acierto, rayos del botín, resultados sin espera, tamaño y color de la mira. Tipo de opción nuevo: `lista`.

## 8. Revisión del proyecto: qué se ordenó y qué limita
Ordenado en estas fases: «lo más cercano que se puede usar» (§2), sacar grupos de enemigos (`lsEnemigos.grupo`, estaba en tres sitios), dos pantallas de resultados (§6), coordenadas de máquinas en los datos (§5), tono y volumen de las armas en dos sitios (§4) y números de versión escritos a mano en `sim.js` (ya lo comprueba `val/librerias.py`).

Lo que limita al crecer, por orden:
1. **Dificultad y botín iguales en todos los niveles**: `Mapas.<Id>.Peligro` es solo texto. Hace falta `Mapas.<Id>.Ajustes {Vida, Dano, Rareza}`.
2. (Hecho el 23-dic) `Sis_Inventario` ya va por partes: ADR-105.
3. **Un tema tiene 32 tiles fijos** (y 32 animados, ADR-115) y los 8 sólidos están todos usados. Más muebles = ampliar el atlas en `nuevo_tema.py` y `lsNivel`.
4. **Un solo JSON de 5,5 MB**: con unos 10 mapas conviene «guardar como carpeta» de GDevelop (`Docs/26` §9).
5. **`Config.Sonido.Escenas`** pide una línea por mapa: podría salir de su tema.
6. **Sin probar en el motor desde la fase 97**: es el riesgo mayor. Cada bloque nuevo se apoya en otros que nadie ha jugado.
