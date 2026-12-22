# 06 — Contratos de datos entre sistemas

> **Parcialmente vigente (13-dic-2026).** Los principios siguen; los detalles de Señal, perks, oleadas y director ya no existen en `Lost_Signal_Extraction.json`. Arquitectura objetivo concreta: `11_AUDITORIA_FASE0.md` §8.

Contratos **objetivo** (estado: propuesta hasta aprobar ADR-002/003). Los contratos marcados *(existente)* ya funcionan así hoy y deben respetarse.

Convención de "llamada" en GDevelop sin funciones: un sistema expone **solicitudes** (variables que otro sistema pone a 1 o rellena) y las **consume** en su propio externo, igual que hoy hace `Guardado.PedirX` y `EstadosGame.Flujo.Solicitud`. Si más adelante se aprueba usar funciones de extensión (ADR-008), los contratos se mantienen y solo cambia el mecanismo.

## 1. Contratos existentes (respetar)

| Contrato | Productor | Consumidor | Entrada | Salida / efecto |
|---|---|---|---|---|
| Entrada lógica *(existente)* | Sis_Input | Todos | `ConfigGame.Input.<Accion>` (tecla) | `Input.<Accion>` = 0/1, válido solo el frame actual |
| Cambio de escena *(existente)* | Cualquiera | Sis_Escena_Transicion | `ConfigGame.Transicion.TransicionDestino`, `ConfigGame.Transicion.Espera`, `UI.Transiciones.TransicionEstado = 1` | Animación + `Scene(destino)` |
| Flujo de juego *(existente)* | Cualquiera | Sis_EstadosGame | `EstadosGame.Flujo.Solicitud` ∈ {Pausa, Reanudar, Muerte} | `EstadosGame.Flujo.Estado`, `EstadosGame.Pausa/Muerte` |
| Guardado *(existente)* | Cualquiera | Sis_Guardado | `Guardado.Pedir*` = 1 | `ToJSON(Perfil)` → almacenamiento `Partida<N>/Perfil` si `CargaHecha = 1` y no `EscrituraBloqueada` |
| Prompt de interacción *(existente)* | Proveedores (JS) | Motor en Sis_UI_HUD | `runtimeScene.lsInteraccion.proponer(tipo, dist, texto)`; `tipo` registrado en `DatosGame.Interaccion.Tipos` con `Habilitado`, `Prioridad`, `Rango` | Texto en `UI_Prompt` (1 frame de latencia) |
| Plantilla de mapa *(existente)* | Escena de mapa | Sistemas del mapa | `Partida.MapaId` + `DatosGame.Mapas.<MapaId>` | Copia limpia en `Mapa` al `SceneJustBegins` |
| Spawn de enemigo *(existente)* | Oleadas → futuro Director | JS spawn | `DatosGame.Oleadas.Estado.Spawn.EjecutarSpawn = 1`, `Mapa.Spawn.TiposEnemigos[]`, `DatosGame.Enemigos.<Obj>.Basico` | Enemigo creado con `Stats`, `Estado.Inicializado = 0`, `Identificacion` |

## 2. Contratos nuevos

### 2.1 Definición de objeto de inventario (`DatosGame.Items.<ItemId>`)
- **Responsable:** datos de diseño. Solo lectura en juego.
- **Campos:** `Nombre` (clave de texto), `Tipo` (arma|municion|consumible|llave|material|valor), `Rareza` (0–4), `Apilable` (0/1), `MaxPila`, `Valor` (en Señal), `Icono` (animación), `ArmaId` (si Tipo = arma), `Calibre` (si munición).
- **Regla:** el `ItemId` es la clave; nunca se renombra una vez publicada la alfa (rompería guardados).

### 2.2 Instancia de objeto
```
{ uid: string (UUID v4), ItemId: string, Cantidad: number, Estado: { Cargador?: number, Durabilidad?: number } }
```
- Una instancia vive en **un solo** contenedor a la vez (alijo, equipo, inventario de expedición, suelo).
- `uid` se genera al crear la instancia (loot, compra) con `UUID::GenerateUUIDv4()` (extensión instalada).

### 2.3 Sis_Inventario
- **Responsabilidad:** única puerta para mover instancias entre contenedores.
- **Entradas (solicitud):** `Inventario.Solicitud {Accion: Añadir|Quitar|Mover|Soltar, Origen, Destino, uid, Cantidad}`.
- **Salidas:** contenedores actualizados; `Inventario.Resultado {Ok, Motivo}`; `Stats.Sucios = 1` si cambió el equipo.
- **Invariantes:** sin duplicar `uid`; sin cantidades ≤ 0; respetar `MaxPila` y capacidad del contenedor.

### 2.4 Sis_Loot
- **Entrada:** `TablaId`, posición, `Origen` (enemigo|contenedor).
- **Proceso:** `Tiradas` × elegir entrada por `Peso` → `Cantidad` aleatoria en [Min, Max].
- **Salida:** instancias nuevas (con `uid`) como pickups en el mundo o directamente en el contenedor.
- **Tabla:** `DatosGame.TablasLoot.<TablaId> = {Tiradas, Entradas[] {ItemId, Peso, Min, Max}}`.

### 2.5 Sis_Stats
- **Entrada:** actor (`Player`), `Perfil.Mejoras`, equipo activo, definiciones.
- **Salida:** `Player.Stats.*` derivados (VidaMaxima, Velocidad, DanoCritico…). Nunca escribe en `DatosGame`.
- **Disparo:** bandera `Player.Stats.Sucios = 1`.

### 2.6 Sis_Armas
- **Entrada:** `Input.Disparo/DisparoSoltar/Recargar/ArmaN`, arma equipada (`uid` → instancia → `DatosGame.Armas[ArmaId]`).
- **Salida:** balas con `DanoPropio`, `EfectoPropio`, `PenetracionB`, `AtacanteId`; munición descontada en la **instancia** (`Estado.Cargador`) y en la munición del inventario al recargar.

### 2.7 Ruta de daño (Sis_Combate)
- **Entrada:** `{ObjetivoId, AtacanteId, Cantidad, Tipo(normal|critico|sangrado|explosion), Fuente(bala|melee|zona)}`.
- **Proceso:** aplicar a `Stats.VidaActual` (enemigos) o `Health` (jugador); efectos; feedback visual.
- **Salida:** al morir un enemigo: `Expedicion.Stats.Kills += 1`, solicitud de loot con su `TablaLoot`.
- Sin puntos por daño.

### 2.8 Sis_Extraccion
- **Entrada:** punto de extracción (`EntityId`, `TiempoEspera`, `Condicion`), presencia del jugador.
- **Salida:** `Expedicion.Estado = Extrayendo` → al completar, `Expedicion.Resultado.Tipo = Extraido` y solicitud de fin.
- Interrupción (salir del radio, morir) cancela la cuenta atrás.

### 2.9 Sis_Expedicion — transacción de resultado
- **Iniciar:** entrada `MapaId`; copia equipo; `Expedicion.Id = UUID`; `Perfil.ExpedicionEnCurso = Id`; guardar.
- **Terminar(Tipo):** congela `Expedicion.Inventario/Equipo` en `Expedicion.Resultado`; `Liquidado = 0`.
- **Liquidar (Santuario):**
  - Si `Extraido`: alijo += inventario + equipo; Señal += recompensa calculada.
  - Si `Muerto`/`Abandonado`: nada del inventario ni del equipo arriesgado vuelve.
  - Estadísticas += siempre.
  - `Perfil.ExpedicionEnCurso = ""`; `Liquidado = 1`; **un** guardado.
- **Verificabilidad:** el resultado contiene la lista completa de `uid` que entran al alijo; un host futuro puede validarla contra lo generado por `Sis_Loot` en la expedición.

### 2.10 Perfil v2 (persistencia)
- Ver esquema en `05_TARGET_ARCHITECTURE.md` §4.
- `Partida.Sistema.VersionActual = 2`; `Sis_Guardado_Carga` añade migración v1 → v2: conserva `Senal`, `CostoPerk`, `Reloj`, `Posicion`, convierte `Perks` en `Mejoras`, crea `Alijo` con equipo inicial.

## 3. Reglas generales de contratos

1. Un dato tiene **un solo escritor** (o un escritor por solicitud). Los demás leen.
2. La UI nunca escribe estado de reglas: emite solicitudes.
3. Las solicitudes se consumen y se ponen a 0/"" en el mismo frame en que se procesan.
4. Ningún sistema de reglas escribe en `DatosGame`.
5. Todo cambio de esquema persistente → incremento de versión + migración + prueba con un guardado real anterior.
