## 1. Preflight y registro

<!-- Las casillas con «(forja: ID)» reflejan tareas de la misión `dev-mode`. Su estado lo rige
     SQLite y se sincroniza con `forja change sync dev-mode --write`; no se marcan a mano. -->

- [x] 1.1 Preflight: base v0.6.0, rama y worktree propios, cuotas, misión `inteligencia-hibrida` intacta (pausada), registro del cambio y de la cola; evidencia `evidence/P0-PREFLIGHT.md` (forja: P0)

## 2. Inventarios deterministas (solo lectura)

- [x] 2.1 Inventario de hardware con `tools/inventario_hw.ps1`; comprobación: JSON válido con todas las secciones y sin errores salvo las marcadas `requiere_admin` (forja: I01-HW)
- [x] 2.2 Inventario de dependencias de FORJA, Reparto Bike 2 y CallejeroCAT y de las herramientas instaladas con `tools/inventario_deps.py`; comprobación: JSON válido con los tres repositorios (forja: I04-DEPS)

## 3. Informes de investigación

- [x] 3.1 I01 · hardware y compatibilidad con Linux; `research/I01.md` con fuentes y riesgos por componente (forja: I01)
- [x] 3.2 I02 · distribución: siete candidatas como mínimo, tres finalistas, matriz y recomendación con versión; `research/I02.md` (forja: I02)
- [x] 3.3 I03 · discos, arranque dual, cifrado, EFS y respaldo, con procedimiento reversible; `research/I03.md` (forja: I03)
- [x] 3.4 I04 · entorno de desarrollo e inventario de dependencias obligatorias, opcionales y prescindibles; `research/I04.md` (forja: I04)
- [x] 3.5 I05 · IA local: drivers, CUDA, runtimes y mediciones que hay que repetir; `research/I05.md` (forja: I05)
- [x] 3.6 I06 · ingeniería multiagente en Linux; `research/I06.md` (forja: I06)
- [x] 3.7 I07 · portabilidad de FORJA v0.6.0 y v0.7.0 con clasificación 1–4 por dependencia; auditoría de Codex y revisión del coordinador; `research/I07/I07.md` y `review/I07-REVISION.md` (forja: I07-AUDIT, I07-REV)
- [x] 3.8 I08 · contención nativa y protocolo de acreditación experimental; `research/I08.md` (forja: I08)
- [x] 3.9 I09 · operación autónoma y recursos delegables al sistema; `research/I09.md` (forja: I09)
- [x] 3.10 I10 · optimización de DEV-MODE; `research/I10.md` (forja: I10)
- [x] 3.11 I11 · plan de migración del fin de semana; `research/I11.md` (forja: I11)
- [x] 3.12 I12 · oportunidades no contempladas, por prioridad y coste; `research/I12.md` (forja: I12)
- [x] 3.13 I13 · maximización del rendimiento y protocolo comparativo Windows/Linux; `research/I13.md` (forja: I13)

## 4. Síntesis para Dirección

- [x] 4.1 Arquitectura propuesta, inventario de dependencias consolidado, planes de instalación, validación y recuperación, manifiesto reproducible y borradores no ejecutables en `plan/`; comprobación: cada borrador aborta si se ejecuta sin la variable de autorización (forja: PLAN)
- [x] 4.2 Resumen ejecutivo con decisiones pendientes de Dirección y recomendación; `RESUMEN-EJECUTIVO.md` (forja: RESUMEN)

## 5. Decisión de Dirección

- [x] 5.1 Dirección elige la distribución, aprueba la arquitectura y autoriza (o no) la migración; se registra en «Misión activa». Registrada el 14/12/2026: Ubuntu 26.04 LTS y arranque dual aceptados; migración condicionada a respaldos comprobados y a autorización expresa antes de particionar (D-037)
