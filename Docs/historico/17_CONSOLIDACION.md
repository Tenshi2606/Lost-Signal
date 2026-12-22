# 17 — Consolidación: diagnóstico y plan (19-dic-2026, aprobado con precisiones)

Base revisada: `main` en e1a2d82 (fase 68). Leyenda: **[H]** hecho comprobado en el JSON/JS · **[Hi]** hipótesis · **[NV]** no verificable sin el motor.

## Diagnóstico por bloque

### A — Búsqueda individual de botín
- **Estado (fase 70):** implementado y probado solo por simulación (`sim.js`); pendiente de probar en GDevelop (`Docs/12`, tabla fase 70). Ver `Docs/10`.
- [H] Hoy hay **una cuenta atrás por caja/cuerpo** (`Contenedores.<Tipo>.Busqueda`: Caja 2,5 s, CajaArmas 4, CajaRica 6, Cuerpo 3) con lupa en el mundo; moverse, disparar o recibir daño la corta (el progreso se guarda en `Cajas[Id].Progreso`). Al acabar se abre el panel con **todo revelado**.
- [H] El botín se tira una vez y vive en `Expedicion.Mapas.<Mapa>.Cajas[Id].Contenido` (lsMapa): sobrevive a portales, se borra al acabar la expedición. Santuario: se abre al momento.
- [H] **Abrir el panel pausa el juego** (escala de tiempo 0, `EstadosGame.Pausa`). Con el panel abierto no puedes moverte ni recibir daño.
- [H] La recogida del suelo (fase 65) es otra cosa: `lsInv.tiempoRecogida` (Base + celdas + rareza, Min/Max) en el mundo.
- **Aprobado (19-dic, ADR-037):** el panel de saqueo (caja, cuerpo) **no pausa el mundo** en expedición. Tab (mochila/equipo) y el Santuario siguen como hoy.
- Cada objeto del contenido lleva `Busqueda` (segundos que faltan; sin campo = revelado). Se busca **un objeto a la vez**, en orden de la cuadrícula (fila y luego columna); al revelarse uno empieza solo el siguiente. Solo avanza con el panel abierto y con tiempo de juego real (el mundo sigue).
- Se quita la cuenta atrás de la caja en el mundo (lupa): F abre el panel directamente; `Contenedores.<Tipo>.Busqueda` deja de usarse (se queda en los datos sin efecto hasta limpiarlo con su referencia mapeada).
- Interfaz: desconocido = casilla gris con «?» (sin icono, nombre ni ficha); en búsqueda = la misma casilla con barra/cuenta atrás; descubierto = icono normal; recogido = sale de la caja. Un desconocido no se arrastra, no se mueve con clic derecho/doble toque y su ficha no dice nada.
- Tiempo por datos, con **la misma función** que la recogida del suelo pero otra config (dos operaciones distintas que comparten fórmula): `Config.Saqueo.Revelar {Base, PorCelda, PorRareza, PorValor, Categoria{Tipo: x}, Min, Max}`; `Items.<Id>.TiempoBusqueda` lo fuerza. La recogida del suelo (`Config.Saqueo.Recogida`, `lsRecogida`) no cambia.
- Política:
  - Cerrar el panel (Esc/Tab/F) = la búsqueda se para; cada objeto guarda su progreso; reabrir = sigue por el mismo objeto. Mismo contenido, sin duplicados.
  - Mi propuesta de lo que **cierra el panel solo** (con el mundo en marcha): moverte, rodar, recibir daño, alejarte del objetivo o que desaparezca. Mientras está abierto no se dispara (el ratón es de la interfaz).
  - Portales: se conserva (lsMapa). Fin de expedición: se borra (como hoy). Lo que el jugador mete en la caja = revelado. Cajas ya abiertas de partidas en curso = reveladas (sin campo).
  - Santuario: sin búsqueda (alijo y terminal se abren revelados).
- Riesgo técnico: Sis_Inventario asume pausa (escala de tiempo 0, `EstadosGame.Pausa`, cámara). Hay que separar «panel de saqueo» de «inventario con pausa» sin romper Tab ni las tiendas.

### B — Peso y carga
- **Estado (fase 73):** implementado y probado solo por simulación; pendiente de GDevelop (`Docs/12`, tabla fase 73). Sin HUD en juego (ver `Docs/10`).
- [H] `Items.<Id>.Peso` existe en 5 objetos y está marcado «reservado sin efecto». No hay peso máximo ni indicador.
- [H] `lsStats` ya agrega capas (equipo, módulos, temporal). Es el sitio único para `CargaMax`.
- Propuesta: `Peso` por objeto con valor por defecto por Tipo (`Config.Peso.PorTipo`); `lsInv.peso(raiz)` = mochila + equipo × cantidad. `CargaMax` = atributo de `lsStats` (Base 30; mochilas/complementos/módulos lo suben con `Mod`/`Efectos`). Curva por puntos en datos (`Config.Peso.Curva`: p. ej. 0–75 % sin efecto, 100 % → x0,85 andar, 150 % → x0,6, mínimo x0,5) que multiplica **una vez** VelocidadAndar y EnergiaDrenaje desde la capa temporal de lsStats; el coste de rodar en combate se multiplica en `lsMovimiento.coste`. Recoger por encima del máximo: **se permite** (la cuadrícula es el límite duro; el peso solo penaliza). HUD «18.5 / 30 kg» con barra y color.
- **Aprobado:** la cuadrícula es el límite físico; el peso solo penaliza. Un solo cálculo (`lsInv.peso` + `CargaMax` en `lsStats`) y el multiplicador se aplica una vez por atributo. La curva tiene un mínimo en datos (p. ej. x0,5): nunca deja al jugador inmóvil.

### C — Rodar y energía ✅ PR #46
- [H] Coste fijo de 30 siempre. Ya hay una sola detección de combate (`lsCombate` → `Expedicion.Combate.Activo`). Hecho: gratis fuera de combate y en el Santuario, 30 en combate.

### D — Comercio con casillas de trato
- **Hecho (fase 83):** ver `Docs/10` fase 83. Casillas Comprar/Vender, lista protegida, `lsComercio.trato` atómico. Sin categorías de tienda.
- [H] Hoy la tienda es el panel derecho del inventario: arrastrar = comprar/vender **al momento** (`lsComercio.precioVenta`, `pagar`, stock clonado). Precios: venta = `Valor × FactorCompra` del vendedor; compra = `Vende[].Precio` (+ `Coste` en material).
- Propuesta: dos zonas de trato (Comprar / Vender) dentro del mismo panel; arrastrar mete en la zona (no paga); total central; botón «Hacer trato». `lsComercio.trato(id, compra, venta)` atómico: simula sobre copias (créditos, stock, sitio en mochila con `L.meter`, objetos aún válidos, precio recalculado) y solo entonces aplica; si algo falla, no cambia nada y dice qué. Lo puesto a vender vuelve a la mochila al cerrar. **Aprobado:** lo puesto a vender **sale de la mochila a una lista protegida** del trato (no se puede tirar ni usar); cerrar sin trato, cambiar de escena o fallar el trato lo **devuelve a la mochila** (y si no cabe, al alijo; nunca se pierde). Atómico: o se aplica todo (dinero, objetos, stock) o nada. Categorías: `Vendedores.<Id>.Categorias` (lista de claves) + un mapa central `Config.Comercio.Categorias` (Tipo/Parte → categoría), pestañas como en el almacén. Sin datos duplicados de objetos.

### E — Kit inicial
- **Hecho (fase 75):** ver `Docs/10` fase 75. Opción `Kit` en el Encargado, `Config.KitBasico {Objetos, Condiciones}`, `Perfil.Kit`; sin entrega automática al cargar.
- [H] Ya existe `lsInv.kitBasico` (`Config.KitBasico`: pistola + 36 de 9 mm) y se da **solo** al cargar y al salir de expedición si no tienes ningún arma.
- Propuesta: perfil nuevo sin equipo; el kit lo da un NPC (opción «Pedir kit» del diálogo, fase 64, en el Encargado) solo si **no tienes ningún arma en equipo, mochila ni alijo** (= kit perdido). `Config.KitBasico` pasa a lista de objetos (pistola, munición, curación, mochila básica). `Perfil.Kit {Entregas, UltimaExpedicion}`; regla extra opcional por datos: como mucho uno por expedición hecha. Se quitan las entregas automáticas.
- **Aprobado:** el arma guardada en el alijo **no** cuenta como kit perdido: se comprueba equipo, mochila y alijo (y lo puesto a vender, si D ya existe). Sin kits duplicados (`Perfil.Kit` registra entregas). Objetos y condiciones por datos (`Config.KitBasico.Objetos`, `Config.KitBasico.Condiciones`).

### F — Objetos del suelo con su sprite
- **Hecho (fase 77):** `lsInv.soltar`, animaciones de `UI_Inv_Icono` copiadas a `ItemRecolectable`, `Config.Suelo.Tam`. Ver `Docs/10` fase 77.
- [H] `ItemRecolectable` tiene una sola animación (`key.png`). Se crea en 2 sitios (tirar en Sis_Inventario, restaurar en Sis_Expedicion). Ya guarda ItemId, Cantidad, Cargador, Durabilidad y persiste entre mapas.
- [H] Los iconos del inventario son animaciones de `UI_Inv_Icono` con el nombre de `Items.<Id>.Icono` (7 de 46 objetos lo tienen).
- Propuesta: `ItemRecolectable` recibe las mismas animaciones que `UI_Inv_Icono` + `Idle` (key.png = placeholder). Una función `lsInv.soltar(scene, e, x, y)` crea, rellena variables y pone la animación `Icono` si existe (si no, `Idle`). Sprite definitivo = añadir la animación con ese nombre; sin tocar lógica.

### G — Menús de configuración (parpadeo)
- **Hecho (fase 79):** eventos de sincronización en `Click.Destino`. Ver `Docs/10` fase 79.
- [H] Los controles (sliders, toggles, textos) se crean al empezar la escena desde los diseños `UI_Menu_Audio/Pantalla` con valores del editor. Sus valores reales solo se ponen con `MenuMostrado = "SonidoOpciones"` + Trigger once, y los textos («Master 100») solo mientras ese menú está mostrado.
- [H] El fundido de entrada (`SonidoButtons`/`VideoButtons` a 255) empieza con `Click.Destino`, en otro punto del flujo. [Hi] Causa: durante el fundido se ven los valores del editor hasta que `MenuMostrado` cambia y corre el Trigger once.
- Propuesta: un único evento «Sincronizar controles con ConfigGame» justo después de cargar la config (inicio de escena) y al pedir abrir el panel (`Click.Destino`), que pone sliders, toggles y textos; el «Inicializar al abrir» se quita. [NV] Hay que verlo en el motor (orden real de fotogramas).

### H — Instalaciones visibles por módulo
- **Hecho (fase 80):** `Niveles[n].Instalaciones`, objeto `Instalacion`, `lsModulos.sincroniza`. Ver `Docs/10` fase 80.
- [H] `DatosGame.Modulos` (7, niveles con coste, requisitos, efectos) y `Perfil.Santuario.Modulos.<Id>.Nivel`. En Santuario solo hay una `MesaTrabajo` fija; nada aparece al comprar.
- Propuesta: `Niveles[n].Instalaciones [{Objeto, Animacion, X, Y, Id}]` en datos; al iniciar el Santuario (y al comprar) se crean las del nivel actual (y las de niveles anteriores que no estén en `Sustituye`). Objeto nuevo `Instalacion` con placeholders. Se derivan siempre del nivel guardado: sin estado propio, sin duplicados (se borran y recrean). La `MesaTrabajo` actual se queda siempre (fabricación básica); Taller 1/2 añade estaciones visibles.
- **Aprobado:** se reconstruyen siempre desde `Perfil.Santuario.Modulos` (borrar las instalaciones y crear las que tocan), así no se duplican al entrar y salir. Posición, animación, escala y `Sustituye` (qué instalación de un nivel anterior quita) por datos.

### I — Última posición en el Santuario
- **Hecho (fase 78):** ver `Docs/10` fase 78. `Perfil.Posicion.Guardada`, grupo «Posicion del Santuario» en Santuario.
- [H] `Perfil.Posicion` **se guarda** (Santuario la copia mientras te mueves) y se carga, pero **nunca se aplica** al Player: siempre apareces en 832,1152.
- [H] El perfil solo se escribe al cerrar el inventario en el Santuario y al empezar/acabar expedición: si cierras el juego tras andar, la posición se pierde.
- Propuesta: al cargar el Santuario, poner al Player en `Perfil.Posicion` si está dentro del mapa y no choca con la capa `Colisiones` [NV: API del tilemap a verificar]; si no, el punto de la escena. Guardar al pararse (con mínimo de 10 s entre guardados) y al ir al menú. Solo Santuario escribe la posición (las expediciones no).

## Centralización (sección 3)
Sin refactor masivo; cada bloque une lo que toca:
- Tiempos de saqueo: una fórmula en `lsInv` para recogida y revelado (dos configs).
- Crear objetos en el suelo: `lsInv.soltar` (hoy 2 copias).
- Peso: `lsInv.peso` + `CargaMax` en `lsStats` (un solo cálculo).
- Coste de movimiento: `lsMovimiento.coste` (hecho en C).
- Comercio: `lsComercio.trato` reutiliza `L.meter`/`L.nueva`; la tienda deja de tener su compra/venta propia.
- Config de menús: un solo evento de sincronización.
- Ya centralizados y se reutilizan: interacción (`FUENTES`), diálogos/servicios de NPC (`Config.NPC.Opciones`), estado de combate (`lsCombate`), persistencia (`Perfil` + `carga_aplicar`).

## Orden
C (hecho, PR #46) → A → B → E → F → D → I → G → H.
Cambios frente al orden pedido: C primero (una línea, sin dependencias); E y F antes que D porque D es el bloque más grande y E/F son pequeños; I y G son pequeños y no dependen de nada.

## Validación (aprobado)
- Ningún bloque se da por terminado solo porque pasen los scripts: lo que depende de GDevelop se prueba en el motor (`Docs/12`, una tabla por fase, con las pruebas pendientes marcadas).
- No se empieza un bloque nuevo hasta que el anterior esté fusionado y el usuario lo haya probado o haya dicho que sigamos.

Cada PR: `sim.js` (simulación sin motor) + `val/*.py` (estáticas) + tabla en `Docs/12` para GDevelop. Nada se da por terminado sin la prueba del motor.

## Centralización (fase 82, estado)
- Hecho: tiempos de saqueo/recogida (`lsInv`), `lsInv.soltar`, peso (`lsInv.peso` + `lsStats`), coste de movimiento (`lsMovimiento.coste`), sincronía del menú de opciones (un evento), animaciones (`lsAnim`).
- Hecho después: trato (`lsComercio.trato`, fase 83), animaciones de enemigos y muerte del jugador por `lsAnim` (fase 84), carpetas de objetos (fase 85).
- Pendiente: renombrar objetos (no se hizo, riesgo alto); categorías de tienda.
