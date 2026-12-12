# Resultado C2 · retirada de DW Forge

[HECHO] Entrega documental en la rama docs/cierre-retirada, base afa9e8a. Fuente de alcance: [brief C2](BRIEF-C2.md), [orden §6](../ORDEN-DIRECCION.md) y «Misión activa» del 12/12/2026.

- [HECHO] [Destinos](CAPACIDADES-DESTINO.md) asigna un destino a cada una de las 47 filas de CAP.
- [HECHO] [Inventario](INVENTARIO-FINAL.md) registra el contraste de Git, SQLite, el host y los proyectos con fuentes y límites.
- [HECHO] [Procedimiento](PROCEDIMIENTO-RETIRADA.md) cubre los pasos 0–7, con condiciones de parada, verificación previa al borrado y recuperación histórica.
- [INFERENCIA] Retención propuesta de 12 meses para paquetes históricos, 90 días para exportaciones saneadas y permanente para documentación de retirada. Los pares SQLite/Git v1.3 y el expediente de delegación se conservan unidos.

## Lecturas y controles ejecutados

| Comando o lectura | Resultado |
| --- | --- |
| git status --short --untracked-files=all y git rev-parse --short HEAD | [HECHO] Rama docs/cierre-retirada en afa9e8a. Árbol con el brief preexistente y los entregables de retirada sin incorporar al índice. |
| git --git-dir=… worktree list --porcelain, show-ref --head, log -1 | [HECHO] R y cuatro worktrees confirmados, 23 repositorios anidados con una entrada cada uno, y dos refs privadas forge-work. |
| os.walk, Path.stat, SQLite URI mode=ro&immutable=1, PRAGMA query_only=ON y recuentos por estado | [HECHO] 69 archivos de base inventariados, 44 consultados y 25 con WAL no vacío inventariados por metadatos. Sin cambios en los metadatos comprobados. |
| rg -li para las dos referencias en D:/dev y lectura estructurada JSON/TOML | [HECHO] 290 rutas en el barrido corregido de 33 directorios (código 0). Tres bloques MCP Claude/Codex examinados sin destino directo a DW. |
| Get-Process, CIM, Get-ScheduledTask, schtasks, Get-Service y registro de servicios | [HECHO] Tres procesos visibles sin coincidencia directa y 834 claves sin coincidencia. CIM/SCM limitados; schtasks devolvió 1 («La dirección de red no es válida»). |
| Get-ChildItem, lectura de accesos y PATH | [HECHO] 282 accesos visibles sin coincidencias directas y tres ámbitos de PATH sin coincidencia. |
| Verificación documental y parser de PowerShell | [HECHO] 47 IDs exactos, tablas y enlaces comprobados, 12 bloques PowerShell y 2 fragmentos Python con sintaxis válida. Se comprobó que la función de control detecta un código de error 7. |
| openspec list/status/instructions apply y validate --all --strict | [HECHO] La raíz se resolvió en el worktree. El flujo apply carece de tasks. Validación estricta: 6 válidos y 1 fallo por ausencia de deltas en cierre-fundacional. |
| git diff --check | [HECHO] Código 0 para el diff versionado. Los cuatro archivos nuevos se comprobaron por separado. |

## Pendiente de evidencia operativa

- [NO VERIFICADO] Veredicto A1, ausencia de consumidores indirectos, estado completo de archivos locales y correspondencia recibo–ref. La lectura C2 tampoco certifica las bases con WAL ni la custodia externa.
- [NO VERIFICADO] Respaldo, restauración, retirada y comprobación posterior reales. Las ejecuta Dirección en ese orden, con A1 como requisito previo.
- [HECHO] El preflight de cuota consta en «Misión activa». C2 se limitó a operaciones locales de lectura y escritura en retirada/, sin ejecutar Quota Monitor ni la suite operativa.

## Mensaje de commit propuesto

~~~text
docs(cierre): preparar la retirada de DW Forge

Context: [HECHO] C2 aplica la orden de Dirección §6 sobre afa9e8a.
Changes: [HECHO] Clasifica 47 capacidades y entrega inventario y procedimiento de retirada.
Validation: [HECHO] Git y SQLite por lectura; cobertura y sintaxis comprobadas. OpenSpec: 6 válidos, cierre-fundacional sin deltas.
Notes: [NO VERIFICADO] A1 y ejecución en el host. La retirada está reservada a Dirección.
~~~
