# 27 — Puertas (fase 130, 22-dic-2026)

Pedido por el usuario. Decisión en `07` (ADR-063); pruebas en `12`. **No probado en GDevelop**: solo simulación.

> Fase 131: el jugador pegado a una puerta ya no impide cerrarla; solo si está en medio del hueco.

## 1. Qué hace una puerta
- Se abre y se cierra con la tecla de interactuar (F). Se dibuja deslizando sus hojas dentro del muro.
- **Cerrada tapa** el paso, la vista de los enemigos, las balas, las granadas y la luz. El ruido la atraviesa.
- No se cierra encima de nadie. Si se rompe, queda abierta para siempre.
- Lo que le pase dura toda la expedición, también al ir a otro nivel y volver: `Expedicion.Mapas.<Mapa>.Puertas.<Id> {Abierta, Vida}`.

## 2. Tipos (`DatosGame.Puertas.<Tipo>`)
| Tipo | Vida | La abren los robots | Se cierra sola |
|---|---|---|---|
| Madera | 60 | sí | no |
| Metal | 180 | sí | a los 6 s |
| Blindada | irrompible (0) | no | a los 8 s |

Campos: `Nombre`, `Vida` (0 = irrompible), `Robots` 1/0, `Duracion` (s en abrirse), `Cierra` (s; 0 = no), `Sonidos {Abrir, Cerrar, Golpe, Romper}`.

**Tipo nuevo**, sin tocar eventos ni código:
1. `python3 Herramientas/nueva_puerta.py Lost_Signal_Extraction.json Lost_Signal_Extraction.json Cristal '{"Nombre":"Puerta de cristal","Vida":20}' '[120,190,200]'` (GDevelop cerrado). Dibuja las imágenes provisionales y la da de alta.
2. En GDevelop, poner el objeto `Puerta` en el mapa y elegir en la instancia la animación `Cristal_H` (en un muro horizontal) o `Cristal_V` (vertical). Va en un hueco de 2 tiles, con muro a los dos lados, y en Z 4. Su `Id` es opcional.
3. `val/mapa.py` avisa si está mal puesta y `val/datos.py` si le falta algo.

Arte definitivo: pintar encima de `assets/mundo/puertas/`, o cambiar los fotogramas en GDevelop. El primero es cerrada, el penúltimo abierta y el último rota; en medio, los que quieras. Lo que tapa es su máscara de colisión.

## 3. Qué hace cada enemigo (`DatosGame.Enemigos.<X>.IA.Puertas`)
| Valor | Quién | Qué hace |
|---|---|---|
| `"abre"` | los tres robots | se para delante, la abre y sigue; no las blindadas |
| `"rompe"` | Skorn bruto (y su jefe) | la golpea a su ritmo y con su daño hasta tirarla; no las blindadas |
| `""` | los demás | para él es un muro: pierde la ruta, te busca donde te notó y vuelve a su puesto |

Quien sabe pasar puertas prefiere un rodeo corto a abrir una (coste 8 celdas de 16 px). Si otro la abre o la rompe, los demás pasan.

## 4. Cómo está hecho
- `lsPuertas` (evento externo `Sis_Puertas`) y el objeto `Puerta`, que lleva «Obstáculo de pathfinding».
- Solo mientras un enemigo pide su ruta (`lsIA.ir`), las puertas que sabe pasar dejan de contarle como muro. Es un cambio de un dato, sin buscar rutas de más.
- Coste por fotograma: un recorrido por la lista de puertas de la escena (unas 50). Solo se redibujan y recalculan la luz las que se están moviendo.
- `lsPuertas.abrir / cerrar / golpear(scene, puerta, daño)` sirven para otros sistemas.

## 5. Lo que no hace (sin pedir)
- Tus balas y explosiones no rompen puertas; el Santuario no tiene puertas.

## 6. Llaves (fase 152, ADR-090)
- Variable de instancia `Llave` = Id de un objeto de `Tipo: "llave"`; vacía = puerta normal. `Candado` y `Acceso` son irrompibles y tienen su dibujo.
- La llave se gasta (`Puertas.<Id>.Llave` = 1) y desde entonces se abre como las demás esa expedición. Los enemigos no la abren ni la rompen mientras esté cerrada con llave.

**Con un amigo (fase 218):** abrir, cerrar o romper una puerta se ve igual en las dos pantallas (`lsEspejos`). Las llaves son de cada uno.
