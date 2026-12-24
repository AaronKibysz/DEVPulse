# Plan técnico — Spec 005: Rediseño visual integral Dark Premium + Neon Accents

## Alcance

Implementar el rediseño visual definido en `docs/specs/005-rediseño-visual-dark-premium/spec.md`, sin modificar lógica de negocio, integración, cálculos ni almacenamiento.

## Entregas (orden)

1. Sistema visual global (`theme.py`): paleta, tokens, `apply_theme`, QSS por secciones, corrección de fondos.
2. Componentes reutilizables (`components.py`): tarjetas, indicador circular, barras, summary.
3. Botones y controles: variantes y estados (QSS + helpers).
4. Dashboard expandido (`main_window.py`): barra superior, tarjetas, recomendaciones, detalles técnicos.
5. Gráficos: integración y estados vacíos.
6. Modo compacto: dimensiones y pulido.
7. Configuración y diálogos: secciones, español, estilos.
8. Responsive y accesibilidad.
9. Validación final: pruebas + ejecución.

## Archivos a modificar

- `src/devpulse/ui/theme.py`
- `src/devpulse/ui/components.py`
- `src/devpulse/ui/main_window.py`
- `src/devpulse/ui/pie_chart.py` (si aplica)
- `src/devpulse/ui/context_chart.py`, `charts.py` (estilos)
- `tests/*` (solo si se agregan pruebas visuales; no debilitar existentes)

## Riesgos

- Regresiones visuales por QSS global. Mitigar con pruebas de importación/ejecución y revisión manual.
- Pérdida de preferencias. Mitigar manteniendo claves de settings sin cambios.
- Tamaño de main_window.py. Mitigar cambios incrementales y pruebas tras cada fase.

## Validación

- `python -m pytest` tras cada fase.
- Ejecución de la app (offscreen y real) sin errores.
- Revisión visual manual cuando sea posible.