# 30 — Lo que tapa la vista, puntería, velocidad y enemigos que no te sueltan (fases 133-135 y 137, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-070 a 072 y 074); pruebas en `12`. Las salas que cambian (fase 136) están en `29` §2. **Nada probado en GDevelop**: solo simulación.

## 1. Lo que tapa la vista (`lsVision`, `Sis_Vision`, el último enlace de la escena)
**Cosas altas.** Se pasa por detrás. Si tapan al jugador se vuelven transparentes; si alguien se pone delante, quedan debajo de él.
- **Con un tile:** `DatosGame.Temas.<Tema>.Altos` [{Tile, Animacion, Base, Opacidad}]. El tile (de `Colisiones`) es el pie: choca y para las balas. Lo que sobresale lo pone el juego solo. Hoy: tile 12 = columna y tile 15 = árbol. **Para poner un árbol en un nivel, pinta el tile 15.**
- **A mano:** el objeto `Alto` suelto en la escena hace lo mismo (su opacidad es `Config.Vision.Opacidad`). No choca: si debe chocar, pon un tile sólido debajo.
- **Otra cosa alta** (estantería, poste): un dibujo = una animación nueva del objeto `Alto`, y una línea en `Altos` con su tile. `Base` = píxeles desde el pie del tile hasta el borde de abajo del dibujo.

**Techos.** `DatosGame.Interiores.<Id>.Techo` = color ("" = sin techo). Tapa lo de dentro hasta que entras o llegas a la puerta (`Config.Vision.CercaTecho` px). Lo llevan las zonas de botín de los dos niveles (interior `Edificio`); las salas del Santuario, no (interior `Sala`). También se puede poner un objeto `Techo` a mano y estirarlo.

**Silueta amarilla.** Un enemigo en combate, a menos de `Config.Vision.Silueta.Alcance` px (320, más o menos la pantalla), que no puedes ver porque hay un muro, una puerta, un techo o algo alto por medio, se ve como una silueta por encima de todo. Si no te ataca, no sale. El color está en el efecto `Silueta` de cada enemigo; `Alcance` 0 = sin siluetas.

Límite: si a la vez hay alguien delante y alguien detrás de la misma columna, los dos se ven por encima de ella.

## 2. Apuntar (`lsArmas.punteria`)
Mantener el **clic derecho** apunta: la dispersión baja a una décima parte en 0,4 s, andas al 60 %, no corres y la cámara mira algo más lejos. Sin apuntar, los tiros se abren. Moverse y disparar seguido abren más. La retícula enseña la dispersión de verdad y se pone de otro color cuando ya es precisa. No se apunta rodando, recargando ni curándose.
- `DatosGame.Config.Punteria`: `Apuntado` (dispersión que queda al apuntar), `Tiempo`, `Soltar`, `Velocidad`, `Moverse`, `Calor` / `CalorMax` / `CalorBaja` (disparo seguido) y `Agrupa` / `Perdigones` (escopetas).
- Cada arma: `Armas.<X>.Stats.Spread` = grados de error sin apuntar (Pistola 8, Rifle 10, Lanzamisiles 6…). En las escopetas sigue siendo lo que se abren los perdigones. Los accesorios que bajan `Spread` ahora se notan en todas.
- La tecla es `ConfigGame.Input.Apuntar`.

**Móvil.** Dos formas: **arrastrar el botón FUEGO** apunta hacia donde arrastras y con precisión (las armas de tiro suelto disparan al soltar), o el botón **MIRA**, que se queda puesto, para ir con más precisión con la puntería automática. Tocar FUEGO sin arrastrar dispara como antes. La puntería automática ya no apunta a través de los muros.

**Colocar los botones (fase 191, ADR-108).** Opciones > Controles > «Colocar botones táctiles»: el jugador arrastra cada botón y el joystick y cambia tamaño y opacidad. Se guarda en el aparato.

**Fijar con el dedo (fase 165, solo táctil).** Un toque corto sobre un enemigo a la vista lo fija (aro amarillo) y se apunta a él; tocar otro cambia, tocar el mismo lo suelta. Se decide al levantar el dedo, para que empezar a andar encima de un enemigo no lo fije. Si queda tapado se apunta al más cercano, y a los 2 s se suelta. El apuntado solo ya no elige enemigos de fuera de la pantalla ni salta entre dos que están a la misma distancia. Llevar el joystick más allá del aro es correr (no hay botón). Datos: `Config.Tactil`.

## 3. Velocidad del jugador
Andar 160 → **130** px/s y correr 256 → **unos 200**. Los enemigos no se han tocado (`Enemigos.<X>.Stats.Velocidad`: Skorn 65, Acechador 100): andando ya les sacas distancia, así que si se siguen dejando atrás fácil, lo siguiente es subirles la suya. `DatosGame.Config.Jugador.Base` {VelocidadAndar, FactorCorrer}.

## 4. Enemigos (`lsIA`)
- **Ya no dan la espalda.** Antes, al volver a su sitio, ignoraban al jugador a propósito. Ahora, si te acercas a menos de `Config.IA.Reengancha` (150 px) por cualquier lado, se giran y atacan. Un guardia que no te ha visto nunca sí se deja pillar por la espalda: el sigilo sigue valiendo.
- **Cuesta más perderlos.** `Deteccion.Perder` (distancia a la que se rinden) pasa a 440-680 px según el enemigo, y la `Correa` (lejos de su casa) solo cuenta si además no te ven y no los has herido.
- **Granadas.** Los robots Guardia, Escopeta y Asalto las llevan (1, 1 y 2). Lanzan solo si te quedas a cubierto (`Oculto` s sin verte cerca de tu último sitio), con la trayectoria libre, sin un compañero al lado y nunca dos del grupo a la vez (`Config.IA.GranadaGrupo` s). Suena un aviso y un círculo marca el radio: da tiempo a salir.
  Para dárselas a otro: `Enemigos.<X>.Combate.Granada` {ItemId, Explosion, Cantidad, Cada s, Oculto s, Min px}. El daño es `Explosiones.FragmentacionRobot` (más suave que la tuya).

## 5. Ratón y mira telescópica (fase 137)
**Ratón** (bloque `Raton` de `Sis_UI_HUD`). Jugando se esconde el cursor del sistema y queda solo el puntero del juego (un punto; con un arma, además la cruz de la dispersión). Vuelve a salir con la pausa, el inventario, los paneles, las tiendas y los diálogos: todo lo que ponga `EstadosGame.Pausa` o `UIAbierta`. **Una pantalla nueva que necesite ratón solo tiene que poner `UIAbierta` = 1.** Con los controles táctiles el cursor no se toca. Nada más llama a mostrar u ocultar el cursor.

**Mira telescópica** (`lsArmas.dibujaMira`). Un arma con `DatosGame.Armas.<X>.Telescopica` cambia la cruz por la mira al apuntar (clic derecho): fuera del círculo se oscurece la pantalla, la cámara mira más lejos y el tiro va casi recto. La llevan los francotiradores, la SK9 y la Cicatriz, y cualquier arma con la Mira de largo alcance montada (ADR-136).
- `Radio` (px en pantalla), `Oscuro` 0-1 (cuánto tapa lo de fuera), `Apuntado` (dispersión que queda; `Config.Punteria.Apuntado` en las demás armas), `Adelanto` y `AdelantoMax` (cuánto se adelanta la cámara hacia el ratón y su tope en px del mundo).
- Otra arma con mira: copiar esa rama en ella. Sin código.
- La mira adelanta la cámara aunque la opción «Cámara sigue al ratón» esté apagada; si no, no serviría.

La cruz se dibujaba en negro desde la fase 134 (el color de las líneas es el del contorno, no el de relleno); ahora usa el color elegido en Opciones (`Config.Puntero.Colores`, fase 156; también la mira telescópica desde la 157) y `Config.Punteria.ColorFino`.
