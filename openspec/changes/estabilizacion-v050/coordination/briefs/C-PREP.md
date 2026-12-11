# C-PREP · Evaluación de consumo de contexto: análisis y preparación (sin lanzar modelos)
Lee primero `openspec/changes/estabilizacion-v050/coordination/REGLAS-CODEX.md` y la sección de la orden (`coordination/ORDEN-DIRECCION.md`) citada. Trabaja de forma autónoma; sin preguntas. Orden §6 completa. Escribe solo en `openspec/changes/estabilizacion-v050/research/C/`.

1. **Causa del 43,9 % vs ~2 %.** Analiza las sesiones reales de E (base y capturas en
   `D:\dev\forja-misiones\unificacion-dwforge-1112\e\` y `E-*.md` archivados) y, si son
   legibles, los JSONL de sesión de Codex correspondientes (`~/.codex/sessions`, **solo
   contadores y tamaños**, nunca copiar texto). Atribuye el contexto por origen (instrucciones de
   sistema/herramientas, AGENTS.md, docs, handoff, resultados de herramientas, relecturas,
   conversación acumulada por turnos, otros) en tokens o bytes declarando el método.
   Explica la diferencia bytes→tokens→caché→cuota.
2. **Protocolo v2** comparable: misma tarea real pequeña, brazos A (lectura completa) y B
   (handoff estructurado FORJA), orden A,B,B,A, modelo gpt-6.2-sol esfuerzo medium, timeout
   600 s (el de 180 s causó el fallo de E3), sesiones nuevas. Prepara **ya** los cuatro
   directorios de sesión `research/C/s1`…`s4` (corpus congelado + `TAREA.md` de cada brazo; s1=A, s2=B, s3=B,
   s4=A; **no modifiques** el `brief.md` fijo que ya existe en cada uno: remite a `TAREA.md`) con salida declarada `respuesta.md`, y la rúbrica en
   `research/C/_sellado/rubrica.json` (la tarea C-SEAL la moverá fuera del alcance antes de
   lanzar). Documenta todo en `research/C/PROTOCOLO-V2.md`. Entrega `research/C/RESULT.md`.
