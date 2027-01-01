# 19 — Combate: revisión y base reutilizable (21-dic-2026, fases 94-95)

Revisión del combate tras J0-J2 (`Docs/historico/18`). No se reconstruye nada que funcione. **Leído** = inspeccionado en el JSON. **Simulado** = probado en `Herramientas/val/sim.js`. **Nada está probado en GDevelop.**

## 1. Estado por área

| # | Área | Dónde | Estado | Nota |
|---|---|---|---|---|
| 1 | Daño central | Enemigos: `Enemys.Dano.Pendiente` + `Dano.Tipo` → grupo `Sis_Enemigos_DanoRecibido` (una vez por fotograma; `lsEnemigos.danar` en JS, ADR-028). Jugador: `Player.Dano.Pendiente` + `Fuente` → supervivencia.js (armadura, gracia, aviso; J0-J2) | Funcional | Las dos entradas únicas se respetan; la granada (fase 95) entra por ellas. |
| 2 | Armas y disparo | Sis_Armas: Auto/Semiautomático, cadencia, cargador, `Proyectiles`/`Spread`, críticos, `DatosGame.Proyectiles` | Funcional | Las reglas de acción (J1) deciden si se puede disparar. |
| 3 | Ataques enemigos | Cuerpo a cuerpo: `HitboxEnemys` (una vez por golpe y enemigo); distancia: ataque_distancia.js (`ProyectilEnemigo`, lista en JS, muros, alcance) | Funcional | El patrón de ataque_distancia (lista JS + resto + muros) es el que copia el lanzamiento de granadas. |
| 4 | Proyectiles y colisiones | `Bala` con AdvancedProjectile (`DistanciaMax`, velocidad ≤ 1000); choca con el grupo `Solidos` (incluye `Colisiones`); penetración por `EnemigosAtravesados` | Funcional | `Colision Balas` usa `Wait(0.01)` antes de borrar: una espera asíncrona por bala que toca pared. Sin bug visto; vigilar en Android. |
| 5 | Explosiones y área | **Antes:** solo la vía de perks (`ZonaExplosion`, sin caída ni muros, inerte). **Ahora:** `lsExplosivos` (fase 95) y, desde la fase 96, también la bala (`Proyectiles.<Id>.Explosion`) | Nuevo | La vía vieja se borró en la fase 96. |
| 6 | Armadura, resistencias, durabilidad | supervivencia.js + `lsRobot` (protección, resistencias por estado, chaleco que se desgasta por lo que absorbe; armas por bala) | Funcional | Simulado (fases 62-63). |
| 7 | Vida, muerte y botín enemigo | `Stats.VidaActual` solo por `AplicarDano`; `Sis_Enemigos_Muerte` → `Muriendo`, kills, cuerpo con su `TablaLoot` (loot_enemigos.js), borrado al acabar `death` | Funcional | |
| 8 | Respuesta (feedback) | Jugador: evento único «Aviso de dano recibido» (J0). Enemigo: flash, `SangreImpacto` (0,5 s), número de daño por `Dano.Tipo`. Armas: `Feedback` por arma (sonido, retroceso, temblor `Player.Armas.Temblor`, pausa de impacto) | Funcional | La explosión reutiliza `Player.Armas.Temblor` y `lsSonido`. |
| 9 | Munición, recarga, durabilidad de arma | `Expedicion.ArmaActual` (Cargador/Reserva/Consumir), recarga manual y automática por las reglas de J1; arma a 0 de durabilidad no dispara | Funcional | |
| 10 | Rendimiento y ciclo de vida | Balas, sangre, textos y efectos se borran por tiempo o animación; enemigos filtran por variable antes de cada `ForEach` (fase 23) | Funcional | Granadas y explosiones: listas JS por escena, nada por fotograma salvo lo vivo. |

### Hallazgos que no se cambian ahora (documentados)
- ~~Sangrado de enemigos, `DanoArea`, `Stats.RadioExplosion`, `ZonaExplosion`~~: restos de perks, **borrados en la fase 96** (ver §2).
- **Ruido de la explosión:** la IA oye solo al jugador (`Player.Ruido`); los enemigos dañados se alertan por el daño. Una explosión lejos del jugador no alerta a los que no toca.

## 2. Cambios

- **Fase 94:** `lsEnemigos` v8 `despejado(scene, x0, y0, x1, y1, paso)` = la prueba de línea sin muros que tenía la IA. ia_enemigos la llama igual que antes; las explosiones la usan para que un muro tape.
- **Fase 95:** `lsExplosivos` (Sis_Armas) + granada de fragmentación. Ver §3.
- **Fase 96:** limpieza (restos de perks, variables de enemigo que solo se escribían, selector de mapas viejo) y bala con explosión por datos. Detalle en `Docs/historico/10`.

## 3. Explosiones y granadas (`lsExplosivos`, fase 95)

**Datos.**
- `DatosGame.Explosiones.<Id>`:
  - `Efecto` (qué hace).
  - `Radio`, `Dano` (centro) y `DanoMin` (borde), con caída lineal.
  - `TipoDano` (color del número).
  - `Muros` (0 a 1: cuánto daño quita una pared en medio; 1 = nada pasa, fase 241).
  - `Jugador` (multiplicador del daño al jugador; 0 = no le daña).
  - `VFX` (fase 109; antes `Temblor`, `Sonido` y `Visual`).
- Objeto: `Items.<Id>` de Tipo `arrojadizo`, con `Explosion` y `Lanzar {Alcance, Velocidad, Mecha, Objeto, Animacion, Giro}`.

**Ciclo de vida.**
1. G (acceso Granada, ADR-159): supervivencia.js comprueba `lsMovimiento.puede("Lanzar")`, quita una de la mochila y llama a `lanzar()` hacia `Input.ApuntarX/Y`.
2. `lanzar()` crea el objeto `Arrojadizo` y lo apunta en `runtimeScene.lsArrojados`.
3. `paso()` (cada fotograma en Sis_Armas, quieto en pausa) lo mueve hasta el punto, como mucho `Alcance`. Si choca con un muro de `Colisiones`, se queda ahí.
4. A los `Mecha` s, `explotar()`:
   - borra el objeto;
   - crea el visual (`runtimeScene.lsExplosiones`, que se borra a los `Duracion` s);
   - suena, tiembla y aplica el `Efecto`.
5. Efecto `Dano`:
   - a cada enemigo vivo dentro del radio y sin muro en medio, `lsEnemigos.danar(e, n, TipoDano)`;
   - al jugador solo si `Jugador > 0`, por `Player.Dano.Pendiente` (armadura, gracia y aviso de J0-J2).
6. Nada se guarda: al cambiar de escena, lo que vuela desaparece. El objeto ya se gastó al lanzarlo.

**Añadir otra granada.**
- *Misma mecánica (otro daño, radio o mecha):* copiar `Items.Granada` (o `python3 Herramientas/nuevo_item.py`) y `Explosiones.Fragmentacion` con otro Id. Sin código.
- *Otro efecto (humo, cegadora, incendiaria):* una función nueva en `lsExplosivos.EFECTOS.<Efecto>(scene, x, y, def)` y sus datos.
  - Para el estado incendiario, `DatosGame.Estados` ya sirve de modelo.
  - Para humo o ceguera, la IA necesitará leer algo; eso es trabajo de la IA centralizada.

**Decisiones que afectan a combate e IA.**
- Toda explosión pasa por `lsExplosivos.explotar`.
- Todo daño a enemigos por `lsEnemigos.danar`.
- Toda línea de muros por `lsEnemigos.despejado`.
- Lanzar es una acción más de `Config.Jugador.Acciones` (`Lanzar`; su tecla es la del acceso Granada).
- Una explosión hiere a todos, también a quien la lanza (ADR-157).

**Astraflare: qué se reutilizó.** (leído en el PC del usuario; Astraflare usa solo eventos, sin JS)
- Tomado: los 5 fotogramas de `assets/Explosion Generica` (los mismos que su `Hab_EsferaFuego_Radio`), el sonido `Explosion 10.aac`, el daño en un solo momento, borrar el visual al acabar, el tope de explosiones vivas (16) y el tope de frecuencia del sonido.
- Reescrito: la cola `Temporal.Combate.Explosiones` pasa a ser una llamada directa a `explotar`; su daño por colisión con el sprite escalado (sin caída ni muros) pasa a distancia al centro con caída lineal y `despejado`; `PeticionDano` pasa a `lsEnemigos.danar`; sus presets de temblor pasan a `Player.Armas.Temblor`.
- No tomado: mejoras de run (reacción en cadena, nuclear), `VFX_MiniExplosion` y los presets de hitstop.

**Bala con explosión (fase 96).** `Proyectiles.<Id>.Explosion` = id de `Explosiones`; al disparar pasa a `Bala.ExplosionPropia`. Al cumplirse la penetración contra un enemigo o al chocar con un muro, `lsExplosivos.proyectil` explota donde está, una sola vez. No explota al agotar `DistanciaMax`. Para munición incendiaria, de humo o cegadora: otra entrada en `Proyectiles` + su `Explosiones.<Id>` (con su `Efecto` en `lsExplosivos.EFECTOS`).

