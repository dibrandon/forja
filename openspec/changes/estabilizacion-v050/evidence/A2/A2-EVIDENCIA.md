# A2 · Referencia obsoleta

- Veredicto global · **PASS**
- UTC · 2026-12-12T02:19:35.671033+00:00
- SHA de FORJA · 1e2e278e3ea2a27ea1bc1184919d8924066dec89
- SHA del Git temporal · 19d13b2170dd8ae58fbb8892fae39746ad6faa61
- Directorio temporal de ejecución · forja-a2-hubbyy45

## 1. Detecta el cambio · PASS

```json
{
  "sha256_registrado": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
  "sha256_modificado": "9274074b044ab9952423f3905ae1ea99a7bacf16019d3ca7c79b2ab036b2361f",
  "vigencia": "obsolete",
  "motivo": "digest_distinto"
}
```

Salidas CLI · [Handoff vigente](#salida-9), [Handoff obsoleto](#salida-12)

## 2. Identifica la referencia obsoleta · PASS

```json
{
  "referencia_antes": {
    "id": 1,
    "task_id": "P",
    "block_id": "A2",
    "attempt_id": "91056a7a-05dd-476a-ada0-1a6c03b2dd55",
    "kind": "resultado",
    "path": "P.txt",
    "sha256": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
    "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
    "authority": "forja:runner:shell",
    "status": "current",
    "issue": null
  },
  "referencias_despues": [
    {
      "id": 1,
      "task_id": "P",
      "block_id": "A2",
      "attempt_id": "91056a7a-05dd-476a-ada0-1a6c03b2dd55",
      "kind": "resultado",
      "path": "P.txt",
      "sha256": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "authority": "forja:runner:shell",
      "status": "obsolete",
      "issue": "digest_distinto"
    }
  ]
}
```

Salidas CLI · [Handoff vigente](#salida-9), [Handoff obsoleto](#salida-12)

## 3. Bloquea X antes de ejecutarla · PASS

```json
{
  "codigo_ciclo": 2,
  "tarea": {
    "id": "X",
    "block_id": "A2",
    "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
    "agent": "shell",
    "executor": "shell",
    "state": "blocked",
    "priority": 0,
    "block_reason": "evidence",
    "unmet_dependencies": [],
    "waiting": null
  },
  "inicio_registrado": false,
  "salida_existe": false
}
```

Salidas CLI · [Ciclo con referencia alterada](#salida-10), [Estado bloqueado](#salida-11), [Informe bloqueado](#salida-13)

## 4. Mantiene Y sin ejecutar · PASS

```json
{
  "tarea": {
    "id": "Y",
    "block_id": "A2",
    "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
    "agent": "shell",
    "executor": "shell",
    "state": "pending",
    "priority": 0,
    "block_reason": null,
    "unmet_dependencies": [
      {
        "prerequisite_id": "X",
        "state": "blocked",
        "block_reason": "evidence"
      }
    ],
    "waiting": "dependencies"
  },
  "inicio_registrado": false,
  "salida_existe": false
}
```

Salidas CLI · [Ciclo con referencia alterada](#salida-10), [Estado bloqueado](#salida-11), [Informe bloqueado](#salida-13)

## 5. Informa del motivo del bloqueo · PASS

```json
{
  "causa_status": "evidence",
  "causa_informe": "- Causa del bloqueo · evidence",
  "evidencia_informe": "  - Evidencia #1 · P.txt · tipo resultado · SHA-256 c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · autoridad forja:runner:shell · obsoleta (digest_distinto)"
}
```

Salidas CLI · [Estado bloqueado](#salida-11), [Informe bloqueado](#salida-13)

## 6. Resuelve el bloqueo por el procedimiento autorizado · PASS

```json
{
  "sha256_restaurado": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
  "referencia_restaurada": {
    "id": 1,
    "task_id": "P",
    "block_id": "A2",
    "attempt_id": "91056a7a-05dd-476a-ada0-1a6c03b2dd55",
    "kind": "resultado",
    "path": "P.txt",
    "sha256": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
    "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
    "authority": "forja:runner:shell",
    "status": "current",
    "issue": null
  },
  "tarea": {
    "id": "X",
    "block_id": "A2",
    "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
    "agent": "shell",
    "executor": "shell",
    "state": "pending",
    "priority": 0,
    "block_reason": null,
    "unmet_dependencies": [],
    "waiting": null
  }
}
```

Salidas CLI · [Resolve con referencia alterada](#salida-14), [Estado tras el rechazo de resolve](#salida-15), [Resolve tras restaurar](#salida-16), [Handoff restaurado](#salida-17), [Estado tras restaurar y resolver](#salida-18)

## 7. Continúa hasta completar la misión · PASS

```json
{
  "estados": {
    "P": "completed",
    "X": "completed",
    "Y": "completed"
  },
  "inicios": {
    "P": 1,
    "X": 1,
    "Y": 1
  },
  "sha256_salidas": {
    "P": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
    "X": "3769fd4cdc6d94c17244edd4f153448f74aa5ac1bb8ba334ba66211c135802de",
    "Y": "864daba8b420def8d2faf8066cde8a19d16de31d7ac15bcc5bcf1abb33dc75c1"
  }
}
```

Salidas CLI · [Ciclo de continuación](#salida-19), [Estado final](#salida-20), [Informe final](#salida-21)

## Transcripción de comandos

### Salida 1

SHA de FORJA · código 0

````text
argv ["git", "--no-optional-locks", "rev-parse", "--verify", "HEAD"]
stdout
1e2e278e3ea2a27ea1bc1184919d8924066dec89
stderr
(vacío)
````

### Salida 2

Git temporal · código 0

````text
argv ["git", "--no-optional-locks", "init", "--template=", "."]
stdout
Initialized empty Git repository in C:/Users/kuro/AppData/Local/Temp/forja-a2-hubbyy45/git/.git/
stderr
hint: Using 'master' as the name for the initial branch. This default branch name
hint: is subject to change. To configure the initial branch name to use in all
hint: of your new repositories, which will suppress this warning, call:
hint: 
hint: 	git config --global init.defaultBranch <name>
hint: 
hint: Names commonly chosen instead of 'master' are 'main', 'trunk' and
hint: 'development'. The just-created branch can be renamed via this command:
hint: 
hint: 	git branch -m <name>
````

### Salida 3

Commit sintético · código 0

````text
argv ["git", "--no-optional-locks", "-c", "user.name=FORJA A2", "-c", "user.email=a2@example.invalid", "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "Base sintética de A2"]
stdout
[master (root-commit) 19d13b2] Base sintética de A2
stderr
(vacío)
````

### Salida 4

SHA de la misión · código 0

````text
argv ["git", "--no-optional-locks", "rev-parse", "--verify", "HEAD"]
stdout
19d13b2170dd8ae58fbb8892fae39746ad6faa61
stderr
(vacío)
````

### Salida 5

Inicialización · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "init", "a2-referencia-obsoleta", "--manifest", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\manifest.json"]
stdout
Misión a2-referencia-obsoleta registrada
stderr
(vacío)
````

### Salida 6

Alta de P · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "add", "a2-referencia-obsoleta", "--file", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\P.json"]
stdout
Tareas registradas: 1
stderr
(vacío)
````

### Salida 7

Ciclo de P · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "run", "a2-referencia-obsoleta"]
stdout
Misión a2-referencia-obsoleta · Todas las tareas están completadas
stderr
(vacío)
````

### Salida 8

Alta de X e Y · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "add", "a2-referencia-obsoleta", "--file", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\X.json"]
stdout
Tareas registradas: 2
stderr
(vacío)
````

### Salida 9

Handoff vigente · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "handoff", "a2-referencia-obsoleta", "X"]
stdout
{
  "schema": "forja.mission-handoff/1",
  "mission_id": "a2-referencia-obsoleta",
  "scope_root": "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\git",
  "task_id": "X",
  "block_id": "A2",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "event_seq": 6,
  "references": [
    {
      "id": 1,
      "task_id": "P",
      "block_id": "A2",
      "attempt_id": "91056a7a-05dd-476a-ada0-1a6c03b2dd55",
      "kind": "resultado",
      "path": "P.txt",
      "sha256": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "authority": "forja:runner:shell",
      "status": "current",
      "issue": null
    }
  ],
  "missing_outputs": []
}
stderr
(vacío)
````

### Salida 10

Ciclo con referencia alterada · código 2

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "run", "a2-referencia-obsoleta"]
stdout
Misión a2-referencia-obsoleta · Hay un bloqueo persistente
stderr
(vacío)
````

### Salida 11

Estado bloqueado · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "status", "a2-referencia-obsoleta", "--json"]
stdout
{
  "schema": "forja.mission-status/1",
  "mission_id": "a2-referencia-obsoleta",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "paused": false,
  "event_seq": 8,
  "tasks": [
    {
      "id": "P",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "completed",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "X",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "blocked",
      "priority": 0,
      "block_reason": "evidence",
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "Y",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "pending",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [
        {
          "prerequisite_id": "X",
          "state": "blocked",
          "block_reason": "evidence"
        }
      ],
      "waiting": "dependencies"
    }
  ]
}
stderr
(vacío)
````

### Salida 12

Handoff obsoleto · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "handoff", "a2-referencia-obsoleta", "X"]
stdout
{
  "schema": "forja.mission-handoff/1",
  "mission_id": "a2-referencia-obsoleta",
  "scope_root": "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\git",
  "task_id": "X",
  "block_id": "A2",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "event_seq": 8,
  "references": [
    {
      "id": 1,
      "task_id": "P",
      "block_id": "A2",
      "attempt_id": "91056a7a-05dd-476a-ada0-1a6c03b2dd55",
      "kind": "resultado",
      "path": "P.txt",
      "sha256": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "authority": "forja:runner:shell",
      "status": "obsolete",
      "issue": "digest_distinto"
    }
  ],
  "missing_outputs": []
}
stderr
(vacío)
````

### Salida 13

Informe bloqueado · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "report", "a2-referencia-obsoleta"]
stdout
# Informe de misión a2-referencia-obsoleta

- Instantánea operativa · secuencia de eventos 8 · UTC 2026-12-12T02:19:40.033082+00:00
- SHA base · 19d13b2170dd8ae58fbb8892fae39746ad6faa61
- Admisión · sin pausa
- Autoridad de alcance, autorizaciones, decisiones y reservas · «Misión activa» en MISION.md

## Tareas

### P · completed

- Bloque A2 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · agente shell · ejecutor shell
- Intento 1 · 91056a7a-05dd-476a-ada0-1a6c03b2dd55 · completed · inicio 2026-12-12T02:19:37.385569+00:00 · fin 2026-12-12T02:19:37.766958+00:00 · código de salida 0
  - Detalle del intento · [redactado]
  - Tokens · entrada desconocido, entrada en caché desconocido, salida desconocido, razonamiento desconocido · fuente desconocido
  - Cuota registrada · desconocido
  - Evidencia #1 · P.txt · tipo resultado · SHA-256 c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · autoridad forja:runner:shell · obsoleta (digest&#95;distinto)

### X · blocked

- Bloque A2 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · agente shell · ejecutor shell
- Causa del bloqueo · evidence
- Predecesoras · P (completed)

### Y · pending

- Bloque A2 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · agente shell · ejecutor shell
- Predecesoras · X (blocked)

## Eventos

- #1 · 2026-12-12T02:19:36.661547+00:00 · task&#95;added · tarea P · intento desconocido
- #2 · 2026-12-12T02:19:37.384159+00:00 · task&#95;ready · tarea P · intento desconocido
- #3 · 2026-12-12T02:19:37.385754+00:00 · task&#95;running · tarea P · intento 91056a7a-05dd-476a-ada0-1a6c03b2dd55
- #4 · 2026-12-12T02:19:37.768045+00:00 · task&#95;completed · tarea P · intento 91056a7a-05dd-476a-ada0-1a6c03b2dd55
- #5 · 2026-12-12T02:19:38.154079+00:00 · task&#95;added · tarea X · intento desconocido
- #6 · 2026-12-12T02:19:38.154180+00:00 · task&#95;added · tarea Y · intento desconocido
- #7 · 2026-12-12T02:19:38.913048+00:00 · task&#95;ready · tarea X · intento desconocido
- #8 · 2026-12-12T02:19:38.913200+00:00 · task&#95;blocked · tarea X · intento desconocido
  - Causa · evidence
stderr
(vacío)
````

### Salida 14

Resolve con referencia alterada · código 2

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "resolve", "a2-referencia-obsoleta", "X", "--reason", "Control A2 con la referencia todavía alterada"]
stdout
(vacío)
stderr
forja mission resolve: Evidencia obsoleta: P.txt (digest_distinto)
````

### Salida 15

Estado tras el rechazo de resolve · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "status", "a2-referencia-obsoleta", "--json"]
stdout
{
  "schema": "forja.mission-status/1",
  "mission_id": "a2-referencia-obsoleta",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "paused": false,
  "event_seq": 8,
  "tasks": [
    {
      "id": "P",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "completed",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "X",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "blocked",
      "priority": 0,
      "block_reason": "evidence",
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "Y",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "pending",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [
        {
          "prerequisite_id": "X",
          "state": "blocked",
          "block_reason": "evidence"
        }
      ],
      "waiting": "dependencies"
    }
  ]
}
stderr
(vacío)
````

### Salida 16

Resolve tras restaurar · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "resolve", "a2-referencia-obsoleta", "X", "--reason", "A2 restauró los bytes originales de P.txt"]
stdout
Tarea X desbloqueada
stderr
(vacío)
````

### Salida 17

Handoff restaurado · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "handoff", "a2-referencia-obsoleta", "X"]
stdout
{
  "schema": "forja.mission-handoff/1",
  "mission_id": "a2-referencia-obsoleta",
  "scope_root": "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\git",
  "task_id": "X",
  "block_id": "A2",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "event_seq": 9,
  "references": [
    {
      "id": 1,
      "task_id": "P",
      "block_id": "A2",
      "attempt_id": "91056a7a-05dd-476a-ada0-1a6c03b2dd55",
      "kind": "resultado",
      "path": "P.txt",
      "sha256": "c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "authority": "forja:runner:shell",
      "status": "current",
      "issue": null
    }
  ],
  "missing_outputs": []
}
stderr
(vacío)
````

### Salida 18

Estado tras restaurar y resolver · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "status", "a2-referencia-obsoleta", "--json"]
stdout
{
  "schema": "forja.mission-status/1",
  "mission_id": "a2-referencia-obsoleta",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "paused": false,
  "event_seq": 9,
  "tasks": [
    {
      "id": "P",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "completed",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "X",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "pending",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "Y",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "pending",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [
        {
          "prerequisite_id": "X",
          "state": "pending",
          "block_reason": null
        }
      ],
      "waiting": "dependencies"
    }
  ]
}
stderr
(vacío)
````

### Salida 19

Ciclo de continuación · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "run", "a2-referencia-obsoleta"]
stdout
Misión a2-referencia-obsoleta · Todas las tareas están completadas
stderr
(vacío)
````

### Salida 20

Estado final · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "status", "a2-referencia-obsoleta", "--json"]
stdout
{
  "schema": "forja.mission-status/1",
  "mission_id": "a2-referencia-obsoleta",
  "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
  "paused": false,
  "event_seq": 15,
  "tasks": [
    {
      "id": "P",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "completed",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "X",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "completed",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    },
    {
      "id": "Y",
      "block_id": "A2",
      "base_sha": "19d13b2170dd8ae58fbb8892fae39746ad6faa61",
      "agent": "shell",
      "executor": "shell",
      "state": "completed",
      "priority": 0,
      "block_reason": null,
      "unmet_dependencies": [],
      "waiting": null
    }
  ]
}
stderr
(vacío)
````

### Salida 21

Informe final · código 0

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "C:\\Users\\kuro\\AppData\\Local\\Temp\\forja-a2-hubbyy45\\mission.sqlite3", "report", "a2-referencia-obsoleta"]
stdout
# Informe de misión a2-referencia-obsoleta

- Instantánea operativa · secuencia de eventos 15 · UTC 2026-12-12T02:19:44.180861+00:00
- SHA base · 19d13b2170dd8ae58fbb8892fae39746ad6faa61
- Admisión · sin pausa
- Autoridad de alcance, autorizaciones, decisiones y reservas · «Misión activa» en MISION.md

## Tareas

### P · completed

- Bloque A2 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · agente shell · ejecutor shell
- Intento 1 · 91056a7a-05dd-476a-ada0-1a6c03b2dd55 · completed · inicio 2026-12-12T02:19:37.385569+00:00 · fin 2026-12-12T02:19:37.766958+00:00 · código de salida 0
  - Detalle del intento · [redactado]
  - Tokens · entrada desconocido, entrada en caché desconocido, salida desconocido, razonamiento desconocido · fuente desconocido
  - Cuota registrada · desconocido
  - Evidencia #1 · P.txt · tipo resultado · SHA-256 c7b74e21983ccc7a7dc203a013a576c8402c29b580cc982a70f07d3f9af9c858 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · autoridad forja:runner:shell · vigente al consultar

### X · completed

- Bloque A2 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · agente shell · ejecutor shell
- Predecesoras · P (completed)
- Intento 1 · 0667712b-8f6e-4e54-af88-52a2967cfef6 · completed · inicio 2026-12-12T02:19:42.602726+00:00 · fin 2026-12-12T02:19:42.999320+00:00 · código de salida 0
  - Detalle del intento · [redactado]
  - Tokens · entrada desconocido, entrada en caché desconocido, salida desconocido, razonamiento desconocido · fuente desconocido
  - Cuota registrada · desconocido
  - Evidencias de entrada · #1
  - Evidencia #2 · X.txt · tipo resultado · SHA-256 3769fd4cdc6d94c17244edd4f153448f74aa5ac1bb8ba334ba66211c135802de · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · autoridad forja:runner:shell · vigente al consultar

### Y · completed

- Bloque A2 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · agente shell · ejecutor shell
- Predecesoras · X (completed)
- Intento 1 · 6b746450-1d23-4d7a-a857-64b8a0217af9 · completed · inicio 2026-12-12T02:19:43.040205+00:00 · fin 2026-12-12T02:19:43.439083+00:00 · código de salida 0
  - Detalle del intento · [redactado]
  - Tokens · entrada desconocido, entrada en caché desconocido, salida desconocido, razonamiento desconocido · fuente desconocido
  - Cuota registrada · desconocido
  - Evidencias de entrada · #2
  - Evidencia #3 · Y.txt · tipo resultado · SHA-256 864daba8b420def8d2faf8066cde8a19d16de31d7ac15bcc5bcf1abb33dc75c1 · base 19d13b2170dd8ae58fbb8892fae39746ad6faa61 · autoridad forja:runner:shell · vigente al consultar

## Eventos

- #1 · 2026-12-12T02:19:36.661547+00:00 · task&#95;added · tarea P · intento desconocido
- #2 · 2026-12-12T02:19:37.384159+00:00 · task&#95;ready · tarea P · intento desconocido
- #3 · 2026-12-12T02:19:37.385754+00:00 · task&#95;running · tarea P · intento 91056a7a-05dd-476a-ada0-1a6c03b2dd55
- #4 · 2026-12-12T02:19:37.768045+00:00 · task&#95;completed · tarea P · intento 91056a7a-05dd-476a-ada0-1a6c03b2dd55
- #5 · 2026-12-12T02:19:38.154079+00:00 · task&#95;added · tarea X · intento desconocido
- #6 · 2026-12-12T02:19:38.154180+00:00 · task&#95;added · tarea Y · intento desconocido
- #7 · 2026-12-12T02:19:38.913048+00:00 · task&#95;ready · tarea X · intento desconocido
- #8 · 2026-12-12T02:19:38.913200+00:00 · task&#95;blocked · tarea X · intento desconocido
  - Causa · evidence
- #9 · 2026-12-12T02:19:41.139321+00:00 · task&#95;pending · tarea X · intento desconocido
- #10 · 2026-12-12T02:19:42.601083+00:00 · task&#95;ready · tarea X · intento desconocido
- #11 · 2026-12-12T02:19:42.602977+00:00 · task&#95;running · tarea X · intento 0667712b-8f6e-4e54-af88-52a2967cfef6
- #12 · 2026-12-12T02:19:43.000628+00:00 · task&#95;completed · tarea X · intento 0667712b-8f6e-4e54-af88-52a2967cfef6
- #13 · 2026-12-12T02:19:43.038751+00:00 · task&#95;ready · tarea Y · intento desconocido
- #14 · 2026-12-12T02:19:43.040446+00:00 · task&#95;running · tarea Y · intento 6b746450-1d23-4d7a-a857-64b8a0217af9
- #15 · 2026-12-12T02:19:43.440233+00:00 · task&#95;completed · tarea Y · intento 6b746450-1d23-4d7a-a857-64b8a0217af9
stderr
(vacío)
````
