# knowledge-management Specification

## Purpose

Conservar en fuentes verificables y duraderas el conocimiento necesario para continuar una misión,
cargando al inicio solo lo esencial y consultando el resto bajo demanda, sin perder
justificaciones ni restringir el debate técnico.

## Requirements

### Requirement: Niveles de consulta con mecanismos existentes
FORJA SHALL organizar la información en cuatro niveles de consulta:
- L0, normativa esencial: carga obligatoria, concisa y completa;
- L1, estado operativo («Misión activa»): al iniciar, continuar o relevar;
- L2, conocimiento vigente: según el bloque;
- L3, histórico: bajo demanda.

MUST usar los mecanismos existentes, sin crear sistemas ni carpetas nuevas por nivel.

#### Scenario: Separar archivos que se siguen importando
- **WHEN** se divide un documento, pero las partes se siguen importando todas al inicio
- **THEN** no cuenta como lectura progresiva: lo que no es L0 se enlaza para consultarlo bajo
  demanda

### Requirement: Normativa esencial íntegra en los límites de carga
Las obligaciones esenciales SHALL estar en las instrucciones que cada agente carga al inicio, y
MUST caber dentro del límite efectivo de carga de instrucciones del cliente y la versión que se
usan, comprobado y no supuesto. Una obligación esencial MUST NOT depender de un archivo que pueda
quedar truncado.

#### Scenario: Límite de AGENTS.md de Codex
- **WHEN** las instrucciones combinadas se acercan al límite comprobado de Codex
- **THEN** se mueve el detalle no esencial a documentos enlazados y se verifica que las reglas
  esenciales siguen cargándose

### Requirement: Fuentes canónicas por ámbito
Cada ámbito de información SHALL tener una fuente canónica declarada:
- normativa y autoridad;
- configuración efectiva;
- requisitos de Producto;
- diseño técnico;
- estado operativo;
- código;
- validación;
- aceptación de QA;
- publicación;
- experiencias.

Las memorias de los agentes y las conversaciones MUST NOT tener autoridad normativa. Una fuente
designada MUST mantenerse o dejar de designarse.

#### Scenario: Discrepancia entre fuentes
- **WHEN** dos fuentes discrepan sobre una decisión vigente
- **THEN** se registran la discrepancia, su impacto y la autoridad competente, y el agente resuelve
  solo lo que le corresponde

#### Scenario: Memoria de agente desfasada
- **WHEN** una memoria de agente contradice una fuente canónica
- **THEN** prevalece la fuente canónica, y la memoria se corrige con el mecanismo soportado o se
  registra la limitación

### Requirement: Persistir el conocimiento cuando se adquiere
Antes de que dependan solo de la conversación o de la memoria de un agente, SHALL guardarse en un
artefacto duradero y autorizado:
- requisitos, decisiones y sus razones;
- alternativas descartadas;
- resultados experimentales e incertidumbres;
- bloqueos y evidencias necesarios para continuar.

MUST NOT exigirse guardar transcripciones, pensamientos ni salidas rutinarias.

#### Scenario: Criterios externos usados literalmente
- **WHEN** un bloque necesita el texto literal de criterios de aceptación de una herramienta
  externa
- **THEN** se conserva una referencia verificable y, si las reglas de acceso lo permiten, una copia
  local autorizada antes de usarla; la copia no se convierte en autoridad de Producto

#### Scenario: Informe que solo existe en el chat
- **WHEN** un agente produce un estudio o informe necesario para continuar
- **THEN** lo escribe en una ubicación duradera autorizada antes de cerrar la sesión

### Requirement: Persistir, integrar y publicar son operaciones distintas
FORJA SHALL distinguir tres operaciones:
- persistir: guardar en un destino local duradero autorizado;
- integrar: incorporar al repositorio o a la documentación compartida;
- publicar: transferir a un remoto o sistema externo.

Autorizar una MUST NOT autorizar automáticamente las siguientes.

#### Scenario: Investigación de solo lectura
- **WHEN** una investigación de solo lectura sobre un proyecto protegido produce un informe
- **THEN** se persiste en una ubicación local autorizada fuera del proyecto, sin integrarlo ni
  publicarlo

### Requirement: Gestión de sesiones flexible
Los agentes SHALL poder continuar, compactar o empezar una sesión nueva según su criterio. Antes de
un relevo o de una compactación previsible, MUST persistir el estado y el conocimiento críticos.
FORJA MUST NOT imponer umbrales de tokens, llamadas u horas, ni rebajar el razonamiento o recortar
debates para ahorrar cuota.

#### Scenario: Sesión larga productiva
- **WHEN** una sesión larga sigue siendo útil para el bloque en curso
- **THEN** el agente puede continuarla mientras el estado se mantenga recuperable

### Requirement: Intercambio técnico proporcional
Los briefs SHALL incluir:
- base o SHA, alcance y cambios desde la base;
- criterios afectados, decisiones vigentes y reservas;
- verificación y entregable.

Los intercambios MUST conservar la profundidad que la decisión necesita. Para discrepancias de
seguridad, privacidad, concurrencia, integridad, Producto o contrato técnico, MUST incluir:
- contraejemplo y prueba reproducible;
- alternativas, SHA y quién decide.

#### Scenario: Resultado rutinario
- **WHEN** el resultado es rutinario
- **THEN** basta una conclusión con su referencia

#### Scenario: Hallazgos de revisión
- **WHEN** una revisión cruzada produce hallazgos
- **THEN** se conservan con su evidencia y su estado, no como la etiqueta «revisión hecha»

### Requirement: Registro de experiencias con niveles de autoridad
La base de conocimiento de FORJA SHALL distinguir tres niveles:
- experiencia: informativa;
- buena práctica: recomendada, con evidencia y condiciones;
- norma: obligatoria y aprobada por Dirección.

Cualquier agente MAY registrar experiencias o proponer buenas prácticas. Convertirlas en norma MUST
requerir la decisión de Dirección. Un diagnóstico rectificado MUST enlazar su rectificación sin
borrarse.

#### Scenario: Lección de una investigación
- **WHEN** se registra la lección de las investigaciones 05 o 09
- **THEN** la entrada incluye fecha, ámbito, evidencia, condiciones de validez y nivel, y no crea
  una obligación nueva
