# FORJA v0.6.0 · versión estable · Ingeniería unificada

Orden de Dirección del 12/12/2026. FORJA absorbe OpenSpec y pasa a ser el **único sistema de
ingeniería**: una metodología, una interfaz, una adopción y un ciclo por proyecto. OpenSpec sigue
como componente interno, fijado e instalado por FORJA (D-032, D-033).
[Changelog](../CHANGELOG.md) · [Ciclo de ingeniería](ENGINEERING.md) · [Hoja de ruta](ROADMAP.md)

## Cómo se usa desde esta versión

| Necesidad | Qué decir o ejecutar |
| --- | --- |
| Incorporar o actualizar un proyecto | «Implementa FORJA en este proyecto» (el agente usa `forja adopt`) |
| Trabajo nuevo | «Inicia …»: el agente elige el nivel (directo, cambio o misión) con la skill `forja` |
| Continuar o relevar | «Continúa la misión» · «Asume la coordinación» |
| Estado | `forja change status <cambio>` · `forja mission status <id>` |

Nadie necesita invocar ni instalar OpenSpec: `forja setup` (una vez por equipo) instala la versión
fijada en `FORJA_HOME`.

## Novedades

- `forja change` (`new`, `list`, `show`, `instructions`, `status`, `validate`, `plan`, `sync`,
  `archive`), `forja setup` y `forja openspec --` (solo diagnóstico de lectura).
- Autoridad única del avance: las casillas `(forja: ID)` de `tasks.md` se proyectan desde SQLite;
  `archive` exige validación estricta, cola drenada, casillas cerradas y el esquema incorporado.
- `forja adopt`: adopción, actualización y migración deterministas, idempotentes y recuperables con
  Git; skill única `forja`; retirada de las skills de OpenSpec solo si son idénticas a las
  generadas; bloques anteriores preservados literalmente en `docs/FORJA.md`.
- OpenSpec aislado: telemetría y comprobación de actualizaciones desactivadas, configuración y
  datos globales en `FORJA_HOME/openspec/xdg` (no escribe en los directorios globales del usuario).
- Medición: `forja mission start` y trabajo por clase (motor, ejecutores, coordinador, persona,
  espera de cuota) en `status` y `report` (D-035).
- Normativa simplificada (ENGINEERING canónico, ADOPTION, MISSIONS, COLLABORATION), hoja de ruta y
  decisiones D-032–D-036.

## Instalación y actualización

Requisitos: Git, Python 3.11 o superior y, para la interfaz de especificaciones, Node ≥ 22.20.

```powershell
git -C D:\dev\forja fetch --tags origin
git -C D:\dev\forja checkout v0.6.0      # o main tras la integración
D:\dev\forja\bin\forja.cmd --version     # forja 0.6.0
D:\dev\forja\bin\forja.cmd setup         # instala OpenSpec 2.2.0 fijado (npm ci --ignore-scripts)
D:\dev\forja\bin\forja.cmd setup --check
```

Las bases de misión de v0.5.x se leen sin migración (esquema SQLite v2). Para volver a v0.5.1,
`git checkout v0.5.1`; el punto de recuperación de esta misión es `pre-ingenieria-20261212`.

## Migración de proyectos

En cada proyecto adoptado, «Implementa FORJA en este proyecto» ejecuta la actualización controlada
con `forja adopt` en una rama propia. Validado en clones aislados de Reparto Bike 2 (FORJA v0.3.0 +
OpenSpec) y CallejeroCAT (solo OpenSpec), sin modificar los originales. CallejeroCAT sigue en
espera hasta que Dirección ordene su adopción. [Procedimiento](ADOPTION.md)

## Limitaciones conocidas

[BACKLOG](BACKLOG.md): DEF-11 (el ejecutor Claude solo lee bajo su `cwd`), DEF-12 (sin bloqueo
entre procesos para escrituras de FORJA), DEF-13 (un intento no abre ciclos, tampoco en E2E),
DEF-14 (las consultas preparan el área aislada en `FORJA_HOME`), DEF-15 (cita literal de
`(forja: ID)` en una casilla).
