# Inventario final de DW Forge

[HECHO] Corte de lectura del 12/12/2026, CET. Base C2 `afa9e8a`. Se cotejaron el [inventario CAP](../../archive/2026-12-12-estabilizacion-v050/research/CAP/INVENTARIO-RETIRADA-ACTUALIZADO.md), el [cierre V.3](../../archive/2026-12-11-unificacion-dwforge-1112/coordination/V-INVENTARIO-RETIRADA.md) y la [auditoría A](../../archive/2026-12-11-unificacion-dwforge-1112/coordination/A-AUDITORIA-COMPARATIVA.md). La retirada física requiere el paso 0 del [procedimiento](PROCEDIMIENTO-RETIRADA.md).

## Git y árboles de trabajo

[HECHO] `git --git-dir=D:/dev/central-agentes-lab/.git worktree list --porcelain`, `show-ref --head` y `log -1` confirmaron la raíz, los cuatro worktrees registrados y los HEAD de CAP. En el repositorio principal hay dos ramas y dos tags visibles, sin refs de seguimiento remoto. `show-ref` también devolvió una ref interna `refs/codex/turn-diffs/checkpoints/…`.

| Identificador | Ruta | HEAD y rama |
| --- | --- | --- |
| R | `D:/dev/central-agentes-lab` | `088d77b89808a763be3d874a330ff079ef1e2c00` · `main` |
| Delegación | `R/.runtime/delegations/5b2a007f-2795-4318-a10c-429a809d3c1f/worktree` | `088d77b` · `forge/task-5b2a007f-2795-4318-a10c-429a809d3c1f` |
| 13 | `D:/dev/worktrees/dw-forge-integration-13` | `55f1cf36b34bad7e1eb6e0cfd1c5ceef1dd62fb2` · separado |
| 11 | `D:/dev/worktrees/dw-forge-local-worker-11` | `d4261186becee75fa22e39f68fa03e3d4b580338` · separado |
| 12 | `D:/dev/worktrees/dw-forge-local-worker-12` | `2a5b13a157fcd51f09b90ac8ce8832d7be5b08b4` · separado |

[HECHO] Los tags apuntan a `4802bb268c9f` (`v1.0.0`) y `1c27ad3be66f` (`v1.1.0`) según `show-ref`. El listado por nombres de `D:/dev/worktrees/dw-forge-*` coincide con 11, 12 y 13.

[HECHO] El recorrido de directorios y `git --git-dir=… show-ref --head` identificaron 23 repositorios adicionales bajo `.runtime/`. Las filas indican la ruta del directorio Git y abreviaturas de los objetos observados. En Local Git, `<id>` toma el UUID de la ruta.

| Raíz | Ruta bajo `.runtime/` | HEAD | Ramas locales | Tags | Seguimiento |
| --- | --- | --- | --- | --- | --- |
| R | `local-git/08cecee5-a394-42cd-ba9d-ac2d214ba2fd/repo/.git` | 8f1210915968 | `lab/dw-forge-<id>` 8f1210915968 | — | — |
| R | `local-git/13dfaf26-fa0c-4d86-a8c5-ba619495fcbd/repo/.git` | no devuelto | `lab/dw-forge-<id>` d6b4f5b71a17 | — | — |
| R | `local-git/37b7ca3a-a084-4bf8-b331-3be0e81fb730/repo/.git` | 76a83583a2ff | `lab/dw-forge-<id>` 76a83583a2ff | — | — |
| R | `local-git/37c7fc1e-0d9d-4096-a35c-bae87fe0c5cc/repo/.git` | c98978b3ea7c | `lab/dw-forge-<id>` c98978b3ea7c | — | — |
| R | `local-git/4cf0c976-9d95-4f94-80d0-41a2dea381bf/repo/.git` | b25f9aa4af9f | `lab/dw-forge-<id>` b25f9aa4af9f | — | — |
| R | `local-git/4ecb6146-8383-46f9-b6fa-5c1c725d5cf1/repo/.git` | a9109cf3aa15 | `lab/dw-forge-<id>` a9109cf3aa15 | — | — |
| R | `local-git/53f2060f-2136-4f1b-be99-6b19f5481230/repo/.git` | 8954f7f8e48c | `lab/dw-forge-<id>` 8954f7f8e48c | — | — |
| R | `local-git/5c8c8383-f25c-4e09-840e-69e507ec67b9/repo/.git` | c1bdd9843201 | `lab/dw-forge-<id>` c1bdd9843201 | — | — |
| R | `local-git/629e8b59-367b-4014-b388-e54136003156/repo/.git` | 1f82b428fb75 | `lab/dw-forge-<id>` 1f82b428fb75 | — | — |
| R | `local-git/706d36ab-4348-4ad0-89fb-08ce4bdc793b/repo/.git` | 78c12af8954d | `lab/dw-forge-<id>` 78c12af8954d | — | — |
| R | `local-git/7f1b2ad9-c996-4705-80d3-52073d54ab34/repo/.git` | 0fe5a38e17f7 | `lab/dw-forge-<id>` 0fe5a38e17f7 | — | — |
| R | `local-git/a8b4b94c-00e4-4611-8dd6-8ba48cb81cc2/repo/.git` | d3feea186d4c | `lab/dw-forge-<id>` d3feea186d4c | — | — |
| R | `local-git/b6cf3dd1-6632-4bb6-816c-8689f604498d/repo/.git` | 2f03b6affe50 | `lab/dw-forge-<id>` 2f03b6affe50 | — | — |
| R | `local-git/b888f98e-d2d0-46c7-acd1-ae32321e2a01/repo/.git` | 89aaa9db9ce8 | `lab/dw-forge-<id>` 89aaa9db9ce8 | — | — |
| R | `local-git/ba5ce6cf-461c-4a2a-a55c-e2eb11d87cca/repo/.git` | 18995cc5e8ed | `lab/dw-forge-<id>` 18995cc5e8ed | — | — |
| R | `local-git/c2d8e4dc-4d3f-4571-a52f-059a8025170f/repo/.git` | 383dbed00833 | `lab/dw-forge-<id>` 383dbed00833 | — | — |
| R | `reparto-bike-callejero/.git` | c8811becb946 | `feat/reparto-bike-callejero` c8811becb946, `feat/reparto-bike-rediseno` 321cdc570b5c | stable-production-20261030, v1.0.0 | — |
| R | `reparto-bike-localizacion-simple/.git` | da830f0bd09f | `fix/localizacion-callejero` da830f0bd09f, `main` ac01eaf6e76d | stable-production-20261030, v1.0.0 | `origin/HEAD`, `origin/main` |
| R | `reparto-bike-produccion/.git` | ac01eaf6e76d | `main` 2d159e7f8c68, `release/reparto-bike-equipo` ac01eaf6e76d | stable-production-20261030, v1.0.0 | `origin/HEAD`, `origin/codex/nacex-ollama-optional`, `origin/codex/nacex-pdf-motor-2`, `origin/codex/production-snapshot-20261030`, `origin/develop`, `origin/feat/reparto-bike-callejero`, `origin/feat/reparto-bike-rediseno`, `origin/main` |
| R | `reparto-bike-qa-fork/.git` | ddbdda454135 | `main` ace9131b2458 | stable-production-20261030, v1.0.0 | `origin/HEAD`, `origin/main` |
| R | `reparto-bike-release-da830f0/.git` | da830f0bd09f | `fix/localizacion-callejero` da830f0bd09f | stable-production-20261030, v1.0.0 | `origin/fix/localizacion-callejero` |
| 13 | `local-worker/projects/6a8a19e435c2b52786199281/task-toolkit/repository.git` | 5a1369613e35 | `forge-work` 5a1369613e35 | — | — |
| 13 | `local-worker/projects/74615cbaabb244576db169d4/task-toolkit/repository.git` | 3ebdb21d8ab6 | `forge-work` 3ebdb21d8ab6 | — | — |

[HECHO] Las refs privadas completas son `5a1369613e354d9a6f51cb2ea5faba7954fdec34` para la cola de uso de v1.3 y `3ebdb21d8ab618c966f82cf69800d61352718cf5` para la de ensayo. Fuente: `show-ref --head` y auditoría A §3.

[HECHO] El listado de worktrees de cada uno de los 23 repositorios anidados devolvió una sola entrada propia. Los dos task-toolkit figuran como bare. En Local Git «13dfaf26…», show-ref devolvió una rama y omitió HEAD.

[NO VERIFICADO] Cambios locales, staging, ignorados, commits fuera de refs y remotos o copias ajenos a las raíces observadas. C2 consultó refs y listados sin inspeccionar el índice ni contenidos privados. Las cinco copias Reparto bajo R requieren confirmación de titular y archivo propio antes de borrar su contenedor.

## SQLite

[HECHO] Se localizaron 69 archivos con extensión de base bajo `.runtime/`. Tamaño en bytes y mtime UTC de la base, obtenidos con `Path.stat`. Para 44 archivos se consultaron nombres de tablas y recuentos en URI `mode=ro&immutable=1` con `PRAGMA query_only=ON` tras comprobar que carecían de WAL o journal no vacío. Los metadatos de las bases y sidecars se mantuvieron durante el recorrido. Los otros 25 tenían WAL no vacío y SHM de 32 768 B. Sus recuentos quedan [NO VERIFICADO] para evitar cambios en la memoria compartida y lecturas que omitan transacciones del WAL.

[HECHO] Fuente de la tabla: `os.walk`, `Path.stat`, `sqlite_schema`, `PRAGMA table_info` y agregado `COUNT(*)` por estado. T = `queue_jobs`, I = `queue_attempts`, G = `project_integrations`, MCP = `mcp_authorizations`, W = `wd_sessions`. Cero identifica una tabla consultada sin filas. Los estados de sesión Codex/OpenCode quedan sujetos a la disponibilidad del WAL y a su esquema. `R/.runtime/worker13-real.sqlite3`, el destino por defecto del launcher oficial, sigue ausente del recorrido.

| Raíz | Ruta bajo `.runtime/` | Bytes | mtime UTC | Estados, o límite de lectura |
| --- | --- | ---: | --- | --- |
| R | `tasks.sqlite3` | 155648 | 2026-11-08 18:42:01 | MCP issued 2 · I completed 1, review 1 · T completed 1, review 1 |
| R | `autonomy-02-f13bc746-4b78-4ac2-a15e-a39814fd5406/queue.sqlite3` | 180224 | 2026-11-08 12:24:46 | I completed 2 · T completed 2 |
| R | `codex-0.4A/queue.sqlite3` | 167936 | 2026-11-06 23:29:38 | I review 1 · T blocked 2, review 1 |
| R | `codex-0.4A-closure-ac941460-e0a5-4c60-9c60-b6a1f4b49df3/first-attempt.sqlite3` | 167936 | 2026-11-07 05:19:07 | I review 1 · T blocked 2, review 1 |
| R | `codex-0.4A-closure-ac941460-e0a5-4c60-9c60-b6a1f4b49df3/queue.sqlite3` | 167936 | 2026-11-07 05:20:43 | I review 1 · T blocked 1, review 1 |
| R | `codex-plans/0248d86b-5413-409e-a4a8-cf96feaa8ef5/logs/logs_2.sqlite` | 49152 | 2026-11-06 23:29:37 | [NO VERIFICADO] WAL 115392 B |
| R | `codex-plans/0248d86b-5413-409e-a4a8-cf96feaa8ef5/state/goals_1.sqlite` | 4096 | 2026-11-06 23:29:37 | [NO VERIFICADO] WAL 74192 B |
| R | `codex-plans/0248d86b-5413-409e-a4a8-cf96feaa8ef5/state/memories_1.sqlite` | 4096 | 2026-11-06 23:29:37 | [NO VERIFICADO] WAL 86552 B |
| R | `codex-plans/0248d86b-5413-409e-a4a8-cf96feaa8ef5/state/queue_1.sqlite` | 4096 | 2026-11-06 23:29:37 | [NO VERIFICADO] WAL 82432 B |
| R | `codex-plans/0248d86b-5413-409e-a4a8-cf96feaa8ef5/state/state_5.sqlite` | 4096 | 2026-11-06 23:29:36 | [NO VERIFICADO] WAL 2142432 B |
| R | `codex-plans/4f5095bc-d501-434c-aa17-d5492eee7ffb/logs/logs_2.sqlite` | 49152 | 2026-11-07 05:20:42 | [NO VERIFICADO] WAL 115392 B |
| R | `codex-plans/4f5095bc-d501-434c-aa17-d5492eee7ffb/state/goals_1.sqlite` | 4096 | 2026-11-07 05:20:42 | [NO VERIFICADO] WAL 74192 B |
| R | `codex-plans/4f5095bc-d501-434c-aa17-d5492eee7ffb/state/memories_1.sqlite` | 4096 | 2026-11-07 05:20:42 | [NO VERIFICADO] WAL 86552 B |
| R | `codex-plans/4f5095bc-d501-434c-aa17-d5492eee7ffb/state/queue_1.sqlite` | 4096 | 2026-11-07 05:20:42 | [NO VERIFICADO] WAL 82432 B |
| R | `codex-plans/4f5095bc-d501-434c-aa17-d5492eee7ffb/state/state_5.sqlite` | 4096 | 2026-11-07 05:20:42 | [NO VERIFICADO] WAL 2142432 B |
| R | `collaboration-0.3-37835c74-4061-472e-8e85-5cfb6eda6a9f/queue.sqlite3` | 159744 | 2026-11-05 22:29:05 | I completed 3 · T completed 3 |
| R | `delegations/5b2a007f-2795-4318-a10c-429a809d3c1f/calls.sqlite3` | 208896 | 2026-11-15 17:15:48 | G 0 · I 0 · T 0 |
| R | `director-01/queue.sqlite3` | 139264 | 2026-11-08 20:59:38 | I completed 1 · T completed 1, pending 1 |
| R | `director-02/queue.sqlite3` | 139264 | 2026-11-08 20:59:38 | I completed 1 · T completed 1, pending 1 |
| R | `director-03/queue.sqlite3` | 159744 | 2026-11-08 20:55:57 | I completed 2 · T completed 2 |
| R | `director-04/queue.sqlite3` | 159744 | 2026-11-08 21:07:17 | I completed 2 · T completed 2 |
| R | `director-05/queue.sqlite3` | 155648 | 2026-11-08 21:45:39 | I completed 2 · T completed 2 |
| R | `director-06/queue.sqlite3` | 151552 | 2026-11-08 22:22:58 | I completed 2 · T completed 2 |
| R | `director-07/queue.sqlite3` | 151552 | 2026-11-09 00:02:38 | I completed 2 · T completed 2 |
| R | `director-08/queue.sqlite3` | 159744 | 2026-11-09 00:32:05 | I completed 2 · T completed 2 |
| R | `director-09/queue.sqlite3` | 147456 | 2026-11-09 00:32:47 | I completed 1, review 1 · T completed 1, review 1 |
| R | `director-test-hirv6nex/twin/queue.sqlite3` | 131072 | 2026-11-09 00:28:06 | I completed 1 · T completed 1, review 1 |
| R | `local-coder-demo-31588618-5d92-4733-bf9f-86a56e8bb3dd/queue.sqlite3` | 155648 | 2026-11-08 12:07:11 | I completed 1, failed 1 · T completed 1, failed 1 |
| R | `local-git-demo-ca8fe16f-ab4e-41b8-9fa2-f8d53bc737d2/queue.sqlite3` | 176128 | 2026-11-08 12:47:36 | I completed 2 · T completed 2 |
| R | `local-worker/sessions/5b2a007f-2795-4318-a10c-429a809d3c1f/data/opencode/opencode.db` | 4096 | 2026-11-15 17:14:24 | [NO VERIFICADO] WAL 1108312 B |
| R | `mobile-04-5ba35eaf-40f6-4db8-ad8e-fb8e2b6294c8/queue.sqlite3` | 184320 | 2026-11-08 13:46:18 | I completed 2 · T blocked 1, completed 2, failed 1, pending 1, review 1, running 1 |
| R | `mobile-04-7eea1ca2-dd81-44d7-8025-6b7e2c300701/queue.sqlite3` | 184320 | 2026-11-08 13:35:58 | I completed 2 · T blocked 1, completed 2, failed 1, pending 1, review 1, running 1 |
| R | `mobile-04-b5cb3952-42db-4d50-97b6-602dc219a8e7/queue.sqlite3` | 184320 | 2026-11-08 13:41:41 | I completed 2 · T blocked 1, completed 2, failed 1, pending 1, review 1, running 1 |
| R | `mobile-test-a3qj13g5/queue.sqlite3` | 131072 | 2026-11-08 13:33:24 | I 0 · T blocked 1, completed 1, failed 1, pending 1, review 1, running 1 |
| R | `nacex-coverage-lab-537863df-2f3e-4613-985e-3f89899cf40e/queue.sqlite3` | 155648 | 2026-11-09 02:17:11 | I completed 1 · T completed 1 |
| R | `opencode/acceptance.sqlite3` | 159744 | 2026-11-06 21:42:48 | MCP consumed 1 · I completed 1 · T completed 1 |
| R | `opencode/acceptance/data/opencode/opencode.db` | 356352 | 2026-11-06 21:44:19 | [NO VERIFICADO] WAL 605672 B |
| R | `opencode/default/data/opencode/opencode.db` | 299008 | 2026-11-06 22:52:23 | [NO VERIFICADO] WAL 3444352 B |
| R | `qwen-director-dr-game-01/queue.sqlite3` | 151552 | 2026-11-09 01:29:40 | I completed 1, review 1 · T completed 1, review 1 |
| R | `qwen-director-dr-game-02/queue.sqlite3` | 143360 | 2026-11-09 01:31:57 | I completed 2 · T completed 2 |
| R | `validation-0.2-498f91e8-00fc-49fe-ae5c-bd5d530e399d/queue.sqlite3` | 69632 | 2026-11-05 21:58:18 | I completed 1, failed 1, interrupted 2 · T blocked 1, completed 1, failed 1, pending 1, review 1 |
| R | `workday-validation-05-081575b9-1df6-4ab2-b9f6-b2baa1cb99f0/queue.sqlite3` | 241664 | 2026-11-08 16:15:57 | I completed 3 · T completed 3 · W completed 1 |
| R | `workday-validation-05-33f9b7ac-6677-4439-8e59-336115716c4e/queue.sqlite3` | 200704 | 2026-11-08 15:23:55 | I failed 1 · T blocked 2, failed 1 · W partial 1 |
| 13 | `integration13.TEST.sqlite3` | 221184 | 2026-11-14 23:21:02 | G integrated 2 · I completed 2 · T completed 2 |
| 13 | `worker13-real.sqlite3` | 212992 | 2026-11-14 23:51:53 | G integrated 1 · I completed 1, review 1 · T completed 1, review 1 |
| 13 | `integration13-test-gl17huoq/queue.TEST.sqlite3` | 176128 | 2026-11-14 22:56:44 | G 0 · I completed 1 · T completed 1 |
| 13 | `local-worker/sessions/2428138e-771a-4089-8cf7-e3a42d1eb903/data/opencode/opencode.db` | 311296 | 2026-11-14 23:51:53 | job 0 |
| 11 | `startup-only.sqlite3` | 151552 | 2026-11-14 18:57:41 | I 0 · T 0 |
| 11 | `worker11-real.sqlite3` | 167936 | 2026-11-14 21:22:18 | I completed 3 · T completed 3 |
| 11 | `worker11-simulated.sqlite3` | 163840 | 2026-11-14 19:02:38 | I review 4 · T blocked 1, review 4 |
| 11 | `worker11.sqlite3` | 151552 | 2026-11-14 18:52:07 | I 0 · T 0 |
| 11 | `local-worker/sessions/05ef7bbe-9a51-42c5-bd67-90ddbe0af740/data/opencode/opencode.db` | 4096 | 2026-11-14 19:04:19 | [NO VERIFICADO] WAL 1174232 B |
| 11 | `local-worker/sessions/126ba0d4-a436-49c1-8332-eabac6d9389d/data/opencode/opencode.db` | 4096 | 2026-11-14 19:01:46 | [NO VERIFICADO] WAL 634512 B |
| 11 | `local-worker/sessions/297548ef-02ea-487c-a111-9181d71d418f/data/opencode/opencode.db` | 4096 | 2026-11-14 18:57:43 | [NO VERIFICADO] WAL 358472 B |
| 11 | `local-worker/sessions/3e605e93-e19e-4443-b433-e6b1343f6f34/data/opencode/opencode.db` | 4096 | 2026-11-14 20:58:15 | [NO VERIFICADO] WAL 1174232 B |
| 11 | `local-worker/sessions/5b6c3b22-d0f5-4a8d-bdea-f832250ade4f/data/opencode/opencode.db` | 4096 | 2026-11-14 20:25:16 | [NO VERIFICADO] WAL 1347272 B |
| 11 | `local-worker/sessions/66371600-fbad-4514-a875-a5fff1953734/data/opencode/opencode.db` | 4096 | 2026-11-14 19:00:08 | [NO VERIFICADO] WAL 358472 B |
| 11 | `local-worker/sessions/9a1ec4bf-1ca5-4667-b877-3768090b9f60/data/opencode/opencode.db` | 4096 | 2026-11-14 19:01:09 | [NO VERIFICADO] WAL 634512 B |
| 11 | `local-worker/sessions/da83e6ea-024d-4ab8-8f60-12c1df23734b/data/opencode/opencode.db` | 4096 | 2026-11-14 19:07:59 | [NO VERIFICADO] WAL 1174232 B |
| 11 | `local-worker/sessions/dee5b2b8-8384-4d53-9625-eadc0c0afca6/data/opencode/opencode.db` | 4096 | 2026-11-14 19:02:15 | [NO VERIFICADO] WAL 1161872 B |
| 11 | `local-worker/sessions/f53f0814-deb4-4e52-bc40-8e15c0f0bd69/data/opencode/opencode.db` | 4096 | 2026-11-14 19:03:00 | [NO VERIFICADO] WAL 1161872 B |
| 11 | `local-worker/simulations/342d2b8007804e068819ddd40dbe0053.sqlite3` | 151552 | 2026-11-14 19:03:08 | I review 1 · T review 1 |
| 11 | `local-worker/simulations/98e567b0afb14f6f88fceb1834d63519.sqlite3` | 151552 | 2026-11-14 19:04:29 | I completed 1 · T completed 1 |
| 12 | `probe12.sqlite3` | 151552 | 2026-11-14 21:27:28 | I 0 · T 0 |
| 12 | `tasks.sqlite3` | 147456 | 2026-11-14 23:24:27 | MCP 0 · I 0 · T 0 |
| 12 | `worker12-real.sqlite3` | 159744 | 2026-11-14 22:46:02 | I completed 1 · T completed 1 |
| 12 | `local-worker/sessions/bcecb506-67d1-49ee-9618-840e299f5b93/data/opencode/opencode.db` | 4096 | 2026-11-14 21:28:55 | [NO VERIFICADO] WAL 2323712 B |
| 12 | `local-worker/sessions/f3d049fd-112e-4110-9409-110cd207885c/data/opencode/opencode.db` | 4096 | 2026-11-14 22:24:53 | [NO VERIFICADO] WAL 2121832 B |
| 12 | `local-worker/simulations/cb2f3f53e44e4afd998635ac51648e46.sqlite3` | 151552 | 2026-11-14 21:48:14 | I completed 1 · T completed 1 |

## Entradas del host y proyectos

| Superficie | Recorrido y resultado |
| --- | --- |
| Lanzadores y scripts | [HECHO] `Abrir DW Forge.cmd` y `launch_local_worker.py` están en R, 11, 12 y 13. En R el primero llama al segundo, que configura loopback con puerto 8794 por defecto y `worker13-real.sqlite3`. En R también figuran `central.py`, `central_mcp.py`, `opencode_central.py`, `workday.py`, `bridge.py`, `mobile_panel.py`, los MCP `local_worker_mcp.py` y `project_worker_mcp.py`, los runners `.mjs` y `validate_*.py`. Fuente: listado de raíces y lectura acotada del launcher. |
| Claude y Codex | [HECHO] La lectura estructurada de `~/.claude.json` y el `config.toml` de Codex encontró una clave histórica de proyecto en cada archivo. Ninguno de los tres bloques MCP examinados apunta directamente al legado en los destinos consultados. `~/.claude/settings.json` mostró cero definiciones y no aparecieron configuraciones MCP equivalentes en las cuatro raíces examinadas. No se conectó a servidores. [NO VERIFICADO] Configuraciones de otras cuentas, políticas administradas o destinos indirectos. |
| OpenCode | [HECHO] Los cuatro `opencode.json` de proyecto y los perfiles generados bajo `.runtime/opencode/`, `.runtime/local-worker/sessions/` y las copias de auditoría se localizaron por nombre. R incluye referencia a `central_mcp.py`. Las rutas de usuario examinadas en `~/.config/opencode`, AppData Roaming y Local carecían del `opencode.json` buscado. [NO VERIFICADO] Perfiles locales externos en ubicaciones distintas, overrides de otras cuentas y actividad efectiva. |
| Accesos y PATH | [HECHO] Cero coincidencias literales de legado entre 282 archivos `.lnk` y `.url` de escritorios, Inicio y anclados accesibles. Se contrastaron nombre, bytes ASCII y UTF-16. Cero entradas directas en PATH de proceso, usuario y máquina. [NO VERIFICADO] Wrappers, destinos indirectos, accesos de perfiles no visibles y persistencia fuera de esas rutas. |
| Procesos | [HECHO] `Get-Process` vio tres procesos y cero coincidencias por nombre o ruta accesible. CIM no pudo consultar `Win32_Process`. [NO VERIFICADO] Argumentos, árbol real y procesos de otras cuentas. Un estado SQLite `running` histórico tampoco acredita un proceso vivo. |
| Servicios y tareas | [HECHO] Se examinaron 834 claves del registro de servicios sin coincidencia directa en nombre o `ImagePath`. `Get-Service` no pudo abrir el SCM. CIM y `Get-ScheduledTask` devolvieron falta de acceso. `schtasks /query /fo csv /v` devolvió 1, «La dirección de red no es válida». CAP cita A1-RUN2 con 322 servicios y 206 tareas sin coincidencia directa en su corte. [NO VERIFICADO] Estado exhaustivo actual o disparadores intermediados. |
| Otros proyectos | [HECHO] `rg -li --hidden --no-ignore` buscó `central-agentes-lab` y `DW Forge` en 33 subdirectorios de `D:/dev`, con exclusión de `.git`, `node_modules`, las raíces propias de DW, runtimes, sesiones, logs, expedientes privados y archivos de credenciales. Devolvió 290 rutas en el corte, antes de añadir los entregables. FORJA y sus worktrees, investigaciones y expedientes de misión concentran las menciones. Fuera de ellos, dos documentos de `optimizador-rutas-reparto` y sus copias en tres worktrees describen el ensayo de OCR sintético. Se observaron seis citas al precedente en docstrings de módulos de misión FORJA. [NO VERIFICADO] Referencias binarias, indirectas, privadas y consumidores vivos. El primer barrido tuvo dos accesos denegados en `node_modules`. El barrido corregido excluyó las carpetas por nombre y devolvió 0. |

## Expedientes que requiere el respaldo

- [HECHO] La delegación `5b2a007f-2795-4318-a10c-429a809d3c1f` figura como `failed` en el campo `status` de `state.json`. Su `calls.sqlite3` tiene cero tareas, intentos e integraciones y conserva worktree, parche, lista de archivos y comprobaciones. Fuente: listado de nombres, estado agregado de la base y Git. [NO VERIFICADO] Efectos del intento e incorporación del parche.
- [HECHO] La cola de uso 13 conserva `review` e integración registrada. La de ensayo 13 registra dos integraciones y el informe histórico distingue A real reutilizada y B simulada. [NO VERIFICADO] Correspondencia semántica recibo–ref y autorización de cada recibo. Custodiar cada SQLite con su repo privado, snapshots, recibos y verificadores. Fuentes: agregados, `show-ref`, CAP y auditoría A.
- [HECHO] R, 11, 12 y 13 tienen respectivamente 29, 20, 23 y 25 Markdown en raíz y copias de `evidence/`. En R figuran los informes de Workday, Director/Qwen, OpenCode, Local Coder/Git, panel y workers. El listado de `R/.runtime/backup-config-20261115-180155-857118/` (mtime 15/11/2026 17:01:55 UTC) devolvió `bridge.py` y `local_worker.py`. Una búsqueda por nombre de archivos comprimidos/bundles de Forge bajo `D:/dev` no devolvió resultados. [NO VERIFICADO] Contenido, integridad o titular de copias de configuración y existencia de respaldos externos o con otro nombre.
- [INFERENCIA] Revisión, bloqueo y ejecución histórica se conservan como estados de archivo. Dirección coteja integraciones privadas y cambios locales antes de autorizar la pérdida de un árbol. Los usos de Dr. Game y OCR siguen siendo antecedentes del laboratorio según CAP y auditoría A.
- [HECHO] Frente al corte CAP permanecen los HEAD, refs privadas, cuatro lanzadores y los recuentos publicados de las seis bases principales. Este recorrido añade 63 bases al contraste de metadatos, 21 repositorios anidados adicionales a los dos `task-toolkit`, las refs del principal y una lectura actual de PATH, accesos, configuraciones y proyectos. [NO VERIFICADO] Que esos recursos se hayan creado después de CAP o que la independencia A1 esté cerrada.
