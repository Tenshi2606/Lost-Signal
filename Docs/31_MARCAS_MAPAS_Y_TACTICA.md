# 31 — Marcas de combate, descubrir niveles y táctica de los enemigos (fases 138-140, 22-dic-2026)

Nada de esto se ha probado en GDevelop. Qué probar: `Docs/12`.

## 1. Marcas de combate (`lsMarcas`, fase 138)
- **De qué lado te dan:** arco rojo alrededor del jugador, hacia quien le ha dado. Una bala señala a su origen; una explosión, a su centro; un golpe cuerpo a cuerpo, al enemigo más cercano con ese nombre. Sangrados y explosiones a tus pies no tienen lado y no sacan arco. Un golpe que no entra (gracia, rodar inmune) tampoco.
- **Acierto y muerte:** cruz blanca corta al dar a un enemigo; roja, más grande y con aro al matarlo. Cada una con su sonido.
- **Datos:** `Config.Marcas.{Dano, Acierto, Muerte}`. `Dura = 0` apaga una. Sonidos: `Sonidos.Acierto` y `Sonidos.Baja` (provisionales, hechos por código).

## 2. Descubrir niveles y selector (`lsExpediciones` v6, fase 139)
- Se empieza con lo que haya en `Config.Expediciones.Salidas` (hoy, el Nivel 0).
- **Llegar** a un nivel lo descubre, aunque luego mueras. Si es `Mapas.<Id>.Fija = 1`, queda abierto en el selector; con `0` se ve su ficha, pero solo se llega por portal.
- **Misión:** `Misiones.<Id>.Desbloquea ["<Mapa>"]` da la ubicación al aceptarla y abre el mapa aunque no sea fijo ni tenga portales.
- `Mapas.<Id>.Requiere` sigue mandando: un nivel con `Requiere` sin cumplir sale «Bloqueado». Hoy ninguno lo lleva (ADR-132).
- Un nivel sin descubrir sale como «???» solo si un portal de uno conocido lleva allí. El resto no aparece.
- **Categorías:** una pestaña por `Mapas.<Id>.Categoria`, con descubiertos / total. Desde la fase 301: «Sectores» (mapas definitivos) y «Pruebas» (ADR-183). Otra = ponerla en un mapa y su nombre en `Textos.Expediciones.Categorias` (es y en).
- **Se guarda** en `Perfil.Mapas {<Id>: 1 llegado, 2 ubicación dada}`. Partidas viejas: se recuperan los mapas de sus misiones; los demás se descubren al volver a llegar.

| Ejemplo | Datos |
|---|---|
| El 01 descubre el 02 y se queda | `Nivel2.Fija = 1` + portal en el 01 |
| El 03 no se queda | `Nivel3.Fija = 0` |
| El 04 lo da un NPC | misión con `Desbloquea ["Nivel4"]` |

## 3. Táctica (`lsIA` v10, fase 140)
Cada maniobra es una función de `lsIA` que solo actúa si el enemigo tiene su dato en `Enemigos.<X>.IA`:

| Dato | Qué hace | Quién lo tiene |
|---|---|---|
| `Zigzag {Paso, Ancho, Velocidad}` | corre hacia ti a bandazos; de cerca va recto | Skorn, Acechador, Asalto, Escopeta |
| `Esquiva {Chance, Distancia, Paso, Velocidad, Impulso, Cada}` | salta a un lado si una bala tuya le viene encima y te está viendo | Guardia, Asalto, Escopeta |
| `Flanquea = 1` | el grupo se reparte: el más cercano de frente, los demás por los lados (`Config.IA.Flanco` grados) | Skorn, Acechador, Asalto (el Guardia y el Escopeta ya no, fase 184) |
| `Acecha {Distancia, Angulo, Paciencia}` | mientras le apuntas da vueltas a esa distancia; ataca si dejas de mirarlo, si le das o al acabarse la paciencia (fase 184) | Acechador |
| `Perfil = "vigia"` + `Huida {Distancia, Aliados, Velocidad}` | te ve, da la alarma y huye hacia los suyos | Explorador |

Los robots con arma, además (`tirador`):
- Buscan una cobertura que les tape **el cuerpo entero** (antes bastaba el centro) y prefieren una desde la que asomarse un paso.
- Con menos de `Config.IA.Grave` de vida se cubren siempre.
- Si estás recargando, salen y se te acercan.

`node Herramientas/val/navegacion.js` mide sin motor, con cada semilla: ancho del zigzag, cuánto se abre el grupo, parte de las balas que aciertan y tiempo a cubierto. Con 8 semillas, de cada 10 tiros sueltos al centro de un Asalto a 210 px acertaron entre 5 y 7 (10 sin `Esquiva`).
