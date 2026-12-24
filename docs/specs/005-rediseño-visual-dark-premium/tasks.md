# Tareas — Spec 005: Rediseño visual integral Dark Premium + Neon Accents

## Fase 0 — Auditoría

- [ ] Auditar `theme.py` (selectores globales, duplicados, fondos).
- [ ] Auditar `components.py` (tarjetas, indicadores, barras).
- [ ] Auditar `main_window.py` (layouts, barra superior, tarjetas, diálogos).
- [ ] Auditar gráficos (`context_chart.py`, `charts.py`, `pie_chart.py`).
- [ ] Auditar `settings.py` (preferencias existentes).
- [ ] Ejecutar pruebas actuales y registrar línea base (40 passed, 1 skipped).

## Fase 1 — Sistema visual global

- [ ] Centralizar paleta Dark Premium en `theme.py` (`COLORS`).
- [ ] Definir tokens de tipografía, espaciado, radios y dimensiones.
- [ ] Ajustar `apply_theme()` para aplicar QSS por secciones sin duplicados.
- [ ] Corregir fondos de QLabel, ScrollArea, viewport y contenedores.

## Fase 2 — QSS y fondos

- [ ] Eliminar reglas contradictorias y duplicadas.
- [ ] Establecer fondos explícitos por superficie.
- [ ] Diseñar scrollbar, tooltip, menú y campos de entrada.

## Fase 3 — Componentes reutilizables

- [ ] Unificar tarjetas (`CardFrame`, `MetricCard`).
- [ ] Mejorar `SectionHeader`, `ContextProgress`, `QuotaCard`, `ContextSummary`.
- [ ] Corregir indicador circular (sin fondo cuadrado accidental).

## Fase 4 — Botones y controles

- [ ] Implementar variantes Primary/Secondary/Ghost/Icon/Danger.
- [ ] Estados hover/pressed/focus/disabled.
- [ ] Unificar QComboBox, QLineEdit, QSpinBox, QCheckBox, QToolButton, QProgressBar.

## Fase 5 — Dashboard expandido

- [ ] Reorganizar barra superior.
- [ ] Rediseñar tarjeta de contexto.
- [ ] Rediseñar tarjeta de cuota.
- [ ] Alinear tokens por tipo, sesión actual y proyecto actual.
- [ ] Modernizar recomendaciones.
- [ ] Mejorar detalles técnicos y logs.

## Fase 6 — Gráficos

- [ ] Integrar gráficos existentes en el dashboard.
- [ ] Estados vacíos y filtros temporales.
- [ ] Adaptación al ancho disponible.

## Fase 7 — Modo compacto

- [ ] Ajustar dimensiones coherentes.
- [ ] Perfeccionar indicador circular y barra de cuota.
- [ ] Mejorar controles hover.

## Fase 8 — Configuración y diálogos

- [ ] Organizar en secciones (Conexión, Apariencia, Privacidad).
- [ ] Unificar campos y botones.
- [ ] Traducir a español.

## Fase 9 — Responsive y accesibilidad

- [ ] Revisar layouts y tamaños.
- [ ] Validar escalas de Windows (100/125/150/200 %).
- [ ] Navegación por teclado y focus.

## Fase 10 — Validación final

- [ ] Ejecutar pruebas.
- [ ] Validación visual de modos, diálogos, gráficos.
- [ ] Actualizar documentación y `MEMORY.md`.