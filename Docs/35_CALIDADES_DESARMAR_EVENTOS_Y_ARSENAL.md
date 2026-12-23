# Calidades, desarmar, eventos de mapa y arsenal (fases 158-161)

Último bloque de contenido antes del pulido. Nada de esto se ha probado en GDevelop: tabla de pruebas en `Docs/12`.

## 1. Seis calidades (ADR-093)
`DatosGame.Rarezas.<0-5>` {Nombre, Color, Rayo}. Es el único sitio con los colores: casilla del inventario, arrastrar, comparar, suelo, contorno, rayo, tienda, mesa y resultados leen de ahí (`lsInv.rareza`, `lsInv.casilla`).

| N.º | Nombre | Inglés | Color | En el suelo |
|---|---|---|---|---|
| 0 | Común | Common | gris | solo un charco de luz |
| 1 | Mejorado | Improved | verde | rayo bajo |
| 2 | Raro | Rare | azul | rayo |
| 3 | Épico | Epic | morado | rayo alto |
| 4 | Legendario | Legendary | dorado | rayo alto y ancho; la casilla late |
| 5 | Anómalo | Anomalous | rojo | el mayor; la casilla late |

Cada objeto dice la suya en `Items.<Id>.Rareza`. Se repartieron todas de nuevo entre 0 y 5.

## 2. Desarmar (ADR-094)
- Módulo **Banco de desguace** (`Modulos.Desguace`), 80 créditos y sin requisitos: se puede tener desde el principio. Su máquina está en la chatarrería. F abre el panel `desarmar`.
- Se desarman armas, piezas, complementos, accesorios y mochilas del alijo y de la mochila (`Config.Desarme.Tipos`). El kit no; lo comprado sí, y su material tampoco se vende hasta extraer.
- El material vale una parte del objeto: 60 % en el nivel 1, 80 % en el 2 y 100 % en el 3 (`Efectos.Desarme`). Qué material, según la calidad: `Config.Desarme.Materiales.<calidad>` [{ItemId, Parte}].
- Vuelven también las balas y los accesorios que llevara montados. Desde Épico pide un segundo clic.
- `val/datos.py` no deja que el total pase de 1: si no, fabricar y desarmar daría dinero.
- Materiales nuevos: Cristal de energía (Legendario) y Fragmento anómalo (Anómalo).

## 3. Eventos de mapa (ADR-095)
- `DatosGame.Eventos.<Id>` {Texto, Desde {Min, Max} segundos, Acciones [...]}. Las acciones son las mismas que las de las misiones (`Docs/32` §4), más `Pelea` y `Botin`. Sin `Donde`, todas van al sitio de la primera.
- `Mapas.<Id>.Eventos` {Min, Max, Lista [{Evento, Peso}]}: cada mapa tiene su lista. Si el mapa ya tiene jefe, los eventos que traen otro no entran en el sorteo (fase 186). Se sortean una vez por expedición al pisarlo y siguen igual al volver por un portal (`Expedicion.Mapas.<Mapa>.Sorteo`).
- `Marca: 1` lo señala con una flecha naranja (las misiones, en amarillo).

| Evento | Qué pasa | Nivel 0 | Nivel 1 |
|---|---|---|---|
| `Pelea_Bandos` | dos escuadras de robots se disparan | 3 | 4 |
| `Suministros` | cae una caja de suministros | 3 | 2 |
| `Nido` | botín rico con dos grupos de Skorn | 3 | 2 |
| `Convoy` | carga de seguridad con una patrulla pesada | no | 3 |
| `Caceria` | una escuadra va a por ti | 1 | 3 |
| `Jefe_Capataz` | aparece el Capataz Skorn | 1 | 2 |
| `Jefe_Alfa` | aparece el Vástago Alfa con escolta | no | 2 |

Los números son pesos. Salen entre 0 y 2 por mapa.

**Probar uno:** `ConfigGame.Debug.Evento` = su Id. Sale ese a los 3 segundos y ningún otro. Dejarlo vacío al terminar.

### Pelea entre bandos
- `DatosGame.Bandos.<Id>` {Color}: Centinelas (azul) y Renegados (rojo). El bando va en el Id del enemigo (`..._Bando<Id>_<n>`), así vuelve con el mapa.
- Cada uno ataca al más cercano entre su rival y tú. Contigo a más de `Config.Bandos.Distancia` px no empiezan: la pelea te espera.
- Sus balas hieren al otro bando y a ti, no al suyo. Los números del daño entre ellos salen en gris; esas muertes no cuentan para ti ni para las misiones, pero el cuerpo queda para registrarlo.
- Límites: solo enemigos con arma (`val/datos.py` lo comprueba) y entre ellos no se lanzan granadas.

## 4. Arsenal (ADR-096)
30 armas. Las 20 nuevas:

| Arma | Recuerda a | Calibre | Calidad |
|---|---|---|---|
| G-21 Rata | pistola reglamentaria | 9mm | Mejorado |
| Zumbador | pistola ametralladora | 9mm | Mejorado |
| Recortada | escopeta de dos cañones | 12g | Mejorado |
| Águila .50 | pistola pesada | 9mm | Raro |
| MK5 Avispa | MP5 | 9mm | Raro |
| VK-47 | AK-47 | 7.62 | Raro |
| F1 Clarín | FAMAS | 5.56 | Épico |
| MR-4 Lince | M4 | 5.56 | Épico |
| Víbora V | Vector | 9mm | Épico |
| P-50 Colmena | P90 | 9mm | Épico |
| L-9 Halcón | fusil de cerrojo, mira telescópica | 7.62 | Épico |
| Pulso P-1 | original: pistola que atonta | célula | Épico |
| C-17 Cicatriz | SCAR | 7.62 | Legendario |
| MG-6 Martillo | M60, 100 balas | 7.62 | Legendario |
| Láser Prisma | original: rayo que atraviesa | célula | Legendario |
| Bobina Arco | original: relámpagos de cerca | célula | Legendario |
| Behemot | fusil antiblindaje, mira telescópica | 7.62 | Anómalo |
| Cañón Nova | original: plasma que explota | célula | Anómalo |
| Mando Cero | original: un mando a distancia que apaga robots | célula | Anómalo |
| Desgarrador | original: esquirlas de otra parte | célula | Anómalo |

- **Energía:** calibre nuevo `Energia` (Célula de energía). Se encuentra, la vende el Armero con licencia y se fabrica con una batería y 2 cables.
- **Conseguirlas:** cajas y salas según su calidad, jefes, Armero (Rata, Recortada, Avispa y VK-47) y robots, que ahora sacan su arma al azar (`Combate.Arma.Azar`) y a veces la sueltan. Se fabrican con plano Lince, Halcón, Cicatriz, Prisma, Nova y Desgarrador.
- **Dibujos:** provisionales, hechos por `Herramientas/arte_armas.py` (cada arma es una lista de rectángulos). También Revólver, Carabina y Escopeta automática tienen ya el suyo. Definitivos: pintar encima de `assets/armas/<Id>.png` y `assets/iconos/<Id>.png`.
- **Sonidos:** uno por arma en `Herramientas/sonidos.py`.
- El HUD y las misiones dicen el nombre del arma, no su Id (`lsInv.nombreArma`).
