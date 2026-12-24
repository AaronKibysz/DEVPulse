# Plan técnico — Spec 006: Centro de monitorización de sesiones

## Alcance

Implementar la evolución de DevPulse hacia centro de monitorización, priorizando P1, luego P2, luego P3. Sin modificar integración, cálculos ni almacenamiento existente.

## Entregas (orden)

1. Visión general: cuatro indicadores principales en fila (contexto, cuota, tokens, costo).
2. Información de sesión: modelo, proveedor, ID, proyecto, directorio, estado, inicio, última actividad; distinguir Desktop/CLI.
3. Tokens: distribución por categoría + evolución temporal + resumen numérico + filtro.
4. Analítica temporal: vistas Contexto/Tokens/Actividad con filtros temporales; max/promedio/variación; estados vacíos.
5. Velocidad y proyección (P2/P3, opcional).
6. Costos: mostrar cuando haya datos fiables; "No disponible" en caso contrario.
7. Diagnóstico (P2): sección colapsable + procedencia de datos.
8. Recomendaciones (P1): bloques con severidad (ya iniciado).
9. Historial global (P3): sección colapsable.

## Archivos a modificar

- `src/devpulse/ui/main_window.py`
- `src/devpulse/ui/components.py`
- `src/devpulse/ui/context_chart.py`, `charts.py` (si se amplían)
- `src/devpulse/application/metric_history.py` (solo si se necesita exponer más datos, sin cambiar estructura)

## Validación

- `python -m pytest` tras cada fase.
- Ejecución de la app sin errores.
- Revisión visual manual cuando sea posible.