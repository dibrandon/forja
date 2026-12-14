# Proposal · dev-mode

## Why

Dirección decidió el 14/12/2026 separar su entorno en Windows (uso personal) y Linux «DEV-MODE»
(ingeniería multiagente, IA local y uso intensivo del hardware), con la migración prevista para el
19–20/12/2026 ([orden literal](ORDEN-DIRECCION.md), con su anexo I13). Antes de tocar el equipo hace
falta una investigación que permita elegir la distribución, aprobar la arquitectura y ejecutar una
migración ordenada y reversible. Además, la misión `inteligencia-hibrida` (v0.7.0) quedó congelada
el mismo día con dos bloqueos que dependen de la plataforma: la contención del ejecutor local (I03,
NO-GO en Windows) y el supervisor de procesos, que solo existe para Windows.

## What Changes

- Expediente de investigación I01–I13 en `research/`, un informe independiente por investigación,
  con fuentes fechadas y separando **hecho comprobado**, **estimación** e **hipótesis**.
- Herramientas deterministas de **solo lectura** (`tools/`) para inventariar el hardware y las
  dependencias reales de FORJA, Reparto Bike 2 y CallejeroCAT; evidencias en `evidence/`.
- Documentos de síntesis: arquitectura propuesta, inventario de dependencias, informe de
  portabilidad de FORJA, planes de instalación, validación y recuperación, manifiesto reproducible y
  borradores de scripts **no ejecutables durante la misión** (`plan/`), y resumen ejecutivo.
- Ningún cambio de comportamiento de FORJA: `skip_specs: true`. Los cambios de producto que se
  descubran (supervisor POSIX, por ejemplo) se proponen como trabajo futuro con su clasificación.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

Ninguna. Es una investigación; no cambia lo que dicen `openspec/specs/`.

## Alcance y límites

- **Autorizado** (orden §2): investigar, inspeccionar el equipo en solo lectura y elaborar una
  propuesta.
- **Fuera de alcance:** instalar software, modificar particiones, cambiar configuraciones del
  sistema, iniciar la migración, reanudar o modificar `inteligencia-hibrida` (v0.7.0), integrar en
  `main`, publicar, y cualquier decisión irreversible en nombre de Dirección. La lectura de la rama
  v0.7.0 se hace desde el almacén de objetos de Git (`git show`/`git ls-tree` sobre
  `feat/inteligencia-hibrida`), sin trabajar en su worktree.
- **Datos:** no se abren contenidos cifrados con EFS (solo el atributo de la raíz de la custodia); no
  se registran credenciales ni datos de uso de las cuentas.

## Responsables y reservas

| Bloque | Agente | Archivos reservados |
| --- | --- | --- |
| Coordinación, I01–I06, I08–I13, síntesis | Claude Code (coordinador) | `openspec/changes/dev-mode/` salvo `research/I07/`; `handoffs/2026-12-14-dev-mode.md` |
| Inventarios deterministas | `shell` (FORJA) | `openspec/changes/dev-mode/evidence/` |
| I07 · auditoría de portabilidad | Codex | `openspec/changes/dev-mode/research/I07/` |

## Impact

Solo documentación y herramientas de solo lectura en la rama `docs/dev-mode`. Cola privada en
`D:\dev\forja-misiones\dev-mode\`. Sin efecto sobre `main`, otros proyectos ni el sistema.
