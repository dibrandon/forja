# Orden de Dirección · DEV-MODE (14/12/2026)

Transcripción literal de la orden recibida el 14/12/2026 en la sesión de Claude Code que abrió la
misión, con su anexo I13 del mismo día. Es la fuente del alcance de la misión `dev-mode`; las
decisiones posteriores de Dirección se registran en «Misión activa».

---

# DEV-MODE
## Orden de investigación de Dirección

**Fecha:** 14/12/2026
**Naturaleza:** investigación tecnológica y planificación.
**Migración prevista:** 19–20 de diciembre de 2026.

## 1. Objetivo estratégico

Dirección ha decidido separar su entorno informático en dos espacios:

- **Windows:** vida cotidiana, entretenimiento, videojuegos y desarrollo ocasional.
- **Linux — DEV-MODE:** entorno dedicado al desarrollo profesional, ingeniería multiagente, inteligencia artificial local y aprovechamiento intensivo del hardware.

No buscamos simplemente reproducir nuestro entorno Windows en Linux. Queremos investigar cómo aprovechar las capacidades de Linux para construir un entorno de ingeniería superior al actual.

Esta investigación debe servir tanto para nuestras necesidades presentes como para orientar la evolución de FORJA durante los próximos años.

## 2. Condiciones de la misión

Utilizar FORJA v0.6.0 para gestionar esta investigación como misión independiente, denominada `dev-mode`.

- Mantener congelada la misión `inteligencia-hibrida`.
- Utilizar una sesión, estado y directorio independientes.
- Aprovechar Claude, Codex y herramientas deterministas según corresponda.
- Respetar las reservas de cuota establecidas por Dirección.
- Priorizar software libre, gratuito y ejecutable localmente.
- Consultar documentación oficial y fuentes técnicas actualizadas.
- Separar hechos comprobados, estimaciones e hipótesis.
- No instalar software, modificar particiones, cambiar configuraciones del sistema ni iniciar la migración.

La única autorización concedida es investigar, inspeccionar el equipo en modo de solo lectura y elaborar una propuesta.

## I01 — Inventario del hardware

Inspeccionar el equipo real:

- Procesador y arquitectura.
- GPU NVIDIA y VRAM.
- RAM y posibilidades de ampliación.
- Discos internos, interfaces, capacidad y espacio disponible.
- Discos externos de 16 TB.
- UEFI, Secure Boot, TPM y cifrado.
- Compatibilidad de red, Bluetooth, audio y periféricos.
- Refrigeración, temperaturas y perfiles energéticos.
- Virtualización disponible.

Identificar los posibles problemas de compatibilidad con Linux y sus soluciones.

No asumir que la configuración documentada anteriormente sigue siendo exacta.

## I02 — Selección de distribución Linux

Investigar, como mínimo:

- Debian.
- Ubuntu LTS.
- Fedora.
- Linux Mint.
- Pop!_OS.
- openSUSE.
- Arch Linux.

Incorporar otras distribuciones si existe una justificación técnica.

Compararlas considerando:

- Estabilidad.
- Compatibilidad NVIDIA.
- Rendimiento de IA local.
- Consumo de recursos.
- Disponibilidad de paquetes.
- Seguridad y aislamiento de procesos.
- Facilidad de mantenimiento.
- Compatibilidad con herramientas de desarrollo.
- Recuperación ante errores.
- Documentación y comunidad.
- Curva de aprendizaje.

Dirección tiene conocimientos básicos de Linux, experiencia previa con terminales y desarrollo de software, pero no desea dedicar su tiempo a mantener innecesariamente el sistema operativo.

Seleccionar tres finalistas, presentar una matriz comparativa y recomendar una distribución y versión concretas.

## I03 — Arquitectura de discos y arranque dual

Diseñar alternativas para mantener Windows y Linux en el mismo equipo.

Investigar:

- Particiones independientes frente a discos físicos independientes.
- GRUB y alternativas de gestión del arranque.
- EFI y Secure Boot.
- ext4, Btrfs y otros sistemas de archivos pertinentes.
- Swap, zram y memoria virtual.
- Separación del sistema, proyectos, modelos y evidencias.
- Acceso a los discos externos desde ambos sistemas.
- Cifrado y recuperación.
- Estrategias de respaldo y restauración.

Prestar especial atención a BitLocker, si está presente, y a la custodia histórica de DW Forge protegida mediante EFS.

No asumir que Linux puede recuperar directamente archivos cifrados mediante EFS.

Proponer un procedimiento reversible que preserve Windows y todos los datos existentes.

## I04 — Entorno de desarrollo

Investigar el conjunto óptimo de herramientas para DEV-MODE:

- Git y GitHub CLI.
- Python y gestión de versiones.
- Node.js, npm y gestores alternativos.
- TypeScript.
- SQLite.
- Docker, Podman y contenedores sin privilegios.
- Playwright y Chromium.
- VS Code, terminales y herramientas de edición.
- SSH y gestión de credenciales.
- Compiladores y dependencias nativas.
- Herramientas de observabilidad, diagnóstico y rendimiento.
- Integraciones con Jira, Confluence y GitHub.

Examinar las dependencias reales de nuestros repositorios, especialmente:

- FORJA.
- Reparto Bike 2.
- CallejeroCAT.

Elaborar un inventario de dependencias obligatorias, opcionales y prescindibles, con versiones recomendadas y método de instalación.

## I05 — Inteligencia artificial local

Investigar el mejor entorno de inferencia para nuestro hardware actual.

Evaluar:

- Drivers NVIDIA.
- CUDA.
- Ollama.
- llama.cpp.
- Otros runtimes si aportan ventajas demostrables.
- Cuantización.
- Distribución de capas entre CPU y GPU.
- Gestión de memoria y contexto.
- Flash Attention.
- Caché KV.
- Rendimiento térmico y energético.
- Carga y descarga de modelos.
- Ejecución desatendida.

Tomar como referencia las investigaciones existentes de FORJA v0.7.0 y sus modelos candidatos:

- Qwen 3.5 9B.
- Gemma 4 12B.
- Qwen 3 Coder 30B.
- Qwen 3.8 27B.

No repetir ahora las mediciones de Windows.

Determinar cuáles deberán repetirse después de la migración y cómo establecer una comparación reproducible Windows/Linux, incluyendo velocidad de generación, prefill, RAM, VRAM, temperatura y estabilidad.

## I06 — Ingeniería multiagente

Investigar la compatibilidad y las posibilidades de integración de:

- Claude Code.
- Codex CLI.
- OpenCode.
- Qwen Code.
- Ollama.
- MCP.
- OpenSpec como dependencia interna de FORJA.
- Herramientas deterministas.

Analizar qué capacidades ofrece Linux para ejecutar múltiples agentes simultáneamente, controlar sus recursos y mantener sesiones independientes.

Preservar el modelo económico actual basado en suscripciones y ejecución local, sin introducir costes adicionales obligatorios.

## I07 — Portabilidad de FORJA

Auditar el código de FORJA v0.6.0 y la rama candidata v0.7.0 en modo de solo lectura.

Identificar dependencias específicas de Windows:

- PowerShell.
- WMI y CIM.
- Windows Job Objects.
- Lanzadores `.cmd`.
- Rutas absolutas.
- Gestión de procesos.
- Bloqueos de archivos.
- Permisos.
- Contadores de hardware.
- Codificaciones y finales de línea.
- Detección de ejecutables.
- Almacenamiento y recuperación de credenciales.

Para cada dependencia, identificar su equivalente o alternativa en Linux.

Clasificar los cambios como:

1. Compatibilidad inmediata.
2. Adaptación pequeña.
3. Adaptación significativa.
4. Rediseño necesario.

El objetivo es conocer el esfuerzo real de migración, no implementarlo todavía.

## I08 — Seguridad y contención nativa

Esta investigación tiene especial importancia debido al bloqueo encontrado en I03 de FORJA v0.7.0.

Investigar:

- Linux namespaces.
- cgroups v2.
- Bubblewrap.
- Seccomp.
- AppArmor.
- SELinux.
- Firejail.
- Contenedores rootless.
- Usuarios de servicio independientes.
- Systemd y sus capacidades de aislamiento.
- Landlock.
- Aislamiento de red.
- Acceso controlado a GPU.
- Pasarelas de inferencia local.

Determinar cómo ejecutar un agente local que pueda desarrollar software dentro de un entorno delimitado, sin acceso innecesario al resto del equipo, Internet, credenciales u otros proyectos.

Comparar seguridad efectiva, consumo de recursos, complejidad y facilidad de integración con FORJA.

No considerar automáticamente Docker o cualquier otro contenedor como una frontera de seguridad suficiente.

Proponer cómo acreditar experimentalmente la contención después de la migración.

## I09 — Operación autónoma y recursos

Investigar capacidades de Linux que puedan beneficiar directamente a FORJA:

- Asignación y limitación de CPU y RAM.
- Prioridades de procesos.
- Gestión de recursos entre misiones.
- Exclusividad de cargas pesadas.
- Pausa y reanudación.
- Terminación fiable de árboles de procesos.
- Servicios persistentes.
- Recuperación después de reinicios.
- Ejecución nocturna.
- Monitorización.
- Control remoto desde el móvil.
- Acceso mediante SSH y redes privadas seguras.

Analizar qué funcionalidades podemos delegar al propio sistema operativo en lugar de implementarlas nuevamente dentro de FORJA.

## I10 — Optimización de DEV-MODE

Investigar configuraciones y herramientas que permitan dedicar la mayor cantidad razonable de hardware al desarrollo.

Comparar:

- GNOME.
- KDE Plasma.
- XFCE.
- Escritorios y gestores de ventanas ligeros.
- Funcionamiento sin escritorio gráfico para turnos desatendidos.
- Servicios imprescindibles y opcionales.
- Perfiles de rendimiento.
- Gestión térmica.
- Cachés de compilación.
- Sistemas de archivos y rendimiento de almacenamiento.
- Almacenamiento de modelos de IA.

No sacrificar estabilidad, seguridad o facilidad de recuperación por mejoras marginales de rendimiento.

## I11 — Plan de migración

Elaborar un procedimiento completo para el fin de semana.

Debe incluir:

- Preparativos previos.
- Respaldos y comprobaciones de recuperación.
- Creación del medio de instalación.
- Instalación y configuración.
- Dependencias.
- Recuperación de repositorios.
- Autenticación de agentes.
- Instalación y validación de FORJA.
- Instalación del entorno de IA local.
- Pruebas de aceptación.
- Comparativas de rendimiento.
- Plan de reversión.
- Estimación de tiempos y espacio.
- Decisiones que requieren aprobación de Dirección.

Incluir un manifiesto de instalación reproducible y, cuando resulte conveniente, borradores de scripts de configuración que no deberán ejecutarse durante esta investigación.

## I12 — Oportunidades no contempladas

Investigar qué posibilidades ofrece Linux que Dirección no haya considerado.

No limitarse a reproducir las herramientas existentes.

Buscar capacidades que puedan:

- Reducir el consumo de tokens.
- Incrementar la autonomía.
- Mejorar el rendimiento del hardware.
- Simplificar FORJA.
- Reducir dependencias.
- Aumentar la seguridad.
- Facilitar la ejecución simultánea de proyectos.
- Eliminar trabajo manual recurrente.

Las oportunidades deberán estar justificadas técnicamente, separadas por prioridad y coste de implementación.

## 3. Entregables

Crear un expediente de investigación con:

- Un informe independiente por investigación I01–I12.
- Fuentes y referencias.
- Matrices comparativas.
- Inventario de dependencias.
- Arquitectura propuesta de DEV-MODE.
- Informe de portabilidad de FORJA.
- Plan de instalación.
- Plan de validación.
- Plan de recuperación.
- Resumen ejecutivo para Dirección.

## 4. Criterio de finalización

La misión termina cuando Dirección dispone de información suficiente para elegir la distribución, aprobar la arquitectura y ejecutar la migración de manera ordenada y reversible.

No instalar ni implementar nada.

No reanudar FORJA v0.7.0.

No tomar decisiones irreversibles en nombre de Dirección.

**Investigar primero. Diseñar después. Ejecutar únicamente cuando Dirección lo autorice.**

---

# I13 — Maximización del rendimiento del hardware

La migración a Linux tiene como objetivo estratégico extraer el máximo rendimiento del hardware existente, sin necesidad de adquirir nuevos componentes.

Investigar:

- Consumo mínimo del sistema operativo en reposo.
- Rendimiento con escritorio ligero y sin escritorio.
- Optimización de drivers NVIDIA y CUDA.
- Gestión de memoria RAM, VRAM, swap y zram.
- HugePages y Transparent HugePages.
- Planificadores de CPU y almacenamiento.
- Afinidad de procesos y distribución de cargas.
- Optimización de inferencia híbrida CPU/GPU.
- Perfiles energéticos y rendimiento térmico sostenido.
- Parámetros del kernel relevantes para nuestras cargas.
- Servicios prescindibles y procesos residentes.
- Herramientas de diagnóstico y benchmarking.
- Posibilidad de disponer de perfiles de funcionamiento normal, intensivo y desatendido.

Utilizar las mediciones de FORJA v0.7.0 realizadas bajo Windows como línea base.

Diseñar un protocolo comparativo reproducible Windows/Linux que permita cuantificar:

- RAM y VRAM recuperadas.
- Tokens por segundo de entrada y salida.
- Capacidad efectiva de contexto.
- Tamaño máximo de modelo utilizable.
- Rendimiento de compilación y ejecución de pruebas.
- Estabilidad térmica.
- Rendimiento bajo cargas concurrentes.

Priorizar mejoras demostrables. No recomendar optimizaciones marginales que comprometan la estabilidad, la seguridad o la mantenibilidad.

El objetivo no es cambiar de sistema operativo: es conseguir una estación de ingeniería de mayor rendimiento utilizando exactamente el mismo hardware.
