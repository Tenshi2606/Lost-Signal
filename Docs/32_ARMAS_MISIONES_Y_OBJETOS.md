# Armas por datos, misiones, botín suelto y objetos (fases 141-145)

Nada de esto se ha probado en GDevelop: tabla de pruebas en `Docs/12`.

## 1. Armas y accesorios (ADR-079)
- `Armas.<Id>` + `Items.Arma_<Id>`. Lo que un arma no declara sale de `Config.ArmaBase` {Aturde, Critico, Penetracion, Proyectiles, Spread, Ruido}. `Armas.<Id>.Dibujo` = animación de otra arma: un arma nueva no necesita sprite.
- Orden de las cuentas (`lsInv.statsArma`): base + arma → `Pon` de los accesorios (cambia textos: `TipoDisparo`, `TipoProyectil`) → proyectil → `Mult` y `Suma`. Un accesorio puede tocar cualquier stat, también los que el arma no declara.
- Ranura `Nucleo`: lo que cambia cómo se comporta el arma (pulso = aturde, explosivo, automático, perforante, crítico). Un accesorio de «Sobrecarga» = un núcleo con `Suma {Aturde}`.
- Semiautomáticas con ratón: disparan **al apretar**; `Config.Gatillo.Memoria` guarda un clic hecho justo antes de poder disparar. Táctil: igual que antes.
- Clic izquierdo sobre un objeto: Inspeccionar, Soltar y, en un arma cargada, Sacar balas (`lsInv.descargar`: van a la mochila; lo que no cabe se queda en el arma). Vaciarla a mano no lanza la recarga automática.

## 2. Aturdir y esquivar
- `lsEnemigos.aturdir(e, s)`: quieto y sin atacar. Lo usan las explosiones (`Explosiones.<Id>.Aturde` s) y las balas (`Aturde` del arma). Después es inmune `Config.Aturdir.Inmune` s, para que no se pueda encadenar. Aguante: `Enemigos.<X>.Stats.Aturde` y `Jefes.<X>.Aturde` (x la duración; 0 = no se aturde).
- `Config.Jugador.Rodar.Inmune = 1`: mientras ruedas no recibes daño. Animación provisional `roll` (`assets/jugador/roll1-4.png`).

## 3. Kit inicial (ADR-080)
- `Config.KitBasico.Condiciones.Renueva = "Extracciones"`: tras pedirlo no vuelve hasta que extraigas una vez. Si mueres con él, hay que extraer antes de pedir otro (se puede entrar sin arma o con lo que tengas). `SinArma` sigue valiendo.
- Sus objetos llevan `Estado.Kit`: valor de venta 0 y no se apilan con los normales. Sus balas se siguen contando dentro del cargador (`BalasKit`), así que pasarlas por el arma no las limpia.

## 4. Misiones (ADR-081)
Una misión es `Misiones.<Id>` y su id en `Vendedores.<Npc>.Misiones`. Contrato completo: cabecera del bloque «Misiones» (Sis_Objetos).

| Campo | Qué hace |
|---|---|
| `Objetivos [{Tipo, Cantidad, filtros}]` | cada Tipo es un suceso; el filtro que no se pone vale para todos y una lista vale para cualquiera |
| `Secuencial: 1` | los objetivos van en orden |
| `Repetir: 1` | contrato: se puede volver a aceptar |
| `Requiere` | mejoras, `"Modulo:Nivel"` u **otras misiones** (cadenas). También vale en `Mapas.<X>.Requiere`, ventas y recetas |
| `Desbloquea` / `Recompensa.Mapas` | mapas que aparecen en el selector al aceptarla / al entregarla |
| `Eventos [...]` | lo que pasa en un mapa mientras la misión está activa |

Tipos de hoy: Matar {Enemigo, Jefe, Arma, Mapa}, Recoger {ItemId}, Explorar {Mapa, Zona}, Interactuar {Mapa, Id}, Hablar {Npc, Mapa}, Llegar {Mapa}, Extraer {Mapa}, Fabricar {Receta, ItemId}.
**Tipo nuevo:** `game.lsMisiones.evento("Tipo", {datos})` donde ocurra + `Config.Misiones.Tipos.<Tipo>` (sus filtros) + `Textos.Misiones.<Tipo>` (es/en).

Eventos: `{Mapa, Objetivo, Accion, Donde, Marca, ...}`.
- `Objetivo` = solo mientras ese objetivo esté pendiente. `Marca: 1` lo señala en pantalla (rombo, o flecha en el borde).
- `Accion`: Npc {Npc, Texto}, Encuentro {Encuentro o Jefe, Alerta}, Item {ItemId}, Mensaje {Texto}, Descubrir {Mapas}, Cinematica {Cinematica}. Acción nueva = una función en `ACCIONES`.
- `Donde`: `{X, Y}`, `{Zona}`, `{Botin}` (va al sitio que le toca al objeto) o nada (un punto de patrulla al azar a más de `Config.Misiones.Lejos` px).

Ejemplo completo (hablar con alguien y luego recuperar algo): `Misiones.Mis_Archivista`.
Lo ganado en una expedición se asegura al extraer; en el Santuario, al momento. Lo del kit no sirve para entregar.

## 5. Botín suelto (ADR-082)
`ZonasBotin.<Id>.Suelto` y `Mapas.<Id>.Suelto` = {Tabla, Min, Max}. Al entrar por primera vez en un mapa reparte de Min a Max tiradas de esa tabla; el sitio de cada objeto (mesa, estantería o suelo) sale de `Docs/33` §5. La tabla da el tema y lo valioso es una entrada de poco peso. Después son objetos del suelo normales: se conservan al cambiar de mapa.

## 6. Objetos e iconos (ADR-083)
- 52 objetos nuevos: materiales, cosas sueltas y valiosas por tema, tratamientos, granada de pulso, complementos, 9 accesorios (5 núcleos) y 3 armas. Se usan en 14 recetas, tiendas, tablas de botín y misiones.
- `python3 Herramientas/iconos.py Lost_Signal_Extraction.json` dibuja un icono provisional a todo objeto sin `Icono`. Dibujo definitivo: pintar encima de `assets/iconos/<Id>.png`.
