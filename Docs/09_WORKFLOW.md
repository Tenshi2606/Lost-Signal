# 09 — Flujo de trabajo con Claude

Objetivo: cada sesión rinde al máximo sin re-auditar ni repetir lo ya documentado.

## Cómo empezar una sesión (plantilla de petición)

```
Sesión: <tarea N del roadmap, p. ej. "P1.1: enlace de extracción">
Contexto: lee CLAUDE.md y Docs/<los relevantes>.
Restricciones: <lo que no se toca>.
Entregable: <archivo/cambio concreto>.
```

Claude debe:
1. Leer `CLAUDE.md` y este archivo; luego solo los documentos relevantes.
2. No re-auditar el proyecto entero: los validadores dicen si algo está roto.
3. Proponer el plan en pocas líneas solo si la tarea toca arquitectura; si es rutinaria y reversible, ejecutar.
4. Hacer commit antes de escribir el JSON (protocolo en `CLAUDE.md` §6).
5. Validar (CLAUDE.md §7) e indicar las pruebas manuales en GDevelop.
6. Cerrar actualizando: roadmap (`08`), ADR (`07`) si hubo decisión, y documentos afectados.

## Qué documento leer según la tarea

Ver `README.md` de esta carpeta.

## Pruebas

`python3 Herramientas/val/todo.py` (todas) o con los nombres que toquen: `CLAUDE.md` §2b.

## Ahorro de tokens

- No pegar el JSON ni pedir lecturas completas: Claude extrae solo el externo o la rama de variables necesaria.
- Una tarea por sesión; no mezclar refactor + funcionalidad + balance.
- Las decisiones ya registradas no se vuelven a discutir salvo que el usuario lo pida.
- Respuestas: resultado, archivos tocados, verificación, pendientes. Sin repetir documentación.

## Coordinación con el editor GDevelop

- Cerrar GDevelop (o no guardar desde él) mientras Claude escribe el JSON; si el editor guarda después, sobrescribe el cambio.
- Tras un cambio de Claude: abrir el proyecto, revisar que carga sin avisos, previsualizar la escena afectada.
- Si el usuario edita en GDevelop entre sesiones, decirlo al empezar: Claude mirará solo lo que cambió (`git diff`).
