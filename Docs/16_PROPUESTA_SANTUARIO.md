# 16 — Plan técnico: Santuario, almacén, fabricación, expediciones y estadísticas del jugador

> **Estado: decisiones D1–D12 resueltas por el usuario (19-dic-2026). Plan técnico definitivo pendiente de aprobación. Nada implementado: el JSON y el gameplay no cambian en este documento.**
> No sustituye a `CLAUDE.md`, `Docs/08` (roadmap técnico) ni `Docs/14` (alcance alfa). Al aprobarse: las ADR de §B pasan a `Docs/07` y los bloques de §E a `Docs/08` (bloque S0).
> Etiquetas: **[H]** hecho comprobado en el repo · **[Hip]** hipótesis · **[NV]** no verificable estáticamente (probar en GDevelop).
> Principio: **un solo estado, un solo inventario, contenido = datos.** Se reutiliza `lsInv`, `lsComercio`, `lsProgreso`, `lsMapa`, `lsRobot` y el panel de lista del inventario.

---

## A. Decisiones consolidadas

| # | Decisión aprobada | Consecuencia principal |
|---|---|---|
| D1 | Los módulos **sustituyen** a las mejoras sueltas; `lsProgreso` queda como fachada de compatibilidad | §C.1: las `Mejora_*` dejan de venderse pero siguen definidas; partidas y `Requiere` antiguos siguen funcionando |
| D2 | Máximo de niveles por datos; catálogo inicial de 1–3 | `Modulos.<Id>.Niveles` = lista; sin tope en código |
| D3 | Una cuadrícula de almacén con cupos por categoría | `Perfil.Alijo` no cambia de formato |
| D4 | General = capacidad restante | `cupo(General) = total − Σ cupo(otras)` |
| D5 | Las 2 cajas del Santuario dejan de ser almacenes; su contenido pasa al almacén central sin pérdida | migración idempotente (§C.3); las instancias se quitan **en un PR posterior**, tras verificar |
| D6 | La munición pertenece a la categoría **Armas** de fabricación | solo afecta a `Recetas.<Id>.Categoria`; en el almacén Munición sigue siendo categoría propia |
| D7 | Reparación de chalecos = servicio de pago del Mecánico | se retira la reparación automática del Santuario (§C.5) |
| D8 | Agacharse y sigilo son **una sola postura** | la postura es el "paso lento" actual (`Input.Sigilo`, tecla `c`); sin entrada nueva |
| D9 | Rodar sin invulnerabilidad; configurable | `Config.Jugador.RodarInmune = 0` |
| D10 | Índice de mapas generado desde el JSON y validado | script + `val/mapa.py` falla si está desactualizado |
| D11 | Espacio = rodar; C = agacharse | `ConfigGame.Input.Rodar = "Space"` (hoy libre [H]); C ya es la tecla de sigilo [H] |
| D12 | Efectos temporales en `lsStats` después de S1 | entran con S2 (§C.6: el factor "tratando" se queda donde está en S1) |

---

## B. ADR necesarias (se redactan en `Docs/07` en S0, estado *propuesta* → aprobación)

| ADR | Tema | Cubre | Bloque |
|---|---|---|---|
| **ADR-030** | `lsStats`: cálculo central de atributos por capas y contrato de proveedores | D12, condición 3 y 4 | S1 |
| **ADR-031** | Almacén único con cupos por categoría y migración de las cajas del Santuario | D3, D4, D5, condición 2 | S3 |
| **ADR-032** | Módulos del Santuario con niveles; sustituyen a las mejoras; `lsProgreso` como fachada | D1, D2 | S4 |
| **ADR-033** | Servicios del Santuario por datos (reparación de pago, panel común) | D7, §7 | S5 / S7 |
| **ADR-034** | Índice de mapas generado (amplía ADR-021: tras editar un mapa en GDevelop hay que regenerar) | D10 | S6 |
| **ADR-035** | Movimiento: postura agachado = sigilo, rodar con el pipeline de colisión propio, estado de combate | D8, D9, D11, condición 5 | S2 |

Sin ADR (rutina): categorías de recetas, nuevos textos, catálogo de módulos y balance.

---

## C. Consecuencias sobre los sistemas actuales (revisión obligatoria antes de implementar)

### C.1 Mejoras → módulos (D1)
- **Hoy [H]:** `Perfil.Progreso.Mejoras {ItemId:1}`; requisitos por id de mejora en `Mapas.Mina.Requiere` (`Mejora_AccesoMina`), `Vende[].Requiere` (`Mejora_LicenciaArmero`), `Misiones.Mis_Mina.Requiere` y el contrato de `Recetas.Requiere`. Efectos `AlijoFilas`, `Descuento`, `ExtraccionRapida` leídos por `lsProgreso.valor/filasAlijo/descuento/extraccionRapida`.
- **Plan:** cada nivel de módulo declara qué mejora antigua sustituye: `Niveles[n].Sustituye: ["Mejora_Alijo1"]`.
  - Carga: `nivel(mod) = max(nivel guardado, nivel que sustituye a una mejora poseída)` → idempotente (es un `max`), no borra `Perfil.Progreso.Mejoras`.
  - `lsProgreso.tiene(id)`: acepta un id de mejora antigua (verdadero si la posee **o** si un módulo instalado la sustituye) o `"Modulo:Nivel"`. Así `Requiere` antiguos y nuevos conviven sin tocar datos de mapas, ventas ni misiones.
  - **Efectos solo desde módulos**: `lsProgreso.valor(efecto)` suma los `Efectos` de los niveles instalados y **deja de sumar** los de las mejoras (si no, Alijo I contaría dos veces). La mejora poseída aporta solo a través del nivel que la sustituye.
  - El Ingeniero deja de vender `Mejora_*` (se quitan de `Vende`); los `Items` se conservan (los referencian partidas guardadas).
- **Riesgo:** doble conteo o pérdida de un efecto ya comprado → prueba en `sim.js`: perfil con las 6 mejoras antiguas da los mismos valores de efecto antes y después.

### C.2 `lsModulos` debe existir en todos los mapas
- Los efectos `Stat` del Reactor se aplican **en la expedición**. `Sis_Comercio` solo está en el Santuario [H], así que `lsModulos` se crea en **`Sis_Objetos`** (presente en todas las escenas [H], ya crea `lsInv`/`lsProgreso`/`lsMisiones`). La compra y el panel sí viven en `Sis_Comercio`.

### C.3 Migración de las cajas del Santuario (D5, condición 2)
- **Hoy [H]:** 2 instancias `Contenedor` en `Santuario` (`Id` `Prueba_1`, `Prueba_2`, `Tipo` `Prueba`) persistidas en `Perfil.Contenedores[Id]` y cargadas en `Sis_Guardado_Carga`. Política existente: lo que no cabe → `Perfil.Excedente` (se guarda y se reintenta en cada carga) [H].
- **Algoritmo** (en `carga_aplicar`, al cargar el Santuario, tras cargar alijo y excedente):
  1. Si `Perfil.Migraciones.CajasSantuario == 1` → nada.
  2. Para cada id de `DatosGame.Config.Almacen.MigrarCajas` (`["Prueba_1","Prueba_2"]`): sobre **copias** JS, mover cada entrada con `lsInv.meter(Alijo, e)` **sin aplicar cupos** (la migración nunca rechaza); el resto (`r > 0`) va a la copia de `Excedente`. Se conservan `uid` y `Estado`.
  3. **Comprobación:** unidades por `ItemId` antes (alijo + excedente + cajas) == después (alijo + excedente). Si no cuadra: no se escribe nada, se registra en consola y se reintenta en la próxima carga.
  4. Si cuadra: se escriben alijo y excedente, se vacían las cajas y se pone `Migraciones.CajasSantuario = 1`.
- **Idempotente:** con la marca, no hace nada; sin la marca y con cajas vacías, tampoco. Como solo `Sis_Guardado` escribe el disco (a petición), si el juego se cierra antes de guardar, el guardado viejo conserva las cajas y la migración se repite entera.
- **Las instancias no se borran en S3.** En S3 dejan de abrirse como almacén (si se interactúa, abren el almacén central). Se quitan del mapa y de `Perfil.Contenedores` en **S3b**, tras confirmar en GDevelop con un guardado real que todo llegó.
- `Contenedores.Prueba` y `TablasLoot.Prueba` se revisan en S3b (mapear referencias antes de borrar, regla 4 de `CLAUDE.md`).

### C.4 Cupos del almacén (D3, D4)
- Total de celdas = `Alijo.Ancho × (Alijo.Alto + filas de módulos)`. Categoría de un objeto = `Config.Almacen.Categorias` por `Tipo` (+ `Items.<Id>.Categoria` opcional para excepciones). Categorías: Armas, Municion, Medicina, Materiales, General.
- Entra un objeto si `usado(cat) + Ancho×Alto ≤ cupo(cat)`. `cupo(General) = total − Σ cupo(otras)`. No hay desbordamiento entre categorías.
- **Una sola comprobación** `lsInv.admite(lista, item)` usada por `lsInv.meter` (con lista Alijo) **y** por el soltar con ratón de `Sis_Inventario` (si no, el arrastre se salta los cupos).
- Lo que ya excede un cupo se queda (solo se bloquean entradas). La fabricación y las recompensas que no caben por cupo van a `Excedente` (existente).
- `val/datos.py`: falla si `Σ cupos base > total base`.
- **Riesgo:** `Config.Progreso.AlijoFilasMax = 3` existe por el tamaño de pantalla [H]: los cupos crecen, pero el total visible está limitado. Si hace falta más, es una decisión de UI (scroll) fuera de este plan.

### C.5 Reparación de pago (D7)
- **Hoy [H]:** `salud.js` repara al máximo el chaleco **equipado** al estar en el Santuario (`if (A && A.dur < A.max) … setNumber(A.max)`).
- **Plan:** quitar esa línea; el Mecánico añade a su lista filas "Reparar <chaleco>" para cada pieza con `DurabilidadMax` dañada (equipada, mochila o alijo). Precio `ceil((max − dur) × Config.Reparacion.CreditosPorPunto)` + material opcional (`Config.Reparacion.Material`). Las filas se añaden a la tienda existente (sin pestañas ni panel nuevo).
- **Consecuencia jugable:** un chaleco gastado ya no se repara gratis; actualizar `Docs/12` fila 4.
- Sin durabilidad de armas (fuera de alcance).

### C.6 Estadísticas: comportamiento actual que S1 debe reproducir exactamente (condición 4)
- **Hoy [H]:**
  - `salud.js`: `VelocidadActual = VelocidadBase(160) × (chaleco.Velocidad o 1) × lsRobot.modulos(raiz).vel × (Curacion.Usando ? FactorMovTratando : 1)`.
  - Eventos de `Sis_Jugador_Control`: velocidad final = `VelocidadActual × MultiplicadorVelocidad` (1; 1,6 corriendo; 0,5 en sigilo), con `Aceleracion 15`, `Friccion 12`, `Tasa 15`; movimiento con `SetX/SetY` y `SeparateFromObjects` contra `Colisiones`, `Solidos` y `Enemys`.
  - Stamina: máx 100, drena 20/s corriendo (siempre), regenera 20/s tras 1,2 s, se bloquea al agotarse hasta 25.
  - Ninguna escena sobrescribe variables del `Player` en su instancia [H].
- **S1:** esos números pasan a `DatosGame.Config.Jugador.Base` con **los mismos valores**; `lsStats` los calcula y escribe en las mismas variables del `Player` (espejo). Los eventos de movimiento y stamina **no cambian**. `FactorMovTratando` sigue aplicándose en `salud.js` en S1 (D12) y pasa a la capa temporal en S2.

### C.7 Rodar y agacharse (D8, D9, D11, condición 5)
- **Agacharse = sigilo actual** [H]: `Input.Sigilo` (C) pone `Movimiento.Sigilo = 1` y multiplicador 0,5; ruido `Config.Ruido.Sigilo` 10. S2 solo lo pasa por `lsStats` (`FactorAgachado`) y añade que mientras rueda o corre no se puede agachar (ya existe "correr cancela sigilo" [H]). Sin cambio de visión enemiga (no pedido). Sin sprite nuevo.
- **Rodar** usa el **mismo pipeline de movimiento** (no un Tween): durante `RodarDuracion`, `Movimiento.VelocidadX/Y = dirección × RodarVelocidad` y se aplican los mismos `SetX/SetY` + `SeparateFromObjects` (Colisiones, Solidos, Enemys).
  - Dirección: la de movimiento; quieto → hacia `Input.ApuntarX/Y`.
  - **Túnel:** a `minFPS 20`, el paso por fotograma es `RodarVelocidad / 20`; debe ser < 32 px (celda de colisión) → `RodarVelocidad ≤ 600`. `val/datos.py` lo comprueba [Hip: el grosor mínimo de muro es 32 px; verificar en los mapas].
  - **Estado** `Player.Rodar {Activo, Tiempo, Recuperacion}`. Bloquea: disparar, recargar, cambiar de arma, interactuar, usar uso rápido, correr y agacharse. Cancela un tratamiento en curso sin gastarlo (patrón actual de "cortar no gasta" [H]). No se puede iniciar con energía < `CosteRodar`, en recuperación, con el inventario abierto (pausa) o muerto.
  - Sin invulnerabilidad (`RodarInmune = 0`); si se activa, el daño pendiente se descarta en `supervivencia.js` mientras `Rodar.Activo` (único punto de entrada de daño [H]).
  - Animación: se reutiliza la de correr o la actual [NV]; una animación propia es arte del usuario, no requisito.
  - Táctil: botón `Rodar` en `Config.Tactil.Botones` (regla de entrada existente).
- **Validación real en GDevelop obligatoria** (§F, S2): esquinas, pasillos de 1 celda, contra enemigos, a 20 FPS forzados.

### C.8 Centro de expediciones (D10)
- **Hoy [H]:** selector con `Hub.Mapas` (8 usos), `UI_Mapa_Imagen`, `UI_Mapa_Nombre/Estado`, botones; `Mapas.<Id>` sin descripción ni peligro. El motor no puede leer instancias de una escena no cargada [Hip, NV].
- **Plan:** `Herramientas/indice_mapas.py` lee el JSON (GDevelop cerrado) y escribe `DatosGame.Mapas.<Id>.Ficha` = `{Enemigos[], Jefes[], Botin[], Zonas[], Extracciones[], Portales[], Firma}`; `Firma` = hash de las instancias relevantes. `val/mapa.py` recalcula la firma y **falla** si no coincide. Presentación nueva (no derivable) en `Mapas.<Id>`: `Peligro`, `Imagen`; `Nombre`/`Descripcion` en `DatosGame.Textos.Mapas.<Id>` (traducibles).
- **Consecuencia de flujo (ADR-034):** tras editar un mapa en GDevelop hay que cerrar el editor y ejecutar el script; los validadores lo recuerdan.

---

## 1. Diseño funcional del Santuario

Cinco áreas fijas en `Santuario`, cada una con un punto físico que abre **el mismo panel de lista** (§7):

| Área | Contenido | Punto físico | Hoy |
|---|---|---|---|
| Almacenamiento | almacén central (§2) | terminal `TerminalAlmacen` + `Tab` | alijo + 2 cajas |
| Fabricación y mantenimiento | mesas por estación (§3), reparación (Mecánico) | `MesaTrabajo` con `Id` | 1 mesa |
| Módulos y mejoras | instalaciones (§4) | Ingeniero | mejoras sueltas |
| NPCs y servicios | vendedores, Encargado, Mecánico | `Vendedor` | sí |
| Centro de expediciones | selección y preparación (§5) | `TV_MapaSelector` | selector simple |

Gestión (fabricar, módulos, reparar, cupos) **solo en el Santuario**. Cada módulo instalado se ve en su posición fija: instancia `ModuloSlot` con `Id` = slot, visible si su nivel ≥ 1 (mismo patrón que `Vendedor.Id` / `MesaTrabajo.Id`). Sin construcción ni colocación manual; no se tocan los sprites del robot.

## 2. Almacén
Una lista (`Perfil.Alijo`), dos puertas (terminal y `Tab`) que llaman a la misma apertura del inventario; cupos por categoría según §C.4; migración según §C.3. UI: pestañas por categoría que **filtran** la misma cuadrícula + contador `usado/cupo`. La fabricación consume del almacén y luego de la mochila (ya existe [H]); se añade la guarda "solo en `Santuario`".

## 3. Fabricación y reparación
```
DatosGame.Recetas.<Id> = { Resultado, Cantidad, Coste {ItemId:n, Creditos:n}, Banco,
                           Categoria: Medicina|Armas|Reparacion|Consumibles|Componentes,   // nuevo; munición = Armas (D6)
                           Requiere: ["Taller:1", "Mejora_X"] }                             // ahora sí comprobado
DatosGame.Mesas.<Id>   = { Nombre, Categorias: [...] }                                       // pestañas de la estación
```
- Estaciones: `Fabricador` (Consumibles, Componentes), `Taller` (Armas, Reparacion), `Laboratorio` (Medicina). Una estación aparece al instalar su módulo.
- Receta con `Requiere` sin cumplir: visible y bloqueada con el motivo (patrón "Falta: …" [H]).
- Implementación: `lsComercio.filasMesa(banco, categoria)` filtra; sin UI nueva.
- Reparación ≠ fabricación: §C.5. Sin durabilidad de armas.

## 4. Módulos y mejoras
```
DatosGame.Modulos.<Id> = { Nombre, Descripcion, Slot, Categoria,
  Niveles: [ { Coste {Creditos, ItemId:n}, Requiere [...], Efectos {...}, Sustituye [Mejora_*] } ] }
Perfil.Santuario.Modulos.<Id> = { Nivel }          // 0 o ausente = no instalado; aditivo (Perfil.Version 3)
```
- Estado derivado: Bloqueado → Disponible → Instalado n → Máximo.
- Efectos admitidos (lista cerrada; ampliar = código): `Stat.<Atributo>{Suma|Mult}`, `AlmacenCupo.<Cat>`, `AlijoFilas`, `Descuento`, `ExtraccionRapida`, `Estacion`, `MisionesMax`. Los desbloqueos de mapas/ventas usan `Requiere: ["Modulo:n"]`.
- Catálogo inicial (datos, balance aparte):

| Módulo | Niveles | Sustituye |
|---|---|---|
| Almacén central | N1 +2 filas, N2 +1 fila | Mejora_Alijo1, Mejora_Alijo2 |
| Armería | N1 cupo Armas; N2 desbloquea ventas | Mejora_LicenciaArmero (N1) |
| Depósito de munición | N1–2 cupo Municion | — |
| Depósito médico | N1–2 cupo Medicina | — |
| Taller | N1 estación Taller; N2 recetas de piezas | — |
| Laboratorio | N1 estación Laboratorio | — |
| Reactor | N1–3 `Stat.EnergiaMax`, `Stat.EnergiaRegen` | — |
| Comunicaciones | N1 Descuento; N2 ExtraccionRapida; N3 acceso a la Mina | Mejora_Descuento, Mejora_Extractor, Mejora_AccesoMina |

## 5. Centro de expediciones
Panel de lista común: mapas a la izquierda (peligro, candado), ficha a la derecha (imagen, texto, peligro, enemigos, botín, zonas, extracciones, jefes con su probabilidad, requisitos que faltan, misiones activas del mapa), botones **Preparar equipo** (abre el inventario existente y vuelve) y **Partir**. Datos: §C.8. Imágenes: arte del usuario; provisional `Placeholder Selector mapas.png`.

## 6. Estadísticas y movimiento

### 6.1 `lsStats` (ADR-030)
```
valor(a) = clamp( (Base[a] + ΣSuma[a]) × ΠMult[a], Min[a], Max[a] )
```
- **Contrato de proveedores:** función pura `(game, raiz) → { Suma:{a:n}, Mult:{a:x} }`. No escriben estado ni llaman a `lsStats`.
  - Base: `DatosGame.Config.Jugador.Base` (datos).
  - Equipo: `lsRobot.stats(raiz)` (nueva, envuelve `modulos()` y el chaleco; `lsRobot` no cambia su lógica).
  - Santuario: `lsModulos.stats()` (S4).
  - Temporal: `Expedicion.Efectos` / tratando (S2, D12).
- **Dependencias en un solo sentido:** `lsStats → proveedores`. Nadie llama a `lsStats` salvo los consumidores (Sis_Jugador escribe espejos; HUD y panel de estadísticas leen `resumen`).
- Recalcula al empezar la escena y cuando cambia el equipo, un módulo o un efecto (marca "sucio"), no cada fotograma. `resumen(a)` devuelve el desglose por capa.
- Integridad: sigue en `lsRobot.maxima` (la escriben `salud.js`/`supervivencia.js`, regla actual); en S4 el Reactor podrá aportar `Stat.IntegridadMax` vía `lsRobot.stats`, sin mover la escritura.

### 6.2 Reglas de movimiento (S2, parámetros en `Config.Jugador`)
| Acción | Tecla | Energía |
|---|---|---|
| Caminar | WASD | 0 |
| Correr | Shift | 0 fuera de combate; `CosteCorrerCombate`/s en combate |
| Rodar | Espacio | `CosteRodar` al empezar; `RodarRecuperacion` s |
| Agacharse/sigilo | C (mantener) | 0 |
| Apuntar/disparar | ratón | — |

### 6.3 Estado de combate (S2)
`lsCombate.tick(dt)` escribe `Expedicion.Combate {Activo, Amenazas, Salida}`:
- Amenaza = enemigo vivo con `IA.Estado ∈ Config.Combate.EstadosAmenaza` (por defecto `persigue`, `busca` [H]) **o** que te dañó en los últimos `VentanaAtaque` s (`Player.Dano.Fuente` [H]), y a menos de `DistMax` (tope, no causa).
- Entra con ≥ 1 amenaza o al recibir daño. Sale tras `TiempoSalida` s sin amenazas; cualquier amenaza reinicia el contador. Guardias que no te han visto no cuentan.

## 7. Interfaces
Un **panel de lista** (existente [H]: `lsInvUI.pedir`, filas `{id, titulo, lineas[], boton, ok, hacer()}`) + pestañas + panel de detalle opcional. Proveedores de filas: `lsComercio.stock` (mercaderes, + filas de reparación), `filasMesa` (fabricación), `lsModulos.filas` (módulos), `lsStats.resumen` (estadísticas), `lsMisiones` (misiones), ficha de mapas (expediciones). Servicio de cada NPC por datos (`Vendedores.<Id>` con `Vende`/`Misiones`/`Servicio`); sin interfaz por NPC. Textos en `DatosGame.Textos`; tema común en `Config.UI` (S7).

## 8. Dependencias (actualizadas)
```
Config.Jugador ─► lsStats ◄─ lsRobot.stats ◄─ Items (pieza, complemento)
                    ▲   ▲
  lsModulos.stats ──┘   └── temporales (S2: tratando, combate)
lsModulos (Sis_Objetos, todas las escenas) ─► Perfil.Santuario.Modulos
   ├─► lsProgreso (fachada: tiene/cumple/valor) ─► portales, Vende.Requiere, Misiones.Requiere, Recetas.Requiere
   ├─► lsInv.admite (cupos, filas) ─► almacén / arrastre en Sis_Inventario / fabricar / recompensas
   └─► estaciones ─► lsComercio.filasMesa
indice_mapas.py ─► Mapas.<Id>.Ficha ─► centro de expediciones ; val/mapa.py comprueba la firma
lsCombate ─► Expedicion.Combate ─► coste de correr (lsStats temporal) ; IA.Estado y Dano.Fuente ─► lsCombate
```
Orden de arranque (para `Docs/13`): Sis_Objetos: `lsInv` → `lsSonido` → `lsProgreso` → `lsMisiones` → **`lsModulos`**; Sis_Jugador: `lsRobot` → **`lsStats`**; Sis_Jugador_Mapa: **`lsCombate`**. `lsProgreso` usa `lsModulos` con guarda (se crea después en el mismo externo).

## 9. Estado actual
| Sistema | Estado |
|---|---|
| Alijo, inventario, equipo, mochila | Implementado (probado hasta fase 30; 31–45 sin probar en GDevelop) |
| Almacén con terminal único | Parcial (Tab sí; cajas aparte) |
| Cupos por categoría | Inexistente |
| Mesa y recetas | Implementado sin probar; sin categorías ni `Requiere` comprobado |
| Reparación de chalecos | Automática y gratis (a cambiar) |
| Módulos con nivel | Inexistente (mejoras sin nivel implementadas, sin probar) |
| Centro de expediciones | Parcial; ficha inexistente; UI pendiente de GDevelop |
| Atributos | Parcial (`lsRobot` + valores en el `Player`) |
| Caminar, correr, sigilo, disparar | Implementado (correr gasta siempre) |
| Rodar, estado de combate | Inexistente |
| Panel de lista | Implementado |

---

## E. Roadmap definitivo (un PR por bloque; no mezclar refactor, funcionalidad y balance)

Orden aprobado: **S0 → S1 → S3 → S4 → S5 → S6 → S2 → S7.**

| Bloque | Tipo | Contenido | Depende de |
|---|---|---|---|
| **S0** | docs | ADR-030..035 en `Docs/07`; `Docs/08` con S1–S7; `Docs/13` con el orden de arranque. **Prerrequisito del usuario:** probar fases 31–45 en GDevelop | aprobación |
| **S1** | refactor (sin cambio de juego) | `Config.Jugador.Base`, `lsStats` v1 (Base + Equipo), `lsRobot.stats`, espejos en `Player` | S0 |
| **S3** | funcionalidad | `Config.Almacen`, `lsInv.admite/usado/cupo`, pestañas, terminal = almacén, migración de cajas (sin borrar instancias) | S0 |
| **S3b** | limpieza | quitar instancias `Prueba_1/2` y datos sin referencias | S3 probado en GDevelop con guardado real |
| **S4** | funcionalidad | `Modulos`, `Perfil.Santuario`, `lsModulos`, fachada `lsProgreso`, panel del Ingeniero, `ModuloSlot`, efectos `Stat`/cupos/filas | S1, S3 |
| **S5** | funcionalidad | `Recetas.Categoria/Requiere`, estaciones por módulo, guarda de Santuario, reparación de pago (quitar la automática) | S4 |
| **S6** | funcionalidad + herramienta | `indice_mapas.py`, firma en `val/mapa.py`, textos/peligro/imagen, panel de expediciones, "Preparar equipo" | S4 (por `Requiere`) |
| **S2** | funcionalidad | `lsCombate`, capa temporal de `lsStats` (tratando, combate), coste de correr en combate, rodar, postura agachado, teclas y botón táctil | S1 (S4 para el Reactor) |
| **S7** | refactor de UI | tema `Config.UI`, mercader/módulos/estadísticas/misiones/expediciones en el mismo panel | S4–S6 |

## F. Criterios de aceptación y pruebas (tres niveles)

Siempre: **Estática** = `python3 -I Herramientas/val/{mapa,enemigos,librerias,datos}.py Lost_Signal_Extraction.json` + diff acotado. **Simulación** = `node Herramientas/val/sim.js Lost_Signal_Extraction.json` (sin motor). **GDevelop** = prueba manual añadida a `Docs/12`.

| Bloque | Estática | Simulación (sim.js) | GDevelop |
|---|---|---|---|
| S1 | `Config.Jugador.Base` existe y sus valores = los del `Player`; `librerias.py` ve `lsStats` tras `lsRobot` con guardas | para todas las combinaciones de piezas/chalecos del JSON: `VelocidadActual` y Sprint calculados por `lsStats` == fórmula actual; proveedor que llama a `lsStats` → error | andar, correr, sigilo y stamina se sienten igual; HUD de stamina igual; con chaleco pesado igual que antes |
| S3 | `Σ cupos base ≤ total`; toda categoría de `Tipo` existe | `admite` en `meter` y en soltar; cupo lleno rechaza y no pierde; migración: vacía, llena, alijo lleno → excedente, dos ejecuciones = mismo resultado, `uid` conservados, conteo por `ItemId` invariante; partida vieja carga igual | `Tab` y terminal muestran lo mismo; guardar/cargar tras migrar; cajas no abren otro almacén |
| S3b | ninguna referencia a `Prueba_1/2` | carga de un perfil con `Contenedores.Prueba_*` sigue migrando | Santuario sin las cajas; partida previa a S3 carga sin pérdidas |
| S4 | ids de módulos, slots, `Requiere` y `Sustituye` válidos; cada `Mejora_*` sustituida una vez | perfil con las 6 mejoras → mismos efectos y requisitos que antes; comprar nivel cobra exacto y persiste; no supera el máximo; efecto `Stat` llega a `lsStats` | módulo visible en su slot al comprar; persiste al recargar; Mina se abre con Comunicaciones 3 o con la mejora antigua |
| S5 | toda receta con `Categoria` y `Banco` válidos | receta bloqueada por `Requiere`; fabricar fuera del Santuario no hace nada; resultado sin cupo → excedente; reparación cobra `ceil(falta × precio)` y deja la durabilidad al máximo | pestañas de la mesa; Mecánico repara; chaleco ya no se repara solo |
| S6 | firma de la ficha = instancias del mapa (falla si se edita un mapa sin regenerar) | ficha generada de un mapa de prueba = lo esperado | ficha legible, imagen, mapa cerrado muestra requisitos, "Preparar" vuelve a la ficha |
| S2 | `RodarVelocidad / 20 < 32`; teclas sin conflicto (sin Ctrl+WASD) | tabla de casos de `lsCombate` (guardia no cuenta; persigue entra; daño reinicia; sale tras `TiempoSalida`); energía de correr dentro/fuera de combate; rodar bloquea acciones y respeta recuperación | rodar contra muros, esquinas, pasillos de 1 celda y enemigos, también forzando 20 FPS; sin atravesar colisiones; tratamiento cortado no gasta; táctil |
| S7 | textos solo en `DatosGame.Textos` | proveedor de filas nuevo funciona sin tocar el panel | todas las pantallas con el mismo marco y navegación |

## G. Riesgos pendientes
1. **Fases 31–45 sin probar en GDevelop**: este plan se apoya en ellas (mesa, mejoras, misiones, idiomas). Probar antes de S1.
2. **Doble conteo de efectos** al pasar de mejoras a módulos (§C.1). Mitigado con la prueba de equivalencia de S4.
3. **`Sis_Inventario` es un bloque de 25 KB** (ADR-022 pendiente): añadir `admite` al soltar toca código delicado; cambio mínimo y prueba en GDevelop.
4. **Espacio en pantalla del almacén** (`AlijoFilasMax = 3`): los cupos no pueden crecer sin límite visible.
5. **Túnel al rodar** a FPS bajos y precisión de `SeparateFromObjects` a velocidad alta [NV]; solo se confirma en GDevelop.
6. **Índice de mapas desactualizado** si se edita en GDevelop y no se regenera; el validador lo detecta, pero depende de ejecutar los validadores.
7. **Excedente invisible**: hoy solo avisa y se reintenta al cargar [H]. Con cupos se usará más; mostrarlo sería trabajo de UI adicional (no incluido).
8. **Coste por fotograma de `lsCombate`** sin medir (sin línea base del profiler, `Docs/08` 1.2).
9. **Reparación de pago cambia el balance** de la economía (chalecos gratis hasta ahora).

## Fuera de alcance
Durabilidad de armas, construcción libre, networking, árboles de habilidades, experiencia, refactor general de `Sis_Inventario`, variantes de sprites por equipamiento, cambio de visión enemiga al agacharse, scroll del almacén.
