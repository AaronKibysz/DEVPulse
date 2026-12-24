# Tareas — Spec 006: Centro de monitorización de sesiones

## Fase 0 — Auditoría

- [ ] Revisar datos disponibles en modelos (Session, TokenUsage, ContextMetrics, Cost).
- [ ] Revisar MetricHistory y almacenamiento existente.
- [ ] Ejecutar pruebas actuales (línea base).

## Fase 1 — Visión general (P1)

- [ ] Cuatro indicadores principales en fila.
- [ ] Separación clara contexto vs cuota.

## Fase 2 — Información de sesión (P1)

- [ ] Mostrar modelo, proveedor, ID, proyecto, directorio, estado, inicio y última actividad.
- [ ] Distinguir Desktop vs CLI.
- [ ] Evitar datos ficticios.

## Fase 3 — Tokens (P1)

- [ ] Distribución por categoría.
- [ ] Evolución temporal.
- [ ] Resumen numérico y filtro (última muestra / sesión / período).

## Fase 4 — Analítica temporal (P1/P2)

- [ ] Vistas: Contexto, Tokens, Actividad.
- [ ] Filtros temporales.
- [ ] Máximo, promedio y variación.
- [ ] Estados vacíos.

## Fase 5 — Velocidad y proyección (P2/P3)

- [ ] Métricas de velocidad (opcional).
- [ ] Proyección de umbrales (estimación explícita).

## Fase 6 — Costos (P3)

- [ ] Mostrar costos cuando haya datos fiables.
- [ ] "No disponible" en caso contrario.

## Fase 7 — Diagnóstico (P2)

- [ ] Sección colapsable.
- [ ] Procedencia de datos (Oficial/Calculado/Estimado/No disponible).

## Fase 8 — Recomendaciones (P1)

- [ ] Bloques con severidad (ya iniciado en Spec 005).

## Fase 9 — Historial global (P3)

- [ ] Sección de historial de sesiones.
- [ ] Comparación de dos sesiones (si se aprueba).

## Fase 10 — Validación final

- [ ] Pruebas.
- [ ] Actualización de documentación.