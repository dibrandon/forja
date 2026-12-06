# Plantillas

`project/` contiene lo que se incorpora a un proyecto: AGENTS.md, CLAUDE.md, la configuración
curada de OpenSpec, las plantillas de encargo (BRIEF), revisión (REVIEW), handoff con «Misión
activa» y el registro de adopción `docs/FORJA.md`. `global/` contiene el bloque de descubrimiento
para el archivo global de instrucciones de cada agente. Procedimiento:
[../docs/ADOPTION.md](../docs/ADOPTION.md). Los marcadores `{{…}}` se sustituyen al adoptarlas;
lo que FORJA añade a archivos existentes va entre `<!-- forja:start -->` y `<!-- forja:end -->`.
