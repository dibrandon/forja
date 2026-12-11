# Bloque A · Auditoría comparativa FORJA ↔ DW Forge

Lee `coordination/REGLAS-CODEX.md`. Orden: §2, §4, §5 y §10 de `coordination/ORDEN-DIRECCION.md`.

**Entrada clave:** I10G ya auditó ambos sistemas en `02993fc` / `088d77b`
(`D:\dev\forja-investigaciones\FORJA-INV-GRAFOS-MEMORIA-2026-12-11-i10g\01-AUDITORIA-AS-IS.md` y
`03-MEMORIA-Y-CONTEXTO.md`). Reutilízalo; profundiza solo en lo que falte para migrar.

## Entregable 1 · `coordination/A-AUDITORIA-COMPARATIVA.md`

1. **Inventario comparativo** con todas las dimensiones de §5 de la orden: arquitectura,
   componentes, funcionalidades, comandos, persistencia, modelos de datos, dependencias, estados,
   reintentos, recuperación, evidencias, gestión de agentes, cuotas, sesiones, handoffs,
   memoria/conocimiento, automatizaciones, seguridad, pruebas existentes (número y estado:
   **no ejecutes** los `validate_*`; sí puedes ejecutar `python -m unittest` de DW Forge **solo si**
   el código demuestra que sus pruebas usan bases temporales y no tocan `.runtime/`, ni lanzan
   modelos; si no, «NO EJECUTADO») y deuda técnica.
2. **Uso real de DW Forge hoy** (crítico para la retirada): quién lo usa o lo referencia.
   - Proyectos en `D:\dev\*` (rg de `central-agentes-lab`, `DW Forge`, `central_mcp`,
     `local_worker_mcp`, `project_worker_mcp`).
   - `worker_projects.json` y `lab_projects/`.
   - Servidores MCP registrados en `~/.claude.json`, `~/.codex/config.toml` y los `.mcp.json` de
     los proyectos (solo las entradas que apunten a DW Forge).
   - Lanzadores `.cmd` y accesos directos.
   - Tareas programadas (`schtasks /query`), servicios y procesos.
   - Worktrees y ramas vivas de DW Forge, `.runtime/delegations` activas.
3. **Funcionalidades que perderíamos si DW Forge desapareciera hoy.**

## Entregable 2 · `coordination/A-MATRIZ-MIGRACION.md`

Una fila por capacidad (las de §6 de la orden más todas las que encuentres: director, local
worker/Ollama, OpenCode, workday, panel móvil, project worker/integration, local git, local coder,
delegación Codex con autorización, verificación, artefactos…). Columnas:

| Capacidad | FORJA hoy | DW Forge (archivo:línea) | Categoría 1–6 de §5 | Justificación | Esfuerzo (S/M/L) | Riesgo |

Categorías: 1 conservar FORJA · 2 migrar desde DW Forge · 3 integrar complementaria ·
4 sustituir por algo más sencillo · 5 obsoleta por duplicación · 6 requiere decisión de Dirección.

Criterio: simplicidad y comportamiento verificable. Que algo exista en DW Forge no obliga a
migrarlo (§6). Lo que dependa de modelos locales, móvil o integraciones con proyectos, si no hay
uso real demostrado, tiende a 5 o 6: justifícalo.

Escribe `coordination/RESULT-A.md`. No modifiques ningún otro archivo.
