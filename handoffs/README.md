# Handoffs de FORJA

Continuidad del desarrollo de FORJA entre Claude Code y Codex. Cada producto mantiene sus
handoffs operativos en su propio repositorio.

Cada handoff debe permitir continuar sin la conversación original: estado, cómo verificarlo,
pendientes con su motivo, restricciones y el siguiente encargo.

Desde v0.3.1, una misión de FORJA tiene **un único archivo de misión**,
`AAAA-MM-DD-<misión>.md`, que se actualiza en su sitio. No se crea un archivo nuevo por sesión ni
por relevo. Lee «Misión activa» al recibir «Continúa la misión» o «Asume la coordinación».
Allí constan alcance, autorizaciones, decisiones, bloques y reservas. Registra las liberaciones
en esa sección. Cuando hay cola, deja el ID y la ubicación autorizada de la base o una
referencia privada para localizarla y consulta en SQLite tareas, intentos y eventos. Los
informes son instantáneas fechadas con secuencia de evento.
[Guía de misiones](../docs/MISSIONS.md)

Al cerrar la misión, «Misión activa» pasa a «Ninguna» y el archivo queda como histórico.
Los handoffs anteriores a v0.3.1 conservan su formato.
