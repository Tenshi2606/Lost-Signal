# 22 — Robots, combate, efectos y datos de enemigos (22-dic-2026, fases 106-110)

Pedido: robots con equipo y botín propios, IA de combate, balas fiables, efectos comunes, datos ordenados, robots en los mapas reales.
**Nada de esto está probado en GDevelop**: las pruebas automáticas corren el código real sobre dobles del motor. Tabla para probar: `Docs/12`.

> Fase 131: `Combate.Arma.Azar` y `.Proyectil`, `IA.Alarma` y `Combate.Tipo = "ninguno"` están en `Docs/28` §5.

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
  Stats    {Vida, Velocidad, Aturde y Peso (opcionales, 1: cuánto aguanta que lo aturdan o empujen)}
  Equipo   {Arma1, Arma2, Cabeza, Torso, Brazos, Piernas, ...}          ItemId; "" = hueco vacío
  Combate  {Tipo melee|arma, Dano, Cadencia,
            Distancia {Ataque, Minima, Preferida},
            Golpe {Preparacion, Duracion}                                cuerpo a cuerpo
            Arma {Rafaga, Cadencia x, Dispersion grados, VelocidadBala x, Giro, Recarga x}
            Efectos {DanoMin, Estados[], Estructural{}}}                 lo que causa su daño
  IA       {Movimiento melee|rango|fijo, Perfil, Deteccion{}, Patrulla{},
            Tactica {Agresividad 0-1, BuscaCobertura s, Exposicion s, Recuperacion s}}
  Loot     {Tabla, Arma 0-1, Piezas 0-1, Municion {Chance, Min, Max}, Objetos [{ItemId, Chance, Min, Max}]}
  VFX      {Impacto, Muerte, Pasos}                                      Id de DatosGame.VFX; "" = ninguno
```
- `Combate.Dano`: daño del golpe o, con arma, multiplicador del daño del arma. `Combate.Cadencia`: espera entre golpes o pausa entre ráfagas.
- El arma es infinita: el cargador solo marca el ritmo de recarga. `Loot.Municion` da balas del calibre de las armas que lleva; el arma cae **descargada**, así la munición del botín sale solo de ese dato.
- `Arma2` (hoy ninguno la lleva: el usuario quiere un arma por robot, fase 112): al vaciar una, saca la otra en vez de recargar.
- Los huecos de `Equipo` son las casillas que se ven al saquearlo (`Docs/23` §5).
- Migración: `fase108` convierte todos los enemigos y sus lectores a la vez. Los datos de enemigos no se guardan en la partida: las partidas no cambian.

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

Datos de hoy: Guardia prudente (0,3), Asalto intermedio (0,5), Escopeta agresivo (0,9, no le importa estar expuesto). El balance está sin probar en el juego.
Las cajas no tapan la vista pero sí las balas: detrás de una, el robot te ve, no te dispara y cambia de sitio.

## 5. Efectos y sonido (ADR-043)
`DatosGame.VFX.<Id> {Objeto, Animacion, Escala, Color, ColorFin, Cantidad, Flujo, Baja, Duracion s (0 = lo que dure su animación), Z, Sonido, Temblor}` y la librería `lsFx`: `crear` (uno suelto), `rastro` (polvo de quien anda), `de` (qué efectos tiene cada uno) y `paso` (limpieza, topes, ambiente).
Orden de quién manda: `Config.VFX.Jugador/Enemigo` < `Enemigos.<X>.VFX` < `Jefes.<Id>.VFX`. Las armas usan el `Fogonazo` y el `Casquillo` de su familia (`Config.Familias`) y `Config.VFX.Muro`; las explosiones, `Explosiones.<Id>.VFX`; un mapa, `Mapas.<Id>.Ambiente` (hoy, chispas de cable en Gasolinera y Mina).
Sustituye a: los 12 eventos del polvo y su instancia en cada escena, `Config.EfectosEnemigo`, el evento del fogonazo y el visual propio de las explosiones.
`lsSonido` v2: posición opcional (volumen por distancia, `ConfigGame.Audio.Alcance`) y no repite el mismo sonido dentro de `ConfigGame.Audio.Repetir` s. Los disparos también pasan por ella. Recarga: `Sonidos.Recarga`, `RecargaFin` y `CambioArma` suenan con el temporizador real del arma.

## 6. Bloques
| Fase | Qué | Guion |
|---|---|---|
| 106 | Sin tiradores, `ProyectilEnemigo` ni `Prueba_IA`; robots en Gasolinera y Mina; laboratorio fuera del proyecto | `fase106_sin_tiradores.py` |
| 107 | Balas por tramo recorrido | `fase107_balas.py` |
| 108 | Datos por categorías, `Arma2`, botín; sin nombres encima | `fase108_datos_enemigos.py` |
| 109 | Efectos y sonido comunes, recarga audible | `fase109_vfx_sonido.py` |
| 110 | IA de combate | `fase110_ia_combate.py` |

## 7. Robots en los mapas
| Mapa | Dónde | Quién | A quién sustituye |
|---|---|---|---|
| Gasolinera | (512, 192) y (1312, 448) | Guardia | tiradores |
| Mina | (1184, 192) | Guardia | tirador |
| Mina | (1792, 480) | Asalto | tirador |
| Mina | (1248, 1088) | Escopeta | tirador |
| Mina | spawner `Ascensor_B` | Asalto | tirador |

> Fase 129: Gasolinera y Mina ya no existen. Los robots están ahora en el Nivel 0 (1 Guardia) y el Nivel 1 (3 Guardia, 1 Asalto, 1 Escopeta); las posiciones, en el editor.

Los encuentros de zona (`Encuentros`) también pueden sacar robots, con poco peso. La Mina, más difícil, tiene los fuertes.

## 8. Comprobado sin motor
`val/sim.js` (código real sobre dobles) y `val/navegacion.js` (modelo del Pathfinding + un minuto de combate por robot): el prudente pasa 7-20 s de 60 a cubierto, el agresivo 1-4 s, ninguno dispara con la bala tapada. Con `--publica` (sin la función interna de los márgenes, que tu versión sí tiene) falla 1 sala de 15: un enemigo pisa 6 px de una caja.
