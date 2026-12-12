# FORJA v0.3.1 — Estado de la misión (08/12/2026)

**Veredicto:** GO técnico con condiciones · **Madurez operativa:** pendiente de validación en el
Sprint 3 · **Publicación real:** no autorizada en esta orden; no se ha hecho ningún push ni
despliegue.

## 1. Cobertura 01–12

Cada punto tiene su requisito en las specs de `fix-unico-0812` y su fuente operativa en la matriz
de cobertura de `design.md`.

| Puntos | Dónde | Estado |
| --- | --- | --- |
| 01, 02, 12 | COLLABORATION §2.1 y §3; plantilla HANDOFF | Implementado; O07/E02 PASS. O06 y O09 pendientes |
| 03 | ADOPTION: registro central, paso 7b, actualización idempotente | Implementado; O15 PASS, O14b PASS |
| 04 | COLLABORATION §5; D-014 y D-015 | Implementado |
| 05 | D-016; GIT-WORKFLOW §8; piloto | Saneamiento hecho. Mecanismo de escritura de Codex **no resuelto** |
| 06–08 | COLLABORATION §6 | Implementado; debate O05 aplicado |
| 09, 10 | COLLABORATION §9; base de conocimiento | Implementado; E06 validado |
| 11 | GIT-WORKFLOW §1 | Implementado; aplicado en los commits de la misión |

## 2. Quién hizo qué

- **Claude:** coordinación, plan, normativa, plantillas, saneamiento, entorno del piloto,
  implantación en RP2, integraciones y commits materializados.
- **Codex:** seis revisiones independientes (dos aprobaron, tres rechazaron versiones del
  saneamiento, una rechazó A3), las ejecuciones del piloto, T11 como coordinador, la adopción
  limpia (O15, O14, O14b), E06 y el relevo a ciegas.

## 3. Permisos

- **Reglas globales de Codex saneadas:** 104 → 31, la v5 aprobada en la revisión 4. Copia,
  manifiesto y restauración probada en `%LOCALAPPDATA%\forja\backups\`.
- **Escritura Git de Codex:** rige la contingencia del integrador. El perfil A3 escribe dentro del
  sandbox, pero la revisión de seguridad 5 lo **rechazó**: escritura demasiado amplia sobre `.git`,
  `core.hooksPath` y evidencia mezclada con A2. Las reglas `allow` de proyecto se descartaron.
- **Publicación sin presencia:** no aceptada. El remoto no ciñe ni la referencia ni el SHA.

## 4. Pruebas

| Bloque | Resultado |
| --- | --- |
| T01–T13 | Detalle en `docs/PILOTO-GIT.md` |
| T10 / S4 | NO EJECUTADA |
| T12 | Abierta |
| A3 | Sin certificar |
| O07, O08, E02, E06, E07, O14b, O15 | PASS |
| O06, O09 | Pendientes |

Pruebas de FORJA y `openspec validate --strict` en verde. En RP2, `format:check` y OpenSpec 10/10.

## 5. FORJA

Rama `feat/fix-unico-v0.3.1`, integrada en `main` local `ea557eb`. Estado vigente en
`handoffs/2026-12-08-fix-unico-v0.3.1.md`.

## 6. RP2

Actualización instalada en local en `main` `6e8754d` (`3234e00` y `10bb779`), solo
documentación. v0.3.1 figura como candidata.

## 7. Adopción limpia

PASS en un proyecto sintético distinto, sin modificar FORJA. La segunda ejecución sobre una FORJA
estable no cambió nada.

## 8. Pendiente durante el Sprint 3

Plan en «Misión activa»: relevo real en los dos sentidos, ningún conflicto de reservas, E02 y E07
en contexto real, coste de la contingencia, cuota en los límites de bloque y efectos de las
compactaciones.

## 9. Riesgos, incidencias y decisiones propias

- **Incidencias:**
  - Corrupción por escapes en rutas de Windows, una de ellas en `config.toml` durante dos
    minutos (K-023).
  - `codex exec` se queda esperando stdin.
- **Riesgo general detectado:** `core.hooksPath` hacia el árbol de trabajo. Se añadió al
  preflight de ADOPTION.
- **Decisiones técnicas propias** (todas en `design.md` o en commits):
  - un archivo de misión que se actualiza en su sitio;
  - el párrafo de trazabilidad;
  - retirar las «lecturas» con opciones de escritura o ejecución.

## 10. Acción mínima de Dirección

1. Decidir el mecanismo Git de Codex: (a) perfil más estrecho y repetir los casos, (b) aceptar el
   riesgo residual de A3, o (c) contingencia estable en v0.3.1.
2. Abrir una sesión de Codex en VS Code para S4.
3. Abrir una sesión nueva de Claude para O09.
4. Si se desea, autorizar la publicación de FORJA y RP2, con destino y condiciones.

**Siguiente paso:** decisión 1.
