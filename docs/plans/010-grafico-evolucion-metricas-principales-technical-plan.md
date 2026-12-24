# Plan técnico — Spec 010: Gráfico de evolución y métricas principales

Fuente autorizada: `docs/specs/010-grafico-evolucion-metricas-principales/spec.md` (aprobada).

## Datos existentes (verificados en el código)

- Las muestras de `MetricSample` guardan `timestamp` en segundos Unix (`time.time()`).
- `MetricHistory` conserva como máximo 50 muestras por sesión, solo en memoria. Con un refresco de 10 s, equivale a unos 8 minutos. Esta limitación se documenta en la interfaz (RF-6).
- `context_trend_points` devuelve pares (timestamp, porcentaje), sin cambios.

## Enfoque

1. **Eje temporal:** usar el eje de fechas de pyqtgraph (`DateAxisItem`) sobre los timestamps reales. Formato `HH:MM` si el periodo es ≤ 24 h, y `dd/MM HH:mm` si es mayor (RF-1, RF-2).
2. **Estadísticas:** calcular último valor, promedio y máximo sobre los puntos del periodo seleccionado, y mostrarlos en una fila de texto bajo la cabecera (RF-3).
3. **Tooltip:** al mover el cursor, buscar el punto más cercano y mostrar hora y porcentaje con `QToolTip` (RF-4).
4. **Estado vacío y nota:** si hay menos de 2 muestras, mostrar el mensaje de RF-5 en `trend_status_label`. La nota de alcance de datos (RF-6) se muestra siempre bajo la gráfica.
5. **Color del anillo:** función `context_usage_color(percentage)` en `theme.py` que devuelve la paleta normal, amarilla (≥70 %) o roja (≥85 %). Los umbrales coinciden con `_update_recommendations` (RF-7).
6. **Textos «No disponible»:** `ContextSummary` y el coste usan «No disponible» en lugar de «n/a» y «N/D» (RF-9, RF-10).
7. **Coste:** si la fuente no aporta coste, mostrar «No disponible» y el subtítulo «Coste no disponible en la fuente actual». Un coste de 0 reportado se muestra como «0» (casos límite).
8. **Moneda y variación (RF-11, RF-12):** la fuente actual no aporta moneda ni histórico de coste. Estos requisitos quedan implementados como opcionales sin mostrar nada hasta que existan datos. Se documenta en las tareas.

## Archivos a modificar

- `src/devpulse/ui/context_chart.py`: eje de fechas, tooltip y nota.
- `src/devpulse/ui/theme.py`: `context_usage_color`.
- `src/devpulse/ui/components.py`: textos «No disponible» en `ContextSummary`.
- `src/devpulse/ui/main_window.py`: estadísticas, estado vacío, anillo y coste.
- `tests/test_context_chart.py` (nuevo) y pruebas de color y coste.

## Restricciones

- No modificar la obtención de datos ni el almacenamiento del historial (RNF-3).
- No añadir dependencias (RNF-1).
- No ejecutar operaciones Git. No modificar `~/.devpulse/settings.json`.
