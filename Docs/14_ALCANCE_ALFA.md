# 14 — Alcance mínimo de la alfa: misiones, progresión y fabricación (ADR-023, aprobado el 14-dic-2026 con ajustes)

Principio: lo mínimo para que el bucle Santuario → expedición → volver tenga objetivos y progreso. Todo es datos (`DatosGame.*`) leído por una librería por dominio; el estado persistente en `Perfil` (cambios aditivos, ADR-019). Nada de árboles, reputación ni misiones encadenadas complejas.

## Progresión (B5, implementada en fase 33; `Perfil.Progreso`, `lsProgreso`)
- **Una mejora es un objeto** `DatosGame.Items.<Id>` con `Tipo: "mejora"` y `Efecto { AlijoFilas | Descuento | ExtraccionRapida: número }` (ya no existe una tabla `DatosGame.Mejoras` aparte: se reutilizan Items, tienda, precios y validador). Se compra al **Ingeniero** (vendedor del Santuario; precio en créditos y materiales con `Coste`) y se instala al momento (no va a la mochila). Persistente en `Perfil.Progreso.Mejoras { ItemId: 1 }` (aditivo: `Perfil.Version` sigue en 3; partidas viejas = sin mejoras).
- Efectos: `AlijoFilas` (+filas al alijo, tope `Config.Progreso.AlijoFilasMax` = 3 por el tamaño de pantalla), `Descuento` (a todo lo que venden los vendedores, menos las mejoras; tope 0,5), `ExtraccionRapida` (−% del tiempo de cada punto de extracción; tope 0,5).
- Desbloqueos: `DatosGame.Mapas.<Id>.Requiere [ItemId de mejora]` (el portal muestra "Cerrado. Falta: …" y no viaja) y `Vende[].Requiere [ItemId]` en cualquier vendedor (la mercancía no sale hasta tener la mejora). Una mejora de desbloqueo es una con `Efecto {}`.
- Contenido inicial: Alijo I (+2 filas), Alijo II (+1, pide Alijo I), Contrato de proveedores (−10 %), Baliza de extracción (−25 %), Permiso de la Mina (la Mina pasa a estar cerrada hasta comprarlo), Licencia del Armero (la SB24 se vende solo con ella).
- Añadir una mejora: `python3 Herramientas/nuevo_item.py … Mejora_X Mejora_Alijo1 '{...}'` + una entrada en `Vende` del Ingeniero. Sin experiencia, niveles ni árboles. La selección de mapa del Santuario (`Hub.Mapas`) no cambia: la Mina solo se alcanza por portal.

## Misiones (`Perfil.Misiones`, `lsMisiones`)
- `DatosGame.Misiones.<Id>` = { Nombre, Texto, NPC (Id de vendedor/NPC), Requiere [Ids], Objetivos [ { Tipo, ... , Cantidad } ], Recompensa { Creditos, Items [{ItemId, Cantidad}], Desbloquea [Ids] } }.
- Tipos de objetivo de la alfa: `Matar` {Enemigo, Mapa?}, `Recoger` {ItemId} (se entrega desde el alijo), `Explorar` {Mapa, Zona (IDZona o Id de Portal/PuntoInteres)}, `Interactuar` {Mapa, Id de caja u objeto}. Progreso contado en la expedición y consolidado al **extraer** (morir = no cuenta, misma regla de riesgo).
- Máximo 3 activas; seguimiento en el HUD (una línea) y en el panel del NPC; entrega en el NPC.
- Eventos de zona: `ZonaTrigger`/`Portal`/`Contenedor` ya tienen Id estable: el objetivo los referencia, sin eventos nuevos por misión.

## Fabricación (`DatosGame.Recetas`, reutiliza `lsComercio`)
- `DatosGame.Recetas.<Id>` = { Resultado, Cantidad, Coste {materiales y créditos}, Banco (Id de vendedor/NPC), Requiere [Ids de mejora] }.
- Un "Banco de trabajo" es un vendedor cuya lista sale de `Recetas` (precio en materiales, sale del alijo y luego de la mochila: ya existe). Consumibles y piezas.
- Reparación: chalecos ya se reparan solos en el Santuario. En la alfa no hay durabilidad de piezas ni armas (fuera de alcance salvo que lo pidas).

## Ajustes del usuario (14-dic-2026, mandan sobre lo de arriba)
- **B5 Progresión:** mejoras permanentes, desbloqueo de mapas y persistencia. Primero efectos sencillos y comprobables: `AlijoFilas`, `Descuento`, `DesbloqueaMapa`. `ExtraccionRapida` y `DesbloqueaVenta` solo si integrarlos es sencillo. Sin experiencia, niveles ni árboles.
- **B6 Misiones:** los 4 objetivos (Matar, Recoger, Explorar, Interactuar); máx. 3 activas; independientes (sin cadenas ni ramas: `Requiere` solo de mejoras, no de otras misiones); el progreso se consolida al extraer y morir lo descarta; reutilizar ids y eventos existentes, sin lógica especial por misión; HUD discreto; sin editor de misiones.
- **B7 Fabricación:** recetas inmediatas y por datos; empezar con consumibles, curación y algunas piezas; reutilizar inventario, alijo, economía y vendedores (sin otro inventario ni economía); reparación separada de fabricación; sin durabilidad de armas ni modificaciones complejas.

## Fuera de la alfa
Multijugador, networking, reputación, árboles de habilidades, experiencia y niveles, misiones encadenadas o ramificadas, temporizadores de fabricación, durabilidad de armas y modificaciones avanzadas.

## Orden de implementación (un PR por bloque)
B5 progresión (Mejoras + desbloqueo de mapas) → B6 misiones (4 tipos de objetivo) → B7 fabricación (banco de recetas). Cada uno con su prueba en `sim.js` y su prueba manual en `Docs/12`.
