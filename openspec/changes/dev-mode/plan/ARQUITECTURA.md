# Arquitectura propuesta de DEV-MODE

Misión `dev-mode` · 14/12/2026. Síntesis de I01–I13. **Propuesta pendiente de aprobación de
Dirección.**

## 1. Vista general

```
┌──────────────────────── ASUS ROG Strix G513QR · Ryzen 7 5800H · 32 GiB · RTX 3070 Laptop 8 GiB ───┐
│ Disco 1 (1 TB)                 │ Disco 0 (2 TB NV2)                                                │
│  ESP 100 MiB · C: Windows 11   │  D: NTFS ~1.000 GiB (datos Windows, custodia EFS)                 │
│  (sin cambios)                 │  ESP Linux 1 GiB · /boot 2 GiB · LUKS2 → LVM (ext4):              │
│                                │    / 100 · /home 80 · /srv/proyectos 200 · /srv/modelos 250 ·     │
│                                │    /srv/forja 80 · libre ~150 GiB                                 │
└────────────────────────────────┴───────────────────────────────────────────────────────────────────┘
        arranque: GRUB (disco 0) con Windows en el menú · menú del firmware como respaldo

Ubuntu 26.04 LTS · kernel 7.0 · nvidia-driver-595-open · GNOME en la iGPU (PRIME) · zram
│
├─ systemd (cgroups v2)
│   ├─ ollama.service (usuario ollama, 127.0.0.1:11434, GPU)        ← inferencia
│   ├─ forja-pasarela.service (socket UNIX, filtra la API de inferencia)
│   ├─ forja.slice
│   │   ├─ forja-local.slice   ← turno del modelo local (exclusivo; llama-server u Ollama)
│   │   └─ forja-agentes.slice ← intentos de FORJA (una unidad transitoria por intento)
│   └─ forja-agente@<tarea>.service (usuario forja-agente, sin red ni credenciales, endurecida)
│
├─ Usuario de Dirección: Claude Code y Codex (sandbox bubblewrap activo), tmux, VS Code, gh
│   └─ /srv/proyectos (worktrees) · /srv/forja (SQLite de misiones, laboratorios)
│
└─ Perfiles: normal (graphical) · intensivo (graphical + performance) · desatendido (multi-user)
```

## 2. Decisiones de arquitectura

| Capa | Elección | Informe |
| --- | --- | --- |
| Distribución | Ubuntu 26.04 LTS (escritorio) | I02 |
| Disposición de discos | Linux junto a D: en el NVMe de 2 TB, con ESP propia; Windows intacto | I03 |
| Sistema de archivos y cifrado | ext4 en LVM sobre LUKS2; Timeshift + restic | I03 |
| Memoria virtual | zram (≈50 % de la RAM, zstd) + swapfile de 8 GiB; systemd-oomd sobre las slices de FORJA | I13 |
| Gráfica | Híbrida: escritorio en la iGPU AMD; NVIDIA dedicada a cómputo | I01, I13 |
| Desarrollo | Git, gh, Python del sistema + uv, Node 24 con mise, Podman, VS Code, tmux | I04 |
| IA local | Ollama (servicio) + llama.cpp (CUDA) con reparto MoE | I05 |
| Agentes | Claude Code y Codex con su sandbox nativo; OpenCode/Qwen Code solo contenidos | I06 |
| Contención del ejecutor local | Usuario propio + unidad systemd endurecida + pasarela por socket UNIX; VM como plan B | I08 |
| Operación | systemd como supervisor (portar FORJA), slices, `freeze`/`thaw`, PSI, journald, temporizadores | I09 |
| Acceso remoto | SSH + tmux sobre WireGuard o Tailscale (decisión pendiente) | I09 |

## 3. Separación de datos

| Ruta | Contenido | Cifrado | Respaldo |
| --- | --- | :---: | --- |
| `/` | Sistema | Sí | Timeshift |
| `/home/<dirección>` | Configuración, credenciales de agentes, SSH | Sí | restic |
| `/srv/proyectos` | Repositorios y worktrees | Sí | GitHub + bundles + restic |
| `/srv/forja` | Bases SQLite de misiones, laboratorios, evidencias privadas | Sí | restic (con `sqlite3 .backup` previo) |
| `/srv/modelos` | GGUF y almacén de Ollama | Sí (mismo LUKS) | No: lista de digests en Git |
| `/srv/agente/<tarea>` | Copias de trabajo del ejecutor local | Sí | No (efímeras) |
| `D:` (NTFS) | Windows y custodia EFS | No (como hoy) | Imagen + copia `/EFSRAW` |

## 4. Estado de FORJA en esta arquitectura

- **Día 1:** cola, cambios, cuotas y adopción en modo manual; la ejecución automática está bloqueada
  por diseño hasta tener el supervisor POSIX (I07).
- **Tras la misión de portabilidad (D-I):** supervisor sobre systemd, admisión por PSI, pausa por
  congelación y contención del ejecutor local acreditada (C1–C12 de I08).
