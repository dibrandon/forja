# Brief Codex 8 · Revisión de seguridad de A3 refinado (papel desarrollador), solo lectura

- **Base:** `feat/fix-unico-v0.3.1`, `HEAD` actual. Resultados en `docs/PILOTO-GIT.md`, sección «D2».
  Perfil v2 en `coordination/d2/forja-git-dev-v2.config.toml`, instalado en
  `~/.codex/forja-git-dev-v2.config.toml`. Piloto: `D:\dev\forja-pilotos\git-b*`.
- **Papel:** revisor independiente del mecanismo, que Claude ajustó a partir de tu propuesta: el
  directorio del gitdir propio pasó a `write`, con `commondir`, `gitdir` y `config.worktree` en
  `read` y `config.worktree` creado de antemano.
- **Criterio de Dirección:** no aceptar riesgos altos; nada sin certificar en RP2.

## Revisa

1. ¿Quedan resueltos los tres hallazgos altos de tu revisión 5?
   - (1) alcance sobre `.git`;
   - (2) `core.hooksPath` y `config.worktree`;
   - (3) evidencia limpia sin A2.
2. ¿Qué escrituras permite aún v2 y qué riesgo tienen? Por ejemplo: objetos nuevos, `logs/HEAD`,
   el bloqueo `config.worktree.lock`, refs `codex/*` de otras sesiones de Codex, archivos nuevos en
   el gitdir propio.
3. ¿Es suficiente la evidencia? Sandbox con tu script, sesión real T01, T05–T08 y T13. ¿Qué falta
   para certificar el papel desarrollador en S3? ¿Y en S2 o S4?
4. Papel integrador: valora la conclusión de elevar a Dirección un ejecutor acotado (Git Gateway
   mínimo) y contrástala con alternativas que no exijan infraestructura nueva.
5. Requisitos de instalación por proyecto:
   - preflight de `worktreeConfig` y `core.hooksPath`;
   - crear `config.worktree` y los directorios `codex/`;
   - `cwd` exacto (K-024);
   - convención de ramas `codex/*`;
   - restauración.

## Entregable

Respuesta final de 60 líneas como máximo, con:

- veredicto para el papel desarrollador: certificable, certificable con condiciones o no;
- hallazgos con gravedad, evidencia y propuesta;
- pruebas que faltan.
