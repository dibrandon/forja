# Q2 · Aceptación técnica (Claude Code, tarea manual, 12/12/2026 03:50)

**SHA aceptado:** punta de `feat/estabilizacion-v050` en el commit que contiene este archivo,
sobre `259cbb4`.

## Comprobaciones de Claude (fuera del sandbox)

| Comprobación | Resultado |
| --- | --- |
| Suite completa en el worktree | `Ran 218 tests`, OK, 3 omitidas (enlaces simbólicos; privilegio de Windows, justificado en P0). Antes había 193. |
| OpenSpec | `openspec validate --all --strict`: 6/6. |
| Versión | `forja/__init__.py` = `0.5.0rc1`. Changelog y `docs/RELEASE-v0.5.0-rc.1.md` preparados por F. |
| A2 real | `a2_run.py` exit 0: **7/7 PASS** (detecta, identifica, bloquea, no ejecuta dependientes, informa, resuelve y continúa). |
| A1 real | Exit 2, **no concluyente**, tal como corresponde. Escenarios `clean` y `denied` completados (38 procesos, 19/19 arranques Python trazados, 0 indicios y 0 accesos de DW Forge, con DW Forge inaccesible al árbol Python en `denied`). LPAC/AppContainer no arrancan sin admin. **Independencia funcional demostrada; aislamiento de SO y E/S nativa de `codex.exe` no demostrados.** |
| Rollback de la candidata (clon local) | Merge `--no-ff`: 218 OK. `git revert -m 1`: árbol idéntico a `15fcfd6`, 193 OK; `forja quota status --offline` rc 0. |
| C (contexto) | Inconcluso según su protocolo, sin cambiar criterios. Causa explicada: unos 30 k tokens de arranque por petición (~49 % instrucciones y herramientas) más el historial reenviado. El número de peticiones domina sobre los bytes del handoff. |
| D (Claude automático) | Recomendación: mantener `manual`. Un piloto de solo lectura sobre datos sintéticos, iniciado por el operador, solo con autorización. |
| No interferencia | RP2 `615e188` y DW Forge `088d77b` sin cambios. Sin push. |
| Limpieza | El directorio temporal del kit A2 (`evidence/A2/a2-odsv3y8a`, con un Git anidado) se movió a la zona privada; no se borró. |

## Salvedades

- Punto 16 de la unificación: **parcial** (no 16/16). Bloquea la **retirada** de DW Forge, no el
  uso de FORJA.
- C sigue pendiente de una segunda pareja válida para cualquier conclusión cuantitativa.
- Autonomía observada: 33 de 35 cierres automáticos. Hubo 3 intervenciones de coordinación de
  Claude (dos replanificaciones y la revisión REV-B) y 2 reinicios del driver, más P0 y Q2.
  Dirección: 0 intervenciones intermedias.

## Recomendación a Dirección

**GO CON CONDICIONES** para usar FORJA en el Sprint 4 de RP2 como **piloto supervisado**:

1. autorización expresa de Dirección y un primer bloque acotado y reversible;
2. Claude como coordinador, con cierres manuales y revisión antes de integrar;
3. sin ejecución desatendida en producción ni retirada de DW Forge hasta cerrar el aislamiento
   de A1 en un entorno con admin o equivalente autorizado;
4. rollback disponible (`pre-estabilizacion-20261211` o `git revert -m 1` del merge).
