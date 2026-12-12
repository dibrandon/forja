## 1. Preflight y normativa

- [x] 1.1 Preflight: Git, cuotas, candidata, evidencias y tag `pre-cierre-20261212`
- [x] 1.2 Auditoría de restricciones ([RESTRICCIONES.md](RESTRICCIONES.md)) y decisiones D-022–D-029
- [x] 1.3 AGENTS, CLAUDE, COLLABORATION, MISSIONS, ADOPTION, plantilla de proyecto y backlog

## 2. Motor

- [x] 2.1 Ejecutor `claude`, esquema v2, concesiones por ejecutor y guarda de recursión
- [x] 2.2 Coordinador con CAS, `drive`, política de reserva por misión y ETA
- [x] 2.3 Revisión independiente de Codex y correcciones; caché de cuota de solo lectura
- [x] 2.4 Validación real: e2e Claude (escritura, denegación y timeout), relevo Codex→Claude

## 3. Independencia y retirada

- [x] 3.1 A1 con DW Forge denegado por ACL y los tres ejecutores ([a1/A1-CIERRE.md](a1/A1-CIERRE.md))
- [x] 3.2 A1 integral: traza WPR del árbol completo con 0 accesos de FORJA a DW Forge, enlaces simbólicos 3/3 e inventario elevado limpio ([a1/A1-CIERRE.md](a1/A1-CIERRE.md))
- [ ] 3.4 Restaurar las ACE Deny residuales de la pasada elevada (`a1/a1_acl_repair_admin.ps1`, una UAC de Dirección) y comprobar `acl-repair-verify.txt` sin ACE ni errores
- [x] 3.3 Procedimiento de retirada de DW Forge ([retirada/](retirada/))

## 4. Publicación

- [x] 4.1 Versión 0.5.0, changelog y notas de versión
- [x] 4.2 Integración en `main`, push, tag `v0.5.0` y release de GitHub
