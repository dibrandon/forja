# Plan de instalación de DEV-MODE

Misión `dev-mode` · 14/12/2026. Desarrolla las fases F0–F10 de [I11](../research/I11.md).
**No ejecutar sin la autorización de Dirección (D-0).** Los nombres de dispositivo (`nvme0n1`,
`nvme1n1`) **no se presuponen**: se identifican con `lsblk -o NAME,SIZE,MODEL,FSTYPE,LABEL` por
modelo y tamaño (SK hynix 1 TB = Windows; Kingston 2 TB = datos y Linux).

## F0 · Respaldo (Windows; agente con autorización + Dirección)

```powershell
# 1. Bundles de todos los repositorios, con ramas locales no publicadas
$dest = 'X:\devmode-respaldo\bundles'   # X: = disco externo de 16 TB
New-Item -ItemType Directory -Force $dest | Out-Null
foreach ($r in 'D:\dev\forja','D:\dev\nuevo-reparto-v2\reparto-bike-2','D:\dev\callejero-cat') {
  git -C $r bundle create "$dest\$(Split-Path $r -Leaf).bundle" --all
  git bundle verify "$dest\$(Split-Path $r -Leaf).bundle"
}
# 2. Bases SQLite de misiones (copia consistente con la API de backup)
python -X utf8 -c "import sqlite3,sys; s=sqlite3.connect(sys.argv[1]); d=sqlite3.connect(sys.argv[2]); s.backup(d); print(d.execute('pragma integrity_check').fetchone())" D:\dev\forja-misiones\dev-mode\mission.sqlite3 X:\devmode-respaldo\sqlite\dev-mode.sqlite3
#    (repetir para cada misión de D:\dev\forja-misiones)
# 3. EFS: certificado con clave privada (frase fuerte; NO borrar la clave tras exportar)
cipher /x X:\devmode-respaldo\efs\efs-kuro      # genera .pfx; copiar también a un USB aparte
robocopy D:\DW-Forge-Custodia X:\devmode-respaldo\custodia /E /EFSRAW /DCOPY:T /COPY:DAT /R:1 /W:1
# 4. Copia de la ESP de Windows (como administrador)
mountvol S: /S ; robocopy S:\ X:\devmode-respaldo\esp-windows /E ; mountvol S: /D
# 5. Inventario de modelos
ollama list > X:\devmode-respaldo\ollama-list.txt
```

6. **Imagen Clonezilla** de los dos NVMe (`device-image`, modo experto, `-z9p` zstd) al disco
   externo, arrancando desde el USB de Clonezilla.
7. **Puerta G0:** restaurar un archivo de la imagen; `git clone forja.bundle prueba` con todas las
   ramas; abrir en Windows un archivo de la copia de la custodia; `integrity_check = ok`.

## F1 · Windows

1. Panel de control → Opciones de energía → desactivar «Inicio rápido».
2. `chkdsk D:` (sin `/f`; solo informe).
3. Administración de discos → D: → Reducir volumen → dejar ~1.000 GiB. Si Windows limita la
   reducción por archivos inamovibles, **parar y consultar** (no usar herramientas de terceros sin
   autorización).
4. **Puerta G1.**

## F2 · Instalación de Ubuntu 26.04 LTS

1. Arrancar el USB (menú del firmware de ASUS). Idioma español, teclado español.
2. «Instalación interactiva» → «Particionado manual» en el **disco de 2 TB**, en el espacio libre:
   - 1 GiB FAT32 → ESP (marcar como partición de arranque / dispositivo del gestor de arranque).
   - 2 GiB ext4 → `/boot`.
   - Resto → volumen cifrado LUKS2 (frase de Dirección) con LVM: `sistema` 100 GiB `/`,
     `home` 80 GiB `/home`, `proyectos` 200 GiB `/srv/proyectos`, `modelos` 250 GiB `/srv/modelos`,
     `forja` 80 GiB `/srv/forja`, sin asignar el resto.
   - Si el instalador no permite LVM en LUKS desde la interfaz, prepararlo desde una terminal del
     live (`cryptsetup luksFormat --type luks2`, `pvcreate`, `vgcreate devmode`, `lvcreate`) y
     seleccionar los volúmenes en el instalador.
3. **No tocar** las particiones del disco de 1 TB ni la de D:.
4. «Instalar software de terceros para gráficos y Wi-Fi»: sí.
5. **Puerta G2.**

## F3 · Base

```bash
sudo apt update && sudo apt full-upgrade
sudo ubuntu-drivers list                     # debe ofrecer nvidia-driver-595-open
sudo apt install nvidia-driver-595-open && sudo apt-mark hold nvidia-driver-595-open
sudo reboot
nvidia-smi                                   # GPU, driver, 0 MiB usados con el escritorio en la iGPU
sudo apt install systemd-zram-generator timeshift restic tmux bubblewrap socat \
  btop nvtop sysstat lm-sensors smartmontools nvme-cli linux-tools-generic stress-ng hyperfine
# Configuración de zram, logind y actualizaciones: ver borradores/10-base.sh
```

**Puerta G3.** Timeshift: instantánea «base».

## F4 · Entorno

`borradores/20-entorno.sh` (Git, gh, Python, uv, mise + Node 24.11.1, build-essential, cmake, ccache,
sqlite3, Podman, VS Code). Después: `gh auth login` (HTTPS) y configuración de identidad **por
repositorio** según `docs/GIT-WORKFLOW.md`. **Puerta G4:** `borradores/verificar.sh`.

## F5 · Repositorios

```bash
cd /srv/proyectos
git clone /media/<externo>/devmode-respaldo/bundles/forja.bundle forja
git -C forja remote set-url origin https://github.com/dibrandon/forja.git && git -C forja fetch origin
# Igual con reparto-bike-2 y callejero-cat. Ramas locales: git branch -a; crear las locales que falten.
git -C forja config core.autocrlf input
cd reparto-bike-2 && npm ci && npx playwright install --with-deps chromium
```

**Puerta G5** (pruebas en [PLAN-VALIDACION](PLAN-VALIDACION.md) §2).

## F6 · Agentes

Instalar Claude Code (instalador nativo) y Codex (`npm i -g @openai/codex`). Iniciar sesión con las
suscripciones (`claude`, `codex login`). Aplicar el perfil AppArmor para `bwrap` de la guía de
sandbox de Claude Code y activar el sandbox en ambos. **Puerta G6.**

## F7 · FORJA

```bash
cd /srv/proyectos/forja
python3 -X utf8 -m unittest discover -s tests -t .
bash bin/forja setup && bash bin/forja setup --check && bash bin/forja change validate --all
FORJA_HOME=/srv/forja bash bin/forja quota status
```

**Puerta G7.** La ejecución automática de la cola debe responder «Plataforma sin supervisor
cualificado» (comportamiento esperado de v0.6.0).

## F8 · IA local

`borradores/30-ia.sh`: Ollama + *override*, copia de modelos desde la partición de Windows montada
**en solo lectura** (`mount -t ntfs3 -o ro`), comprobación de digests y compilación de llama.cpp.
**Puerta G8.**

## F9–F10 · Aceptación, comparativa y cierre

[PLAN-VALIDACION](PLAN-VALIDACION.md); bloques P1–P2 de [I13](../research/I13.md); Timeshift
«aceptado»; primer `restic backup` al disco externo; informe de migración en el expediente.
