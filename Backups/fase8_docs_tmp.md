
## Fase 7 (12-dic-2026): enemigos por detección, robot por partes

- IA en un solo JS (`ia_enemigos.js`, Sis_Enemigos): `DatosGame.Enemigos.<Obj>.Deteccion` (Vision, Angulo, Oido, Perder, Olvido, Correa). Muros de `Colisiones` tapan la vista. Estados `IA.Estado`: guardia → persigue → busca → vuelve. `MiradaInicial` por instancia. `ConfigGame.Debug.ConosEnemigos = 1` dibuja los conos. Pathfinding celda 8.
- Objetos de robot: Cinta, KitReparacion, PantallaRepuesto, PlacaBlindaje, Bateria (Tipo `reparacion`). Venda/Botiquin se convierten al cargar.
- Mapa Gasolinera 52×30: almacén y patio al este, 10 guardias, 2 zonas de spawn.

## Fase 8 (12-dic-2026): salud y equipo modulares, piernas, piezas internas, táctil

- `DatosGame.Jugador.Partes`: Cabeza 30 (vital), Torso 60 (vital, <50 % = mitad de regen de stamina), Piernas 40 (no vital, <50 % = 65 % de velocidad). Peso = probabilidad de recibir el golpe.
- `DatosGame.Jugador.Equipo`: huecos Arma1, Arma2 y uno por parte para piezas internas (Tipo `pieza`: `Parte`, `BonusMaxima`, `Armadura` 0-1). Piezas: BlindajePantalla, ChasisReforzado, PlacaTitanio, ServosCarga.
- `salud.js` (Sis_Jugador, grupo "Salud modular") calcula `Player.Partes`, `Vida.Actual/Maxima/Resumen` y efectos; dos eventos copian a Health (SetMaxHealth / SetHealth). `reparacion.js` (Sis_Jugador_Mapa) reparte el daño (con armadura) y repara.
- Inventario: panel ESTADO con hueco de pieza + barra por parte (también en el Santuario). Arrastrar pieza al hueco = equipar; objeto de reparación a la barra = reparar al cerrar.
- Apuntado unificado `Input.ApuntarX/Y` (arma y flip ya no leen el cursor). Controles táctiles (`controles_tactiles.js`, al final de Sis_Input, capa `Controles`): joystick izquierdo + botones de `DatosGame.Config.Tactil.Botones`, auto-apuntado al enemigo más cercano. Interruptor `Toggle_Tactil` en Opciones (pausa y menú principal), guardado en `ConfigGlobal` `Controles/Tactil` → `ConfigGame.Input.Tactil`.
- Guardado: `Perfil.Equipo` tiene todos los huecos; `carga_aplicar` carga solo lo que encaja en su hueco (guardados viejos sin huecos nuevos cargan bien). `VersionActual` sigue en 3 (cambio compatible).
