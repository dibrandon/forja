# DEV-MODE · Resumen ejecutivo para Dirección

Misión `dev-mode` de FORJA v0.6.0 · 14/12/2026 · Coordinación: Claude Code; auditoría de
portabilidad: Codex. Orden: [ORDEN-DIRECCION](ORDEN-DIRECCION.md). **Investigación terminada; no se
ha instalado, particionado ni configurado nada.**

## 1. Recomendación

**Migrar el 19–20/12 a Ubuntu 26.04 LTS, en arranque dual, instalando Linux en el NVMe de 2 TB junto
a D: y dejando intactos Windows, su disco y la custodia EFS.** El plan tiene diez fases, cada una con
su puerta de comprobación y su reversión. Antes de tocar ningún disco exige un respaldo completo y
probado. Windows sigue disponible en todo momento.

## 2. Lo esencial que hemos averiguado

1. **El equipo es un portátil** (ASUS ROG Strix G15 G513QR): Ryzen 7 5800H, RTX 3070 Laptop de
   8 GiB con gráficos híbridos, 32 GiB de RAM en dos ranuras llenas y dos NVMe. Todo tiene soporte en
   Linux. Los riesgos reales son de portátil: potencia y térmica de la GPU, y perfiles de energía de
   ASUS. Secure Boot y BitLocker están desactivados. Los discos de 16 TB **no estaban conectados**:
   hay que inventariarlos antes de la migración. [I01](research/I01.md)
2. **Ubuntu 26.04 LTS** es la mejor opción para alguien que no quiere mantener el sistema: soporte
   hasta 2031, driver NVIDIA abierto y CUDA en el propio repositorio. Es además la plataforma de
   referencia de nuestras herramientas. Finalistas: Pop!_OS 26.04 (2.ª) y Fedora 45 (3.ª). Mint
   publica su nueva versión después de la migración, y Debian ofrece un driver NVIDIA antiguo.
   [I02](research/I02.md)
3. **Linux resuelve el bloqueo de contención de v0.7.0.** Claude Code y Codex traen en Linux un
   sandbox nativo con bubblewrap; en Windows nativo, Claude Code ejecuta los comandos sin sandbox. Para
   el ejecutor local se propone un usuario propio, una unidad systemd endurecida sin red y una pasarela
   de inferencia por socket. No requiere VM y su acreditación es comprobable: 12 sondas con controles
   positivos. Docker no se considera una frontera. [I08](research/I08.md), [I06](research/I06.md)
4. **FORJA no funciona completa en Linux el primer día.** La cola, los cambios, las cuotas y la
   adopción funcionan en modo manual. La **ejecución automática queda bloqueada** porque el supervisor
   de procesos solo existe para Windows (clase 4, «rediseño»). Codex estima la portabilidad en
   117–215 h para v0.6.0 y 100–186 h para los kits de v0.7.0. Si delegamos en systemd (unidades,
   `cgroup.kill`, congelación, PSI) y en los sandboxes nativos, el coordinador estima 80–150 h y
   50–100 h. [I07](research/I07/I07.md), [revisión](review/I07-REVISION.md), [I09](research/I09.md)
5. **Los repositorios son portables.** Reparto Bike 2 ya se integra en Ubuntu en GitHub Actions, y
   CallejeroCAT solo usa Node y la biblioteca estándar de Python. La pila mínima es Git, Python, Node 24
   con mise, Playwright y los agentes. [I04](research/I04.md)
6. **El mayor salto de rendimiento probablemente no venga del SO.** Viene de cómo se reparte el
   modelo MoE de 30B entre CPU y GPU. En Windows, Ollama dejó solo el ~31 % en la GPU; llama.cpp puede
   dejar en la GPU la atención y la caché, y los expertos en la RAM. Linux aporta sobre todo memoria:
   el modo sin escritorio libera unos 4–7 GiB (estimación), justo lo que impidió el 27B y el 30B a 64K.
   Todo esto **debe medirse**. [I05](research/I05.md), [I13](research/I13.md)
7. **Comparación justa:** como Windows se conserva, ambos sistemas se medirán **después** de migrar,
   en condiciones idénticas, con un protocolo de 8 bloques. Ese protocolo incluye la velocidad de
   generación, que la línea base de v0.7.0 no registraba. Una mejora solo se adopta si supera el 10 %
   con repeticiones. [I13](research/I13.md)

## 3. Decisiones que necesitamos de Dirección

| ID | Decisión | Recomendación |
| --- | --- | --- |
| **D-0** | Autorizar la migración el 19–20/12 con las puertas G0–G9 | Sí |
| **D-1** | Distribución | Ubuntu 26.04 LTS (versión puntual vigente) |
| **D-2** | Escritorio | GNOME + modo sin escritorio para turnos (alternativa: Kubuntu) |
| **D-E** | Disposición de discos | Linux junto a D: en el NVMe de 2 TB (opción A) |
| **D-D** | Tamaño final de D: | ~1.000 GiB (hoy usa ~477 GiB) |
| **D-A** | Sistema de archivos | ext4 + Timeshift (alternativa: Btrfs + Snapper) |
| **D-C** | Cifrado de Linux | LUKS2 con frase y clave de recuperación fuera del equipo |
| **D-B** | Secure Boot | Desactivado el día 1; activarlo más adelante |
| **D-F** | Cambios en Windows el día de la migración | Desactivar Fast Startup, reducir D: y exportar el certificado EFS a `.pfx` |
| **D-G** | Clave SSH nueva registrada en GitHub | Solo si hace falta (`gh` por HTTPS basta) |
| **D-H** | Acceso remoto | Más adelante; WireGuard, o Tailscale si su licencia no comercial encaja |
| **D-I** | Abrir la misión de portabilidad de FORJA (supervisor systemd y contención) tras la migración | Sí |
| **D-J** | v0.7.0 | Sigue congelada hasta D-I |

## 4. Riesgos principales

| Riesgo | Mitigación |
| --- | --- |
| Pérdida de datos al reducir D: o al instalar | Imagen completa y bundles probados (G0); Windows en un disco que no se toca |
| Custodia EFS ilegible | Exportar el `.pfx` con su clave privada; copia `/EFSRAW`; Linux nunca la lee |
| Driver NVIDIA en una LTS reciente (hay informes de fallos de instalación) | Instalar y validar antes de seguir (G3); driver retenido; kernel anterior en GRUB |
| FORJA sin ejecución automática | Previsto y explícito: modo manual hasta la misión de portabilidad |
| El fin de semana no basta | Las fases F4–F10 pueden pasar a la semana siguiente sin riesgo: Windows sigue operativo |

## 5. Expediente

| Documento | Contenido |
| --- | --- |
| [I01](research/I01.md) · [I02](research/I02.md) · [I03](research/I03.md) · [I04](research/I04.md) · [I05](research/I05.md) · [I06](research/I06.md) | Hardware · distribución (matriz) · discos y arranque · entorno y dependencias · IA local · multiagente |
| [I07](research/I07/I07.md) · [revisión](review/I07-REVISION.md) | Portabilidad de FORJA (Codex) y revisión del coordinador |
| [I08](research/I08.md) · [I09](research/I09.md) · [I10](research/I10.md) · [I11](research/I11.md) · [I12](research/I12.md) · [I13](research/I13.md) | Contención · operación autónoma · optimización · plan de migración · oportunidades · rendimiento y protocolo |
| [ARQUITECTURA](plan/ARQUITECTURA.md) · [MANIFIESTO](plan/MANIFIESTO.md) | Arquitectura propuesta e instalación reproducible |
| [PLAN-INSTALACION](plan/PLAN-INSTALACION.md) · [PLAN-VALIDACION](plan/PLAN-VALIDACION.md) · [PLAN-RECUPERACION](plan/PLAN-RECUPERACION.md) | Planes operativos |
| [borradores/](plan/borradores/) | Scripts **no ejecutados**; abortan sin `DEVMODE_AUTORIZADO=si` (comprobado) |
| [evidence/](evidence/) · [tools/](tools/) | Inventarios de hardware y dependencias, y las herramientas de solo lectura que los generan |

**Calidad de la información:** cada informe separa **[H]** hechos (comprobados en el equipo, en el
código o en fuentes citadas con fecha), **[E]** estimaciones e **[Hip]** hipótesis. Algunas cifras
proceden de fuentes secundarias (blogs, foros); se presentan como orientación y deben confirmarse
con el protocolo de I13.
