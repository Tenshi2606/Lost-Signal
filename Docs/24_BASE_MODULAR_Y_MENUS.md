# 24 — Base modular, almacén, comparar y menús (fases 116-119, 22-dic-2026)

Pedido por el usuario. Decisiones en `07` (ADR-051 a 054); pruebas en `12`. **Nada probado en GDevelop**: solo simulación y dibujo simulado.

## 1. Jugador creado por código (fase 116)
Ninguna escena tiene `Player` ni `Arma`. Al empezar, `Sis_Objetos` crea al jugador en un `PuntoAparicion` y `lsArmas` le pone el arma equipada. Escena jugable nueva = un `PuntoAparicion`; no hace falta más. Si falta, la consola lo dice y el jugador sale en el centro.

## 2. Almacén (fase 117)
| Sección | Qué guarda |
|---|---|
| General | Cualquier objeto |
| Las demás | Solo su categoría |

**Ordenar** en el almacén ordena todas las secciones y lleva a cada una lo suyo que esté en General, mientras quepa.

## 3. Comparar y casillas (fase 118)
Ficha con los dos objetos, sus iconos y una tabla (equipado, nuevo, diferencia). Verde = mejora, rojo = empeora, gris = igual. Peso, ruido, dispersión, recarga y cadencia mejoran al bajar (`Config.UI.Comparar.MenosEsMejor`).

## 4. Menús (fase 119)
`Menus.Data.<Contexto>`: `Principal` (menú principal) y `Pausa`.

- **Botón nuevo:** una entrada en `Botones` con `Texto` (clave de `Textos.Botones`) y `Menu` (abre otro) o `Accion`.
- `Escena`: solo sale si el nombre de la escena empieza así. `Si`: condición (`HayPartida`). `Confirma`: pregunta antes. `Peligro`: rojo al elegirlo.
- **Acciones:** `Reanudar`, `Continuar` (última partida), `Viajar` (`Destino` = escena, `@Base` o `Salir`).
- **Partidas:** `Menus.Config.Partidas`. Cada una es el archivo `Partida<n>`; borrar vacía ese archivo.
- Las formas se dibujan en cada fotograma (el motor las borra); los textos, solo cuando algo cambia (fase 120).

## 5. Opciones (fase 119)
`DatosGame.Config.Opciones.Lista.<Id>`. Tipos: `barra`, `interruptor`, `idioma`, `tecla`. El valor por defecto es el que tenga `ConfigGame` en el proyecto. Si una tecla ya está usada, las dos acciones se intercambian. `Música` se guarda, pero el juego aún no tiene música: sonará con ella la que se ponga en el canal 1.
