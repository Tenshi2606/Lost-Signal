# Objetos comprados, recogida, rayo del botín, sitios y planos (fases 146-150)

Nada de esto se ha probado en GDevelop: tabla de pruebas en `Docs/12`.

## 1. Objetos comprados (ADR-084)
- Lo que compras lleva `Estado.Comprado` (punto naranja en el inventario; gris = kit). Ningún vendedor lo compra hasta que **extraes** con ello: `lsInv.limpiaMarca` lo quita en «Extraido». Todo lo demás sí se puede: usarlo, montarlo, fabricar, entregarlo en una misión o tirarlo.
- La marca sigue al objeto: no se apila con los normales, pasa al suelo y vuelve (`ItemRecolectable.Kit` = 1 kit, 2 balas del kit, 4 comprado) y se guarda. Lo fabricado con algo marcado sale marcado, y al pagar con materiales se gasta primero lo marcado.
- Motivo de un «no se vende»: `lsComercio.noVende(e)` = "Comprado", "DelKit", "NoCompra" o "".
- Límite: las balas compradas pierden la marca si las metes en un arma encontrada y las sacas.
- El precio del trato se calcula en el mismo fotograma que se dibuja, no solo al soltar.

## 2. Misiones
`lsMisiones.cuanto` suma almacén y mochila; `entregar` gasta primero la mochila.

## 3. Recogida e interacción (ADR-085)
- `Input.Tocar` = clic derecho o un toque nuevo. Con el ratón encima de un objeto, caja, cuerpo o puerta, ese es el elegido (contorno) y el clic derecho lo usa. El clic izquierdo solo dispara.
- Puertas, cajas, cuerpos y suelo pasan por el mismo selector (`FUENTES` de `Sis_Contenedores`): F siempre usa lo señalado o, si no señalas nada, lo mejor que haya cerca. Una puerta abierta o una caja vacía van las últimas. La rueda cambia de objetivo.
- Varios clics seguidos hacen cola; mantener F va recogiendo lo que haya cerca. No se coge a través de una pared.
- Datos: `Config.Saqueo.AlcanceSenalar` (cuánto más lejos llega lo señalado) y `Config.Saqueo.Recogida.Andando` (1 = andar no la corta).

## 4. Rayo del botín (ADR-086)
- Un objeto del suelo o un cuerpo sin registrar lanza un rayo con el color de su **mejor** rareza, dibujado sobre la luz del nivel, y además ilumina alrededor. `Config.Rayo.Rareza.<n>` {Alto, Ancho, Luz px}; lo común no tiene rayo (`Alto` 0).
- El botín de un enemigo se decide al morir, no al abrir el cuerpo: si no, el rayo no sabría qué hay. El cuerpo sigue sin decir si está vacío hasta que lo registras.
- `Config.Rayo.Distancia`: más lejos no se dibuja.

## 5. Dónde aparece cada objeto (ADR-087)
- `Temas.<T>.Sitios` {Mesa: [tiles], Estanteria: [tiles]}. `Config.Sitios.<Tipo>` = sitios de ese tipo de objeto; `Items.<Id>.Sitio` manda sobre su tipo. Sitios: `Mesa`, `Estanteria`, `Suelo` (pegado a un muro o mueble, lejos de puertas y salidas).
- Un objeto por mueble. Si en la zona no queda un sitio válido, se vuelve a tirar la tabla (5 veces) y si no, no sale.
- Un sitio nuevo (cama, nevera) = su lista de tiles en `Temas.<T>.Sitios` y su nombre en `Config.Sitios`.

## 6. Planos (ADR-088)
- `Items.Plano_<X>` con `Tipo: "plano"` y una receta con `Requiere: ["Plano_<X>"]`. «Inspeccionar» en el Santuario lo gasta, lo apunta en `Perfil.Planos` y abre la receta. En expedición no se puede: hay que extraerlo. Uno repetido no se gasta y se vende.
- Icono provisional: `python3 Herramientas/iconos.py Lost_Signal_Extraction.json` dibuja una hoja azul con lo que enseña a fabricar.
- Hay 8. Las 20 recetas de antes siguen abiertas para todos.

## 7. Decoración sin gastar rendimiento
- **Tiles** para todo lo que no se mueve (mesas, estanterías, manchas, cables): un tilemap se dibuja de una vez, da igual cuántos tiles tenga. Sólido = casilla de colisión en el atlas, sin objeto aparte.
- **Sprites** solo para lo que se abre, se rompe o se anima. Cada uno se comprueba y se dibuja por separado.
- Mueble nuevo: dibujarlo en el atlas de los temas (`nuevo_tema.py`, función `mueble`) y ponerlo en los planos de `VersionesSala`, para que las salas varíen solas.
- Un mueble de varias casillas son varios tiles, no un objeto grande. Lo alto que tapa la vista: `Alto` (`Docs/30`).
