# 42 — Director de Expedición (fases 300 y 301, ADR-182 y 184)

`lsDirectorExpedicion` da ritmo a cada expedición: mira cómo va y decide si pasa algo, qué y dónde. No sube la dificultad ni persigue al jugador. Muchas veces decide que no pase nada.

## 1. Qué había ya y qué se reutiliza (auditoría)

| Necesidad | Quien ya lo hacía | Qué hace el Director |
|---|---|---|
| Plano, sectores y papeles | generador (`Docs/39`), `DatosGame.Papeles` | lee el papel y `Eventos` de cada sector |
| Dónde cabe cada cosa | `lsReparto` (terreno, `lejos`, `rincon`, `mueble`) | le pide sitio; no tiene rejilla propia |
| Grupos y bandos | `lsEnemigos.grupo`, acción `Pelea` de `lsMisiones` | crea por ahí, con los mismos Id y límites |
| Patrullas | `lsPatrullas` | `desvia`: una patrulla tranquila cambia de recorrido y va andando |
| Que los enemigos investiguen | `lsIA.ruido` | hace el ruido |
| Luces | `lsNivel` (lámparas que fallan) | las apaga o hace fallar un rato |
| Puertas | `lsPuertas` | `traba` una sin llave que no corte el paso |
| Señal en el mapa | `lsCarto.senal` | deja un rastro que caduca |
| Eventos de mapa y de misión | `lsMisiones` (`Mapas.<Id>.Eventos`) | **no los toca**: siguen saliendo por su cuenta |
| Salidas | `lsExtraccion` | solo pregunta; sus reglas no cambian |

El PR 116 (estructuras, altura, grupos) está entero en `main` y se usa tal cual. No se encontró ningún sistema que hubiera que rehacer.

## 2. Cómo funciona

- **Generación** (semilla): generador y `lsReparto`, como antes.
- **Partida**: cada segundo junta el contexto (sectores pisados, tiempo, combate, bajas, vida, salidas, enemigos). De ahí sale una **tensión** (0-100) y un **momento**: Explora, Monotonia, Respiro, Combate o Salida. Tras cada espera filtra los acontecimientos, da pesos a los que valen y sortea, con «nada» siempre en el bombo.
- **Estado**, en tres sitios que no se mezclan:
  - Configuración: `DatosGame.Acontecimientos`, `Config.Director`, `Mapas.<Id>.Director`.
  - De la expedición: `Expedicion.Mapas.<Id>.Director`. Al volver por un portal sigue donde estaba; se borra con la expedición.
  - De este momento: `scene.lsDirectorE`. **Nada va al `Perfil`.**
- **Dados**: salen de la semilla (`lsDatos.azar`). La misma semilla jugada igual da lo mismo; jugada de otra forma, no.

Siete piezas en `Sis_Director` (detrás de `Sis_Enemigos`): Núcleo, Ritmo, Seleccion, Efectos, Vista, Amigos, Paso.

### Actividad lejana
Un grupo lejano no existe mientras está lejos: es un sitio, unos sonidos y quizá una señal en el mapa. Al acercarte a menos de `Cerca` (1000 px) se crean los enemigos, siempre fuera de cámara; si justo está a la vista, se anula. Desde ahí son enemigos normales, los guarda `lsMapa` y no se duplican al volver. La patrulla que cambia de ruta ya existe y va andando.

### Extracción
Con una salida cerca y abierta, o enlazando, el momento es Salida y no empieza nada. Lo que tenga `Cancela: Salida` se corta. Si ya pagaste o encendiste una salida, nada `Forzoso`. Ningún grupo nace a menos de 560 px de una salida. Con menos de 75 s de tiempo de mapa, tampoco empieza nada. Al morir, extraer o cambiar de mapa, luces, puertas y sonidos vuelven a su sitio.

## 3. Añadir un acontecimiento (solo datos)

`DatosGame.Acontecimientos.<Id>`; la forma completa está en la cabecera del núcleo y la comprueba `val/datos.py`.

| Campo | Qué es |
|---|---|
| `Categoria` | Enemigos, Ambiente, Descubrimiento, Especial |
| `Peso`, `Veces`, `Espera`, `Dura`, `Tension` | cuánto toca, cuántas veces por expedición, segundos hasta repetir, cuánto dura, tensión que añade |
| `Cuando` | `Desde`, `Hasta`, `TensionMin/Max`, `ExploradoMin/Max`, `VidaMax`, `Salida` |
| `Donde` | `Perfiles`, `Papeles`, `Sector` (Nuevo, Otro o vacío), `Min` y `Max` px, `Sitio`, `Oyentes` |
| `Efectos` | Luz, Sonido, Visual, Ruido, Puerta, Ronda, Grupo, Caja, Mapa; con `Al` Empieza, Cerca o Fin |
| `Cerca` | a qué distancia pasa lo de `Al: Cerca` |
| `Premio`, `Solo`, `Forzoso` | da botín (cada vez pesa menos), no con amigos, viene a por ti |
| `Fin`, `Cancela` | Llegas, Limpio, Abierta; Combate, Salida, Lejos |

Texto (opcional): `Textos.Director.<Id>`; `{rumbo}` es la dirección. Sin texto no se avisa (así es la emboscada, que solo se oye).

Hay 20: Cambio_Ronda, Ruido_Lejano, Refuerzo, Guardia_Instalacion · Fallo_Electrico, Luces_Fallan, Alarma_Lejana, Generador_Averiado, Escape_Vapor, Puerta_Trabada, Senal_Extrana · Almacen_Oculto, Restos_Expedicion, Refugio, Terminal_Encendido, Rastro_Valioso · Disparos_Lejos, Instalacion_Activa, Emboscada, Ultima_Carga.

El vapor no hace daño: las zonas peligrosas siguen fuera (ADR-129).

## 4. Límites y medidas

| Límite | Valor | Por qué |
|---|---|---|
| Primeros segundos sin nada | 35 | que te orientes |
| Entre uno y otro | 40 a 75 s | sale uno cada 70-110 s |
| A la vez | 2, de categorías distintas | que se entienda qué pasa |
| Por mapa | 9 a 12 (`Mapas.<Id>.Director.Tope`) | |
| Enemigos nuevos | 10 por mapa, y nunca más de 4 sobre los que había al entrar | que limpiar sirva de algo |
| Repetir | nunca el mismo dos veces seguidas; peso × 0,35 cada vez; misma categoría seguida × 0,35 | variedad |
| Botín | peso × 0,6 por cada premio | que no sea una fuente de cajas |

Medido con `val/director.js` (simulación, 12 planos, 4 formas de jugar, el jugador falso no se cansa): 0,4 a 0,8 acontecimientos por minuto, 0,2 a 2,8 enemigos nuevos de media por expedición (4 como mucho). Cada evaluación tarda unos 0,2 ms y hay una por segundo; el peor caso (buscar sitio, 10-35 ms en simulación) pasa una vez al montar o al decidir. **FPS en un equipo real, sin medir.**

En los mapas abiertos pasa menos: no hay lámparas ni puertas, así que casi todo lo de ambiente no encaja. Se arregla con acontecimientos de exterior cuando haya mapas definitivos.

**Con un amigo** (ADR-184) dirige quien mueve los enemigos, contando con los dos: nada nace delante de ninguno, y lo que pisa uno ya está visto. El otro ve y oye lo mismo: enemigos, cajas, luces, sonidos, señales y avisos, cada uno con su dirección. Si quien dirige se va, sigue el otro tras un respiro de 35 s. Un efecto nuevo que se vea o se oiga lleva `Ve: 1` en `EFECTOS`; el que cambie el mundo, no. Las puertas trabadas son solo para uno.

## 5. Ver qué piensa

En GDevelop, variables globales, `ConfigGame.Debug`:
- `Director` = 1: panel verde con momento, tensión, explorado, lo que está vivo, lo que puede salir y con qué peso, por qué no lo demás, últimas decisiones y enemigos por sector (`*` pisado). También lo escribe en la consola.
- `Acontecimiento` = `<Id>`: lo provoca en cuanto haya un sitio válido. Cambiar el Id provoca otro.
- En la consola del juego: `lsDirectorExpedicion.informe(escena)`.

Fuera del motor: `node Herramientas/val/director.js Lost_Signal_Extraction.json [semillas] [mapa]`, con `VER=1` para leer cada partida.

## 6. Mapas: qué hacer con cada uno

**Los mapas definitivos irán en la categoría `Sectores` del selector (ADR-183); los de ahora están todos en `Pruebas`.** Propuesta para decidir más adelante. **No se ha borrado ni migrado nada.** Todos dependen además de su escena, su entrada en `Mapas`, su botón en `Config.Expediciones.Salidas`, `Cartografia.<Id>`, `Textos` e `Idiomas`, y del enlace `Escena_Mapa`.

| Mapa | Propuesta | Por qué | De qué depende o quién depende de él |
|---|---|---|---|
| Nivel0 | **Rehacer** | primer mapa y corazón del tono; plano a mano, sin sectores | `Mis_Limpieza`, `Mis_Archivista`, `Mis_Capataz`; portal con Nivel1 |
| Nivel1 | **Rehacer** | igual | `Mis_Nivel1`, `Mis_Expedicion`; jefe Capataz; portales con Nivel0 y Centro |
| Centro | **Rehacer** | único con edificios por plantas: esa idea vale, el plano no | se entra por Nivel1; 21 portales, casi todos escaleras |
| Bunker (3 planos) | **Conservar** | ya va por sectores y varios planos; es el modelo a seguir | tema propio; lo generan `Herramientas/niveles/` |
| Base | **Conservar** | híbrido por sectores | tema propio |
| Paramo | **Conservar** | único exterior por sectores, con colinas | tema propio, clima |
| Bosque | **Sustituir** | por un exterior con sectores como el Páramo | tema propio, clima |
| Campo | **Retirar** en una futura migración | el Páramo ya cubre lo mismo | tema propio |
| Alcantarillas | **Sustituir** | el agua y el ambiente valen; el plano es una plantilla | tiles animados de agua |
| Comercio | **Sustituir** | la idea vale; mejor por sectores | tema propio |

Conservar depende de que los juegues y te gusten. Antes de retirar uno: misiones, portales, `Perfil.Mapas` de partidas guardadas, `Cartografia` y las semillas de `val/`.

### Qué necesita un mapa definitivo para el Director
1. `Mapas.<Id>.Director` {Perfil Cerrado, Abierto o Hibrido; Tope; Sin}. Sin esto, el mapa funciona sin Director.
2. Sectores con `Id` fijo y papel (`Docs/39`). Sin sectores también vale: usa trozos `S0`, `S1`… con papel Exploracion.
3. Sitios donde pasen cosas: rincones con hueco para una caja, lámparas, puertas sin llave, algún terminal y puntos de interés, y más de 1000 px entre sectores para que haya algo lejos.
4. Pasar `val/director.js`, además de los de siempre.

Nada mira el nombre de la escena, cuántos sectores hay ni qué forma tienen. Varios planos por mapa funcionan (Búnker).

## 7. Progreso

| Fase pedida | Estado |
|---|---|
| 1 Auditoría y diseño · 2 Núcleo · 3 Ritmo y selección | hecho, simulado y visto en el motor sin ventana |
| 4 Ambiente y descubrimientos · 5 Enemigos · 6 Actividad entre sectores | hecho; falta jugarlo a mano |
| 7 Extracción, guardado y transiciones | hecho y simulado; falta jugarlo a mano |
| 8 Depuración, validación y documentación · 9 Inventario de mapas | hecho |
