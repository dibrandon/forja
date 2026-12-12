# RESULT-DOC · Simplificación documental (bloque H)

Ejecutor: Claude (tarea automática de FORJA). Sin Git, sin agentes y sin comandos.

## Archivos modificados

| Archivo | Qué y por qué |
| --- | --- |
| `docs/ENGINEERING.md` (nuevo, 125 líneas) | Canónico: etapas y artefactos, niveles, interfaz, autoridad, `plan`/`sync`/`archive`, QA y OpenSpec interno (D1–D4) |
| `docs/ADOPTION.md` | Apoyado en `forja adopt` y `forja setup` (v0.6.0); sustituye el paso 6; añade «Migración desde OpenSpec», recuperación y preparación de RP2 y CallejeroCAT. Conserva registro, preservación y el ancla de instalación |
| `docs/MISSIONS.md` | «Misión de un cambio», `start`, «Trabajo por clase», ETA y trabajo manual. El ejemplo no cita una v0.5.x como vigente |
| `docs/COLLABORATION.md` | Sustituye `openspec-propose` y remite a ENGINEERING; la metodología de coordinación se conserva |
| `docs/OPENSPEC-PRACTICES.md` | Histórico; la frase «no se modifica ni se sustituye» queda citada y marcada como sustituida por D-032 |
| `docs/DECISIONS.md` | D-032 a D-035 y tabla de vigencia (D-002, D-011 y D-012 matizadas), sin borrar filas |
| `docs/BACKLOG.md` | Cierra la medición del coordinador (D-035); añade DEF-11 (lectura bajo `cwd`) y la actualización de OpenSpec |
| `docs/knowledge/README.md` | Solo enlaces: ENGINEERING y, en K-006, «Sustituida por D-032» |
| `openspec/config.yaml` | `context` reducido y sin D-009/D-013; reglas de casillas `(forja: ID)` |

`docs/GIT-WORKFLOW.md` no se toca: no contradice el diseño.

## Contradicciones de A1 §3

«Resuelta» se refiere a mis archivos. Las skills `openspec-*` de este repositorio desaparecen
solo cuando FORJA se migre con `forja adopt`.

- **C1** (casillas): resuelta en ENGINEERING, MISSIONS y `config.yaml` (la regla de FORJA manda sobre la guía genérica).
- **C2** (`init`/`update`): resuelta; ADOPTION ya no los pide y ENGINEERING los prohíbe. La skill `openspec` sigue en el repositorio.
- **C3** (configuración global): ningún documento pide `openspec config`; depende de retirar esa skill.
- **C4** (esperas de confirmación): el flujo documentado es el de FORJA; depende de retirar las skills.
- **C5** (ceremonia): resuelta con los tres niveles.
- **C6** (archivar con avisos): resuelta con las condiciones de `forja change archive`.
- **C7** (usar OpenSpec a mano): resuelta en `docs/`; **pendiente en `AGENTS.md`** (fuera de mi alcance) y en la plantilla (IMPL-ADOPT).
- **C8** («no se sustituye»): resuelta con D-032.
- **C9** (D-009/D-013 en `config.yaml`): resuelta en FORJA; la plantilla es de IMPL-ADOPT.

La incoherencia de la spec `forja-adoption` (relevo) ya la cubre el delta del cambio.

## Pendiente para el coordinador

1. `AGENTS.md`: `openspec validate` → `forja change validate --all`; `openspec-propose` →
   `forja change new` y skill `forja`; añadir ENGINEERING a las fuentes de verdad.
2. `README.md` (enlazar ENGINEERING), `CHANGELOG.md` y `ROADMAP.md`.
3. `templates/project/openspec/config.yaml` citaba «ADOPTION.md §6», que ya no existe.
4. Contrastar con la implementación: opciones de `forja change`, `setup`, códigos de `adopt` con
   una skill personalizada (¿2 o solo informe?) y reanudación de una adopción interrumpida.
5. RP2: según D5, `adopt` sustituye enteros los bloques `agents` y `claude`; los de v0.3.0 pueden
   tener datos del proyecto. He documentado el traslado a mano; conviene probarlo en el E2E.
6. REL: subir la versión a 0.6.0 y crear el tag que ADOPTION ya cita.
7. MISSIONS no describe la vuelta de v0.6.0 a v0.5.1; no he comprobado la compatibilidad.
8. K-011 sigue citando `openspec instructions` como comprobación (solo podía tocar enlaces).

## Lo que no comprobé

- No ejecuté comandos ni pruebas; `config.yaml` no se ha validado con OpenSpec (las reglas con
  `": "` van entrecomilladas, K-011).
- `forja change`, `forja setup` y `forja adopt` no estaban en el árbol al escribir: se documentan
  según el diseño y los briefs. `start` y las clases de trabajo sí se cotejaron leyendo el código.
- El estado de RP2 y CallejeroCAT procede del brief; no abrí esos proyectos.
- No leí la orden de Dirección: las referencias a §14 y §16 proceden del brief.
- No comprobé los enlaces con una herramienta.
