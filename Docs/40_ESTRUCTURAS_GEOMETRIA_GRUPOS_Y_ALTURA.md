# 40. Estructuras, geometría, grupos de enemigos y altura (fases 290 a 292)

Sigue a `Docs/39`. Todo está en los tres mapas de demostración (Búnker, Páramo, Base militar). Los demás mapas no cambian.

## 1. Catálogo de estructuras (ADR-170)

`Herramientas/niveles/estructuras.py`. 26 estructuras en 10 familias (`FAMILIAS`).

| Campo | Para qué |
|---|---|
| `Categoria`, `Papeles` | familia y en qué sectores puede ir |
| `Plano` | filas de letras; mide 8n − 1 tiles. `.` suelo, `C` caja, `L` luz, resto en `LETRAS` y `PROPS` |
| `Zona`, `Suelo` | zona de botín (`DatosGame.ZonasBotin`) y tile del suelo |
| `Cajas` | tipos de `Contenedores`; una lista dentro = uno al azar |
| `Cambia` | `{letra: [variantes]}`: cada letra puede salir cambiada (estantería llena o vacía) |
| `Giros` | posturas permitidas; sin él, las 8 |
| `Tropa`, `Guardia` | quién la guarda y en qué parte de los planos |

En una ficha, `CASAS.Tipos` admite un nombre o `"@Categoria"`. Dos filas y columnas del borde quedan libres en los huecos de puerta (`val/planos.py`).

**Contenedores nuevos** (`Herramientas/arte_props.py`): estantería de mercancía, herramientas, suministros y saqueada; vitrina médica; armero militar. Usan las tablas de botín que ya había.

**Tiles:** filas 8 a 11 del atlas (64-95), solo en temas con `PALETA.Props`. **Son provisionales**, dibujados por código. Para el dibujo final, pintar encima de `assets/mundo/Nivel_<Tema>_Tiles.png` (32 px, misma posición). Pendientes de arte definitivo: estantería, palé, depósito, máquina, servidores, transformador, armero, tuberías, muro derruido, tanque, escritorio, camilla, sacos, cama, sofá, mesa de laboratorio, cinta, banco, plataforma, escalera, barandilla, borde de roca, rampa, terreno elevado, ocho detalles de suelo y los seis contenedores (abierto y cerrado).

## 2. Geometría

- `MASCARA` en la ficha: una cadena por fila de celdas, `.` = macizo. Da alas, patios y siluetas irregulares.
- `CORREDOR` 0-1 en las reglas de un sector: parte de sus celdas son pasillos con codos.
- Tamaños: Búnker 17 x 11 celdas, Páramo 18 x 10 (alargado), Base 18 x 12.

## 3. Grupos de enemigos (ADR-171)

`DatosGame.Grupos.<Id>` {`Encuentro`, `Papeles`, `Sitio` Libre/Caja/Buena/Terminal, `Conducta` Guardia/Ronda/Emboscada, `Radio` casillas, `Chance`, `Peso`, `Lejos`, `Max`}. El mapa dice cuáles usa en `Reparto.Enemigos.Grupos`. Los pone `lsReparto` (pieza Grupos) dentro del mismo cupo por sector que los encuentros: no suben la densidad. Los tres mapas tienen ahora 2 guardias fijos en vez de 7 para dejar sitio. Las rondas cuentan para `Patrullas.Max`.

Una emboscada es un guardia quieto en un rincón mirando al sitio; no hay comportamiento de IA nuevo.

## 4. Altura simulada (ADR-172)

Un nivel más, hecho con tiles: `ELEVADO` (suelo de arriba), `UNE` (escalera o rampa) y un borde que choca pero deja ver y disparar. No hay 3D, ni ventaja de tiro desde arriba, ni pasar por debajo. La IA, las colisiones y la cartografía no cambian. `val/planos.py` falla si a lo elevado se llega sin subir.

Estructuras: `Pasarela` (escaleras) y `Loma` (rampas). Con segunda altura: `Meseta` y `Cresta` (`Docs/41` §6).

En el motor sin ventana, un enemigo subió la escalera del Búnker (planos B y C) y llegó a lo alto sin entrar en muro. En la loma del Páramo llegó en una prueba y en otra, con otro destino, no llegó en el tiempo dado (sin entrar en muro). **Probarlo a mano** (`Docs/12`).

## 5. Sin comprobar

Nadie ha jugado estos mapas. FPS y carga sin medir. Los Niveles 0 y 1 no se tocan.
