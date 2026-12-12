# mission-authority Specification

## Purpose

Separar la autoridad que concede Dirección de las capacidades técnicas de los agentes, para que
cualquiera de los dos pueda coordinar, integrar y publicar dentro de lo autorizado sin que una
credencial, regla o aprobación técnica amplíe su autoridad.

## Requirements

### Requirement: Coordinador vigente intercambiable
Claude Code y Codex SHALL ser pares. Cualquiera de los dos MAY asumir la coordinación, y cada
misión MUST tener un único coordinador vigente registrado en el handoff. Dentro del alcance
autorizado, el coordinador SHALL poder planificar, distribuir, revisar e integrar en `main` local.

#### Scenario: Codex coordina
- **WHEN** Codex es el coordinador vigente de una misión
- **THEN** puede planificar, revisar e integrar en local, con las mismas reglas que Claude

#### Scenario: Instrucción antigua de integrador fijo
- **WHEN** un proyecto tiene una instrucción que asigna siempre a Claude la integración
- **THEN** se reconcilia con el coordinador vigente; se conservan las responsabilidades que sí son
  particulares del proyecto, como Atlassian en RP2

### Requirement: Capacidad técnica no es autoridad
Un agente SHALL ejercer sus capacidades solo dentro del ámbito autorizado por Dirección y por la
misión vigente. Credenciales, reglas persistentes o aprobaciones de interfaz MUST NOT sustituir esa
autorización. La autoridad de un proyecto, rama o misión MUST NOT transferirse a otros. Ningún
agente MUST ampliar su autoridad ni alterar los mecanismos que la delimitan.

#### Scenario: Permiso técnico disponible fuera de la misión
- **WHEN** una regla persistente permite técnicamente un push en un proyecto cuya misión no lo
  autoriza
- **THEN** el agente no publica, y registra la discrepancia si la detecta

### Requirement: Publicación solo autorizada
Ningún agente SHALL publicar cambios (push, release o despliegue) que Dirección no haya autorizado.
La autorización MAY venir en el encargo original o concederse después. Si es inequívoca, MUST NOT
exigir una segunda confirmación. La ausencia de Dirección no autoriza nada, pero tampoco invalida
una autorización previa.

#### Scenario: Misión sin autorización de publicación
- **WHEN** la misión no incluye autorización de publicación
- **THEN** ambos agentes dejan el desarrollo integrado y verificado en local, a la espera de
  revisión

#### Scenario: Autorización previa con Dirección ausente
- **WHEN** la misión autoriza de forma inequívoca publicar una rama en un remoto concreto y
  Dirección no está presente
- **THEN** el agente publica dentro de ese alcance sin pedir una nueva confirmación, salvo que lo
  exija un control técnico obligatorio del proveedor

#### Scenario: Destino ambiguo
- **WHEN** la rama, el entorno o el alcance de la publicación son ambiguos
- **THEN** el agente no infiere autorización y resuelve únicamente esa ambigüedad antes de publicar

### Requirement: Preferencia de Codex para publicar
Codex SHALL tener autorización permanente para ejecutar las publicaciones autorizadas y preferencia
para hacer el push y el despliegue. Si Codex no está disponible, no tiene cuota o tiene un
impedimento técnico, Claude MAY ejecutarlas con la autorización existente.

#### Scenario: Codex sin cuota
- **WHEN** una publicación está autorizada y Codex no tiene cuota suficiente
- **THEN** Claude la ejecuta con la misma autorización y lo registra

### Requirement: Verificación de la publicación
El agente que publica SHALL comprobar el resultado en el remoto y, cuando corresponda, el
despliegue. MUST registrar las evidencias. Un intento de push MUST NOT declararse publicación
exitosa.

#### Scenario: Push rechazado
- **WHEN** el remoto rechaza el push
- **THEN** el agente registra el fallo y no declara la publicación

### Requirement: Saneamiento de permisos persistentes
Los permisos persistentes de un agente que ejecuten escrituras o publicaciones fuera de su sandbox
con alcance global SHALL inventariarse y retirarse, con copia de seguridad verificable y
procedimiento de restauración. El saneamiento MUST NOT conceder permisos globales nuevos ni
modificar configuraciones ajenas al hallazgo.

#### Scenario: Regla global de push
- **WHEN** el archivo global de reglas de Codex contiene un `allow` para `git push origin`
- **THEN** se retira tras guardar una copia, se comprueba que ya no coincide y se documenta cómo
  restaurarla

#### Scenario: Restauración
- **WHEN** hay que revertir el saneamiento
- **THEN** la copia restaura el estado previo, y la restauración se verifica comparando el
  resultado con esa copia
