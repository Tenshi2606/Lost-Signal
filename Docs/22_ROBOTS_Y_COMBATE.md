# 22 — Robots, combate, efectos y datos de enemigos (22-dic-2026, fases 106-110)

Pedido: robots con equipo y botín propios, IA de combate, balas fiables, efectos comunes, datos ordenados, robots en los mapas reales.
**Nada de esto está probado en GDevelop**: las pruebas automáticas corren el código real sobre dobles del motor. Tabla para probar: `Docs/12`.

## 1. Qué había (auditoría)
| Tema | Hallazgo | Evidencia |
|---|---|---|
| Balas | `CollisionNP` una vez por fotograma: a 1000 px/s avanza 17 px (60 FPS) o 50 (20 FPS) y un robot mide 9 px | código de `Sis_Enemigos_Balas` y máscaras |
| Balas | La boca del arma puede estar al otro lado de un muro: disparaba a través | `lsArmas.disparar` nacía en el punto `Disparo` |
| Balas | Se miraban antes los enemigos que los muros; la bala vivía `Wait(0.01)` más dentro del muro; una bala perforante hería al mismo enemigo en cada fotograma | mismos eventos |
| Balas | Segundo sistema para `SkornTirador`/`SkornTorreta` (`ProyectilEnemigo`) | bloque «Ataque a distancia» |
| Robots | Disparaban con que hubiera vista: una caja en medio paraba la bala y seguían tirando | la vista solo miraba `Colisiones` |
| Robots | Se quedaban quietos dentro de su franja de distancia; ningún uso de cobertura | `lsIA`, `persigue` + `rango` |
| Datos | `Basico` mezclaba estadísticas, aspecto, IA, combate y botín (17 campos) | `DatosGame.Enemigos` |
| Efectos | Cuatro caminos: polvo (12 eventos), sangre (JS propio), fogonazo (evento), explosiones (JS propio) | `Sis_Jugador`, `Sis_Enemigos`, `Sis_Armas` |
| Audio | El volumen por distancia solo lo tenía el disparo del enemigo; explosiones y golpes sonaban igual en cualquier sitio | `lsSonido` v1 |
| Escena de prueba | Su tilemap conservaba el tamaño de la escena copiada y salía aplastado | `nuevo_mapa.py` no tocaba `width/height` |

## 2. Datos de un enemigo (ADR-041)
Siete categorías; el nombre de cada hueco de `Equipo` es el del jugador.
```
Enemigos.<Objeto>
  Config   {Nombre, Etiqueta 1/0 (0 = no se escribe en el juego), Animaciones, Color, Escala, MiraDerecha}
  Stats    {Vida, Velocidad}
  Equipo   {Arma1, Arma2, Cabeza, Torso, Brazos, Piernas, ...}          ItemId; "" = hueco vacío
  Combate  {Tipo melee|arma, Dano, Cadencia,
            Distancia {Ataque, Minima, Preferida},
            Golpe {Preparacion, Duracion}                                cuerpo a cuerpo
            Arma {Rafaga, Cadencia x, Dispersion grados, VelocidadBala x, Giro}
            Efectos {DanoMin, Estados[], Estructural{}}}                 lo que causa su daño
  IA       {Movimiento melee|rango|fijo, Perfil, Deteccion{}, Patrulla{},
            Tactica {Agresividad 0-1, BuscaCobertura s, Exposicion s, Recuperacion s}}
  Loot     {Tabla, Arma 0-1, Piezas 0-1, Municion {Chance, Min, Max}, Objetos [{ItemId, Chance, Min, Max}]}
  VFX      {Impacto, Muerte, Pasos}                                      Id de DatosGame.VFX; "" = ninguno
```
- `Combate.Dano`: daño del golpe o, con arma, multiplicador del daño del arma. `Combate.Cadencia`: espera entre golpes o pausa entre ráfagas.
- El arma es infinita: el cargador solo marca el ritmo de recarga. `Loot.Municion` da balas del calibre de las armas que lleva; el arma cae **descargada**, así la munición del botín sale solo de ese dato.
- `Arma2`: al vaciar una, saca la otra en vez de recargar (la guardada se recarga sola).
- Migración: `fase107` convierte todos los enemigos y sus lectores a la vez. Los datos de enemigos no se guardan en la partida: las partidas no cambian.

## 3. Balas (ADR-042)
Se conserva el objeto `Bala`, su comportamiento `AdvancedProjectile` y `lsArmas.disparar`. Cambia quién detecta el choque: `lsArmas.balas` recorre el segmento entre la posición anterior y la actual.
1. Primer sólido del segmento (`lsNav.recta`): muros y cajas, los mismos que ve el Pathfinding.
2. Cuerpos que estén **antes** de ese sólido, de cerca a lejos; cada uno una sola vez por bala; penetración como antes.
3. Impacto: explosión o chispa, y se borra en el acto. El primer segmento empieza en el centro del que dispara, no en la boca: un arma metida en un muro choca con él.

## 4. IA de combate
Dentro de `persigue` con `Movimiento: rango`. Sin estados nuevos: las fases son internas.
| Fase | Qué hace | Sale cuando |
|---|---|---|
| Colocarse | Busca un punto a su distancia preferida, con línea de tiro limpia, cerca y mejor si tiene algo sólido al lado | Llega y tiene tiro |
| Expuesto | Quieto disparando | Pasan `Exposicion` s, recarga o le dan → tira contra `1 - Agresividad` |
| Cubrirse | Va al punto más cercano tapado por un muro o una caja y espera `Recuperacion` s (o a recargar) | Vuelve a colocarse. Sin cobertura: cambia de sitio |

`BuscaCobertura` = segundos mínimos entre dos búsquedas. Solo dispara (`IA.Ataca`) con vista **y** línea de tiro. Como mucho una búsqueda de sitio por fotograma entre todos.

## 5. Efectos y sonido (ADR-043)
`DatosGame.VFX.<Id> {Objeto, Animacion, Escala, Color, Duracion s (0 = lo que dure su animación), Emision s, Flujo, Z, Sonido, Temblor}` y la librería `lsFx`: `crear` (uno suelto), `rastro` (pegado a alguien, polvo) y `paso` (limpieza, topes). La usan jugador, enemigos, robots, jefes (`Jefes.<Id>.VFX`), armas y explosiones. `Config.VFX`: tope de efectos vivos, distancia a la que no se crean y los de cada bando.
`lsSonido` v2: posición opcional (volumen por distancia, `Config.Audio.Alcance`) y no repite el mismo sonido dentro de `Config.Audio.Repetir` s.

## 6. Bloques
| Fase | Qué |
|---|---|
| 106 | Balas; fuera el segundo sistema de proyectiles |
| 107 | Datos por categorías, equipo y botín |
| 108 | Efectos y sonido comunes; sin nombres de robots; recarga audible |
| 109 | IA de combate |
| 110 | Sin tiradores ni `Prueba_IA`; robots en Gasolinera y Mina |
