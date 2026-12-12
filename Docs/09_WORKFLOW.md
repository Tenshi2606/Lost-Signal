# 09 — Flujo de trabajo con Claude

Objetivo: cada sesión rinde al máximo sin re-auditar ni repetir lo ya documentado.

## Estado de la auditoría

| Archivo | SHA-256 | Fecha auditoría |
|---|---|---|
| `Lost_Signal.json` | `1532fc2ace466bf20ca75c65d89ca5095b1fe4a78398cc6f5151808a3b0670a1` | 11-dic-2026 (Fase 0) |
| `Lost_Signal_Extraction.json` | `1ee10ea1fa734cfb2134d1054d6dd11d5131940b3b3813a4d183a57ed49e90c3` | 12-dic-2026 (fase 25: supervivencia — integridad, daño estructural, estados, armadura, tratamientos, barra de vida, recoger con clic; sin abrir en GDevelop) |

Si el hash actual coincide, `Docs/01`–`Docs/03` describen el proyecto real. Si no coincide, audita **solo** lo que cambió (comparar con la copia en `Backups/` o con git) y actualiza la fila.

Comprobar hash (en la carpeta del proyecto):
- Linux/macOS/WSL: `sha256sum Lost_Signal.json`
- PowerShell: `Get-FileHash Lost_Signal.json -Algorithm SHA256`

## Cómo empezar una sesión (plantilla de petición)

```
Sesión: <tarea N del roadmap, p. ej. "Fase 1 · tarea 2: script de validación">
Contexto: lee CLAUDE.md y Docs/<los relevantes>.
Restricciones: <lo que no se toca>.
Entregable: <archivo/cambio concreto>.
```

Claude debe:
1. Leer `CLAUDE.md` y este archivo; luego solo los documentos relevantes.
2. Comprobar el hash. No re-auditar si no cambió.
3. Proponer el plan en pocas líneas solo si la tarea toca arquitectura; si es rutinaria y reversible, ejecutar.
4. Hacer copia de seguridad antes de escribir el JSON (protocolo en `CLAUDE.md` §6).
5. Validar (CLAUDE.md §7) e indicar las pruebas manuales en GDevelop.
6. Cerrar actualizando: roadmap (`08`), ADR (`07`) si hubo decisión, documentos afectados y el hash de arriba.

## Qué documento leer según la tarea

| Tarea | Leer |
|---|---|
| Cualquier cambio en el JSON | CLAUDE.md, 03 |
| Tocar un sistema concreto | 01 (sección del sistema), 02 (estado), 04 (decisión) |
| Diseñar sistema nuevo | 05, 06, 07 |
| Planificar | 08 |
| Persistencia | 01 §7, 06 §2.9–2.10, ADR-007 |

## Herramientas de auditoría (Fase 0)

Los análisis se hicieron con scripts Python de solo lectura (stdlib `json`) que:
- listan escenas, externos, diseños externos, extensiones, variables (árbol) y objetos con comportamientos;
- construyen el grafo de `Link` y detectan enlaces rotos/externos sin incluir;
- comprueban que los objetos usados por cada externo existen en las escenas que lo incluyen;
- cuentan tipos de instrucción y extraen los bloques JS;
- comparan recursos declarados con ficheros en disco.
Fase 1 · tarea 2 los convierte en `Tools/validar.py` reutilizable. Hasta entonces, pedir a Claude "ejecuta la validación estática de CLAUDE.md §7".

## Ahorro de tokens

- No pegar el JSON ni pedir lecturas completas: Claude extrae solo el externo o la rama de variables necesaria.
- Una tarea por sesión; no mezclar refactor + funcionalidad + balance.
- Las decisiones ya registradas no se vuelven a discutir salvo que el usuario lo pida.
- Respuestas: resultado, archivos tocados, verificación, pendientes. Sin repetir documentación.

## Coordinación con el editor GDevelop

- Cerrar GDevelop (o no guardar desde él) mientras Claude escribe el JSON; si el editor guarda después, sobrescribe el cambio.
- Tras un cambio de Claude: abrir el proyecto, revisar que carga sin avisos, previsualizar la escena afectada.
- Si el usuario edita en GDevelop entre sesiones, decirlo al empezar: el hash cambiará y Claude auditará solo el diff.

## Registro de sesiones

| Fecha | Sesión | Resultado |
|---|---|---|
| 11-dic-2026 | Fase 0: auditoría y documentación | CLAUDE.md + Docs 00–09 creados. JSON intacto. |
