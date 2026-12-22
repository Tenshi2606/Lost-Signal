# 25 — Sonido, efecto de tele, estamina y recarga (fases 121-125, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-055 a 057); pruebas en `12`. **Nada probado en GDevelop**: solo simulación y dibujo simulado.

## 1. Gestor de sonido (fase 121)
`lsSonido` (evento externo `Sis_Sonido`) es lo único que hace sonar algo, en menús y en el juego.

| Quiero | Dónde |
|---|---|
| Cambiar un sonido | `DatosGame.Sonidos.<Nombre>.Recurso` (el archivo, en `assets/sonidos/`, añadido como recurso de audio) |
| Sonido nuevo | Otra entrada en `DatosGame.Sonidos` {Recurso, Volumen, TonoMin, TonoMax, Grupo, Bucle, Unico} |
| Que suene desde eventos | Añadir su nombre a la lista `Temporal.Sonido.Tocar` (pararlo: `Temporal.Sonido.Parar`) |
| Que suene desde JS | `lsSonido.tocar(scene, nombre, x, y)`; `parar(scene, nombre, segundos)` |
| Música o ambiente de una escena | `Config.Sonido.Escenas.<Escena>` {Musica, Ambiente}. Se funden solos al cambiar |
| Volumen nuevo en Opciones | Variable en `ConfigGame.Audio`, entrada en `Config.Sonido.Grupos` y en `Config.Opciones.Lista` |

- `Unico` = uno a la vez, y se puede parar (el logo, los pasos). `Bucle` = se repite hasta pararlo.
- Al saltar el logo su sonido se corta en `Config.Sonido.Parar` segundos.
- Son **provisionales**, hechos por código: `ui_*`, `recoger`, `tele_*`, `energia_agotada`, `ambiente_*` y `musica_menu`. Se cambian por los definitivos con el mismo nombre de archivo o cambiando `Recurso`.

## 2. Transiciones y efecto de tele (fase 122)
- `DatosGame.Transiciones.Senal` (Estilo `tele`): la estática lo tapa todo y se desvanece. Sale tras el logo (`Menus.Config.Intro.Transicion`), al volver al menú desde cualquier escena (`ConfigGame.Transicion.PorDestino`) y al salir de la pantalla de muerte.
- Tiempos: `Salida`, `Tapada` (sigue sin verse nada), `Entrada` (lo que tarda en desvanecerse). `Ruido` = grano. Tres sonidos por transición.
- Se dibuja en la capa `Transicion`, la más alta de cada escena, con su efecto `Estatica` encendido solo mientras dura. Escena nueva = necesita esa capa (`val/datos.py` lo comprueba).
- Con «Efecto de tele» apagado en Opciones es un fundido normal.
- Ver una entrada sin cambiar de escena: `UI.Transiciones.Entrar = "<Nombre>"`.

## 3. Estamina y recarga (fase 123)
- **Estamina:** barra por segmentos bajo la de integridad (`Config.HUDEnergia`). El tramo recién gastado se queda un momento en blanco; ámbar por debajo de `Bajo`; roja y parpadeando si se agota, con una raya donde puedes volver a correr. Llena, se atenúa.
- **Recarga:** el arma baja y se inclina en las manos, con dos golpes, y sobre la cabeza sale una barra que destella al terminar (`Config.FeedbackArma.Recarga`, o por arma en `Armas.<X>.Feedback.Recarga` con el bloque completo). Los robots enemigos también bajan el arma al recargar. Ya no hay texto abajo.

## 4. Limpieza (fases 124 y 125)
- Fuera: extensiones `UUID` y `PanelSpriteContinuousBar`, diseños externos de transición, objetos y textos del HUD viejo, variables que nadie leía y 8 archivos sin uso.
- `assets/` por tipo: `jugador`, `enemigos`, `armas`, `mundo`, `interfaz`, `iconos`, `intro`, `efectos`, `sonidos`, `fuentes`. La raíz solo tiene el proyecto. Los nombres de recurso no cambian (salvo los de audio, que ahora son el nombre del archivo).
- `Herramientas/fases/` (guiones ya aplicados) y `santuario.py`: borrados, siguen en el historial de git.
- Rendimiento (medido fuera del motor, copiando los datos reales): lo único que pesaba por fotograma en variables era copiar `DatosGame.Enemigos` entero (unos 20 µs) para buscar cuerpos; ya no se copia. Lo demás está por debajo de 2 µs. Lo que importe de verdad hay que mirarlo con el profiler de GDevelop.
