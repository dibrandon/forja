# Diseño del cierre fundacional

## Context

Este documento reconstruye el diseño de la versión publicada en `cad306a` a partir de la
[propuesta](proposal.md), el código y la evidencia del [informe de publicación](INFORME-FINAL.md).
Las decisiones D-023–D-029 registran la autoridad de Dirección y los límites del encargo.

## Goals / Non-Goals

La misma cola local admite a Claude y Codex con identidad de intento, concesiones y supervisión
del árbol de procesos. La inspección de la cola y del ETA sigue disponible sin iniciar ejecutores.
El alcance de diseño es el motor local de misión y sus interfaces documentadas.

## Decisions

- El ejecutor Claude reutiliza el supervisor Windows. Acredita sesión de suscripción antes de
  lanzar, fija un identificador de sesión y procesa el resultado JSON. La tarea manual de Claude
  sigue disponible en el contrato de la cola.
- La migración SQLite v2 añade los registros de coordinación y las capacidades del ejecutor. La
  transferencia usa una operación compare-and-swap sobre la última revisión observada. El handoff
  conserva la autorización y SQLite aporta el orden de eventos.
- `drive` reutiliza ciclos finitos. Revalida el bloqueo de cuota cuando llega el reinicio observado
  y cierra admisión ante cambio de coordinador, bloqueo no recuperable, espera manual o plazo.
- El ETA usa duraciones observadas, dependencias y plazas. `status` y `report` indican la falta
  de comparables y las esperas humanas excluidas del cálculo.

## Risks / Trade-offs

- Una señal de cuota antigua o desconocida mantiene la tarea del proveedor en espera. Las tareas
  de otros ejecutores pueden continuar cuando se cumplen sus dependencias.
- La recuperación de efectos inciertos requiere una conciliación explícita. Los registros de
  intentos y la evidencia del supervisor permiten comprobar si terminó el árbol de procesos.
- A1 validó independencia mediante traza y evidenció una restauración de permisos incompleta. La
  [auditoría de recuperación](a1/AUDITORIA-RECUPERACION.md) documenta la intervención posterior.

## Migration Plan

El motor escribe una copia v1 antes de migrar una base, tal como describe el informe de publicación.
El retroceso documentado combina el revert del merge `cad306a` y la recuperación de esa copia para
cada base afectada.
