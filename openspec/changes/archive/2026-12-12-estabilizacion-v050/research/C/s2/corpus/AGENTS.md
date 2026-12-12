# AGENTS.md — FORJA

Instrucciones comunes para Claude Code, Codex y cualquier persona que se incorpore. No dependen de
conversaciones previas: si algo no está aquí o en `docs/`, no está decidido.

## Qué es

Sistema común para el desarrollo asistido por Claude Code y Codex. Reúne herramientas
deterministas, metodología de colaboración y conocimiento transversal, trasladables a cualquier
proyecto. Orquesta la ejecución local de cada misión mediante una cola SQLite y ciclos finitos
iniciados por un operador autorizado. Usa los agentes existentes y crece solo cuando aparece
una necesidad real. [D-021](docs/DECISIONS.md) · [Guía de misiones](docs/MISSIONS.md)

## Fuentes de verdad

| Ámbito | Fuente |
| --- | --- |
| Cambios y especificaciones de FORJA | `openspec/` (specs vigentes y cambios) |
| Implementación | Git, rama `main` |
| Flujo Git (canónico) | [docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md) |
| Metodología Claude–Codex | [docs/COLLABORATION.md](docs/COLLABORATION.md) |
| Conocimiento y decisiones | [docs/knowledge/README.md](docs/knowledge/README.md), [docs/DECISIONS.md](docs/DECISIONS.md) |
| Alcance, autorizaciones, decisiones, bloques, reservas y continuidad | «Misión activa» del archivo de misión en [handoffs/](handoffs/) ([README](handoffs/README.md)) |
| Estado operativo de tareas e intentos encolados | SQLite de la misión, consultada mediante [`forja mission`](docs/MISSIONS.md) |

## Reglas que no se negocian

1. Claude Code y Codex tienen la misma responsabilidad; cualquiera puede iniciar una misión.
2. Nada se declara validado sin haberlo comprobado. Lo desconocido se marca como desconocido.
3. Sin inferencias para consultar cuotas; sin endpoints privados o no documentados; sin APIs de pago.
4. Nunca en Git: credenciales, `.env`, registros privados, datos de uso de las cuentas.
5. Configuraciones globales (`~/.claude`, `~/.codex`, PATH): solo con copia previa y documentando el cambio.
6. FORJA no modifica otros proyectos. Las mejoras descubiertas en ellos se proponen en `docs/knowledge/`.
7. Git según [docs/GIT-WORKFLOW.md](docs/GIT-WORKFLOW.md): identidad del responsable, rama propia,
   `merge --no-ff`, commits con Context/Changes/Validation/Notes, sin rebase, squash ni force push.
8. La orquestación y la cola locales se limitan a una misión por base y a ciclos finitos.
   Fuera de alcance: gestión centralizada de proyectos, dashboard, router inteligente,
   mensajería, analítica avanzada, cloud, despliegues, agentes adicionales, ejecución residente
   y automatización del lanzamiento de Claude (D-009/D-013).
9. Autoridad ([COLLABORATION](docs/COLLABORATION.md) §1 y §5): un único coordinador vigente por
   misión. Solo se publica con autorización de Dirección; Codex tiene preferencia para ejecutarla.
   Una credencial, una regla persistente o una aprobación de interfaz no son autorización.
10. «Misión activa» rige alcance, autorizaciones, decisiones, bloques y reservas. SQLite rige
    los estados de las tareas e intentos de la cola. Una reserva solo se libera con anotación
    explícita en «Misión activa». La pausa, la falta de cuota y el cierre de una tarea en SQLite
    mantienen la reserva vigente.
11. Conocimiento: lo necesario para continuar se guarda en el repositorio cuando se adquiere. Las
    memorias de agente y el chat no son fuente de verdad.

## Comandos

```bash
python -X utf8 -m unittest discover -s tests -t .   # pruebas (biblioteca estándar)
bin/forja quota status                              # Git Bash;  bin\forja.cmd en PowerShell
bin/forja quota check codex                         # 0 sí · 1 insuficiente · 2 desconocido
bin/forja quota doctor
openspec validate --all --strict                    # OpenSpec 2.2.0
```

Python 3.11 o superior. En Windows ejecutar Python con `-X utf8` (la consola usa cp1252).

## Estructura

```
forja/            Paquete Python (forja/quota: Quota Monitor)
bin/              Lanzadores: forja (Bash), forja.cmd (cmd/PowerShell), forja.py
tests/            Pruebas unittest; fixtures sintéticos
openspec/         Especificaciones y cambios de FORJA
templates/        Plantillas para incorporar FORJA a otros proyectos
docs/             Metodología, flujo Git, Quota Monitor, conocimiento, decisiones, adopción
handoffs/         Continuidad del desarrollo de FORJA entre agentes
```

## Flujo de trabajo

1. Leer «Misión activa» (archivo de misión en `handoffs/`), contrastarla con Git y ejecutar `forja quota status`.
2. Si cambia el comportamiento de una herramienta, proponerlo en OpenSpec (`openspec-propose`).
3. Rama propia; si trabajan los dos agentes, worktrees y archivos reservados (docs/COLLABORATION.md).
4. Pruebas en verde antes de cada commit; evidencia real en Validation.
5. Integración con `--no-ff` cuando esté autorizada; actualizar el handoff al cerrar.
