# Brief DOC · Simplificación documental de FORJA v0.6.0 (Bloque H)

Misión FORJA `ingenieria-unificada`. Coordinador: Claude Code. Ejecutas una tarea automática de
FORJA (`executor: claude`). No abras ciclos, no lances agentes y no uses Git.

## Lee primero

`openspec/changes/ingenieria-unificada/design.md` (todo; D1–D7 son la nueva norma),
`openspec/changes/ingenieria-unificada/audit/MATRIZ.md` (§3: contradicciones C1–C9 que debes
eliminar), `openspec/changes/ingenieria-unificada/specs/*/spec.md`, `AGENTS.md`, `docs/ROADMAP.md`
y cada archivo que vas a editar.

## Archivos

- **Puedes modificar o crear:** `docs/ADOPTION.md`, `docs/MISSIONS.md`, `docs/COLLABORATION.md`,
  `docs/OPENSPEC-PRACTICES.md`, `docs/DECISIONS.md`, `docs/GIT-WORKFLOW.md` (solo si contradice el
  diseño), `docs/BACKLOG.md`, `docs/knowledge/README.md` (solo enlaces), un documento nuevo
  `docs/ENGINEERING.md`, `openspec/config.yaml` y tu informe
  `openspec/changes/ingenieria-unificada/coordination/RESULT-DOC.md`.
- **No toques:** código, pruebas, `templates/`, `AGENTS.md`, `CLAUDE.md`, `README.md`,
  `CHANGELOG.md`, `docs/ROADMAP.md`, `docs/RELEASE-*`, `docs/PILOTO-GIT.md`, `docs/QUOTA-MONITOR.md`,
  `handoffs/`, `openspec/specs/`, ni la carpeta del cambio salvo tu informe. Otros agentes
  implementan en paralelo `forja/change`, `forja adopt` y las plantillas según el diseño.

## Qué hacer

1. **`docs/ENGINEERING.md` (nuevo, canónico, ≤ 160 líneas):** el ciclo de ingeniería de FORJA:
   etapas y artefactos (D1), los tres niveles de proporcionalidad y cómo elegir, la interfaz
   única (D3) con una tabla de comandos, la autoridad por tipo de información (D4) con las reglas
   de `plan`, `sync` y `archive`, la separación especificación/implementación/QA, y la
   dependencia interna de OpenSpec (D2: `forja setup`, versión fijada, telemetría desactivada;
   nadie invoca `openspec` directamente). Enlaza el resto en lugar de repetirlo.
2. **`docs/ADOPTION.md`:** el protocolo pasa a apoyarse en `forja adopt` (D5): instalación
   (`forja setup` una vez por equipo, versión `v0.6.0`), diagnóstico, `--apply` en la rama de
   adopción, lo que el agente sigue decidiendo (reglas funcionales, desviaciones, `PENDIENTE`),
   validación y commit. Sustituye el paso 6 (OpenSpec) por lo que hace `adopt`. Añade una sección
   **«Migración desde OpenSpec»** con los tres escenarios (nuevo, proyecto con OpenSpec, proyecto
   con FORJA y OpenSpec), su recuperación con Git y la **preparación de RP2 y CallejeroCAT**:
   RP2 (`D:\dev\nuevo-reparto-v2\reparto-bike-2`) tiene FORJA v0.3.0 adoptado, OpenSpec con un
   cambio activo y 7 + 7 skills de OpenSpec → escenario «FORJA + OpenSpec» (actualización);
   CallejeroCAT (`D:\dev\callejero-cat`) tiene OpenSpec sin FORJA y 7 + 7 skills → escenario
   «proyecto con OpenSpec»; **sigue en proyectos en espera** hasta que Dirección lo ordene (se
   adopta con `--allow-protected` solo entonces). Ninguno se modifica en esta versión. Mantén el
   registro de proyectos y las reglas de preservación; elimina lo redundante con ENGINEERING.md.
3. **`docs/MISSIONS.md`:** añade `start` (D6) a la tabla de comandos y a la operación, el
   desglose «Trabajo por clase» en «Progreso y ETA», y una sección breve «Misión de un cambio»
   (`forja change plan` → `mission init/add` → `run/drive` → `forja change sync` → `archive`;
   misión con el mismo ID que el cambio). Actualiza la versión del ejemplo si cita v0.5.x como
   vigente.
4. **`docs/COLLABORATION.md`:** elimina o redirige las instrucciones que enseñan un flujo propio de
   OpenSpec (skills `openspec-*`, «proponer en OpenSpec», marcar casillas a mano en misiones) al
   flujo de ENGINEERING.md; conserva la metodología de coordinación.
5. **`docs/OPENSPEC-PRACTICES.md`:** conviértelo en histórico breve: las buenas prácticas
   recuperadas de RP2 y NensGo se conservan (son la base de `config.yaml`), pero la frase «OpenSpec
   es nuestra herramienta de especificaciones; no se modifica ni se sustituye» queda **sustituida**
   por D-032 (señálalo, no la borres sin rastro).
6. **`docs/DECISIONS.md`:** añade, con fecha 12/12/2026 y quién decide:
   - **D-032** (Dirección, orden v0.6.0): FORJA es el único sistema de ingeniería autorizado;
     puede usar componentes externos internamente; OpenSpec pasa a componente interno gestionado
     por FORJA (`forja change`, `forja setup`, `forja adopt`). Sustituye la regla «OpenSpec no se
     modifica ni se sustituye» y matiza D-011/D-012 donde citen OpenSpec como sistema aparte.
   - **D-033** (Claude, diseño D2; ámbito autorizado por la orden §16): excepción acotada a D-002:
     Node ≥ 22.20 y el paquete npm `@fission-ai/openspec` 2.2.0 fijado con lockfile, instalado
     por `forja setup` en `FORJA_HOME`; el código de FORJA sigue en Python estándar.
   - **D-034** (Claude, diseño D1 y D4): proporcionalidad en tres niveles y autoridad única del
     avance: casillas enlazadas `(forja: ID)` ← SQLite por `forja change sync`; sin enlace,
     `tasks.md`.
   - **D-035** (Dirección §14; diseño D6): medición del trabajo por clase y `forja mission start`.
   Actualiza la tabla de vigencia (D-002 matizada por D-033; D-011 y D-012 matizadas por D-032)
   sin borrar filas.
7. **`docs/BACKLOG.md`:** cierra con referencia a D-035 la mejora «Medir el trabajo efectivo del
   agente coordinador»; añade como limitación conocida que una tarea del ejecutor Claude solo lee
   bajo su `cwd`, de modo que las tareas que leen todo el repositorio reservan la raíz y se
   ejecutan en serie; añade «Actualizar la versión fijada de OpenSpec» como mejora futura
   (decisión con pruebas del contrato de la CLI).
8. **`openspec/config.yaml`:** el `context` ya no debe afirmar que D-009 y D-013 siguen vigentes
   (A1 C9); redúcelo a lo que la guía de artefactos necesita (idioma, proyecto en una frase,
   fuentes de verdad, verdad de los datos) y remite a AGENTS.md. Ajusta las `rules` para que
   `tasks` pida enlazar con `(forja: ID)` las casillas de una misión y no marcarlas a mano.
9. Coherencia: busca en `docs/` menciones a skills `openspec-*`, `openspec init`, `openspec
   update`, `openspec validate`, `openspec archive` como operación del usuario y sustitúyelas por
   la interfaz de FORJA (los documentos históricos `RELEASE-*` y `PILOTO-GIT.md` no se tocan).

Escribe en español, frases claras y breves, sin repetir lo que ya dice otro documento: enlaza.

## Entrega

`RESULT-DOC.md`: archivos modificados y por qué, contradicciones de A1 §3 eliminadas (C1–C9, una
línea cada una), dudas que dejas al coordinador y lo que no comprobaste.
