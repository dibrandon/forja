# Handoffs de FORJA

Continuidad del desarrollo de FORJA entre Claude Code y Codex. Un archivo por relevo:
`AAAA-MM-DD-<agente>-<tema>.md`. El más reciente manda. Los handoffs operativos de cada producto
viven en su propio repositorio, no aquí.

Cada handoff debe permitir continuar sin la conversación original: estado, cómo verificarlo,
pendientes con su motivo, restricciones y el siguiente encargo.

Desde v0.3.1, una misión de FORJA tiene **un único archivo de misión**,
`AAAA-MM-DD-<misión>.md`, que se actualiza en su sitio. No se crea un archivo nuevo por sesión ni
por relevo. Su «Misión activa» es la fuente única de estado y de reservas: es lo primero que se
lee con «Continúa la misión» o «Asume la coordinación». Al cerrar la misión, «Misión activa» pasa
a «Ninguna» y el archivo queda como histórico. Los handoffs anteriores a v0.3.1 conservan su
formato.
