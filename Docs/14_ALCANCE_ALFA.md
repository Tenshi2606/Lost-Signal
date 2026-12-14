# 14 — Alcance mínimo de la alfa: misiones, progresión y fabricación (ADR-023, propuesta)

Principio: lo mínimo para que el bucle Santuario → expedición → volver tenga objetivos y progreso. Todo es datos (`DatosGame.*`) leído por una librería por dominio; el estado persistente en `Perfil` (cambios aditivos, ADR-019). Nada de árboles, reputación ni misiones encadenadas complejas.

## Progresión (`Perfil.Progreso`, `lsProgreso`)
- `DatosGame.Mejoras.<Id>` = { Nombre, Descripcion, Coste {creditos y materiales, como `Coste` de los vendedores}, Requiere [Ids], Efecto { tipo, valor } }. Efectos de la alfa (solo los que ya tienen sistema donde engancharse): `AlijoFilas` (+filas al alijo), `Descuento` (precio de tiendas), `ExtraccionRapida` (-% tiempo de extracción), `DesbloqueaMapa` (Id), `DesbloqueaVenta` (ItemId que el vendedor empieza a vender).
- `DatosGame.Mapas.<Id>.Requiere` (Ids de mejora o misión). El selector de expedición / portal del Santuario no deja entrar si falta.
- Se compra en un NPC del Santuario (reutiliza el panel de tienda). Persistente en `Perfil.Progreso.Mejoras`.

## Misiones (`Perfil.Misiones`, `lsMisiones`)
- `DatosGame.Misiones.<Id>` = { Nombre, Texto, NPC (Id de vendedor/NPC), Requiere [Ids], Objetivos [ { Tipo, ... , Cantidad } ], Recompensa { Creditos, Items [{ItemId, Cantidad}], Desbloquea [Ids] } }.
- Tipos de objetivo de la alfa: `Matar` {Enemigo, Mapa?}, `Recoger` {ItemId} (se entrega desde el alijo), `Explorar` {Mapa, Zona (IDZona o Id de Portal/PuntoInteres)}, `Interactuar` {Mapa, Id de caja u objeto}. Progreso contado en la expedición y consolidado al **extraer** (morir = no cuenta, misma regla de riesgo).
- Máximo 3 activas; seguimiento en el HUD (una línea) y en el panel del NPC; entrega en el NPC.
- Eventos de zona: `ZonaTrigger`/`Portal`/`Contenedor` ya tienen Id estable: el objetivo los referencia, sin eventos nuevos por misión.

## Fabricación (`DatosGame.Recetas`, reutiliza `lsComercio`)
- `DatosGame.Recetas.<Id>` = { Resultado, Cantidad, Coste {materiales y créditos}, Banco (Id de vendedor/NPC), Requiere [Ids de mejora] }.
- Un "Banco de trabajo" es un vendedor cuya lista sale de `Recetas` (precio en materiales, sale del alijo y luego de la mochila: ya existe). Consumibles y piezas.
- Reparación: chalecos ya se reparan solos en el Santuario. En la alfa no hay durabilidad de piezas ni armas (fuera de alcance salvo que lo pidas).

## Fuera de la alfa
Reputación, árboles de habilidades, misiones encadenadas con ramas, fabricación con tiempo de espera, durabilidad de armas, modificación de recetas en juego.

## Orden de implementación (un PR por bloque)
B5 progresión (Mejoras + desbloqueo de mapas) → B6 misiones (4 tipos de objetivo) → B7 fabricación (banco de recetas). Cada uno con su prueba en `sim.js` y su prueba manual en `Docs/12`.
