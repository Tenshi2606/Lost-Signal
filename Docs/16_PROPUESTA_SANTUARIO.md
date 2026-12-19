# 16 — Propuesta: Santuario, almacén, fabricación, expediciones y estadísticas del jugador

> **Estado: PROPUESTA para revisión (19-dic-2026). No se ha cambiado el juego, ni el JSON, ni JS.** No sustituye a `CLAUDE.md`, `Docs/08` (roadmap técnico) ni `Docs/14` (alcance alfa). Si se aprueba, se pasa a ADR y se actualiza `Docs/08`.
> Etiquetas: **[H]** hecho comprobado en el repo · **[Hip]** hipótesis · **[NV]** no verificable estáticamente (hay que probar en GDevelop).
> Principio rector: **un solo estado, un solo inventario, contenido = datos.** Todo lo nuevo reutiliza `lsInv`, `lsComercio`, `lsProgreso`, `lsMapa`, `lsRobot` y el panel de lista del inventario.

---

## 0. Qué hay hoy (resumen de la inspección)

- **Santuario** `Base_Hub` [H]: 5 `Vendedor` (Armero, Chatarrero, Encargado, Ingeniero, Mecánico), 2 `Contenedor` (cajas), 1 `MesaTrabajo` (`Fabricador`), selector de mapa por UI propia (`TV_MapaSelector`, `UI_Mapa_*`, 8 usos de `Hub.Mapas`).
- **Alijo** [H]: una lista `Perfil.Alijo` dibujada como cuadrícula 10×12 (`Config.Inventario.Alijo`); `Tab` abre el inventario con Equipo + Mochila + Alijo (en el Santuario). Las cajas del Santuario son aparte (`Perfil.Contenedores[Id]`). Una cuadrícula por lista: `lsInv.grid(...)`.
- **Mejoras permanentes** [H] (`Docs/14`, `lsProgreso`): son objetos `Tipo:"mejora"` con `Efecto {AlijoFilas|Descuento|ExtraccionRapida}`, se compran al Ingeniero, persisten en `Perfil.Progreso.Mejoras {ItemId:1}`. Sin niveles ni estado: o la tienes o no. Desbloqueo por `Mapas.<Id>.Requiere` y `Vende[].Requiere`.
- **Fabricación** [H] (`lsComercio` v4): `DatosGame.Recetas.<Id> {Resultado, Cantidad, Coste{ItemId|Creditos}, Banco}` + `DatosGame.Mesas.<Id>`; fabricar es inmediato, gasta alijo y luego mochila, resultado a mochila o alijo. Hay 6 recetas, **sin categorías, sin `Requiere` implementado en recetas** (el campo está en el contrato de `Docs/14` pero la receta de ejemplo no lo usa) [Hip: comprobar en `lsComercio.receta`].
- **Reparación** [H]: solo objetos `Tipo:"reparacion"` (curan integridad del robot en la expedición) y chalecos con `DurabilidadMax` que se reparan solos en el Santuario. **No hay durabilidad de armas ni de otras piezas** y `Docs/14` la deja fuera de la alfa.
- **Estadísticas del jugador** [H]: `lsRobot.modulos/mod/resumen` suma `Mod` de piezas y complementos (Integridad, Protección, Velocidad×, Resist, Arma). Los valores base viven **dispersos en variables del objeto `Player`**: `Movimiento` (VelocidadBase 160, MultiplicadorSigilo 0.5), `Sprint` (Mult 1.6, StaminaMax 100, Drenaje 20, Regen 20, RegenDelay 1.2, UmbralRecuperacion 25), `Vida`, `Stats`; y en `DatosGame.Supervivencia`.
- **Movimiento** [H]: caminar, correr (LShift, **consume stamina siempre**), paso lento/sigilo (`c`, `Input.Sigilo`, ruido 10), apuntar y disparar. **No existe** rodar ni agacharse (no hay `Input.Rodar/Agachar`, ni animaciones asociadas verificadas [NV]).
- **Combate/ruido** [H]: ruido único `Player.Ruido.Nivel` (`ruido.js`, `Config.Ruido`), IA con estados `guardia → persigue → busca → vuelve` (`Enemys.IA.Estado`), `Mapa.Combate.Ruido`. **No existe "estado de combate del jugador"**: solo la IA sabe si te persigue. El campo `Encombate` del enemigo es un resto sin uso claro [Hip].
- **Mapas** [H]: `DatosGame.Mapas.<Id>` = `{Escena, Extraccion.Tiempo, Jefes[], Requiere[], Transicion}`; sin nombre largo, descripción, imagen ni peligro. El contenido real (enemigos, cajas, zonas, extracciones, portales) vive como **instancias en la escena** y en `DatosGame.Encuentros/Contenedores/TablasLoot/Enemigos`. Los portales ya enlazan mapas entre sí (`Portal.Destino`).

---

## 1. Diseño funcional del Santuario

El Santuario deja de ser "una sala con NPC" y pasa a ser **cinco áreas fijas** del mismo `Base_Hub`, cada una con un punto de interacción físico que abre **la misma interfaz de lista** (§7):

| Área | Qué contiene | Punto físico | Ya existe |
|---|---|---|---|
| Almacenamiento | Almacén central (§2) | Terminal/cofre `Almacen` (sustituye a las 2 cajas `Contenedor` del Santuario) + `Tab` | Parcial: alijo + 2 cajas |
| Fabricación y mantenimiento | Mesas por categoría (§3), reparación de piezas | `MesaTrabajo` (Fabricador, Taller, Laboratorio) + Mecánico | Parcial: 1 mesa, 6 recetas |
| Módulos y mejoras | Instalaciones compradas (§4) | Terminal de ingeniería (el Ingeniero, o `TerminalModulos`) | Parcial: mejoras sueltas |
| NPCs y servicios | Vendedores, Encargado (misiones), Mecánico | `Vendedor` | Sí |
| Centro de expediciones | Selector de mapa + preparación (§5) | `TV_MapaSelector` | Parcial |

**Regla de lugar:** acciones de gestión (fabricar, comprar módulo, mover del almacén a otra categoría, reparar chalecos) solo en el Santuario. Durante la expedición el almacén no es accesible (como hoy).

**Progresión visible:** cada módulo instalado aparece en su posición fija (sprite del propio módulo; **no** se tocan sprites del robot). Posición fija = instancia `ModuloSlot` en `Base_Hub` con variable `Id`; la instancia se muestra/oculta según `Perfil.Santuario.Modulos.<Id>.Nivel` (patrón ya usado con `Vendedor.Id` y `MesaTrabajo.Id`; sin colocación manual, sin construcción libre).

---

## 2. Arquitectura del almacén

### 2.1 Un único almacén, dos puertas
- **Estado:** una sola lista, la actual `Perfil.Alijo`. El terminal físico y el inventario (`Tab`) abren **el mismo panel con la misma lista**; no hay copia. El terminal deja de ser un `Contenedor` con id propio: es un objeto `TerminalAlmacen` que llama a `lsInvUI.pedir` apuntando a `Alijo` (misma ruta que `Tab`). Las 2 cajas actuales del Santuario se migran al alijo (política de §2.4).
- **Duplicación de objetos:** imposible por construcción (sigue siendo una lista; las operaciones son `lsInv.meter/quitar`, ya probadas en `sim.js`).

### 2.2 Categorías y capacidades (propuesta recomendada: "cupos por categoría sobre una sola cuadrícula")
- La **categoría** de un objeto **se deriva** de su `Tipo` con una tabla de datos `DatosGame.Config.Almacen.Categorias`: `{Armas: [arma, accesorio], Municion: [municion], Medicina: [reparacion con Repara/Quita…], Materiales: [material], General: [resto]}`. Sin campo nuevo en cada objeto (opcional `Categoria` en `Items.<Id>` para excepciones).
- La cuadrícula del alijo **sigue siendo una** (10×12 + filas por mejoras). Cada categoría tiene un **cupo de celdas** `Config.Almacen.Cupo.<Cat>` (suma de `Ancho×Alto` de lo que guarda). Meter un objeto falla ("cupo de munición lleno") si la categoría supera su cupo, **aunque quede hueco físico**.
- Los **módulos** suben los cupos (`Efectos.AlmacenCupo.<Cat>: +n`), p. ej. Depósito médico → Medicina, Depósito de munición → Munición, Armería → Armas. `General` recibe lo que sobre (cupo = celdas totales − cupos reservados, o cupo fijo; ver decisión D4).
- **UI:** pestañas por categoría (filtro de la misma cuadrícula) + contador `usado/cupo` por pestaña. Colocación: la cuadrícula física sigue siendo libre (el jugador ordena como hoy).
- **Por qué no inventarios independientes por categoría:** triplica la lógica de arrastre/`grid`/guardado y obliga a migrar `Perfil.Alijo`. Cupos = un contador derivado, sin tocar el formato guardado (cambio **aditivo**, `Perfil.Version` sigue 3, ADR-019).

**Alternativa B (no recomendada):** una cuadrícula por categoría (`Perfil.Almacen.<Cat>`). Más fiel a "depósito", pero cambia `Perfil` (migración) y la UI. Solo si quieres que cada categoría se *vea* como un depósito distinto.

### 2.3 Fabricación consume del almacén
Ya ocurre en `lsComercio.fabricar/materiales` (alijo, luego mochila). Contrato nuevo: **solo con `Escena == Base_Hub`** (guarda explícita; hoy el banco solo existe en el Santuario, así que se vuelve regla y no solo hecho). El resultado va a la mochila y, si no cabe, al almacén **respetando cupo**; si el cupo está lleno, a `Perfil.Excedente` (existente, nunca se borra).

### 2.4 Migración/persistencia
- Aditivo: `Perfil.Alijo` no cambia. Los cupos se calculan al vuelo: `lsInv.cupo(cat)` y `lsInv.usado(cat)` (funciones nuevas en `lsInv` v12).
- Cajas del Santuario existentes: sus contenidos se vuelcan al alijo en la carga (patrón ya usado: "lo que no cabe → Excedente"). **Decisión D5**: ¿eliminar las 2 cajas o dejarlas como cajas de escondite extra?
- Objetos que ya excedan un cupo nuevo: se mantienen (el cupo solo bloquea *entradas nuevas*); nunca se borra nada.

---

## 3. Categorías de fabricación y reparación

### 3.1 Fabricación (contrato de receta v2, retrocompatible)
```
DatosGame.Recetas.<Id> = {
  Resultado: ItemId, Cantidad: n,
  Categoria: "Medicina|Armas|Reparacion|Consumibles|Componentes",   // NUEVO (pestañas)
  Coste: { ItemId: n, Creditos: n },                                // existente
  Banco: "<IdMesa>",                                                // existente: estación
  Requiere: [ids de módulo con nivel mínimo]                        // NUEVO formato: ["Taller:1"]
}
DatosGame.Mesas.<Id> = { Nombre, Categorias: [..] }                 // qué pestañas ofrece esa estación
```
- **Estaciones:** `Fabricador` (consumibles/componentes), `Taller` (armas, reparación), `Laboratorio` (medicina). Cada estación = instancia `MesaTrabajo` con `Id` **sólo si su módulo está instalado** (visible por `ModuloSlot`). Una receta aparece en la mesa cuyo `Banco` coincide; si falta `Requiere`, sale bloqueada con el motivo (patrón de "Cerrado. Falta: …" ya usado en portales).
- **Desbloqueo de recetas:** por **nivel de módulo** (`Requiere`) y, opcionalmente, por objeto-plano (`Items` `Tipo:"mejora"` con `Efecto {}`, ya existente). Sin árbol de investigación.
- **Categorías:** Medicina (vendas, botiquines), Armas (munición y armas simples; munición también puede ir a "Componentes", D6), Reparación (kits y filtros), Consumibles/un solo uso, Componentes (baterías, cinta…).
- **Reutiliza:** `lsComercio.filasMesa` (añadir parámetro `categoria`) y el panel de lista (`lsInvUI.pedir {menu:{tipo:"mesa", id}}`). Implementación = filtrar filas, no UI nueva.

### 3.2 Reparación (separada de fabricación)
- **Fabricar** crea objetos nuevos desde materiales. **Reparar** restaura un objeto existente; no existe cola ni receta.
- **Hoy:** reparación = consumibles (`Repara`, `Estructural`, `Quita[]`) usados en expedición, y chalecos que se reparan solos en el Santuario (`DurabilidadMax`).
- **Propuesta (sin durabilidad de armas):** servicio "Reparar" del **Mecánico** sobre **piezas con `DurabilidadMax`** (hoy: chalecos): lista de piezas dañadas (equipadas, mochila o almacén), coste en créditos/material proporcional al daño (`Config.Reparacion {CreditosPorPunto, Material}`), usando el mismo panel de lista. Si D7 = "automático gratis", el servicio no hace falta y solo se documenta.
- **Armas:** sin durabilidad (decisión actual de `Docs/14`). El diseño reserva `DurabilidadMax` en `Items` (ya es el campo de los chalecos), así que añadirla a armas después sería solo datos + guardado de `Estado.Durabilidad`, **fuera de esta propuesta**.

---

## 4. Módulos fijos y mejoras

### 4.1 Contrato de datos
```
DatosGame.Modulos.<Id> = {
  Nombre, Descripcion, Slot: "<IdSlot>",          // posición fija en Base_Hub
  Categoria: "Almacen|Fabricacion|Pasivo|Servicio|Expediciones",
  Niveles: [                                      // índice 0 = nivel 1
    { Coste: {Creditos, ItemId:n}, Requiere: ["OtroModulo:1", "Mejora_X"],
      Efectos: { ... } , Servicios: [ ... ] }
  ]
}
Perfil.Santuario.Modulos.<Id> = { Nivel: 0..N }   // 0 = no instalado
```
- **Estado** (derivado, no guardado salvo el nivel): `Bloqueado` (no cumple Requiere) → `Disponible` (comprable) → `Instalado nivel n` → `Máximo`. Opcional futuro: `Averiado` (no incluido).
- **Instalación automática:** comprar el nivel 1 hace visible el `ModuloSlot` con ese `Slot`; no hay colocación. Subir de nivel = pagar el nivel siguiente.
- **Compra:** en un panel de lista (el mismo de la tienda/mesa), filas `{titulo, lineas[], boton "Instalar/Mejorar", ok}`; cobra con `lsComercio.pagar` (créditos + materiales del almacén). Es una **tienda cuyas "mercancías" son módulos**, no una UI nueva.
- **Persistencia:** `Perfil.Santuario.Modulos` aditivo (partidas viejas = nivel 0). **Migración de las mejoras actuales:** las 6 `Mejora_*` pasan a niveles de módulos (Alijo I/II → Almacén nivel 1/2; Descuento → Comunicaciones; Extractor → Comunicaciones/Centro de exp.; Acceso a la Mina y Licencia → desbloqueos del Centro de expediciones/Armería). `lsProgreso` se conserva como API: `tiene/cumple/faltan` leen niveles de módulo además de las mejoras antiguas (**compatibilidad**, sin romper `Requiere` existentes).

### 4.2 Catálogo inicial propuesto (editable, solo datos)
| Módulo | Slot | Niveles y efectos (ejemplo) | Habilita |
|---|---|---|---|
| Reactor | Sala central | N1..3: `Stat.EnergiaMax +10/+20/+30`, `EnergiaRegen ×1,1/1,2/1,3` | atributos pasivos (§6) |
| Armería | Sala armas | cupo `Armas +n`; Lv2 desbloquea ranuras/accesorios en tienda | cupo Armas, `Vende.Requiere` |
| Depósito médico | Sala médica | cupo `Medicina +n`; Lv2 fabrica botiquines | cupo Medicina, estación Laboratorio |
| Depósito de munición | Sala munición | cupo `Municion +n` | cupo Munición |
| Taller | Sala taller | N1 estación `Taller`; N2 recetas de piezas | fabricación armas/reparación |
| Laboratorio | Sala lab | estación `Laboratorio` | fabricación medicina |
| Comunicaciones | Sala com. | `Descuento` (existente), misiones extra (`MaxActivas +1`), `ExtraccionRapida` | desbloqueo de mapas, encargos |

Efectos permitidos (cerrado, ampliable en datos): `Stat.<Atributo> {Suma|Mult}` (entra en `lsStats`, §6), `AlmacenCupo.<Cat>`, `AlijoFilas`, `Descuento`, `ExtraccionRapida`, `Estacion`, `DesbloqueaMapa`, `DesbloqueaVenta`, `MisionesMax`. **No** se admiten efectos con lógica propia: eso sería código (regla de oro §2b).

---

## 5. Centro de expediciones

### 5.1 Datos: una sola fuente por mapa
Se amplía `DatosGame.Mapas.<Id>` **solo con presentación** (lo que no puede salir de la escena); todo lo demás se **calcula** de lo que ya configura el mapa:

| Campo de la ficha | Origen (sin duplicar) |
|---|---|
| Nombre, Descripcion, Peligro (1-5), Imagen | **nuevo** en `Mapas.<Id>` (`Nombre`/`Texto` deberían ir por `DatosGame.Textos` para traducirse) |
| Enemigos | tipos de `Encuentros` usados por las `ZonaTrigger` de la escena + `Jefes[]` + enemigos colocados (instancias) |
| Recursos / botín | `Contenedor.Tipo` de las cajas de la escena → `Contenedores.<Tipo>` → `TablasLoot` |
| Zonas y puntos de interés | `ZonaTrigger.IDZona`, `PuntoExtraccion`, `Contenedor` ricos (`CajaRica`), `Portal` |
| Extracciones | instancias `PuntoExtraccion` (`Nombre`, `Tiempo`) |
| Eventos y jefes | `Mapas.<Id>.Jefes` (Chance, Jefe) |
| Requisitos | `Mapas.<Id>.Requiere` (existente) |
| Misiones relacionadas | `DatosGame.Misiones` que mencionan el mapa |

### 5.2 Cómo se lee sin duplicar [Hip: viabilidad por probar]
GDevelop no puede leer las instancias de una escena **no cargada** en tiempo de juego [Hip, **NV**]. Dos formas:
1. **Índice generado (recomendada):** un script del repo (`Herramientas/`, estilo `val/mapa.py`) lee el JSON y escribe `DatosGame.Mapas.<Id>.Ficha` = resumen **derivado** (conteos y listas de ids). Es una caché regenerable y **`val/mapa.py` falla si está desactualizada**: sigue habiendo una sola fuente (la escena) y el validador impide la deriva. Sin esto el Santuario no puede conocer lo que hay en `Mapa_Mina`.
2. **Ficha manual:** el diseñador la escribe a mano → duplica información. No recomendada.

### 5.3 Interfaz
Reemplaza `TV_MapaSelector`/`UI_Mapa_*` por el **panel de lista común** (§7): lista de mapas a la izquierda (con candado y peligro), **ficha** a la derecha (imagen con `Imagen`, descripción, peligro, enemigos, botín, zonas, extracciones, jefe posible con su Chance, requisitos faltantes) y el botón **Preparar equipo**, que abre el inventario existente (Equipo + Mochila + Alijo) y vuelve a la ficha; botón **Partir**. La vista previa es la ficha: no hay segundo mapa en miniatura.
- Imágenes: una por mapa en `assets/` (la actual `Placeholder Selector mapas.png` sirve de provisional); generarlas es trabajo de arte, **no** de código.

---

## 6. Estadísticas y movimiento del jugador

### 6.1 Sistema central: `lsStats` (nueva librería, v1)
Un único cálculo por atributo, con capas:
```
valor(a) = clamp( (Base[a] + ΣSuma) × ΠMult , Min[a], Max[a] )
 capas: Base = DatosGame.Config.Jugador.Base  →  Equipo = lsRobot.modulos()  →
        Santuario = Modulos[nivel].Efectos.Stat  →  Temporales = Expedicion.Efectos (estados/tratamientos)
```
- **Atributos** (todos configurables en `DatosGame.Config.Jugador`): `VelocidadAndar`, `FactorCorrer`, `FactorAgachado`, `EnergiaMax`, `EnergiaRegen`, `EnergiaRegenRetardo`, `CosteCorrerCombate`, `CosteRodar`, `RodarDistancia`, `RodarDuracion`, `RodarRecuperacion`, `IntegridadMax` (ya en `lsRobot.maxima`), `Ruido…`.
- **Migración:** hoy los valores base están en variables del objeto `Player` (`Sprint.*`, `Movimiento.*`). `lsStats` los lee de `DatosGame`; los eventos/`Player.*` pasan a ser **espejos** (patrón igual al de `Health`, "mirror"). `lsRobot` **no se reescribe**: pasa a ser la capa "Equipo" de `lsStats`.
- **Debug:** `lsStats.resumen(attr)` devuelve el desglose por capa (base+equipo+santuario+temporal) para la pantalla de Estadísticas y para balancear.

### 6.2 Acciones y reglas (todas parametrizadas)
| Acción | Entrada | Energía | Notas |
|---|---|---|---|
| Caminar | WASD | **0** | `VelocidadAndar` |
| Correr | Shift | **0 fuera de combate; `CosteCorrerCombate`/s en combate** | hoy consume siempre: cambia solo `StaminaDrenaje` condicionado a `Combate.Activo` |
| Rodar | `Input.Rodar` (nueva, p. ej. Espacio) | **`CosteRodar` al empezar** | dirección actual, `RodarDuracion`, **recuperación**: `RodarRecuperacion` s sin poder volver a rodar ni correr; sin invulnerabilidad salvo `Config.Jugador.RodarInmune` (D9) |
| Agacharse | mantener `Input.Agachar` | **0** | reduce `VelocidadAndar×FactorAgachado`, ruido y visión (§6.3); no consume |
| Sigilo | resultado de agacharse + quieto/lento | 0 | ya existe como "paso lento `c`"; **decisión D8**: unificar con Agachar o mantener ambos |
| Apuntar/disparar | ratón/clic | — | sin cambios |
- Rodar y agacharse **no requieren sprites nuevos**: se usan animaciones existentes + `Tween` de movimiento / escala del sprite del propio robot; **no se tocan los sprites ni se crean variantes de equipamiento** [NV: confirmar con las animaciones que tengas; si quieres una animación de rodar, es arte tuyo].
- Nuevas teclas: se añaden a `ConfigGame.Input` y `Input.*` (Sis_Input), y botones táctiles en `Config.Tactil.Botones` (regla de entrada existente).

### 6.3 Detección de combate (basada en amenazas reales)
Estado `Combate` del jugador (`Expedicion.Combate {Activo, Amenazas, Salida}` y espejo `Player.Combate`), actualizado una vez por fotograma por una función JS `lsCombate.tick(dt)` (nueva, pequeña) con **entradas reales**, no solo distancia:
- **Amenaza activa** = enemigo vivo con `IA.Estado ∈ {persigue, busca}` **o** que te ha herido/disparado en los últimos `Config.Combate.VentanaAtaque` s, **y** a menos de `Config.Combate.DistMax` (tope de seguridad, no la causa).
- **Entras en combate:** `Amenazas ≥ 1`, **o** recibes daño, **o** disparas con ruido ≥ `Ruido.Disparo` y hay enemigo en estado ≠ `guardia` cerca.
- **Sales:** sin amenazas **durante `Config.Combate.TiempoSalida`** (p. ej. 4 s); cualquier evento de arriba reinicia el contador. Guardias que no te han visto **no** cuentan.
- Parámetros: `DatosGame.Config.Combate {DistMax, VentanaAtaque, TiempoSalida, EstadosAmenaza[], MinAmenazas}`. Se prueba en `sim.js` (puro, sin motor).
- **Reutiliza** `IA.Estado` y `Player.Dano.Fuente` ya existentes; coste = un recorrido por frame sobre los enemigos vivos que **ya filtra la IA** (usar su lista, no `ForEach` nuevo) [Hip: medir con profiler].

---

## 7. Arquitectura de interfaces

**Una sola estructura**: el *panel de lista* ya existente (`lsInvUI.pedir = {titulo, menu:{tipo,id}}`, filas `{id, titulo, lineas[], boton, ok, hacer()}`) se convierte en el **patrón común** y se completa con:

| Pieza común | Contenido |
|---|---|
| Marco | título, pestañas (categorías), saldo de créditos, botón volver (`Input.Atras`) |
| Lista de filas | icono/color por `Config.Inventario.ColorTipo`/rareza, título, 1-3 líneas, botón de acción, estado `ok` / motivo de bloqueo |
| Panel de detalle (opcional) | ficha a la derecha (imagen + texto + requisitos) |
| Navegación | las mismas teclas/clics del inventario; arrastrar solo en cuadrículas |

| Pantalla | Qué es | Proveedor de filas |
|---|---|---|
| Inventario y almacén | cuadrículas (existente) + pestañas por categoría | `lsInv` |
| Fabricación | lista por categoría | `lsComercio.filasMesa(banco, cat)` |
| Reparación | lista de piezas dañadas | `lsComercio.filasReparacion` (nuevo, pequeño) |
| Mercaderes | lista compra/venta (existente) | `lsComercio.stock` |
| Mejoras/Módulos | lista con niveles | `lsModulos.filas()` (nueva) |
| Estadísticas | lista de atributos con desglose | `lsStats.resumen` |
| Misiones | lista (existente en el Encargado) | `lsMisiones` |
| Expediciones | lista + panel de detalle | `lsMapa.ficha` (derivado, §5) |

**Regla:** un NPC = una instancia de `Vendedor` con `Id`; su **tipo de servicio** sale de datos (`Vendedores.<Id>.Servicio`: `tienda|misiones|reparacion|modulos`). Sin interfaz propia por NPC; solo textos, color y lista.
**Textos:** todo en `DatosGame.Textos.*` (traducibles, `lsIdioma`). **Estilo visual:** un único tema en `Config.UI` (colores, márgenes, tamaño de fuente) leído por el panel; sin variantes por pantalla.

---

## 8. Dependencias entre sistemas

```
Config.Jugador ──► lsStats ◄── lsRobot (equipo) ◄── Items.pieza/complemento
                     ▲  ▲
        Temporales ──┘  └── lsModulos (efectos Stat)
lsModulos ──► Perfil.Santuario.Modulos ──► (cupos) lsInv  ──► almacén / UI inventario
        └───► (estaciones, requisitos) lsComercio.fabricar / filasMesa
        └───► (DesbloqueaMapa, Descuento…) lsProgreso (fachada de compatibilidad)
lsMapa.ficha (índice generado) ──► Centro de expediciones ──► inventario (preparar) ──► Portal/Expedición
lsCombate ──► lsStats (coste de correr) ──► Sis_Jugador (movimiento/energía) ; IA.Estado ──► lsCombate
```
Orden de construcción forzado: **lsStats antes que lsModulos** (los módulos escriben `Stat`), **lsModulos antes que cupos y estaciones**, el **índice de mapas** es independiente. Orden de arranque: `lsStats` tras `lsRobot` y `lsProgreso`, `lsModulos` tras `lsInv`/`lsComercio` (se anotará en `Docs/13`).

---

## 9. Estado actual por sistema

| Sistema | Estado | Detalle |
|---|---|---|
| Alijo, inventario, `Tab`, equipo, mochila | **Implementado** | Probado en GDevelop hasta la fase 30; 31-45 sin probar. |
| Almacén único con 2 accesos (terminal) | **Parcial** | `Tab` sí; terminal = 2 cajas con lista aparte → hay que unificar. |
| Categorías y cupos del almacén | **Inexistente** | Cambio aditivo en `lsInv`. |
| Mesa de trabajo y recetas | **Implementado, sin probar** | 1 mesa, 6 recetas; sin categorías ni `Requiere`; sprite provisional. |
| Reparación (servicio) | **Parcial** | consumibles + chalecos auto; sin servicio con coste. |
| Módulos fijos con nivel | **Inexistente** | Hay mejoras sin nivel (`lsProgreso`). |
| Mejoras permanentes | **Implementado, sin probar en motor** | migran a módulos. |
| Centro de expediciones | **Parcial / pendiente de GDevelop** | selector con nombre+estado; ficha, imagen y preparar equipo no existen; el panel nuevo exige crear/ajustar objetos UI en el editor. |
| Índice derivado de mapas | **Inexistente** | script del repo. |
| Atributos centrales | **Parcial** | `lsRobot` (equipo) sí; base dispersa en `Player`; sin capas Santuario/temporales. |
| Caminar / correr / sigilo / disparar | **Implementado** | correr gasta siempre. |
| Rodar, agacharse | **Inexistente** | falta entrada, lógica y (opcional) animación [NV]. |
| Detección de combate | **Inexistente** | solo IA y ruido. |
| Panel de lista común | **Implementado** | extensiones pequeñas. |
| Durabilidad de armas | **Fuera de alcance** | se mantiene así. |

---

## 10. Roadmap por bloques (un PR por bloque, sin mezclar refactor/funcionalidad/balance)

| Bloque | Contenido | Depende de |
|---|---|---|
| **S0** | Aprobación de este documento + ADR-030..033 + probar fases 31-45 en GDevelop | tú |
| **S1 Stats** | `lsStats` v1 + `Config.Jugador` (valores iguales a los de hoy: **sin cambio de juego**); espejo en `Player.*` | S0 |
| **S2 Movimiento** | `Input.Rodar/Agachar`, reglas de energía, `lsCombate`, `Config.Combate`; HUD de energía | S1 |
| **S3 Almacén** | `lsInv` cupos/categoría, pestañas, terminal único (migrar cajas) | S0 |
| **S4 Módulos** | `Modulos`, `Perfil.Santuario`, `lsModulos`, panel de módulos, `ModuloSlot`, migrar `Mejora_*`, efectos `Stat`/cupos | S1, S3 |
| **S5 Fabricación** | `Categoria`/`Requiere` en recetas, estaciones por módulo, pestañas, guarda de Santuario, servicio de reparación | S4 |
| **S6 Expediciones** | índice derivado + `val/mapa.py` lo exige, ficha, panel, "Preparar equipo" | S0 (independiente; mejor tras S4 por `Requiere`) |
| **S7 UI común** | tema `Config.UI`, unificar mercader/mejoras/stats/misiones en el panel | S4-S6 |

---

## 11. Criterios de aceptación y pruebas

Todos los bloques: `node Herramientas/val/sim.js …` y `python3 -I Herramientas/val/{mapa,enemigos,librerias,datos}.py …` pasan; `Docs/12` se amplía con la prueba manual; `Docs/13` actualizado.

- **S1:** con los valores actuales, velocidad, stamina y vida son **idénticas** a antes (prueba de regresión en `sim.js`); `resumen()` suma base+equipo+módulo+temporal; un `Stat` con `Mult` y `Suma` da el orden definido; clamp respeta Min/Max. *Manual:* partida normal sin diferencias.
- **S2:** correr sin combate no baja energía; en combate sí; rodar baja `CosteRodar`, no se encadena durante `RodarRecuperacion`; agacharse no gasta. `lsCombate`: guardia que no ve → no combate; persigue → entra; sin amenaza `TiempoSalida` → sale; daño recibido reinicia. *Sim:* tablas de casos. *Manual:* HUD y 3 enemigos.
- **S3:** el mismo objeto visto desde `Tab` y terminal es la misma lista (prueba: meter por una puerta, leer por la otra); cupo lleno rechaza entrada y **no** pierde el objeto; fabricar con cupo lleno → `Excedente`; contar objetos antes/después = invariante (sin duplicar ni perder). Partida vieja carga igual.
- **S4:** comprar nivel 1 → `Slot` visible, estado persiste tras guardar/cargar; nivel máx. no se supera; `Requiere` bloquea con motivo; efecto `Stat`/cupo/`AlijoFilas` se aplica; partidas con `Mejora_*` conservan sus beneficios (compatibilidad `lsProgreso`). *Validador:* ids de módulos, slots y requisitos cruzados en `val/datos.py`.
- **S5:** receta de otra categoría no sale en la pestaña; sin módulo → bloqueada con motivo; fabricar fuera del Santuario → imposible; reparar chaleco cobra y restaura exacto.
- **S6:** cambiar un enemigo/caja/zona en el mapa y **no** regenerar la ficha → `val/mapa.py` falla; regenerada → pasa; mapa cerrado muestra requisitos; "Preparar" abre el inventario y regresa sin perder la selección. *Manual (NV):* diseño de UI y tamaño de imagen.
- **S7:** una pantalla nueva (p. ej. de otro NPC) se crea solo con datos + un proveedor de filas.

---

## 12. Decisiones que necesitan tu aprobación

| # | Decisión | Recomendación |
|---|---|---|
| D1 | Los módulos **sustituyen** a las mejoras sueltas (migrar `Mejora_*`, `lsProgreso` queda como fachada) o conviven | Sustituir con compatibilidad |
| D2 | Niveles por módulo: máximo 3, ¿o libre por módulo? | Libre por datos, 1-3 en el catálogo |
| D3 | Almacén: **cupos por categoría** sobre una cuadrícula (A) o cuadrículas separadas (B) | A |
| D4 | Cupo de `General`: ¿fijo o "lo que sobra"? | Lo que sobra (más fácil de balancear) |
| D5 | Las 2 cajas del Santuario: ¿eliminar o mantener como escondite? | Eliminar (un solo almacén, dos puertas) |
| D6 | Munición dentro de la categoría de fabricación "Armas" o en "Componentes" | Armas |
| D7 | Reparación de chalecos: ¿automática y gratis (hoy) o servicio de pago del Mecánico? | Servicio de pago (da uso al crédito) |
| D8 | Agacharse y Sigilo: ¿**una** postura (mantener `C`) o dos? | Una (sigilo = agachado) |
| D9 | Rodar: ¿invulnerable durante el giro? | Sin invulnerabilidad al inicio (parámetro) |
| D10 | Ficha de mapa: índice **generado** (recomendado) vs manual | Generado + validador |
| D11 | Tecla de rodar (p. ej. Espacio) y de agacharse | Espacio / `C` |
| D12 | ¿Los efectos temporales (estados, tratamientos) también entran en `lsStats` en S1 o después de S2? | Después (S1 solo base+equipo+módulo) |

## Lo que esta propuesta no incluye
Construcción libre, durabilidad de armas, networking, árbol de habilidades, experiencia, refactor general de `Sis_Inventario`, variantes de sprites por equipamiento.
