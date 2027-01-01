# Pruebas en GDevelop

## Recorrido corto (P0.2 y P0.3): empieza por aquí

Unos 40 minutos. Es la única tabla que hay que hacer entera; las demás son el detalle de cada fase, para cuando algo falle. Abre `Lost_Signal_Extraction.json` en la rama `main`. Si GDevelop ofrece el autoguardado, di que no. Previsualiza desde `Menu_Principal` con el depurador abierto.

En «Resultado» escribe **bien**, o qué pasó. Un error rojo en la consola se copia tal cual. Empieza en una partida vacía: no uses la tuya.

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Abrir el juego, dejar pasar el logo y crear una partida. | Menú sin parpadeos; entras en el Santuario. | |
| 2 | Andar, correr, rodar y sigilo (C) por todo el Santuario. | No te atascas en puestos, setos ni máquinas. | |
| 3 | Tab: mover, equipar, partir y ordenar objetos. | Nada se solapa, se duplica ni desaparece. | |
| 4 | Hablar con dos vendedores; comprar y vender. | Créditos correctos; lo comprado no se puede vender. | |
| 5 | Elegir expedición y viajar al Nivel 0. | Transición de tele y mapa a la vista, con luz y sin saltos. | |
| 6 | Andar cinco minutos en la misma dirección. | El mapa sigue sin corte; las cajas abiertas siguen abiertas. | |
| 7 | Abrir y cerrar puertas; entrar en un interior. | El techo desaparece al entrar; no se ve a través de los muros. | |
| 8 | Registrar tres cajas, coger algo del suelo y moverte a media búsqueda. | Se corta y conserva lo avanzado; el botín entra bien. | |
| 9 | Disparar con la pistola a un muro y a un Skorn; recargar. | Retroceso, impacto, marca de acierto y sonido. La bala sale del cañón. | |
| 10 | Dejar que un Skorn te golpee y luego rodar para esquivar otro. | Arco hacia quien te da; rodando no recibes daño. | |
| 11 | Pelear con un robot armado. | Se cubre y dispara; no atraviesa muros ni se queda clavado. | |
| 12 | Esconderte tras perderlo de vista. | Te busca y luego vuelve a su sitio. | |
| 13 | Curarte (E), tratar un estado (Q) y lanzar una granada (G). | Gasta uno; la explosión no atraviesa muros. Si estás cerca, te hiere. | |
| 14 | Pausar, entrar en Opciones, cambiar volumen y filtro de tele, volver. | Todo se para y se reanuda; el cambio se nota al momento. | |
| 15 | Extraer por la salida libre; sal del círculo un momento y vuelve. | El anillo baja despacio y se retoma. «Botín asegurado» y una sola pantalla de resultados con lo que llevabas; vuelve al Santuario con ello. | |
| 16 | Otra expedición: usar la salida ruidosa y aguantar. | Llegan enemigos desde fuera de la pantalla; al final se abre. | |
| 17 | Otra: encender el interruptor del Montacargas y extraer. | La salida queda abierta y con luz. | |
| 18 | Otra: morir con botín. | Pantalla en rojo con lo perdido; el almacén sigue intacto. | |
| 19 | Construir un módulo y desarmar un objeto. | Se cobra una vez y el efecto se nota. | |
| 20 | Guardar en Pausa, cerrar el juego y volver a entrar con «Continuar». | Todo está como lo dejaste. | |
| 21 | Cruzar el portal del Nivel 0 al Nivel 1. | Cuenta corta; el portal se apaga detrás de ti y no deja volver. | |
| 22 | Guardado roto: con una partida que ya hayas cargado una vez, vuelve al menú, abre la consola de la previsualización (Ctrl+Mayús+I) y escribe `localStorage.setItem("GDJS_Partida1", "roto")` (el número es el de la partida de prueba). Pulsa «Continuar». Si no te apetece, sáltalo. | Aviso «El guardado estaba dañado…» y la partida como en la última carga. | |
| 23 | Perfilador del depurador, un minuto en el Santuario. | Apunta FPS y los tres costes mayores. | |
| 24 | Lo mismo en el Nivel 0, andando sin pelear. | Igual. | |
| 25 | Lo mismo con cinco o más enemigos persiguiéndote; repetir sin filtro de tele. | Igual, y si cambia al quitar el filtro. | |

**Después**, anota tres cosas que se sientan mal al moverte, disparar o extraer: mandan sobre el orden de P1.

# Detalle por fases

## Fase 302: editor de contenido
| # | Prueba | Esperado |
|---|---|---|
| 1 | Con GDevelop cerrado, doble clic en `Herramientas/editor.html` y abrir el proyecto | Salen las tablas, sin errores abajo |
| 2 | Objetos > Cinta > Duplicar, ponerle nombre y Guardar | «Guardado» |
| 3 | Botín > Contenedor_Basico > Añadir ese objeto con Peso 500, Guardar, y abrir cajas en una expedición | Sale casi siempre, con su nombre |
| 4 | «Volver al original» en la misma sesión | El proyecto queda como estaba |

## Fase 301 (selector, Director con un amigo y pulido; unos 10 minutos)

Los dos necesitáis esta versión del juego: con otra, no os podréis juntar.

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Santuario, vendedor de expediciones. | Dos pestañas: «Sectores» y «Pruebas». Abre en Pruebas, con los diez mapas. | |
| 2 | Pulsa «Sectores». | Vacía, con «Todavía no hay mapas aquí». Sin fallos al volver a Pruebas. | |
| 3 | Elige Centro y sal. | Sales directo a la ciudad. Las tiendas venden lo mismo que antes. | |
| 4 | Con un amigo, en el Nivel 1, `Debug.Acontecimiento` = `Fallo_Electrico` en el juego de quien creó la partida. | A los dos se os apagan las mismas lámparas y sale el aviso, cada uno con su dirección. | |
| 5 | Igual con `Restos_Expedicion`. Ve a por él con el **otro** jugador y ábrelo. | El petate está en el mismo sitio para los dos; al abrirlo uno, se acaba para los dos y el botín no se repite. | |
| 6 | Igual con `Disparos_Lejos` en el Búnker, separados. | Veis los mismos robots. No aparecen delante de ninguno de los dos. | |
| 7 | Con algo en marcha, quien creó la partida cruza un portal. | El otro sigue jugando con lo mismo y, al rato, siguen pasando cosas. | |
| 8 | En un móvil en inglés, juego recién instalado. | Arranca en inglés, con los botones táctiles en inglés. En un aparato en español, en español. | |
| 9 | Abre el mapa (M) en cualquier nivel. | Igual que siempre: se ha ordenado por dentro. | |

## Fase 300 (Director de Expedición, `Docs/42`; unos 15 minutos)

Preparar: en GDevelop, variables globales > `ConfigGame` > `Debug` > `Director` = 1. **Al terminar, vuelve a dejarlo en 0** y `Acontecimiento` vacío. Para ver uno concreto, escribe su nombre en `Debug` > `Acontecimiento` antes de lanzar el juego: sale a los pocos segundos de entrar en un mapa.

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Entra en el Nivel 0 y juega normal 8 o 10 minutos. | Panel verde arriba a la izquierda. Los primeros 35 s, nada. Luego algo cada minuto o minuto y medio, no siempre lo mismo. | |
| 2 | `Acontecimiento` = `Fallo_Electrico`, en el Nivel 1. | «Se ha ido la luz en esta zona». Se apagan las lámparas cercanas y vuelven en 35 s. | |
| 3 | `Escape_Vapor`, en el Nivel 1. Búscalo por el sonido. | Vapor saliendo de un rincón. No hace daño. | |
| 4 | `Restos_Expedicion`. Abre el mapa (M) y ve a la señal. | Aviso con la dirección, aro «Rastro» en el mapa y un petate que se abre. Al abrirlo se acaba. | |
| 5 | `Disparos_Lejos`, en el Búnker. Acércate. | Disparos a lo lejos; al llegar, dos bandos de robots peleando. **Nunca aparecen delante de ti.** | |
| 6 | `Emboscada`. | Sin aviso, solo ruidos. Los Skorn están cerca de una caja, no encima de ti. | |
| 7 | `Puerta_Trabada`, en el Nivel 1. | Una puerta no se abre durante 25 s y luego sí. Nunca te deja encerrado. | |
| 8 | Con algo en marcha, extrae. Otra vez, muere. Otra, cruza un portal y vuelve. | Nada se queda sonando ni apagado. Al volver no hay enemigos ni cajas repetidos. | |
| 9 | Enlaza una salida. | No empieza nada nuevo mientras sales. | |
| 10 | Juega en el Bosque o el Páramo. | Pasa menos que en interiores, sin repetir siempre el mismo ruido. | |

## Fase 299 (plantillas, comparar y salidas con un amigo)

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Con un arma con mira puesta, Equipar rápido > Guardar lo que llevo. Quita la mira, pulsa Equipar. | La mira vuelve al arma. Debajo del arma hay una pestaña por ranura para elegir otro accesorio. | |
| 2 | Pulsa Nombre, escribe y dale a Intro. Cierra el juego y vuelve. | La pestaña lleva tu nombre. Escribiendo, el robot no se mueve ni se cierra el panel. En el móvil sale el teclado. | |
| 3 | Clic derecho en un arma > Comparar; pulsa otra arma. Igual con dos chalecos. | Tabla con los dos números, una barra de cada uno y en verde el que gana. Los que se pueden comparar se iluminan. Nada se mueve de sitio. | |
| 4 | En el móvil, deja el dedo sobre un objeto medio segundo. | Salen sus opciones y siguen ahí al levantar el dedo; tocas la que quieras. | |
| 5 | Dos aparatos: uno llama una salida que tarda. | Los dos ven la misma cuenta. Con el Túnel, el mismo «Abre en». Si uno enciende el generador, abre para los dos. | |
| 6 | Dos aparatos: uno enlaza la salida, el otro mira el cartel. | «Tu amigo: N s». | |

## Fase 298: plantillas, ventanas del HUD y código (unos 10 minutos)

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | «Equipar rápido» > Granada: pon 2 de una y 1 de otra. En Curar, tres objetos distintos. Pulsa Equipar. | Lleva lo que tengas de cada uno; dice lo que falta y cuánto cuesta. | |
| 2 | Cambia algo, espera a «Guardada», cierra el juego sin cerrar el panel y vuelve a entrar. Abre otra partida. | La plantilla sigue igual; la otra partida tiene las suyas. | |
| 3 | «Guardar lo que llevo» sobre una plantilla con cosas, y «Vaciar». | Piden una segunda pulsación. | |
| 4 | En un mapa con misiones, pulsa J varias veces; sal y entra. En móvil, el botón MIS. | La ventana se pliega y se despliega, y se queda como la dejaste. No tapa el tiempo. | |
| 5 | Con un amigo: «Copiar» el código y «Pegar» en el otro. Separaos, que uno caiga y que uno cierre el juego. | El código entra solo. Su fila dice los pasos, el mapa, «Caído» o «Sin señal». Cada uno conserva sus plantillas. | |

## Fases 293 a 297: embestida, equipo rápido, tiempo, final y colinas (unos 20 minutos)

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Embiste (V) con pistola, rifle y arma cuerpo a cuerpo. | El arma empuja hacia delante; la casilla se vacía y se rellena. | |
| 2 | Agáchate (C) y levántate apuntando a los lados. | El arma baja y sube con el cuerpo. | |
| 3 | Pelea con un robot de élite: recarga o cúrate cerca de él. | Embiste entonces, con aviso, y no a cada momento. Si choca con un muro, queda aturdido. | |
| 4 | Vacía tu equipo y pulsa Partir. | Aviso con lo que falta; el botón pasa a «Salir así» y la segunda pulsación sale. | |
| 5 | «Equipar rápido»: monta dos plantillas distintas, equípalas por turnos, guarda la partida y vuelve; en ordenador y en móvil. | Se pone solo lo de la plantilla que tengas y dice lo que falta; lo que te quita está en el almacén. Las plantillas siguen ahí al volver. | |
| 5b | En una plantilla pon algo que no tengas y se venda; pulsa «Comprar». | Pide confirmar con el total y cobra justo eso. | |
| 6 | Entra a un mapa, abre el inventario y luego la pausa. | El contador sigue con el inventario y se para con la pausa. | |
| 7 | Pon `Mapas.Nivel0.Tiempo` = 70 y espera. | Grietas en el último minuto; a cero mueres y pierdes el botín. Déjalo después en 900. | |
| 8 | Muere peleando. | Un momento después el espacio se rompe y luego sale lo perdido. | |
| 9 | Páramo: sube a las tres colinas y atrae enemigos. | Solo se sube por las rampas; ellos también llegan arriba. | |
| 10 | Con un amigo: salid juntos, uno con carga más lenta. | Túnel hasta estar los dos; el tiempo empieza igual para ambos. | |

## Fases 285 a 289: mapas por sectores (unos 30 minutos)

Rama `claude/project-thread-yps30g` (PR #115). Los tres mapas están en el selector de expedición, pestaña Pruebas. Para repetir un plano: en GDevelop, variables globales > `ConfigGame` > `Debug` > `Semilla`, pon el número y previsualiza; al acabar, déjala en 0.

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Búnker con `Semilla` = 2, luego 5 y luego 1. | Tres planos distintos del mismo mapa. Repetir el 2 da otra vez el primero. | |
| 2 | Búnker: anda cinco minutos sin mirar el mapa. | Pasillos que se tuercen y pocas líneas de vista; te pierdes un poco, pero sales. | |
| 3 | En cualquiera de los tres, abre el mapa (M) mientras exploras. | Lo dibujado coincide con las paredes y los sectores salen con su nombre. | |
| 4 | Busca el sector de alto riesgo (Arsenal, Colina o Mando). | Más enemigos y mejores cajas que en el resto. | |
| 5 | Ve de la entrada a una salida libre evitando ese sector. | Se puede siempre. | |
| 6 | Encuentra el secreto (Cripta, Cueva o Almacenillo). | Una sola puerta, sin luz, con una caja buena. | |
| 7 | Páramo: cruza un claro con un robot tirador cerca. | Se ve lejos; hay rocas, casas o ruinas donde taparse. No hay bordes. | |
| 8 | Base militar: haz una expedición por el patio y otra por dentro. | Las dos sirven y se sienten distintas. | |
| 9 | Que te persiga una Unidad pesada por pasillos y puertas. | No se queda clavada. | |
| 10 | Perfilador, un minuto en cada mapa y en el Nivel 1. | Apunta FPS y cuánto tarda en cargar. | |
| 11 | Con un amigo: partid juntos al Búnker tres veces. | Siempre en el mismo plano, con las mismas salidas. | |

**Para aprobar cada mapa:** ¿volverías a jugarlo?, ¿el riesgo compensa?, ¿qué sector sobra?

## Fase 284: avisos, HUD e inventario

Probado con el motor real y sin ventana (`Herramientas/val/motor.js`): las ocho escenas, con ratón y con táctil, sin errores. Falta verlo a mano.

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Acércate a cada vendedor, a la mesa y a una puerta. | Sale el aviso con su tecla y el juego no se corta. | |
| 2 | En una expedición, mira la esquina del arma. | Nombre y balas en claro, encima del panel. | |
| 3 | Abre el inventario y luego el mapa (M). | Con el inventario no asoma la barra de vida por debajo; con el mapa sigue a la vista. | |

## Fases 273 a 283: actualización integral

Nada de esto se ha probado en GDevelop, en un móvil ni con dos aparatos. Motivo: las simulaciones no llevan el motor (dibujo, luz, sonido, física, red de verdad). Haz primero la tabla A.

**A. Un jugador, en el ordenador**

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Carga una partida que ya tuvieras, con mochila puesta. | Todo está: lo que llevabas, dentro de la mochila; encima, 12 bolsillos vacíos. | |
| 2 | Pégate con la luz a esquinas, puntas de pared, puertas y pasillos de un tile; gira despacio. | La luz no pasa al otro lado, no parpadea y no deja un hilo en las esquinas. | |
| 3 | Anda diez minutos en línea recta en el Nivel 0. | Las sombras siguen pegadas a las paredes. | |
| 4 | Pierde poca vida y toca E; luego mucha y toca E. | Gasta primero algo pequeño y después algo grande. Con la vida llena no gasta. | |
| 5 | Con una fuga, toca Q. Repite sin tener ningún estado. | La trata aunque tu preferido sea otro. Sin estados no gasta nada. | |
| 6 | Mantén G, elige otra granada y suelta. Toca G. | Elegir no lanza; el toque lanza la elegida y la recuerda. | |
| 7 | Tira una granada a tus pies y otra cerca de un grupo de robots. | Te hiere. Los robots se apartan, y a quien no llega le hiere aunque sean del mismo grupo. | |
| 8 | Pelea con un élite que lance granadas en una sala cerrada. | Se aparta de la suya y no se mete en un rincón. | |
| 9 | V hacia un enemigo, hacia una pared y hacia una esquina. | Golpe corto, un solo daño, para en la pared. Recorre la mitad que rodar. | |
| 10 | Llena la mochila, suéltala, aléjate y recógela. Repite con otra puesta. | Vuelve con lo mismo y en su sitio. No entra en los bolsillos; una pequeña entra en una mayor. | |
| 11 | Construye el Llavero, coge una llave y abre su puerta. | La llave va sola al llavero y la puerta la gasta. | |
| 12 | Tab en una expedición; pestaña de expedición. Habla con el Encargado. | Nivel, tiempo, bajas y encargos. El Encargado, una pestaña por nivel. | |
| 13 | Cruza un portal y date la vuelta. | Cuenta corta, el portal se apaga con su efecto y no deja volver. | |
| 14 | Pelea con un robot de escopeta y con uno de francotirador; persigue al segundo. | El primero llega de tapadera en tapadera; el segundo se aleja disparando y no se queda en un rincón. | |
| 15 | Dispara un arma casi rota hasta romperla. | Chasquido propio una vez, aviso, y al volver a apretar suena a «no se puede». | |

**B. Móvil** (GDevelop, botón de vista previa en red; abre la dirección en el móvil, en horizontal)

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Entra en el Santuario y en un nivel. | La imagen llena la pantalla; vida, botones y mapa pegados a sus lados, nada cortado por la cámara del móvil. | |
| 2 | Abre el almacén. | Casillas claramente más grandes; Subir y Bajar a la derecha; la X, arriba a la derecha. | |
| 3 | Arrastra de la mochila al almacén, a un hueco de equipo y a la mochila puesta. | Lo que llevas se ve por encima del dedo y cae donde se ve. | |
| 4 | Toca un objeto, tócalo dos veces, mantenlo. | Lo elige; lo mueve rápido; abre sus opciones. | |
| 5 | Mantén Curar en plena carrera, elige y sigue corriendo. | El otro dedo no se suelta; elegir no gasta. | |
| 6 | Gira el móvil o cambia el tamaño de la ventana con el inventario abierto. | Se recoloca sin perder lo que llevas en la mano. | |
| 7 | Apaga el táctil en Opciones. | Vuelve la ventana de siempre. | |

**C. Dos aparatos** (los dos con esta misma versión; Opciones > General > Jugar con un amigo; uno crea y da el código)

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Uno se deja tumbar; el otro se acerca y mantiene F. Suelta a la mitad y repite. | Sale «Levantar», el anillo avanza en las dos pantallas, se corta al soltar y al acabar se levanta una vez. | |
| 2 | Uno recibe golpes mientras el otro mira. | Su barra baja y se ve el golpe en la otra pantalla. | |
| 3 | Uno lanza una granada junto al otro. | Le hiere una vez. | |
| 4 | Quita el wifi a uno (no al anfitrión) 20 segundos. | Sigues jugando solo mientras vuelve a llamar. «Conexión recuperada»: tu amigo te ve donde estás, con tu vida y tu equipo, y un solo robot tuyo. | |
| 5 | Cierra el juego del invitado, ábrelo y carga la partida. Repite cuando el anfitrión ya haya extraído. | El Santuario pregunta si vuelves: sales donde estabas. En el segundo caso dice que esa expedición ya acabó y no se queda a medias. | |
| 6 | Portal con uno lejos; luego juntos; luego uno se sale a media cuenta. | Pide que os juntéis; cuenta en las dos pantallas; se corta; al acabar viajáis los dos y queda cerrado para ambos. | |

## Fases 268 a 272: élite por módulos, mapas limpios, táctil y luz de amigos

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Varias expediciones largas en el Nivel 1. | Entran uno, dos o tres élites; si se cruzan, pelean entre ellos. | |
| 2 | Espera a un élite tras una esquina y dispárale al salir. | Suele rodar. Si repites tiros, se queda sin energía y tarda en volver a rodar. | |
| 3 | Deja que te vea de lejos y no dispares. | A veces se agacha y se levanta mirándote. Al primer tiro rueda; si insistes, ataca. | |
| 4 | Pelea con él en una sala abierta. | Busca una pared o una caja en vez de quedarse en medio. | |
| 5 | Mata un robot de cada tipo y registra el cuerpo. | Suelta su arma y sus piezas muy gastadas; venderlas da poco. | |
| 6 | Mira cómo rueda cada robot. | Todos con la misma animación y estela. | |
| 7 | Cinco expediciones en cada mapa. | Ninguna caja sobre un enemigo, una entrada, una salida, un terminal u otra caja. | |
| 8 | Móvil: abre el inventario con un dedo en Rodar y ciérralo. | Cerrar no hace rodar ni disparar. Los botones no se tocan. | |
| 9 | Móvil: si moviste botones antes, Opciones, Controles, restablecer. | Salen los sitios nuevos. | |
| 10 | Con un amigo, en una zona oscura. | Ves la luz y el cono que sale de su cabeza y giran con él; se apagan si muere. | |
| 11 | Entra varias veces en la ciudad. | La carga es más corta que antes. | |

## Fases 263 a 267: élite, enemigos, armas, pisos y suelo

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Nivel 1: juega cuatro o cinco minutos, en varias expediciones. | En algunas sale «Otro robot ha entrado en la zona» y al rato te encuentra un élite. | |
| 2 | Pelea con él y dale respiro cuando esté herido. | Se tapa, se cura y vuelve; aguanta parecido a ti. | |
| 3 | Mátalo y registra el cuerpo. | Arma, piezas, balas y las curas que no usó. | |
| 4 | Hiere a un Skorn o a un guardia y aléjate 20 segundos. | Ha recuperado parte de la vida, no toda. | |
| 5 | Desde el Nivel 1, portal a la ciudad. Entra en un edificio con escalera y sube con F. | Fundido corto, apareces en la planta de arriba y el techo desaparece. | |
| 6 | Que un robot te vea coger la escalera. | Sube detrás de ti a los pocos segundos. | |
| 7 | Mira el mapa (M) en las dos plantas. | La escalera se nombra con su planta; lo explorado cuenta bien. | |
| 8 | Perfilador un minuto en la ciudad. | Apunta FPS: es el mapa más grande. | |
| 9 | Con un amigo: tira un arma con balas y accesorios. | La ve donde cayó, la coge con todo y desaparece de tu pantalla. | |
| 10 | Con un amigo: tira algo, cruza un portal y vuelve. | Si él lo cogió, ya no está; si no, sigue ahí. | |

## Fases 259 a 261: morir, esperar y recuperar con un amigo (dos aparatos)

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Los dos en el Nivel 0. Uno vuelve al Santuario e intenta salir otra vez. | No le deja y le dice que su amigo sigue dentro. Cuando el amigo acaba, sale «Ya puedes salir otra vez». | |
| 2 | Uno muere del todo (dejar pasar el tiempo en el suelo). | Su pantalla sigue al amigo, con sus enemigos, luces y techos; abajo dice cómo terminar. No aparece en la pantalla del otro. | |
| 3 | El que mira pulsa F. | Sale la pantalla de resultados de siempre y vuelve al Santuario sin lo que llevaba. | |
| 4 | El otro extrae. | Al primero le llega al almacén lo que trajo de casa, nunca el botín. Pone «Recuperado» y ningún vendedor lo compra. | |
| 5 | Desarmar una de esas cosas. | El material tampoco se puede vender. | |
| 6 | Repetirlo, pero el segundo también muere. | No vuelve nada. | |
| 7 | Mientras uno mira, cerrar su juego y volver a entrar. | Lo perdido sigue perdido. | |
| 8 | Disparar cerca del amigo. | En su pantalla se ven salir las balas y chocar, y los enemigos pierden la vida una sola vez. | |

## Fase 258: el Viajante

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | En el Santuario, ir al mercado: figura morada con sombrero ancho entre el armero y el mecánico. Hablar y comerciar. | Seis artículos de varias clases, con precio algo más bajo que en las demás tiendas. | |
| 2 | Comprar uno. | Desaparece de su lista y el objeto sale como comprado: no se puede vender hasta extraerlo. | |
| 3 | Salir al menú y volver a entrar; después, morir en una expedición. | Tiene lo mismo que antes. | |
| 4 | Extraer. | Trae otros seis. | |

## Fase 257: sigilo y curarse

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | sigilo (C) quieto y andando | el robot se encoge y baja la luz de la pantalla; al salir, vuelve a estar de pie | |
| 2 | usar un kit y luego cinta o sellador, quieto y andando | pantalla verde con cruz, o ámbar con chispas, justo lo que dura; si te dan o disparas, se corta | |

## Fase 256: pasos entre mapas repartidos

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | entrar varias veces en el Nivel 0, el Nivel 1 y el Centro y buscar el paso (o `ConfigGame.Debug.Semilla`) | cada expedición está en otro sitio, lejos de donde empiezas y de las salidas, bien pegado a su pared | |
| 2 | pasar al otro mapa y volver | apareces junto al paso, y sigue donde estaba | |

## Fase 255: robot élite

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Nivel 1: buscar la patrulla de un solo robot gris con bufanda roja (sale pocas veces; para verlo ya, sube `Mapas.Nivel1.Patrullas.Grupos`) | se distingue de ti a la primera; anda, rueda y dispara con el arma bien puesta en la mano | |
| 2 | acercarse y alejarse | cambia de arma, no más de una vez cada tres segundos | |
| 3 | dejarlo malherido y no seguirlo | se esconde, se cura (destello) y vuelve; hasta tres veces | |
| 4 | verlo cerca de otros robots o de Skorn | pelean entre ellos; si te ve a ti, viene antes a por ti | |
| 5 | registrar su cuerpo | a veces deja el arma o piezas que llevaba | |

## Fase 253: robots que se curan

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Dejar a un robot de asalto con poca vida y no perseguirlo. | Se tapa, suelta destellos verdes y a los 3 s recupera parte de la vida. Solo una vez. | |
| 2 | Lo mismo, pero dispararle mientras se cura. | Se corta y vuelve a pelear. | |

## Fase 252: robot francotirador y Unidad pesada

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Nivel 1: encontrar un robot verde y acercarte a él. | Se aparta de espaldas o de lado y sigue disparando; no se queda quieto. | |
| 2 | Esconderte de él. | No viene a buscarte: se coloca y espera mirando donde estabas. | |
| 3 | Dejar que te dispare una Unidad pesada. | Un círculo en el suelo antes del misil; explota allí. Si sales del círculo, no te da. | |

## Fases 250-251: francotiradores

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Ante un robot francotirador (verde, Nivel 1), anda o corre siempre recto. | La línea fina te sigue; al engordar salta delante de ti y se queda quieta. La bala va justo por ella y casi siempre te da. | |
| 2 | Cambia de rumbo, párate o rueda justo cuando la línea engorda. | Falla. Si no da tiempo a reaccionar, dímelo: se sube `Tirador.Fija`. | |
| 3 | Escóndete mientras te apunta. | La línea desaparece y, al salir, el aviso empieza de nuevo. Si solo te cruzas con una columna un instante, sigue sin parpadear. | |
| 4 | Que te apunte desde fuera de la pantalla. | Se ve la línea entrar por el borde y se sabe de dónde viene. | |
| 5 | Lo mismo con un amigo que se ha unido a tu partida. | En su pantalla, la línea lo sigue a él y acierta igual. | |
| 6 | Ponte con un muro detrás y mira de dónde sale la línea. | Sale de la punta del arma, pasa por ti y acaba en el muro. El robot se para mientras está gruesa. | |

## Fases 246-249: equipar solo, mapa por expedición, vista de los enemigos y miras

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | En el Santuario, con el hueco del torso vacío, compra un chaleco. Compra otro. | El primero se pone solo; el segundo va a la mochila. No se pueden vender. | |
| 2 | En una caja o unos restos: clic derecho en una pieza, «Tomar», con su hueco vacío y con él ocupado. | Vacío: se pone. Ocupado: a la mochila, sin quitarte nada. | |
| 3 | Explora el Nivel 0, muere o extrae y vuelve a entrar. | El mapa empieza sin descubrir. | |
| 4 | Pon una marca en el Nivel 0, pasa al Nivel 1 por un portal, pon otra y vuelve. | Cada nivel conserva la suya, también en la expedición siguiente. | |
| 5 | Entra tres veces seguidas en el mismo nivel. | Muchas más salas cambian por dentro. Ninguna puerta queda tapada. | |
| 6 | Acércate de frente a una Unidad pesada con SKD9. | Te ve desde mucho más lejos que antes y dispara de lejos, avisando con su línea roja. ¿Se siente injusto? | |
| 7 | Acércate a un robot con subfusil y a otro con fusil. | El del subfusil tarda algo más en verte; una vez te ve, pelea igual. | |
| 8 | Monta la Mira de largo alcance en un Rifle y apunta. Luego la holográfica. | La larga: aro oscuro y cámara más lejos, algo menos que un francotirador. La holográfica: la cruz de siempre, más cerrada. | |
| 9 | Apunta con la SK9 y con la Cicatriz sin accesorios. | Mira corta, con menos oscuro y menos alcance. | |

## Fases 241-245: paredes, pasos, enfoque, cinemáticas, mapa, terminales y dar objetos

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Pégate a una pared con una caja, una salida o un amigo caído al otro lado. | No sale el aviso de F. Por la puerta, sí. | |
| 2 | Lanza una granada de fragmentación con un robot al otro lado del muro, y deja que te lancen una a ti. | Ni a él ni a ti os hace daño. El círculo de aviso se corta en la pared. | |
| 3 | Dale un golpe cuerpo a cuerpo a un enemigo. | Un golpe, un daño. Con un muro en medio, ninguno. | |
| 4 | Mira los cuatro pasos entre mapas. | Bien visibles, con la luz centrada en ellos. | |
| 5 | Entra en varias habitaciones y muévete por ellas. | Se enfoca sin encerrarte: el HUD no tapa los bordes y puedes mirar lejos al apuntar. | |
| 6 | En la cinemática de entrada: toca F, pulsa Esc, y luego mantén F. | Solo se salta manteniendo F, con su barra. No recibes daño. | |
| 7 | Abre el mapa, anda, haz clic en un sitio, clic en otro y clic encima. | Andas con él abierto y se transparenta. Hay una sola marca; encima se quita. Esc lo cierra sin abrir la pausa. | |
| 8 | Con la marca puesta, cierra el mapa. | Chincheta con los pasos que faltan; fuera de la pantalla, flecha en el borde. | |
| 9 | Arrastra el mapa hasta perderte de vista. | Tu flecha «Tú» queda en el borde, hacia donde estás. | |
| 10 | Usa un terminal. | Se abre el mapa con una salida nueva, tu marca en ella y los lugares del sector con su nombre. Otra vez F: solo abre el mapa. | |
| 11 | Busca en una caja. | Cada objeto descubierto destella con el color de su calidad. | |
| 12 | En el móvil: mapa abierto, joystick con un dedo y toque en el mapa con otro. | Andas y marcas a la vez. | |
| 13 | Con un amigo: abrid los dos el mapa y poned marcas. | Os veis con vuestro color, y la marca del otro. Si uno usa un terminal, el otro recibe la salida. | |
| 14 | Con un amigo cerca: clic derecho en un objeto, «Dar a tu amigo». Repite con su mochila llena, y en el Santuario. | Pasa a su mochila. Llena: sigue siendo tuyo; en el Santuario va a su almacén. | |
| 15 | Extraed los dos, cerrad y volved a entrar. | Cada uno conserva lo suyo en su almacén. | |

## Fases 238-240: Santuario como sala, cajas compartidas y comodidad

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Continúa una partida y recorre las tres zonas del Santuario. | Apareces en el recibidor; pasas por las dos puertas sin engancharte. | |
| 2 | Clic derecho en un accesorio, con un arma puesta que lo admita. | «Montar en el arma» lo coloca; si había otro, vuelve a la mochila. | |
| 3 | Con dos cosas estropeadas, abre la mesa del taller. | «Reparar todo (2)» cobra la suma una vez. | |
| 4 | Con un amigo: abre una caja y que él la abra después. | Ve lo mismo. Lo que coges desaparece de la suya y le sale un aviso. | |
| 5 | Matad un robot y mirad sus restos los dos. | Mismo contenido. | |
| 6 | Déjate caer lejos de tu amigo. | Ve tu marca en el borde; te levanta en 3 s aunque le den. | |
| 7 | Menú «Jugar con un amigo». | «Jugadores 2 de 4». | |

## Fases 236-237: fabricar comprando, Nivel 1 abierto y Santuario en el campo

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Continúa una partida vieja. | Apareces en la plaza, no dentro de un seto. | |
| 2 | Da una vuelta entera pegado a los bordes, máquinas, puestos y bancos. | No te atascas ni sales del claro; los árboles se aclaran al pasar por detrás. | |
| 3 | Acércate a cada vendedor y aléjate. | Saluda y te mira; de lejos, a ratos trabaja. Sin parpadeos. | |
| 4 | Usa el selector, el almacén, la mesa y las once máquinas. | Todos responden a F y ninguno tapa a otro. | |
| 5 | En la mesa, elige una receta sin tener material, con créditos. | «Comprar y fabricar», la lista de lo que compra y el precio; cobra una vez y te da el objeto, que no se puede vender todavía. | |
| 6 | Lo mismo sin créditos. | «Falta dinero» y no pasa nada. | |
| 7 | Partida nueva: abre el selector. | El Nivel 1 sale abierto y se puede ir directo. | |
| 8 | Mira el agua, las flores, los faroles y la luz. | El agua y las flores se mueven; nada parpadea ni se ve quemado. | |
| 9 | Escucha un minuto. | Brisa y pájaros, sin corte al repetirse. | |

## Fases 234-235: sistemas en piezas y levantar a un amigo

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Previsualiza el Santuario y un nivel con la consola del depurador abierta. | Ningún error en rojo. | |
| 2 | Abre inventario, almacén, tienda y taller; arrastra, equipa, tira y recoge algo. | Todo igual que antes. | |
| 3 | En un nivel: pelea, registra una caja y un cuerpo, abre una puerta, llama a una salida. | Todo igual que antes. | |
| 4 | Con un amigo en el mismo nivel, déjate caer a 0. | Caes, sale «Has caído», y un aro rojo encima se va gastando. El amigo lo ve también. | |
| 5 | El amigo se acerca, pulsa F y espera 4 s. | El aro se pone verde y te levantas con parte de la integridad. Un golpe, disparar o alejarse lo corta. | |
| 6 | Caed los dos, o que el amigo salga del nivel. | Muere quien esté en el suelo. | |
| 7 | Cae jugando solo. | Mueres como siempre. | |

## Fases 228-233: kit, robots, pasos, salidas y muebles

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Muere en una expedición sin arma en el almacén y habla con el Encargado. | Te ofrece solo lo que te falta (arma, balas, curas, chaleco, mochila). Pídelo otra vez: tienes que salir antes. | |
| 2 | Mira en el inventario lo que te ha dado e intenta venderlo. Extrae con ello y vuelve a probar. | «no $» en naranja y no se vende. Tras extraer, la marca desaparece y se vende. | |
| 3 | Pelea con un robot de asalto (Nivel 1) cerca de un muro. | Se asoma, dispara, se tapa. Al recargar se esconde o retrocede. | |
| 4 | En el Nivel 1, lejos de la entrada, busca al robot relámpago (amarillo) y al cazador (morado). | Se impulsan con una estela y un sonido. No cruzan muros. Se les puede ganar. | |
| 5 | Baja del Nivel 0 al Nivel 1 y vuelve; del Nivel 1 al Centro y vuelve. | Escalera que baja, escalera que sube, ventana y túnel. Texto y sonido de cada uno. Apareces delante, no dentro del muro. | |
| 6 | Entra dos o tres veces en cada nivel y mira el mapa. | La salida sin condición no está junto a la entrada ni pegada a las que piden algo. | |
| 7 | Busca los muebles nuevos: expendedora, archivador, escritorio, carrito, barril, buzón, tronco… | Cambian según el nivel, se abren y su dibujo cambia. Hay cocinas y vestuarios, ninguna enfermería y ninguna zona tóxica. | |

## Fases 224-227: muebles, recogida, kits e introducción

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Menú > Jugar > un hueco vacío. | Pantalla «Partida nueva» con cuatro kits, sus armas dibujadas y barras; nada se sale ni se pisa. | |
| 2 | Elige uno, pulsa Comenzar y deja correr la introducción. Repite en otro hueco con Enter, y en otro con Esc. | Pantalla negra, texto grande y niebla; Enter pasa de frase y Esc la salta. Entras en el Santuario con ese kit puesto. | |
| 3 | Entra en cada nivel y busca muebles. | Armarios y taquillas pegados a la pared, botiquines y cuadros colgados, papeleras y cajas en rincones. Se abren todos, también los de pared. Nada tirado por el suelo. | |
| 4 | Con un hueco de arma libre y la mochila llena, recoge un arma. Igual con un chaleco. | Va a su hueco y avisa «Equipado». | |
| 5 | Deja sitio repartido en la mochila y recoge algo grande. | Entra y avisa «Mochila reordenada». | |
| 6 | Con el inventario abierto: R, Q, E, X y 3 sobre objetos. | Ordena, toma o guarda todo, equipa o usa, suelta y enlaza a la ranura. Cerrado, 3, 4 y 5 usan su ranura. | |
| 7 | En un móvil: mantén un objeto y toca botones pequeños. | Las opciones son altas y se aciertan a la primera. | |

## Fases 220-223: opción prealfa, zonas peligrosas, manadas y luz

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Mira el menú principal y el de pausa. Luego enciende Opciones > General > «Multijugador (prealfa)». | Antes no hay nada de jugar con un amigo; después, sí. | |
| 2 | Entra en el Bosque o las Alcantarillas hasta dar con una zona verde. | Al entrar avisa «Peligro: aire tóxico», pierdes unos 2,5 de vida por segundo y la caja no se cierra. Al salir se pasa solo. | |
| 3 | Abre la caja reforzada de dentro. | Mejor botín que una caja normal. | |
| 4 | En el Nivel 1 o el Centro comercial busca una zona azul. | Descansa, avisa y descarga con rayos; entre descargas se puede entrar. Rodar la evita. | |
| 5 | Encuentra una manada (Bosque, Campo, Alcantarillas). | Varios Skorn pequeños y rápidos que caen de un tiro; el último huye un momento. El juego no va a tirones. | |
| 6 | Entra varias veces en el Campo. | Casi siempre sol, con sombras de nubes que pasan despacio; a veces atardecer o niebla. | |
| 7 | Entra varias veces en el Nivel 0. | Unas veces normal, otras muy iluminado, con averías o casi a oscuras. Para verlo directo: `ConfigGame.Debug.Clima` = `Encendido`, `Averia` o `Apagon` (vacío al acabar). | |

## Fases 216-219: robots, agua, enemigos con un amigo y comportamientos

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Registra un robot caído. | Casco, chapa, brazos y piernas de robot; ninguna tele. | |
| 2 | Anda y corre por agua. | Suena a chapoteo con gotas, no a siseo. | |
| 3 | Aléjate de un Bruto unos cinco pasos. | Marca una franja en el suelo y embiste; de lado se esquiva; contra un muro se queda aturdido. | |
| 4 | Hiere a un Skorn que esté solo, sin matarlo. | Huye unos 3 segundos y vuelve, con otro si lo había cerca. | |
| 5 | Mata a un enemigo en silencio a la vista de otro. | El otro va a mirar el cuerpo. | |
| 6 | **Dos aparatos** (los pasos 7 a 9 de las fases 211-215, primero). En el Santuario, los dos juntos. | Cada robot lleva encima su figura de color; la tuya es la misma en las dos pantallas. | |
| 7 | Uno elige mapa y sale. El otro rechaza; luego, otra vez, acepta. | Con el no, nadie sale y se avisa. Con el sí, salís los dos al mismo mapa. | |
| 8 | Juntos, buscad enemigos. | Los dos veis los mismos, en el mismo sitio. | |
| 9 | Disparad al mismo; que lo mate el invitado. | Cae una vez, en las dos pantallas, y deja cuerpo en las dos. | |
| 10 | Dejad que ataquen al invitado. | Le apuntan, le disparan y le quitan vida a él. | |
| 11 | Abrid y romped una puerta. | Queda igual en las dos. | |
| 12 | El que llegó primero extrae o cierra el juego. | El otro sigue con los mismos enemigos, sin saltos ni repetidos. | |
| 13 | Con el amigo delante, abre el menú de pausa. | El juego sigue debajo. | |

## Fases 211-215: fuga, agua que corre, pisadas y jugar con un amigo

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Con una fuga, abre una caja y el mapa. | Siguen abiertos mientras pierdes vida. Si te pega un enemigo, se cierran. | |
| 2 | Alcantarillas: mira los canales. Pulsa pausa. | El agua corre y con la pausa se para. No bajan los FPS. | |
| 3 | Bosque o Campo: mira la hierba. Nivel 0 y Nivel 1: los charcos. | Se mueve; gotean. | |
| 4 | Anda, corre y ve agachado por hormigón, moqueta, tierra, madera y agua. | Cada suelo suena distinto, sin chirriar ni saturar; agachado, más bajo. | |
| 5 | Granada, y rompe una puerta. | La explosión se oye fuerte y con cuerpo. | |
| 6 | Suelta un arma con accesorios, cruza un portal, vuelve y recógela. | Cae un solo objeto y vuelve con todo puesto. | |
| 7 | Dos aparatos con el juego exportado. Uno: pausa, Jugar con un amigo, Activar. Otro: menú principal, Unirse a un amigo, código. | Entra. En el Santuario os veis andar, apuntar y disparar. | |
| 8 | El anfitrión entra a un nivel y luego el amigo al mismo. | Mismo reparto del mapa y os veis. Las cajas van aparte. | |
| 9 | Cierra el juego de uno; prueba un código falso. | El otro recibe el aviso y sigue jugando; el código falso lo dice y no se cuelga. | |

## Fases 207-210: interfaz, sin pausa, agua, luz y plantillas

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Con un arma en la mano, abre inventario, mapa, cofre y tienda; pulsa botones y ciérralos sin soltar el ratón. | No dispara nunca. Al soltar y volver a pulsar, sí. | |
| 2 | Abre el inventario con un enemigo cerca. | El juego sigue, tu robot no anda y te pueden dar. | |
| 3 | Arrastra un objeto y, sin soltarlo, deja que te maten o pulsa pausa. | El inventario se cierra y el objeto no se pierde. | |
| 4 | Alcantarillas: anda por el agua y por la orilla, tú y un enemigo. | En el agua suena y salpica; fuera, polvo y paso normal. | |
| 5 | Alcantarillas o Centro comercial: mira las lámparas. | Unas pocas se apagan un momento, despacio. | |
| 6 | Bosque: cruza árboles y dispara a través; mira la sombra de una roca de noche. | Se pasa por debajo y la copa se aclara; la roca sí para, y su sombra no es una caja. | |
| 7 | Campo. | Es de día y los caminos llevan a las casas. | |
| 8 | Centro comercial: tiendas, sube una escalera, busca en las estanterías. | Objetos en los estantes; a la tarima solo se entra por la escalera; los enemigos también suben. | |

## Fases 202-206: carga con tiempo, aspecto y niveles nuevos

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Arrastra munición a un arma y espera. Repite y, a media barra, cierra el inventario. | Tarda como una recarga, con barra y sonido. Al cerrar no se pierde ni se carga nada. | |
| 2 | Mira los huecos vacíos del robot y pasa el ratón por encima. | Silueta clara; el nombre sale al pasar. | |
| 3 | Menú principal, pausa, opciones, mapa (M), HUD y resultados, con y sin filtro de tele. | Mismos grises y ámbar que el inventario; todo se lee. | |
| 4 | HUD de uso rápido con cinta, granada y un hueco vacío. | Dibujo de cada objeto; apagado si no quedan. | |
| 5 | Expediciones > Pruebas: Bosque, Campo y Alcantarillas, cinco minutos en cada uno. | Se anda bien, los enemigos no se atascan en árboles ni rocas, se entra en las casas y se puede extraer. | |
| 6 | En el Bosque, el perfilador durante un minuto corriendo. | Apunta los FPS. | |

## Fases 198-201: guardado, munición e inventario

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Carga tu partida de siempre (con copia hecha) y mira almacén, equipo, créditos, módulos y encargos. | Todo igual que antes. Ningún aviso. | |
| 2 | Cambia cosas en el Santuario, cierra el inventario, cierra el juego y continúa. | Está como lo dejaste. | |
| 3 | Arrastra munición a un arma: en las manos, en la mochila y en el almacén. | Tarda como una recarga, suena y lo que sobra vuelve a su sitio. | |
| 4 | Lo mismo con un arma llena y con otro calibre. | Llena: lo dice y no gasta. Otro calibre: vuelve a su sitio. | |
| 5 | En una expedición, carga así el arma que llevas y dispara. | El contador del HUD coincide y no resta balas de más. | |
| 6 | Mira el inventario, una tienda, una caja, el taller y el selector, con y sin filtro de tele, en español e inglés. | Todo se lee y nada se pisa. | |

## Fases 191-197: táctil, selector, granadas, clima y mapas grandes

Lo primero, en ordenador: 1, 5, 7 y 9. En móvil: 2, 3 y 4.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Menú principal > Opciones > Controles > «Colocar botones táctiles». Arrastra FUEGO y cambia su tamaño y su opacidad. Vuelve y entra otra vez. | Se queda como lo dejaste. |
| 2 | En el móvil, lo mismo desde la pausa en una expedición, y sigue jugando. | Los botones están donde los pusiste y responden justo ahí. |
| 3 | Joystick: moverlo al otro lado de la pantalla. | Anda al tocar en ese lado. |
| 4 | «Restablecer». | Vuelve el reparto de fábrica. |
| 5 | Santuario > expediciones: cambia de pestaña, pasa de página con la rueda y elige un nivel. | Lo abierto sale primero; la ficha es la del nivel elegido. |
| 6 | Lanza una granada normal y una de pulso. | Cada una con su dibujo, girando y con la luz parpadeando. |
| 7 | `ConfigGame.Debug.Clima` = `Lluvia`, `Tormenta`, `Niebla` y `Ceniza`, una expedición con cada uno. Entra en un interior. Al acabar, déjalo vacío. | Se ve encima del mundo y debajo del HUD; dentro desaparece y la lluvia suena apagada. No tapa el combate. |
| 8 | Opciones > Vídeo > «Lluvia y niebla», apagada. | Deja de verse; el sonido sigue. |
| 9 | Nivel 0: corre dos minutos en línea recta mirando el borde de la pantalla. | Ninguna lámpara ni sombra aparece de golpe. |
| 10 | Pelear con el Capataz entero. | Igual que antes: avisa, embiste, se aturde contra el muro y cambia de fase. |

## Fase 190: duración de los resultados

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Expedición corta: juega un minuto, deja el menú de pausa abierto otro minuto y extrae. | La pantalla de resultados marca cerca de un minuto, no dos. |

## Fase 189: vender un arma equipada

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Vende al Armero un arma sacada de una expedición, con un accesorio y balas. | Cobras lo que marcaba y el accesorio y las balas aparecen en tu mochila. |
| 2 | Lo mismo con la mochila llena. | Aparecen en el almacén. |

## Fase 188: pausa y barras de vida

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Con un enemigo persiguiéndote, ponte tras un muro hasta verlo en amarillo y pulsa Esc. Espera diez segundos. | No se mueve nadie, tampoco el de la silueta. |
| 2 | Reanudar. | Todos siguen desde donde estaban, sin saltos. |
| 3 | Lo mismo con un robot recargando y una bala en el aire. | Se paran y siguen. |
| 4 | Acercarte a un Skorn, un Vástago y un Explorador. | Barra pequeña sobre la cabeza cuando sospechan o los hieres; ninguna si están tranquilos y sanos. |
| 5 | Ponerte con un muro en medio. | La barra desaparece y queda solo la silueta. |
| 6 | Pelear con el Capataz. | Solo la barra grande de arriba. |

Tamaño y altura: `Config.BarraEnemigo` {Ancho, Alto, Sube}.

## Fase 187: región de prueba de la ciudad (P5.3)

Está en gris a propósito. Se llega por un portal del Nivel 1, una sala a la derecha y dos hacia abajo del portal que sube al Nivel 0. Hasta que esto pase no se construye el resto de la ciudad.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Cruzar el portal diez veces, ida y vuelta. | Nunca pierdes el control, el arma ni la vida, y apareces en suelo libre sin enemigos encima. |
| 2 | Abrir una caja, romper o abrir una puerta, matar a alguien y dejar algo en el suelo; irte y volver. | Todo sigue igual, también el evento y lo explorado en el mapa (M). |
| 3 | Dejar que te persigan por la avenida, entrar en un edificio y salir por otra puerta. | Te siguen, no se atascan y pasan el borde del mapa contigo. |
| 4 | Disparar en una punta de la avenida. | No viene toda la región. |
| 5 | Entrar en la enfermería (puertas metálicas a la avenida). | Techo, luz, cámara y botín funcionan. Dentro hay Skorn. |
| 6 | Abrir la sala de seguridad con una Tarjeta (la sueltan los robots). | Se abre y se gasta. Sin ella no hay otra entrada. |
| 7 | Pelear en la avenida con el evento de los bandos y mirar los FPS. | Cerca de 60. Entrar en la región no tarda más que entrar en el Nivel 1. |
| 8 | Salir por el Metro. | Enlace y resultados normales. |
| 9 | Mirar la tele del Santuario. | Pestaña nueva «Ciudad»; el Centro sale como conocido, pero solo se llega por el portal. |

## Fase 186: un solo jefe por mapa

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Aceptar «Cazar al Capataz» y entrar en el Nivel 0. | Sale el de la misión, con su marca, y ningún otro jefe. |
| 2 | Entrar varias veces en el Nivel 1 sin esa misión. | A veces hay un jefe y a veces ninguno; nunca dos. |
| 3 | Matar a un jefe que venga de un evento o de la misión y acabar la expedición. | La pantalla de resultados lo cuenta (antes solo contaba los de la lista del mapa). |

## Fase 185: el Capataz

Para que salga: `ConfigGame.Debug.Evento` = `Jefe_Capataz` (vaciarlo después). Con su vida de hoy (`Jefes.SkornCapataz.Vida` = 3) cae en pocos tiros; para ver las tres fases, ponla en 12 mientras pruebas.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Acercarte hasta que te vea. | Arriba en el centro sale su nombre y su vida, con dos marcas. Lejos o si te pierde, se quita. |
| 2 | Quedarte a media distancia. | Pinta en el suelo un carril que se llena; al ponerse de otro color ya no te sigue, y embiste por ahí. |
| 3 | Apartarte de lado, o rodar. | No te da. |
| 4 | Ponerte delante de un muro y apartarte en el último momento. | Choca, se queda aturdido con un aro verde, su barra se pone verde y le entra más daño. |
| 5 | Aturdirlo mientras avisa. | El ataque se corta. |
| 6 | Bajarlo del 60 %. | Se para un momento sin atacar, con sonido. Desde ahí, si te pegas a él, pinta un círculo y golpea alrededor; andando te da tiempo a salir. Sus choques contra un muro también golpean alrededor. |
| 7 | Bajarlo del 30 %. | Llama a dos Skorn una sola vez (aros amarillos). Si falla la embestida hace otra seguida, corregida hacia ti. |
| 8 | Irte por un portal y volver. | No vuelve a llamar a nadie. |
| 9 | Oírlo. | Embestida, golpe, choque y cambio de fase suenan distintos y se oyen por encima de los disparos. |

## Fase 184: un papel para cada enemigo

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Apuntar a un Acechador que viene a por ti y seguirlo con el cursor. | A unos 130 px deja de acercarse y da vueltas a tu alrededor; a los 3,5 s se lanza. |
| 2 | Apartar el cursor o darle la espalda. | Se lanza al momento, por donde no miras. |
| 3 | Dispararle mientras da vueltas. | Se lanza a por ti. |
| 4 | Pelear contra un Guardia, un Asalto y un Escopeta, uno a uno. | El Guardia se queda en su sitio y se cubre; el Asalto te busca el lado y tira granadas; el Escopeta viene de frente. ¿Los distingues sin mirar el color? |
| 5 | Pelear contra una Unidad pesada. | Avanza despacio y dispara sin esconderse hasta que le queda poca vida. |

## Fase 183: búsqueda en grupo

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Dejar que te persigan tres o más y esconderte detrás de un muro. | Uno va al último sitio donde te vieron; los demás se abren antes de llegar y cada uno mira un rincón distinto. |
| 2 | Lo mismo con uno solo. | Como siempre: va al sitio y mira alrededor. |
| 3 | Quedarte escondido cerca de donde te perdieron tres o más. | Cubren más zona que uno solo, así que pueden encontrarte. ¿Da tiempo a irse o es demasiado? |

## Fase 182: saber por qué te han visto

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Correr cerca de un enemigo que no te ve y mirarlo. | Ondas amarillas encima y un sonido corto de duda; va a mirar. |
| 2 | Ponerte delante de otro. | Ojo amarillo un instante y ojo rojo con su voz de alerta. El rojo se va en algo más de un segundo. |
| 3 | Esconderte después. | Ojo amarillo con un aro que se vacía: lo que le queda por buscarte. |
| 4 | Dejar que te vea un Acechador, un Explorador o uno de una patrulla. | Antena roja que se llena en 1,5 s; entonces acuden los demás, con antena amarilla. |
| 5 | Repetirlo y matarlo o aturdirlo antes de que se llene. | No acude nadie por su aviso (sí por el ruido de tus tiros, si es alto). |
| 6 | Dejar que te apunte un robot. | Línea roja y zumbido antes del primer tiro; la línea vuelve antes de cada ráfaga. ¿Da tiempo a apartarse? |
| 7 | Opciones, «Marcas de combate» apagadas. | Los iconos no salen; la línea de los robots, sí. |

## Fase 181: terminales y señales

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Buscar un terminal: poste con pantalla y luz azul. Hay 4 en el Nivel 0 y 5 en el Nivel 1. | Se ve de lejos y no tapa el paso. |
| 2 | F encima de él. | Aviso, sonido, y los enemigos cercanos van a mirar. |
| 3 | Mira el mapa, que se abre solo (fase 243). | Los muros de ese sector en gris, sin relleno. El porcentaje no sube. Una salida nueva y los lugares del sector, con su nombre. |
| 6 | Extraer o morir y volver a ese nivel. | Nada de eso sigue (fase 247). |
| 7 | Con el localizador de salidas puesto, mirar el mapa tras un pulso. | La salida más cercana sale 30 s. |

## Fases 178 a 180: sonido

Con auriculares o altavoces normales. Los sonidos son provisionales: importa si se reconocen y si molestan, no si son bonitos.

| # | Qué hacer | Qué debes oír |
|---|---|---|
| 1 | Vaciar un cargador de rifle y otro de subfusil contra un muro. | Los tiros y los impactos no suenan calcados, y siguen pareciendo la misma arma. |
| 2 | Andar, correr y sigilo. | Los pasos van al ritmo: más juntos y fuertes al correr, casi nada en sigilo. |
| 3 | Pararte detrás de una puerta con un Skorn, un robot y una Unidad pesada andando cerca. | Se distinguen antes de verlos: blando, metálico y golpe grave. |
| 4 | Dejar que te vean. | Cada uno avisa una vez con su voz, y no lo repite en 5 segundos. |
| 5 | Dejar que un Skorn prepare el golpe; matar a uno de cada. | Gruñido antes del golpe; al morir, cada uno lo suyo. |
| 6 | Pasar del Nivel 0 al Nivel 1. | El ambiente cambia: el Nivel 1 es más hondo, con goteo. |
| 7 | Empezar una pelea, acabarla y luego extraer. | Entra un latido grave, se apaga a los pocos segundos; al sostener el enlace hay otro más tenso. ¿Tapa los pasos? Si molesta, `Sonidos.TensionCombate.Volumen`. |
| 8 | Pelea con muchos enemigos. | Los avisos se oyen por encima de los pasos. Sin cortes ni chasquidos. |

## Fases 175 a 177: el mapa

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | En una expedición, andar por cuatro o cinco salas y pulsar M. | Sale el mapa con esas salas, sus paredes y puertas, y un punto blanco donde estás. Lo que no has pisado está en negro; los huecos azules son caminos por explorar. |
| 2 | Rueda, arrastrar, `+`, `-` y Centrar. | Acerca, mueve y vuelve a ti. ¿Se lee bien? |
| 3 | Dejar el mapa abierto con un enemigo cerca. | El juego no se para. Al recibir el golpe se cierra; al andar, no (fase 243). |
| 4 | Clic fuera del mapa, Esc, F y Tab. | Lo cierran, y ese clic no dispara ni Esc abre la pausa. |
| 5 | Botón Mapa del inventario y de la pausa. | Se cierra lo que había y sale el mapa. |
| 6 | Andar siempre hacia un lado hasta dar la vuelta al nivel. | El mapa sigue bien y no se repite. |
| 7 | Extraer y volver al mismo nivel; otra vez, muriendo. | El mapa empieza sin descubrir (fase 247). |
| 8 | Con controles táctiles: botón MAPA. | No tapa nada; se arrastra con el dedo y se cierra con la X. |
| 9 | Ver una salida, alejarte varias salas y volver con el mapa. | La salida sale con su nombre: verde abierta, ámbar hay que llamarla, rojo cerrada. ¿Llegas sin dar vueltas? |
| 10 | Clic o toque en el mapa en dos sitios; otra vez encima (fase 243). | Una sola marca, la última; pulsar encima la quita. |
| 11 | Terminar la expedición y volver al nivel. | Sigue tu marca. Todo lo demás hay que volver a encontrarlo (fase 247). |
| 12 | Con una misión que señale algo. | Su rombo sale también en el mapa. |
| 13 | Con mucho nivel explorado y el mapa abierto, mirar los FPS. | Sin tirones. |

## Fase 173: dificultad por nivel

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Pelear con un Skorn y un robot guardia en el Nivel 0 y luego en el Nivel 1, con la misma arma. | En el Nivel 1 hacen algo más de daño y aguantan como mucho un disparo más. ¿Demasiado, poco? |

## Fase 172: tope de rareza por nivel

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Abrir cajas y matar robots en el Nivel 0. | Nada pasa de azul. |
| 2 | Lo mismo en el Nivel 1. | Nada pasa de morado. |
| 3 | Abrir varias salas con llave. | Pagan más que una caja reforzada; alguna vez, un solo objeto un color por encima. |
| 4 | Matar una Unidad pesada y registrar su cuerpo. | Su arma sale inservible y hay materiales de sobra. |
| 5 | Mirar las tiendas sin el acceso al Nivel 1, y con él. | Lo morado (Silenciador, Placa de titanio, Pantalla de repuesto) aparece solo con el Nivel 1 abierto. |
| 6 | Jugar tres expediciones. | ¿Compensa la llave? ¿Se echa de menos algo que antes salía? |

## Fase 171: recarga, curación y vida baja

| # | Qué hacer | Qué debes ver u oír |
|---|---|---|
| 1 | Recargar pistola, rifle, escopeta y un arma de energía sin mirar la barra. | Un sonido al empezar y otro distinto al terminar; cada familia suena a lo suyo. |
| 2 | Empezar a recargar y rodar o cambiar de arma. | No suena el final. |
| 3 | Curarse hasta el final; otra vez, y cortarlo disparando. | Al terminar, un aro verde se abre alrededor; cortado, nada. |
| 4 | Bajar del 30 % de integridad. | El borde late en rojo, más fuerte cuanto menos queda, sin tapar el HUD. Se va al curarte. |

## Fase 170: rodada y golpe enemigo

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Rodar en el Santuario y seguir andando; rodar y soltar todo. | Enlaza con el paso sin clavarse; si sueltas, frena enseguida. |
| 2 | Pulsar rodar justo antes de poder volver a rodar. | Rueda en cuanto puede. |
| 3 | Dejar que un Skorn te ataque. | Gruñido corto y un cuadro rojo delante que se llena; al ponerse claro ya no gira y golpea ahí. |
| 4 | Rodar de lado cuando se pone claro; luego, solo andar de lado. | Rodando fallas el golpe; andando te da. |
| 5 | Lo mismo con el Bruto, el Acechador y el Vástago. | El Bruto avisa más tiempo; el Acechador, menos. ¿Se notan justos? |
| 6 | Tres Skorn a la vez, en una sala oscura. | Los avisos se distinguen y no tapan al jugador. |

## Fase 169: clics y opciones del inventario

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Clic izquierdo en un arma (Tab en el Santuario). | Borde blanco; laten en verde sus balas y los accesorios que le entran, en la mochila, el almacén y la tienda. La pestaña del almacén que tiene algo suyo sale con letra verde. |
| 2 | Clic en unas balas o en un accesorio; clic en vacío. | Se encienden las armas que lo usan; en vacío se apaga todo. Cambiar de pestaña no lo apaga. |
| 3 | Clic derecho en un arma, unas balas, una reparación, un plano y algo de la tienda. | Cada uno con sus opciones. Mantener el izquierdo no abre nada. |
| 4 | Doble clic, y clic con la tecla de correr. | Mueve rápido, también en cajas y en la tienda. |
| 5 | Arrastrar un accesorio encima de un arma guardada en la mochila; repetir con otro del mismo hueco. | Se le pone; el segundo cambia el sitio con el primero. No desaparece ninguno. |
| 6 | Equipar con los dos huecos de arma ocupados; Dividir pila; Quitar accesorios. | Se cambia por el arma 1; dos pilas que suman lo mismo; los accesorios vuelven a la mochila. |
| 7 | Arrastrar cualquier pieza. | Se marcan en verde los huecos donde vale. |
| 8 | En una expedición, clic derecho en un objeto de una caja abierta. | Salen las opciones y el arma no apunta ni dispara. |

## Fase 168: familias de armas y casquillos

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Disparar Pistola, Rifle, Escopeta y Pulso P1, sin mirar el HUD. | Destello medio, corto, grande y chispas azules. La escopeta recula mucho y tarda en volver. ¿Las distingues? |
| 2 | Fijarte en los casquillos. | Saltan hacia arriba y atrás, giran y caen; rojos en las escopetas. El revólver, el lanzamisiles y las de energía no sueltan. |
| 3 | Vaciar una Víbora mientras te dispara un robot. | Los casquillos no tapan nada y siguen saliendo las chispas y la sangre. |
| 4 | Lo mismo mirando los FPS. | Sin bajada. |

## Fase 167: reacción al impacto

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Disparar a un Skorn con la pistola y luego con la escopeta, de cerca. | Con la pistola aguanta en el sitio; la escopeta lo echa atrás algo más de una casilla y vuelve a por ti. |
| 2 | Lo mismo con un Skorn bruto y una Unidad pesada. | El bruto retrocede la mitad; la pesada, un tercio. |
| 3 | Disparar con la escopeta a un enemigo pegado a un muro, a una caja y a una puerta cerrada. | Se queda contra ello; no entra ni tiembla. |
| 4 | Lanzar una granada entre dos enemigos. | Salen hacia fuera, más cuanto más cerca. |
| 5 | Vaciar un cargador del Zumbador o la Víbora en un enemigo. | El juego ya no va a tirones ni a cámara lenta. |
| 6 | Escopeta automática sobre el mismo enemigo. | Lo frena, pero no lo deja clavado: ¿te parece demasiado fuerte? |

## Fase 166: inventario por partes y extracción como enlace

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Santuario: Tab, mover y ordenar objetos, clic derecho en uno y usar sus opciones, comparar una pieza. | Todo igual que antes. |
| 2 | Comprar y vender, cambiar de pestaña, abrir módulos, misiones y mesa de trabajo. | Todo igual que antes. |
| 3 | En una expedición, saquear una caja con «Tomar todo» y soltar una reparación sobre la barra del robot. | Igual que antes; al cerrar, se cura. |
| 4 | Ir a la salida libre y quedarte dentro. | Luz verde, anillo que se llena y pitido que sube y se acelera. |
| 5 | Salir del círculo a la mitad y volver antes de dos segundos. | El cartel dice «Vuelve» y sigue casi donde estaba. |
| 6 | Dejar que te golpeen mientras enlazas. | Anillo en rojo y chasquido; se para un momento y sigue. |
| 7 | Terminar. | Destello, «Botín asegurado» menos de 2 s y los resultados. |
| 8 | Ver una salida cerrada (Montacargas sin corriente) y llamar a la Compuerta. | Luz roja la cerrada; ámbar mientras llega; verde al abrir. |
| 9 | Salida ruidosa: llamarla y aguantar. | Aviso «Refuerzos por el…» y rugido antes de verlos. ¿Te da tiempo a girarte? |
| 10 | Comparar la libre con la de pago. | En la libre vienen enemigos a mirar; en la de pago, no. |


## Fase 165: controles táctiles

Hazlo en un móvil de verdad; con el ratón no hay dedos. Opciones → Controles → Controles táctiles.

| # | Qué hacer | Qué debes ver |
|---|---|---|
| 1 | Entrar en un mapa con el táctil encendido. | INV abajo a la izquierda, vida y casillas abajo en el centro, FUEGO rodeado de sus botones. Nada se pisa. |
| 2 | Mover el joystick; pasar del aro exterior; volver. | Anda; pasado el aro corre y la palanca se pone azul; al volver anda. |
| 3 | Con dos enemigos a la vista, tocar el más lejano. | Aro amarillo y el arma lo apunta. Tocar el otro cambia; tocar el mismo lo suelta. |
| 4 | Mantener FUEGO mientras te mueves y tocas a otro enemigo. | Sigues disparando y el objetivo cambia. |
| 5 | Esconderte de un enemigo fijado más de 2 s. | El aro se va y se apunta al más cercano. |
| 6 | Tocar las tres casillas; ITEM. | El marco pasa a la tocada; ITEM usa esa. |
| 7 | Abrir INV y cerrarlo con la X (abajo a la derecha), en el mapa y en el Santuario. | Se cierra; la X no tapa botones. |
| 8 | Apagar el táctil. | El HUD vuelve a su sitio de siempre. |

## Fases 26 a 30

`Debug.Mapa` = 1 y `Debug.Cajas` = 1 en `ConfigGame` escriben más en la consola.

| # | Qué hacer | Qué debes ver | Qué revisar |
|---|---|---|---|
| 1 | Santuario: Tab. Mira el panel de equipo. | Cabeza arriba; Brazos izquierda, Torso centro, Mochila derecha (junto al torso); Piernas abajo; 3 casillas "Compl." en la fila de abajo; barra de integridad debajo. Sin hueco "Armadura". Nada se solapa. | Consola: sin `hueco sin sitio en la interfaz`. |
| 2 | Compra con el Mecánico: Brazos reforzados, Filtro sellante, Núcleo ligero. Arrástralos a sus huecos y a huecos equivocados. | Entran solo en su hueco (pieza de Brazos solo en Brazos; complemento solo en Compl.). Los equivocados vuelven a su sitio. La ficha (ratón encima) muestra modificadores y "Equipado: …". | `Perfil.Equipo.Brazos/Acc1..3`. |
| 3 | Equipa Disipador (+10) y Brazos reforzados (+15); Tab fuera, entra en un mapa. | Integridad máxima 125 (base 100). Con Núcleo ligero, velocidad +5 %. | `Expedicion.Robot`, `Player.Vida.Maxima`. |
| 4 | Equipa un chaleco: debe ir al Torso (cambia por el chasis). | Protección por chaleco; durabilidad baja al recibir golpes; en el Santuario se repara. | `Expedicion.Equipo.Torso.Estado.Durabilidad`. |
| 5 | Mochila: equipa una mediana, llénala, intenta quitarla o cambiar por pequeña. | Aviso "Vacía la mochila"; no se pierde nada. Sin mochila: 4x3. | — |
| 6 | Guardar/cargar: con equipo y 3 ranuras asignadas, sal del juego y vuelve a abrir (Continuar). | Equipo, mochila, alijo y ranuras iguales. Con una partida anterior (chaleco en el viejo hueco Armadura): el chaleco aparece en el Torso o en el alijo. | `Perfil.Equipo`, `Perfil.Rapido`, `Perfil.Excedente` (vacío). |
| 7 | Uso rápido: en el inventario arrastra Cinta, Kit de reparación y Kit estructural a las 3 casillas de abajo a la izquierda. Clic derecho en una = vacía. | El objeto sigue en la mochila (no se duplica). Un arma o chatarra no entra. | `Perfil.Rapido`. |
| 8 | En un mapa: Q varias veces; E. | Marco amarillo pasa 1→2→3→1. E repara solo con la ranura elegida; con ranura vacía "Ranura N vacía"; sin existencias "Sin existencias"; con integridad llena "No hace nada ahora". Cortar (correr/disparar/golpe) no gasta. Al terminar baja la cantidad en el HUD y en la mochila. | `Expedicion.Rapido.Sel`, `Input.Rapido`, `Input.Curar`. |
| 9 | Persistencia: Gasolinera → mata 2 enemigos colocados y deja uno herido; entra en la zona de spawn, deja uno vivo y mata otro; cruza a la Mina y vuelve (repite 2 veces). | Los muertos no reaparecen y su cuerpo sigue; los vivos están donde los dejaste y con su vida (el de zona reaparece donde estaba); la zona no vuelve a sacar enemigos; cajas abiertas y suelo igual. | Consola `[Mapa] … visitado=1 {…}` y líneas `[Persist] <mapa> …` (seguir nuevo/restaurado, omitido (en Muertos), muerto registrado, zona: spawn/recreado/no se recrea, volcar: vivos=… muertos=…); `Expedicion.Mapas.Gasolinera.Muertos/Vivos` (ids `Zona<N>_<i>` para los de zona). |
| 10 | Nueva expedición (extrae o muere y vuelve a entrar). | Mapas y botín nuevos; enemigos otra vez. | `Expedicion.Mapas` solo con el mapa actual. |
| 11 | Mira la consola 5 min en la Gasolinera. | Pocos o ningún `No path was found`. | Si salen muchos: anota posición del enemigo y destino. |
| 12 | Táctil (Opciones → Controles táctiles). | Tocar una casilla la elige e "ITEM" la usa. | `Config.UsoRapido.Tactil`, `Config.Tactil.Botones.Reparar`. |


## Fases 141-145: armas, misiones, botín suelto y objetos (`Docs/32`)
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Pistola: clic, y clic mantenido. Rifle: mantener. | La pistola dispara al apretar, una vez por clic; el rifle, en ráfaga. |
| 2 | En el inventario, clic izquierdo en un arma cargada → Sacar balas. Luego en un libro. | Las balas van a la mochila y el arma queda a 0 sin recargarse sola. El libro solo ofrece Inspeccionar y Soltar. |
| 3 | Granada normal y de pulso junto a un Skorn; repetir enseguida. | Se queda quieto con chispas; la segunda no lo vuelve a aturdir hasta pasados 3 s. |
| 4 | Rodar a través de una bala o un golpe. | Sin daño y con la animación provisional. |
| 5 | Pedir el kit, intentar venderlo, tirarlo y pedir otro. Extraer y volver. | Nadie lo compra; no hay otro kit hasta extraer. |
| 6 | Aceptar «El archivista perdido» y entrar en el Nivel 0. | Flecha amarilla hasta el Archivista; al hablar (F), flecha hasta el diario en una mesa de las Oficinas, con robots cerca. El diario en el alijo permite entregar. |
| 7 | «Cazar al Capataz» (sale tras la anterior). Salir por el portal y volver. | Un solo Capataz, con su vida, y la flecha sigue. |
| 8 | Entrar en los dos niveles y mirar mesas y suelo. | Cosas sueltas que casan con la zona, **alcanzables con F desde el lado libre de la mesa**. Al volver por el portal, las mismas menos lo recogido. |
| 9 | Abrir el inventario, la tienda y la mesa con muchos objetos. | Cada objeto con su dibujo; se entiende a 36 px; la lista de recetas pasa de página. |
| 10 | Poner un Núcleo de cada tipo en una pistola. | Pulso: chispas y enemigo quieto; explosivo: estalla; automático: ráfaga; perforante: atraviesa. |
| 11 | Todo lo anterior en inglés. | Sin textos en español. |

## Fases 138-140: marcas, niveles y táctica (`Docs/31`)
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Dejar que te disparen y te peguen desde lados distintos. | Arco rojo alrededor de ti, hacia quien te ha dado; se apaga en algo más de un segundo. |
| 2 | Disparar a un enemigo y matarlo. | Cruz blanca y clic al dar; cruz roja con aro y otro sonido al matar. Sin parpadeos. |
| 3 | Una granada cerca (tuya y de un robot). | El arco señala a la explosión. |
| 4 | Partida nueva: tele del Santuario. | Pestaña «Estratos 1/2», Nivel 0 con «Partir» y un «???». |
| 5 | Comprar el permiso, cruzar el portal al Nivel 1 y morir allí. | Aviso «Nivel descubierto»; al volver, el Nivel 1 tiene «Partir». Cerrar y continuar: sigue. |
| 6 | Otra partida: con el permiso, aceptar «Reconocer el Nivel 1». | El encargo dice que da la ubicación y el Nivel 1 se abre sin haber ido. |
| 7 | Que te vea un Explorador. | Alarma casi al momento y huye. No se queda temblando contra una pared. |
| 8 | Que te vea un Skorn de lejos; luego tres a la vez. | Uno corre en zigzag; en grupo, alguno te entra por el lado. |
| 9 | Disparar a un robot con pistola, tiro a tiro y a ráfagas. | A veces salta a un lado. No atraviesa muros ni cajas. |
| 10 | Pelear con robots junto a cajas y recargar delante de ellos. | Se tapan enteros, asoman y disparan; mientras recargas, se acercan. |

## Fase 137: ratón y mira telescópica (`Docs/30` §5)
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Andar por el Santuario y por un mapa. | No se ve la flecha del ratón, solo el punto del juego (con arma, también la cruz, clara y no negra). |
| 2 | Abrir pausa, inventario, una caja, una tienda, un diálogo y el selector de mapas; cerrarlos. | Sale la flecha y se va el punto; al cerrar, al revés. |
| 3 | Pausa → Volver al menú; morir; extraer. | En el menú y en el resumen hay flecha. |
| 4 | Con el SKD9, mantener clic derecho y mover el ratón. | Mira redonda, lo de fuera casi negro, el HUD se sigue viendo, la cámara llega más lejos y el tiro va donde marca la cruz. Al soltar vuelve sola. |
| 5 | Lo mismo con el rifle. | Sin mira telescópica, solo la cruz. |
| 6 | Con la mira puesta: recargar, rodar, abrir el inventario. | La mira se quita. |
| 7 | Táctil: botón MIRA con el SKD9. | La mira sigue al punto al que apuntas. |

## Fases 133-136: visión, puntería, enemigos y salas (`Docs/30`, `29` §2)
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Andar alrededor de una columna y de un árbol (Nivel 0). | Detrás: se vuelve transparente y te ves. Delante: quedas por encima. Sin saltos ni parpadeo. La base choca. |
| 2 | Acercarse a una zona de botín (Oficinas, Enfermería). | Tiene techo; al llegar a la puerta desaparece y se ve lo de dentro. |
| 3 | Que un enemigo te ataque y ponerte tras un muro, una columna o un techo. | Se ve su silueta amarilla, también a oscuras. Al verlo o al dejar de atacarte, vuelve a su aspecto normal. |
| 4 | Disparar a una pared sin apuntar, luego con clic derecho mantenido, y luego andando. | Sin apuntar se abre; apuntando va casi recto; andando empeora. La retícula lo enseña. |
| 5 | Apuntar y a la vez correr, rodar, recargar y abrir el inventario. | No corres mientras apuntas; las demás cortan el apuntado. |
| 6 | Móvil o táctil: arrastrar FUEGO, tocarlo, y el botón MIRA. | Arrastrar apunta a mano y con precisión; tocar dispara como antes; MIRA se queda puesto. No se pisa con otros botones. |
| 7 | Andar y correr un rato. | ¿Se siente bien? Números en `Config.Jugador.Base`. |
| 8 | Alejarte de un Skorn hasta que vuelva a su sitio y seguirlo de cerca por la espalda. | Se gira y te ataca. |
| 9 | Huir de cada enemigo andando y corriendo. | Hay que alejarse bastante para que te deje. |
| 10 | Pelear con un robot Guardia o Asalto y quedarte unos segundos tras una cobertura. | Aviso, círculo en el suelo y granada donde estabas; da tiempo a salir. Nunca varias a la vez. |
| 11 | Empezar varias expediciones al Nivel 0 y mirar las salas; ir y volver por el portal. | Cambian de una expedición a otra; dentro de la misma siguen igual. Enemigos y balas respetan los muebles nuevos. |
| 12 | Mirar los FPS en el Nivel 1. | Como antes. |

## Fase 132: mapas sin fin y taller con almacén (`Docs/29`)
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Nivel 0: andar siempre hacia la derecha unos 40 s (y luego hacia abajo). | Nunca hay borde. Vuelves a pasar por el mismo sitio sin corte, parpadeo ni salto de cámara. |
| 2 | Dejar una caja abierta, una puerta rota o un cuerpo y dar la vuelta entera. | Siguen ahí, como los dejaste. |
| 3 | Dar la vuelta con un enemigo persiguiéndote. | Te sigue por todo el camino; no desaparece ni aparece delante. |
| 4 | Mirar las luces y sombras mientras se anda. | Iguales en todas partes; ningún muro sin sombra ni luz que falte. |
| 5 | Salir por el portal o la extracción tras dar varias vueltas. | Funcionan donde los veas. Al volver por el portal, el mapa está como lo dejaste. |
| 6 | Mirar los FPS en el Nivel 1 andando y luchando. | Igual o mejor que antes. Si baja, anotar dónde. |
| 7 | Santuario: entrar en «Taller y almacén» por las dos puertas. | Una sola sala grande con el terminal y la mesa nueva; F funciona en los dos. |
| 8 | Cambiar de idioma con el juego empezado. | Todos los textos cambian al momento. |

## Fase 131: cono, interiores, patrullas, robots nuevos y Santuario
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Cargar una partida antigua. | Empiezas en la entrada del Santuario nuevo, no dentro de un muro. |
| 2 | Entrar y salir de cada sala del Santuario. | Lo de fuera se apaga, la cámara se queda en el centro y el nombre sale grande arriba y se va rápido. Al salir vuelve todo. |
| 3 | Comprar algo, fabricar, curarte. | El aviso sale abajo en su franja; el prompt de la tecla no cambia. |
| 4 | Correr y rodar en el Santuario y en el Nivel 0 sin enemigos. | En el Santuario no gasta; en el nivel sí. |
| 5 | Nivel 0: apuntar alrededor en una zona oscura y bajo una lámpara. | A oscuras el cono se nota y los muros lo cortan; con luz casi no. Lo de fuera se ve, más oscuro. Sin parpadeos. |
| 6 | Abrir una puerta y cerrarla sin moverse. | Se cierra. En medio del hueco, no, y lo dice. |
| 7 | Seguir a un grupo de lejos. | Van juntos, esperan en cada punto y siguen. Los robots abren puertas. |
| 8 | Matar un grupo y esperar un minuto. | Sale otro lejos de ti, no delante. |
| 9 | Dejarse ver por el Explorador. | Suena la alarma, se aparta y acuden enemigos cercanos. |
| 10 | Unidad pesada (segura en el Nivel 1, rara en el 0). | Lenta; sus balas se esquivan y explotan. A veces, misiles. |
| 11 | Inventario, morir y cinemática dentro de una sala. | Mandan sobre la cámara de la sala. |

## Fases 129 y 130: niveles 2D, luz, puertas y cajas (`Docs/26` y `27`) — sin probar

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Previsualizar el Santuario y andar por todas las salas. | Cada sala con su luz; suelo y muros no parpadean ni se ven blanquecinos. Consola sin errores. |
| 2 | Tele → Nivel 0. Andar un minuto. | Pasillos amarillos en 2D con charcos de luz; la luz no atraviesa muros ni puertas cerradas. Si algo parpadea, vaciar `DatosGame.Temas.Amarillo.Ambiente` y decir si se arregla. |
| 3 | Mirar la barra de vida. | El número, centrado dentro de la barra. |
| 4 | F junto a una puerta, y otra vez F. | Se abre deslizando y se cierra. Cerrada no pasas, ni pasan tus balas. Quedarse en medio: no se cierra. |
| 5 | Puerta metálica: abrirla y alejarse. | Se cierra sola a los 6 s. |
| 6 | Que te persiga un Skorn normal y cerrar la puerta. | Se queda fuera, te busca un rato y vuelve. |
| 7 | Lo mismo con un robot y con un Skorn bruto. | El robot la abre; el bruto la golpea hasta romperla. |
| 8 | Abrir cajas. | Se ven cerradas y, al abrirlas, abiertas; las lupas y barras no salen oscurecidas. |
| 9 | Nivel 0 → Nivel 1 por el portal, y volver. | Las puertas siguen como las dejaste. |
| 10 | FPS en los dos niveles (depurador). | Cerca de 60. |
| 11 | Continuar una partida de antes. | Carga igual; si tenías el Permiso de la Mina, ahora es el del Nivel 1. |

## Fases 126 a 128: zonas de botín y HUD (`Docs/26`; el 3D y la Gasolinera ya no existen) — sin probar

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Tele del Santuario → Nivel 0. | Pasillos amarillos con muros en 3D que se inclinan al andar; el jugador nunca queda tapado. Consola sin errores. |
| 2 | Andar un minuto por el Nivel 0 mirando suelo y muros. | Nada parpadea ni se ve blanquecino. Si pasa, poner `DatosGame.Temas.Amarillo.Ambiente` vacío y decir si se arregla. |
| 3 | Mirar los FPS (depurador) en el Nivel 0 y el 1. | Cerca de 60. |
| 4 | Pegarse a los muros, disparar contra ellos y dejar que te persigan. | Chocan jugador, balas y enemigos justo donde está el muro. |
| 5 | Entrar en la Enfermería (suelo verde) y abrir sus cajas; igual en Oficinas (suelo azul). | Sale el nombre de la zona y el botín es de ese tipo. |
| 6 | Portal de luz roja → Nivel 1, y volver. | Cambia al nivel de hormigón; al volver, cajas y enemigos siguen como estaban. |
| 7 | Extraer por una luz verde en cada nivel. | Extrae y sale el resumen. |
| 8 | Gasolinera: pasar por debajo de los tejados o paredes que se aclaran. | Se aclaran de golpe, sin parpadeo. |
| 9 | HUD: recibir daño, correr, disparar hasta dejar pocas balas, cambiar de arma. | Todo legible; el número va dentro de la barra; las balas se ponen rojas al 25 %. |
| 10 | HUD en el Santuario y con el menú de pausa. | En el Santuario no sale el arma ni el ruido; en pausa se oculta todo. |

## Fases 121 a 125: sonido, tele, estamina y recarga (`Docs/25`) — sin probar
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Abrir el proyecto. | Ningún recurso en rojo (los archivos están ahora en `assets/`). |
| 2 | Arrancar y saltar el logo con una tecla. | Su sonido se corta. Estática que lo tapa todo y se desvanece; el menú aparece detrás y empieza la música. |
| 3 | Arrancar y dejar acabar el logo. | Igual, sin saltos. |
| 4 | Volver al menú desde el Santuario y desde un mapa. | La tele se apaga, estática y el menú, como al arrancar. |
| 5 | Opciones > Sonido: mover General, Música, Efectos y Ambiente. | Cada una cambia lo suyo al momento, también lo que ya suena. |
| 6 | Opciones: apagar «Efecto de tele» y volver al menú. | Un fundido normal, sin estática. |
| 7 | Menú y pausa: moverse, aceptar, atrás. Abrir y cerrar el inventario. Recoger un objeto. | Cada cosa con su sonido, sin repetirse ni solaparse. |
| 8 | Santuario > Gasolinera > Mina. | Cada escena con su ambiente; se funden al cambiar. |
| 9 | Correr hasta agotar la estamina y esperar. | El tramo gastado sigue en blanco un momento; ámbar, roja y parpadeo al agotarse, con su sonido; llena, se atenúa. |
| 10 | Recargar con cada arma, mirando a los dos lados; cortar una recarga rodando. | El arma baja y se inclina; barra sobre la cabeza que destella al terminar. Si se corta, desaparece. Nada abajo. |
| 11 | Dejar que un robot recargue. | Baja el arma. |
| 12 | Pausar con música, ambiente y pasos sonando. | Sin cortes raros; los pasos se paran. |
| 13 | Morir y salir de la pantalla de muerte. | Transición de tele. |

## Fase 120: parpadeo del menú y error de color — sin probar
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Menú principal: esperar 10 s sin tocar nada; luego mover la selección y entrar en cada submenú. | Panel y botones fijos, sin parpadeo. |
| 2 | Pulsar una tecla a mitad de la intro, durante la nieve. | El menú sale limpio al momento; la nieve no vuelve. |
| 3 | Pausa en el Santuario y en un mapa, 10 s. | Igual: sin parpadeo. |
| 4 | Ratón sobre un arma o pieza con otra equipada (la ficha de comparar). | Sale la tabla; ningún error de JavaScript. |

## Fases 116 a 119: jugador, almacén, comparar y menús (`Docs/24`) — sin probar
| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Previsualizar `Menu_Principal`. | Intro y luego el menú a la derecha. Ratón y flechas mueven la selección; el efecto de tele no descoloca los clics. |
| 2 | Jugar > partida vacía. | Entra al Santuario con una partida nueva. |
| 3 | Volver al menú (Esc). | Sale «Continuar» y la partida con créditos, expediciones y fecha. |
| 4 | Borrar una partida: No, Esc y luego Sí. | Solo se borra con Sí; las otras siguen. |
| 5 | Opciones: volumen, pantalla completa, idioma, efecto de tele. Cerrar y abrir el juego. | Se aplican al momento y se conservan. |
| 6 | Opciones > Controles: cambiar Interactuar por E. | E pasa a interactuar y F a usar objeto; el HUD muestra las letras nuevas. Restablecer lo devuelve. |
| 7 | Temblor a 0 y Números de daño en No; disparar. | Sin sacudida y sin números. |
| 8 | Esc en un mapa: Reanudar, Opciones, Esc, Abandonar. | Reanudar no dispara; Esc en Opciones vuelve a la pausa; Abandonar pregunta. |
| 9 | Entrar al Santuario y a los dos mapas; pasar por portales; morir. | Siempre hay un jugador con su arma, solo uno. |
| 10 | Almacén: armas en General y en Armas, con Armas llena. Ordenar. | General lo acepta todo; Ordenar reparte y no se pierde nada. |
| 11 | Ratón sobre un chaleco y un arma con otro equipado. | Ficha con los dos iconos; verde lo que mejora y rojo lo que empeora. |
| 12 | Mirar inventario, tienda y saqueo. | Casillas con líneas claras; nada se solapa ni se sale. |

## Fases 111 a 115: robots, muerte, entradas, cámara y cinemáticas (`Docs/23`)
Sin probar en el motor. Consola abierta.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Salir a Gasolinera desde el selector varias veces. Igual con la Mina. | Sales en puntos distintos. Barras de cine, el robot entra andando, sale el nombre del mapa y la cámara se abre. A los 2 s tienes el control y el HUD. |
| 2 | Repetir y pulsar F al empezar. | Se corta y puedes jugar al momento; F no abre nada más. |
| 3 | Pasar de Gasolinera a la Mina por el portal y volver. | Sales por la puerta que toca, sin cinemática. |
| 4 | Andar, correr, rodar y apuntar lejos. | La cámara sigue suave y se adelanta un poco hacia donde apuntas; los tiles no tiemblan. La puntería no se va. |
| 5 | Ir a los cuatro bordes de cada mapa y del Santuario. | No se ve nada fuera del mapa. |
| 6 | Abrir y cerrar el inventario; abrir una caja. | Zoom suave con Tab; sin zoom al saquear. Vuelve a su sitio. |
| 7 | Recibir un golpe y lanzar una granada. | La cámara tiembla y vuelve a su sitio. |
| 8 | Matar un robot y abrir el cuerpo. | Casillas de equipo como las tuyas, con un arma y accesorios; debajo, lo que llevaba. Lo roto sale DESTRUIDO y no se coge. Arrastrar, doble toque y Tomar todo funcionan. |
| 9 | Morir. | La cámara se acerca, sale el resumen con su botín perdido, apagón de TV (ahora sí se curva la imagen) y vuelta al Santuario. |
| 10 | `Config.Muerte.Caido` = 5; al caer, poner en el depurador `Player.Estado.Revivir` = 1. | Se levanta con el 40 % de integridad y no pierde nada. Volver a poner 0. |
| 11 | Poner `Cinematica` = `Entrada` en una `ZonaTrigger`. | Sale al pisarla (la cámara y el texto; solo anda si has entrado por el selector). |
| 12 | Enemigos con ruta, con arma propia y jefes. | Igual que antes: solo han cambiado de sitio sus variables. |

## Fase 33 (B5): progresión — pruebas en GDevelop (pendientes)

| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Santuario: acércate al cuarto vendedor (Ingeniero, a la izquierda del Chatarrero) y pulsa F. | Se abre su tienda con 5 mejoras (Alijo II aún no). | Consola sin errores. |
| 2 | Compra Alijo I (doble clic o arrastrando). | Pagas 120 cr; sale del stock y aparece Alijo II; aviso "Mejora instalada". No entra en la mochila. | Créditos. |
| 3 | Cierra, abre el alijo (Tab). | Alijo con 14 filas y cabe en pantalla; con Alijo II, 15. Mueve un objeto a la última fila. | Que no se salga de la pantalla. |
| 4 | Guarda y sal; abre el juego (Continuar). | Mejoras conservadas, objetos de las filas extra en su sitio (nada en `Perfil.Excedente`). | |
| 5 | Compra Contrato de proveedores; mira el Armero. | Precios −10 % (80 → 72). Las mejoras del Ingeniero no cambian de precio. | |
| 6 | Armero: antes de la Licencia no vende SB24; compra la Licencia y vuelve. | SB24 aparece. | |
| 7 | Expedición a la Gasolinera, ve al portal de la Mina sin el Permiso. | Prompt rojo "Cerrado. Falta: Permiso de la Mina"; F no viaja. Tras comprarlo (nueva expedición) sí viaja. | |
| 8 | Compra la Baliza y extrae. | El contador de extracción empieza en 75 % del tiempo. | |
| 9 | Muere en una expedición. | Las mejoras compradas se conservan (son permanentes). | |


## Fase 34 (B6): misiones — pruebas en GDevelop (pendientes)

| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Santuario: junto al Encargado (a la izquierda del Ingeniero) pulsa F. | Prompt "Hablar con Encargado"; aviso "Encargo aceptado: Limpiar la Gasolinera". Segunda F: acepta "Material para el taller". Tercera: "Sigue con tus encargos". | No abre tienda. |
| 2 | Expedición a la Gasolinera. | Arriba a la derecha (X 880, Y 16) dos líneas de misión. Si tapan algo del HUD, cambia `DatosGame.Config.Misiones` X/Y. | Posición. |
| 3 | Mata los 3 Vastagos del taller (zona 1) y extrae. | La línea sube 1/3, 2/3, 3/3 y pasa a "completa, entrega a Encargado". Tras extraer sigue igual. | |
| 4 | Repite pero muere a mitad. | El progreso de esa expedición no cuenta (lo ya asegurado sí). | |
| 5 | Lleva 10 chatarra al alijo y habla con el Encargado. | "Encargo cumplido"; sube el dinero; Cinta x2 en el alijo; las misiones no vuelven a salir. | Alijo. |
| 6 | Compra el Permiso de la Mina, habla con el Encargado (acepta la 3ª), entra en la Mina, llega a la zona del ascensor y abre la Caja 9 (rica); extrae. | Ambos objetivos cuentan; entrega: +300 cr. | |
| 7 | Guarda, sal y Continúa. | Activas con su progreso y las hechas, iguales. | |

## Fase 35: HUD ordenado
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Entra en una expedición. | Abajo-izq: texto de vida, barra de vida ancha, stamina debajo; nada se solapa. Abajo-centro: 3 ranuras de uso rápido. Arriba-izq: RUIDO. | Ajusta X/Y en `Config.HUDVida`, `UsoRapido`, `Ruido.Medidor` (stamina: instancia en el layout `UI_HUD`). |
| 2 | Recibe daño y usa un tratamiento. | La barra baja, destella y cambia de color; los estados salen junto al número. | |
| 3 | Mira el Santuario. | Mismo orden, sin ruido ni arma si no aplican. | |

## Fase 36: fabricación
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | En el Santuario ve al Banco de trabajo (x448, junto al Encargado) y pulsa F. | Se abre su tienda con 6 recetas; el precio es materiales (+ créditos en 2). | Posición: instancia `Vendedor` con Id `Fabricador`. |
| 2 | Con 2 chatarra en el alijo, doble clic en Cinta. | Salen 2 cintas a la mochila y se gasta la chatarra. | |
| 3 | Intenta el Chaleco ligero sin materiales. | "Te falta dinero o material"; no se gasta nada. | |

## Fase 37: parpadeo de tiles
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | En la Gasolinera, camina pegado a paredes y árboles (tiles de `Traspasables`) y a la decoración. | La capa se funde suave al entrar y vuelve 0,25 s después de salir; sin parpadeo en el borde. | Desactiva el grupo "Z Indez ..." en `Sis_Mundo_Comun` para aislar; luego prueba `antialiasingMode` (ver `Docs/historico/15`). |
| 2 | Quédate quieto cerca de luces. | Los tiles no parpadean. | Apaga la capa `Lighting` para comprobar si son las luces. |

## Fase 38: z de Colisiones
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Gasolinera y Mina: camina por todo el mapa con las luces encendidas. | Los tiles de Colisiones no parpadean y siguen por debajo del jugador. | Si parpadea: prueba otro z (p. ej. 1.5 o 4.5) en la instancia `Colisiones` del editor y dime cuál funciona. |

## Fase 40: daño centralizado y proyectiles
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Dispara a un enemigo con cada arma. | Pierde vida, sale el número (amarillo en crítico), parpadea y sangra; muere al llegar a 0. | Grupo `Sis_Enemigos_DanoRecibido` en Sis_Enemigos. |
| 2 | Pon `DatosGame.Armas.Pistola.TipoProyectil = "BalaExplosiva"` y dispara (fase 96: ya no usa la vía vieja de perks). | Bala más lenta y grande con el dibujo normal; al tocar un enemigo o un muro explota (radio 60, daño de fuego) y el enemigo recibe también el golpe de la bala. Vuelve a ponerlo en "Bala". | `DatosGame.Proyectiles`. |

## Fase 41: mesa de trabajo, encargos, tienda, doble toque
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Santuario: acércate a la mesa (antes estaba el Fabricador) y pulsa F. | Inventario con tu mochila a la izquierda y la lista de recetas a la derecha (no una tienda). Cada fila: tienes/necesitas y botón. | Posición/tamaño de la instancia `MesaTrabajo` (48×48). |
| 2 | Pulsa Fabricar en una receta con material y en una sin material. | La primera aparece en la mochila y gasta material; la segunda está gris y no hace nada. | |
| 3 | Encargado → F. | Lista de encargos con botones Aceptar / En curso / Entregar / Bloqueada. | |
| 4 | Tienda de un vendedor. | Número de precio bajo cada objeto. | |
| 5 | Con el ratón (o en móvil con el dedo), doble clic rápido sobre un objeto de la mochila. | Se mueve al alijo (mover rápido). | Si no responde en móvil: comprobar que el juego simula ratón con toques (Propiedades del juego). |

## Fase 42: idiomas
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Menú principal > Opciones > General. | Botón "Idioma: Español" debajo de "Atras". | Si se monta con los interruptores, cambiar `Menus.Data.Principal.GeneralOpciones.Inicio`. |
| 2 | Púlsalo. | Los botones pasan a inglés ("Language: English", "Back"). | Consola: `lsIdioma`. |
| 3 | Cierra y vuelve a abrir el juego. | Sigue en inglés. Entra al Santuario: inventario, tiendas, mesa y encargos en inglés. | Guardado `ConfigGlobal` `Idioma/Indice`. |
| 4 | En inglés, cambia volumen y pulsa Back; reabre. | El volumen se guardó. | Condición "Atras" de Sis_Config_AudioVideo. |

## Fase 43: sin luces
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Gasolinera, Mina y Santuario: muévete junto a paredes y decoración. | Nada parpadea; el mapa se ve sin oscuridad. | Si aún parpadea, no eran las luces: revisar z de `Colisiones`/`Decoraciones` (fase 38). |
| 2 | Primer arranque sin opciones guardadas. | Menú en inglés. | `ConfigGame.Idioma`. |

## Fase 45: intro y menú
| # | Pasos | Esperado | Si falla |
|---|---|---|---|
| 1 | Arranca el juego. | Fondo negro, logo animado, se funde; después estática CRT que se sintoniza y salen los botones; pantalla final limpia (poco ruido). | `Menus.Config.Intro`; capa `Layer` encima de la base. |
| 2 | Pulsa una tecla durante el logo. | Salta directo al menú, sin logo pegado. | |
| 3 | Menú: Extras. | Créditos en el centro y "Back" debajo. | Posición en el grupo "Creditos (Extras)". |
| 4 | Con una partida guardada, en inglés: Start Game. | El slot dice "Slot 1 — Continue". | |

## Fase 46 (S1): lsStats — el jugador debe sentirse igual que antes
| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Santuario y Gasolinera: anda, corre (Shift), paso lento (C). | Misma velocidad y misma sensación que en la fase 45 (andar 160, correr ×1,6, lento ×0,5). | Consola sin errores (`lsStats`). |
| 2 | Corre hasta agotar la barra de energía y suelta. | Se agota en unos 5 s, espera 1,2 s y se recarga; no deja correr hasta el 25 %. | Barra de energía del HUD. |
| 3 | Equipa un chaleco pesado y el Núcleo ligero (+5 % velocidad); sal a un mapa. | Velocidad algo menor con el chaleco y algo mayor con el núcleo, como antes. | `Player.Movimiento.VelocidadActual`. |
| 4 | Usa un kit de reparación (tarda 3 s). | Mientras tratas te mueves más lento (×0,5) y recuperas al acabar. | |

## Fase 47: sonido del logo
| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Abre el juego desde cero (preview de `Menu_Principal`). | Suena `sfx_intro_solarin` junto al logo del estudio; después la sintonía CRT con su sonido de siempre. | Volumen: Opciones > Sonido (SFX) lo cambia. |
| 2 | Pulsa una tecla durante el logo. | Se salta la intro; el sonido termina solo (no se puede cortar). | |
| 3 | Vuelve al menú desde una partida. | El logo no se repite ni suena (solo la primera vez por sesión). | |

## Fase 48 (S3): almacén con cupos y terminal
**Antes:** guarda una copia de tu partida (el archivo de guardado) por si quieres comparar. Cierra GDevelop antes de actualizar el JSON.
| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Abre una partida guardada que tenga cosas en las 2 cajas del Santuario. Entra al Santuario. | Aviso de "excedente" solo si algo no cupo. Las 2 cajas ahora son terminales. | Consola sin `[Almacen] migracion... incompleta`. |
| 2 | Pulsa F en una terminal. | Se abre el mismo alijo que con Tab; allí están los objetos que había en las cajas. Nada duplicado ni perdido. | `Perfil.Contenedores.Prueba_1.Contenido` vacío y `Perfil.Migraciones.CajasSantuario = 1`. |
| 3 | Guarda, sal, vuelve a abrir (Continuar). | Igual; no vuelve a migrar. | |
| 4 | Mira el título del alijo. | Una línea pequeña con `Armas n/30  Municion n/15  Medicina n/15  Material n/25  General n/…`. Si no se lee bien, dímelo (tamaño/posición). | |
| 5 | Llena la categoría Municion (arrastra cargadores del mochila al alijo hasta 15 celdas). | El siguiente no entra: vuelve a la mochila y sale "Cupo de Municion lleno (15/15)". Otras categorías siguen libres. | |
| 6 | Compra o fabrica algo de una categoría llena. | Va a la mochila (o "no hay sitio"), no se pierde dinero ni material. | |
| 7 | Cambia un arma del hueco por una del alijo con el cupo de Armas lleno. | Se intercambia sin perder ninguna. | |


## Fase 49 (S4): módulos del Santuario
**Antes:** haz copia de tu guardado. Cierra GDevelop antes de actualizar el JSON. Si ya tenías mejoras compradas, apunta cuáles.
| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Abre tu partida y habla con el Ingeniero (F). | Se abre una lista de 6 módulos (no una tienda). Si tenías mejoras antiguas, los niveles ya salen puestos (Alijo I/II → Almacén 2/2, Contrato → Comunicaciones 1, etc.). | Alijo con las mismas filas que antes, mismo descuento. |
| 2 | Compra Almacén central nivel 1. | Se cobran 120 créditos, el alijo gana 2 filas, aviso "Módulo instalado". Nivel 2 cuesta 250 + 3 Componentes y da 1 fila. | Créditos y material bajan exactos. |
| 3 | Guarda, sal y vuelve a abrir (Continuar). | Los niveles siguen. | `Perfil.Santuario.Modulos`. |
| 4 | Compra Depósito de munición 1. | El contador de Munición del alijo sube (15 → 20) y General baja 5. | Línea de contadores bajo el título del alijo. |
| 5 | Compra Reactor 1 y sal a una expedición; corre hasta agotar la energía. | La barra de energía dura más (120 en vez de 100) y se recupera algo más rápido. | |
| 6 | Compra Armería 1 y mira al Armero. | Ya vende la SB24. | |
| 7 | Comunicaciones 1, 2 y 3. | Descuento 10 %, extracción 25 % más rápida y, con el 3, se abre el paso a la Mina. | |
- Pendiente: las instancias `ModuloSlot` (módulo visible en el mapa) se colocan en el editor; no hay imágenes de módulos todavía.

## Fase 50 (S5): pestañas del almacén, Taller y reparación de pago
**Antes:** copia de tu guardado; GDevelop cerrado al actualizar el JSON.
| # | Haz esto | Esperado | Mira |
|---|---|---|---|
| 1 | Abre el alijo (Tab o terminal). | Encima de la cuadrícula hay una fila de pestañas: Todo, Armas, Munición, Medicina, Material, General, cada una con `usado/cupo`. ¿Se leen bien y caben? | Tamaño/posición de las pestañas. |
| 2 | Toca "Material". | Los objetos de otras categorías se ven atenuados; los de Material, normales. "Todo" lo quita. | Nada se mueve ni se pierde. |
| 3 | Toca "Armas" sin el módulo Armería. | Aviso "Requiere: Armería 1" y no cambia. Con el módulo comprado sí abre. | |
| 4 | Ve a la mesa nueva del Taller (junto a la de fabricar) y pulsa F sin el módulo. | Una fila bloqueada: "Requiere: Taller 1". Mueve la mesa en el editor si queda mal puesta. | Mesa `Taller` en Santuario. |
| 5 | Compra Taller en el Ingeniero y vuelve a la mesa. | Salen Munición 9 mm y Chaleco ligero (ya no están en la otra mesa). | |
| 6 | Sal con un chaleco, déjalo dañado, vuelve al Santuario. | El chaleco NO se repara solo. En el Taller hay una fila "Reparar …" (también para chalecos en mochila o alijo). | |
| 7 | Pulsa Reparar. | Cobra `faltan × 0,3` créditos (redondeado arriba) y deja el chaleco al máximo. Sin créditos: "Te faltan créditos". | |

## Fase 51 (S3c): almacén por secciones
| Prueba | Esperado |
|---|---|
| Guardar copia de la carpeta del proyecto y cargar una partida con alijo antiguo | Nada se pierde; Chatarra/Componentes pasan a Materiales; lo demás queda en General |
| Abrir el inventario (Tab) | Abre en General; pestañas General/Armas/Munición/Medicina/Materiales a la derecha |
| Pulsar una pestaña cerrada | Aviso "Requiere: …" y no cambia |
| Soltar un objeto en una sección que no es la suya | Rechazado con aviso "Va en la sección …" |
| Comprar Armería 1 y abrir Armas | Se ve su cuadrícula 8×5; lo que ya estaba en General se queda allí |
| Cerrar y reabrir el juego | Objetos y posiciones iguales; leer consola: sin `[Almacen]` de aviso |
| Legibilidad de las pestañas | Texto cabe (si no, subir el ancho en el editor) |

## Fase 52 (S6): centro de expediciones
| Prueba | Esperado |
|---|---|
| Acercarse a la tele de mapas | Aviso «Expediciones» con la tecla de interactuar |
| Pulsar F | Panel con Gasolinera y Mina; peligro, enemigos, cajas y salidas |
| Mina sin la mejora de acceso | Botón «Bloqueado» y la línea de requisitos |
| Partir | Se cierra el panel y entra la transición al mapa; la expedición empieza como antes |
| El selector antiguo (botones de flechas) | Ya no aparece |

## Fase 53 (S2): rodar y combate
| Prueba | Esperado |
|---|---|
| Pulsar Espacio andando | Desliza ~100 px en esa dirección en 0,25 s y gasta 25 de energía |
| Rodar quieto | Rueda hacia el ratón |
| Rodar contra una pared, esquina y pasillo de 1 casilla | No atraviesa ni se encaja (**obligatorio, también con FPS bajos**) |
| Rodar contra un enemigo | Se separa de él como al caminar |
| Disparar, recargar, interactuar, correr o agacharse mientras rueda | No hacen nada |
| Espacio sin energía suficiente, o con tratamiento en curso | No rueda |
| Dos Espacios seguidos | El segundo espera la recuperación (0,6 s) |
| Entrar en combate (enemigo te persigue o te hiere) y salir | Con `CosteCorrerFuera = 0` correr no gasta fuera de combate |
| Botón táctil ROLL | Rueda (activar táctil en Opciones) |

## Fase 54 (S7): panel de lista por datos
| Prueba | Esperado |
|---|---|
| Abrir mesa, Ingeniero, encargos y expediciones | Se ven igual que antes, con su lista y sus botones |
| Lista vacía (mesa sin recetas, sin encargos) | Texto de lista vacía |
| Cambiar `Config.UI.Lista.Alto` en el editor | Las filas cambian de alto |

## Fase 55: Santuario nuevo
| Prueba | Esperado |
|---|---|
| Cargar el Santuario | Recinto oval; el jugador aparece en la plaza; sin pantalla negra ni tiles rotos |
| Entrar en cada sala (puertas de ~4 tiles) | Se entra y se sale sin quedarse atascado |
| Tele de mapas, vendedores, mesas y cajas | Cada uno en su sala y se pueden usar (F) |
| Pasillo central y muros | Sin huecos por los que escapar del recinto |
| Cámara y zoom | La cámara sigue al jugador; revisar los bordes del mapa |

## Fases 56–61: estabilización (B1–B6)
| Prueba | Esperado |
|---|---|
| **B3** Tab en el Santuario y tocar cada pestaña abierta, rápido y varias veces | Cambia cuadrícula, objetos y textos al primer toque; sin textos de la sección anterior; título con «usadas/total» de la sección |
| B3 con táctil (pantalla) | Igual que con ratón |
| **B2** Sala del almacén | Una sola terminal; abre el mismo almacén que Tab (mismo contenido) |
| B2 con una partida vieja que tuviera cosas en las cajas de prueba | Todo aparece en el almacén; cargar otra vez no duplica |
| **B1** F en la mesa de trabajo (sala del almacén) | Lista con pestañas Medicina, Armas, Armaduras, Consumibles, Reparación; sin el módulo Taller, las tres últimas muestran «Requiere: Taller 1» |
| B1 Fabricar una cinta y una batería | Gasta material (almacén y luego mochila); el resultado va a la mochila (o al almacén si no cabe) |
| B1 Reparación con un chaleco dañado y el módulo Taller | Cobra los puntos que faltan × 0,3 y deja la durabilidad al máximo |
| **B4** Correr fuera de combate | La energía no baja y sigue recuperándose |
| B4 Correr con un enemigo persiguiéndote | La energía baja; al dejar de correr se recupera tras ~1,2 s |
| B4 Pulsar C | Alterna sigilo (más lento, menos ruido); otra C lo quita; correr lo quita |
| B4 Espacio | Rueda ~85 px en 0,18 s, cuesta 30; con energía llena salen 3 seguidos y luego hay que esperar |
| B4 Rodar contra pared, esquina y pasillo estrecho (también a FPS bajos) | No atraviesa ni se encaja |
| **B5** F en la tele de expediciones | Gasolinera con «Partir»; Mina con «Por portal» y «Se llega desde Gasolinera» |
| B5 Tocar la fila de cada mapa | La ficha de abajo cambia al momento (peligro, enemigos, jefe, botín, salidas con tiempo, portales, requisitos); recuadro «Sin vista previa» |
| B5 Partir | Va a la Gasolinera; el portal a la Mina sigue pidiendo su requisito |
| **B6** En la Gasolinera abrir el inventario | «Botín de esta expedición: 0 objetos» |
| B6 Recoger de una caja, del suelo y de un cuerpo; tirar algo de lo recogido | Sube al recoger y baja al tirar; lo que llevabas al salir nunca cuenta |
| B6 Pasar a la Mina por el portal | El contador se conserva |

**Recorrido completo:** Santuario → almacén (Tab y terminal) → fabricar en la mesa → equiparse → tele → Gasolinera → portal → Mina → recoger botín (mirar el contador) → inventario → extraer → Santuario: el botín está en la mochila y la línea «Última expedición: extraído con N…» → guardarlo en el almacén → salir y volver a cargar: sigue ahí.
**Muerte:** repetir hasta recoger botín y morir: «perdiste N objetos de botín»; ni el botín ni lo que llevabas vuelven al Santuario.

## Fase 62 (bloque A): durabilidad y estado del equipo
| Prueba | Esperado |
|---|---|
| Abrir el inventario con un chaleco y armas | Barra de color abajo en cada objeto con durabilidad; la ficha dice «Durabilidad x/y (z%) · estado» |
| En la expedición, Tab | A la derecha «Estado del equipo»: una fila por hueco (armas, piezas, mochila con su capacidad, complementos); borde verde/amarillo/rojo |
| Disparar un cargador con la pistola | La durabilidad baja 1 por bala; recargar no la baja |
| Arma a 0 (bajar `Items.Arma_Pistola.DurabilidadMax` a 5 para probar) | No dispara (ni auto ni semi), aviso «Arma inutilizada»; el objeto sigue ahí en rojo |
| Recibir golpes con chaleco + complemento con protección | El chaleco solo pierde lo que él absorbe; a 0 deja de proteger y no desaparece |
| Tirar un arma gastada al suelo, cambiar de mapa por el portal, volver y recogerla | Conserva su durabilidad |
| Extraer, guardar, cerrar y cargar | Las durabilidades siguen igual (equipo, mochila y alijo) |
| Mesa de trabajo › Reparación | Salen armas y chalecos dañados (equipados, mochila, alijo); reparar cobra y deja al 100 % |

## Fase 63 (bloque B): integridad persistente y médico
| Prueba | Esperado |
|---|---|
| Salir con 100, recibir daño hasta ~45, extraer | En el Santuario la barra sigue en ~45 (y la máxima baja si hubo daño estructural); las fugas no vuelven |
| Volver a salir sin curarte | La expedición empieza con esa integridad |
| Morir en una expedición | Vuelves entero (regla sin cambios, `Supervivencia.TrasMuerte`) |
| Guardar dañado, cerrar y cargar | Sigue la misma integridad; una partida vieja carga entera |
| Partida nueva | Empiezas entero (no muerto) |
| Médico (se abre desde el NPC en el bloque C) | Estado, parcial y completa con coste; primer clic = «Confirmar» + fila «Cancelar»; sin créditos no cobra ni cura |

## Fase 64 (bloque C): diálogo de NPC
| Prueba | Esperado |
|---|---|
| F junto a cada vendedor del Santuario | «Hablar con X»; se abre su diálogo: opciones a la izquierda, ficha abajo con nombre, saludo y descripción |
| Hablar (varias veces) | La frase de la ficha cambia en orden |
| Mecánico › Curarme / Reparar / Comerciar | Abre el médico / la mesa en Reparación / la tienda; Esc cierra |
| Encargado › Encargos; Ingeniero › Módulos | Abren sus listas de siempre |
| Salir | Cierra |
| Textos largos en la ficha | Si se cortan, anotarlo (bloque F) |

## Fase 65 (bloque D): saqueo contextual y recogida
| Prueba | Esperado |
|---|---|
| Matar 2 enemigos juntos junto a una caja y acercarse | Aviso «[F] … · cuerpo   1/3 · rueda» y un punto amarillo sobre el elegido |
| Mover la rueda | Cambia de objetivo en orden fijo; no recoge nada; quieto no salta solo |
| F en un cuerpo / caja | Busca y abre como antes |
| F (o clic) en un objeto del suelo | Anillo verde y «Recogiendo X 0.4s»; entra al terminar |
| Moverse, disparar, recibir daño, rueda o Tab durante la recogida | Se corta; el objeto sigue en el suelo |
| Mochila llena | «Mochila llena»; el objeto se queda en el suelo |
| Caja ya vaciada | Sale la última con «(vacío)» |

## Fase 66 (bloque E): resumen de expedición
| Prueba | Esperado |
|---|---|
| Salir con algo, matar, abrir cajas, recoger, extraer | Al llegar al Santuario se abre «Resumen de expedición» una vez: resultado, mapas, tiempo, lo que vuelve, lo que llevabas, botín nuevo, enemigos/jefes, cajas, misiones |
| Botón Continuar | Cierra; no se vuelve a abrir hasta la próxima expedición |
| Morir y volver | «Has caído», «Perdido: N objetos», progreso de misiones perdido |
| Transición de llegada al Santuario | El panel no se abre a medias ni bloquea el control al cerrarlo |

## Fase 67 (bloque F): textos largos
| Prueba | Esperado |
|---|---|
| Panel del Médico sin créditos («Te faltan créditos») | El texto del botón cabe en el botón (2 líneas centradas si hace falta) |
| Hablar con un NPC con saludo y descripción largos | El saludo se envuelve junto al retrato; la descripción debajo, sin salirse del recuadro |
| Misiones/módulos/fabricar con nombres largos | Título y líneas no pisan el botón; lo que no cabe acaba en «...» |
| Ficha flotante de un objeto con descripción larga | Ancho fijo (320) y alto que crece; no sale de la ventana |
| Inglés | Igual con los textos traducidos |
| Comprobar que la fuente pinta «...», ««» y «»» | Si sale un cuadro, avisar |

## Fase 68 (bloque G): movimiento
| Prueba | Esperado |
|---|---|
| Andar / correr sin enemigos cerca | La energía no baja |
| Correr con un enemigo persiguiendo | Baja 20/s (unos 5 s); al vaciarse no corres hasta recuperar 25 |
| Rodar (Espacio) | ~3 celdas en 0,22 s, cuesta 30, espera 0,8 s; sin invulnerabilidad |
| Rodar contra una pared o esquina | No la atraviesa ni se queda dentro |
| Rodar junto a un Skorn que prepara el golpe | Sales de su alcance |
| Rodar agachado cerca de un enemigo dormido | El medidor de ruido sube como al correr |
| Agachado (C) | Más lento y silencioso; correr lo quita |

## Fase 69 (bloque C): rodar fuera de combate
| Prueba | Esperado |
|---|---|
| Rodar en el Santuario o en un mapa sin enemigos persiguiendo | La energía no baja; se puede rodar aunque esté vacía (respeta la espera de 0,8 s) |
| Rodar con un enemigo persiguiendo | Cuesta 30; sin 30 de energía no rueda |
| Salir del combate (6 s sin amenazas) y rodar | Vuelve a ser gratis |

## Fase 70 (bloque A): búsqueda individual de botín (sin pausa)
Probar en expedición (Gasolinera) con una caja de varios objetos. «Esperado» es el diseño; nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | F junto a una caja nueva con varios objetos (fase 72) | Lupa corta en el mundo (Caja 0,6 s, Cuerpo 0,5 s) y luego abre el panel; objetos como casillas grises con «?». Una caja ya abierta abre al momento |
| 2 | Mirar el panel unos segundos | Solo una casilla busca (borde amarillo, barra y segundos); las demás esperan |
| 3 | Ver qué casilla busca primero | La de más arriba y, a igual fila, la de más a la izquierda |
| 4 | Esperar a que se descubra una | Aparece el objeto y empieza sola la siguiente |
| 5 | Cerrar (Tab, Esc o F) a medias y reabrir | Mismo contenido, sin duplicados; sigue por la misma casilla |
| 6 | Cerrar, esperar y reabrir | No avanzó mientras estaba cerrado; el progreso de lo ya descubierto se conserva |
| 7 | Doble clic en un objeto descubierto | Pasa a la mochila y sale de la caja; con mochila llena se queda en la caja |
| 8 | Arrastrar, clic derecho o pasar el ratón por una casilla «?» | No se mueve, no se arrastra, sin ficha |
| 9 | Recibir un golpe con el panel abierto | Se cierra; el contenido y el progreso siguen igual |
| 10 | Pulsar WASD o rodar con el panel abierto | Se cierra al momento; un empujón o una animación no lo cierran |
| 11 | Alejarte más de `Config.Saqueo.CierreDistancia` (64 px) | Se cierra |
| 12 | Destruir o quitar la caja / el cuerpo con el panel abierto | Se cierra sin error |
| 13 | Dejar un enemigo cerca con el panel abierto | Sigue moviéndose y puede atacar; el panel no pausa; disparar no hace nada |
| 14 | Tab con el panel cerrado | Pausa como siempre; al cerrar, todo vuelve |
| 15 | Tiendas, alijo (terminal y Tab), Mesa, médico, NPC en el Santuario | Igual que antes (abren con pausa y todo descubierto) |
| 16 | Abrir parcialmente una caja, cruzar un portal, volver y abrirla | Mismo contenido y progreso; sin tirar otra vez |
| 17 | Terminar la expedición (extraer o morir) y volver a salir | Cajas nuevas; nada de la run anterior |
| 18 | Tocar el ruido con el panel buscando | Sube el medidor como «buscar» (`Config.Ruido.Buscar`) |
| 19 | Táctil: con el panel abierto | No se puede mover con el joystick: cerrar con el botón de inventario (limitación conocida) |

## Fase 73 (bloque B): peso y carga
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Tab en el Santuario con el kit inicial | Bajo la mochila: barra verde y «Carga ~1,7 / 30 kg» (más si llevas mochila: +5 / +10) |
| 2 | Pasar el ratón por varios objetos | La ficha dice su peso en kg (munición × cantidad) |
| 3 | Llenar la mochila de chalecos pesados hasta pasar el 75 % | La barra se pone ámbar; la velocidad sigue igual |
| 4 | Pasar el 100 % de la carga | Barra roja; andar baja a ~85 %; sigue permitido recoger más |
| 5 | Llegar al 150 % o más | Andar ~60 % (mínimo 50 %); nunca se queda quieto |
| 6 | Correr con mucho peso (en combate) | Gasta más energía que sin peso |
| 7 | Rodar en combate con peso | Cuesta más de 30; fuera de combate sigue gratis |
| 8 | Equipar `ServosCarga`, mochila mediana/grande | El máximo sube (+10 / +5 / +10) y la barra baja |
| 9 | Meter y sacar un arma con accesorios | El peso sube con sus accesorios |
| 10 | Dejar cosas en el alijo | No cuenta para la carga |
| 11 | Cambiar de mapa por portal y volver | La carga se calcula igual desde la expedición |
| 12 | Tiendas, alijo, cajas y Tab | Se abren y funcionan igual que antes |

## Fase 74: color de carga y menú de objeto
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Tab con poco peso / cerca del máximo / por encima | El texto «Carga x / y kg» y la barra salen verdes / amarillos / rojos (barra visible todo el rato) |
| 2 | Tocar un objeto de la mochila (clic y soltar sin mover) | Junto a él salen «Inspeccionar» y «Soltar»; el objeto no se mueve |
| 3 | Mantener pulsado un objeto ~0,5 s sin mover | Se cancela el arrastre, el objeto vuelve a su sitio y sale el menú; al soltar el botón el menú sigue |
| 4 | Arrastrar un objeto, doble clic | Funcionan como antes (mover rápido); el doble toque no deja el menú abierto |
| 5 | Menú de un arma → Inspeccionar | Se abre su panel de armado (accesorios); ya no se abre solo al pulsar el arma |
| 6 | Menú de otro objeto → Inspeccionar | Ficha fija junto al ratón hasta el siguiente clic |
| 7 | Soltar en expedición (mochila, equipo, caja abierta) | La pila entera cae junto al jugador y se puede volver a recoger; un arma suelta también sus accesorios; el peso baja |
| 8 | Soltar en el Santuario | Avisa «Solo se puede soltar en expedición»; no tira nada |
| 9 | Menú en una tienda | Solo «Inspeccionar» |
| 10 | Clic fuera del menú / Esc / Tab | Se cierra el menú (Esc y Tab cierran el inventario) |
| 11 | Objetos sin descubrir de una caja (casillas «?») | No abren menú |
| 12 | Táctil | Tocar abre el menú; mantener también |

## Fase 75: kit inicial por NPC
Nada de esto se ha visto aún en el motor. Usa un perfil nuevo (sin guardado).

| # | Prueba | Esperado |
|---|---|---|
| 1 | Perfil nuevo, abrir Tab en el Santuario | Sin arma, sin mochila equipada, mochila vacía |
| 2 | Hablar con el Encargado | Aparece «Kit inicial» con la lista de lo que incluye |
| 3 | Pulsar «Recibir» | Pistola en Arma1, mochila pequeña equipada, 36 balas y 2 vendas en la mochila; aviso «Kit entregado» |
| 4 | Volver a abrir «Kit inicial» | Botón apagado y motivo «Aún tienes un arma…» |
| 5 | Guardar la pistola en el alijo y quitar todas las armas del equipo | Sigue sin poder pedirlo (el alijo cuenta) |
| 6 | Perder/vender todas las armas sin salir a ninguna expedición | Motivo «Sal a una expedición antes de pedir otro» |
| 7 | Salir y volver (extraer, morir o abandonar) sin armas | Se puede pedir otro kit |
| 8 | Pedir el kit con la mochila equipada ya ocupada por otra | La mochila pequeña va a la mochila/alijo, no pisa la otra |
| 9 | Cerrar el juego y reabrir tras pedir el kit | Se conserva; no se puede pedir otro en la misma situación |
| 10 | Cargar una partida anterior a esta fase sin armas | Ya no recibe kit al cargar; se pide al Encargado |

## Fase 76: Inspeccionar solo armas
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Tocar un arma de la mochila | Menú con Inspeccionar y Soltar |
| 2 | Tocar un objeto que no es arma | Menú solo con Soltar |
| 3 | Inspeccionar el arma | Se abre el armado; el texto «Carga x / y kg» y su barra se ven enteros |
| 4 | Con el armado abierto, pulsar una casilla vacía o tocar otro objeto | El armado se cierra |
| 5 | Arrastrar un accesorio de la mochila a su hueco con el armado abierto | Se coloca igual que antes |

## Fase 77: sprites del suelo
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Soltar una pistola (menú del inventario) | En el suelo se ve el icono de la pistola, ~28 px, centrado en el punto de caída |
| 2 | Soltar un objeto sin icono (vendas) | Se ve la llave (placeholder) |
| 3 | Soltar una tarjeta | Icono de la tarjeta a su tamaño (20 px) |
| 4 | Ir a otro mapa y volver | Los objetos del suelo vuelven con su sprite y en su sitio |
| 5 | Recoger con F y con clic encima | Funciona igual que antes (contorno, tiempo, cortes) |
| 6 | Objeto de un cuerpo/caja soltado desde la mochila con munición cargada | Al recogerlo conserva Cargador y Durabilidad |

## Fase 78: última posición en el Santuario
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Andar por el Santuario, quedarte parado ~10 s, cerrar el juego sin salir de la partida y volver a Jugar | Apareces donde te quedaste |
| 2 | Perfil nuevo | Apareces en el punto normal (832,1152) |
| 3 | Salir a una expedición y volver | Apareces en el punto normal, no donde cogiste la tele |
| 4 | Quedarte parado junto a una pared y volver a entrar | No quedas atascado en el muro |
| 5 | Editar el guardado para poner una posición dentro de un muro | Apareces en el punto normal |
| 6 | Andar sin parar más de 10 s | No hay tirones por guardado (solo se guarda al parar) |
| 7 | Abrir/cerrar el selector de mapas junto a la tele | Sigue funcionando |

## Fase 79: menús de configuración sin parpadeo
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Menú principal > Opciones > Sonido, con volúmenes distintos de 100 | Al aparecer el panel ya muestran sus valores guardados (sin saltar) |
| 2 | Opciones > General con pantalla completa activada y táctil desactivado | Interruptores y textos correctos desde el primer fotograma |
| 3 | Repetir 1 y 2 varias veces yendo y viniendo | Siempre igual, sin parpadeo |
| 4 | Mover un slider, pulsar Atrás y volver a entrar | Conserva el valor |
| 5 | Cambiar de idioma y abrir Sonido | Los textos salen en el idioma elegido |

## Fase 80: instalaciones por módulo
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Perfil nuevo, entrar al Santuario | No hay instalaciones |
| 2 | Comprar Almacén nivel 1 en el Ingeniero | Aparece una estantería (cuadro tintado) en la sala del almacén, sin recargar |
| 3 | Comprar el nivel 2 | Aparece la segunda; la primera sigue |
| 4 | Reactor nivel 1 y luego 2 | La instalación del nivel 1 se sustituye por la del 2 |
| 5 | Cerrar y reabrir el juego | Las instalaciones están donde tocan, sin duplicar |
| 6 | Entrar y salir de una expedición | Siguen igual |
| 7 | Mirar las posiciones | Dentro de cada sala, sin tapar vendedores ni muros (si no, ajustar X/Y) |

## Fase 81: animaciones por estado
Nada de esto se ha visto aún en el motor.

| # | Prueba | Esperado |
|---|---|---|
| 1 | Quieto, andar, correr en el Santuario y en un mapa | Mismas animaciones que antes (idle, walk, run) |
| 2 | Andar con sigilo (C) | Anima como caminar |
| 3 | Rodar (Espacio) | Anima como correr (aún no hay animación propia) |
| 4 | Pasos | El sonido de pasos suena igual que antes al andar y correr, y no en idle |
| 5 | (Cuando se dibuje) poner el nombre de la animación nueva en `Animaciones.Player.Estados.Rodar.Anim` | Al rodar sale esa animación, sin tocar eventos |

## Fase 82: orden y limpieza
| # | Prueba | Esperado |
|---|---|---|
| 1 | Abrir el proyecto en GDevelop | Carga sin errores; los grupos nuevos se ven en Santuario y Escena_Mapa |
| 2 | Santuario: textos de objetos | Se muestran igual que antes |
| 3 | Mapa_Gasolinera, zona 2 | Los enemigos del spawner Patio_B salen sin quedar en la pared |
| 4 | Panel de objetos | Carpetas Santuario/Extraccion/Inventario dentro de Assets |

## Fase 83: trato en la tienda
| # | Prueba | Esperado |
|---|---|---|
| 1 | Abrir un vendedor (F) | Bajo su panel salen las casillas Comprar y Vender, el total y el botón Hacer trato; sin solapar el panel del robot |
| 2 | Doble clic en un objeto de la tienda | Aparece en Comprar; los créditos no cambian |
| 3 | Hacer trato | Paga créditos y material, el objeto entra en la mochila, la casilla queda vacía |
| 4 | Arrastrar un objeto de la mochila al panel del vendedor | Sale de la mochila y queda en Vender; no se puede tirar ni usar; los créditos no cambian hasta el trato |
| 5 | Cerrar (Tab/Esc) con objetos en Vender | Vuelven a la mochila |
| 6 | Comprar con la mochila llena | «No cabe en la mochila»; nada cambia (créditos, material, objetos) |
| 7 | Objeto que el vendedor no compra | «No compra esto» y vuelve a su sitio |
| 8 | Sacar un objeto de Comprar y soltarlo en la mochila | No entra (solo se compra con el trato); soltarlo sobre la tienda lo quita |
| 9 | Mejora permanente (Ingeniero/otros que la vendan) en Comprar | Se instala al hacer el trato; una repetida da aviso |

## Fase 84: animación de enemigos
| # | Prueba | Esperado |
|---|---|---|
| 1 | Enemigo quieto / andando / atacando | idle / walk / attack como antes |
| 2 | Aparecer por zona (spawn) | Hace «spawn» y al acabar pasa a idle (antes se quedaba en spawn hasta andar) |
| 3 | Matar un enemigo | Hace «death», deja el cuerpo y se borra al acabar |
| 4 | Muerte del jugador | Hace «death» y la cámara hace el zoom de siempre |
| 5 | Dibujar una animación de golpe, ponerla en `Animaciones.Enemigo.Estados.Herido.Anim` | Se ve 0,25 s al recibir daño |

## Fase 85: carpetas de objetos
| # | Prueba | Esperado |
|---|---|---|
| 1 | Abrir el panel de objetos de cada escena | Carpetas numeradas como en `Docs/historico/10` fase 85; nada suelto en la raíz |

## Fase 86-87: tienda con categorías, casillas Comprar/Vender y una opción «Comerciar»
| # | Prueba | Esperado |
|---|---|---|
| 1 | Abrir el Mecánico y el Armero | Pestañas de categoría sobre el panel del vendedor (Mecánico: Equipo, Reparación; Armero: Armas, Munición, Accesorios); abre en la primera; sin solapar el título |
| 2 | Cambiar de pestaña | El panel muestra solo esa categoría, colocada desde la esquina |
| 3 | Dos casillas, Vender (izq.) y Comprar (der.), bajo el vendedor, con totales y botón (fase 87: 5x3 cada una) | Caben en pantalla (Mecánico: botón sobre el texto de ayuda) |
| 4 | Doble clic en un objeto de la tienda y en uno tuyo | Cada uno va a su casilla (Comprar / Vender); el de la tienda muestra **-precio** rojo, el tuyo **+valor** verde al instante |
| 5 | Compra y venta a la vez, «Hacer trato» | Se aplican juntas; el total coincide con lo que se cobra/paga |
| 6 | Quitar de la casilla (doble clic) | La compra se descarta, la venta vuelve a la mochila |
| 7 | Cerrar con ventas en la casilla | Vuelven a la mochila |
| 8 | Hablar con el Armero, Chatarrero o Mecánico | Una sola opción «Comerciar» (ya no «Comprar» y «Vender»); abre la tienda con las dos casillas |

## Fase 88: Santuario, fragmentos, casillas amplias
| # | Prueba | Esperado |
|---|---|---|
| 1 | Hablar con un NPC y pulsar «Salir» (también Comerciar → Esc) | No queda ningún texto ni recuadro de interfaz en pantalla |
| 2 | Abrir Armero y Mecánico | Casillas Comprar/Vender más grandes (6 columnas); caben las armas largas; no tapan el panel del robot ni el texto de ayuda |
| 3 | Abrir el proyecto | La escena se llama Santuario; el juego arranca en el menú y «Empezar a jugar» entra en ella; volver de una expedición también |
| 4 | En una expedición, abrir cajas y matar enemigos | Salen «Fragmento de orbe» apilados en la mochila |
| 5 | Extraer con fragmentos | Los créditos suben (5 por fragmento), la mochila ya no los tiene y el resumen dice «Fragmentos de orbe cobrados» |
| 6 | Morir con fragmentos | Se pierden |

## Fase 89: Ordenar, Tomar todo, comparar
| # | Prueba | Esperado |
|---|---|---|
| 1 | Tab en el Santuario con la mochila desordenada y pilas partidas, pulsar «Ordenar» (junto a la mochila) | Pilas juntas, armas arriba a la izquierda, luego munición, equipo...; nada se pierde |
| 2 | «Ordenar» del almacén en una pestaña | Solo se reordena esa sección; las otras no cambian |
| 3 | Abrir una caja en expedición, esperar a que se descubran algunos objetos, «Tomar todo» | Lo descubierto pasa a la mochila; lo que se busca sigue en la caja; con la mochila llena avisa |
| 4 | Pasar el ratón por un arma, una mochila y una pieza que no llevas puestas | La ficha dice «Equipado: …» con «Daño 20 -> 25», «Capacidad 5x4 -> 8x6», «Integridad +5»… |
| 5 | Los botones no tapan nada | «Ordenar» a la derecha de la mochila; el del almacén encima de su cuadrícula; «Tomar todo» bajo la caja |

## Fase 90: viaje a expediciones y táctil
| # | Prueba | Esperado |
|---|---|---|
| 1 | Santuario → F en la tele → elegir Gasolinera → Partir | Cierra el panel, sale la transición y carga el mapa |
| 2 | Abrir el juego en Android (o navegador con agente móvil) | Los botones táctiles salen sin pasar por Opciones; se pueden apagar en Opciones |
| 3 | En escritorio | El táctil sigue apagado hasta encenderlo en Opciones |

## Fase 91 (J0): aviso de golpe y recarga
| # | Prueba | Esperado |
|---|---|---|
| 1 | Recibir un golpe con vida llena y otro casi muerto | El sonido tiene el mismo volumen |
| 2 | Golpe cuerpo a cuerpo, disparo de SkornTirador y un tick de Fuga | Los tres dan flash, temblor, sonido y sangre |
| 3 | Rodar con `Rodar.Inmune = 1` y recibir un golpe | Sin daño y sin aviso |
| 4 | Dos enemigos golpean en el mismo fotograma | Un solo aviso, el daño se suma |
| 5 | Quedarte con cargador 0 y abrir la pausa (o morir) | No empieza ninguna recarga hasta reanudar |
| 6 | Sangrado largo: ¿el aviso cada segundo molesta? | Decidir si los ticks avisan solo con sonido (hoy: igual que un golpe) |

## Fase 92 (J1): reglas de acción
| # | Prueba | Esperado |
|---|---|---|
| 1 | Tratando (E), pulsar R | No recarga; al acabar el tratamiento, si el cargador está a 0, recarga sola |
| 2 | Recargando, pulsar E (o soltar un tratamiento sobre el robot en Tab) | No empieza; con Tab sale «Ahora no puedes» |
| 3 | Recargando, rodar | Rueda y la recarga se cancela (el cargador no cambia) |
| 4 | Tratando, disparar | El tratamiento se corta sin gastar el objeto y el disparo sale una vez |
| 5 | Rodando, disparar / recargar / E | Nada de eso ocurre |
| 6 | Táctil: botón Rodar | Rueda (antes no hacía nada) |
| 7 | Vaciar el cargador disparando | Recarga sola como antes |
| 8 | Consola del depurador durante todo lo anterior | Ningún `[Acciones] conflicto` |

## Fase 93 (J2): interrupción por daño y gracia
| # | Prueba | Esperado |
|---|---|---|
| 1 | Recargando, recibir un golpe | La recarga se corta; hay que volver a recargar |
| 2 | Correr hasta gastar energía, recibir un golpe al empezar a recuperarla | La energía tarda otra vez `RegenDelay` en volver |
| 3 | Con fuga activa, sin golpes | La energía se recupera normal |
| 4 | `Gracia = 0` (por defecto), dos enemigos pegando | Igual que antes |
| 5 | `Gracia = 0,4`, dos enemigos pegando | Tras un golpe, ~0,4 s sin daño ni aviso; decidir si se queda |

## Fase 95: granada y explosiones
| # | Prueba | Esperado |
|---|---|---|
| 1 | Comprar una granada al Armero, ponerla en uso rápido (Q), E apuntando a un enemigo | Sale volando hacia el puntero (máx. ~260 px), gira, explota a los 1,5 s |
| 2 | Mirar la explosión | Se ven los 5 fotogramas de `Explosion Generica` y desaparece; suena `Explosion 10`; tiembla la cámara |
| 3 | Enemigo en el centro / en el borde | Número grande en el centro, pequeño en el borde; el que está detrás de un muro no recibe nada |
| 4 | Lanzar contra una pared cercana | Se para en la pared y explota allí |
| 5 | Jugador dentro del radio | No recibe daño (`Jugador` 0) |
| 6 | Recargando, rodando o tratando, pulsar E con la granada | No se lanza ni se gasta |
| 7 | Pausar con la granada en el aire | Se queda quieta; al volver sigue la mecha |
| 8 | Lanzar y cambiar de mapa por un portal antes de que explote | Desaparece sin error en consola |
| 9 | Peso, pestaña Munición de la tienda y del almacén | La granada sale en Munición, pesa 0,4 |

## Fase 96: limpieza del combate y bala con explosión
| # | Prueba | Esperado |
|---|---|---|
| 1 | Abrir el proyecto en GDevelop y las 4 escenas | Sin avisos de objeto, grupo o variable que falte (`ZonaExplosion`, `Selector_mapa`, `UI_Boton*`, `Sangrado`...) |
| 2 | Disparar con la pistola y el rifle a un enemigo | Igual que antes: daño, número, críticos con su color, penetración |
| 3 | Disparar a una pared | La bala desaparece como antes, sin explosión |
| 4 | Con `BalaExplosiva`, disparar de cerca a una pared y a un enemigo con otro detrás de un muro | Explota una vez; el muro tapa al enemigo de detrás |
| 5 | Matar enemigos de las 3 clases y ver su cuerpo y su botín | Igual que antes (se quitaron variables de enemigo que solo se escribían) |
| 6 | Guardar, salir al Santuario y volver a una expedición | Sin errores en la consola; los enemigos conservados vuelven como antes |
| 7 | Santuario: acercarse a la tele de expediciones (F) y a los vendedores | Panel de expediciones normal; ya no hay textos sueltos del selector viejo |
| 8 | Menú principal: Jugar, Opciones, Extras, Salir | Igual que antes |


## Fases 106 a 110: robots, balas, efectos y cobertura (pendientes)
`ConfigGame.Debug.IA = 1` y consola abierta. Las tablas de abajo que hablan de `Prueba_IA`, tiradores o torretas ya no se pueden seguir: esa escena y esos enemigos no existen.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Abrir el proyecto y previsualizar Santuario, Gasolinera y Mina. | Sin errores en consola; la línea `[IA]` no dice «MARGENES APROXIMADOS». |
| 2 | Andar, correr y rodar en el Santuario y en un mapa. | Polvo por detrás; al parar se apaga. |
| 3 | Disparar a un Skorn quieto de lejos, a bocajarro y en movimiento, con cada arma. | Cada bala que le cruza el cuerpo le da una vez; partícula y sonido de golpe. |
| 4 | Disparar a un muro, a una caja y pegado a una pared con el arma metida en ella. | La bala muere en la superficie con una chispa gris; nunca sale por el otro lado. |
| 5 | Arma con penetración contra dos enemigos en fila. | Hiere a los dos, una vez a cada uno. |
| 6 | Gasolinera: Guardia en (512, 192) y (1312, 448). | Pistola en la mano, sin nombre encima, solo barra. Dispara con pausas. |
| 7 | Ponerse detrás de una caja a la vista de un robot. | No dispara contra la caja: se mueve hasta tener tiro. |
| 8 | Dispararle o esperar a que recargue. | El Guardia busca muro o caja casi siempre, el Asalto a veces, el de escopeta casi nunca. Vuelve a salir. |
| 9 | Mina: Asalto en (1792, 480). | Al vaciar el rifle saca la pistola; después vuelve al rifle. Se oye el cambio y la recarga, más bajo de lejos. |
| 10 | Rodear a un robot a cubierto. | Al tenerte a tiro deja de esperar y dispara. |
| 11 | Matar robots y abrir el cuerpo («Restos», sin nombre). | A veces arma descargada o pieza gastada, casi siempre munición de su calibre. |
| 12 | Granada junto a varios enemigos. | Visual, sonido y temblor como antes; un solo golpe de sonido. |
| 13 | Matar un jefe. | Más partículas y temblor. |
| 14 | Gasolinera y Mina: buscar las chispas de ambiente en las paredes. | Chispas sueltas cada pocos segundos; si alguna queda mal, cambiar X, Y en `Mapas.<Id>.Ambiente`. |
| 15 | Bajar el volumen de efectos en Opciones. | Todos los sonidos de arriba bajan. |
| 16 | Una expedición entera en cada mapa. | Los encuentros se sienten justos; mirar FPS y ms de `[IA]`. |

## Fases 97 y 98: IA de enemigos
Abrir la escena `Prueba_IA`, poner `ConfigGame.Debug.IA = 1` y `Debug.ConosEnemigos = 1`, y previsualizar. Amarillo = guardia, naranja = alerta, rojo = te persigue, azul = busca o vuelve; las líneas son las rutas.
| # | Prueba | Esperado |
|---|---|---|
| 1 | Abrir el proyecto y las 5 escenas | Sin avisos; `PuntoPatrulla` (círculo azul con flecha) está en Assets/3 Enemigos/Herramientas |
| 2 | Oeste: que el Skorn te persiga entre los pilares y por el hueco de 1 tile | Sin temblor ni saltos en esquinas; pasa por el hueco |
| 3 | Norte: mirar al Skorn sin que te vea | Recorre los 4 puntos en orden y en bucle; el acechador del sur pasea cerca de su sitio |
| 4 | Dejarte ver un instante y esconderte | Naranja, luego azul: va donde te vio, rastrea unos 3 s y vuelve |
| 5 | Noreste: acercarte al Skorn encerrado tras la caja | Se queda quieto mirándote; no atraviesa la caja; sin lluvia de avisos `No path` |
| 6 | Este: cruzar por delante de la torreta y cubrirte | Dispara solo viéndote; nunca se mueve |
| 7 | Sur: tirador | Se aparta si te acercas y se queda quieto a media distancia mientras dispara |
| 8 | Sureste: entrar en la zona (salen 8) | Te rodean sin amontonarse; mirar en consola ms/fotograma y rutas/s |
| 9 | Pegarte a una pared con un enemigo al otro lado | No te pega a través del muro |
| 10 | Granada o disparo lejos de un guardia | Va a mirar (azul), sin contar como combate, y vuelve |
| 11 | Gasolinera y Mina, junto a las cajas | Las rodean sin temblar; la búsqueda y la recogida igual que antes |
| 12 | Salir por un portal y volver | Los vivos siguen en su sitio y en guardia |
| 13 | Jefe en Gasolinera o Mina | Persigue y pega como antes, con sus fases |

## Fases 103 a 105: robots armados, mapa de prueba y limpieza
Escena `Prueba_IA` (sin arma, se recibe el equipo de prueba al empezar). Consola abierta.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Moverse y apuntar con cada arma, también a la izquierda. | El arma se sostiene, gira, flota en reposo y retrocede como antes. |
| 2 | Disparar la escopeta. | Todos los perdigones salen a la vez. |
| 3 | Sala «Robot guardia»: mirarlo antes de que te vea y luego acercarse. | Patrulla con la pistola en la mano; al verte apunta girando suave y dispara. Nombre y barra encima, con línea de armadura. |
| 4 | Salas «Robots de asalto» y «Robot de choque». | Ráfagas de 3 con el rifle; perdigones con la escopeta. Recargan al vaciar el cargador. |
| 5 | Sala «Arsenal». | Cada robot usa un arma distinta (variable `Arma` de la instancia). |
| 6 | Dispararles con y sin armadura. | Baja primero la línea de armadura; el daño absorbido es menor cuando se gasta. |
| 7 | Matar un robot y abrir el cuerpo. | Mismo color; lleva su arma y sus piezas. |
| 8 | Dejarse disparar detrás de un muro y en abierto. | Las balas chocan en muros; en abierto bajan la integridad y cortan recarga o cura. No hieren a otros enemigos. |
| 9 | «Escuadra mixta» y «Gentío». | Nadie se amontona ni atraviesa muros. Mirar FPS. |
| 10 | Recorrer las demás salas y el laboratorio. | Cada tipo hace lo que dice su rótulo; laboratorio 15/15. |
| 11 | Morir en Gasolinera. | Pantalla de muerte con objetos y valor perdidos; vuelve al Santuario. |
| 12 | Pausar y reanudar recargando y corriendo. | Nada se queda parado (se quitaron temporizadores viejos de la pausa). |

## Fases 101 y 102: paso de enemigos, tiles y efectos
Confirmado por el usuario (22-dic): los enemigos ya pasan por huecos pequeños. El resto, sin confirmar.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Previsualizar `Prueba_IA` y esperar 30 s. | 15/15 y «Margenes exactos». |
| 2 | Gasolinera: meterse por huecos de un tile con Skorn detrás. | Pasan sin quedarse en la boca. |
| 3 | Gasolinera y Mina: mirar muros y salas. | Sin medias paredes ni recortes de papel. |
| 4 | Disparar y lanzar una granada a enemigos. | Partícula roja y sonido de golpe; la partícula desaparece. |

## Fases 99 y 100: navegación por tamaño real
Escena `Prueba_IA`, previsualizar con la consola abierta. **El paso por huecos pequeños está confirmado por el usuario (22-dic).** Las salas 2 y 6 ahora se llaman por su rótulo.

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Previsualizar y esperar unos 30 s sin moverse. | Cada sala del laboratorio (abajo) acaba en verde; en la consola sale la tabla y «[Laboratorio] n/15». Copiar esa tabla en el PR. Debe decir 15/15 y «Margenes exactos». |
| 2 | Esquinas (O): ponerse al otro lado del hueco de un tile, también arrimado a cada pared. | Los Skorn lo cruzan sin temblar. |
| 3 | Gasolinera y Mina: huir por pasillos de un tile con Vástago, bruto y acechador detrás. | Todos pasan; ninguno se queda en la boca. |
| 4 | Lo mismo con un jefe. | El Capataz pasa por un tile; el Vástago Alfa solo por los verticales (en horizontal mide 45 px de alto) y da la vuelta si no. |
| 5 | Rodear una caja con enemigos detrás. | La rodean sin pisarla, también el bruto y el Capataz. |
| 6 | Gentío (SE): 8 a la vez y quedarse quieto en un pasillo. | Hacen cola, no se amontonan en un punto y siguen atacando. |
| 7 | `ConfigGame.Debug.IA = 1`. | Consola: ms/fotograma, rutas/s, atascos y cortadas. Quieto el jugador, rutas/s baja a casi 0. |
| 8 | Combate normal: disparar, granada, morir, cuerpo con botín, torreta, tirador. | Igual que antes (la fase 100 solo reordena grupos). |

## Fases 146 a 150: objetos comprados, recogida, rayo, sitios y planos

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Comprar algo y arrastrarlo a la casilla de vender. | Punto naranja y aviso de que hay que extraerlo; no suma nada. |
| 2 | Meter y sacar objetos de las casillas del vendedor. | El total cambia en el mismo momento, en los dos lados. |
| 3 | Llevar un objeto comprado, extraer y venderlo. | El punto naranja ya no está y se vende. |
| 4 | Entregar una misión con los objetos en la mochila. | Cuentan y se gastan de la mochila. |
| 5 | Tirar varios objetos junto a una puerta y pasar el ratón por encima de cada uno y de la puerta. | El contorno sigue al ratón; clic derecho coge ese objeto o abre la puerta. Nunca se queda trabado. |
| 6 | Clic derecho en tres objetos seguidos; mantener F entre varios; andar mientras recoges. | Los coge uno tras otro. |
| 7 | Clic derecho sobre un objeto y mantener; clic derecho sin nada debajo. | Lo primero no apunta; lo segundo sí. |
| 8 | Tocar un objeto en pantalla táctil. | Lo recoge. |
| 9 | Tirar un objeto raro y matar enemigos en una zona oscura. | Rayo con el color de la mejor rareza y luz alrededor; lo común no tiene. El del cuerpo se va al registrarlo. |
| 10 | Recorrer salas con botín suelto. | Tazas y discos en mesas, piezas y cajas en estanterías, chatarra en el suelo pegada a la pared. Nada delante de puertas. |
| 11 | Taller: receta con plano sin tenerlo. | Bloqueada y dice qué plano pide. |
| 12 | Inspeccionar un plano en expedición, luego en el Santuario, y otro repetido. | Pide extraerlo; se gasta y abre la receta; el repetido no se gasta. |
| 13 | Guardar, salir y continuar. | El plano aprendido y el punto naranja siguen. |

## Fases 151 a 156: salidas, llaves, sonido, módulos, caja fuerte y resultados

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Nivel 0: ir al Montacargas, buscar su generador y encenderlo. | «Sin corriente», chispas y ruido al encender; la salida queda abierta con su luz. |
| 2 | Compuerta sin material y con 2 Componentes y 4 Chatarra. | Primero avisa y suena a negado; luego los gasta y abre a los 12 s. |
| 3 | Ascensor viejo: llamarlo y aguantar. | Sirena; 4 grupos llegan desde fuera de la pantalla, ninguno aparece a la vista; a los 50 s se abre. |
| 4 | Nivel 1: Túnel antes y después de 5 minutos; Contrabandista con y sin 300 créditos. | Cuenta atrás en el cartel; se cobran los créditos una sola vez. |
| 5 | Encender o llamar una salida, cruzar el portal y volver. | Sigue como la dejaste. |
| 6 | Puerta con llave sin la llave, con ella en la mochila y con ella en la caja fuerte. | Dice qué llave pide; se gasta una y queda abierta. Un robot no la abre. |
| 7 | Entrar en las 4 salas cerradas. | 3 cajas mejores en cada una; se puede salir. |
| 8 | Disparar cada arma contra pared, robot y Skorn; recibir daño. | Cada arma suena distinta y los tres impactos también. Ninguno satura al disparar en automático. |
| 9 | Coger algo común y algo raro; soltar en el inventario, fabricar, curar, comprar, construir. | Cada acción suena; lo raro, más llamativo. |
| 10 | Santuario: taller y almacén sin construir nada; construir un módulo; F en su máquina. | Se ven las bases; la máquina aparece con chispas y luz; F abre el panel en ese módulo. Se puede andar entre ellas. |
| 11 | Construir Soporte vital y Servos. | Sube la integridad máxima, la carga y la velocidad. |
| 12 | Caja fuerte: construirla, meter un objeto, intentar un arma, salir y morir. | El arma no entra; el objeto sigue tras morir. |
| 13 | Extraer con botín. | Una pantalla: cuenta que sube, objetos, lo mejor, frase; F una vez la termina, otra vuelve. En el Santuario no sale nada más. |
| 14 | Morir con botín y con algo en la caja fuerte. | Misma pantalla en rojo con lo perdido y lo salvado. No se repite en el Santuario. |
| 15 | Morir o extraer sin nada; abandonar desde la pausa. | Frases sin huecos; al abandonar sale al llegar al Santuario. |
| 16 | Tab en expedición, pestaña Salidas, antes y después de ver una. | Solo dice dónde están las que has visto y el rumbo es el bueno. |
| 17 | Opciones: color y tamaño de la mira, marcas, rayos y resultados sin espera. Cerrar y abrir el juego. | Cambian al momento y se guardan. |
| 18 | Todo lo anterior en inglés. | Sin textos en español. |

## Fase 157 (revisión de errores)

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Apuntar con el SKD9 (mira telescópica) con cada color de mira de Opciones. | No sale ningún error; la mira usa ese color. |
| 2 | En el inventario, pulsar los dos botones del ratón a la vez sobre un objeto. | El objeto no se duplica. |

## Fases 158 a 161: calidades, desarmar, eventos y armas

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Mirar el mismo objeto en el alijo, la tienda, el suelo y la pantalla de resultados. | El mismo color en todas partes. |
| 2 | Tirar al suelo un objeto de cada calidad. | Gris: solo luz en el suelo. Los demás, un rayo cada vez mayor. |
| 3 | Santuario: construir el Banco de desguace (chatarrería) y pulsar F en él. | Lista de lo que se puede desarmar con lo que da. |
| 4 | Desarmar un arma cargada y con accesorios; desarmar algo Épico. | Vuelven balas y accesorios; lo Épico pide confirmar. |
| 5 | `ConfigGame.Debug.Evento` = `Pelea_Bandos` y seguir la flecha naranja. | Al acercarte, azules y rojos se disparan; se hieren entre ellos; si te acercas más, te atacan. |
| 6 | Dejar que se maten y registrar los cuerpos. | Tus bajas no suben; los cuerpos tienen botín. |
| 7 | En plena pelea, cruzar un portal y volver. | Siguen los vivos con su color. |
| 8 | El mismo truco con `Nido`, `Convoy`, `Suministros`, `Caceria`, `Jefe_Capataz` y `Jefe_Alfa`. | Aviso, flecha y lo suyo en un sitio accesible. |
| 9 | Vaciar `Debug.Evento` y entrar varias veces. | Entre 0 y 2 eventos, distintos cada vez. |
| 10 | Disparar las 20 armas nuevas. | La bala sale de la boca del cañón, el dibujo está en la mano y no al revés, cada una suena distinta. |
| 11 | Halcón y Behemot: apuntar. | Mira telescópica sin errores. |
| 12 | Armas de energía contra robots y muros. | Se ven sus proyectiles; Pulso, Arco y Mando Cero aturden; Nova explota. |
| 13 | Matar varios robots guardia y de asalto. | Llevan armas distintas y a veces las sueltan. |
| 14 | Todo lo anterior en inglés. | Sin textos en español. |

## Fases 162 a 164: filtro de tele, accesorios y reparto de mapas

| # | Qué hacer | Qué debe pasar |
|---|---|---|
| 1 | Jugar con el filtro de tele encendido, en el Santuario y en los dos niveles. | Se ve durante el juego, sin parpadeo y con el HUD limpio. |
| 2 | Pausar y reanudar varias veces; apagarlo y encenderlo en Opciones. | Igual en juego y en pausa; al apagarlo se va de los dos sitios. |
| 3 | Mirar los FPS con y sin filtro. | Sin bajada clara. |
| 4 | Equipar el Radar de pulso cerca de enemigos. | Dial arriba a la derecha con puntos rojos; suena y puede atraerlos. |
| 5 | Localizador de salidas y Detector de recursos. | Rombo verde con el nombre de la salida más cercana; cuadros y puntos para cajas y materiales. |
| 6 | Inyector de emergencia: bajar del 25 %. | Repara 30 una vez, corta la fuga y queda gastado hasta repararlo. |
| 7 | Suelas de goma y Guante de saqueo. | El medidor de ruido sube menos; registrar y recoger va más rápido. |
| 8 | Decodificador ante una puerta de llave, sin la llave. | Pide 4 Componentes, hace ruido y abre. |
| 9 | Ponerse las seis armaduras nuevas. | Comparar muestra sus cambios; Chaleco de carga sube la carga. |
| 10 | Matar varios robots guardia y de asalto. | A veces llevan casco, visor o piernas y los sueltan. |
| 11 | Entrar cuatro veces en cada nivel (`ConfigGame.Debug.Mapa = 1`). | Las salidas cambian de sitio y nunca están juntas; la consola escribe la semilla y no dice `[Reparto] ...: no se llega`. |
| 12 | Poner `ConfigGame.Debug.Semilla = 7` y entrar dos veces. | Mismo mapa: entrada, salidas, cajas y puntos de interés. Volver a 0 al acabar. |
| 13 | Ir a un punto de interés (estanterías, árboles, columnas en un claro). | Sus muebles chocan, tapan la luz y las balas, y la caja se abre. |
| 14 | Dejar que un enemigo te persiga alrededor de uno. | Lo rodea; no lo atraviesa. |
| 15 | Nivel 0: encender el interruptor del Montacargas. | Está lejos de la salida pero no en la otra punta; da corriente. |
| 16 | Cruzar un portal y volver. | Salidas, cajas, muebles y enemigos vivos siguen donde estaban. |
| 17 | Mirar cómo carga un nivel. | Sin parón ni salidas que cambian de sitio a la vista. |

## Fases 290 a 292: estructuras, grupos y altura (unos 20 minutos)

Los tres mapas de demostración, pestaña Pruebas. Cierra GDevelop antes de actualizar la carpeta.

| # | Qué hacer | Qué debe pasar | Resultado |
|---|---|---|---|
| 1 | Recorre los tres mapas. | Las salas se reconocen (dormitorio, armería, servidores, pasillo de tuberías). | |
| 2 | Registra estanterías, vitrinas y armeros. | Se abren, con botín acorde, y alguna está saqueada. | |
| 3 | Dispara por encima de camas, mesas y barandillas. | Se ve y se dispara por encima; no se atraviesan andando. | |
| 4 | Sube a la loma del Páramo y a la pasarela del Búnker (planos 2 y 3). | Solo se sube por rampas y escaleras. | |
| 5 | Que te persigan hasta arriba desde varios lados. | Suben por la rampa; ninguno se queda clavado. | |
| 6 | Observa las patrullas sin que te vean. | Andan su ronda en grupo. | |
| 7 | Dos expediciones con semillas distintas. | Cambian los grupos, y no todos los sitios buenos tienen guardia. | |
| 8 | Perfilador en los tres. | Apunta FPS y carga. | |
