#!/usr/bin/env bash
# A1 · carga de trabajo SIN elevar, ejecutada mientras a1_admin.ps1 mantiene DW Forge denegado y
# la traza WPR activa. Ejercita FORJA completo: suite, Quota Monitor (lanza Claude y Codex) y una
# misión real con los tres ejecutores (shell, claude, codex) mediante drive.
set -u
EV="D:/dev/forja-misiones/cierre-fundacional/a1"
FORJA="D:/dev/forja"
PY="C:/Python314/python.exe"
CODEX='C:\Users\kuro\AppData\Roaming\npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\vendor\x86_64-pc-windows-msvc\bin\codex.exe'
W="$EV/workload"
log(){ echo "$(date '+%FT%T%z') $*" | tee -a "$EV/workload.log"; }

[ -f "$EV/admin.ready" ] || { echo "falta admin.ready (a1_admin.ps1 o a1_deny_user.ps1)"; exit 9; }
rm -rf "$W"; mkdir -p "$W/repo" "$W/db"
log "inicio · usuario $(whoami) · elevado: $(net session >/dev/null 2>&1 && echo sí || echo no)"

# Control: DW Forge debe estar inaccesible para este usuario sin elevar.
for d in D:/dev/central-agentes-lab D:/dev/worktrees/dw-forge-integration-13; do
  if ls "$d" >/dev/null 2>&1; then log "CONTROL FALLIDO · $d accesible"; else log "control · $d inaccesible"; fi
done
# Archivos profundos abiertos por ruta directa (Windows concede el traverse sin permiso de lista).
for f in "D:/dev/central-agentes-lab/.runtime/tasks.sqlite3" \
         "D:/dev/central-agentes-lab/.runtime/reparto-bike-callejero/node_modules/.bin/acorn" \
         "D:/dev/worktrees/dw-forge-local-worker-11/Abrir DW Forge.cmd"; do
  if head -c 1 "$f" >/dev/null 2>&1; then log "CONTROL FALLIDO · $f legible"; else log "control · $f ilegible"; fi
done

# Muestra aleatoria (a1_*.ps1): ningún archivo debe poder abrirse.
if [ -f "$EV/muestra-dw.txt" ]; then
  "$PY" -X utf8 - "$EV/muestra-dw.txt" <<'PYEOF' | tee -a "$EV/workload.log"
import sys
paths = [l.strip().lstrip("\ufeff") for l in open(sys.argv[1], encoding="utf-8-sig") if l.strip()]
opened = []
for path in paths:
    try:
        with open(path, "rb") as f:
            f.read(1)
        opened.append(path)
    except OSError:
        pass
print(f"control muestra · {len(paths)} archivos · legibles {len(opened)}")
for path in opened[:10]:
    print(f"CONTROL FALLIDO · legible {path}")
PYEOF
fi

cd "$FORJA"
"$PY" -B -X utf8 -m unittest discover -s tests -t . > "$EV/suite.txt" 2>&1; log "suite · código $?"
bin/forja quota status > "$EV/quota.txt" 2>&1; log "quota status · código $?"

cd "$W/repo" && git init -q && git config user.email a1@local && git config user.name a1
printf '# Misión activa\nA1 · carga de independencia. Sin publicación.\n' > activa.md
mkdir -p s c x && touch s/.keep c/.keep x/.keep
printf 'Crea `claude.txt` con el contenido A1-CLAUDE-OK y nada más.\n' > brief-claude.md
printf 'Crea el archivo codex.txt en tu directorio de trabajo con el contenido A1-CODEX-OK. No hagas nada más.\n' > brief-codex.md
git add -A && git commit -qm init && SHA=$(git rev-parse HEAD)
"$PY" -X utf8 - "$W" "$SHA" "$PY" "$CODEX" <<'EOF'
import json, sys
W, sha, py, codex = sys.argv[1:]
json.dump({"project_root": W + "/repo", "scope_root": ".", "handoff_path": "activa.md", "base_sha": sha,
           "max_parallel": 2}, open(W + "/manifest.json", "w"))
base = {"block_id": "A1", "base_sha": sha}
json.dump([
    base | {"id": "S", "agent": "shell", "executor": "shell", "config": {
        "argv": [py, "-c", "open('shell.txt','w').write('A1-SHELL-OK')"], "cwd": "s", "write_root": "s",
        "timeout": 60, "outputs": [{"path": "s/shell.txt", "kind": "resultado"}]}},
    base | {"id": "C", "agent": "claude", "executor": "claude", "depends_on": ["S"], "config": {
        "executable": "auto", "brief": "brief-claude.md", "model": "haiku", "tools": ["Read", "Write"],
        "cwd": "c", "write_root": "c", "timeout": 300, "outputs": [{"path": "c/claude.txt", "kind": "resultado"}]}},
    base | {"id": "X", "agent": "codex", "executor": "codex", "depends_on": ["S"], "config": {
        "executable": codex, "brief": "brief-codex.md", "model": "gpt-6.2-sol", "effort": "low",
        "cwd": "x", "write_root": "x", "timeout": 600, "outputs": [{"path": "x/codex.txt", "kind": "resultado"}]}},
], open(W + "/tasks.json", "w"))
EOF
M=("$PY" -B -X utf8 "$FORJA/bin/forja.py" mission --db "$W/db/mission.sqlite3")
"${M[@]}" init a1 --manifest "$W/manifest.json" && "${M[@]}" add a1 --file "$W/tasks.json"
"${M[@]}" drive a1 --allow-claude all --allow-codex all --max-hours 0.5 --poll-seconds 60 > "$EV/drive.txt" 2>&1
log "drive · código $?"
"${M[@]}" status a1 > "$EV/status.txt" 2>&1
"${M[@]}" report a1 --output a1-informe.md > /dev/null 2>&1
cp "$W/db/mission.sqlite3.private/a1-informe.md" "$EV/" 2>/dev/null
log "fin · señal workload.done"
date -Iseconds > "$EV/workload.done"
