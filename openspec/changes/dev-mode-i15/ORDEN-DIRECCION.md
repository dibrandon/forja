# Orden de Dirección · I15 (14/12/2026, texto literal)

Ampliación de la investigación DEV-MODE (expediente archivado en
[2026-12-14-dev-mode](../archive/2026-12-14-dev-mode/RESUMEN-EJECUTIVO.md); decisión D-037).

---

# I15 — DEV-MODE: estación de trabajo y servidor de ingeniería 24/7

Analizar la siguiente guía aportada por Dirección:

https://pronetic.geeknetic.es/Guia/3563/Post-instalacion-Ubuntu-Server-2404-para-IA-local-el-servidor-que-trabaja-en-silencio.html

Contrastar sus recomendaciones con nuestro hardware real, Ubuntu 26.04 LTS y las investigaciones anteriores.

Investigar especialmente:

- Alternancia entre entorno gráfico y modo headless sin reiniciar.
- Optimización térmica específica del ASUS ROG G513QR.
- Gestión energética y rendimiento sostenido.
- NVIDIA Persistence Mode y compatibilidad con la RTX 3070 Laptop.
- CPU Governors y AMD P-State.
- Monitorización mediante btop, nvtop y lm-sensors.
- Optimización del almacenamiento NVMe.
- Servicios systemd para inferencia y ejecución autónoma.
- Control remoto seguro.
- Configuración óptima de Ollama.
- Recuperación automática ante fallos.
- Consumo energético en reposo y bajo carga.
- Transición segura entre los perfiles de funcionamiento.

Diseñar cuatro perfiles:

1. Desarrollo interactivo.
2. Máximo rendimiento de inferencia.
3. Servidor desatendido nocturno.
4. Reposo eficiente a la espera de trabajo.

Para cada recomendación de la guía, indicar si procede adoptarla, adaptarla, descartarla o someterla a pruebas.

Contrastar las conclusiones con documentación oficial. No trasladar automáticamente comandos de Ubuntu 24.04 a Ubuntu 26.04 ni configuraciones destinadas a hardware diferente.

Actualizar el manifiesto de instalación y el protocolo de rendimiento con los hallazgos.

No instalar ni ejecutar modificaciones. Mantener FORJA v0.7.0 congelada.
