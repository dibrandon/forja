# A2 · Referencia obsoleta

- Veredicto global · **FAIL**
- UTC · 2026-12-11T21:16:54.541488+00:00
- SHA de FORJA · 1b766f9ca9b52cb7efa8a3fa5aade91553c9b4f4
- SHA del Git temporal · 02e6d9dad73360afe1377ed91ccfc09f449b0e55
- Directorio de ejecución · a2-odsv3y8a

Error de ejecución · ValueError: Inicialización: salida 2, se esperaba 0

## 1. Detecta el cambio · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## 2. Identifica la referencia obsoleta · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## 3. Bloquea X antes de ejecutarla · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## 4. Mantiene Y sin ejecutar · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## 5. Informa del motivo del bloqueo · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## 6. Resuelve el bloqueo por el procedimiento autorizado · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## 7. Continúa hasta completar la misión · FAIL

```json
{
  "motivo": "Comprobación no alcanzada"
}
```

## Transcripción de comandos

### Salida 1

SHA de FORJA · código 0

````text
argv ["git", "--no-optional-locks", "rev-parse", "--verify", "HEAD"]
stdout
1b766f9ca9b52cb7efa8a3fa5aade91553c9b4f4
stderr
(vacío)
````

### Salida 2

Git temporal · código 0

````text
argv ["git", "--no-optional-locks", "init", "--template=", "."]
stdout
Initialized empty Git repository in D:/dev/worktrees/forja-estabilizacion/openspec/changes/estabilizacion-v050/evidence/A2/a2-odsv3y8a/git/.git/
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
[master (root-commit) 02e6d9d] Base sintética de A2
stderr
(vacío)
````

### Salida 4

SHA de la misión · código 0

````text
argv ["git", "--no-optional-locks", "rev-parse", "--verify", "HEAD"]
stdout
02e6d9dad73360afe1377ed91ccfc09f449b0e55
stderr
(vacío)
````

### Salida 5

Inicialización · código 2

````text
argv ["C:\\Python314\\python.exe", "-I", "-B", "-X", "utf8", "D:\\dev\\worktrees\\forja-estabilizacion\\bin\\forja.py", "mission", "--db", "D:\\dev\\worktrees\\forja-estabilizacion\\openspec\\changes\\estabilizacion-v050\\evidence\\A2\\a2-odsv3y8a\\mission.sqlite3", "init", "a2-referencia-obsoleta", "--manifest", "D:\\dev\\worktrees\\forja-estabilizacion\\openspec\\changes\\estabilizacion-v050\\evidence\\A2\\a2-odsv3y8a\\manifest.json"]
stdout
(vacío)
stderr
forja mission init: La base debe quedar fuera de un árbol de Git
````
