# git-workflow Specification

## Purpose

Que ambos agentes puedan crear ramas, materializar commits, revisar, integrar y relevar dentro de su
autoridad. Para eso, cada capacidad se documenta por superficie de ejecución y queda probada, y
los commits atribuyen con veracidad las contribuciones.

## Requirements

### Requirement: Capacidades Git documentadas por superficie
FORJA SHALL documentar, para cada superficie de cada agente (Codex en VS Code, Codex delegado por
el plugin, `codex exec`, Claude Code), qué operaciones Git puede hacer y en qué condiciones. Cada
afirmación MUST basarse en una prueba registrada con cliente, versión y política efectiva. MUST
NOT afirmarse incapacidad o capacidad absolutas sin esa prueba.

#### Scenario: Resultado de una sola superficie
- **WHEN** una operación funciona desde la CLI de Codex
- **THEN** no se da por certificada para el plugin ni para VS Code hasta probarla en ellos

### Requirement: Diagnóstico Git rectificado
La documentación vigente SHALL describir con precisión la restricción observada. El sandbox de
Codex protege `.git` y el directorio administrativo del worktree. Cada worktree tiene su índice y
su `HEAD`, y los objetos y las referencias son comunes. Los diagnósticos anteriores (INF-1, K-001,
K-014) MUST conservarse como historia fechada, con su rectificación enlazada.

#### Scenario: Instrucción vigente con diagnóstico antiguo
- **WHEN** una instrucción vigente dice «Codex no puede hacer commit» o habla de «índice
  compartido»
- **THEN** se sustituye por el diagnóstico vigente y su contingencia, y el texto antiguo se
  conserva solo en el histórico

### Requirement: Alternativa mínima validada antes de implantar
La configuración que habilite operaciones Git de un agente SHALL ser la alternativa menos compleja
que cumpla los requisitos, elegida tras probarla en repositorios desechables con casos positivos y
negativos. Cada alternativa debe documentar qué controla técnicamente y qué depende de
convenciones. MUST NOT implantarse en un proyecto real sin superar esas pruebas y una revisión
independiente.

#### Scenario: Reglas de prefijo
- **WHEN** la alternativa elegida usa reglas que ejecutan comandos fuera del sandbox
- **THEN** su documentación indica que no es una frontera fuerte, enumera los argumentos y
  destinos que no controla y registra el riesgo residual

#### Scenario: Ninguna alternativa cumple el perímetro
- **WHEN** ninguna alternativa probada demuestra un perímetro aceptable
- **THEN** no se implanta, se mantiene la contingencia y se eleva la decisión a Dirección

### Requirement: Contingencia de integración
Mientras no haya una alternativa validada para una superficie, SHALL usarse la contingencia
legítima: el agente entrega cambios sin commit y el integrador materializa el commit con
atribución fiel. Esta contingencia MUST NOT presentarse como simetría resuelta. Ningún agente MUST
buscar rutas alternativas para ejecutar una operación que un control obligatorio deniega.

#### Scenario: Sandbox deniega el commit
- **WHEN** el sandbox de Codex deniega un commit en una superficie no validada
- **THEN** Codex informa del fallo, deja los cambios, y el integrador los confirma indicando quién
  implementó y quién materializó el commit

### Requirement: Convenciones Git preservadas
Cualquier capacidad nueva SHALL respetar las convenciones vigentes:
- ramas y worktrees propios y commits significativos;
- integración con `--no-ff`;
- identidad del responsable, sin `noreply` donde la norma lo prohíbe.

Sin autorización específica, MUST NOT hacerse squash, rebase, force push, borrado de ramas ni
reescritura del historial.

#### Scenario: Integración local
- **WHEN** un agente integra un bloque en `main` local
- **THEN** usa `merge --no-ff` y verifica ambos padres, el diff y las pruebas

### Requirement: Trazabilidad de contribuciones en commits
El cuerpo de un commit SHALL atribuir con veracidad, cuando proceda:
- implementación, revisión, materialización del commit e integración;
- el modelo y el esfuerzo de razonamiento, si se pueden verificar.

Un dato no verificado MUST indicarse como desconocido, y una revisión pendiente MUST distinguirse
de una realizada. MUST NOT inventarse coautores, correos ni modelos.

#### Scenario: Codex implementa y Claude materializa
- **WHEN** Codex implementa un cambio y Claude hace el commit
- **THEN** el mensaje lo dice explícitamente y mantiene la identidad Git del responsable

#### Scenario: Revisión posterior
- **WHEN** la revisión ocurre después del commit de implementación
- **THEN** se registra en el commit de integración o en su evidencia, sin reescribir el commit
  anterior
