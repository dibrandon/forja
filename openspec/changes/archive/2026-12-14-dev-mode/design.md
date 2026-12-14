# Design · dev-mode

## Context

Orden de Dirección del 14/12/2026 ([literal](ORDEN-DIRECCION.md)). Misión de investigación de
nivel 2: varios bloques, dos agentes y herramientas deterministas, con cola SQLite propia. La
misión `inteligencia-hibrida` sigue congelada y no comparte base, rama, worktree ni reservas.

## Goals / Non-Goals

**Goals**

- Que Dirección pueda elegir distribución, aprobar la arquitectura y ejecutar la migración del
  19–20/12 de forma ordenada y reversible (criterio de finalización de la orden).
- Medir el esfuerzo real de portar FORJA a Linux y orientar su evolución (contención nativa,
  delegación al sistema operativo).
- Dejar un protocolo comparativo Windows/Linux reproducible con la línea base de v0.7.0.

**Non-Goals**

- Instalar, configurar, particionar o migrar. Implementar cambios de FORJA. Repetir ahora las
  mediciones de Windows.

## Decisions

### D1 · Estructura del expediente

```
openspec/changes/dev-mode/
  ORDEN-DIRECCION.md          orden literal
  research/I01.md … I13.md    un informe por investigación (I07 en research/I07/)
  evidence/                   salidas de las herramientas deterministas
  tools/                      herramientas de solo lectura (reutilizables tras la migración)
  plan/                       arquitectura, planes, manifiesto y borradores no ejecutables
  RESUMEN-EJECUTIVO.md        para Dirección
```

### D2 · Calidad de la información

Cada afirmación relevante lleva una etiqueta: **[H]** hecho comprobado (en el equipo, en el código o
en documentación oficial citada con fecha de consulta), **[E]** estimación (con su base) e
**[Hip]** hipótesis (con la forma de verificarla). Las fuentes se citan al final de cada informe.
Lo que no se pudo comprobar se declara «desconocido».

### D3 · Reparto de trabajo

- **shell (deterministas):** `I01-HW` (inventario de hardware) e `I04-DEPS` (dependencias de los
  tres repositorios y herramientas instaladas). Solo lectura, idempotentes.
- **Codex:** `I07-AUDIT`, auditoría de portabilidad del código (v0.6.0 en `main` y v0.7.0 leída
  desde objetos Git). Es la pieza que más se beneficia de una lectura exhaustiva de código y es
  independiente del resto. Codex tiene un 24 % semanal restante (14/12 15:44): una sola tarea,
  esfuerzo `high`, sin reintentos automáticos.
- **Claude (coordinador, trabajo directo):** investigación documental (I01–I06, I08–I13), revisión
  de I07 y síntesis.

### D4 · Política de cuotas

Se aplican las reservas vigentes de Dirección (enmienda 01 de v0.7.0, que fija criterios para
Claude): suelo del 40 % semanal de Claude; admisión de trabajo con lectura ≥ 50 %; relevo a Codex
con ≤ 55 %. Codex conserva la reserva general de QA del 10 % (esta misión no la rebaja). En la cola:
`quota_policy = {"claude": {"weekly": 50, "stale_after_minutes": 20}}`.

### D5 · Sin efectos sobre el sistema

Las herramientas solo consultan (CIM, registro, Storage, PnP, `powercfg /list`, `systeminfo`,
`nvidia-smi --query`, `git ls-files`, `--version`). Lo que exige administrador se registra como
`requiere_admin` y se completa en la migración, no elevando permisos ahora.

## Decisiones que corresponden a Dirección

Distribución y versión; arquitectura de discos (en particular, si Linux va en el NVMe de 2 TB o en
una partición); cifrado; entorno de escritorio; destino de la custodia EFS; calendario y punto de no
retorno de la migración. Se presentan con recomendación en el resumen ejecutivo.

## Risks / Trade-offs

- **Fuentes que cambian rápido** (drivers, runtimes, versiones de distribución) → fecha de consulta
  en cada fuente y comprobación de versiones el día de la migración.
- **Cuota de Codex escasa** → una sola tarea; si falla, el coordinador cubre I07 y lo declara.
- **Inventario sin privilegios** (TPM, temperaturas ACPI) → declarados desconocidos, con el comando
  para completarlos.
