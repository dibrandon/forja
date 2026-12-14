# I07-REV · Revisión del coordinador de la auditoría de portabilidad (Codex)

Revisor: Claude Code (coordinador), 14/12/2026. Objeto: [`research/I07/I07.md`](../research/I07/I07.md),
tarea `I07-AUDIT` (Codex, `gpt-6.2-sol`, esfuerzo `high`, según la configuración de la tarea; el
modelo efectivo no se verificó por otra vía).

## Veredicto

**Apta como informe de portabilidad de la orden I07**, con las observaciones siguientes. Cubre las
12 dimensiones obligatorias, clasifica 18 dependencias de v0.6.0 (B01–B18), 3 del supervisor
(S01–S03) y 16 de los kits de v0.7.0 (K01–K16), cita `ruta:línea`, separa hecho y estimación y
diseña el supervisor POSIX con su matriz de cualificación. Respetó las restricciones: leyó v0.7.0
solo desde los objetos de Git y no ejecutó pruebas ni tocó la misión congelada.

## Comprobaciones por muestreo (todas coinciden)

| Afirmación | Comprobación | Resultado |
| --- | --- | --- |
| `qualify` rehúsa fuera de Windows (`process.py:130–147`) | Lectura de `forja/mission/process.py` | Coincide: `os.name != "nt"` → «Plataforma sin supervisor cualificado»; `execute` → `blocked` |
| `bin/forja` registrado como `100644` (B01) | `git ls-files -s bin/forja` | Coincide: `100644`; en Linux hay que invocarlo con `bash bin/forja` o cambiar el modo |
| `GetDriveTypeW` solo en Windows (B09) | `grep` en `forja/mission/db.py` | Coincide (línea 194) |
| La statusline usa comillas dobles (B17) | `forja/quota/claude_statusline.py:161–164` | Coincide |
| v0.7.0 no cambia `forja/`, `bin/`, `tests/`, `templates/` | `git diff --stat 1759bdb feat/inteligencia-hibrida -- forja bin tests templates` | Coincide: diff vacío; 163 archivos solo bajo `openspec/changes/inteligencia-hibrida/` |

## Observaciones

1. **Estimación conservadora.** 117–215 h para v0.6.0 y 100–186 h para los kits suponen
   reimplementar en FORJA lo que hoy hace Windows. I09 e I12 muestran que en Linux parte de ese
   trabajo **se delega al sistema operativo** (unidades `systemd-run` con `cgroup.kill`, PSI,
   `memory.max`) y que la contención de I03 (K11, 18–34 h) se sustituye en gran parte por los
   **sandboxes nativos de Claude Code y Codex en Linux** (bubblewrap; I08). Reestimación del
   coordinador [E]: 80–150 h para v0.6.0 portable con supervisor por scope, y 50–100 h para los
   kits necesarios, con K11 sustituido por I08.
2. **Lo que funciona el primer día [E, de la auditoría]:** cola SQLite, `change`, `quota` con
   fixtures, adopción y la batería de pruebas (con omisiones de los casos nativos de Windows), con
   `bash bin/forja` o `python3 -X utf8 -m forja`. **No funciona:** la ejecución automática de la
   cola (`shell`, `codex`, `claude`) hasta tener el supervisor POSIX. La coordinación manual
   (`start`/`complete`) sí funciona.
3. **Enlaces externos.** Dos referencias usan el dominio `learn.chatgpt.com` (autenticación y App
   Server de Codex). No se verificaron en esta revisión; la documentación oficial de Codex está en
   `developers.openai.com`. Tratarlas como pendientes de comprobación.
4. **Coherencia con el resto del expediente.** El diseño de §4 (scope transitorio + guardián con
   `pidfd` + `cgroup.kill` + `cgroup.events populated 0`) coincide con la propuesta de I09. La
   advertencia de que una carga con el mismo UID puede pedir al gestor de usuario que la saque del
   scope es correcta y alimenta I08: para cargas no confiables (agente local) el supervisor no
   basta y hace falta una frontera de identidad o espacio de nombres.

## Aceptación

I07 queda aceptado como informe; las cifras de esfuerzo se presentan a Dirección como rango de la
auditoría junto con la reestimación del coordinador, ambas como estimaciones.
